"""Risk profiles, step 3: 247 registered exit tests. Usage: rp_exits.py <part>. Writes results/rp_exits_<part>.json."""
import json
import sys

import numpy as np
from scipy.stats import norm

from hqte.experiments import log
from hqte.risk.exits import HARD_STOP, VARIANTS, original, replay
from hqte.stats.metrics import newey_west
from scripts.m5_dataset import IMPLEMENTATIONS
from scripts.rp_setups import bars, load, moves


def refunds(S):
    """USD per unit of each setup saved because a leg continues: at its opening and at its end, half of the common volume rule of the old test."""
    came, went = np.zeros(len(S)), np.zeros(len(S))
    for k in range(1, len(S)):
        s, p = S[k], S[k - 1]
        if s.rolls and p.rule == s.rule and p.closed == s.opened:
            old = {(a, d): i for i, (a, d) in enumerate(zip(p.symbols, p.side))}
            for i, (a, d) in enumerate(zip(s.symbols, s.side)):
                if (a, d) in old:
                    j = old[a, d]
                    q = min(s.lots1[i], p.lots1[j])
                    came[k] += q * s.open_cost[i]
                    went[k - 1] += q * p.close_cost[j]
    return came, went


def summary(r, days):
    c = np.cumsum(r)
    w, l = r[r > 0], r[r <= 0]
    return {"setups": len(r), "mean": r.mean(), "sum": r.sum(), "win_rate": len(w) / len(r), "profit_factor": w.sum() / -l.sum() if l.sum() < 0 else None, "drawdown_r": float(np.max(np.maximum.accumulate(np.maximum(c, 0)) - c)), "days": float(np.mean(days)), "worst": r.min()}


def by_parent(S, r, days):
    """One figure per parent setup: books of one parent share its budget."""
    out = {}
    for s, x, d in zip(S, r, days):
        q = out.setdefault(s.parent, [0.0, 0.0])
        q[0] += x * s.share
        q[1] = max(q[1], d)
    return np.array([v[0] for v in out.values()]), np.array([v[1] for v in out.values()])


def main(part):
    rows, A = [], load(part)
    for s in A:
        if s.high is not None:
            b, y = bars(s.symbols[0]), s.symbols[0]
            i = int(np.searchsorted(b["opened"], s.opened))
            s.first = moves(y, int(s.side[0]), b["open"][i], b["open"][i: i + len(s.hours)])
    for rule in [n for n in IMPLEMENTATIONS if any(s.rule == n for s in A)]:
        S = sorted((s for s in A if s.rule == rule and np.isfinite(s.basis.of(s.lots1, 1.0))), key=lambda s: (s.opened, s.id))
        came, went = refunds(S)
        base, days = by_parent(S, [original(s, a + b) for s, a, b in zip(S, came, went)], [(s.closed - s.opened) / 86400 for s in S])
        p = float(norm.sf(newey_west(base)["t"]))
        rows.append({"rule": rule, "exit": "original", "kind": S[0].kind, "skipped": sum(s.rule == rule for s in A) - len(S), "p_profit": p, **summary(base, days)})
        for v in VARIANTS + ((HARD_STOP,) if S[0].kind == "estimate" else ()):
            x = [replay(s, v, a, b) for s, a, b in zip(S, came, went)]
            r, d = by_parent(S, [q[0] for q in x], [q[1] for q in x])
            t = newey_west(r - base)
            rows.append({"rule": rule, "exit": v.name, "kind": S[0].kind, "acted": float(np.mean([q[2] for q in x])), "difference": t["mean"], "low": t["low"], "high": t["high"], "p": t["p"], "p_profit": float(norm.sf(newey_west(r)["t"])), **summary(r, d)})
        print(rule, len(base), flush=True)
    json.dump(rows, open(f"results/rp_exits_{part}.json", "w", encoding="utf-8", newline="\n"), default=float, indent=0)
    log([{"id": f"RP|exit|{part}", "status": "done", "tests": sum(r["exit"] != "original" for r in rows)}])


if __name__ == "__main__":
    main(sys.argv[1])
