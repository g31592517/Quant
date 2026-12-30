"""Risk profiles, step 1: the trades of the old tests as parent setups with hourly paths. Usage: rp_setups.py trend | pairs | ranking | jump | check

No signal, entry or exit is changed. Every leg is expressed in USD per standard lot: hourly value against the entry, swap so
far, cost of opening and of closing. Writes data/cache/setups_<part>.pkl (local, contains prices). `check` compares with the old results.
"""
import json
import pickle
import sys
from functools import lru_cache

import numpy as np
import pandas as pd

from hqte.backtest.engine import nights
from hqte.costs.model import INSTRUMENTS
from hqte.risk.setup import Setup
from hqte.risk.sizing import Basis, Volume
from scripts.m5_dataset import A1, A2, A3, BLOCKS, C10, CACHE, JUMP, PAIRS, day_table, ny16, read
from scripts.run_pairs import manifests, market
from scripts.run_ranking import CURRENCIES

HORIZON = {"B6": 63, "A3": 21, "C10a": 21, "C10b": 21, "C10c": 5, "C10d": 5, "C10e": 5, "C10f": 1}
PARTS = ("trend", "pairs", "ranking", "jump")
MARGIN = lambda s: 0.005 if s == "XAUUSD" else 0.02 if s in ("XAGUSD", "UKOIL.S", "USOIL.S") else 0.0025


@lru_cache(maxsize=None)
def bars(s):
    """Hourly arrays of one market, stored once."""
    f = CACHE / f"H1_{s}.npz"
    if not f.exists():
        h, _ = market(s)
        np.savez(f, opened=h.opened_at.to_numpy("int64"), closed=h.closed_at.to_numpy("int64"), server=h.server_time.to_numpy("int64"), day=h.day.to_numpy().astype("datetime64[s]").astype("int64"),
                 **{k: h[k].to_numpy(float) for k in ("open", "high", "low", "close", "spread")})
        market.cache_clear()
    with np.load(f) as z:
        return {k: z[k] for k in z.files}


@lru_cache(maxsize=None)
def contract(s):
    """USD per lot for a price move of 1 (None: the USD is the base currency, one lot is worth 100,000 USD)."""
    q = manifests()[s]["spec"]
    if s.endswith(".Z") and s.startswith("USD"):
        return None
    return q["contract"]            # indices: 1 USD per point as reported; USA500: contract and swap say 1, the tick value says 10 (docs/results/RISK_PROFILES_REPORT.md)


def volume(s):
    q = manifests()[s]["spec"]
    return Volume(q["vol_min"], q["vol_step"], q["vol_max"])


@lru_cache(maxsize=None)
def spec(s):
    f = CACHE / "pair_market.pkl"
    known = pickle.load(open(f, "rb")) if f.exists() else {}
    if s not in known:
        known[s] = market(s)[1]
        market.cache_clear()
        pickle.dump(known, open(f, "wb"))
    return known[s]


def lot_value(s, price):
    c = contract(s)
    return 100_000.0 if c is None else c * price


def moves(s, side, p0, p):
    """USD per lot at prices p after an entry at p0."""
    c = contract(s)
    return side * ((p - p0) * c if c is not None else 100_000 * (1 - p0 / p))


@lru_cache(maxsize=None)
def daily_returns(s):
    d = day_table(s)
    return pd.DatetimeIndex(d.day), d.closed_at.to_numpy("int64"), np.append(np.nan, np.diff(np.log(d.close.to_numpy())))


def covariance(symbols, decided, n=250):
    """Daily returns of the symbols on common trading days closed before the decision. Matched by day, because closing hours can differ."""
    x = pd.concat([pd.Series(r[t <= decided], d[t <= decided]) for d, t, r in map(daily_returns, symbols)], axis=1, join="inner").sort_index()
    x = x.iloc[-n - 60:].dropna().iloc[-n:]
    return np.atleast_2d(np.cov(x.to_numpy().T)) if len(x) >= 60 else np.full((len(symbols),) * 2, np.nan)


def spread_share(s, i, at_close=False):
    b, m = bars(s), spec(s)
    px = b["close"][i] if at_close else b["open"][i]
    return max(b["spread"][i], m.floor_spread_pts * px / m.ref_price) * m.point / px


