import unittest
from dataclasses import replace

import numpy as np
import pandas as pd

from hqte.backtest.engine import nights, run
from hqte.costs.model import FREE, INSTRUMENTS, Costs, unlimited
from hqte.stats.metrics import trade_metrics
from hqte.strategies.trend import CONFIGS, decide
from tests.helpers import daily_of, make_bars, walk

GOLD = replace(INSTRUMENTS["XAUUSD"], first_hour=0)
FLAT = Costs(scale_to_price=False)


def decisions(bars, rows):
    d = pd.DataFrame({"closed_at": bars.closed_at, "entry": 0, "exit_long": False, "exit_short": False, "stop_distance": 10.0})
    for i, kv in rows.items():
        for k, v in kv.items():
            d.loc[i, k] = v
    return d


class TestFills(unittest.TestCase):
    # Tuesday 2 January 2024 first; spread 35 points = 0.35
    BARS = make_bars([[100, 101, 99, 100], [102, 104, 101, 103], [105, 106, 104, 105], [104, 107, 103, 106]], "2024-01-02", spread=35)

    def one(self, rows, bars=None, **kw):
        bars = self.BARS if bars is None else bars
        return run(bars, decisions(bars, rows), GOLD, FLAT, fixed_lots=1.0, **kw).trades.iloc[0]

    def test_long_buys_ask_sells_bid_with_swap(self):
        x = self.one({0: {"entry": 1}, 1: {"exit_long": True}})
        self.assertAlmostEqual(x.fill, 102.35)      # next open + spread, not the close of the decision bar
        self.assertAlmostEqual(x.exit, 105.0)
        self.assertAlmostEqual(x.swap, -65.66 * 3)  # held over Wednesday's midnight: triple; 1 lot, 0.01 x 100 oz = 1 USD a point
        self.assertAlmostEqual(x.net, 265 - 196.98)
        self.assertAlmostEqual(x.gross + x.spread_cost + x.swap + x.slippage + x.commission, x.net)

    def test_short_sells_bid_buys_ask(self):
        x = self.one({0: {"entry": -1}, 1: {"exit_short": True}})
        self.assertAlmostEqual(x.fill, 102.0)
        self.assertAlmostEqual(x.exit, 105.35)
        self.assertAlmostEqual(x.net, -335)

    def test_short_stop_triggers_on_ask(self):
        x = self.one({0: {"entry": -1, "stop_distance": 2.2}})  # stop 104.20: bid high 104, ask high 104.35
        self.assertEqual(x.exit_reason, "stop")
        self.assertAlmostEqual(x.exit, 104.2)

    def test_gap_through_stop_fills_at_open(self):
        b = make_bars([[100, 101, 99, 100], [100, 101, 99, 100], [90, 91, 89, 90]], "2024-01-02", spread=35)
        x = self.one({0: {"entry": 1, "stop_distance": 5}}, b)
        self.assertAlmostEqual(x.exit, 90.0)
        self.assertLess(x.r, -1)

    def test_costs_scale_with_the_price(self):
        year = lambda k: GOLD.swap_usd(1, 1.0, k, 365) / (k * 100)
        self.assertAlmostEqual(year(1400.0), year(3633.83))         # the same share of the position's value
        self.assertAlmostEqual(year(3633.83), -0.06595, places=4)
        b = make_bars([[1816.915] * 4] * 3, "2024-01-02", spread=5)  # half the reference price: floor 17.5 points
        x = run(b, decisions(b, {0: {"entry": 1}}), GOLD, fixed_lots=1.0).trades.iloc[0]
        self.assertAlmostEqual(x.fill, 1816.915 + 0.175)

    def test_waits_for_the_opening_hour(self):
        b = make_bars([[100 + k, 101 + k, 99 + k, 100 + k] for k in range(5)], "2024-01-02 22:00", 3600, spread=0)
        d = decisions(b, {1: {"entry": 1}}).iloc[[1]]                # decided at midnight; bars at 00:00 and 01:00
        self.assertAlmostEqual(run(b, d, GOLD, FREE, fixed_lots=1.0).trades.iloc[0].fill, 102.0)
        self.assertAlmostEqual(run(b, d, INSTRUMENTS["XAUUSD"], FREE, fixed_lots=1.0).trades.iloc[0].fill, 103.0)

    def test_swap_nights(self):
        t = pd.date_range("2024-01-01", periods=9, freq="D").astype("int64").to_numpy() // 10**9 if False else \
            (pd.Timestamp("2024-01-01").timestamp() + np.arange(9) * 86400).astype("int64")
        self.assertEqual(nights(t, 2).tolist(), [0, 1, 1, 3, 1, 1, 0, 0, 1])
        self.assertEqual(nights(t[[0, 7]], 4).tolist(), [0, 7])  # one week = 7 nights

    def test_yen_result_in_dollars(self):
        b = make_bars([[150, 151, 149, 150]] * 2 + [[151, 152, 150, 151]] * 2, "2024-01-02", spread=0)
        i = INSTRUMENTS["USDJPY.Z"]
        x = run(b, decisions(b, {0: {"entry": 1}, 1: {"exit_long": True}}), i, FREE, fixed_lots=1.0).trades.iloc[0]
        self.assertAlmostEqual(x.net, 100_000 / 151)

    def test_never_risks_more_than_planned(self):
        r = run(self.BARS, decisions(self.BARS, {0: {"entry": 1}}), GOLD, FLAT, risk=0.005).trades.iloc[0]
        self.assertLessEqual(r.risk_usd, 500.0)
        self.assertGreater(r.risk_usd, 480.0)


class TestIdentities(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b = make_bars(walk(np.random.default_rng(3), 1500, 0.012), "2018-01-01", spread=35)
        cls.b, cls.d = b, decide(daily_of(b), CONFIGS[2])

    def test_expectancy_times_trades_is_net_and_equity(self):
        r = run(self.b, self.d, GOLD)
        m = trade_metrics(r.trades)
        self.assertGreater(m["trades"], 30)
        self.assertAlmostEqual(m["expectancy"] * m["trades"], m["net"], places=5)
        self.assertAlmostEqual(r.daily.iloc[-1] - 100_000, m["net"], places=5)
        self.assertAlmostEqual(m["gross"] + m["spread_cost"] + m["swap"], m["net"], places=5)

    def test_costs_reduce_by_the_calculated_amount(self):
        # wide stop, so that the spread cannot change which trades happen
        d = self.d.assign(stop_distance=1e5)
        free, paid = (run(self.b, d, GOLD, c, fixed_lots=1.0).trades for c in (FREE, Costs(swap_x=0, scale_to_price=False)))
        self.assertEqual(free.opened_at.tolist(), paid.opened_at.tolist())
        self.assertAlmostEqual(free.net.sum() - paid.net.sum(), 0.35 * 100 * len(free), places=5)

    def test_period_limits(self):
        s, e = (int(pd.Timestamp(x).timestamp()) for x in ("2019-01-01", "2020-01-01"))
        t = run(self.b, self.d, GOLD, start=s, end=e).trades
        self.assertGreaterEqual(t.decided_at.min(), s)
        self.assertLessEqual(t.closed_at.max(), e)


if __name__ == "__main__":
    unittest.main()
