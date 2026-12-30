import tempfile
import unittest
from pathlib import Path

import numpy as np

from hqte.execution.engine import ExecutionEngine, ParentSetup, SimBroker
from hqte.risk.manager import DAY, Profile, RiskManager, config, currencies, profiles, week_of
from hqte.risk.sizing import FORMS, Basis, Volume, size

MONDAY = 4 * DAY            # 5 January 1970
LOT = Volume(0.01, 0.01, 60)


class TestProfiles(unittest.TestCase):
    def test_values_as_instructed(self):
        want = {"A": (0.25, 0.5, 0.75, 1.5, 4), "B": (0.5, 1, 1.5, 3, 6), "C": (0.75, 1.5, 2.25, 4.5, 8), "D": (1, 2, 3, 5, 10)}
        got = {k: tuple(round(100 * v, 6) for v in (p.risk_per_setup, p.open_risk, p.daily_loss, p.weekly_loss, p.drawdown)) for k, p in profiles().items()}
        self.assertEqual(got, want)
        self.assertEqual(config()["accounts"]["start_usd"], [10, 20, 30, 40, 50])
        self.assertFalse(config()["execution"]["enabled"])

    def test_budget_follows_equity(self):
        for start, budget in ((10, 0.05), (20, 0.10), (50, 0.25)):
            self.assertAlmostEqual(RiskManager(profiles()["B"], start).approve("x", "A2").budget, budget)
        m = RiskManager(profiles()["B"], 20)
        m.observe(MONDAY, 40)
        self.assertAlmostEqual(m.approve("x", "A2").budget, 0.20)
        with self.assertRaises(ValueError):
            m.approve("y", "A2", factor=1.5)

    def test_percentages_only_in_the_config(self):
        root = Path(__file__).resolve().parents[1]
        for f in [*(root / "hqte").rglob("*.py"), *(root / "scripts").glob("rp_*.py")]:
            self.assertNotIn("0.0075", f.read_text(encoding="utf-8"), f)


