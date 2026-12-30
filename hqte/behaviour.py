"""Market-behaviour hypotheses H1-H7. Rules fixed in docs/M2_PROTOCOL.md before any result.

Every question about direction is written as mean(x_t * y_t) = 0, where x is known at the decision and y is the
demeaned return that follows. Null model: the sign of y is random per block of weeks. This keeps the size of all
moves, hence the volatility clusters and the daily pattern, and removes any information about direction.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from hqte.data.bars import NY, WEEK

MASK = (16, 17, 18)  # New York hours around the daily close: wide quotes at the bid imitate reversals
SESSIONS = {"Asia": (19, 3), "London": (3, 8), "New York": (8, 16)}
HOURS = dict(vol=120, year=24 * 250)


@dataclass
class Market:
    symbol: str
    h: pd.DataFrame   # hourly
    d: pd.DataFrame   # daily, 16:00 to 16:00 New York
    cost_bp: float = 0.0
    swap_bp: float = 0.0   # mean of both sides per night


@dataclass
class Row:
    hypothesis: str
    test: str
    symbol: str
    n: int
    effect: float          # correlation-like size; > 0 continuation, < 0 reversal (H3: extra expansion)
    p: float
    first: float = np.nan  # effect in the first and second half
    second: float = np.nan
    trade_bp: float = np.nan  # mean result of a costless trade in the direction found
    cost_bp: float = np.nan
    extra: dict = field(default_factory=dict)


def flip_p(z: np.ndarray, block: np.ndarray, rng, n_draws: int) -> float:
    """Two-sided p-value of sum(z) = 0 when every block's sign is random."""
    s = np.bincount(np.unique(block, return_inverse=True)[1], weights=z)
    s = s[s != 0]
    if len(s) < 6:
        return np.nan
    hit, done = 0, 0
    while done < n_draws:
        k = min(1000, n_draws - done)
        hit += int((np.abs((rng.integers(0, 2, (k, len(s))) * 2 - 1) @ s) >= abs(s.sum()) * (1 - 1e-12)).sum())
        done += k
    return (1 + hit) / (n_draws + 1)


def prepare(symbol: str, h1: pd.DataFrame, cost_bp=0.0, swap_bp=0.0, min_hours=15) -> Market:
    h = h1.reset_index(drop=True)
    ny = pd.to_datetime(h.opened_at, unit="s", utc=True).dt.tz_convert(NY)
    hour = ny.dt.hour.to_numpy()
    lc = np.log(h.close.to_numpy(float))
    gap = np.append(True, np.diff(h.opened_at.to_numpy("int64")) != 3600)
    r = np.append(np.nan, np.diff(lc))
    bad = gap | np.isin(hour, MASK)
    H = pd.DataFrame({"at": h.closed_at.to_numpy("int64"), "hour": hour, "r": np.where(bad, np.nan, r), "logc": lc})
    H["sd"] = pd.Series(H.r**2).ewm(halflife=HOURS["vol"], min_periods=500).mean() ** 0.5
    # days run from 16:00 to 16:00 New York; the range leaves out the masked hours
    day = (ny.dt.tz_localize(None) + pd.Timedelta(hours=8)).dt.normalize()
    ok = ~np.isin(hour, MASK)
    g = pd.DataFrame({"day": day, "high": h.high, "low": h.low, "logc": lc, "at": H["at"], "r2": H.r**2})[ok].groupby("day")
    D = g.agg(high=("high", "max"), low=("low", "min"), logc=("logc", "last"), at=("at", "max"), rv=("r2", "sum"), hours=("logc", "size")).reset_index()
    D = D[D.hours >= min_hours].reset_index(drop=True)  # 21 is a full day
    D["r"] = D.logc.diff()
    D["sd"] = (D.r**2).ewm(halflife=30, min_periods=60).mean() ** 0.5
    D["range"] = np.log(D.high / D.low)
    return Market(symbol, H, D, cost_bp, swap_bp)


def _between(at, lo, hi):
    return (at >= (lo if lo is not None else -np.inf)) & (at <= (hi if hi is not None else np.inf))


