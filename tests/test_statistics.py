"""Acceptance: chance looks like chance, a real trend is found."""
import unittest
from dataclasses import replace

import numpy as np

from hqte.backtest.engine import run
from hqte.costs.model import FREE, INSTRUMENTS, unlimited
from hqte.stats.metrics import benjamini_hochberg, bootstrap_mean, deflated_sharpe, pbo
from hqte.strategies.trend import CONFIGS, decide
from tests.helpers import daily_of, make_bars, walk

GOLD = replace(unlimited(INSTRUMENTS["XAUUSD"]), first_hour=0)


class TestStats(unittest.TestCase):
    def test_artificial_trend_is_found(self):
        rng = np.random.default_rng(11)
        # drift changes sign every 150 days
        parts, p = [], 1000.0
        for k in range(14):
            w = walk(rng, 150, 0.01, 0.004 * (-1) ** k, p)
            parts.append(w)
            p = w[-1, 3]
        b = make_bars(np.vstack(parts), "2015-01-01")
        for cfg in CONFIGS[2:]:
            r = bootstrap_mean(run(b, decide(daily_of(b), cfg), GOLD, FREE).trades.r)
            self.assertGreater(r["low"], 0, cfg.name)

    def test_benjamini_hochberg(self):
        self.assertEqual(benjamini_hochberg([0.001, 0.04, 0.5, np.nan, 0.9]).tolist(), [True, True, False, False, False])

    def test_pbo_and_dsr_separate_noise_from_skill(self):
        rng = np.random.default_rng(2)
        noise = rng.normal(0, 0.01, (1600, 12))
        skill = noise.copy()
        skill[:, 4] += 0.002
        self.assertGreater(np.mean([pbo(rng.normal(0, 0.01, (1600, 12)), 8) for _ in range(20)]), 0.35)
        self.assertLess(pbo(skill), 0.05)
        sh = lambda x: x.mean(0) / x.std(0, ddof=1)
        self.assertGreater(deflated_sharpe(skill[:, 4], sh(noise)), 0.95)
        self.assertLess(deflated_sharpe(noise[:, np.argmax(sh(noise))], sh(noise)), 0.95)


if __name__ == "__main__":
    unittest.main()
