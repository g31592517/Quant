"""Read-only export of bars and specifications from an installed MT5 terminal.

Uses the terminal's own saved session: no login, password or server is passed, stored or printed.
Refuses anything but a demo account. Contains no order function on purpose.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

SPEC_FIELDS = ["path", "description", "currency_base", "currency_profit", "currency_margin", "digits", "point",
               "trade_tick_size", "trade_tick_value", "trade_contract_size", "volume_min", "volume_step", "volume_max",
               "trade_stops_level", "trade_freeze_level", "trade_mode", "swap_mode", "swap_long", "swap_short",
               "swap_rollover3days", "spread", "bid", "ask", "expiration_time"]


def export(terminal: Path, out: Path, symbols: list[str], bars: int = 99_000, budget_s: float = 240) -> dict:
    import MetaTrader5 as mt5

    out.mkdir(parents=True, exist_ok=True)
    running = subprocess.run(["powershell", "-NoProfile", "-Command",
                              f"@(Get-Process terminal64,metatester64 -ea 0 | ? {{$_.Path -like '{terminal.parent}\\*'}}).Count"],
                             capture_output=True, text=True).stdout.strip()
    if running != "0":
        raise RuntimeError("the terminal is in use by somebody else: nothing done")
    # Profile "Euro" has no Expert Advisor on its charts.
    proc = subprocess.Popen([str(terminal), "/profile:Euro"])
    report: dict = {"exported_at": datetime.now(timezone.utc).isoformat(), "symbols": {}}
    t_end = time.monotonic() + budget_s
    try:
        while not mt5.initialize(str(terminal), timeout=20_000):
            if time.monotonic() > t_end:
                raise RuntimeError(f"terminal not reachable: {mt5.last_error()}")
            time.sleep(2)
        while not mt5.terminal_info().connected and time.monotonic() < t_end:
            time.sleep(1)
        account = mt5.account_info()
        if account is None or account.trade_mode != mt5.ACCOUNT_TRADE_MODE_DEMO:
            raise RuntimeError("not a demo account: export refused")
        listing = [{"name": s.name, "path": s.path, "trade_mode": s.trade_mode} for s in mt5.symbols_get()]
        (out / "symbols.json").write_text(json.dumps(listing, indent=0), encoding="utf-8")
        for name in symbols:
            if not mt5.symbol_select(name, True):
                report["symbols"][name] = {"error": "unknown symbol"}
                continue
            last, stable, rates = -1, 0, None
            while time.monotonic() < t_end:  # the terminal downloads history in the background
                got = mt5.copy_rates_from_pos(name, mt5.TIMEFRAME_H1, 0, bars)
                n = 0 if got is None else len(got)
                stable = stable + 1 if n == last and n > 0 else 0
                last, rates = n, got if n else rates
                if stable >= 3:
                    break
                time.sleep(1)
            if rates is None:
                report["symbols"][name] = {"error": "no bars"}
                continue
            frame = pd.DataFrame(rates)[:-1]  # the newest bar may still be forming
            file = out / f"{name}_H1.parquet"
            frame.to_parquet(file, index=False)
            info = mt5.symbol_info(name)._asdict()
            report["symbols"][name] = {
                "bars": len(frame), "complete_download": stable >= 3,
                "first_server_time": str(pd.to_datetime(frame.time.iloc[0], unit="s")),
                "last_server_time": str(pd.to_datetime(frame.time.iloc[-1], unit="s")),
                "sha256": hashlib.sha256(file.read_bytes()).hexdigest(),
                "spec": {k: info.get(k) for k in SPEC_FIELDS},
            }
    finally:
        mt5.shutdown()
        subprocess.run(["taskkill", "/PID", str(proc.pid)], capture_output=True)  # polite close of our own terminal
        try:
            proc.wait(40)
        except subprocess.TimeoutExpired:
            report["still_running_pid"] = proc.pid
    (out / "manifest.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    return report
