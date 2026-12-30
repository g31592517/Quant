"""Backtest of a basket with target weights: A3 and C10. One decision a day at 17:00 New York, fills the next day at FILL_HOUR.

`value` is the USD value of one unit held (currencies quoted as USDXXX are inverted), so a long weight always means owning
the foreign currency or the index. Each trade pays half the spread on the value traded; nights pay the swap of the side held.
Results are shares of a constant capital of 1.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from hqte.backtest.engine import nights
from hqte.backtest.pairs import PairMarket

FILL_HOUR = 10     # server hour, 08:00 in London: no trading in the wide quotes after the daily close


@dataclass
class Panel:
    days: pd.DatetimeIndex
    close: np.ndarray      # days x markets, USD value at 17:00 New York, last known value on missing days
    fill: np.ndarray       # value at the fill that follows the decision of this day; nan = no trade possible
    half: np.ndarray       # half spread at that fill, share of the value
    nights: np.ndarray     # nights between the fill of the day before and this fill
    swap_long: np.ndarray  # per night, share of the value, for owning / owing the unit
    swap_short: np.ndarray
    names: list[str]


def panel(data: dict[str, tuple[pd.DataFrame, PairMarket]], calendar: str) -> Panel:
    """data: hourly bars (hqte.data.bars.to_utc) and contract per market; `calendar`: the market whose days are used."""
    days = pd.DatetimeIndex(np.sort(data[calendar][0].day.unique()))
    size = data[calendar][0].groupby("day").size()
    days = days[(size.reindex(days) >= 5).to_numpy()]
    C, F, S, N, L, K = [], [], [], [], [], []
    for name, (h, m) in data.items():
        inverse = name.startswith("USD") and name.endswith(".Z")
        close = h.groupby("day").close.last().reindex(days)
        hour = h.server_time.to_numpy("int64") // 3600 % 24
        f = h[(hour >= FILL_HOUR) & (hour < 20)].groupby("day").first().reindex(days).shift(-1)     # the next day's bar
        pts = np.maximum(f.spread, m.floor_spread_pts * f.open / m.ref_price)
        half = pts * m.point / f.open / 2
        t = f.server_time.ffill().bfill().to_numpy("int64")
        value = 1 / close if inverse else close
        fill = 1 / f.open if inverse else f.open
        C.append(value.ffill()), F.append(fill), S.append(half), N.append(np.where(f.open.notna(), nights(t, m.triple_weekday), 0))
        L.append(m.swap_short if inverse else m.swap_long), K.append(m.swap_long if inverse else m.swap_short)
    col = lambda x: np.column_stack([np.asarray(v, float) for v in x])
    return Panel(days, col(C), col(F), col(S), col(N), np.array(L), np.array(K), list(data))


def simulate(p: Panel, W: np.ndarray, start: int, stop: int, spread_x=1.0, swap_x=1.0) -> dict:
    """W: target weights decided at each day's close, a row of nan = keep the positions.

    A market without a price at the fill is traded on the next day that has one. Trades days start..stop-1; closed at the last close.

    Returns the daily results and their parts, and the value traded per day.
    """
    n = p.close.shape[1]
    own = np.zeros(n)      # net result per market
    target, open_order = np.zeros(n), np.zeros(n, bool)
    units, gross, cost, swap, traded = np.zeros(n), np.zeros(stop - start), np.zeros(stop - start), np.zeros(stop - start), np.zeros(stop - start)
    for k in range(start, stop - 1):
        c, f = p.close[k], p.fill[k]
        can = np.isfinite(f)
        ref = np.where(can, f, c)
        j = k + 1 - start
        first = units * np.where(units != 0, ref - c, 0)
        held = units * np.where(units != 0, ref, 0)
        paid = swap_x * np.where(held > 0, held * p.swap_long, -held * p.swap_short) * p.nights[k]
        swap[j] += paid.sum()
        own += first + paid
        if np.isfinite(W[k]).any():
            target, open_order = np.nan_to_num(W[k]), np.ones(n, bool)
        go = open_order & can
        if go.any():
            new = np.where(go, np.divide(target, ref, out=np.zeros(n), where=ref > 0), units)
            open_order &= ~go
            change = np.abs(new - units) * np.where(can, ref, 0)
            fee = spread_x * change * np.nan_to_num(p.half[k])
            cost[j] -= fee.sum()
            own -= fee
            traded[j] += change.sum()
            units = new
        then = units * np.where(units != 0, p.close[k + 1] - ref, 0)
        own += then
        gross[j] = first.sum() + then.sum()
    last = np.abs(units * np.where(units != 0, p.close[stop - 1], 0))        # close at the last close with the last known spread
    seen = pd.DataFrame(p.half[start:stop - 1]).ffill().iloc[-1].fillna(0).to_numpy() if stop - 1 > start else np.zeros(n)
    cost[-1] -= spread_x * np.sum(last * seen)
    traded[-1] += last.sum()
    own -= spread_x * last * seen
    return {"net": gross + cost + swap, "gross": gross, "cost": cost, "swap": swap, "traded": traded, "own": own}
