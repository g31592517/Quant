import unittest

import numpy as np
import pandas as pd

from hqte.portfolio import allocate as al
from hqte.portfolio.analysis import curve_metrics, monte_carlo_drawdown, sharpe_gain, walk_forward


def data(n=900, k=4, seed=5):
    rng = np.random.default_rng(seed)
    days = pd.bdate_range("2019-01-01", periods=n)
    r = pd.DataFrame(rng.normal(0, 1, (n, k)) @ np.linalg.cholesky(0.5 * np.eye(k) + 0.5).T * [0.002, 0.01, 0.004, 0.006], days, list("abcd"))
    r.iloc[:200, 3] = np.nan
    return r, rng


class TestAllocation(unittest.TestCase):
    def test_later_results_change_no_weight_and_no_result(self):
        r, rng = data()
        cube, half = rng.normal(0, 0.3, (len(r), 4, 3)), np.full(3, 1e-4)
        for method in ("EC", "ER", "IV", "CA"):
            whole = al.simulate(r, al.weights(r, method), cube, half)
            for cut in (400, 633):
                spoiled = r.copy()
                spoiled.iloc[cut:] = rng.normal(0.01, 0.05, (len(r) - cut, 4))
                s = al.simulate(spoiled, al.weights(spoiled, method), np.where(np.arange(len(r))[:, None, None] < cut, cube, 9.0), half)
                np.testing.assert_allclose(s["net"].to_numpy()[:cut], whole["net"].to_numpy()[:cut], atol=1e-14)
                np.testing.assert_allclose(s["factors"].to_numpy()[:cut + 1], whole["factors"].to_numpy()[:cut + 1], atol=1e-12)     # the factor of the first spoiled day is already fixed

    def test_regime_choice_uses_the_past(self):
        from scripts.m5_portfolios import keep_table
        r, rng = data()
        r.columns = ["A1", "B6", "C10", "C10f"]
        names = ("six markets", "pair markets", "currencies", "five indices")
        make = lambda seed: pd.concat({n: pd.DataFrame({"trend": np.random.default_rng(seed + i).choice(["trending", "ranging"], len(r))}, r.index) for i, n in enumerate(names)}, names=["universe", "day"])
        states, other = make(1), make(50)
        for method in ("RG1", "RG2"):
            whole = keep_table(r, method, states)
            self.assertTrue(whole.any().any() and not whole.all().all())
            for cut in (400, 633):
                late = states.index.get_level_values(1) >= r.index[cut]
                s2, r2 = states.copy(), r.copy()
                s2.loc[late, "trend"] = other.trend[late]
                r2.iloc[cut:] = 0.05
                n = whole.index <= r.index[cut]
                pd.testing.assert_frame_equal(keep_table(r2, method, s2)[n], whole[n])

    def test_equal_risk_contributions(self):
        cov = np.array([[0.04, 0.01, 0.0], [0.01, 0.09, 0.02], [0.0, 0.02, 0.16]])
        w = al.erc_weights(cov)
        c = w * (cov @ w)
        np.testing.assert_allclose(c, c.mean(), rtol=1e-6)

    def test_negative_correlation_is_not_trusted(self):
        x = pd.DataFrame({"a": [1.0, -1, 2, -2], "b": [-1.0, 1, -2, 2], "c": [1.0, -1, 2, -2]})
        c = al.distrusted_cov(x, pd.Series(1.0, list("abc")))
        self.assertAlmostEqual(c[0, 1], 0.0)
        self.assertAlmostEqual(c[0, 2], 0.5)

    def test_limits_and_resizing_by_hand(self):
        days = pd.bdate_range("2024-01-01", periods=4)
        r = pd.DataFrame({"a": [0.0, 0.01, 0.01, 0.01]}, days)
        w = pd.DataFrame({"a": [2.0]}, days[:1])
        cube = np.full((4, 1, 1), 1.0)
        s = al.simulate(r, w, cube, np.array([0.001]), gross_cap=1.0, net_cap=9.0)
        # evening of day 1: position 1 x factor 2 is above the limit of 1, so the factor is halved from day 2 on and one unit is sold for half a spread
        np.testing.assert_allclose(s["factors"].a, [2, 1, 1, 1])
        np.testing.assert_allclose(s["net"], [0.0, 0.01 - 0.001, 0.01, 0.01])

    def test_parts_add_up(self):
        r, rng = data()
        s = al.simulate(r, al.weights(r, "CA"), rng.normal(0, 1, (len(r), 4, 2)), np.full(2, 1e-4))
        np.testing.assert_allclose(s["parts"].sum(axis=1), s["net"], atol=1e-14)


class TestAnalysis(unittest.TestCase):
    def test_curve_by_hand(self):
        m = curve_metrics(pd.Series([0.1, -0.5, 0.2]))
        self.assertAlmostEqual(m["return"], 1.1 * 0.5 * 1.2 - 1)
        self.assertAlmostEqual(m["max_drawdown"], 0.5)

    def test_walk_forward_uses_the_past(self):
        r, _ = data()
        a, chosen = walk_forward(r[["a", "b"]], 2020)
        for y, c in chosen.items():
            past = r[r.index.year < y][["a", "b"]]
            self.assertEqual(c, (past.mean() / past.std()).idxmax())
            pd.testing.assert_series_equal(a[a.index.year == y], r[c][r.index.year == y], check_names=False)

    def test_shuffled_drawdown_and_gain(self):
        self.assertAlmostEqual(monte_carlo_drawdown([-0.01] * 20)["median"], 0.2)
        r, rng = data()
        b = r.b
        self.assertLess(sharpe_gain(b + 0.002, b, draws=500)["p"], 0.01)
        self.assertGreater(sharpe_gain(b, b + 0.002, draws=500)["p"], 0.9)


if __name__ == "__main__":
    unittest.main()
