import unittest
from dataclasses import replace

import numpy as np
import pandas as pd

from hqte.backtest.engine import run
from hqte.costs.model import FREE, INSTRUMENTS, unlimited
from hqte.stats.metrics import newey_west
from hqte.strategies.tsmom import CONFIGS, decide, ex_ante_vol, month_ends, paper_returns
from tests.helpers import make_bars, walk

GOLD = replace(unlimited(INSTRUMENTS["XAUUSD"]), first_hour=0)


def business(ohlc, start="2010-01-01"):
    """Daily bars on weekdays only."""
    b = make_bars(ohlc, start)
    day = pd.bdate_range(start, periods=len(b))
    t = day.values.astype("datetime64[s]").astype("int64")
    return b.assign(day=day, opened_at=t, server_time=t, closed_at=t + 86400)


class TestTsmom(unittest.TestCase):
    def setUp(self):
        self.d = business(walk(np.random.default_rng(3), 900, 0.01))

    def test_no_lookahead(self):
        for cfg in CONFIGS:
            full = decide(self.d, cfg)
            for cut in range(1, 900, 13):
                pd.testing.assert_frame_equal(decide(self.d.iloc[:cut], cfg), full.iloc[:cut])

    def test_month_ends_once_a_month_also_with_a_missing_last_day(self):
        full = month_ends(self.d.day)
        self.assertEqual(set(self.d.day[full].dt.to_period("M").value_counts()), {1})
        last = np.flatnonzero(full)[3]
        gap = self.d.drop(index=last).reset_index(drop=True)
        e = month_ends(gap.day)
        self.assertEqual(e.sum(), full.sum())
        self.assertEqual(gap.day[np.flatnonzero(e)[3]], self.d.day[last + 1])

    def test_each_month_appears_once_in_the_paper_form(self):
        gap = self.d.drop(index=np.flatnonzero(month_ends(self.d.day))[[5, 11, 20]]).reset_index(drop=True)
        a, b = paper_returns(self.d, CONFIGS[2]).month, paper_returns(gap, CONFIGS[2]).month
        self.assertEqual(a.tolist(), b.tolist())
        self.assertTrue(b.is_unique)

    def test_volatility_is_the_papers_formula(self):
        r, w = self.d.close.pct_change().dropna().to_numpy()[::-1], (60 / 61) ** np.arange(899)
        w /= w.sum()
        want = np.sqrt(np.sum(w * (r - np.sum(w * r)) ** 2))
        self.assertAlmostEqual(ex_ante_vol(self.d.close, 60).iloc[-1], want, places=12)

    def test_side_size_and_monthly_holding(self):
        cfg = CONFIGS[2]
        tr = run(self.d, decide(self.d, cfg), GOLD, FREE).trades
        c = self.d.close[month_ends(self.d.day)].to_numpy()
        want = np.sign(c[3:] / c[:-3] - 1)
        self.assertEqual(tr.direction.tolist(), want[-len(tr):].tolist())
        self.assertTrue(tr.days[tr.exit_reason == "signal"].between(27, 34).all())
        np.testing.assert_allclose(tr.risk_usd / 100_000, 0.005, rtol=0.35)

    def test_engine_and_paper_form_agree_without_costs_and_stop(self):
        cfg = replace(CONFIGS[0], stop_sigma=1e4)
        res = run(self.d, decide(self.d, cfg), GOLD, FREE, risk=0.5)
        p = paper_returns(self.d, cfg)
        r = res.trades.r.to_numpy()[: len(p)] * 1e4   # result in daily volatilities
        np.testing.assert_allclose(r, (p.side * p.scaled).to_numpy() * np.sqrt(261), rtol=0.02, atol=0.02)

    def test_finds_momentum_and_rejects_reversal(self):
        for sign in (1, -1):
            rng = np.random.default_rng(8)
            parts, p, drift = [], 1000.0, 0.0015
            for k in range(20):
                w = walk(rng, 500, 0.01, drift * (-1) ** k, p) if sign > 0 else walk(rng, 21 * 8, 0.01, drift * (-1) ** k, p)
                parts.append(w)
                p = w[-1, 3]
            t = newey_west(paper_returns(business(np.vstack(parts), "1980-01-01"), CONFIGS[0]).tsmom, 3)["t"]
            self.assertGreater(t * sign, 2)


if __name__ == "__main__":
    unittest.main()
