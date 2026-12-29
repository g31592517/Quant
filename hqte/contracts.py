"""Common contracts between strategies, backtester, risk manager and (later) MT5.

Mirrors the existing ICT contract (MT5Tool/Common/Intent.mqh, SIntent) where the ideas
are the same: a stable id, the moment a decision became knowable, and a stated reason.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from math import isfinite
from typing import Any, Mapping, Protocol, Sequence, runtime_checkable


class Fidelity(str, Enum):
    REPRODUCTION = "reproduction"  # same kind of data, universe and rules as the paper
    ADAPTATION = "adaptation"      # the paper's idea on other data, horizon or instruments
    ORIGINAL = "original"          # our own rule


class EntryKind(str, Enum):
    MARKET = "market"
    LIMIT = "limit"
    STOP = "stop"


def _utc(name: str, t: datetime) -> None:
    if t.tzinfo is None or t.utcoffset() != timedelta(0):
        raise ValueError(f"{name} must be timezone-aware UTC")


@dataclass(frozen=True)
class Leg:
    """One instrument of a trade. Pairs and spreads have several legs."""
    symbol: str
    weight: float  # sign = direction; size relative to the other legs (hedge ratio)

    def __post_init__(self) -> None:
        if not isfinite(self.weight) or self.weight == 0:
            raise ValueError("leg weight must be finite and non-zero")


@dataclass(frozen=True)
class Signal:
    """What a strategy wants. It never contains a volume: sizing belongs to the risk layer."""
    signal_id: str               # built from strategy, config, legs and decision time only
    strategy_id: str             # e.g. "A2.donchian"
    config_hash: str             # links to the experiment register
    decided_at: datetime         # UTC close of the last bar used
    valid_from: datetime         # UTC, earliest moment a fill is allowed
    legs: tuple[Leg, ...]
    kind: EntryKind = EntryKind.MARKET
    entry: float | None = None   # required for limit and stop entries
    stop: float | None = None    # single-leg price stop
    target: float | None = None
    stop_loss_fraction: float | None = None  # multi-leg: loss limit as share of gross notional
    expires_at: datetime | None = None
    reason: str = ""
    features: Mapping[str, float] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _utc("decided_at", self.decided_at)
        _utc("valid_from", self.valid_from)
        if self.valid_from < self.decided_at:
            raise ValueError("a signal cannot be filled before it was decided")
        if self.expires_at is not None:
            _utc("expires_at", self.expires_at)
            if self.expires_at <= self.valid_from:
                raise ValueError("signal expires before it becomes valid")
        if not self.legs:
            raise ValueError("a signal needs at least one leg")
        if len({leg.symbol for leg in self.legs}) != len(self.legs):
            raise ValueError("each symbol may appear in one leg only")
        if self.kind is not EntryKind.MARKET and self.entry is None:
            raise ValueError("limit and stop entries need a price")
        if len(self.legs) == 1:
            if self.stop is None:
                raise ValueError("a single-leg signal needs a protective stop")
            if self.entry is not None and (self.entry - self.stop) * self.legs[0].weight <= 0:
                raise ValueError("stop is on the wrong side of the entry")
        elif self.stop_loss_fraction is None or not 0 < self.stop_loss_fraction < 1:
            raise ValueError("a multi-leg signal needs stop_loss_fraction between 0 and 1")


@dataclass(frozen=True)
class StrategyInfo:
    strategy_id: str
    family: str           # "quant" or "ict"
    fidelity: Fidelity
    reference: str
    symbols: tuple[str, ...]
    timeframe: str
    warmup_bars: int


@runtime_checkable
class Strategy(Protocol):
    """Pure function of closed bars. No I/O, no account knowledge, no shared state."""

    info: StrategyInfo
    config: Mapping[str, Any]

    def signals(self, bars: Mapping[str, Any], as_of: datetime) -> Sequence[Signal]:
        """Signals decided exactly at `as_of`, using only bars whose close time <= as_of."""
        ...
