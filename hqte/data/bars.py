"""Server time -> UTC -> New York trading days, and the quality checks of docs/DATA.md."""
from __future__ import annotations

from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

NY = ZoneInfo("America/New_York")
WEEK = 7 * 86400


def week_start(server_s: np.ndarray) -> np.ndarray:
    """Saturday 00:00 server time before each bar (1970-01-03 was a Saturday)."""
    return (server_s - 2 * 86400) // WEEK * WEEK + 2 * 86400


def clock_offsets(fx_time: np.ndarray) -> pd.DataFrame:
    """Server offset from UTC per week, measured from the weekly FX opening (Sunday 17:00 New York).

    Weeks whose opening does not give +2 or +3 hours (holidays, missing bars) take the last measured offset.
    """
    t = np.asarray(fx_time, dtype="int64")
    wk = week_start(t)
    first = pd.Series(t).groupby(wk).min()
    rows = []
    for w, t0 in first.items():
        sunday = pd.Timestamp(w + 86400, unit="s")
        opening = pd.Timestamp(sunday.year, sunday.month, sunday.day, 17, tz=NY).timestamp()
        off = (t0 - opening) / 3600
        rows.append((w, t0, off if off in (2.0, 3.0) else np.nan))
    df = pd.DataFrame(rows, columns=["week", "opened", "offset_h"])
    df["measured"] = df.offset_h.notna()
    df["offset_h"] = df.offset_h.ffill().bfill()
    return df


def to_utc(raw: pd.DataFrame, clock: pd.DataFrame, bar_s: int = 3600) -> pd.DataFrame:
    """Add opened_at, closed_at (UTC seconds) and the New York trading day (ends 17:00)."""
    df = raw.rename(columns={"time": "server_time"}).copy()
    off = pd.Series(clock.offset_h.values, index=clock.week.values)
    wk = week_start(df.server_time.values)
    df["offset_h"] = off.reindex(wk, method="ffill").bfill().values
    df["opened_at"] = (df.server_time - df.offset_h * 3600).astype("int64")
    df["closed_at"] = df.opened_at + bar_s
    ny = pd.to_datetime(df.opened_at, unit="s", utc=True).dt.tz_convert(NY)
    df["day"] = (ny.dt.tz_localize(None) + pd.Timedelta(hours=7)).dt.normalize()
    return df


def daily(h1: pd.DataFrame) -> pd.DataFrame:
    """Daily bars ending 17:00 New York. closed_at is the close of the last hour contained."""
    g = h1.groupby("day", sort=True)
    d = g.agg(open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"),
              closed_at=("closed_at", "max"), hours=("open", "size"))
    return d.reset_index()


def quality(raw: pd.DataFrame, point: float) -> dict:
    """Counts of violations. `fatal` must be zero for a data set to be accepted."""
    t = raw.time.values.astype("int64")
    step = np.diff(t)
    o, h, l, c = (raw[k].values for k in ("open", "high", "low", "close"))
    ticks = np.concatenate([x / point for x in (o, h, l, c)])
    ret = np.diff(np.log(c))
    mad = np.median(np.abs(ret - np.median(ret))) * 1.4826
    weekday = ((t // 86400) + 3) % 7  # Monday = 0
    inside = step[(weekday[:-1] == weekday[1:]) & (t[:-1] // 86400 == t[1:] // 86400)]
    fatal = {
        "not_increasing": int((step <= 0).sum()),
        "misaligned": int((t % 3600 != 0).sum()),
        "bad_ohlc": int(((h < np.maximum(o, c)) | (l > np.minimum(o, c)) | (l <= 0)).sum()),
        "off_tick": int((np.abs(ticks - np.round(ticks)) > 1e-3).sum()),
        "negative_spread": int((raw.spread < 0).sum()),
    }
    years = pd.to_datetime(raw.time, unit="s").dt.year
    return {
        "fatal": fatal, "ok": not any(fatal.values()),
        "zero_spread_bars": int((raw.spread == 0).sum()),
        "weekend_bars": int((weekday >= 5).sum()),
        "missing_hours_inside_days": int((inside // 3600 - 1).sum()),
        "gaps_over_4_days": [str(pd.Timestamp(t[i], unit="s")) for i in np.flatnonzero(step > 4 * 86400)],
        "jumps_over_10_robust_sd": int((np.abs(ret) > 10 * mad).sum()),
        "bars_per_year": {int(k): int(v) for k, v in years.value_counts().sort_index().items()},
        "median_spread_points_per_year": {int(k): float(v) for k, v in raw.spread.groupby(years).median().items()},
    }
