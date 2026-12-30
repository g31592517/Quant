import unittest

import numpy as np
import pandas as pd

from hqte.behaviour import SINGLE, flip_p, h7_lead_lag, prepare
from scripts.behaviour_check import markets

CUT = int(pd.Timestamp("2024-07-10 13:00").timestamp())


class TestBehaviour(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw = markets(np.random.default_rng(4), n=2)
        cls.full = {k: prepare(k, v) for k, v in raw.items()}
        cls.cut = {k: prepare(k, v[v.closed_at <= CUT]) for k, v in raw.items()}

    def same(self, f, *names):
        a = f(*[self.full[n] for n in names], None, CUT, np.random.default_rng(1), 200)
        b = f(*[self.cut[n] for n in names], None, CUT, np.random.default_rng(1), 200)
        for x, y in zip(a, b, strict=True):
            with self.subTest(x.test):
                self.assertEqual(x.n, y.n)
                np.testing.assert_allclose([x.effect, x.p, x.first, x.second, x.trade_bp], [y.effect, y.p, y.first, y.second, y.trade_bp], rtol=1e-8, atol=1e-12)

    def test_data_after_the_block_change_nothing(self):
        for f in SINGLE:
            self.same(f, "M0")
        self.same(h7_lead_lag, "M0", "M1")

    def test_flip_p(self):
        rng = np.random.default_rng(0)
        block = np.arange(400) // 4
        self.assertLess(flip_p(rng.normal(0.3, 1, 400), block, rng, 2000), 0.01)
        p = [flip_p(rng.normal(0, 1, 400), block, rng, 300) for _ in range(300)]
        self.assertAlmostEqual(np.mean(np.array(p) < 0.1), 0.1, delta=0.05)


if __name__ == "__main__":
    unittest.main()
