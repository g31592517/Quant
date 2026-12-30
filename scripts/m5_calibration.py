"""Phase 3B: does the portfolio chain find profit where there is none? Usage: m5_calibration.py <part> <sets> [days in a block]

Artificial members: the real daily results of the eight representatives, the mean of the days with a result removed, idle days left at zero, days drawn in blocks of 20, so
volatility clusters and correlations stay and no member earns anything. The unchanged weighting, simulation and decision test
then run on them. Writes experiments/calibration_portfolio_<part>.json; `m5_calibration.py sum` adds the parts up.
Blocks of one day remove also every link between quiet times and later results.
"""
import json
import sys
from glob import glob

import numpy as np
import pandas as pd

from hqte.portfolio import allocate as al
from hqte.portfolio.analysis import one_sided, stationary_shuffle
from scripts.m5_dataset import loaded
from scripts.m5_portfolios import SETS, members


def main(part, sets, block=20):
    r = members(loaded()[0], SETS["S8"]).dropna()
    x, days = (r - r.where(r != 0).mean()).where(r != 0, 0.0).to_numpy(), pd.bdate_range("2019-01-01", periods=1800)
    rng, out = np.random.default_rng(1000 + part), {m: [] for m in ("EC", "ER", "IV", "CA", "best of 4", "pair ER")}
    for _ in range(sets):
        y = pd.DataFrame(stationary_shuffle(np.tile(x, (2, 1)), block, rng)[: len(days)], days, r.columns)
        none = np.zeros((len(days), 8, 1))
        p = [one_sided(al.simulate(y, al.weights(y, m), none, np.zeros(1))["net"].iloc[260:]) for m in ("EC", "ER", "IV", "CA")]
        for m, v in zip(("EC", "ER", "IV", "CA"), p):
            out[m].append(v)
        out["best of 4"].append(min(p))
        z = y[["A1", "C10f"]]
        out["pair ER"].append(one_sided(al.simulate(z, al.weights(z, "ER"), none[:, :2], np.zeros(1))["net"].iloc[260:]))
    json.dump(out, open(f"experiments/calibration_portfolio_b{block}_{part}.json", "w", encoding="utf-8", newline="\n"))


def total():
    for block in (20, 1):
        parts = [json.load(open(f, encoding="utf-8")) for f in sorted(glob(f"experiments/calibration_portfolio_b{block}_*.json"))]
        for m in parts[0] if parts else []:
            p = np.concatenate([x[m] for x in parts])
            print(f"blocks of {block:2d}", f"{m:10s} {len(p)} sets, false profits {np.mean(p < 0.025):.1%} (standard error {np.sqrt(0.025 * 0.975 / len(p)):.1%}), false losses {np.mean(p > 0.975):.1%}")


if __name__ == "__main__":
    total() if sys.argv[1] == "sum" else main(*map(int, sys.argv[1:]))
