"""Phase 3B, Part 1: unchanged rules run again for figures that were never stored. Usage: m5_rerun.py a1|a2|ranking|pairs <k ...>

a1, a2:   daily results without costs.   ranking: spread x3, swap x1.5, bought and sold half apart.   pairs: spread x3, swap x1.5.
Each run also repeats the stored base case and stops if a single day differs. Writes results/m5_rerun_<part>.json.
"""
import json
import sys

import numpy as np
import pandas as pd

from hqte.experiments import commit, log

BLOCKS = ("seen", "holdout")
near = lambda a, b: np.allclose(a, b, atol=2e-8, rtol=0)


def save(name, out, ids):
    json.dump(out, open(f"results/m5_rerun_{name}.json", "w", encoding="utf-8", newline="\n"), default=float)
    log([{"id": f"M5-rerun|{i}", "status": "done"} for i in ids])
    print(name, "done", len(ids))


def start(ids):
    log([{"id": f"M5-rerun|{i}", "purpose": "missing measurement, rule unchanged", "code": commit(), "status": "started"} for i in ids])


def trend(tag):
    from hqte.backtest.engine import run
    from hqte.costs.model import FREE, INSTRUMENTS, Costs, unlimited
    from hqte.data.load import load
    from hqte.strategies import trend as a2, tsmom as a1
    from scripts.run_a2 import BLOCKS as B
    mod, inst = (a1, {s: unlimited(i) for s, i in INSTRUMENTS.items()}) if tag == "a1" else (a2, INSTRUMENTS)
    ids = [f"{tag.upper()}|{c.name}|{s}|{b}" for s in inst for c in mod.CONFIGS for b in BLOCKS]
    start(ids)
    out = {}
    for s, i in inst.items():
        h1, d = load(s)
        old = {(b, r["config"]): r for b in BLOCKS for r in json.load(open(f"results/{tag}_{b}_{s}.json", encoding="utf-8"))}
        for c in mod.CONFIGS:
            dec = mod.decide(d, c)
            for b in BLOCKS:
                r = {k: run(h1, dec, i, v, start=B[b][0], end=B[b][1]).daily for k, v in (("net", Costs()), ("free", FREE))}
                r = {k: x.pct_change().fillna(x.iloc[0] / 1e5 - 1) for k, x in r.items()}
                was = old[b, c.name]["daily"]
                assert list(was) == [str(k.date()) for k in r["net"].index] and near(list(was.values()), r["net"]), (tag, s, c.name, b)
                out[f"{c.name}|{s}|{b}"] = {str(k.date()): round(v, 8) for k, v in r["free"].items()}
    save(tag, out, ids)


def ranking():
    from hqte.backtest.basket import panel, simulate
    from scripts.run_pairs import YEAR, market
    from scripts.run_ranking import CURRENCIES, INDEX, MOM, REV
    fx, ix = panel({s: market(s) for s in CURRENCIES}, "EURUSD.Z"), panel({s: market(s) for s in ("USA100", "USA500")}, "USA100")
    jobs = [(n, f, fx) for n, f in (MOM | REV).items()] + [(n, f, ix) for n, f in INDEX.items()]
    ids, out = [f"{n}|{b}" for n, _, _ in jobs for b in BLOCKS], {}
    start(ids)
    old = {b: json.load(open(f"results/ranking_{b}.json", encoding="utf-8")) for b in BLOCKS}
    for n, f, p in jobs:
        W, cut = f(p.close, p.days), int(p.days.searchsorted(YEAR))
        for b in BLOCKS:
            u, v = (int(np.flatnonzero(np.isfinite(W).any(1))[0]), cut) if b == "seen" else (cut - 1, len(p.days))
            none = np.isnan(W)
            side = {"bought": np.where(none, np.nan, np.maximum(W, 0)), "sold": np.where(none, np.nan, np.minimum(W, 0))}
            r = {k: simulate(p, w, u, v, *c)["net"] for k, w, c in (("net", W, (1, 1)), ("spread x3", W, (3, 1)), ("swap x1.5", W, (1, 1.5)), ("bought", side["bought"], (1, 1)), ("sold", side["sold"], (1, 1)))}
            assert near(list(old[b][n]["daily"]["net"].values()), r["net"]) and near(r["bought"] + r["sold"], r["net"]), (n, b)
            day = [str(d.date()) for d in p.days[u:v]]
            out[f"{n}|{b}"] = {k: dict(zip(day, np.round(x, 9).tolist())) for k, x in r.items() if k != "net"}
    save("ranking", out, ids)


def pairs(numbers):
    from scripts import run_pairs as P
    P.COSTS.clear()
    P.COSTS.update({"net": (1.0, 1.0), "spread x3": (3.0, 1.0), "swap x1.5": (1.0, 1.5)})
    for k in map(int, numbers):
        cfg, out = P.CONFIGS[k], {}
        ids = [f"{cfg.name}|{b}" for b in BLOCKS]
        start(ids)
        for b in BLOCKS:
            daily, trades, _ = P.run(cfg, b)
            old = json.load(open(f"results/pairs_{b}_{k}.json", encoding="utf-8"))
            for n, was in old["daily"]["net"].items():
                assert near(list(was.values()), daily["net"][n].dropna()), (cfg.name, b, n)
            assert len(trades["net"]) == len(old["trades"]["net"])
            out[b] = {c: {str(d.date()): round(v, 9) for d, v in daily[c].mean(axis=1).items()} for c in ("spread x3", "swap x1.5")}
            out[b]["trades"] = {c: [t["net"] for t in trades[c]] for c in ("spread x3", "swap x1.5")}
        save(f"pairs_{k}", out, ids)


if __name__ == "__main__":
    what = sys.argv[1]
    trend(what) if what in ("a1", "a2") else ranking() if what == "ranking" else pairs(sys.argv[2:])
