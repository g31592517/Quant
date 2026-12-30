"""Turn the CSV files of mql5/HQTE_Export.mq5 into data/raw/*.parquet and manifest.json. Usage: import_export.py <folder>"""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from hqte.costs.model import INSTRUMENTS

src, out = Path(sys.argv[1]), Path("data/raw")
out.mkdir(parents=True, exist_ok=True)
lines = (src / "manifest.txt").read_text(encoding="ascii").splitlines()
if not lines or not lines[-1].startswith("DONE"):
    sys.exit("export incomplete: no DONE line")
symbols = {}
for line in lines[:-1]:
    name, *kv = line.split(";")
    spec = {k: (v if k == "error" else float(v)) for k, v in (x.split("=", 1) for x in kv)}
    if "error" in spec:
        symbols[name] = spec
        continue
    bars = pd.read_csv(src / f"{name}_H1.csv")
    if len(bars) != spec["bars"]:
        sys.exit(f"{name}: {len(bars)} rows, {spec['bars']:.0f} announced")
    bars.to_parquet(out / f"{name}_H1.parquet", index=False)
    symbols[name] = {"bars": len(bars), "complete_download": bool(spec["complete"]), "first_server_time": str(pd.Timestamp(bars.time.iloc[0], unit="s")),
                     "last_server_time": str(pd.Timestamp(bars.time.iloc[-1], unit="s")), "sha256": hashlib.sha256((src / f"{name}_H1.csv").read_bytes()).hexdigest(), "spec": spec}
    m = INSTRUMENTS.get(name)
    if m:
        same = {"point": m.point, "contract": m.contract, "vol_min": m.vol_min, "vol_step": m.vol_step, "swap_long": m.swap_long, "swap_short": m.swap_short}
        diff = {k: (v, spec[k]) for k, v in same.items() if abs(spec[k] - v) > 1e-9}
        print(name, len(bars), "bars; cost model", f"DIFFERS (model, broker): {diff}" if diff else "agrees with the broker")
(out / "manifest.json").write_text(json.dumps({"imported_at": datetime.now(timezone.utc).isoformat(), "terminal": lines[-1], "symbols": symbols}, indent=1), encoding="utf-8")
