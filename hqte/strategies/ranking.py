"""A3 currency momentum (Menkhoff et al. 2012) and C10 residual reversal (Blitz et al. 2013) as target weights. Rules: docs/M4_PROTOCOL.md.

Every function returns weights per day (rows of nan = no decision); row i uses values up to row i only.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from hqte.strategies.tsmom import month_ends


def week_ends(day) -> np.ndarray:
    """True on the last weekday of a week, or on the first day after it if that weekday is missing."""
    day = pd.DatetimeIndex(day)
    last = day.dayofweek == 4
    week = day.to_period("W-FRI")
    changed = np.append(False, week[1:] != week[:-1]) if len(day) else np.zeros(0, bool)
    return last | (changed & ~np.append(False, last[:-1])[: len(day)])


def top_and_bottom(score: np.ndarray, share: int = 6) -> np.ndarray | None:
    """+1/n for the n highest scores, -1/n for the n lowest, n = a sixth of the markets with a score (at least six)."""
    ok = np.flatnonzero(np.isfinite(score))
    if len(ok) < 6:
        return None
    n = max(1, int(round(len(ok) / share)))
    order = ok[np.argsort(score[ok], kind="stable")]
    w = np.zeros(len(score))
    w[order[-n:]], w[order[:n]] = 1 / n, -1 / n
    return w


def _periods(close: np.ndarray, at: np.ndarray) -> np.ndarray:
    """Returns between decision days, first row nan."""
    c = close[at]
    r = np.full(c.shape, np.nan)
    r[1:] = c[1:] / c[:-1] - 1
    return r


def momentum(close: np.ndarray, day, months: int) -> np.ndarray:
    at = np.flatnonzero(month_ends(pd.Series(day)))
    W, c = np.full(close.shape, np.nan), close[at]
    for k in range(months, len(at)):
        w = top_and_bottom(c[k] / c[k - months] - 1)
        if w is not None:
            W[at[k]] = w
    return W


def residual_score(r: np.ndarray, n: int) -> np.ndarray:
    """Last residual of a regression on the mean of all markets over n periods (the last included), divided by the residuals' deviation."""
    x = r[-n:]
    out = np.full(x.shape[1], np.nan)
    ok = np.isfinite(x).all(0)
    if len(x) < n or ok.sum() < 6:
        return out
    f = x[:, ok].mean(1)
    f0, y = f - f.mean(), x[:, ok] - x[:, ok].mean(0)
    e = y - np.outer(f0, f0 @ y / (f0 @ f0))
    sd = np.sqrt((e**2).sum(0) / (n - 2))
    out[ok] = np.divide(e[-1], sd, out=np.full(ok.sum(), np.nan), where=sd > 1e-12)
    return out


def reversal(close: np.ndarray, day, every: str, residual: bool, n: int) -> np.ndarray:
    """Buy the losers and sell the winners of the last period; `residual`: ranked by the part the common dollar move does not explain."""
    at = np.flatnonzero(month_ends(pd.Series(day)) if every == "month" else week_ends(day))
    r, W = _periods(close, at), np.full(close.shape, np.nan)
    for k in range(n, len(at)):          # both versions start on the same day
        score = residual_score(r[: k + 1], n)
        if not residual:
            score = np.where(np.isfinite(score), r[k], np.nan)
        w = top_and_bottom(-score)
        if w is not None:
            W[at[k]] = w
    return W


def index_residual(close: np.ndarray, day, n: int = 52, enter: float = 1.28) -> np.ndarray:
    """Column 0 against column 1: fade a weekly residual beyond `enter` deviations for one week, hedged with the slope."""
    at = np.flatnonzero(week_ends(day))
    r, W = _periods(close, at), np.full(close.shape, np.nan)
    for k in range(n, len(at)):
        y, x = r[k - n + 1: k + 1, 0], r[k - n + 1: k + 1, 1]
        if not np.isfinite(np.r_[y, x]).all():
            continue
        g = np.cov(x, y, bias=True)
        b = g[0, 1] / g[0, 0]
        e = y - y.mean() - b * (x - x.mean())
        z = e[-1] / np.sqrt(e @ e / (n - 2))
        W[at[k]] = np.array([-np.sign(z), np.sign(z) * b]) * (2 / (1 + abs(b))) if abs(z) > enter else 0.0
    return W
