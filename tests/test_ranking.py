import unittest

import numpy as np
import pandas as pd

from hqte.backtest.basket import Panel, panel, simulate
from hqte.backtest.pairs import PairMarket
from hqte.stats.metrics import newey_west
from hqte.strategies.ranking import index_residual, momentum, residual_score, reversal, top_and_bottom, week_ends


def flat_panel(close, day=None, half=0.0, long=0.0, short=0.0):
    n, m = close.shape
    day = pd.bdate_range("2015-01-01", periods=n) if day is None else day
    return Panel(day, close, np.vstack([close[:-1], np.full(m, np.nan)]), np.full((n, m), half), np.ones((n, m)), np.full(m, long), np.full(m, short), [str(i) for i in range(m)])


def walks(rng, n=1500, m=19, drift=None):
    common = rng.normal(0, 0.003, (n, 1)) * rng.uniform(0.3, 1.5, m)
    own = rng.standard_t(4, (n, m)) / 2**0.5 * rng.uniform(0.002, 0.008, m)
    return np.exp(np.cumsum(common + own + (0 if drift is None else drift), axis=0))


def hourly(price, day0="2024-01-01"):
    t = pd.date_range(day0, periods=len(price) * 2, freq="h")
    t = t[t.dayofweek < 5][: len(price)]
    s = t.values.astype("datetime64[s]").astype("int64")
    p = np.asarray(price, float)
    return pd.DataFrame({"opened_at": s - 7200, "closed_at": s + 1400, "server_time": s, "day": pd.to_datetime(s // 86400 * 86400, unit="s"), "open": p, "high": p, "low": p, "close": p, "spread": 0.0})


class TestRanking(unittest.TestCase):
    def test_accounting_by_hand_with_an_inverted_pair(self):
        # USDXXX falls from 10 to 8 within day 4 after the fill hour: the foreign currency gains 25 %
        p = np.full(24 * 6, 10.0)
        p[24 * 3 + 12:] = 8.0
        m = PairMarket("USDXXX.Z", 0.001, 20, 10.0, -0.0003, -0.0001, 2)      # spread 0.2 %, triple swap on Wednesday
        q = panel({"USDXXX.Z": (hourly(p), m)}, "USDXXX.Z")
        np.testing.assert_allclose(q.close[:, 0], [0.1, 0.1, 0.1, 0.125, 0.125, 0.125])
        W = np.full((6, 1), np.nan)
        W[1], W[4] = 1.0, 0.0                                                 # decided Tuesday, bought Wednesday 10:00; closed next Monday 10:00
        r = simulate(q, W, 0, 6)
        self.assertAlmostEqual(r["gross"].sum(), 0.25)
        self.assertAlmostEqual(r["cost"].sum(), -0.001 * (1 + 1.25))
        # nights Wed x3, Thu, Fri; owning XXX = selling USDXXX pays 1 bp; value 1.0 at the first of these fills, 1.25 afterwards
        self.assertAlmostEqual(r["swap"].sum(), -0.0001 * (3 * 1.0 + 1.25 + 1.25))
        W[1] = -1.0
        r = simulate(q, W, 0, 6)
        self.assertAlmostEqual(r["gross"].sum(), -0.25)
        self.assertAlmostEqual(r["swap"].sum(), -0.0003 * (3 * 1.0 + 1.25 + 1.25))

    def test_an_unchanged_position_is_not_traded_again(self):
        c = np.ones((40, 7))
        W = np.full((40, 7), np.nan)
        W[5] = W[20] = np.r_[1, -1, np.zeros(5)]
        r = simulate(flat_panel(c, half=0.001), W, 0, 40)
        self.assertAlmostEqual(r["traded"].sum(), 4.0)
        self.assertAlmostEqual(r["cost"].sum(), -0.004)

    def test_a_missing_price_delays_the_order_by_one_day(self):
        c = np.ones((10, 7))
        c[6:, 0], c[8:, 0] = 1.05, 1.1
        p = flat_panel(c)
        p.fill[5, 0] = np.nan                                            # the order to close waits one day, the price is 1.05 then
        W = np.full((10, 7), np.nan)
        W[2], W[5] = np.r_[1.0, np.zeros(6)], np.zeros(7)
        r = simulate(p, W, 0, 10)
        self.assertAlmostEqual(r["net"].sum(), 0.05)
        self.assertAlmostEqual(r["traded"].sum(), 2.05)

    def test_no_lookahead(self):
        c = walks(np.random.default_rng(1), 1100)
        day = pd.bdate_range("2015-01-01", periods=1100)
        rules = {"momentum": lambda c, d: momentum(c, d, 3), "monthly residual": lambda c, d: reversal(c, d, "month", True, 36), "weekly": lambda c, d: reversal(c, d, "week", False, 52),
                 "weekly residual": lambda c, d: reversal(c, d, "week", True, 52), "index": lambda c, d: index_residual(c[:, :2], d)}
        for name, f in rules.items():
            full = f(c, day)
            self.assertTrue(np.isfinite(full).any(), name)
            for cut in (300, 777, 901, 1000, 1057):
                np.testing.assert_array_equal(f(c[:cut], day[:cut]), full[:cut], name)

    def test_sorting(self):
        w = top_and_bottom(np.arange(19.0))
        self.assertEqual((w > 0).sum(), 3)
        np.testing.assert_allclose(w[-3:], 1 / 3)
        np.testing.assert_allclose(w[:3], -1 / 3)
        self.assertIsNone(top_and_bottom(np.r_[np.arange(5.0), np.nan]))
        self.assertAlmostEqual(np.abs(np.nan_to_num(w)).sum(), 2)

    def test_residual_equals_a_regression(self):
        r = np.random.default_rng(3).normal(0, 0.01, (36, 8))
        X = np.column_stack([np.ones(36), r.mean(1)])
        e = r - X @ np.linalg.lstsq(X, r, rcond=None)[0]
        np.testing.assert_allclose(residual_score(r, 36), e[-1] / np.sqrt((e**2).sum(0) / 34))

    def test_weeks(self):
        d = pd.bdate_range("2024-01-01", periods=30).delete(9)          # one Friday missing
        self.assertEqual([str(x.date()) for x in d[week_ends(d)]], ["2024-01-05", "2024-01-15", "2024-01-19", "2024-01-26", "2024-02-02", "2024-02-09"])

    def test_planted_effects_are_found_with_the_right_sign(self):
        rng = np.random.default_rng(4)
        day = pd.bdate_range("2005-01-03", periods=2600)
        month = np.cumsum(np.append(True, day[1:].to_period("M") != day[:-1].to_period("M")))
        own = rng.normal(0, 1, (month[-1] + 2, 19))
        for sign in (1, -1):                                             # a month's own drift carries over with this sign
            d = 0.0006 * (own[month] + sign * own[month - 1])
            c = walks(rng, 2600, drift=d)
            p = flat_panel(c, day)
            a = newey_west(simulate(p, momentum(c, day, 1), 800, 2600)["net"])["t"]
            full = simulate(flat_panel(c, day, 0.001, -1e-5, -2e-5), momentum(c, day, 1), 800, 2600)
            self.assertAlmostEqual(full["own"].sum(), full["net"].sum())
            b = newey_west(simulate(p, reversal(c, day, "month", True, 36), 800, 2600)["net"])["t"]
            self.assertGreater(a * sign, 2)
            self.assertLess(b * sign, -2)


if __name__ == "__main__":
    unittest.main()
