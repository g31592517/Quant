"""Acceptance test 3: share of costless random walks that look significant at 5 %. Usage: part, walks."""
import json
import sys
from dataclasses import replace

import numpy as np

from hqte.backtest.engine import run
from hqte.costs.model import FREE, INSTRUMENTS, unlimited
from hqte.stats.metrics import bootstrap_mean, newey_west
from hqte.strategies.trend import CONFIGS, decide
from tests.helpers import daily_of, make_bars, walk

part, n = int(sys.argv[1]), int(sys.argv[2])
gold, out = replace(unlimited(INSTRUMENTS["XAUUSD"]), first_hour=0), []
for k in range(n):
    rng = np.random.default_rng([part, k])
    b = make_bars(walk(rng, 2100), "2018-09-21")
    cfg = CONFIGS[k % 4]
    r = run(b, decide(daily_of(b), cfg), gold, FREE)
    eq = np.concatenate([[1e5], r.daily.to_numpy()])
    t, d = bootstrap_mean(r.trades.r, 1000, seed=k), newey_west(np.diff(eq) / eq[:-1])
    out.append([k % 4, len(r.trades), t["mean"], t["p"], d["p"], d["t"]])
print(json.dumps(out))
