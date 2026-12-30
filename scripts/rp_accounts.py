"""Risk profiles, step 2: all virtual accounts. Usage: rp_accounts.py register | main <part> | extra <part> | shared

main: every unit x 4 profiles x 5 sizes x 3 account forms.   extra: cost stress and experiments that reduce risk, per rule.
shared: eight strategies on one account.   part: trend, pairs, ranking, jump. Rules: docs/RISK_PROFILE_PROTOCOL.md.
Writes results/rp_<what>_<part>.json; ledgers of single orders to results/private (local, large, can be made again).
"""
import json
import sys
import zlib
from pathlib import Path

import numpy as np
import pandas as pd

from hqte.data.load import clock
from hqte.experiments import commit, log
from hqte.risk.manager import CONFIG, config, profiles
from hqte.risk.simulate import Costs, Policy, account
from hqte.risk.sizing import FORMS
from scripts.m5_dataset import IMPLEMENTATIONS, PAIRS, REPRESENTATIVE
from scripts.rp_setups import MARGIN, PARTS, load, volume

C = config()
X = C["experiments"]
SIZES, PROFILES = C["accounts"]["start_usd"], profiles()
STRESS = {"spread x1.5": Costs(1.5), "spread x2, slippage 0.5": Costs(2.0), "spread x3, slippage 1": Costs(3.0), "swap x1.5": Costs(1.0, 1.5), "commission 7 USD": Costs(fee=7.0)}
POLICIES = {"no account limits": Policy("no account limits", limits=False), "half risk after 3 losses": Policy("halve", halve_after=X["losses_in_a_row"], halve_to=X["reduced_risk"]), "risk falls with the drawdown": Policy("scaled", scaled_floor=X["scaled_floor"]),
            "pause after 3 losses": Policy("pause", pause_after=X["losses_in_a_row"], pause_days=X["pause_days"]), "assumed review after 3 months": Policy("review", review_days=X["review_days"])}
ORDER = {s: i for i, s in enumerate(REPRESENTATIVE)}
LIMIT_HASH = f"{zlib.crc32(CONFIG.read_bytes()):08x}"


def server():
    c = clock()
    at, off = (c.week - c.offset_h * 3600).to_numpy("int64"), (c.offset_h * 3600).to_numpy("int64")
    return lambda t: np.asarray(t, "int64") + off[np.clip(np.searchsorted(at, t, side="right") - 1, 0, len(off) - 1)]


def units(part):
    """name -> setups. Per market where a rule trades single markets or pairs, and every rule as a whole."""
    S, out = load(part), {}
    for s in S:
        out.setdefault((s.rule, "all"), []).append(s)
        if part == "trend" or (part == "pairs" and not s.rule.startswith("B6")):
            out.setdefault((s.rule, s.market), []).append(s)
    if part == "jump":
        for s in S:
            for i, y in enumerate(s.symbols):
                if s.rule == "C10f five indices" or y == "USA100":
                    out.setdefault(("C10f five indices" if y != "USA100" else "C10f Nasdaq (found here)", y), []).append(one_leg(s, i))
    if part == "pairs":         # pairs without a single trade are units, too
        from scripts.run_pairs import PAIRS as LIST
        for r in PAIRS:
            for p in LIST:
                if not r.startswith("B6") and "USA2000" not in p:
                    out.setdefault((r, "/".join(p)), [])
    return dict(sorted(out.items(), key=lambda k: (IMPLEMENTATIONS.index(k[0][0]), k[0][1] != "all", k[0][1])))


def one_leg(s, i):
    from copy import copy
    from dataclasses import replace
    b, q, k = s.basis, copy(s), slice(i, i + 1)
    q.id = q.parent = f"{s.id}|{s.symbols[i]}"
    q.symbols, q.market = (s.symbols[i],), s.symbols[i]
    for f in ("side", "lots1", "value", "path", "swap", "open_cost", "close_cost", "gross", "swap_all"):
        setattr(q, f, getattr(s, f)[k])
    q.basis = replace(b, cov=b.cov[k, k], value=b.value[k], cost=b.cost[k])
    return q


def run(setups, p, size, form, sv, **kw):
    v = {y: volume(y) for s in setups for y in s.symbols}
    x = account(setups, PROFILES[p], float(size), FORMS[form], v, C["rules"], sv, margin=MARGIN, order=ORDER, **kw)
    return {k: (round(a, 8) if isinstance(a, float) else a) for k, a in x.items()}


def store(name, rows):
    Path(f"results/rp_{name}.json").write_text(json.dumps(rows, default=float), encoding="utf-8", newline="\n")


