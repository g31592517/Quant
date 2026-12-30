"""Calibration of A3 and C10 on artificial currencies without any effect: <part> <runs>. Costs are zero.

19 currencies, common dollar move, different and clustering volatilities, fat tails, eight years.
"""
import json
import sys

import numpy as np
import pandas as pd

from hqte.backtest.basket import Panel, simulate
from hqte.stats.metrics import newey_west
from scripts.run_ranking import INDEX, MOM, REV

DAY = pd.bdate_range("2018-01-01", "2025-12-31")


def close(rng, n=len(DAY), m=19):
    v = np.zeros((n, m + 1))
    e = rng.normal(0, 0.18, (n, m + 1))
    for i in range(1, n):
        v[i] = 0.96 * v[i - 1] + e[i]
    s = np.exp(v)
    t = lambda size: rng.standard_t(4, size) / 2**0.5
    common = 0.003 * s[:, :1] * t((n, 1)) * rng.uniform(0.2, 1.6, m)
    r = common + s[:, 1:] * t((n, m)) * rng.uniform(0.001, 0.007, m)
    return np.cumprod(1 + np.clip(r, -0.5, 0.5), axis=0)          # a fair game: the mean of the simple returns is zero


def main(part, runs):
    out = []
    for run in range(runs):
        c = close(np.random.default_rng([part, run]))
        n, m = c.shape
        p = Panel(DAY, c, np.vstack([c[:-1], np.full(m, np.nan)]), np.zeros((n, m)), np.zeros((n, m)), np.zeros(m), np.zeros(m), [])
        q = Panel(DAY, c[:, :2], p.fill[:, :2], p.half[:, :2], p.nights[:, :2], np.zeros(2), np.zeros(2), [])
        for name, f in (MOM | REV | INDEX).items():
            w = q if name in INDEX else p
            W = f(w.close, DAY)
            x = simulate(w, W, int(np.flatnonzero(np.isfinite(W).any(1))[0]), n)["net"]
            out.append([name, newey_west(x)["t"], float(x.sum())])
    print(json.dumps(out))


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
