"""Two-leg backtest. Decisions at the last common close of a New York day, fills at the first common open afterwards.

Both legs fill at the same bar. Bars are bid prices: a bought leg pays its spread at the entry, a sold leg at the exit.
Results are shares of the capital of one pair (1.0); a position has a gross value of 2.0, as in the papers (one unit long, one short).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from hqte.backtest.engine import nights


@dataclass(frozen=True)
class PairMarket:
    symbol: str
    point: float
    floor_spread_pts: float   # at ref_price
    ref_price: float
    swap_long: float          # share of the value per night, negative = cost
    swap_short: float
    triple_weekday: int
    first_hour: int = 0


def from_spec(symbol: str, spec: dict, floor_pts: float, ref: float | None = None, first_hour: int = 0) -> PairMarket:
    """Swap as a share of the position's value. Mode 1: points; mode 3: money per lot in the margin currency, here that of the index."""
    ref = ref or spec["bid"]
    mode = int(spec["swap_mode"])
    if mode not in (1, 3):
        raise ValueError(f"{symbol}: swap mode {mode} not handled")
    unit = spec["point"] / ref if mode == 1 else 1 / (spec["contract"] * ref)
    return PairMarket(symbol, spec["point"], floor_pts, ref, spec["swap_long"] * unit, spec["swap_short"] * unit, int(spec["swap_triple_day"]) - 1, first_hour)


def pair_table(ha: pd.DataFrame, hb: pd.DataFrame, ma: PairMarket, mb: PairMarket) -> pd.DataFrame:
    """One row per New York day with closes at the same moment and the next common tradable open."""
    cols = ["opened_at", "closed_at", "server_time", "day", "open", "close", "spread"]
    h = ha[cols].merge(hb[["opened_at", "open", "close", "spread"]], on="opened_at", suffixes=("_a", "_b"))
    size = h.groupby("day").opened_at.transform("size")
    h = h[size >= 5].reset_index(drop=True)      # stubs around holidays are no trading day
    last = h.groupby("day").tail(1).index.to_numpy()
    hour = h.server_time.to_numpy("int64") // 3600 % 24
    good = np.where(hour >= max(ma.first_hour, mb.first_hour), np.arange(len(h)), len(h))
    nxt = np.append(np.minimum.accumulate(good[::-1])[::-1], len(h))[last + 1]
    keep = nxt < len(h)
    d, f = h.loc[last].reset_index(drop=True), h.reindex(np.where(keep, nxt, last)).reset_index(drop=True)
    out = pd.DataFrame({"day": d.day, "at": d.closed_at, "a": d.close_a, "b": d.close_b, "fill_at": np.where(keep, f.opened_at, -1), "fa": np.where(keep, f.open_a, np.nan), "fb": np.where(keep, f.open_b, np.nan)})
    for m, s in ((ma, "a"), (mb, "b")):
        pts = np.maximum(f[f"spread_{s}"], m.floor_spread_pts * f[f"open_{s}"] / m.ref_price)
        out[f"s{s}"] = np.where(keep, pts * m.point / f[f"open_{s}"], np.nan)
        n = nights(f.server_time.to_numpy(), m.triple_weekday)     # nights between this fill and the one before
        out[f"n{s}"] = np.where(keep, n, 0)
    return out


def simulate(t: pd.DataFrame, sig: pd.DataFrame, ma: PairMarket, mb: PairMarket, stop=None, max_days=None, spread_x=1.0, swap_x=1.0) -> tuple[np.ndarray, list[dict]]:
    """`t`: rows of one trading window, `sig`: its signals. The last row closes everything at its own close.

    Returns the daily results and the trades. After a stop or a time exit the same side stays blocked until its normal exit condition was met.
    """
    a, b, fa, fb, sa, sb, na, nb = (t[k].to_numpy(float) for k in ("a", "b", "fa", "fb", "sa", "sb", "na", "nb"))
    side, xl, xs, wa, wb = (sig[k].to_numpy() for k in ("side", "out_long", "out_short", "wa", "wb"))
    at, fill_at, N = t["at"].to_numpy(), t.fill_at.to_numpy(), len(t)
    marks, trades, pos, blocked, done = np.zeros(N), [], None, {1: False, -1: False}, 0.0

    def close(i, pa, pb, ca, cb, when, why):
        """pa, pb: price ratios are measured at these bids; ca, cb: spreads of this moment."""
        nonlocal pos, done
        p = pos
        gross = p["wa"] * (pa / p["fa"] - 1) + p["wb"] * (pb / p["fb"] - 1)
        cost = p["cost"] + spread_x * (max(-p["wa"], 0) * ca * pa / p["fa"] + max(-p["wb"], 0) * cb * pb / p["fb"])
        net = gross - cost + p["swap"]
        done += net
        trades.append({"side": p["side"], "decided_at": int(p["decided"]), "opened_at": int(p["at"]), "closed_at": int(when), "days": i - p["i"], "wa": p["wa"], "wb": p["wb"],
                       "gross": gross, "spread_cost": -cost, "swap": p["swap"], "net": net, "exit": why})
        pos = None

    for i in range(N):
        if pos:                                    # the swap up to this close: fill nights of the row before
            if i > pos["i"] + 1:
                pos["swap"] += swap_x * sum(abs(w) * (m.swap_long if w > 0 else m.swap_short) * n for w, m, n in ((pos["wa"], ma, na[i - 1]), (pos["wb"], mb, nb[i - 1])))
            value = pos["wa"] * (a[i] / pos["fa"] - 1) + pos["wb"] * (b[i] / pos["fb"] - 1) - pos["cost"] + pos["swap"]
        else:
            value = 0.0
        for s, x in ((1, xl), (-1, xs)):
            if x[i]:
                blocked[s] = False
        if i == N - 1 or not np.isfinite(fa[i]):
            if pos:
                close(i, a[i], b[i], sa[i - 1], sb[i - 1], at[i], "window end")
                value = 0.0
            marks[i] = done + value
            if i == N - 1:
                break
            continue
        marks[i] = done + value
        why = None
        if pos:
            s = pos["side"]
            if xl[i] if s > 0 else xs[i]:
                why = "signal"
            elif stop is not None and value <= -stop:
                why = "stop"
            elif max_days is not None and i - pos["i"] >= max_days:
                why = "time"
            if why:
                if fill_at[i] != fill_at[i - 1]:
                    pos["swap"] += swap_x * sum(abs(w) * (m.swap_long if w > 0 else m.swap_short) * n for w, m, n in ((pos["wa"], ma, na[i]), (pos["wb"], mb, nb[i]))) if i > pos["i"] else 0.0
                close(i, fa[i], fb[i], sa[i], sb[i], fill_at[i], why)
                blocked[s] = why != "signal"
        if not pos and side[i] and not blocked[int(side[i])]:
            s = int(side[i])
            va, vb = s * wa[i], s * wb[i]
            pos = {"side": s, "wa": va, "wb": vb, "fa": fa[i], "fb": fb[i], "i": i, "at": fill_at[i], "decided": at[i], "swap": 0.0,
                   "cost": spread_x * (max(va, 0) * sa[i] + max(vb, 0) * sb[i])}
    return np.diff(marks, prepend=0.0), trades