def main(part):
    sv, rows, book = server(), [], []
    for (rule, market), S in units(part).items():
        for form in FORMS:
            for p in PROFILES:
                for size in SIZES if form != "no volume limits" else SIZES[:1]:       # without volumes all sizes are the same in percent; checked below
                    keep = market == "all" and form != "standard"
                    x = run(S, p, size, form, sv, ledger=keep)
                    if keep:
                        book += [{"form": form, "profile": p, "start": size, **r} for r in x.pop("ledger")]
                    rows.append({"rule": rule, "market": market, "form": form, "profile": p, **x})
        if market == "all" and S:
            a, b = run(S, "B", SIZES[0], "no volume limits", sv), run(S, "B", SIZES[-1], "no volume limits", sv)
            assert abs(a["return"] - b["return"]) < 1e-9
    store(f"main_{part}", rows)
    Path("results/private").mkdir(exist_ok=True)
    pd.DataFrame(book).to_csv(f"results/private/rp_ledger_{part}.csv.gz", index=False, float_format="%.8g")
    log([{"id": f"RP|main|{part}", "status": "done", "accounts": sum(1 if r["form"] != "no volume limits" else 5 for r in rows), "units": len({(r["rule"], r["market"]) for r in rows})}])
    print(part, len(rows), "rows")


def extra(part):
    sv, rows = server(), []
    for (rule, market), S in units(part).items():
        if market != "all":
            continue
        for p in PROFILES:
            for name, c in STRESS.items():
                rows.append({"rule": rule, "test": name, "profile": p, **run(S, p, 10, "no volume limits", sv, costs=c)})
            for name, q in POLICIES.items():
                rows.append({"rule": rule, "test": name, "profile": p, **run(S, p, 10, "no volume limits", sv, policy=q)})
    store(f"extra_{part}", rows)
    log([{"id": f"RP|extra|{part}", "status": "done", "accounts": len(rows)}])
    print(part, len(rows), "rows")


def shared():
    sv, S = server(), []
    use = {n: s for s, names in REPRESENTATIVE.items() for n in names}
    for part in PARTS:
        S += [s for s in load(part) if s.rule in use]
    many = {r: 1 / len(REPRESENTATIVE[s]) for r, s in use.items()}
    for s in S:
        s.share *= many[s.rule]                   # A2 and B6 are the mean of several rules: these share one budget
        s.id, s.parent = f"{s.rule}|{s.id}", f"{s.rule}|{s.parent}"
    shares, rows, book = {s: 1 / len(REPRESENTATIVE) for s in REPRESENTATIVE}, [], []
    for form in FORMS:
        for p in PROFILES:
            for size in SIZES if form != "no volume limits" else SIZES[:1]:
                x = run(S, p, size, form, sv, shares=shares, ledger=True)
                L = pd.DataFrame(x.pop("ledger"))
                x["by_strategy"] = {s: {"setups": int((g.status == "closed").sum()), "rejected": int((g.status == "rejected").sum()), "net": float(g.net.sum()) if "net" in g else 0.0} for s, g in L.groupby("strategy")}
                rows.append({"form": form, "profile": p, **x})
                book.append(L.assign(form=form, profile=p, start=size))
    store("shared", rows)
    Path("results/private").mkdir(exist_ok=True)
    pd.concat(book).to_csv("results/private/rp_ledger_shared.csv.gz", index=False, float_format="%.8g")
    log([{"id": "RP|shared", "status": "done", "accounts": 60}])
    print("shared", len(rows), "rows")


def register():
    base = {"purpose": "capital management, no new strategy", "limits": LIMIT_HASH, "code": commit(), "status": "started"}
    rows = [{**base, "id": f"RP|unit|{r}|{m}", "accounts": 60} for part in PARTS for r, m in units(part)]
    rows += [{**base, "id": f"RP|extra|{r}|{t}", "accounts": 4} for r in IMPLEMENTATIONS for t in (*STRESS, *POLICIES)] + [{**base, "id": "RP|shared", "accounts": 60}]
    rows += [{**base, "id": f"RP|exit|{r}", "tests": 9 if r[:2] not in ("A1", "A2", "B5", "B7") else 8} for r in IMPLEMENTATIONS]
    log(rows)
    print(sum("|unit|" in r["id"] for r in rows), "units,", sum(r.get("accounts", 0) for r in rows), "accounts,", sum(r.get("tests", 0) for r in rows), "exit tests")


if __name__ == "__main__":
    what = sys.argv[1]
    {"register": register, "shared": shared}[what]() if len(sys.argv) < 3 else {"main": main, "extra": extra}[what](sys.argv[2])
