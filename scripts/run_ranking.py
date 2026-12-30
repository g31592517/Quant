"""A3 and C10 (a to e) on hourly data with costs. Usage: run_ranking.py seen|holdout. Writes results/ranking_<block>.json."""
import json
import sys

import numpy as np
import pandas as pd

from hqte.backtest.basket import panel, simulate
from hqte.experiments import commit, log
from hqte.strategies.ranking import index_residual, momentum, reversal
from scripts.run_pairs import YEAR, manifests, market

CURRENCIES = tuple(f"{c}USD.Z" for c in ("EUR", "GBP", "AUD", "NZD")) + tuple(f"USD{c}.Z" for c in ("JPY", "CAD", "CHF", "SEK", "NOK", "DKK", "PLN", "HUF", "CZK", "MXN", "ZAR", "SGD", "CNH", "HKD", "THB"))
CLOSED = ("USDTRY.Z", "USDRUB.Z")
MOM = {f"A3 MOM {f}/1": (lambda c, d, f=f: momentum(c, d, f)) for f in (1, 3, 6, 9, 12)}
REV = {"C10a monthly residual": lambda c, d: reversal(c, d, "month", True, 36), "C10b monthly plain": lambda c, d: reversal(c, d, "month", False, 36),
       "C10c weekly residual": lambda c, d: reversal(c, d, "week", True, 52), "C10d weekly plain": lambda c, d: reversal(c, d, "week", False, 52)}
INDEX = {"C10e Nasdaq against S&P 500": index_residual}
COSTS = {"net": (1.0, 1.0), "free": (0.0, 0.0), "spread x1.5": (1.5, 1.0), "spread x2": (2.0, 1.0), "no swap": (1.0, 0.0)}


def play(p, W, block):
    cut = int(p.days.searchsorted(YEAR))
    decided = np.flatnonzero(np.isfinite(W).any(1))
    a, b = (int(decided[0]), cut) if block == "seen" else (cut - 1, len(p.days))
    runs = {k: simulate(p, W, a, b, *v) for k, v in COSTS.items()}
    n = runs["net"]
    day = [str(d.date()) for d in p.days[a:b]]
    use = [int(k) for k in decided if a <= k < b - 1]
    ends = [k + 1 - a for k in use] + [b - a]
    period = [float(n["net"][i:j].sum()) for i, j in zip(ends[:-1], ends[1:])]
    held = [any(np.nan_to_num(W[k]) != 0) for k in use]
    return {"daily": {k: dict(zip(day, np.round(r["net"], 9).tolist())) for k, r in runs.items()}, "parts": {k: float(n[k].sum()) for k in ("gross", "cost", "swap", "traded")},
            "periods": [x for x, h in zip(period, held) if h], "own": dict(zip(p.names, n["own"].tolist())), "years": len(day) / 260,
            "held": {str(p.days[k].date()): {s: round(float(w), 4) for s, w in zip(p.names, W[k]) if w} for k in use}}


def main(block):
    base = dict(block=block, code=commit(), data={s: manifests()[s]["sha256"][:12] for s in (*CURRENCIES, "USA100", "USA500")})
    fx = panel({s: market(s) for s in CURRENCIES}, "EURUSD.Z")
    ix = panel({s: market(s) for s in ("USA100", "USA500")}, "USA100")
    more = panel({s: market(s) for s in (*CURRENCIES, *CLOSED)}, "EURUSD.Z")
    jobs = [(n, f, fx) for n, f in (MOM | REV).items()] + [(n, f, ix) for n, f in INDEX.items()] + [("A3 MOM 1/1 with TRY and RUB", MOM["A3 MOM 1/1"], more)]
    log([{**base, "id": f"{n}|{block}", "strategy": n, "status": "started"} for n, _, _ in jobs])
    out = {n: play(p, f(p.close, p.days), block) for n, f, p in jobs}
    json.dump(out, open(f"results/ranking_{block}.json", "w", encoding="utf-8", newline="\n"), default=float)
    log([{"id": f"{n}|{block}", "status": "done", "net": sum(r["daily"]["net"].values()), "free": sum(r["daily"]["free"].values())} for n, r in out.items()])
    print({n: len(r["periods"]) for n, r in out.items()})


if __name__ == "__main__":
    main(sys.argv[1])
