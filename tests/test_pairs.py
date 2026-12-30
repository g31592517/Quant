import unittest
from dataclasses import replace

import numpy as np
import pandas as pd
from scipy.integrate import quad

from hqte.backtest.pairs import PairMarket, from_spec, pair_table, simulate
from hqte.strategies import pairs as P

FREE = PairMarket("X", 1e-5, 0, 1.0, 0, 0, 2)


def related(rng, n, half_life=10, spread=0.01, sigma=0.01):
    """A random walk B and A = 1.0 x B plus a mean-reverting gap."""
    lb = np.cumsum(rng.normal(0, sigma, n))
    phi, gap = 0.5 ** (1 / half_life), np.zeros(n)
    for i in range(1, n):
        gap[i] = phi * gap[i - 1] + rng.normal(0, spread * np.sqrt(1 - phi**2))
    return 100 * np.exp(lb + gap), 50 * np.exp(lb)


def hourly(price, start="2024-01-01", spread=0.0):
    """Weekday hourly bars; server time = UTC + 2, New York winter time, so a day ends at server midnight."""
    t = pd.date_range(start, periods=len(price) * 2, freq="h")
    t = t[t.dayofweek < 5][: len(price)]
    server = t.values.astype("datetime64[s]").astype("int64")
    p = np.asarray(price, float)
    return pd.DataFrame({"opened_at": server - 7200, "closed_at": server + 1400, "server_time": server, "day": pd.to_datetime(server // 86400 * 86400, unit="s"),
                         "open": p, "close": p, "spread": spread})


class TestPairs(unittest.TestCase):
    def test_a_trade_by_hand(self):
        # 10 days of 24 hours; A steps from 100 to 104 on day 5, B from 200 to 202
        pa, pb = np.repeat([100.0] * 5 + [104.0] * 5, 24), np.repeat([200.0] * 5 + [202.0] * 5, 24)
        ma = PairMarket("A", 0.01, 10, 100.0, -0.0001, 0.0, 2)      # 0.10 = 0.1 % at 100; long pays 1 bp a night, triple on Wednesday
        mb = PairMarket("B", 0.01, 40, 200.0, 0.0, -0.0002, 2)      # 0.2 %; short pays 2 bp a night
        t = pair_table(hourly(pa), hourly(pb), ma, mb)
        self.assertEqual(len(t), 9 + 1)
        np.testing.assert_allclose(t.sa[:4], 0.001)
        sig = pd.DataFrame({"side": [0, 1] + [0] * 8, "out_long": [False] * 6 + [True] + [False] * 3, "out_short": False, "wa": 1.0, "wb": -1.0})
        r, tr = simulate(t, sig, ma, mb)
        x = tr[0]
        # decided Tuesday evening, filled Wednesday 00:00; closed at the open after the 7th day (Tuesday of the next week -> Wednesday)
        self.assertAlmostEqual(x["gross"], 0.04 - 0.01)
        self.assertAlmostEqual(x["spread_cost"], -(0.001 + 0.002 * 202 / 200 * (200 / 202) * 202 / 200))
        nights = 3 + 1 + 1 + 1 + 1                                    # Wed x3, Thu, Fri, Mon, Tue
        self.assertAlmostEqual(x["swap"], -nights * (0.0001 + 0.0002))
        self.assertAlmostEqual(r.sum(), x["net"])
        r0, tr0 = simulate(t, sig, ma, mb, spread_x=0, swap_x=0)
        self.assertAlmostEqual(r0.sum(), 0.03)

    def test_stop_time_limit_and_block(self):
        n = 30
        a = np.r_[np.full(5, 100.0), np.full(n - 5, 90.0)]
        t = pair_table(hourly(np.repeat(a, 24)), hourly(np.repeat(np.full(n, 100.0), 24)), FREE, FREE)
        sig = pd.DataFrame({"side": 1, "out_long": False, "out_short": False, "wa": 1.0, "wb": -1.0}, index=range(len(t)))
        _, tr = simulate(t, sig, FREE, FREE, stop=0.07)
        self.assertEqual([x["exit"] for x in tr], ["stop"])           # no new entry on the same side without a normal exit in between
        sig.loc[12, "out_long"], sig.loc[12, "side"] = True, 0
        _, tr = simulate(t, sig, FREE, FREE, stop=0.07, max_days=10)
        self.assertEqual([x["exit"] for x in tr], ["stop", "time"])
        self.assertEqual(tr[1]["days"], 10)

    def test_trades_add_up_to_the_daily_results(self):
        rng = np.random.default_rng(2)
        a, b = related(rng, 700)
        ma, mb = replace(FREE, floor_spread_pts=20, swap_long=-1e-4), replace(FREE, floor_spread_pts=30, swap_short=-1e-4)
        t = pair_table(hourly(np.repeat(a, 24)), hourly(np.repeat(b, 24)), ma, mb)
        sig = P.window(a[:len(t)], b[:len(t)], 250, P.B5_ALL)
        r, tr = simulate(t.iloc[250:].reset_index(drop=True), sig, ma, mb, 0.07, 50)
        self.assertGreater(len(tr), 5)
        self.assertAlmostEqual(r.sum(), sum(x["net"] for x in tr))
        for x in tr:
            self.assertAlmostEqual(x["gross"] + x["spread_cost"] + x["swap"], x["net"])

    def test_no_lookahead_in_any_method(self):
        rng = np.random.default_rng(3)
        a, b = related(rng, 380)
        a2, b2 = a.copy(), b.copy()
        a2[300:], b2[300:] = a2[300:] * 1.3, b2[300:] * 0.8
        for cfg in (P.B5, P.B5_ALL, P.B7, P.B7_SLOW_ALL, *P.B6):
            x, y, z = P.window(a, b, 250, cfg), P.window(a2, b2, 250, cfg), P.window(a[:300], b[:300], 250, cfg)
            with self.subTest(cfg.name):
                pd.testing.assert_frame_equal(x.iloc[:50], y.iloc[:50], check_exact=False, rtol=1e-9)
                pd.testing.assert_frame_equal(x.iloc[:50], z, check_exact=False, rtol=1e-9)

    def test_copula_formulas(self):
        for logpdf, h, k in ((P._clayton, P._clayton_h, (2.0,)), (P._gumbel, P._gumbel_h, (1.8,)), (P._student, P._student_h, (0.6, 5.0))):
            for u, v in ((0.3, 0.7), (0.8, 0.75), (0.1, 0.05)):
                area = quad(lambda s: float(np.exp(logpdf(np.array(s), np.array(v), *k))), 1e-9, u, limit=200)[0]
                self.assertAlmostEqual(area, float(h(np.array(u), np.array(v), *k)), places=4)

    def test_copula_choice(self):
        from scipy import stats
        rng = np.random.default_rng(5)
        z = rng.multivariate_normal([0, 0], [[1, 0.8], [0.8, 1]], 2000) / np.sqrt(rng.chisquare(4, 2000) / 4)[:, None]
        self.assertEqual(P.fit_copula(*stats.t.cdf(z, 4).T)[0], "Student-t")
        w, v = rng.random(2000), rng.random(2000)
        u = (v**-3.0 * (w ** (-3 / 4) - 1) + 1) ** (-1 / 3)         # Clayton, theta = 3
        self.assertEqual(P.fit_copula(u, v)[0], "Clayton")

    def test_cointegration_tests(self):
        rng = np.random.default_rng(6)
        walk = lambda: np.cumsum(rng.normal(rng.choice([0.6, 1.0]), 1, 250))      # both tables are made for series with drift
        eg = tr = 0
        for _ in range(600):
            y, x = walk(), walk()
            y0, x0 = np.cumsum(rng.normal(0, 1, (2, 250)), axis=1)
            c, g = P.hedge(y0, x0)
            eg += P.adf_t(y0 - c - g * x0) < P.ADF_CRITICAL
            tr += P.johansen_trace(y, x) > P.TRACE_CRITICAL
        self.assertAlmostEqual(eg / 600, 0.05, delta=0.03)
        self.assertAlmostEqual(tr / 600, 0.10, delta=0.05)           # 13.43 is the 90 % value of this statistic
        hit = sum(P.screened(*np.log(related(rng, 250, 6)), "both") for _ in range(60))
        self.assertGreater(hit, 45)

    def test_kalman_follows_a_changing_slope(self):
        rng = np.random.default_rng(7)
        x = np.cumsum(rng.normal(0, 0.01, 1000))
        beta = np.r_[np.full(500, 1.0), np.full(500, 1.6)]
        y = beta * (x - x[500]) + rng.normal(0, 0.002, 1000)
        z, g, _ = P.kalman(y, x - x[500], 0.98)
        self.assertAlmostEqual(g[480], 1.0, delta=0.1)
        self.assertAlmostEqual(g[-1], 1.6, delta=0.1)
        self.assertAlmostEqual(np.std(z[100:480]), 1.0, delta=0.2)
        self.assertEqual(P.fitted_discount(*(np.log(related(rng, 250, 3))[::-1])) in P.GRID, True)

    def test_swap_units(self):
        fx = from_spec("E", {"swap_mode": 1, "swap_long": -7.43, "swap_short": 0, "swap_triple_day": 3, "point": 1e-5, "contract": 1e5, "bid": 1.07}, 17)
        self.assertAlmostEqual(fx.swap_long * 365, -7.43e-5 / 1.07 * 365)
        ix = from_spec("U", {"swap_mode": 3, "swap_long": -6.14, "swap_short": 0, "swap_triple_day": 5, "point": 0.01, "contract": 1, "bid": 27996.0}, 210)
        self.assertAlmostEqual(ix.swap_long * 365, -0.080, places=3)
        self.assertEqual((fx.triple_weekday, ix.triple_weekday), (2, 4))


if __name__ == "__main__":
    unittest.main()
