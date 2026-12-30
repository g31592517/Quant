"""Risk profiles, step 4: how much money an account needs before the smallest broker volume fits the budget. Usage: rp_capital.py

For every setup: the smallest budget at which it is accepted (volume and ratio rules only). Writes results/rp_capital.json.
"""
import json

import numpy as np

from hqte.experiments import log
from hqte.risk.sizing import FORMS, size
from scripts.rp_accounts import C, PROFILES, units
from scripts.rp_setups import PARTS, volume


def needed(s, form):
    """Money at risk, in USD, that the parent setup needs."""
    v = [FORMS[form].volume(volume(y)) for y in s.symbols]
    one = s.basis.of(s.lots1, 1.0)
    if not np.isfinite(one):
        return np.nan
    b = max(x.low / q for x, q in zip(v, s.lots1)) * one * (1 + 1e-9)
    for _ in range(400):
        if size(b, s.lots1, s.basis, v, C["rules"]["max_ratio_error"]).ok:
            return b / s.share
        b *= 1.02
    return np.nan


def main():
    rows = []
    for part in PARTS:
        for (rule, market), S in units(part).items():
            for form in ("standard", "cent"):
                b = np.array([needed(s, form) for s in S]) if S else np.array([np.nan])
                b = b[np.isfinite(b)]
                if len(b):
                    rows.append({"rule": rule, "market": market, "form": form, "setups": len(b), "budget_min": b.min(), "budget_median": np.median(b), "budget_95": np.quantile(b, 0.95), **{f"equity_{p}": np.quantile(b, 0.95) / PROFILES[p].risk_per_setup for p in PROFILES}, **{f"equity_half_{p}": np.median(b) / PROFILES[p].risk_per_setup for p in PROFILES}})
        print(part, len(rows), flush=True)
    json.dump(rows, open("results/rp_capital.json", "w", encoding="utf-8", newline="\n"), default=float, indent=0)
    log([{"id": "RP|capital", "status": "done", "rows": len(rows)}])


if __name__ == "__main__":
    main()
