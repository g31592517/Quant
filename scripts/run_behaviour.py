"""H1-H7 on the six markets. Usage: run_behaviour.py seen|holdout <part: a symbol, or lead>. Writes results/h_<block>_<part>.json."""
import json
import sys
import zlib
from dataclasses import asdict

import numpy as np
import pandas as pd

from hqte.behaviour import SINGLE, h7_lead_lag, prepare
from hqte.costs.model import INSTRUMENTS
from hqte.data.load import load, manifest
from hqte.experiments import commit, log

ts = lambda x: int(pd.Timestamp(x).timestamp())
BLOCKS = {"seen": (None, ts("2026-01-01")), "holdout": (ts("2026-01-01"), None)}
DRAWS = 10_000


def market(s):
    i = INSTRUMENTS[s]
    notional = i.contract * (i.ref_price if i.quote_is_usd else 1.0)   # USD per lot
    swap = -(i.swap_usd(1, 1, i.ref_price, 1) + i.swap_usd(-1, 1, i.ref_price, 1)) / 2 / notional * 1e4
    return prepare(s, load(s)[0], i.floor_spread_pts * i.point / i.ref_price * 1e4, swap)


def main(block, part):
    lo, hi = BLOCKS[block]
    ids = dict(id=f"H1-H7|{part}|{block}", strategy="behaviour", block=block, part=part, code=commit(),
               data={s: v["sha256"][:12] for s, v in manifest()["symbols"].items() if s in INSTRUMENTS and part in (s, "lead")})
    log([{**ids, "status": "started"}])
    rng = np.random.default_rng([2026, zlib.crc32(part.encode())])
    if part == "lead":
        m = {s: market(s) for s in INSTRUMENTS}
        rows = [r for a in m for b in m if a != b for r in h7_lead_lag(m[a], m[b], lo, hi, rng, DRAWS)]
    else:
        m = market(part)
        rows = [r for f in SINGLE for r in f(m, lo, hi, rng, DRAWS)]
    with open(f"results/h_{block}_{part}.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump([asdict(r) for r in rows], f, indent=0, default=float)
    log([{**ids, "status": "done", "tests": len(rows)}])
    print(part, len(rows), "tests done", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
