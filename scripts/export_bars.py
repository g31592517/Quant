"""Read-only bar export. Needs the terminal closed. Output stays in data/ (ignored by git)."""
import os
from pathlib import Path

from hqte.data.export_mt5 import export

SYMBOLS = ["XAUUSD", "USA100", "EURUSD.Z", "GBPUSD.Z", "USDJPY.Z", "USDCAD.Z",  # M1
           "EURUSD", "GBPUSD", "USDJPY", "USDCAD", "USA500", "USA30", "XAGUSD"]  # later milestones, substitutes

if __name__ == "__main__":
    term = Path(os.environ.get("HQTE_MT5_TERMINAL_PATH") or Path(os.environ["APPDATA"]) / "MetaTrader 5" / "terminal64.exe")
    rep = export(term, Path("data/raw"), SYMBOLS)
    for k, v in rep["symbols"].items():
        print(k, {a: b for a, b in v.items() if a not in ("spec", "sha256")})
    print("still running:", rep.get("still_running_pid"))
