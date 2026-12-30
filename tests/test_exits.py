import unittest
from types import SimpleNamespace

import numpy as np

from hqte.risk.exits import HARD_STOP, VARIANTS, Exit, original, replay
from hqte.risk.sizing import Basis


def one(close, high=None, low=None, gross=None, spread=0.0, swap=0.0, loss=100.0, first=None):
    c, n = np.array(close, float), len(close)
    hours = 3600 * np.arange(1, n + 1)
    return SimpleNamespace(hours=hours, opened=0, closed=int(hours[-1]), lots1=np.ones(1), path=c[None], swap=swap * np.arange(1, n + 1)[None] / n, open_cost=np.array([spread]), close_cost=np.zeros(1), gross=np.array([c[-1] if gross is None else gross], float), swap_all=np.array([swap]),
                           basis=Basis("stop", loss=loss), high=None if high is None else np.array(high, float), low=None if low is None else np.array(low, float), first=np.array(first, float) if first is not None else np.append(0.0, c[:-1]))


V = {v.name: v for v in VARIANTS}


class TestExits(unittest.TestCase):
    def test_target_inside_the_hour_and_gap(self):
        s = one([20, 90, 150], [30, 120, 160], [0, 10, 80], spread=5)
        self.assertAlmostEqual(replay(s, V["target 1 R"])[0], 0.95)
        s = one([20, 150, 90], [30, 160, 160], [0, 10, 80])
        self.assertAlmostEqual(replay(s, V["target 1.5 R"])[0], 1.5)
        s = one([20, 90, 250], [30, 95, 260], [0, 10, 80])
        self.assertEqual(replay(s, V["target 3 R"]), (2.5, 3 / 24, False))

    def test_gap_fills_at_the_open(self):
        s = one([20, -250], [30, -240], [0, -260], first=[0, -245])
        self.assertAlmostEqual(replay(s, HARD_STOP)[0], -2.45)
        s = one([20, 250], [30, 260], [0, 230], first=[0, 240])
        self.assertAlmostEqual(replay(s, V["target 1 R"])[0], 2.4)

    def test_loss_counts_first(self):
        s = one([0, 0], [150, 0], [-150, 0])
        self.assertAlmostEqual(replay(s, Exit("both", target=1.0, loss=1.0))[0], -1.0)

    def test_part_and_break_even(self):
        s = one([50, 110, -60], [60, 120, 100], [0, 40, -70], spread=10)
        self.assertAlmostEqual(replay(s, V["half closed at +1 R"])[0], 0.5 * 0.9 + 0.5 * -0.7)
        self.assertAlmostEqual(replay(s, V["break-even after +1 R"])[0], 0.0)
        s = one([50, 110, 110, 30], [60, 120, 115, 100], [0, 40, 100, 10], spread=10, swap=-8)
        self.assertAlmostEqual(replay(s, V["break-even after +1 R"])[0], (10 + 6 - 8 - 10) / 100)       # the stop covers the swap known at the last close

    def test_trailing(self):
        s = one([100, 180, 60], [110, 200, 150], [0, 90, 50])
        self.assertAlmostEqual(replay(s, V["trailing 1 R"])[0], 1.0)

    def test_several_legs_fill_one_hour_later(self):
        s = one([20, 130, 90, 10])
        self.assertAlmostEqual(replay(s, V["target 1 R"])[0], 0.9)
        self.assertAlmostEqual(replay(one([0, -120, -140, 50]), HARD_STOP)[0], -1.4)
        self.assertAlmostEqual(replay(one([0, -120, -140, 50]), HARD_STOP, refund_in=10, refund_out=5)[0], -1.3)

    def test_nothing_happens_without_a_reason(self):
        rng = np.random.default_rng(1)
        for _ in range(50):
            c = np.cumsum(rng.normal(0, 5, 30))
            s = one(np.clip(c, -90, 90), np.clip(c + 5, -95, 95), np.clip(c - 5, -95, 95))
            for v in VARIANTS[:7]:
                self.assertEqual(replay(s, v)[0], original(s))

    def test_later_hours_do_not_matter_after_the_exit(self):
        a, b = one([20, 130, 90, 10, 0]), one([20, 130, 90, -500, 900])
        for v in VARIANTS[:1]:
            self.assertEqual(replay(a, v)[0], replay(b, v)[0])


if __name__ == "__main__":
    unittest.main()
