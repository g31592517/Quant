"""A1 time-series momentum (Moskowitz, Ooi, Pedersen 2012). Rules fixed in docs/M2_PROTOCOL.md.

Two forms:
- `decide`: for the event engine. At each month end close the old position and open sign(past L-month return);
  size from the engine: risk / stop distance, the stop being `stop_sigma` ex ante daily volatilities away.
- `paper_returns`: the paper's own arithmetic, sign x 40 % / volatility x next month's return, no stop, no costs.
Both are causal: row i uses rows <= i only.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class MomConfig:
    name: str
    lookback: int             # months
    com_days: int = 60        # centre of mass of the volatility weights, as in the paper
    stop_sigma: float = 10.0  # emergency stop, about 2.2 monthly standard deviations
    rule: str = "tsmom"

    @property
    def strategy_id(self) -> str:
        return "A1.tsmom"

    @property
    def hash(self) -> str:
        return hashlib.sha256(json.dumps(asdict(self), sort_keys=True).encode()).hexdigest()[:12]


CONFIGS = tuple(MomConfig(f"TSMOM {k}/1", k) for k in (12, 6, 3, 1))  # the first is the paper's main case


def ex_ante_vol(close: pd.Series, com: int) -> pd.Series:
    """Daily volatility, equation (1) of the paper without the factor 261: weighted variance around the weighted mean."""
    return close.pct_change().ewm(com=com, min_periods=com).std(bias=True)


def month_ends(day: pd.Series) -> np.ndarray:
    """True on the last weekday of a month, or on the first bar after it if that weekday had no bar. Uses no later bar."""
    day = pd.DatetimeIndex(day)
    last = (day + pd.offsets.BDay(1)).to_period("M") != day.to_period("M")
    changed = np.append(False, day[1:].to_period("M") != day[:-1].to_period("M")) if len(day) else np.zeros(0, bool)
    return last | (changed & ~np.append(False, last[:-1])[: len(day)])


def decide(d: pd.DataFrame, cfg: MomConfig) -> pd.DataFrame:
    out = pd.DataFrame({"closed_at": d.closed_at.values}, index=d.index)
    end = month_ends(d.day)
    past = pd.Series(np.nan, index=d.index)
    at = d.close[end]
    past[end] = at / at.shift(cfg.lookback) - 1
    dist = cfg.stop_sigma * ex_ante_vol(d.close, cfg.com_days) * d.close
    out["entry"] = np.where((dist > 0) & past.notna(), np.sign(past.fillna(0)), 0).astype(int)
    out["exit_long"] = out["exit_short"] = end
    out["stop_distance"] = dist
    return out


def paper_returns(d: pd.DataFrame, cfg: MomConfig, target: float = 0.40) -> pd.DataFrame:
    """One row per month: tsmom = sign x scaled next month's return, always_long = the same without the sign."""
    end = month_ends(d.day)
    x = pd.DataFrame({"day": d.day[end].values, "close": d.close[end].values, "vol": (ex_ante_vol(d.close, cfg.com_days) * np.sqrt(261))[end].values})
    x["side"] = np.sign(x.close / x.close.shift(cfg.lookback) - 1)
    nxt = x.close.shift(-1) / x.close - 1
    held = pd.Series((pd.DatetimeIndex(x.day) + pd.offsets.BDay(1)).to_period("M"))  # the month after the decision, also when its last day was missing
    out = pd.DataFrame({"month": held, "side": x.side, "always_long": target / x.vol * nxt, "scaled": nxt / x.vol})
    out["tsmom"] = out.side * out.always_long
    return out.dropna().reset_index(drop=True)
