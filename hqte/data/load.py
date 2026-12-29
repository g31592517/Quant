"""Load the exported raw bars as checked, UTC-stamped data."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import pandas as pd

from hqte.data.bars import clock_offsets, daily, quality, to_utc

RAW = Path("data/raw")


@lru_cache
def manifest() -> dict:
    return json.loads((RAW / "manifest.json").read_text(encoding="utf-8"))


@lru_cache
def clock() -> pd.DataFrame:
    """Measured on the plain EURUSD if it reaches further back, else on EURUSD.Z."""
    frames = [pd.read_parquet(RAW / f"{s}_H1.parquet", columns=["time"]) for s in ("EURUSD", "EURUSD.Z") if (RAW / f"{s}_H1.parquet").exists()]
    return clock_offsets(min(frames, key=lambda f: f.time.iloc[0]).time.values)


@lru_cache
def load(symbol: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    raw = pd.read_parquet(RAW / f"{symbol}_H1.parquet")
    q = quality(raw, manifest()["symbols"][symbol]["spec"]["point"])
    if not q["ok"]:
        raise ValueError(f"{symbol} rejected: {q['fatal']}")
    h1 = to_utc(raw, clock())
    return h1, daily(h1)
