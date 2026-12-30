"""Single-instrument event loop on closed bars. Bars are BID prices, as in MT5.

Buy at ask, sell at bid. Long stops trigger on bid, short stops on ask. A gap through a stop fills at
the first price after the gap. A decision made at a bar's close fills at the next bar's open.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from math import floor

import numpy as np
import pandas as pd

from hqte.contracts import Leg, Signal
from hqte.costs.model import Costs, Instrument


@dataclass
class Result:
    trades: pd.DataFrame
    daily: pd.Series      # marked-to-market equity at the end of each trading day
    refused: int          # entries below the minimum volume


def _utc(s: int) -> datetime:
    return datetime.fromtimestamp(int(s), tz=timezone.utc)


def nights(server_time: np.ndarray, triple: int) -> np.ndarray:
    """Swap nights charged at each bar: server midnights passed since the bar before (Mon-Fri, triple day x3)."""
    day = np.asarray(server_time, dtype="int64") // 86400
    out = np.zeros(len(day), dtype=int)
    for i in np.flatnonzero(np.diff(day)) + 1:
        for d in range(day[i - 1], day[i]):
            wd = (d + 3) % 7
            out[i] += 0 if wd >= 5 else 3 if wd == triple else 1
    return out


def run(bars: pd.DataFrame, dec: pd.DataFrame, inst: Instrument, costs: Costs = Costs(), *, strategy_id="test",
        config_hash="", start=None, end=None, equity0=100_000.0, risk=0.005, fixed_lots: float | None = None) -> Result:
    """`start`/`end` (UTC seconds) limit the decisions acted on; an open trade is closed at the last bar before `end`."""
    if end is not None:
        bars = bars[bars.closed_at <= end]
    t = bars.opened_at.to_numpy("int64")
    o, h, l, c = (bars[k].to_numpy(float).tolist() for k in ("open", "high", "low", "close"))
    pts = bars.spread.to_numpy(float)
    if costs.use_floor:
        floor_pts = inst.floor_spread_pts * (np.array(o) / inst.ref_price if costs.scale_to_price else 1.0)
        pts = np.maximum(pts, floor_pts)
    base = pts * inst.point
    sp, sl = (base * costs.spread_x).tolist(), (base * costs.slippage_spreads).tolist()
    nt = nights(bars.server_time.to_numpy(), inst.triple_weekday).tolist()
    day = bars.day.to_numpy()
    last_of_day = np.append(day[1:] != day[:-1], True).tolist()

    at = dec.closed_at.to_numpy("int64")
    keep = np.ones(len(dec), bool) if start is None else at >= start
    tradable = bars.server_time.to_numpy("int64") // 3600 % 24 >= inst.first_hour
    following = np.append(np.minimum.accumulate(np.where(tradable, np.arange(len(t)), len(t))[::-1])[::-1], len(t))
    where = following[np.searchsorted(t, at, side="left")]  # the next bar in which an order is accepted
    plan = [-1] * (len(t) + 1)
    for j in np.flatnonzero(keep):
        if where[j] < len(t):
            plan[where[j]] = int(j)
    entry, xl, xs = dec.entry.tolist(), dec.exit_long.tolist(), dec.exit_short.tolist()
    dist, at = dec.stop_distance.tolist(), at.tolist()

    bal, pos, refused, trades, marks, mark_day = equity0, None, 0, [], [], []

    def close(i: int, raw: float, why: str) -> None:
        nonlocal bal, pos
        d, p = pos["dir"], pos
        px = raw - sl[i] if d > 0 else raw + sl[i]
        q = p["lots"] * inst.contract
        price_pnl = inst.usd((px - p["fill"]) * d * q, px)
        comm = -costs.commission_per_lot * p["lots"]
        net = price_pnl + p["swap"] + comm
        paid = p["spread"] if d > 0 else sp[i]
        spread_cost, slip_cost = inst.usd(paid * q, px), inst.usd((p["slip"] + sl[i]) * q, px)
        bal += net
        trades.append(dict(
            signal_id=p["id"], direction=d, lots=p["lots"], decided_at=p["decided"], opened_at=int(t[p["i"]]),
            closed_at=int(t[i]), fill=p["fill"], stop=p["stop"], exit=px, exit_reason=why, risk_usd=p["risk"],
            gross=price_pnl + spread_cost + slip_cost, spread_cost=-spread_cost, slippage=-slip_cost, swap=p["swap"],
            commission=comm, net=net, r=net / p["risk"],
            mfe_r=max(0.0, (p["best"] - p["fill"]) * d / p["dist"]), mae_r=min(0.0, (p["worst"] - p["fill"]) * d / p["dist"]),
            days=(t[i] - t[p["i"]]) / 86400))
        pos = None

    for i in range(len(o)):
        if pos and nt[i]:
            pos["swap"] += inst.swap_usd(pos["dir"], pos["lots"], o[i], nt[i], costs.scale_to_price) * costs.swap_x
        j = plan[i]
        if j >= 0:
            e = entry[j]
            if pos and ((xl[j] if pos["dir"] > 0 else xs[j]) or e == -pos["dir"]):
                close(i, o[i] if pos["dir"] > 0 else o[i] + sp[i], "signal")
            if e and not pos:
                fill = o[i] + sp[i] + sl[i] if e > 0 else o[i] - sl[i]
                stop = fill - e * dist[j]
                per_lot = inst.usd((dist[j] + sl[i]) * inst.contract, fill) + costs.commission_per_lot
                lots = fixed_lots or min(floor(bal * risk / per_lot / inst.vol_step + 1e-9) * inst.vol_step, inst.vol_max)
                if lots < inst.vol_min:
                    refused += 1
                else:
                    sig = Signal(signal_id=f"{strategy_id}|{config_hash}|{inst.symbol}|{at[j]}", strategy_id=strategy_id,
                                 config_hash=config_hash, decided_at=_utc(at[j]), valid_from=_utc(t[i]),
                                 legs=(Leg(inst.symbol, e),), stop=stop)
                    pos = dict(id=sig.signal_id, dir=e, lots=lots, fill=fill, stop=stop, dist=dist[j], i=i, decided=at[j],
                               swap=0.0, spread=sp[i], slip=sl[i], risk=per_lot * lots, best=fill, worst=fill)
        if pos:
            if pos["dir"] > 0:
                pos["best"], pos["worst"] = max(pos["best"], h[i]), min(pos["worst"], l[i])
                if l[i] <= pos["stop"]:
                    close(i, pos["stop"] if pos["i"] == i else min(o[i], pos["stop"]), "stop")
            else:
                pos["best"], pos["worst"] = min(pos["best"], l[i] + sp[i]), max(pos["worst"], h[i] + sp[i])
                if h[i] + sp[i] >= pos["stop"]:
                    close(i, pos["stop"] if pos["i"] == i else max(o[i] + sp[i], pos["stop"]), "stop")
        if last_of_day[i]:
            if i == len(o) - 1 and pos:
                close(i, c[i] if pos["dir"] > 0 else c[i] + sp[i], "end")
            open_pnl = 0.0
            if pos:
                px = c[i] if pos["dir"] > 0 else c[i] + sp[i]
                open_pnl = inst.usd((px - pos["fill"]) * pos["dir"] * pos["lots"] * inst.contract, px) + pos["swap"]
            marks.append(bal + open_pnl)
            mark_day.append(day[i])
    curve = pd.Series(marks, index=pd.DatetimeIndex(mark_day), name="equity", dtype=float)
    if start is not None:
        curve = curve[curve.index >= pd.Timestamp(start, unit="s").normalize()]
    return Result(pd.DataFrame(trades), curve, refused)
