"""Append-only experiment register. Every configuration is written before it runs and completed afterwards."""
from __future__ import annotations

import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

REGISTER = Path("experiments/register.jsonl")


def commit() -> str:
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain", "--", "hqte", "scripts"], capture_output=True, text=True).stdout.strip()
    return head + ("+changes" if dirty else "")


def log(rows: list[dict]) -> None:
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with REGISTER.open("a", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps({"at": now, **r}, sort_keys=True, default=float) + "\n")
