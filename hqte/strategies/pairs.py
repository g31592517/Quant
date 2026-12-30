"""B5 cointegration, B7 Kalman and B6 distance / cointegration / copula. Rules fixed in docs/M3_PROTOCOL.md.

Every method turns closes of two markets into the same daily table for one trading window:
`side` (+1 buy A and sell B, -1 the reverse, 0 none), `out_long`, `out_short` (close that side), `wa`, `wb` (weights of A and B
for side +1, gross value 2). Row i uses closes up to row i only.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import lgamma, log, log1p, pi, sqrt

import numpy as np
import pandas as pd
from scipy import stats
from scipy.optimize import minimize_scalar

ADF_CRITICAL = -3.38      # Engle-Granger, as in the B5 paper
TRACE_CRITICAL = 13.43    # Johansen, as in the B5 paper
FORMATION = 250


@dataclass(frozen=True)
class PairConfig:
    name: str
    method: str              # coint, kalman, distance, copula
    months: int              # length of a trading window
    screen: str              # "both": Engle-Granger and Johansen; "eg": Engle-Granger; "none"
    enter: float = 2.0
    out_long: float = 0.0    # close a long spread when z is above this
    out_short: float = 0.0
    stop: float | None = None        # loss as a share of the pair's capital
    max_days: int | None = None
    discount: float | None = None    # Kalman: None = chosen by likelihood on the formation year


B5 = PairConfig("B5 cointegration", "coint", 4, "both", out_long=-0.5, out_short=0.75, stop=0.07, max_days=50)
B5_ALL = PairConfig("B5 without screening", "coint", 4, "none", out_long=-0.5, out_short=0.75, stop=0.07, max_days=50)
B7 = PairConfig("B7 Kalman, fitted speed", "kalman", 4, "both", stop=0.07, max_days=50)
B7_ALL = PairConfig("B7 fitted speed, without screening", "kalman", 4, "none", stop=0.07, max_days=50)
B7_SLOW = PairConfig("B7 Kalman, one-year memory", "kalman", 4, "both", stop=0.07, max_days=50, discount=1 - 1 / FORMATION)
B7_SLOW_ALL = PairConfig("B7 one-year memory, without screening", "kalman", 4, "none", stop=0.07, max_days=50, discount=1 - 1 / FORMATION)
B6 = (PairConfig("B6 distance", "distance", 6, "none"), PairConfig("B6 cointegration", "coint6", 6, "eg"), PairConfig("B6 copula", "copula", 6, "none"))


# ---------------------------------------------------------------- cointegration

def adf_t(e: np.ndarray) -> float:
    """Dickey-Fuller t-value of regression residuals, no constant, one lagged difference."""
    d = np.diff(e)
    X = np.column_stack([e[1:-1], d[:-1]])
    b, _, _, _ = np.linalg.lstsq(X, d[1:], rcond=None)
    u = d[1:] - X @ b
    return float(b[0] / np.sqrt(u @ u / (len(u) - 2) * np.linalg.inv(X.T @ X)[0, 0]))


def hedge(y: np.ndarray, x: np.ndarray) -> tuple[float, float]:
    g = np.cov(x, y, bias=True)
    beta = g[0, 1] / g[0, 0]
    return float(y.mean() - beta * x.mean()), float(beta)


def johansen_trace(y: np.ndarray, x: np.ndarray) -> float:
    """Trace statistic for no cointegration between two series: constant, one lagged difference."""
    Z = np.column_stack([y, x])
    d = np.diff(Z, axis=0)
    W = np.column_stack([np.ones(len(d) - 1), d[:-1]])
    res = lambda M: M - W @ np.linalg.lstsq(W, M, rcond=None)[0]
    r0, r1 = res(d[1:]), res(Z[1:-1])
    n = len(r0)
    s00, s11, s01 = r0.T @ r0 / n, r1.T @ r1 / n, r0.T @ r1 / n
    lam = np.linalg.eigvals(np.linalg.solve(s11, s01.T) @ np.linalg.solve(s00, s01)).real
    return float(-n * np.log(1 - np.clip(lam, 0, 1 - 1e-12)).sum())


def screened(ya: np.ndarray, yb: np.ndarray, screen: str) -> bool:
    if screen == "none":
        return True
    a, b = hedge(ya, yb)
    if b <= 0 or adf_t(ya - a - b * yb) > ADF_CRITICAL:
        return False
    return screen == "eg" or johansen_trace(ya, yb) > TRACE_CRITICAL


# ---------------------------------------------------------------- Kalman filter

def kalman(y: np.ndarray, x: np.ndarray, delta: float, p0: float = 1000.0, n0: float = 3.0, d0: float | None = None):
    """Regression y = a_t + b_t x with coefficients that drift; discount `delta` sets the speed.

    Recursions and learned noise as in Triantafyllopoulos and Montana (2011), section 4.1, applied to the hedge regression.
    Returns the standardised one-step forecast error, b_t after row t, and the predictive log-likelihood of each row.
    """
    y, x = y.tolist(), x.tolist()
    a, b, n, d = 0.0, 1.0, n0, d0 if d0 is not None else n0 * 1e-4
    p11 = p22 = p0
    p12 = 0.0
    z, slope, ll = np.empty(len(y)), np.empty(len(y)), np.empty(len(y))
    for t, (yt, xt) in enumerate(zip(y, x)):
        r11, r12, r22 = p11 / delta, p12 / delta, p22 / delta
        f1, f2 = r11 + r12 * xt, r12 + r22 * xt
        q = f1 + xt * f2 + 1.0
        e = yt - a - b * xt
        scale = sqrt(q * d / n)
        w = z[t] = e / scale
        ll[t] = lgamma((n + 1) / 2) - lgamma(n / 2) - 0.5 * log(n * pi) - (n + 1) / 2 * log1p(w * w / n) - log(scale)
        a, b = a + f1 / q * e, b + f2 / q * e
        p11, p12, p22 = r11 - f1 * f1 / q, r12 - f1 * f2 / q, r22 - f2 * f2 / q
        d += (yt - a - b * xt) * e
        n += 1
        slope[t] = b
    return z, slope, ll


GRID = (0.90, 0.95, 0.97, 0.98, 0.99, 0.995, 0.998, 1.0)


def fitted_discount(y: np.ndarray, x: np.ndarray, burn: int = 30) -> float:
    return max(GRID, key=lambda q: kalman(y, x, q)[2][burn:].sum())


# ---------------------------------------------------------------- copulas

def _clayton(u, v, th):
    s = u**-th + v**-th - 1
    return np.log1p(th) - (1 + th) * (np.log(u) + np.log(v)) - (2 + 1 / th) * np.log(s)


def _clayton_h(u, v, th):      # P(U <= u | V = v)
    return v ** (-th - 1) * (u**-th + v**-th - 1) ** (-1 / th - 1)


def _gumbel(u, v, th):
    a, b = -np.log(u), -np.log(v)
    s = a**th + b**th
    w = s ** (1 / th)
    return -w + (th - 1) * (np.log(a) + np.log(b)) + a + b + (1 / th - 2) * np.log(s) + np.log(w + th - 1)


def _gumbel_h(u, v, th):
    a, b = -np.log(u), -np.log(v)
    s = a**th + b**th
    return np.exp(-(s ** (1 / th))) * s ** (1 / th - 1) * b ** (th - 1) / v


def _student(u, v, rho, nu):
    a, b = stats.t.ppf(u, nu), stats.t.ppf(v, nu)
    q = (a * a - 2 * rho * a * b + b * b) / (1 - rho * rho)
    joint = -np.log(2 * np.pi) - 0.5 * np.log(1 - rho * rho) - (nu + 2) / 2 * np.log1p(q / nu)
    return joint - stats.t.logpdf(a, nu) - stats.t.logpdf(b, nu)


def _student_h(u, v, rho, nu):
    a, b = stats.t.ppf(u, nu), stats.t.ppf(v, nu)
    return stats.t.cdf((a - rho * b) / np.sqrt((nu + b * b) * (1 - rho * rho) / (nu + 1)), nu + 1)


MARGINALS = (stats.genextreme, stats.logistic, stats.norm, stats.gumbel_r)
CLIP = 1e-6


def fit_marginal(r: np.ndarray):
    best = None
    for law in MARGINALS:
        try:
            p = law.fit(r)
            aic = 2 * len(p) - 2 * np.sum(law.logpdf(r, *p))
        except Exception:      # a law that cannot be fitted is no candidate
            continue
        if np.isfinite(aic) and (best is None or aic < best[0]):
            best = (aic, law, p)
    return lambda x: np.clip(best[1].cdf(x, *best[2]), CLIP, 1 - CLIP)


def fit_copula(u: np.ndarray, v: np.ndarray):
    """Best of five copulas by AIC. Returns its name and h(u, v) = P(U <= u | V = v), which also serves for the other market."""
    out = []
    for name, logpdf, h, lo, hi in (("Clayton", _clayton, _clayton_h, 0.05, 25), ("Gumbel", _gumbel, _gumbel_h, 1.01, 25)):
        for turned in (False, True):
            a, b = (1 - u, 1 - v) if turned else (u, v)
            r = minimize_scalar(lambda th: -np.sum(logpdf(a, b, th)), bounds=(lo, hi), method="bounded")
            th = float(r.x)
            fn = (lambda p, q, th=th, h=h: 1 - h(1 - p, 1 - q, th)) if turned else (lambda p, q, th=th, h=h: h(p, q, th))
            out.append((2 + 2 * r.fun, ("rotated " if turned else "") + name, fn))
    best = None
    for k in (2.5, 3, 4, 5, 7, 10, 15, 30):       # degrees of freedom on a grid, correlation by likelihood
        a, b = stats.t.ppf(u, k), stats.t.ppf(v, k)
        own = np.sum(stats.t.logpdf(a, k) + stats.t.logpdf(b, k))
        f = lambda c: own + len(u) * (log(2 * pi) + 0.5 * log(1 - c * c)) + (k + 2) / 2 * np.sum(np.log1p((a * a - 2 * c * a * b + b * b) / (1 - c * c) / k))
        r = minimize_scalar(f, bounds=(-0.5, 0.999), method="bounded")
        if best is None or r.fun < best[0]:
            best = (r.fun, float(r.x), float(k))
    fun, rho, nu = best
    out.append((4 + 2 * fun, "Student-t", lambda p, q: _student_h(p, q, rho, nu)))
    aic, name, h = min((o for o in out if np.isfinite(o[0])), key=lambda o: o[0])
    return name, h


# ---------------------------------------------------------------- one trading window

def _table(n, z, cfg, wa, wb):
    return pd.DataFrame({"side": np.where(z < -cfg.enter, 1, np.where(z > cfg.enter, -1, 0)), "out_long": z > cfg.out_long, "out_short": z < cfg.out_short,
                         "wa": np.broadcast_to(wa, n), "wb": np.broadcast_to(wb, n), "z": z})


def window(a: np.ndarray, b: np.ndarray, k: int, cfg: PairConfig) -> pd.DataFrame | None:
    """a, b: closes of the formation days followed by the trading days; k = number of formation days. None: pair not traded."""
    la, lb = np.log(a / a[0]), np.log(b / b[0])
    if cfg.method in ("coint", "kalman") and not screened(la[:k], lb[:k], cfg.screen):
        return None
    n = len(a) - k
    if cfg.method == "coint":
        c, g = hedge(la[:k], lb[:k])
        if g <= 0:
            return None
        e = la - c - g * lb
        return _table(n, ((e - e[:k].mean()) / e[:k].std(ddof=1))[k:], cfg, 2 / (1 + g), -2 * g / (1 + g))
    if cfg.method == "kalman":
        y, x = la - la[:k].mean(), lb - lb[:k].mean()
        delta = cfg.discount or fitted_discount(y[:k], x[:k])
        z, g, _ = kalman(y, x, delta)
        z, g = z[k:], g[k:]
        t = _table(n, z, cfg, 2 / (1 + np.maximum(g, 1e-9)), -2 * g / (1 + np.maximum(g, 1e-9)))
        t.loc[g <= 0, "side"] = 0
        t.attrs["discount"] = delta
        return t
    if cfg.method == "distance":
        sd = (a[:k] / a[0] - b[:k] / b[0]).std(ddof=1)
        return _table(n, (a[k:] / a[k] - b[k:] / b[k]) / sd, cfg, 1.0, -1.0)
    if cfg.method == "coint6":
        pa, pb = a / a[0], b / b[0]
        c, g = hedge(pa[:k], pb[:k])
        if g <= 0 or adf_t(pa[:k] - c - g * pb[:k]) > ADF_CRITICAL:
            return None
        e = pa - g * pb
        return _table(n, ((e - e[:k].mean()) / e[:k].std(ddof=1))[k:], cfg, 2 / (1 + g), -2 * g / (1 + g))
    if cfg.method == "copula":
        ra, rb = np.diff(la), np.diff(lb)
        fa, fb = fit_marginal(ra[: k - 1]), fit_marginal(rb[: k - 1])
        name, h = fit_copula(fa(ra[: k - 1]), fb(rb[: k - 1]))
        u, v = fa(ra[k - 1:]), fb(rb[k - 1:])
        m1, m2 = np.cumsum(h(u, v) - 0.5), np.cumsum(h(v, u) - 0.5)
        t = pd.DataFrame({"side": np.where((m1 > 0.5) & (m2 < -0.5), -1, np.where((m1 < -0.5) & (m2 > 0.5), 1, 0)),
                          "out_long": (m1 >= 0) & (m2 <= 0), "out_short": (m1 <= 0) & (m2 >= 0), "wa": 1.0, "wb": -1.0, "z": m1 - m2})
        t.attrs["copula"] = name
        return t
    raise ValueError(cfg.method)


def ssd(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.sum((a / a[0] - b / b[0]) ** 2))
