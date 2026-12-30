"""Broker costs per instrument. Values: docs/COSTS_AND_EXECUTION.md (measured 25 December 2026)."""
from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Instrument:
    symbol: str
    point: float
    contract: float
    vol_min: float
    vol_step: float
    vol_max: float
    floor_spread_pts: float  # fills never use a smaller spread than this
    swap_long: float
    swap_short: float
    swap_in_points: bool     # False: money in USD per lot and night
    triple_weekday: int      # Monday = 0
    quote_is_usd: bool       # False: profit in the quote currency, divided by the price
    ref_price: float         # price on the day the costs were measured
    first_hour: int = 0      # server hour in which trading opens; earlier bars show prices but no order is accepted

    def usd(self, amount_quote: float, price: float) -> float:
        return amount_quote if self.quote_is_usd else amount_quote / price

    def swap_usd(self, direction: int, lots: float, price: float, nights: int, scale: bool = True) -> float:
        """`scale`: the measured charge is a constant share of the position's value, not a constant amount."""
        rate = self.swap_long if direction > 0 else self.swap_short
        rate *= price / self.ref_price if scale else 1.0
        per_lot = self.usd(rate * self.point * self.contract, price) if self.swap_in_points else rate
        return per_lot * lots * nights


@dataclass(frozen=True)
class Costs:
    """Multipliers and stress terms. Defaults are the base case."""
    spread_x: float = 1.0
    slippage_spreads: float = 0.0     # per side, in spreads
    swap_x: float = 1.0
    commission_per_lot: float = 0.0   # USD round turn
    use_floor: bool = True
    scale_to_price: bool = True       # False: today's points and dollars in every year


FREE = Costs(spread_x=0.0, swap_x=0.0)
_fx = dict(contract=100_000, vol_min=0.01, vol_step=0.01, vol_max=60, swap_in_points=True, triple_weekday=2)
INSTRUMENTS = {i.symbol: i for i in (
    Instrument("XAUUSD", 0.01, 100, 0.01, 0.01, 100, 35, -65.66, 0.0, True, 2, True, 3633.83, first_hour=1),
    Instrument("USA100", 0.01, 1, 0.01, 0.01, 120, 210, -6.14, 0.0, False, 4, True, 27996.0, first_hour=1),
    Instrument("EURUSD.Z", 1e-5, floor_spread_pts=17, swap_long=-7.43, swap_short=0.0, quote_is_usd=True, ref_price=1.07015, **_fx),
    Instrument("GBPUSD.Z", 1e-5, floor_spread_pts=22, swap_long=-4.43, swap_short=-2.90, quote_is_usd=True, ref_price=1.28, **_fx),
    Instrument("USDJPY.Z", 1e-3, floor_spread_pts=23, swap_long=0.0, swap_short=-24.16, quote_is_usd=False, ref_price=161.974, **_fx),
    Instrument("USDCAD.Z", 1e-5, floor_spread_pts=22, swap_long=0.0, swap_short=-9.46, quote_is_usd=False, ref_price=1.4347, **_fx),
)}


def unlimited(inst: Instrument) -> Instrument:
    """The same instrument without volume limits: used to test the framework, not to trade."""
    return replace(inst, vol_min=1e-9, vol_step=1e-9, vol_max=1e12)
