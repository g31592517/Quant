"""Compare the Python engine with MT5's Strategy Tester, trade by trade. Usage: parity.py <HQTE_parity.csv> <symbol> <from> <to>

Rule: Donchian 20/10, fixed 0.10 lots. Python runs with the spreads stored in the bars, not with the cautious floor.
"""
import sys

import numpy as np
import pandas as pd

from hqte.backtest.engine import run
from hqte.costs.model import INSTRUMENTS, Costs
from hqte.data.load import clock, load
from hqte.data.bars import week_start
from hqte.strategies.trend import CONFIGS, decide

file, sym, a, b = sys.argv[1:5]
inst, ts = INSTRUMENTS[sym], lambda x: int(pd.Timestamp(x).timestamp())
deals = pd.read_csv(file)
opened, closed = deals[deals.entry == 0].set_index("position"), deals[deals.entry == 1].set_index("position")
mt = pd.DataFrame({"dir": np.where(opened.type == 0, 1, -1), "opened": opened.time, "fill": opened.price, "closed": closed.time, "exit": closed.price,
                   "swap": closed.swap, "net": closed.profit + closed.swap, "why": closed.reason.map({4: "stop", 3: "signal"}).fillna("end")}).reset_index(drop=True)
h1, d = load(sym)
off = pd.Series(clock().offset_h.values, index=clock().week.values)
utc = lambda s: s - (off.reindex(week_start(s.to_numpy()), method="ffill").to_numpy() * 3600).astype("int64")
mt["opened"], mt["closed"] = utc(mt.opened), utc(mt.closed)
py = run(h1, decide(d, CONFIGS[2]), inst, Costs(use_floor=False, scale_to_price=False), start=ts(a), end=ts(b), fixed_lots=0.10).trades
py = py.rename(columns={"direction": "dir", "opened_at": "opened", "closed_at": "closed", "exit_reason": "why"})
print(f"MT5 {len(mt)} trades, Python {len(py)} trades")
used, rows = set(), []
for i, m in mt.iterrows():
    c = py[(py.dir == m.dir) & ((py.opened - m.opened).abs() <= 2 * 3600) & ~py.index.isin(used)]
    if c.empty:
        rows.append((i, None, *[np.nan] * 5, ""))
        continue
    j = c.index[0]
    used.add(j)
    p = py.loc[j]
    rows.append((i, j, p.fill - m.fill, (p.closed - m.closed) / 3600, p.exit - m.exit, p.swap - m.swap, p.net - m.net, "" if p.why == m.why else f"{p.why}/{m.why}"))
r = pd.DataFrame(rows, columns=["mt5", "python", "d_fill", "d_close_h", "d_exit", "d_swap", "d_net", "reason"])
ok = r.python.notna()
print(f"matched {ok.sum()}; only in MT5 {(~ok).sum()}; only in Python {len(py) - len(used)}")
print("difference Python minus MT5, matched trades"); print(r.loc[ok, ["d_fill", "d_close_h", "d_exit", "d_swap", "d_net"]].describe().loc[["mean", "min", "50%", "max"]].round(3).to_string())
same = ok & (r.d_close_h.abs() <= 1.01) & (r.reason == "")
print(f"same day, direction and exit: {same.sum()} of {len(mt)}; net MT5 {mt.net.sum():.2f}, Python {py.net.sum():.2f}; swap MT5 {mt.swap.sum():.2f}, Python {py.swap.sum():.2f}")
f = lambda s: str(pd.Timestamp(s, unit="s"))[:16]
for i in r.index[~same]:
    m = mt.loc[i]
    q = "" if not ok[i] else f"-> Python {f(py.loc[r.python[i]].closed)} {py.loc[r.python[i]].exit:.2f} {py.loc[r.python[i]].why}"
    print("DIFF MT5", m.dir, f(m.opened), m.fill, f(m.closed), m.exit, m.why, q)
for j in py.index.difference(list(used)):
    p = py.loc[j]
    print("ONLY PYTHON", p.dir, f(p.opened), round(p.fill, 2), f(p.closed), round(p.exit, 2), p.why)

# proof for the remaining differences: MT5's stop follows from MT5's own fill and the common stop distance; when is it touched?
dec = decide(d, CONFIGS[2]).set_index("closed_at").stop_distance
bars = h1.set_index("opened_at")
explained = 0
for i, m in mt.iterrows():
    dist = dec[dec.index <= m.opened].iloc[-1]
    stop = m.fill - m.dir * dist
    x = bars[(bars.index >= m.opened // 3600 * 3600) & (bars.index <= m.closed)]
    hit = x.index[(x.low <= stop) if m.dir > 0 else (x.high + x.spread * inst.point >= stop)]
    first = hit[0] if len(hit) else None
    good = (m.why == "stop" and first is not None and abs(first - m.closed // 3600 * 3600) <= 3600) or (m.why != "stop" and first is None)
    explained += good
    if not good:
        print("NOT EXPLAINED", m.dir, f(m.opened), m.fill, "stop", round(stop, 2), "first touch", f(first) if first else None, "MT5", f(m.closed), m.exit, m.why)
print(f"MT5 exits that follow from MT5's own fill and the common rules: {explained} of {len(mt)}")
