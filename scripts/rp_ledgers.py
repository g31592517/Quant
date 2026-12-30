"""Risk profiles: compliance check over all ledgers, one public ledger, equity per month. Usage: rp_ledgers.py

The full ledgers (results/private/*.csv.gz, local) are made again by rp_accounts.py. Writes results/rp_ledger_shared_B.csv,
results/rp_equity_shared.csv and results/rp_compliance.json.
"""
import json

import numpy as np
import pandas as pd

from hqte.risk.manager import profiles
from scripts.rp_setups import PARTS

P, out = profiles(), {}
for part in (*PARTS, "shared"):
    x = pd.read_csv(f"results/private/rp_ledger_{part}.csv.gz", low_memory=False)
    c = x[x.status == "closed"]
    keys = [k for k in ("rule",) if part != "shared"] + ["form", "profile", "start"]
    limit = c.profile.map({k: p.risk_per_setup for k, p in P.items()})
    # the budget was a share of the equity at the opening; the closed equity plus the open result cannot be far above the highest equity seen
    top = c.groupby(keys).equity_after.transform(lambda e: np.maximum.accumulate(e.to_numpy()).max())
    out[part] = {"rows": len(x), "opened": len(c), "rejected": int((x.status == "rejected").sum()), "planned risk above the budget": int((c.planned_risk > c.budget * (1 + 1e-6)).sum()), "budget above the profile": int((c.budget > limit * np.maximum(top, c.start) * 1.10).sum()),
                 "without a reason": int(x[x.status == "rejected"].reason.isna().sum()), "without strategy, rule or orders": int(c[["strategy", "rule", "child_orders"]].isna().any(axis=1).sum()), "duplicate setups in one account": int(x.duplicated([*keys, "id"]).sum()),
                 "gross + swap + spread + commission = net": float((c.gross + c.swap + c.spread + c.commission - c.net).abs().max()), "loss beyond -1 R": int((c.r_net < -1).sum())}
    if part == "shared":
        b = x[(x.form == "no volume limits") & (x.profile == "B")].copy()
        for k in ("signal", "opened", "closed"):
            b[k] = pd.to_datetime(b[k], unit="s").dt.strftime("%Y-%m-%d %H:%M")
        b.drop(columns=["form", "profile", "id"]).to_csv("results/rp_ledger_shared_B.csv", index=False, float_format="%.5g", lineterminator="\n")
        c = c.assign(month=pd.to_datetime(c.closed, unit="s").dt.to_period("M").astype(str)).sort_values("closed")
        e = c.groupby(["form", "profile", "start", "month"]).agg(equity=("equity_after", "last"), last_budget=("budget", "last"), setups=("net", "size")).reset_index()
        e.to_csv("results/rp_equity_shared.csv", index=False, float_format="%.6g", lineterminator="\n")
json.dump(out, open("results/rp_compliance.json", "w", encoding="utf-8", newline="\n"), indent=0)
for k, v in out.items():
    print(k, v)