def leg(s, side, i, j, grid, at_close):
    """One leg from the open of bar i to the open of bar j (or its close). Bid prices; costs are kept apart."""
    b, m = bars(s), spec(s)
    p0, p1 = b["open"][i], b["close"][j] if at_close else b["open"][j]
    last = j if at_close else j - 1
    k = np.clip(np.searchsorted(b["closed"], grid, side="right") - 1, i - 1, max(last, i - 1))
    price = np.where(k < i, p0, b["close"][np.maximum(k, i)])
    v0 = lot_value(s, p0)
    n = np.cumsum(nights(b["server"][i: j + 1], m.triple_weekday))
    rate = (m.swap_long if side > 0 else m.swap_short) * v0
    return {"path": moves(s, side, p0, price), "swap": rate * np.where(k < i, 0, n[np.clip(k - i, 0, len(n) - 1)]), "gross": moves(s, side, p0, p1), "swap_all": rate * n[-1], "value": v0, "entry_spread": spread_share(s, i) * v0,
            "exit_spread": spread_share(s, j, at_close) * lot_value(s, p1), "fresh": p1}


def grid_of(symbols, a, b):
    g = [x["closed"][(x["closed"] > a) & (x["closed"] <= b)] for x in map(bars, symbols)]
    return np.unique(np.concatenate(g)) if len(g) > 1 else g[0]


def trend():
    out = []
    for tag, names in (("a1", A1), ("a2", A2)):
        for rule, config in names.items():
            for s, inst in INSTRUMENTS.items():
                b = bars(s)
                for block in BLOCKS:
                    r = next(x for x in read(f"results/{tag}_{block}_{s}.json") if x["config"] == config)
                    t = pd.read_csv(f"results/{tag}_{block}_{s}_{r['id'].split('|')[1]}.csv")
                    for x in t.itertuples():
                        i = int(np.searchsorted(b["opened"], x.opened_at))
                        g = grid_of((s,), x.opened_at, x.closed_at if x.exit_reason != "end" else x.closed_at + 3600)
                        j = i + len(g)
                        p0, n = b["open"][i], np.cumsum(nights(b["server"][i:j + 1], inst.triple_weekday))[: len(g)] if len(g) else np.zeros(0)
                        up, down = (moves(s, x.direction, p0, b[k][i:j]) for k in (("high", "low") if x.direction > 0 else ("low", "high")))
                        spread = -x.spread_cost / x.lots
                        out.append(Setup(id=f"{rule}|{s}|{x.opened_at}", parent=f"{rule}|{s}|{x.opened_at}", share=1.0, rule=rule, strategy=rule[:2], market=s, kind="stop", entry="next hour after the daily close", exit={"signal": "opposite signal or month end", "stop": "stop of the strategy", "end": "end of the block"}[x.exit_reason],
                                         decided=int(x.decided_at), opened=int(x.opened_at), closed=int(x.closed_at), symbols=(s,), side=np.array([x.direction]), lots1=np.ones(1), value=np.array([lot_value(s, p0)]), basis=Basis("stop", loss=x.risk_usd / x.lots), hours=g,
                                         path=moves(s, x.direction, p0, b["close"][i:j])[None], swap=(x.swap / x.lots * n / max(n[-1] if len(n) else 1, 1))[None], open_cost=np.array([spread if x.direction > 0 else 0.0]), close_cost=np.array([0.0 if x.direction > 0 else spread]),
                                         gross=np.array([x.gross / x.lots]), swap_all=np.array([x.swap / x.lots]), high=up, low=down, stop_loss=x.risk_usd / x.lots, old=x.r, old_unit=x.risk_usd / x.lots))
    return out


def pairs():
    out = []
    for rule, k in PAIRS.items():
        T = [t for b in BLOCKS for t in read(f"results/pairs_{b}_{k}.json")["trades"]["net"]]
        for t in T:
            t["parent"] = f"{rule}|{t['pair']}|{t['side']}|{t['opened_at']}"
        n = pd.Series([t["parent"] for t in T]).value_counts()
        for t in T:
            a, b = t["pair"].split("/")
            w, side = np.abs([t["wa"], t["wb"]]), np.sign([t["wa"], t["wb"]]).astype(int)
            end = t["exit"] == "window end"
            g = grid_of((a, b), t["opened_at"], t["closed_at"])
            L = []
            for s, d in ((a, side[0]), (b, side[1])):
                x = bars(s)
                i, j = int(np.searchsorted(x["opened"], t["opened_at"])), int(np.searchsorted(x["closed"] if end else x["opened"], t["closed_at"]))
                L.append(leg(s, d, i, j, g, end))
            v = np.array([x["value"] for x in L])
            cost = np.array([x["entry_spread"] if d > 0 else x["exit_spread"] for x, d in zip(L, side)])
            b6 = rule.startswith("B6")
            basis = Basis("estimate", cov=covariance((a, b), t["decided_at"]), value=side * v, cost=cost, horizon=HORIZON["B6"]) if b6 else Basis("limit", loss=0.07 + float((w / v) @ cost))
            out.append(Setup(id=f"{t['parent']}|{t.get('book', '')}", parent=t["parent"], share=1 / int(n[t["parent"]]), rule=rule, strategy=rule[:2], market=t["pair"], kind=basis.kind, entry="next common open", exit={"signal": "spread back at its mean", "stop": "loss limit of the strategy", "time": "50 days", "window end": "end of the trading window"}[t["exit"]],
                             decided=int(t["decided_at"]), opened=int(t["opened_at"]), closed=int(t["closed_at"]), symbols=(a, b), side=side, lots1=w / v, value=v, basis=basis, hours=g, path=np.stack([x["path"] for x in L]), swap=np.stack([x["swap"] for x in L]),
                             open_cost=np.where(side > 0, cost, 0), close_cost=np.where(side > 0, 0, cost), gross=np.array([x["gross"] for x in L]), swap_all=np.array([x["swap_all"] for x in L]), old=t["net"]))
    return out


