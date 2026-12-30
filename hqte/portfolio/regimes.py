"""Market regimes from past data only. Definitions fixed in docs/M5_3B_PROTOCOL.md.

Four separate dimensions, never forced into one label. Row i uses bars up to day i; `known_before` shifts a table by one
day, so that a day's return is only ever compared with the regime known at the close before it.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from hqte.strategies.trend import atr

DIMENSIONS = {"trend": ("trending", "ranging"), "volatility": ("high", "middle", "low"),
              "change": ("expansion", "steady", "contraction"), "memory": ("continuation", "neutral", "reversal-prone")}
YEAR, MIN_YEAR = 250, 120


def scores(d: pd.DataFrame) -> pd.DataFrame:
    """Per market and day. `strength` and `vol` are the measures already used for A1 and A2 (scripts/run_a2.segments)."""
    a = atr(d, 20)
    prev = d.close.shift()
    tr = (np.maximum(d.high, prev) - np.minimum(d.low, prev)) / d.close
    r = np.log(d.close).diff()
    five = r.rolling(5).sum()
    x = pd.DataFrame({"strength": (d.close - d.close.rolling(100).mean()).abs() / a, "vol": a / d.close,
                      "change": tr.rolling(5).mean() / tr.shift(5).rolling(20).mean(),
                      "memory": five.rolling(120).var() / (5 * r.rolling(120).var())})
    return x.set_index(pd.DatetimeIndex(d.day))


def rank(x: pd.Series) -> pd.Series:
    """Share of the past year (this day included) that is not above today's value."""
    return x.rolling(YEAR, min_periods=MIN_YEAR).rank(pct=True)


def thirds(x: pd.Series, names) -> pd.Series:
    q = rank(x)
    return pd.Series(np.select([q > 2 / 3, q > 1 / 3, q <= 1 / 3], names, default=""), x.index).replace("", np.nan)


def market_regimes(d: pd.DataFrame) -> pd.DataFrame:
    """Regime of one market at the close of each day, nan while the history is too short."""
    s = scores(d)
    out = pd.DataFrame({k: thirds(s[c], DIMENSIONS[k]) for k, c in (("volatility", "vol"), ("change", "change"), ("memory", "memory"))})
    out["trend"] = np.where(s.strength.isna(), None, np.where(s.strength >= 3, "trending", "ranging"))
    return out


def universe_regimes(per_market: dict[str, pd.DataFrame], days: pd.DatetimeIndex) -> pd.DataFrame:
    """Regime of a group of markets: the state of the strategy's own universe.

    Trend: at least half of the markets are trending. The rest: mean of the markets' own year ranks, ranked again against
    the past year of that mean, in thirds. `per_market`: tables of `scores`.
    """
    q = {k: pd.DataFrame({s: rank(t[c]) for s, t in per_market.items()}).reindex(days).ffill(limit=5) for k, c in (("volatility", "vol"), ("change", "change"), ("memory", "memory"))}
    st = pd.DataFrame({s: t.strength for s, t in per_market.items()}).reindex(days).ffill(limit=5)
    share = (st >= 3).where(st.notna()).mean(axis=1)
    out = pd.DataFrame({k: thirds(x.mean(axis=1), DIMENSIONS[k]) for k, x in q.items()})
    out["trend"] = np.where(share.isna(), None, np.where(share >= 0.5, "trending", "ranging"))
    return out


def known_before(regimes: pd.DataFrame) -> pd.DataFrame:
    return regimes.shift(1)
