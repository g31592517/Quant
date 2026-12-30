"""Measures shared by the Phase 3B scripts. Daily returns are shares of equity; definitions in docs/M5_3B_PROTOCOL.md."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import norm, skew

from hqte.stats.metrics import longest, newey_west

ANNUAL = 252


def curve_metrics(r: pd.Series) -> dict:
    """From the equity curve of compounded daily returns; zero days included."""
    r = r.dropna()
    v = np.concatenate([[1.0], (1 + r).cumprod().to_numpy()])
    top = np.maximum.accumulate(v)
    x, active = r.to_numpy(), int((r != 0).sum())
    ok = len(x) >= 60 and active >= 10 and x.std() > 0
    down = np.sqrt(np.mean(np.minimum(x, 0) ** 2))
    fall = np.max(top - v)
    return {"days": len(x), "active_days": active, "return": v[-1] - 1, "sum": x.sum(), "per_year": v[-1] ** (ANNUAL / max(len(x), 1)) - 1, "vol": x.std(ddof=1) * ANNUAL**0.5 if len(x) > 1 else np.nan,
            "sharpe": x.mean() / x.std(ddof=1) * ANNUAL**0.5 if ok else np.nan, "sortino": x.mean() / down * ANNUAL**0.5 if ok and down > 0 else np.nan,
            "max_drawdown": float(np.max(1 - v / top)), "recovery": (v[-1] - 1) / fall if fall > 0 else np.nan, "skew": float(skew(x)) if ok else np.nan,
            "worst_5pct": np.sort(x)[: max(1, len(x) // 20)].mean() if len(x) else np.nan}


def event_metrics(e: pd.DataFrame) -> dict:
    """Trades, periods or evenings: one row is one event, whatever the number of orders in it."""
    if e.empty:
        return {"events": 0}
    n, w, l = e.net, e.net[e.net > 0], e.net[e.net <= 0]
    return {"events": len(n), "win_rate": len(w) / len(n), "avg_win": w.mean() if len(w) else np.nan, "avg_loss": l.mean() if len(l) else np.nan,
            "profit_factor": w.sum() / -l.sum() if l.sum() < 0 else np.nan, "expectancy": n.mean(), "expectancy_gross": e.gross.mean(), "days_held": e.days.mean(),
            "wins_in_a_row": longest(n > 0), "losses_in_a_row": longest(n <= 0), "mfe": e.mfe.mean(), "mae": e.mae.mean(), "mfe_largest": e.mfe.max(), "mae_largest": e.mae.min()}


def monte_carlo_drawdown(net, scale=1.0, n=10_000, seed=1) -> dict:
    """Order of events shuffled; sum curve, no compounding. Says nothing about an edge."""
    x = np.asarray(net, float) * scale
    if len(x) < 10:
        return {"real": np.nan, "median": np.nan, "p95": np.nan, "place": np.nan}
    dd = lambda c: np.max(np.maximum.accumulate(np.maximum(c, 0), axis=-1) - c, axis=-1)
    rng, out = np.random.default_rng(seed), []
    for _ in range(0, n, 500):
        out.append(dd(np.cumsum(rng.permuted(np.tile(x, (500, 1)), axis=1), axis=1)))
    out, real = np.concatenate(out), float(dd(np.cumsum(x)))
    return {"real": real, "median": float(np.median(out)), "p95": float(np.quantile(out, 0.95)), "place": float((out <= real).mean())}


def one_sided(r) -> float:
    r = pd.Series(r).dropna()
    return float(norm.sf(newey_west(r)["t"])) if len(r) >= 60 and r.std() > 0 else np.nan


def yearly_interval(r) -> tuple[float, float, float]:
    """Mean a year with its 95 % interval, arithmetic."""
    q = newey_west(pd.Series(r).dropna())
    return q["mean"] * ANNUAL, q["low"] * ANNUAL, q["high"] * ANNUAL


def block_index(n: int, draws: int, block: int, rng) -> np.ndarray:
    """Stationary bootstrap: draws x n positions."""
    new = rng.random((draws, n)) < 1 / block
    new[:, 0] = True
    begin = np.where(new, rng.integers(0, n, (draws, n)), 0)
    pos = np.maximum.accumulate(np.where(new, np.arange(n), 0), axis=1)
    return (np.take_along_axis(begin, pos, 1) + np.arange(n) - pos) % n


def sharpe_gain(a: pd.Series, b: pd.Series, draws=4000, block=20, seed=1) -> dict:
    """Sharpe of a minus Sharpe of b on common days; one-sided p for "a is not better" from a centred block bootstrap."""
    x = pd.concat([a, b], axis=1).dropna().to_numpy()
    sr = lambda z: z.mean(-2) / z.std(-2) * ANNUAL**0.5
    if len(x) < 250 or (x.std(0) == 0).any():
        return {"gain": np.nan, "p": np.nan}
    real = np.subtract(*sr(x))
    rng, sim = np.random.default_rng(seed), []
    for _ in range(0, draws, 250):
        s = sr(x[block_index(len(x), 250, block, rng)])
        sim.append(s[:, 0] - s[:, 1])
    sim = np.concatenate(sim)
    return {"gain": float(real), "p": float((1 + np.sum(sim - real >= real)) / (draws + 1))}


def walk_forward(variants: pd.DataFrame, first_year: int) -> tuple[pd.Series, dict]:
    """Each January the variant with the best Sharpe ratio so far (at least 200 days of its own) is held for the year."""
    out, chosen = [], {}
    for y in range(first_year, variants.index[-1].year + 1):
        past, now = variants[variants.index.year < y], variants[variants.index.year == y]
        ok = [c for c in variants if past[c].notna().sum() >= 200 and past[c].std() > 0]
        if not ok:
            continue
        sr = {c: past[c].mean() / past[c].std() for c in ok}
        chosen[y] = max(sr, key=sr.get)
        out.append(now[chosen[y]].fillna(0.0))
    return (pd.concat(out) if out else pd.Series(dtype=float)), chosen


def stationary_shuffle(x: np.ndarray, block: int, rng) -> np.ndarray:
    """Rows drawn in blocks: keeps volatility clusters and the correlation between columns, removes nothing else."""
    return x[block_index(len(x), 1, block, rng)[0]]
