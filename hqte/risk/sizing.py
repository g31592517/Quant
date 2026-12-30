"""From a money budget to broker volumes. Always rounded down; a budget too small for the smallest volume means no trade."""
from __future__ import annotations

from dataclasses import dataclass
from math import sqrt

import numpy as np

SHORTFALL = 2.3378        # mean of the worst 2.5 % of a normal distribution, in standard deviations


@dataclass(frozen=True)
class Volume:
    """Broker limits of one instrument, in standard lots."""
    low: float
    step: float
    high: float

    def scaled(self, k: float) -> "Volume":
        return Volume(self.low * k, self.step * k, self.high * k)


ANY = Volume(0.0, 0.0, float("inf"))


@dataclass(frozen=True)
class AccountForm:
    """How an account counts money and volume. Inside the engine everything is USD and standard lots."""
    name: str
    currency: str
    units_per_usd: float      # 1 for USD, 100 for USC
    lot_scale: float          # standard lots per lot of this account; 0 = no volume limits

    def volume(self, v: Volume) -> Volume:
        return ANY if self.lot_scale == 0 else v.scaled(self.lot_scale)

    def usd(self, balance: float) -> float:
        return balance / self.units_per_usd

    def shown(self, usd: float) -> float:
        return usd * self.units_per_usd


FORMS = {"standard": AccountForm("standard", "USD", 1.0, 1.0), "cent": AccountForm("cent (scenario)", "USC", 100.0, 0.01), "no volume limits": AccountForm("no volume limits (theory)", "USD", 1.0, 0.0)}


@dataclass(frozen=True)
class Basis:
    """Planned loss of a position before it is opened.

    stop, limit: `loss` is the planned loss of one unit including costs.
    estimate: expected shortfall from `cov` (daily returns of the legs), `value` (signed value of one lot) and the horizon, plus `cost` per lot.
    """
    kind: str
    loss: float = 0.0
    cov: np.ndarray | None = None
    value: np.ndarray | None = None
    cost: np.ndarray | None = None
    horizon: float = 0.0

    def of(self, lots: np.ndarray, units: float) -> float:
        if self.kind != "estimate":
            return self.loss * units
        v = lots * self.value
        variance = float(v @ self.cov @ v)
        if not np.isfinite(variance) or variance <= 0:
            return float("nan")           # not measurable is not "no risk": size() refuses the setup
        return SHORTFALL * sqrt(variance * self.horizon) + float(np.abs(lots) @ self.cost)


@dataclass
class Size:
    lots: np.ndarray          # unsigned, one per leg
    risk: float               # planned loss at these lots
    reason: str = ""          # not empty = rejected

    @property
    def ok(self) -> bool:
        return not self.reason


def size(budget: float, lots_per_unit: np.ndarray, basis: Basis, volumes: list[Volume], max_ratio_error: float) -> Size:
    """Largest volumes whose planned loss is within the budget, keeping the ratio of the legs."""
    one = basis.of(lots_per_unit, 1.0)
    if not (one > 0 and np.isfinite(one)):
        return Size(np.zeros(len(lots_per_unit)), 0.0, "risk cannot be measured")
    low, step, high = (np.array([getattr(v, k) for v in volumes]) for k in ("low", "step", "high"))
    units = budget / one
    for _ in range(60):
        want = units * lots_per_unit
        lots = np.where(step > 0, np.floor(want / np.where(step > 0, step, 1) + 1e-9) * step, want)
        if (lots < low - 1e-12).any() or (lots <= 0).any():
            return Size(lots, 0.0, "smallest volume above the budget")
        if (lots > high + 1e-12).any():
            return Size(lots, 0.0, "above the largest volume")
        kept = lots / want
        if kept.max() / kept.min() - 1 > max_ratio_error:
            return Size(lots, 0.0, "rounding distorts the ratio of the legs")
        risk = basis.of(lots, units * float(kept.max()))
        if risk <= budget * (1 + 1e-9):
            return Size(lots, risk)
        units *= 0.98             # uneven rounding can raise the risk of a hedged position
    return Size(lots, 0.0, "risk above the budget after rounding")
