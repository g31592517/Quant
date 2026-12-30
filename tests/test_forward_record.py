"""The daily record: same cases as the tested code, no look-ahead, first version of a bar kept, clock measured."""
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd

import scripts.run_jump as original
from hqte.backtest.pairs import PairMarket
from hqte.data.bars import clock_offsets, to_utc
from server.record import recorder as R

COST = {"point": 0.01, "floor_spread_pts": 100.0, "ref_price": 5000.0, "min_hours": 15}
SPEC = "bars={};complete=1;point=0.01;contract=1;swap_mode=3;swap_long=-1.1;swap_short=0.2;swap_triple_day=5;bid=5000;ask=5001"


def server_times(first, last, hours):
    """Hourly server times; the server follows New York + 7 h, except in the last October week of 2026 (one hour behind)."""
    ny = pd.date_range(first, last, freq="h", tz="America/New_York")
    local = ny.tz_localize(None) + pd.Timedelta(hours=7)
    keep = (local.dayofweek < 5) & np.isin(local.hour, hours)
    behind = (local >= "2026-10-26") & (local < "2026-10-31")
    return (local - pd.to_timedelta(behind.astype(int), unit="h"))[keep].values.astype("datetime64[s]").astype("int64"), ny[keep]


def market(rng, first, last, hours):
    t, _ = server_times(first, last, hours)
    vol = 0.002 * np.exp(0.8 * np.repeat(rng.normal(size=len(t) // len(hours) + 1), len(hours))[:len(t)])
    c = 5000 * np.exp(np.cumsum(rng.normal(0, 1, len(t)) * vol))
    o = np.append(5000, c[:-1]) * (1 + rng.normal(0, 1e-4, len(t)))
    return pd.DataFrame({"time": t, "open": o.round(2), "high": np.maximum(o, c).round(2), "low": np.minimum(o, c).round(2), "close": c.round(2), "spread": rng.integers(50, 200, len(t))})


class Record(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(5)
        cls.fx = server_times("2026-05-03 17:00", "2027-02-27", range(24))[0]
        cls.raw = {"USA500": market(rng, "2026-05-03 17:00", "2027-02-27", range(1, 24)), "FRA40": market(rng, "2026-05-03 17:00", "2027-02-27", range(9, 23))}
        cls.conf = {"USA500": COST, "FRA40": {**COST, "min_hours": 12}}

        fx = pd.DataFrame({"time": cls.fx, **{k: 1.1 for k in ("open", "high", "low", "close")}, "spread": 10})
        cls.text = {s: (to_utc(x, clock_offsets(cls.fx)).closed_at.to_numpy(), x.to_csv(index=False, lineterminator="\n").splitlines(True)) for s, x in {**cls.raw, "EURUSD.Z": fx}.items()}

    def expected(self, s):
        h = to_utc(self.raw[s], clock_offsets(self.fx))
        m = PairMarket(s, 0.01, 100.0, 5000.0, -1.1 / 5000, 0.2 / 5000, 4, 1)
        with mock.patch.object(original, "market", lambda _: (h, m)), mock.patch.object(original, "YEAR", pd.Timestamp("2027-01-01")):
            return original.cases(s, "holdout")[0]

    def export(self, folder, now):
        """What the broker would show at the moment `now` (UTC)."""
        folder.mkdir(exist_ok=True)
        lines = []
        for s, (u, text) in self.text.items():
            x = text[:1 + int(np.searchsorted(u, now, side="right"))]
            (folder / f"{s}_H1.csv").write_text("".join(x))
            lines.append(f"{s};" + SPEC.format(len(x) - 1))
        (folder / "manifest.txt").write_text("\n".join([*lines, "DONE"]))

    def test_every_evening_equals_the_tested_code(self):
        """Run by run, with only what was known then: the same signals and results as the original code on all prices."""
        with tempfile.TemporaryDirectory() as t:
            rec, exp = Path(t) / "rec", Path(t) / "exp"
            rec.mkdir()
            (rec / "settings.json").write_text(json.dumps(self.conf))
            evenings = pd.date_range("2026-12-28 16:10", "2027-02-26 16:10", freq="B", tz="America/New_York")
            missed = {10, 11, 25}                                       # the server was down on these evenings
            for k, e in enumerate(evenings):
                if k not in missed:
                    self.export(exp, e.timestamp())
                    self.assertEqual(R.run(exp, rec, e.timestamp()), [])
            days = pd.DataFrame(R.read(rec / "days.csv"))
            res = pd.DataFrame(R.read(rec / "results.csv"))
            self.assertFalse(days.duplicated(["symbol", "day"]).any() or res.duplicated(["symbol", "signal_day"]).any())
            self.assertEqual(sorted(days[days.day < "2026-12-28"].groupby("symbol").size()), [5, 5])    # no older day is added later
            self.assertEqual(set(days.groupby("symbol").size()), {5 + len(evenings)})
            for s in self.raw:
                a, b = res[(res.symbol == s) & (res.counted == "yes")], self.expected(s)
                self.assertGreater(len(b), 2)
                self.assertEqual(a.day.tolist(), b.day.astype(str).str[:10].tolist())
                for k in ("side", "gross", "spread", "swap", "net"):
                    np.testing.assert_allclose(a[k].astype(float), b[k].astype(float), atol=1e-9)
                late = days[(days.symbol == s) & (days.late == "1") & (days.day >= "2026-12-29")].day.tolist()
                self.assertEqual(late, [str(evenings[k].date()) for k in sorted(missed)])
            self.assertEqual(len(R.read(rec / "changes.csv")), 0)

    def test_unfinished_day_gives_no_signal(self):
        with tempfile.TemporaryDirectory() as t:
            rec, exp = Path(t) / "rec", Path(t) / "exp"
            rec.mkdir()
            (rec / "settings.json").write_text(json.dumps(self.conf))
            e = pd.Timestamp("2026-12-29 16:10", tz="America/New_York").timestamp()
            self.export(exp, e - 2 * 3600)                               # the last two hours have not arrived
            self.assertEqual(R.run(exp, rec, e), ["USA500", "FRA40"])
            self.assertEqual(max(r["day"] for r in R.read(rec / "days.csv")), "2026-12-28")
            self.export(exp, e)
            self.assertEqual(R.run(exp, rec, e + 300), [])
            self.assertEqual(max(r["day"] for r in R.read(rec / "days.csv")), "2026-12-29")

    def test_first_version_of_a_bar_is_kept(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t)
            (f / "bars").mkdir()
            a, b, c = (0, 1., 1., 1., 1., 5.), (3600, 2., 2., 2., 2., 5.), (3600, 3., 3., 3., 3., 5.)
            R.merge(f, "X", [b], "t1")
            self.assertEqual(R.merge(f, "X", [a, c], "t2"), [a, b])      # the missing one is added, the changed one is not used
            R.merge(f, "X", [a, c], "t3")
            self.assertEqual([r["recorded_at"] for r in R.read(f / "changes.csv")], ["t2"])

    def test_clock_is_measured(self):
        clock, unclear = R.offsets(self.fx.tolist())
        c = clock_offsets(self.fx)
        self.assertEqual([clock[w] for w in c.week], c.offset_h.tolist())
        self.assertEqual(unclear, [])
        self.assertEqual({datetime.fromtimestamp(w, timezone.utc).strftime("%Y-%m-%d") for w in clock if clock[w] * 3600 != R.ny7(w + 3 * 86400 - clock[w] * 3600) - (w + 3 * 86400) + clock[w] * 3600}, {"2026-10-24"})

    def test_contains_no_trade_function(self):
        text = Path("mql5/HQTE_Export.mq5").read_text(encoding="utf-8")
        for word in ("OrderSend", "CTrade", "Trade.mqh", "PositionOpen", "PositionClose"):
            self.assertNotIn(word, text)


if __name__ == "__main__":
    unittest.main()
