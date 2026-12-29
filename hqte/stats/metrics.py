"""Metrics and uncertainty of docs/VALIDATION.md."""
from __future__ import annotations

from itertools import combinations
from math import e as EULER_E, sqrt

import numpy as np
import pandas as pd
from scipy.stats import kurtosis, norm, skew


def longest(flags) -> int:
    best = run = 0
    for f in flags:
        run = run + 1 if f else 0
        best = max(best, run)
    return best


def trade_metrics(tr: pd.DataFrame) -> dict:
    n = len(tr)
    if not n:
        return {"trades": 0}
    win, loss = tr[tr.net > 0], tr[tr.net <= 0]
    aw, al = win.net.mean() if len(win) else 0.0, -loss.net.mean() if len(loss) else 0.0
    wr = len(win) / n
    return {
        "trades": n, "wins": len(win), "losses": len(loss), "win_rate": wr, "avg_win": aw, "avg_loss": al,
        "breakeven_win_rate": al / (aw + al) if aw + al else np.nan, "reward_risk": aw / al if al else np.nan,
        "expectancy": wr * aw - (1 - wr) * al, "expectancy_r": tr.r.mean(), "gross_r": (tr.gross / tr.risk_usd).mean(),
        "profit_factor": win.net.sum() / -loss.net.sum() if loss.net.sum() else np.nan, "net": tr.net.sum(),
        "gross": tr.gross.sum(), "spread_cost": tr.spread_cost.sum(), "swap": tr.swap.sum(),
        "slippage": tr.slippage.sum(), "commission": tr.commission.sum(),
        "max_consecutive_wins": longest(tr.net > 0), "max_consecutive_losses": longest(tr.net <= 0),
        "avg_days": tr.days.mean(), "mfe_r": tr.mfe_r.mean(), "mae_r": tr.mae_r.mean(),
    }


def equity_metrics(eq: pd.Series, equity0: float) -> dict:
    v = np.concatenate([[equity0], eq.to_numpy()])
    r = np.diff(v) / v[:-1]
    dd = 1 - v / np.maximum.accumulate(v)
    sd, down = r.std(ddof=1), sqrt(np.mean(np.minimum(r, 0) ** 2))
    worst = np.sort(r)[: max(1, len(r) // 20)]
    return {
        "return": v[-1] / equity0 - 1, "max_drawdown": dd.max(), "sharpe": r.mean() / sd * sqrt(252) if sd else np.nan,
        "sortino": r.mean() / down * sqrt(252) if down else np.nan,
        "recovery": (v[-1] - equity0) / np.max(np.maximum.accumulate(v) - v) if dd.max() else np.nan,
        "skew": float(skew(r)), "worst_5pct_day": worst.mean(),
    }


def bootstrap_mean(x, n_boot=10_000, block=5, seed=1) -> dict:
    """Stationary block bootstrap: 95 % interval and two-sided p-value for mean = 0."""
    x = np.asarray(x, float)
    n = len(x)
    if n < 10:
        return {"mean": x.mean() if n else np.nan, "low": np.nan, "high": np.nan, "p": np.nan}
    rng = np.random.default_rng(seed)
    means = np.empty(n_boot)
    for a in range(0, n_boot, 1000):
        k = min(1000, n_boot - a)
        new = rng.random((k, n)) < 1 / block
        new[:, 0] = True
        begin = np.where(new, rng.integers(0, n, (k, n)), 0)
        pos = np.maximum.accumulate(np.where(new, np.arange(n), 0), axis=1)
        idx = (np.take_along_axis(begin, pos, 1) + np.arange(n) - pos) % n
        means[a:a + k] = x[idx].mean(1)
    m = x.mean()
    p = (1 + np.sum(np.abs(means - m) >= abs(m))) / (n_boot + 1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    return {"mean": m, "low": lo, "high": hi, "p": p}


def benjamini_hochberg(p, q=0.10) -> np.ndarray:
    p = np.asarray(p, float)
    ok, valid = np.zeros(len(p), bool), np.flatnonzero(~np.isnan(p))
    order = valid[np.argsort(p[valid])]
    passed = np.flatnonzero(p[order] <= q * np.arange(1, len(order) + 1) / max(1, len(order)))
    if len(passed):
        ok[order[: passed[-1] + 1]] = True
    return ok


def deflated_sharpe(r, trial_sharpes) -> float:
    """Bailey and Lopez de Prado: probability that the true daily Sharpe ratio exceeds the best expected by luck."""
    r, s = np.asarray(r, float), np.asarray(trial_sharpes, float)
    n, sr = len(s), r.mean() / r.std(ddof=1)
    g = 0.5772156649
    best = s.std(ddof=1) * ((1 - g) * norm.ppf(1 - 1 / n) + g * norm.ppf(1 - 1 / (n * EULER_E)))
    k = kurtosis(r, fisher=False)
    return float(norm.cdf((sr - best) * sqrt(len(r) - 1) / sqrt(1 - skew(r) * sr + (k - 1) / 4 * sr**2)))


def pbo(returns: np.ndarray, blocks=16) -> float:
    """Probability of backtest overfitting by CSCV. Columns are variants, rows are days."""
    cut = len(returns) // blocks * blocks
    parts = returns[:cut].reshape(blocks, -1, returns.shape[1])
    s1, s2, n = parts.sum(1), (parts**2).sum(1), parts.shape[1]
    bad = total = 0
    for pick in combinations(range(blocks), blocks // 2):
        m = np.zeros(blocks, bool)
        m[list(pick)] = True
        sr = []
        for side in (m, ~m):
            k = n * blocks // 2
            mean = s1[side].sum(0) / k
            var = s2[side].sum(0) / k - mean**2
            sr.append(mean / np.sqrt(np.where(var > 0, var, np.inf)))
        rank = (sr[1] < sr[1][np.argmax(sr[0])]).sum() + 1
        bad += rank / (returns.shape[1] + 1) <= 0.5
        total += 1
    return bad / total


def newey_west(r, lags=10) -> dict:
    """Mean of daily returns with standard error robust to serial correlation; two-sided p-value for mean = 0."""
    r = np.asarray(r, float)
    n, d = len(r), r - r.mean()
    var = d @ d / n + 2 * sum((1 - k / (lags + 1)) * (d[k:] @ d[:-k]) / n for k in range(1, lags + 1))
    if var <= 0:
        return {"mean": r.mean(), "t": np.nan, "p": np.nan, "low": np.nan, "high": np.nan}
    se = sqrt(var / n)
    t = r.mean() / se
    return {"mean": r.mean(), "t": t, "p": float(2 * norm.sf(abs(t))), "low": r.mean() - 1.96 * se, "high": r.mean() + 1.96 * se}