def ranking():
    out = []
    for rule, old in {**A3, **C10}.items():
        R = {b: read(f"results/ranking_{b}.json")[old] for b in BLOCKS}
        cal = "USA100" if rule.startswith("C10e") else "EURUSD.Z"
        d = day_table(cal)
        days, ends = d.day.to_numpy().astype("datetime64[s]").astype("int64"), d.closed_at.to_numpy("int64")
        held = [(int(pd.Timestamp(k).timestamp()), w) for b in BLOCKS for k, w in R[b]["held"].items()]
        net = [pd.Series(R[b]["daily"]["net"]) for b in BLOCKS]
        net = pd.concat([net[0], net[1].iloc[1:]])
        first = {}
        for s in (CURRENCIES if cal != "USA100" else ("USA100", "USA500")):
            x = bars(s)
            hour = x["server"] // 3600 % 24
            ok = np.flatnonzero((hour >= 10) & (hour < 20))
            u, i = np.unique(x["day"][ok], return_index=True)
            first[s] = u, ok[i]
        for q, (day, w) in enumerate(held):
            if not w:
                continue
            nxt = held[q + 1][0] if q + 1 < len(held) else None
            symbols, L, W, side = [], [], [], []
            for s, x in w.items():
                own = 1 if x > 0 else -1                                        # owns the unit of the ranking
                d_ = -own if s.startswith("USD") and s.endswith(".Z") else own   # direction of the symbol
                u, idx = first[s]
                a = np.searchsorted(u, day, side="right")
                if a >= len(u):
                    continue
                i = int(idx[a])
                if nxt is not None and np.searchsorted(u, nxt, side="right") < len(u):
                    j, end = int(idx[np.searchsorted(u, nxt, side="right")]), False
                else:
                    j, end = len(bars(s)["closed"]) - 1, True
                symbols.append(s), W.append(abs(x)), side.append(d_), L.append((s, d_, i, j, end))
            start, stop = min(bars(s)["opened"][i] for s, _, i, _, _ in L), max(bars(s)["closed"][j] if e else bars(s)["opened"][j] for s, _, _, j, e in L)
            g = grid_of(symbols, start, stop)
            L = [leg(s, d_, i, j, g, e) for s, d_, i, j, e in L]
            v, side = np.array([x["value"] for x in L]), np.array(side)
            open_, close_ = (np.array([x[k] / 2 for x in L]) for k in ("entry_spread", "exit_spread"))
            decided = int(ends[np.searchsorted(days, day)])
            key = rule.split()[0]
            a, b = (str(pd.Timestamp(z, unit="s").date()) for z in (day, nxt or days[-1]))
            out.append(Setup(id=f"{rule}|{a}", parent=f"{rule}|{a}", share=1.0, rule=rule, strategy="A3" if key == "A3" else "C10", market="basket", kind="estimate", entry="next day, 10:00 server time", exit="next rebalancing", decided=decided, opened=int(start), closed=int(stop), symbols=tuple(symbols), side=side,
                             lots1=np.array(W) / v, value=v, basis=Basis("estimate", cov=covariance(symbols, decided), value=side * v, cost=open_ + close_, horizon=HORIZON[key]), hours=g, path=np.stack([x["path"] for x in L]), swap=np.stack([x["swap"] for x in L]), open_cost=open_, close_cost=close_,
                             gross=np.array([x["gross"] for x in L]), swap_all=np.array([x["swap_all"] for x in L]), rolls=True, old=float(net[(net.index > a) & (net.index <= b)].sum())))
    return out