class TestLimits(unittest.TestCase):
    def setUp(self):
        self.p = Profile("T", "test", 0.01, 0.02, 0.03, 0.05, 0.10)

    def test_day_week_and_fall(self):
        m = RiskManager(self.p, 100)
        m.observe([MONDAY, MONDAY + 3600], [100, 97.01])
        self.assertEqual(m.approve("a", "X").status, "approved")
        m.observe(MONDAY + 7200, 97.0)                     # exactly 3 % below the start of the day
        self.assertEqual(m.approve("a", "X").reason, "daily limit")
        m.observe(MONDAY + 10800, 99.0)                    # recovery does not lift it
        self.assertEqual(m.blocked(), "daily limit")
        m.observe(MONDAY + DAY, 99.0)
        self.assertEqual(m.blocked(), "")
        m.observe(MONDAY + DAY + 60, 95.0)                 # both: 4 % in a day, 5 % in the week
        self.assertEqual(m.blocked(), "weekly limit")
        m.observe(MONDAY + 2 * DAY, 95.0)
        self.assertEqual(m.blocked(), "weekly limit")
        m.observe(MONDAY + 7 * DAY, 95.0)
        self.assertEqual(m.blocked(), "")
        m.observe(MONDAY + 8 * DAY, 90.0)
        m.observe(MONDAY + 30 * DAY, 120.0)                # stays closed although the equity recovered
        self.assertEqual(m.blocked(), "largest fall reached")
        self.assertEqual((m.state.day_hits, m.state.week_hits, m.state.drawdown_hits), (3, 2, 1))
        with self.assertRaises(PermissionError):
            m.review(" ", 0)
        m.review("tester", MONDAY + 31 * DAY)
        self.assertEqual(m.blocked(), "")
        self.assertEqual(len(m.state.reviews), 1)

    def test_many_looks_at_once_equal_single_looks(self):
        rng = np.random.default_rng(2)
        for _ in range(60):
            t = MONDAY + np.sort(rng.choice(np.arange(0, 40 * DAY, 3600), 300, replace=False))
            e = 100 * np.exp(np.cumsum(rng.normal(0, 0.006, 300)))
            a, b = RiskManager(self.p, 100), RiskManager(self.p, 100)
            cuts = np.sort(rng.choice(np.arange(1, 300), 5, replace=False))
            for x, y in zip(np.split(t, cuts), np.split(e, cuts)):
                a.observe(x, y)
            for x, y in zip(t, e):
                b.observe(x, y)
            self.assertEqual({k: v if not isinstance(v, float) else round(v, 9) for k, v in vars(a.state).items()}, {k: v if not isinstance(v, float) else round(v, 9) for k, v in vars(b.state).items()})

    def test_open_risk_is_shared_and_not_lent(self):
        m = RiskManager(self.p, 100)
        m.opened("a", "A1", 1.0), m.opened("b", "B5", 0.6)
        d = m.approve("c", "A2")
        self.assertEqual((d.status, round(d.budget, 9)), ("reduced", 0.4))
        m.opened("c", "A2", 0.4)
        self.assertEqual(m.approve("d", "A3").reason, "open risk used up")
        m.closed("a")
        self.assertEqual(m.approve("d", "A3").status, "approved")
        s = RiskManager(self.p, 100, shares={"A1": 0.25, "A2": 0.25})
        self.assertAlmostEqual(s.approve("a", "A1").budget, 0.5)          # 25 % of the combined 2 %
        s.opened("a", "A1", 0.5)
        self.assertEqual(s.approve("b", "A1").reason, "open risk used up")   # A2 uses nothing, A1 still gets no more
        self.assertEqual(s.approve("b", "C8").reason, "open risk used up")   # a strategy without a share

    def test_restart_keeps_a_limit(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "state.json"
            m = RiskManager(self.p, 100, path=f)
            m.opened("a", "A1", 1.0)
            m.observe(MONDAY, 89)
            again = RiskManager(self.p, 5000, path=f)
            self.assertEqual(again.blocked(), "largest fall reached")
            self.assertEqual((again.state.equity, again.open_risk()), (89, 1.0))
            with self.assertRaises(ValueError):
                RiskManager(profiles()["D"], 100, path=f)

    def test_week_and_currencies(self):
        self.assertEqual(week_of(MONDAY // DAY) - week_of(MONDAY // DAY - 1), 1)
        m = RiskManager(self.p, 100)
        m.opened("a", "A1", 0.1, exposure={"EURUSD.Z": 50.0}), m.opened("b", "A2", 0.1, exposure={"GBPUSD.Z": 30.0, "USDJPY.Z": -10.0})
        x = m.exposure()
        self.assertEqual((x["gross"], x["currency"]["USD"]), (90.0, -90.0))
        self.assertEqual(currencies("USA100"), {"USA100": 1.0})


class TestSize(unittest.TestCase):
    def test_rounded_down_and_rejected(self):
        b = Basis("stop", loss=500.0)                     # 500 USD per lot
        s = size(17.4, np.array([1.0]), b, [LOT], 0.1)
        self.assertAlmostEqual(s.lots[0], 0.03)
        self.assertAlmostEqual(s.risk, 15.0)
        self.assertEqual(size(4.99, np.array([1.0]), b, [LOT], 0.1).reason, "smallest volume above the budget")
        self.assertTrue(size(5.0, np.array([1.0]), b, [LOT], 0.1).ok)
        self.assertAlmostEqual(size(0.1, np.array([1.0]), b, [FORMS["no volume limits"].volume(LOT)], 0.1).lots[0], 0.0002)

    def test_cent_account_is_the_same_money(self):
        c = FORMS["cent"]
        self.assertEqual((c.usd(1000), c.shown(10)), (10, 1000))        # 1,000 USC are 10 USD, not 1,000
        s = size(c.usd(1000) * 0.005, np.array([1.0]), Basis("stop", loss=500.0), [c.volume(LOT)], 0.1)
        self.assertAlmostEqual(s.lots[0], 0.0001)
        self.assertLessEqual(s.risk, 0.05)

    def test_legs_keep_their_ratio(self):
        b = Basis("limit", loss=1.0)
        self.assertEqual(size(1.0, np.array([0.010, 0.019]), b, [LOT, LOT], 0.1).reason, "rounding distorts the ratio of the legs")
        self.assertTrue(size(10.0, np.array([0.010, 0.019]), b, [LOT, LOT], 0.1).ok)

    def test_unmeasurable_risk_is_refused(self):
        for cov in (np.full((1, 1), np.nan), np.zeros((1, 1))):
            b = Basis("estimate", cov=cov, value=np.array([100_000.0]), cost=np.array([10.0]), horizon=1.0)
            self.assertEqual(size(1000.0, np.ones(1), b, [LOT], 0.1).reason, "risk cannot be measured")

    def test_estimate_by_hand_and_never_above_budget(self):
        cov = np.array([[1e-4, 0.9e-4], [0.9e-4, 1e-4]])
        b = Basis("estimate", cov=cov, value=np.array([100_000.0, -100_000.0]), cost=np.array([10.0, 10.0]), horizon=4.0)
        sd = 100_000 * np.sqrt(0.2e-4 * 4)
        self.assertAlmostEqual(b.of(np.ones(2), 1.0), 2.3378 * sd + 20)
        rng = np.random.default_rng(0)
        for _ in range(300):
            budget = rng.uniform(5, 80)
            s = size(budget, np.array([1.0, rng.uniform(0.5, 1.5)]), b, [LOT, LOT], 0.1)
            if s.ok:
                self.assertLessEqual(b.of(s.lots, 0), budget * (1 + 1e-6))


def setup(i="s1", legs=(("GBPUSD.Z", 1, 1.0), ("EURUSD.Z", -1, 0.8))):
    return ParentSetup(i, "B5", "B5 cointegration", "abc", 0, "next common open", "spread back at its mean", 10.0, 9.0, "limit", list(legs))


class TestExecution(unittest.TestCase):
    def engine(self, script=None, enabled=True, mode="simulation", demo=True):
        b = SimBroker({"GBPUSD.Z": 1.25, "EURUSD.Z": 1.05}, script, demo=demo)
        return ExecutionEngine(b, RiskManager(profiles()["D"], 1000), {"enabled": enabled, "mode": mode, "retries": 0}), b

    def test_off_by_default_and_never_live(self):
        b = SimBroker({"GBPUSD.Z": 1.25, "EURUSD.Z": 1.05})
        e = ExecutionEngine(b, RiskManager(profiles()["D"], 1000), config()["execution"])
        self.assertEqual(e.open(setup()).reason, "execution is switched off")
        self.assertEqual(b.sent, 0)
        self.assertEqual(self.engine(mode="demo", demo=False)[0].open(setup()).reason, "not a demo account")
        with self.assertRaises(PermissionError):
            self.engine(mode="live")

    def test_both_legs_then_close(self):
        e, b = self.engine()
        s = e.open(setup())
        self.assertEqual((s.status, s.position()), ("open", {"GBPUSD.Z": 1.0, "EURUSD.Z": -0.8}))
        self.assertEqual(e.risk.open_risk(), 9.0)
        self.assertEqual(e.reconcile(), [])
        e.open(setup())                                   # the same signal again
        self.assertEqual(b.sent, 2)
        self.assertEqual(e.close("s1", "spread back at its mean").status, "closed")
        self.assertEqual((b.positions(), e.risk.open_risk()), ({}, 0))
        self.assertEqual([o.order_id for o in s.orders], ["s1#0", "s1#1", "s1#2", "s1#3"])

    def test_first_leg_partial_cuts_the_second(self):
        e, _ = self.engine({"GBPUSD.Z": [0.5]})
        s = e.open(setup())
        self.assertEqual((s.status, s.position(), s.planned_risk), ("open", {"GBPUSD.Z": 0.5, "EURUSD.Z": -0.4}, 4.5))

    def test_second_leg_partial_cuts_the_first(self):
        e, _ = self.engine({"EURUSD.Z": [0.25]})
        s = e.open(setup())
        self.assertEqual((s.status, s.position()), ("open", {"GBPUSD.Z": 0.25, "EURUSD.Z": -0.2}))

    def test_second_leg_fails(self):
        e, b = self.engine({"EURUSD.Z": [0]})
        s = e.open(setup())
        self.assertEqual((s.status, b.positions(), e.risk.blocked()), ("unwound", {}, ""))

    def test_nothing_works_blocks_new_risk(self):
        e, b = self.engine({"EURUSD.Z": [0], "GBPUSD.Z": [1, 0]})
        s = e.open(setup())
        self.assertEqual((s.status, s.position()), ("unhedged", {"GBPUSD.Z": 1.0}))
        self.assertEqual(e.risk.blocked(), "emergency stop")
        self.assertEqual(e.open(setup("s2")).reason, "emergency stop")
        self.assertEqual(e.close("s1", "risk control", emergency=True).status, "closed")      # closing stays possible

    def test_one_leg_closes_only(self):
        e, _ = self.engine({"EURUSD.Z": [1, 0]})
        e.open(setup())
        self.assertEqual(e.close("s1", "signal").status, "unhedged")
        self.assertEqual(e.risk.blocked(), "emergency stop")

    def test_reconcile_finds_a_foreign_change(self):
        e, b = self.engine()
        e.open(setup())
        b.book["s1"]["EURUSD.Z"] = -0.1
        self.assertEqual(e.reconcile(), ["s1"])
        self.assertEqual(e.risk.blocked(), "emergency stop")

    def test_opposite_strategies_keep_their_identity(self):
        e, b = self.engine()
        e.open(setup("A2|1", (("EURUSD.Z", 1, 0.3),))), e.open(setup("C10|1", (("EURUSD.Z", -1, 0.3),)))
        self.assertEqual(b.positions(), {"A2|1": {"EURUSD.Z": 0.3}, "C10|1": {"EURUSD.Z": -0.3}})


if __name__ == "__main__":
    unittest.main()
