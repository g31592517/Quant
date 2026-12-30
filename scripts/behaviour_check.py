"""Calibration of the H1-H7 tests on artificial markets without any information about direction. Usage: <part> <runs> [effect]

Hourly FX calendar, daily volatility rhythm, volatility clusters, fat tails, six correlated markets. With `effect` an
hourly reversal and a one-hour lead of the first market over the others are planted: they must be found.
"""
import json
import sys

import numpy as np
import pandas as pd

from hqte.behaviour import SINGLE, h7_lead_lag, prepare


def calendar(start="2018-01-01", end="2026-01-01"):
    t = pd.date_range(start, end, freq="h", tz="America/New_York", ambiguous="NaT", nonexistent="NaT").dropna()
    wd, h = t.dayofweek, t.hour
    ok = ((wd < 4) | ((wd == 4) & (h < 17)) | ((wd == 6) & (h >= 17)))
    t = t[ok]
    return t, (t.tz_convert("UTC").tz_localize(None).values.astype("datetime64[s]").astype("int64"))


def markets(rng, effect=0.0, n=6):
    t, utc = calendar()
    N = len(t)
    rhythm = np.where((t.hour >= 8) & (t.hour < 12), 1.8, np.where((t.hour >= 3) & (t.hour < 8), 1.3, 0.6))
    day = np.cumsum(np.append(True, np.diff(utc // 86400) > 0))
    def vol():
        e, x = rng.normal(0, 0.18, day[-1] + 1), np.zeros(day[-1] + 1)
        for i in range(1, len(x)):
            x[i] = 0.96 * x[i - 1] + e[i]
        return np.exp(x)[day]
    common, cv = rng.standard_t(4, (N, 6)) / 2**0.5, vol()
    out, lead = {}, None
    for k in range(n):
        step = 0.0012 / 6**0.5 * rhythm[:, None] * (0.6 * cv[:, None] * common + 0.8 * vol()[:, None] * rng.standard_t(4, (N, 6)) / 2**0.5)
        if effect:
            r = step.sum(1)
            add = np.zeros(N)
            add[1:] = -effect * r[:-1] if k == 0 else effect * lead[:-1]
            step[:, 0] += add
            lead = step.sum(1) if k == 0 else lead
        path = np.cumsum(step, axis=1) + np.append(0, np.cumsum(step.sum(1))[:-1])[:, None]
        o = np.append(0, path[:-1, -1])
        px = lambda v: np.exp(v)
        out[f"M{k}"] = pd.DataFrame({"opened_at": utc, "closed_at": utc + 3600, "open": px(o), "high": px(np.maximum(path.max(1), o)), "low": px(np.minimum(path.min(1), o)), "close": px(path[:, -1])})
    return out


def main(part, runs, effect=0.0):
    out = []
    for run in range(runs):
        rng = np.random.default_rng([part, run])
        m = {s: prepare(s, h) for s, h in markets(rng, effect).items()}
        rows = [r for x in m.values() for f in SINGLE for r in f(x, None, None, rng, 500)]
        rows += [r for a in m for b in m if a != b for r in h7_lead_lag(m[a], m[b], None, None, rng, 500)]
        out += [[r.hypothesis, r.test, r.symbol, r.p, r.effect] for r in rows]
    print(json.dumps(out, default=float))


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]) if len(sys.argv) > 3 else 0.0)
