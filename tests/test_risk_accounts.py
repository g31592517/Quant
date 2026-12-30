import unittest
from types import SimpleNamespace

import numpy as np

from hqte.risk.manager import DAY, Profile, config
from hqte.risk.simulate import Costs, Policy, account
from hqte.risk.sizing import FORMS, Basis, Volume

P = Profile("T", "test", 0.01, 0.02, 0.03, 0.05, 0.10)
MONDAY, RULES, SAME = 4 * DAY, config()["rules"], lambda t: np.asarray(t)


def deal(k, results, hours=3, start=None, rule="A2 x", strategy="A2", loss=100.0, spread=0.0, swap=0.0, rolls=False, symbols=("EURUSD.Z",), share=1.0, parent=None):
    """A setup that loses or wins `results` USD per lot in equal steps; opened at hour k after Monday."""
    t0 = MONDAY + int(k * 3600) if start is None else start
    n = len(symbols)
    h = t0 + 3600 * np.arange(1, hours + 1)
    path = np.tile(results * np.arange(1, hours + 1) / hours, (n, 1))
    i = f"{rule}|{t0}|{'/'.join(symbols)}|{hours}"
    return SimpleNamespace(id=i, parent=parent or i, share=share, rule=rule, strategy=strategy, kind="stop", decided=t0 - 1, opened=t0, closed=int(h[-1]), symbols=symbols, side=np.ones(n, int), lots1=np.ones(n), value=np.full(n, 100_000.0), basis=Basis("stop", loss=loss * n), hours=h,
                           path=path, swap=np.full((n, hours), swap), open_cost=np.full(n, spread), close_cost=np.zeros(n), gross=np.full(n, float(results)), swap_all=np.full(n, swap), rolls=rolls, entry="", exit="")


def play(deals, start=1000.0, form="no volume limits", policy=Policy(), costs=Costs(), **kw):
    return account(deals, P, start, FORMS[form], {"EURUSD.Z": Volume(0.01, 0.01, 60), "GBPUSD.Z": Volume(0.01, 0.01, 60)}, RULES, SAME, costs, policy, margin=lambda s: 0.0001, **kw)


