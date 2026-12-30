"""Main question of A1, test 1: six markets, equal weight, before and after costs. Usage: a1_portfolio.py seen|holdout"""
import sys

import pandas as pd
from scipy.stats import norm

from hqte.backtest.engine import run
from hqte.costs.model import FREE, INSTRUMENTS, Costs, unlimited
from hqte.data.load import load
from hqte.stats.metrics import newey_west
from hqte.strategies.tsmom import CONFIGS, decide
from scripts.run_a2 import BLOCKS

start, end = BLOCKS[sys.argv[1]]
for c in CONFIGS:
    for name, costs in (("before costs", FREE), ("after costs", Costs())):
        r = {}
        for s, i in INSTRUMENTS.items():
            h1, d = load(s)
            x = run(h1, decide(d, c), unlimited(i), costs, start=start, end=end).daily
            r[s] = x.pct_change().fillna(x.iloc[0] / 1e5 - 1)
        x = pd.DataFrame(r).mean(axis=1)
        t = newey_west(x)["t"]
        print(f"| {c.name} | {name} | {x.mean() * 252:+.2%} | {x.mean() / x.std() * 252 ** .5:+.2f} | {norm.sf(t):.3f} |")
