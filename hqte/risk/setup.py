"""A parent setup, or one book of it, prepared for the account simulation. Everything is USD per standard lot."""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from hqte.risk.sizing import Basis


@dataclass
class Setup:
    id: str
    parent: str                 # setups of one parent share one budget
    share: float
    rule: str
    strategy: str
    market: str
    kind: str                   # stop, limit, estimate
    entry: str
    exit: str
    decided: int
    opened: int
    closed: int
    symbols: tuple
    side: np.ndarray
    lots1: np.ndarray           # lots per unit
    value: np.ndarray           # USD value of one lot at the entry
    basis: Basis
    hours: np.ndarray           # UTC closes at which the position is valued
    path: np.ndarray            # legs x hours, USD per lot, without costs
    swap: np.ndarray            # legs x hours, USD per lot so far, zero or negative
    open_cost: np.ndarray       # USD per lot
    close_cost: np.ndarray
    gross: np.ndarray           # final, USD per lot
    swap_all: np.ndarray
    rolls: bool = False         # a leg that continues in the next setup of the rule is not traded
    high: np.ndarray | None = None      # single market: best and worst value inside each hour
    low: np.ndarray | None = None
    first: np.ndarray | None = None     # value at the open of each hour, filled in by scripts/rp_exits.py
    stop_loss: float = 0.0      # USD per lot at the strategy's stop, single market
    old: float = 0.0            # result of the old test, share of its own unit
    old_unit: float = 1.0       # USD of one unit of `old`
    extra: dict = field(default_factory=dict)