class TestAccounts(unittest.TestCase):
    def test_budget_grows_and_shrinks_with_the_equity(self):
        x = play([deal(0, 200), deal(200, 200), deal(400, -100)])        # +2R, +2R, -1R at 1 % risk
        self.assertAlmostEqual(x["end"], 1000 * 1.02 * 1.02 * 0.99)
        self.assertAlmostEqual(x["r_net"], 1.0)
        self.assertEqual((x["wins"], x["losses"], x["orders"]), (2, 1, 3))

    def test_costs_and_minimum_volume(self):
        x = play([deal(0, 200, spread=10, swap=-20)])
        self.assertAlmostEqual(x["net"], 0.1 * (200 - 10 - 20))
        self.assertAlmostEqual(x["spread"] + x["swap"], -3.0)
        x = play([deal(0, 200, spread=10, swap=-20)], costs=Costs(2.0, 1.5, 7.0))
        self.assertAlmostEqual(x["net"], 0.1 * (200 - 20 - 30 - 7))
        self.assertEqual(play([deal(0, 200)], start=50, form="standard")["reasons"], {"smallest volume above the budget": 1})      # 0.50 USD against 1 USD per 0.01 lot
        x = play([deal(0, 200)], start=50, form="cent")
        self.assertAlmostEqual(x["net"], 0.005 * 200)

    def test_daily_limit_blocks_until_the_next_server_day(self):
        x = play([deal(0, -320), deal(5, 100), deal(24, 100)])          # -3.2 % on Monday
        self.assertEqual((x["reasons"], x["setups"], x["day_hits"]), ({"daily limit": 1}, 2, 1))
        floating = play([deal(0, -320, hours=30), deal(29, 100, symbols=("GBPUSD.Z",))])     # -3.2 % is reached on Tuesday, but Tuesday began at -2.6 %
        self.assertEqual((floating["reasons"], floating["setups"]), ({"(reduced, still opened)": 1}, 2))       # the equity is lower, so the open risk of the first leaves a little less than a full budget

    def test_largest_fall_stays_closed_and_only_a_review_opens(self):
        deals = [deal(200 * k, -300) for k in range(6)] + [deal(200 * k, 300) for k in range(6, 30)]
        x = play(deals)
        self.assertEqual((x["setups"], x["reasons"]), (4, {"largest fall reached": 26}))
        self.assertGreater(x["drawdown_equity"], 0.10)
        y = play(deals, policy=Policy("review", review_days=91))
        self.assertGreater(y["setups"], 4)
        z = play(deals, policy=Policy("no limits", limits=False))
        self.assertEqual((z["setups"], z["reasons"]), (30, {}))

    def test_open_risk_and_shares(self):
        d = [deal(k, 100, hours=50, rule=f"A2 {k}", strategy=s) for k, s in enumerate(("A1", "A1", "B5"))]
        self.assertEqual((play(d)["reasons"], play(d)["setups"]), ({"open risk used up": 1}, 2))
        x = play(d, shares={"A1": 0.5, "B5": 0.5})
        self.assertEqual((x["reasons"], x["setups"]), ({"open risk used up": 1}, 2))
        self.assertAlmostEqual(x["open_risk_max"], 0.02, places=4)

    def test_continuing_legs_are_not_paid_twice(self):
        a, b = deal(0, 100, rolls=True, spread=10), deal(3, 100, rolls=True, spread=10)
        a.close_cost = b.close_cost = np.array([10.0])
        x = play([a, b])
        first, second = 0.1, (1000 + 0.1 * (100 - 20)) * 0.01 / 100
        self.assertAlmostEqual(x["net"], first * 80 + second * 80 + first * 20)
        self.assertAlmostEqual(-x["spread"], 20 * second)               # opened once with 10, closed once with 10, plus the small increase

    def test_reduced_risk_after_losses_never_more(self):
        deals = [deal(200 * k, -50) for k in range(3)] + [deal(600, 100), deal(800, 100)]
        x = play(deals, policy=Policy("halve", halve_after=3, halve_to=0.5), ledger=True)
        share = [r["budget"] / e for r, e in zip(x["ledger"], [1000, 995, 990.025, 985.074875, 990.000249375])]
        np.testing.assert_allclose(share, [0.01, 0.01, 0.01, 0.005, 0.01], rtol=1e-6)
        x = play(deals, policy=Policy("pause", pause_after=3, pause_days=9))
        self.assertEqual(x["reasons"], {"pause after losses": 1})
        x = play(deals, policy=Policy("scaled", scaled_floor=0.25), ledger=True)
        self.assertLess(x["ledger"][2]["budget"], 990.025 * 0.01)

    def test_books_of_one_parent_share_a_budget(self):
        x = play([deal(0, -100, share=0.5, parent="p"), deal(0, -100, share=0.5, parent="p", hours=9)])
        self.assertEqual((x["setups"], x["losses"], round(x["r_net"], 9)), (1, 1, -1.0))
        self.assertAlmostEqual(x["net"], -10.0)

    def test_later_setups_do_not_change_earlier_decisions(self):
        rng = np.random.default_rng(4)
        d = [deal(60 * k, rng.normal(0, 150), hours=int(rng.integers(2, 90)), rule=f"r{k % 3}") for k in range(60)]
        whole = play(d, ledger=True)["ledger"]
        part = play(d[:30], ledger=True)["ledger"]
        early = lambda rows: {r["id"]: (r["status"], round(r["budget"], 9)) for r in rows}
        a, b = early(part), early(whole)
        self.assertEqual({k: b[k] for k in a}, a)


if __name__ == "__main__":
    unittest.main()
