"""C10f: the day after a volatility jump, rule of H2 unchanged, with real costs. Usage: run_jump.py seen|holdout. Writes results/jump_<block>.json."""
import json
import sys

import numpy as np
import pandas as pd

from hqte.backtest.engine import nights
from hqte.behaviour import prepare
from hqte.experiments import commit, log
from scripts.run_pairs import YEAR, market

NEW = ("USA500", "USA30", "GER40", "FRA40", "UK100")
MIN_HOURS = {"GER40": 12, "FRA40": 12, "UK100": 12}


def cases(symbol, block):
    """One row per case: opened at the first open after 16:00 New York, closed 16:00 the next trading day."""
    h, m = market(symbol)
    D = prepare(symbol, h, min_hours=MIN_HOURS.get(symbol, 15)).d
    ratio = D.rv / D.rv.shift().rolling(22).mean()
    jump = (ratio > ratio.shift().rolling(250, min_periods=120).quantile(0.90)).to_numpy()
    opened, at = h.opened_at.to_numpy("int64"), D["at"].to_numpy("int64")
    i, j = np.searchsorted(opened, at), np.searchsorted(h.closed_at.to_numpy("int64"), np.append(at[1:], at[-1]))
    end = YEAR.timestamp()
    rows = []
    for k in np.flatnonzero(jump[:-1]):
        if (at[k + 1] > end if block == "seen" else at[k] < end) or i[k] >= len(h) or j[k] <= i[k]:
            continue
        a, b, s = h.iloc[i[k]], h.iloc[j[k]], -int(np.sign(D.r[k]))
        if s == 0 or a.opened_at - at[k] > 5 * 86400:
            continue
        sp = lambda bar, px: max(bar.spread, m.floor_spread_pts * px / m.ref_price) * m.point / px
        gross = s * (b.close / a.open - 1)
        n = nights(h.server_time.to_numpy("int64")[i[k]: j[k] + 1], m.triple_weekday).sum()
        rows.append({"day": D.day[k + 1], "side": s, "gross": gross, "spread": -sp(a, a.open) if s > 0 else -sp(b, b.close), "swap": (m.swap_long if s > 0 else m.swap_short) * n})
    x = pd.DataFrame(rows, columns=["day", "side", "gross", "spread", "swap"])
    x["net"] = x.gross + x.spread + x.swap
    days = D.day[(D["at"] < end) if block == "seen" else (D["at"] >= end)]
    return x, days[days >= D.day.iloc[143]] if block == "seen" else days


def main(block):
    log([{"id": f"C10f|{block}", "strategy": "C10f jump reversal", "block": block, "code": commit(), "status": "started"}])
    out = {}
    for s in ("USA100", *NEW):
        x, days = cases(s, block)
        d = {k: x.set_index("day")[k].reindex(days).fillna(0.0) for k in ("net", "gross")}
        out[s] = {"cases": x.assign(day=x.day.astype(str)).to_dict("records"), "daily": {k: {str(i.date()): round(float(v), 9) for i, v in q.items()} for k, q in d.items()}}
    json.dump(out, open(f"results/jump_{block}.json", "w", encoding="utf-8", newline="\n"), default=float)
    log([{"id": f"C10f|{block}", "status": "done", "cases": {s: len(r["cases"]) for s, r in out.items()}}])
    print({s: len(r["cases"]) for s, r in out.items()})


if __name__ == "__main__":
    main(sys.argv[1])
