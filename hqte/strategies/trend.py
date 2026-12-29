"""A2 trend following on daily bars. Three rules kept apart; parameters fixed in docs/PHASE1_REPORT.md.

`decide` is causal: row i uses rows <= i only (tests/test_lookahead.py).
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class TrendConfig:
    name: str
    rule: str          # "sma" or "donchian"
    enter: int         # slow average / entry channel
    leave: int         # fast average / exit channel
    atr: int = 20
    stop_atr: float = 2.0

    @property
    def strategy_id(self) -> str:
        return f"A2.{self.rule}"

    @property
    def hash(self) -> str:
        return hashlib.sha256(json.dumps(asdict(self), sort_keys=True).encode()).hexdigest()[:12]


CONFIGS = (
    TrendConfig("SMA 20/100", "sma", 100, 20),
    TrendConfig("SMA 50/200", "sma", 200, 50),
    TrendConfig("Donchian 20/10", "donchian", 20, 10),
    TrendConfig("Donchian 55/20", "donchian", 55, 20),
)


def atr(d: pd.DataFrame, n: int) -> pd.Series:
    prev = d.close.shift()
    tr = np.maximum(d.high, prev) - np.minimum(d.low, prev)
    return tr.rolling(n).mean()  # needs n + 1 bars, the same definition as MT5's iATR


def decide(d: pd.DataFrame, cfg: TrendConfig) -> pd.DataFrame:
    """Per closed day: entry (-1, 0, 1), exit_long, exit_short, stop_distance (price units)."""
    out = pd.DataFrame({"closed_at": d.closed_at.values}, index=d.index)
    if cfg.rule == "sma":
        diff = d.close.rolling(cfg.leave).mean() - d.close.rolling(cfg.enter).mean()
        side = np.sign(diff).replace(0, np.nan).ffill()
        before = side.shift()
        out["entry"] = np.where(before.notna() & (side != before), side, 0)
        out["exit_long"], out["exit_short"] = out.entry < 0, out.entry > 0
    elif cfg.rule == "donchian":
        hi, lo = d.high.shift().rolling(cfg.enter).max(), d.low.shift().rolling(cfg.enter).min()
        out["entry"] = np.where(d.close > hi, 1, np.where(d.close < lo, -1, 0))
        out["exit_long"] = d.close < d.low.shift().rolling(cfg.leave).min()
        out["exit_short"] = d.close > d.high.shift().rolling(cfg.leave).max()
    else:
        raise ValueError(cfg.rule)
    out["stop_distance"] = cfg.stop_atr * atr(d, cfg.atr)
    out.loc[~(out.stop_distance > 0), "entry"] = 0
    out["entry"] = out.entry.astype(int)
    return out
