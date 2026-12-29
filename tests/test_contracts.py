import unittest
from datetime import datetime, timedelta, timezone

from hqte.contracts import EntryKind, Leg, Signal

T = datetime(2024, 3, 1, 22, tzinfo=timezone.utc)


def make(**kw):
    base = dict(signal_id="x", strategy_id="A2.donchian", config_hash="c", decided_at=T,
                valid_from=T, legs=(Leg("XAUUSD", 1),), stop=1990.0)
    return Signal(**{**base, **kw})


class TestSignal(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(make().legs[0].symbol, "XAUUSD")

    def test_refuses_fill_before_decision(self):
        with self.assertRaises(ValueError):
            make(valid_from=T - timedelta(seconds=1))

    def test_refuses_naive_time(self):
        with self.assertRaises(ValueError):
            make(decided_at=datetime(2024, 3, 1))

    def test_refuses_server_time(self):
        with self.assertRaises(ValueError):
            make(valid_from=datetime(2024, 3, 2, 3, tzinfo=timezone(timedelta(hours=2))))

    def test_refuses_missing_stop(self):
        with self.assertRaises(ValueError):
            make(stop=None)

    def test_refuses_stop_on_wrong_side(self):
        for weight, stop in ((1, 2010.0), (-1, 1990.0)):
            with self.assertRaises(ValueError):
                make(kind=EntryKind.LIMIT, entry=2000.0, stop=stop, legs=(Leg("XAUUSD", weight),))

    def test_pending_entry_needs_price(self):
        with self.assertRaises(ValueError):
            make(kind=EntryKind.STOP)

    def test_pair_needs_loss_limit(self):
        legs = (Leg("USA100", 1), Leg("USA500", -1.4))
        with self.assertRaises(ValueError):
            make(legs=legs, stop=None)
        self.assertEqual(len(make(legs=legs, stop=None, stop_loss_fraction=0.02).legs), 2)

    def test_pair_refuses_duplicate_symbol(self):
        with self.assertRaises(ValueError):
            make(legs=(Leg("USA100", 1), Leg("USA100", -1)), stop=None, stop_loss_fraction=0.02)


if __name__ == "__main__":
    unittest.main()
