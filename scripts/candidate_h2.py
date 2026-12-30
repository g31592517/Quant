"""Description of the one candidate of H2: USA100, day after a volatility jump. No choice of rules here. Usage: candidate_h2.py seen|holdout"""
import sys

import numpy as np
import pandas as pd

from hqte.behaviour import _between, _inside, _next
from scripts.run_behaviour import BLOCKS, market


def cases(symbol, block):
    m, (lo, hi) = market(symbol), BLOCKS[block]
    D = m.d
    ratio = D.rv / D.rv.shift().rolling(22).mean()
    jump = ratio > ratio.shift().rolling(250, min_periods=120).quantile(0.90)
    y = _inside(_next(D.r.to_numpy()), D["at"], 1, hi)
    k = _between(D["at"], lo, hi).to_numpy() & np.isfinite(y)
    x = pd.DataFrame({"day": D.day, "jump": jump, "side": -np.sign(D.r), "move_bp": D.r * 1e4, "next_bp": y * 1e4})[k]
    x["trade_bp"] = x.side * x.next_bp
    return x[x.jump].copy(), x.next_bp.mean(), m


if __name__ == "__main__":
    for s in ("USA100",) if len(sys.argv) < 3 else sys.argv[2:]:
        x, mean, m = cases(s, sys.argv[1])
        f = lambda v: f"{len(v):4d} cases, mean {v.mean():+7.1f}, median {v.median():+7.1f}, won {(v > 0).mean():.0%}"
        print(s, "all days' mean next return", round(mean, 1), "bp; spread", round(m.cost_bp, 2), "swap per night (mean of both sides)", round(m.swap_bp, 2))
        print("all           ", f(x.trade_bp))
        print("after a fall  ", f(x.trade_bp[x.side > 0]), "(buy)")
        print("after a rise  ", f(x.trade_bp[x.side < 0]), "(sell)")
        for k in (3, 5, 10):
            v = x.trade_bp.sort_values()
            print(f"without the {k} best  ", f(v[:-k]), "| without best and worst", k, f(v[k:-k]))
        print(x.groupby(x.day.dt.year).trade_bp.agg(["size", "mean", "median"]).round(1).T.to_string())
        print(x.nlargest(6, "trade_bp")[["day", "move_bp", "next_bp"]].round(0).to_string(index=False))