def jump():
    out = []
    for rule, use in JUMP.items():
        cases = {}
        for b in BLOCKS:
            R = read(f"results/jump_{b}.json")
            for s in use:
                labels = sorted({d for q in BLOCKS for d in read(f"results/jump_{q}.json")[s]["daily"]["net"]})
                for c in R[s]["cases"]:
                    k = labels.index(c["day"])
                    before = labels[k - 1] if k else str((pd.Timestamp(c["day"]) - pd.offsets.BDay(1)).date())
                    cases.setdefault(c["day"], []).append((s, c, ny16(before)))
        for day, group in sorted(cases.items()):
            decided, L, symbols, side = group[0][2], [], [], []
            for s, c, at in group:
                x = bars(s)
                symbols.append(s), side.append(c["side"]), L.append((s, c["side"], int(np.searchsorted(x["opened"], at)), int(np.searchsorted(x["closed"], ny16(day))), True))
            start = min(bars(s)["opened"][i] for s, _, i, _, _ in L)
            g = grid_of(symbols, start, ny16(day))
            L = [leg(s, d, i, j, g, e) for s, d, i, j, e in L]
            v, side = np.array([x["value"] for x in L]), np.array(side)
            cost = np.array([x["entry_spread"] if d > 0 else x["exit_spread"] for x, d in zip(L, side)])
            out.append(Setup(id=f"{rule}|{day}", parent=f"{rule}|{day}", share=1.0, rule=rule, strategy="C10f", market="+".join(symbols), kind="estimate", entry="first open after 16:00 New York", exit="16:00 New York of the next day", decided=decided, opened=int(start), closed=ny16(day), symbols=tuple(symbols), side=side, lots1=1 / v, value=v,
                             basis=Basis("estimate", cov=covariance(symbols, decided), value=side * v, cost=cost, horizon=1), hours=g, path=np.stack([x["path"] for x in L]), swap=np.stack([x["swap"] for x in L]), open_cost=np.where(side > 0, cost, 0), close_cost=np.where(side > 0, 0, cost),
                             gross=np.array([x["gross"] for x in L]), swap_all=np.array([x["swap_all"] for x in L]), old=float(sum(c["net"] for _, c, _ in group))))
    return out


def load(part):
    return pickle.load(open(CACHE / f"setups_{part}.pkl", "rb"))


def measure():
    """Recalculates only the covariances of stored setups."""
    from dataclasses import replace
    for part in PARTS[1:]:
        S = load(part)
        for s in S:
            if s.kind == "estimate":
                s.basis = replace(s.basis, cov=covariance(s.symbols, s.decided))
        with open(CACHE / f"setups_{part}.pkl", "wb") as f:
            pickle.dump(S, f)
        r = np.array([s.basis.of(s.lots1, 1.0) for s in S if s.kind == "estimate"])
        print(part, len(r), "estimates,", int(np.isnan(r).sum()), "not measurable; smallest / median / largest risk per unit", np.nanmin(r).round(4), np.nanmedian(r).round(4), np.nanmax(r).round(4))


def check():
    for part in PARTS:
        S, rows = load(part), []
        for k, s in enumerate(S):
            r = float(s.lots1 @ (s.gross + s.swap_all - s.open_cost - s.close_cost))
            if s.rolls and k and S[k - 1].rule == s.rule and S[k - 1].closed == s.opened:        # continuing legs were not traded; half of the saving belongs to each side of the boundary
                p = S[k - 1]
                same = {(a, d): i for i, (a, d) in enumerate(zip(p.symbols, p.side))}
                for i, (a, d) in enumerate(zip(s.symbols, s.side)):
                    if (a, d) in same:
                        j = same[a, d]
                        r += min(s.lots1[i], p.lots1[j]) * (s.open_cost[i] + p.close_cost[j])
            rows.append((s.rule, r / s.old_unit, s.old))
        x = pd.DataFrame(rows, columns=["rule", "new", "old"])
        x["d"] = (x.new - x.old).abs()
        g = x.groupby("rule", sort=False).agg(setups=("d", "size"), old=("old", "mean"), new=("new", "mean"), median_gap=("d", "median"), largest_gap=("d", "max"))
        print(part, len(S), "setups\n", g.to_string(float_format=lambda v: f"{v:+.6f}"))


if __name__ == "__main__":
    what = sys.argv[1]
    if what in ("check", "measure"):
        {"check": check, "measure": measure}[what]()
    else:
        pickle.dump({"trend": trend, "pairs": pairs, "ranking": ranking, "jump": jump}[what](), open(CACHE / f"setups_{what}.pkl", "wb"))
        print(what, "done")
