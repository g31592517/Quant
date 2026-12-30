"""Normalised view and portfolio weights. Everything decided at the start of a month uses days before that month only."""
from __future__ import annotations

import numpy as np
import pandas as pd

ANNUAL, TARGET, WARM, GROSS_CAP, NET_CAP = 252, 0.10, 126, 6.0, 1.5


def month_starts(days: pd.DatetimeIndex) -> np.ndarray:
    m = days.to_period("M")
    return np.flatnonzero(np.append(True, m[1:] != m[:-1]))


def first_active(r: pd.DataFrame) -> pd.Series:
    """First day with a result other than zero."""
    return pd.Series({c: r.index[np.flatnonzero(r[c].fillna(0).to_numpy() != 0)[0]] if (r[c].fillna(0) != 0).any() else pd.NaT for c in r})


def vol_estimates(r: pd.DataFrame, window: int | None) -> pd.DataFrame:
    """One row per month start. `window` None: all days since the first position. Never below half of the long estimate; nan before WARM days."""
    X, starts = r.to_numpy(), month_starts(r.index)
    first = [np.flatnonzero(np.nan_to_num(X[:, j]) != 0) for j in range(X.shape[1])]
    out = np.full((len(starts), X.shape[1]), np.nan)
    for i, k in enumerate(starts):
        for j, f in enumerate(first):
            x = X[f[0]:k, j] if len(f) else X[:0, j]
            if len(x) >= WARM:
                long = x.std(ddof=1)
                out[i, j] = ANNUAL**0.5 * max(long / 2, x[-window:].std(ddof=1) if window else long) or np.nan
    return pd.DataFrame(out, r.index[starts], r.columns)


def erc_weights(cov: np.ndarray, sweeps: int = 200) -> np.ndarray:
    """Equal risk contributions, long only."""
    w = 1 / np.sqrt(np.diag(cov))
    for _ in range(sweeps):
        old = w.copy()
        for i in range(len(w)):
            b = cov[i] @ w - cov[i, i] * w[i]
            w[i] = (-b + np.sqrt(b * b + 4 * cov[i, i])) / (2 * cov[i, i])
        if np.max(np.abs(w - old) / w) < 1e-8:
            break
    return w


def distrusted_cov(x: pd.DataFrame, vol: pd.Series) -> np.ndarray:
    """Correlations halved, below zero counted as zero (docs/RISK.md)."""
    z = x.to_numpy() - x.to_numpy().mean(0)
    size = np.sqrt((z**2).sum(0))
    z = np.divide(z, size, out=np.zeros_like(z), where=size > 0)
    c = z.T @ z
    c = np.clip(c, 0, None) / 2
    np.fill_diagonal(c, 1.0)
    return c * np.outer(vol, vol)


def weights(r: pd.DataFrame, method: str, keep: pd.DataFrame | None = None) -> pd.DataFrame:
    """Factor on every member's native result per month. `keep` (month starts x members, bool): members held; others get 0 and their budget stays unused."""
    if method == "EC":
        w = pd.DataFrame({c: r[c].notna() for c in r}).iloc[month_starts(r.index)].astype(float)
        return w.div(w.sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0)
    vol = vol_estimates(r, {"ER": None, "IV": 63, "CA": 252}[method])
    out = {}
    for d, v in vol.iterrows():
        v = v.dropna()
        if v.empty:
            continue
        if method == "CA":
            past = r.loc[:d, v.index].iloc[:-1].iloc[-252:].fillna(0.0)
            cov = distrusted_cov(past, v)
            w = erc_weights(cov)
            w *= TARGET / np.sqrt(w @ cov @ w)
            out[d] = pd.Series(w, v.index)
        else:                                       # equal volatility each; the sum has the target volatility if results are unrelated
            out[d] = TARGET / v / np.sqrt(len(v))
    w = pd.DataFrame(out).T.reindex(index=vol.index, columns=r.columns).fillna(0.0)
    return w if keep is None else w * keep.reindex(index=w.index, columns=w.columns).fillna(False).astype(float)


def exposure_cube(expo: pd.DataFrame, members: dict[str, tuple[str, ...]], days: pd.DatetimeIndex) -> tuple[np.ndarray, list[str]]:
    """days x members x markets, signed position at the end of the day; a member with several implementations is their mean."""
    markets = sorted(expo.market.unique())
    cube = np.zeros((len(days), len(members), len(markets)))
    at, col = {d: i for i, d in enumerate(days)}, {m: i for i, m in enumerate(markets)}
    for j, names in enumerate(members.values()):
        x = expo[expo.implementation.isin(names) & expo.day.isin(days)]
        np.add.at(cube, (x.day.map(at).to_numpy(), j, x.market.map(col).to_numpy()), x.weight.to_numpy() / len(names))
    return cube, markets


def simulate(r: pd.DataFrame, w: pd.DataFrame, cube: np.ndarray, half: np.ndarray, gross_cap=GROSS_CAP, net_cap=NET_CAP, resize_x=1.0) -> dict:
    """One account. r: members' native net returns; w: factors at month starts; cube: native positions; half: half spread per market.

    The limits are checked every day on the positions of the evening before with today's factors; the whole portfolio shrinks if one is
    exceeded. Changing a factor while a position is open costs half a spread on the value changed. Row i of the result uses rows < i
    for every decision.
    """
    days, n = r.index, r.shape[1]
    F = w.reindex(days).ffill().fillna(0.0).to_numpy()
    R = r.fillna(0.0).to_numpy()
    before = np.concatenate([np.zeros((1, *cube.shape[1:])), cube[:-1]])
    held = F[:, :, None] * before
    gross, net = np.abs(held).sum((1, 2)), np.abs(held.sum(1)).max(1)
    shrink = np.minimum(1.0, np.minimum(np.divide(gross_cap, gross, out=np.full(len(days), np.inf), where=gross > 0), np.divide(net_cap, net, out=np.full(len(days), np.inf), where=net > 0)))
    G = F * shrink[:, None]
    change = np.abs(np.diff(G, axis=0, prepend=np.zeros((1, n))))
    resize = resize_x * change * (np.abs(before) * half).sum(2)
    part = G * R - resize
    end = G[:, :, None] * cube
    return {"net": pd.Series(part.sum(1), days), "parts": pd.DataFrame(part, days, r.columns), "resize": pd.Series(resize.sum(1), days), "factors": pd.DataFrame(G, days, r.columns),
            "gross": pd.Series(np.abs(end).sum((1, 2)), days), "netted": pd.Series(np.abs(end.sum(1)).sum(1), days), "by_market": np.abs(end.sum(1)), "shrunk": float((shrink < 1).mean())}
