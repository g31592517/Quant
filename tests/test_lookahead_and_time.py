import unittest

import numpy as np
import pandas as pd

from hqte.data.bars import clock_offsets, daily, quality, to_utc
from hqte.strategies.trend import CONFIGS, decide
from tests.helpers import daily_of, make_bars, walk


class TestLookahead(unittest.TestCase):
    def test_cutting_the_future_changes_nothing(self):
        d = daily_of(make_bars(walk(np.random.default_rng(5), 700, 0.012), "2018-01-01"))
        for cfg in CONFIGS:
            full = decide(d, cfg)
            for cut in range(1, 700, 7):
                pd.testing.assert_frame_equal(decide(d.iloc[:cut], cfg), full.iloc[:cut])

    def test_changed_future_changes_nothing(self):
        d = daily_of(make_bars(walk(np.random.default_rng(6), 700, 0.012), "2018-01-01"))
        e = d.copy()
        e.loc[400:, ["open", "high", "low", "close"]] *= 3
        for cfg in CONFIGS:
            pd.testing.assert_frame_equal(decide(d, cfg).iloc[:400], decide(e, cfg).iloc[:400])


def server_week(sunday, offset, hours=120):
    """Hourly server stamps of one FX week that opens Sunday 17:00 New York."""
    t0 = pd.Timestamp(f"{sunday} 17:00", tz="America/New_York").timestamp()
    return (t0 + offset * 3600 + np.arange(hours) * 3600).astype("int64")


class TestClock(unittest.TestCase):
    WEEKS = (("2026-02-22", 2), ("2026-03-08", 3), ("2026-10-18", 3), ("2026-10-25", 2), ("2026-11-01", 2))

    def raw(self):
        t = np.concatenate([server_week(s, o) for s, o in self.WEEKS])
        x = np.full(len(t), 1.1)
        return pd.DataFrame({"time": t, "open": x, "high": x, "low": x, "close": x, "spread": 17})

    def test_offset_measured_per_week_including_the_odd_autumn(self):
        c = clock_offsets(self.raw().time.values)
        self.assertEqual(c.offset_h.tolist(), [o for _, o in self.WEEKS])
        self.assertTrue(c.measured.all())

    def test_days_end_at_17_new_york(self):
        raw = self.raw()
        d = daily(to_utc(raw, clock_offsets(raw.time.values)))
        self.assertEqual(len(d), 25)                       # five full days a week, no Sunday stub
        self.assertEqual(set(d.hours), {24})
        ends = pd.to_datetime(d.closed_at, unit="s", utc=True).dt.tz_convert("America/New_York").dt.hour
        self.assertEqual(set(ends), {17})

    def test_quality_finds_errors(self):
        raw = self.raw()
        self.assertTrue(quality(raw, 1e-5)["ok"])
        for col, val, key in (("high", 1.0, "bad_ohlc"), ("close", 1.1000004, "off_tick"), ("spread", -1, "negative_spread"),
                              ("time", int(raw.time[9]), "not_increasing")):
            bad = raw.astype({"spread": float}).copy()
            bad.loc[10, col] = val
            self.assertGreater(quality(bad, 1e-5)["fatal"][key], 0, key)


if __name__ == "__main__":
    unittest.main()