def _row(hyp, name, m, x, y_raw, sd, at, rng, draws, weeks=1, nights=0.0, extra=None) -> Row:
    """x: signal, y_raw: following log return, sd: volatility known at the decision."""
    ok = np.isfinite(x) & np.isfinite(y_raw) & np.isfinite(sd) & (sd > 0)
    x, y_raw, sd, at = x[ok], y_raw[ok], sd[ok], at[ok]
    if ok.sum() < 30:
        return Row(hyp, name, m.symbol, int((x != 0).sum()), np.nan, np.nan)
    y = y_raw / sd
    z = x * (y - y.mean())
    size = np.sqrt(np.mean(x**2) * np.mean(y**2)) or np.nan
    half = at < np.median(at[x != 0]) if (x != 0).any() else at < 0
    eff = lambda q: z[q].mean() / size if q.any() else np.nan
    side = np.sign(z.sum()) * np.sign(x)
    return Row(hyp, name, m.symbol, int((x != 0).sum()), z.mean() / size, flip_p(z, at // (WEEK * weeks), rng, draws), eff(half), eff(~half),
               float((side * (y_raw - y_raw.mean()))[x != 0].mean() * 1e4) if (x != 0).any() else np.nan, m.cost_bp + nights * m.swap_bp, extra or {})


def ahead(v: np.ndarray, k: int) -> np.ndarray:
    """v[i+k] - v[i], nan at the end."""
    out = np.full(len(v), np.nan)
    out[:-k] = v[k:] - v[:-k]
    return out


def _next(r: np.ndarray, k: int = 1) -> np.ndarray:
    return np.append(r[k:], np.full(k, np.nan))


def _inside(y: np.ndarray, at, k: int, hi) -> np.ndarray:
    """Remove results that end after the block: they belong to the next block."""
    y = np.array(y, float)
    if hi is not None:
        y[_next(np.asarray(at, float), k) > hi] = np.nan
    return y


def h1_extremes(m, lo, hi, rng, draws):
    H, D, out = m.h, m.d, []
    q = lambda s, n, mn: (s.shift().rolling(n, min_periods=mn).quantile(0.01), s.shift().rolling(n, min_periods=mn).quantile(0.99))
    a, b = q(H.r, HOURS["year"], 3000)
    eh = np.where(H.r > b, 1.0, np.where(H.r < a, -1.0, 0.0)) * np.where(a.notna(), 1, np.nan)
    a, b = q(D.r, 250, 120)
    ed = np.where(D.r > b, 1.0, np.where(D.r < a, -1.0, 0.0)) * np.where(a.notna(), 1, np.nan)
    ih, idd = _between(H["at"], lo, hi).to_numpy(copy=True), _between(D["at"], lo, hi).to_numpy(copy=True)
    for name, e, y, sd, at, w, nights, use in (
            ("1 h move, next hour", eh, _inside(_next(H.r.to_numpy()), H["at"], 1, hi), H.sd, H["at"], 1, 0, ih),
            ("1 h move, next 24 h", eh, _inside(ahead(H.logc.to_numpy(), 23), H["at"], 23, hi), H.sd * 23**0.5, H["at"], 1, 1.4, ih),
            ("1 day move, next day", ed, _inside(_next(D.r.to_numpy()), D["at"], 1, hi), D.sd, D["at"], 1, 1.4, idd),
            ("1 day move, next 5 days", ed, _inside(ahead(D.logc.to_numpy(), 5), D["at"], 5, hi), D.sd * 5**0.5, D["at"], 4, 7, idd)):
        u = {}
        yy, ss = np.asarray(y)[use], np.asarray(sd)[use]
        for side, label in ((1, "after a rise"), (-1, "after a fall"), (0, "all others")):
            v = (yy / ss)[(e[use] == side) & np.isfinite(yy) & np.isfinite(ss)]
            if len(v):
                u[label] = {"n": len(v), "mean": v.mean(), "q05": np.quantile(v, .05), "median": np.median(v), "q95": np.quantile(v, .95), "sd": v.std()}
        out.append(_row("H1", name, m, e[use], yy, ss, np.asarray(at)[use], rng, draws, w, nights, u))
    return out


def h2_volatility_jump(m, lo, hi, rng, draws):
    D = m.d
    ratio = D.rv / D.rv.shift().rolling(22).mean()
    jump = ratio > ratio.shift().rolling(250, min_periods=120).quantile(0.90)
    x = np.where(jump, np.sign(D.r), 0.0) * np.where(ratio.shift().rolling(250, min_periods=120).count() >= 120, 1, np.nan)
    use = _between(D["at"], lo, hi).to_numpy(copy=True)
    use &= np.append(use[1:], False)
    f = lambda v: np.asarray(v)[use]
    return [_row("H2", "volatility jump, next day", m, x[use], f(_next(D.r.to_numpy())), f(D.sd), f(D["at"]), rng, draws, 1, 1.4),
            _row("H2", "volatility jump, next 5 days", m, x[use], f(_inside(ahead(D.logc.to_numpy(), 5), D["at"], 5, hi)), f(D.sd * 5**0.5), f(D["at"]), rng, draws, 4, 7)]


def h3_compression(m, lo, hi, rng, draws):
    """Log range of the next day against a HAR forecast with weekday effects, refitted every 20 days on past days only."""
    D = m.d
    lr = np.log(D["range"])
    wd = pd.get_dummies(D.day.dt.dayofweek.shift(-1).fillna(0).astype(int)).reindex(columns=range(5), fill_value=0).to_numpy(float)
    X = np.column_stack([wd, lr, lr.rolling(5).mean(), lr.rolling(22).mean()])
    y = _next(lr.to_numpy())
    good = np.isfinite(X).all(1) & np.isfinite(y)
    fc = np.full(len(D), np.nan)
    for i in range(250, len(D), 20):
        past = np.flatnonzero(good[: i - 1])     # the target of row i-1 is day i: not used
        if len(past) >= 200:
            beta = np.linalg.lstsq(X[past], y[past], rcond=None)[0]
            fc[i:i + 20] = X[i:i + 20] @ beta
    low = (lr <= lr.shift().rolling(250, min_periods=120).quantile(0.10)).to_numpy()
    use = _between(D["at"], lo, hi).to_numpy(copy=True)
    use &= np.append(use[1:], False)
    e, ev, at = (y - fc)[use], low[use].astype(float), D["at"].to_numpy()[use]
    raw = (y - lr.to_numpy())[use]
    k = np.isfinite(e)
    r = _row("H3", "narrowest 10 % of days, next day", m, ev[k], e[k], np.ones(k.sum()), at[k], rng, draws)
    r.trade_bp, r.cost_bp = np.nan, np.nan
    if (ev[k] > 0).any():
        r.extra = {"raw_expansion": float(np.exp(raw[k][ev[k] > 0].mean()) - 1), "above_forecast": float(np.exp(e[k][ev[k] > 0].mean() - e[k].mean()) - 1)}
    return [r]


def _session(hour):
    out = np.full(len(hour), "", dtype=object)
    for s, (a, b) in SESSIONS.items():
        out[(hour >= a) & (hour < b) if a < b else (hour >= a) | (hour < b)] = s
    return out


def _df_t(logp):
    """t-value of b in dp = a + b p, for paths in columns; also b."""
    x, y = logp[:-1] - logp[:-1].mean(0), np.diff(logp, axis=0)
    y = y - y.mean(0)
    sxx = (x * x).sum(0)
    b = (x * y).sum(0) / sxx
    s2 = ((y - b * x) ** 2).sum(0) / (len(x) - 2)
    return b / np.sqrt(s2 / sxx), b


def h4_reversion(m, lo, hi, rng, draws):
    H, D, out = m.h, m.d, []
    r, sd, at = H.r.to_numpy(), H.sd.to_numpy(), H["at"].to_numpy()
    use = _between(H["at"], lo, hi).to_numpy(copy=True)
    use &= np.append(use[1:], False)
    y, r0 = _next(r), np.nan_to_num(r) / sd
    vr = lambda s, q: sum(2 * (1 - k / q) * pd.Series(s).shift(k - 1).fillna(0).to_numpy() for k in range(1, q))
    for q in (2, 4, 24):
        out.append(_row("H4", f"variance ratio {q} h", m, vr(r0, q)[use], y[use], sd[use], at[use], rng, draws))
    u = _between(D["at"], lo, hi).to_numpy(copy=True)
    u &= np.append(u[1:], False)
    out.append(_row("H4", "variance ratio 5 days", m, vr(np.nan_to_num(D.r.to_numpy()) / D.sd.to_numpy(), 5)[u], _next(D.r.to_numpy())[u], D.sd.to_numpy()[u], D["at"].to_numpy()[u], rng, draws, 1, 1.4))
    ses = _session(H.hour.to_numpy())
    rank = H.sd.shift().rolling(HOURS["year"], min_periods=3000).rank(pct=True).to_numpy()
    after = _session(np.append(H.hour.to_numpy()[1:], 17))
    for s in SESSIONS:
        k = use & (after == s)
        out.append(_row("H4", f"next hour in {s}", m, r0[k], y[k], sd[k], at[k], rng, draws))
    for name, a, b in (("low", 0, 1 / 3), ("middle", 1 / 3, 2 / 3), ("high", 2 / 3, 1)):
        k = use & (rank > a) & (rank <= b)
        out.append(_row("H4", f"next hour, {name} volatility", m, r0[k], y[k], sd[k], at[k], rng, draws))
    v = D.r.to_numpy()[_between(D["at"], lo, hi).to_numpy(copy=True)]
    v = v[np.isfinite(v)] - np.nanmean(v)
    t, b = _df_t(np.cumsum(v)[:, None])
    sims, n = [], min(draws, 2000)
    for _ in range(0, n, 500):
        f = v[:, None] * (rng.integers(0, 2, (len(v), 500)) * 2 - 1)
        sims.append(_df_t(np.cumsum(f - f.mean(0), axis=0))[0])  # the real path is demeaned as well
    sims = np.concatenate(sims)
    out.append(Row("H4", "Ornstein-Uhlenbeck, daily price", m.symbol, len(v), float(b[0]), (1 + (sims <= t[0]).sum()) / (len(sims) + 1), extra={"half_life_days": float(np.log(2) / -b[0]) if b[0] < 0 else None}))
    return out


def h5_sessions(m, lo, hi, rng, draws):
    H = m.h
    ses = _session(H.hour.to_numpy())
    run = np.cumsum(np.append(True, (ses[1:] != ses[:-1]) | (np.diff(H["at"]) > 6 * 3600)))
    k = ses != ""
    g = pd.DataFrame({"run": run, "s": ses, "r": H.r, "at": H["at"], "sd": H.sd})[k].groupby("run").agg(s=("s", "first"), r=("r", "sum"), n=("r", "count"), at=("at", "max"), begin=("at", "min"), sd=("sd", "last")).reset_index()
    need = g.s.map({"Asia": 6, "London": 4, "New York": 6})
    g = g[g.n >= need].reset_index(drop=True)
    nxt = g.shift(-1)
    order = {"Asia": "London", "London": "New York", "New York": "Asia"}
    ok = (nxt.s == g.s.map(order)) & (nxt.begin - g["at"] < 72 * 3600) & _between(g["at"], lo, hi) & (nxt["at"] <= (hi if hi is not None else np.inf))
    width = g.s.map({"Asia": 8, "London": 5, "New York": 8}) ** 0.5
    w2 = nxt.s.map({"Asia": 8, "London": 5, "New York": 8}) ** 0.5
    x, y, sd, at = (g.r / g.sd / width).to_numpy(), nxt.r.to_numpy(), (g.sd * w2).to_numpy(), g["at"].to_numpy()
    out, slopes = [], []
    for a, b in order.items():
        q = (ok & (g.s == a)).to_numpy()
        out.append(_row("H5", f"{a} to {b}", m, x[q], y[q], sd[q], at[q], rng, draws, 1, 1 if b == "Asia" else 0))
        f = np.isfinite(x) & np.isfinite(y / sd) & q
        xx, yy = x[f] - x[f].mean(), (y / sd)[f] - (y / sd)[f].mean()
        slope = (xx @ yy) / (xx @ xx)
        slopes.append((slope, np.sum((xx * (yy - slope * xx)) ** 2) / (xx @ xx) ** 2))
    est, var = np.array(slopes).T
    from scipy.stats import chi2
    mean = (est / var).sum() / (1 / var).sum()
    out.append(Row("H5", "same slope in all sessions", m.symbol, int(ok.sum()), float(est.max() - est.min()), float(chi2.sf(((est - mean) ** 2 / var).sum(), 2)), extra=dict(zip(order, est.tolist()))))
    return out


def _joint(r, lags=5):
    """Sum of squared autocorrelation t-values that allow for changing variance; paths in columns."""
    q = 0.0
    for k in range(1, lags + 1):
        c = r[k:] * r[:-k]
        q = q + c.sum(0) ** 2 / (c**2).sum(0)
    return q


def h6_sequences(m, lo, hi, rng, draws):
    out = []
    n = min(draws, 2000)
    for name, T, w in (("5 daily autocorrelations", m.d, 100), ("5 hourly autocorrelations", m.h, 100)):
        k = _between(T["at"], lo, hi).to_numpy(copy=True)
        v = (T.r / T.sd).to_numpy()[k]
        v = np.nan_to_num(v - np.nanmean(v))
        q = _joint(v[:, None])[0]
        c = np.column_stack([np.append(v[j:] * v[:-j], np.zeros(j)) for j in range(1, 6)])
        # the sign of a day's product with an earlier return is random under the null
        sims = []
        for _ in range(0, n, w):
            sims.append(_joint(v[:, None] * (rng.integers(0, 2, (len(v), w), dtype=np.int8) * 2 - 1)))
        sims = np.concatenate(sims)
        out.append(Row("H6", name, m.symbol, int((v != 0).sum()), float(c[:, 0].sum() / (v @ v)), (1 + (sims >= q).sum()) / (len(sims) + 1)))
    D = m.d
    k = _between(D["at"], lo, hi).to_numpy(copy=True)
    r = D.r.to_numpy()
    s = np.sign(r - np.nanmedian(r[k]))[k]
    s = s[np.isfinite(s) & (s != 0)]
    changes = (s[1:] != s[:-1]).mean()
    from scipy.stats import norm
    out.append(Row("H6", "number of daily runs", m.symbol, len(s), float(1 - 2 * changes), float(2 * norm.sf(abs(changes - 0.5) * 2 * np.sqrt(len(s) - 1)))))
    sg = pd.Series(np.sign(r))
    x = np.where((sg == sg.shift()) & (sg == sg.shift(2)), sg, 0.0)
    u = k & np.append(k[1:], False)
    out.append(_row("H6", "after 3 days in one direction", m, x[u], _next(r)[u], D.sd.to_numpy()[u], D["at"].to_numpy()[u], rng, draws, 1, 1.4))
    return out


SINGLE = (h1_extremes, h2_volatility_jump, h3_compression, h4_reversion, h5_sessions, h6_sequences)


def h7_lead_lag(a: Market, b: Market, lo, hi, rng, draws) -> list[Row]:
    """Does a's last return say something about b's next one beyond b's own last return? Common bars only."""
    out = []
    for name, A, B, nights in (("next hour", a.h, b.h, 0), ("next day", a.d, b.d, 1.4)):
        T = A[["at", "r", "sd"]].merge(B[["at", "r", "sd"]], on="at", suffixes=("_a", "_b"))
        xa, xb = (T.r_a / T.sd_a).to_numpy(), (T.r_b / T.sd_b).to_numpy()
        y = _next(T.r_b.to_numpy())
        y[np.append(np.diff(T["at"]) > (3600 if nights == 0 else 5 * 86400), True)] = np.nan
        use = _between(T["at"], lo, hi).to_numpy(copy=True)
        use &= np.append(use[1:], False)
        k = use & np.isfinite(xa) & np.isfinite(xb) & np.isfinite(y)
        g = (xa[k] @ xb[k]) / (xb[k] @ xb[k])
        r = _row("H7", f"{a.symbol} leads {b.symbol}, {name}", b, xa[k] - g * xb[k], y[k], T.sd_b.to_numpy()[k], T["at"].to_numpy()[k], rng, draws, 1, nights)
        out.append(r)
    return out
