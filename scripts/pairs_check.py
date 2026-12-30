"""Calibration of the pairs chain on artificial prices: <part> <runs> <related share>. Costs are zero.

related 0: unrelated random walks with fat tails and volatility clusters; no method may find a profit more often than chance.
related 1: the gap between the two prices reverts with a half-life of 8 days; the methods must earn.
"""
import json
import sys

import numpy as np
import pandas as pd

from hqte.backtest.pairs import PairMarket, simulate
from hqte.stats.metrics import newey_west
from hqte.strategies.pairs import FORMATION, window
from scripts.run_pairs import CONFIGS

FREE = PairMarket("X", 1e-5, 0, 1.0, 0, 0, 2)


def prices(rng, related, n=FORMATION + 84 * 18, corr=0.7):
    v = np.zeros(n)
    for i in range(1, n):
        v[i] = 0.96 * v[i - 1] + rng.normal(0, 0.18)
    s = 0.008 * np.exp(v)
    e = rng.standard_t(4, (n, 2)) / 2**0.5
    b = np.cumsum(s * e[:, 0])
    if related:
        gap, phi = np.zeros(n), 0.5 ** (1 / 8)
        for i in range(1, n):
            gap[i] = phi * gap[i - 1] + 0.004 * e[i, 1]
        return 100 * np.exp(b + gap), 50 * np.exp(b)
    return 100 * np.exp(np.cumsum(s * (corr * e[:, 0] + (1 - corr**2) ** 0.5 * e[:, 1]))), 50 * np.exp(b)


def main(part, runs, related):
    out = []
    for run in range(runs):
        rng = np.random.default_rng([part, run, int(related)])
        a, b = prices(rng, related)
        n = len(a)
        t = pd.DataFrame({"at": np.arange(n) * 86400, "a": a, "b": b, "fill_at": np.arange(n) * 86400 + 1, "fa": a, "fb": b, "sa": 0.0, "sb": 0.0, "na": 0, "nb": 0})
        for k, cfg in enumerate(CONFIGS):
            step = 21 * cfg.months
            r, m, w = np.zeros(n - FORMATION), 0, 0
            for i in range(FORMATION, n - step + 1, step):
                s = window(a[i - FORMATION:i + step], b[i - FORMATION:i + step], FORMATION, cfg)
                if s is not None:
                    x, tr = simulate(t.iloc[i:i + step].reset_index(drop=True), s, FREE, FREE, cfg.stop, cfg.max_days)
                    r[i - FORMATION:i - FORMATION + step], m, w = x, m + len(tr), w + 1
            out.append([k, newey_west(r)["t"] if m else np.nan, m, w, float(r.sum())])
    print(json.dumps(out, default=float))


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]))
