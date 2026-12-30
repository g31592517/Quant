import unittest

import numpy as np
import pandas as pd

from hqte.portfolio.regimes import DIMENSIONS, known_before, market_regimes, scores, universe_regimes
from tests.helpers import daily_of, make_bars, walk


class TestRegimes(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(3)
        self.d = {k: daily_of(make_bars(walk(rng, 700, s), start="2020-01-01")) for k, s in (("a", 0.01), ("b", 0.02), ("c", 0.005))}

    def test_later_bars_change_nothing(self):
        full = market_regimes(self.d["a"])
        days = pd.DatetimeIndex(self.d["a"].day)
        whole = universe_regimes({k: scores(v) for k, v in self.d.items()}, days)
        for cut in (300, 451, 699):
            pd.testing.assert_frame_equal(market_regimes(self.d["a"].iloc[:cut]), full.iloc[:cut])
            part = universe_regimes({k: scores(v.iloc[:cut]) for k, v in self.d.items()}, days[:cut])
            pd.testing.assert_frame_equal(part, whole.iloc[:cut])

    def test_states(self):
        x = market_regimes(self.d["b"]).iloc[400:]
        for k, names in DIMENSIONS.items():
            self.assertLessEqual(set(x[k].dropna()), set(names))
        up = daily_of(make_bars(np.column_stack([np.linspace(100, 200, 300)] * 4) * [1, 1.001, 0.999, 1]))
        self.assertEqual(market_regimes(up).trend.iloc[-1], "trending")
        pd.testing.assert_series_equal(known_before(x).trend.iloc[1:].reset_index(drop=True), x.trend.iloc[:-1].reset_index(drop=True))


if __name__ == "__main__":
    unittest.main()
