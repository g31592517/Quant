"""Phase 3B: one synchronised daily data set of every tested implementation, from the stored results. Usage: m5_dataset.py

Writes results/m5_returns.csv (net and gross, native size), results/m5_events.csv (one row per trade, period or evening) and
data/cache/m5_exposure.parquet (signed position per market at the end of each day, share of the rule's capital; local only).
Definitions: docs/M5_3B_PROTOCOL.md, section 3.
"""
import json
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from hqte.costs.model import INSTRUMENTS
from hqte.data.bars import daily
from scripts.run_jump import NEW
from scripts.run_pairs import CONFIGS as PAIR_CONFIGS, market

BLOCKS, SIX = ("seen", "holdout"), tuple(INSTRUMENTS)
CACHE = Path("data/cache")
A1 = {f"A1 {k} month{'s' * (k > 1)}": f"TSMOM {k}/1" for k in (12, 6, 3, 1)}
A2 = {f"A2 {n}": n for n in ("SMA 20/100", "SMA 50/200", "Donchian 20/10", "Donchian 55/20")}
A3 = {f"A3 {k} months" if k > 1 else "A3 1 month": f"A3 MOM {k}/1" for k in (1, 3, 6, 9, 12)}
C10 = {n: n for n in ("C10a monthly residual", "C10b monthly plain", "C10c weekly residual", "C10d weekly plain", "C10e Nasdaq against S&P 500")}
PAIRS = {c.name: k for k, c in enumerate(PAIR_CONFIGS)}
JUMP = {"C10f five indices": NEW, "C10f Nasdaq (found here)": ("USA100",)}
IMPLEMENTATIONS = (*A1, *A2, *A3, *PAIRS, *C10, *JUMP)
STRATEGY = {n: n.split()[0].rstrip("abcde") if not n.startswith("C10f") else "C10f" for n in IMPLEMENTATIONS}
REPRESENTATIVE = {"A1": ("A1 12 months",), "A2": tuple(A2), "A3": ("A3 1 month",), "B5": ("B5 cointegration",), "B6": tuple(n for n in PAIRS if n.startswith("B6")),
                  "B7": ("B7 Kalman, fitted speed",), "C10": ("C10a monthly residual",), "C10f": ("C10f five indices",)}


def read(path):
    return json.load(open(path, encoding="utf-8"))


def series(d):
    return pd.Series(list(d.values()), index=pd.DatetimeIndex(list(d)), dtype=float)


@lru_cache
def day_table(symbol):
    """Daily bars, cached on disk so that later steps need no hourly data."""
    f = CACHE / f"D1_{symbol}.parquet"
    if not f.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        h, _ = market(symbol)
        d = daily(h)
        d[d.hours >= 5].reset_index(drop=True).to_parquet(f)
        market.cache_clear()
    return pd.read_parquet(f)


@lru_cache
def calendar():
    return pd.DatetimeIndex(day_table("EURUSD.Z").day)


def to_calendar(x: pd.Series) -> pd.Series:
    """Compound results of days outside the calendar into the next calendar day; missing days inside the life of a rule are zero."""
    days = calendar()
    x = x[~x.index.duplicated()].sort_index()
    at = np.minimum(days.searchsorted(x.index), len(days) - 1)
    y = np.expm1(np.log1p(x).groupby(days[at]).sum())
    return y.reindex(days[(days >= y.index[0]) & (days <= days[-1])]).fillna(0.0)


def both(parts):
    """seen then holdout; the first holdout day of the rankings repeats 31 December 2025 with a zero."""
    a, b = parts
    return pd.concat([a, b[b.index > a.index[-1]]])


def trend_files(tag, config):
    """Trades and daily results per market and block."""
    out = {}
    for s in SIX:
        for b in BLOCKS:
            r = next(x for x in read(f"results/{tag}_{b}_{s}.json") if x["config"] == config)
            out[s, b] = pd.read_csv(f"results/{tag}_{b}_{s}_{r['id'].split('|')[1]}.csv"), series(r["daily"]), r
    return out


@lru_cache
def day_ends():
    return day_table("EURUSD.Z").closed_at.to_numpy("int64")


def hold(opened, closed):
    """True on the days at whose last close a position opened and closed at these moments is held."""
    return (day_ends() > opened) & (day_ends() <= closed)


def ny16(day):
    return int(pd.Timestamp(day).replace(hour=16).tz_localize("America/New_York").timestamp())


def trend_rule(tag, config):
    files, free = trend_files(tag, config), read(f"results/m5_rerun_{tag}.json")
    net = pd.DataFrame({s: both([files[s, b][1] for b in BLOCKS]) for s in SIX}).sort_index()
    gross = pd.DataFrame({s: both([series(free[f"{config}|{s}|{b}"]) for b in BLOCKS]) for s in SIX}).sort_index()
    n = net.notna().sum(axis=1)
    expo, events = pd.DataFrame(0.0, index=calendar(), columns=SIX), []
    for s in SIX:
        i, d = INSTRUMENTS[s], day_table(s).set_index("day").close.reindex(calendar()).ffill()
        for b in BLOCKS:
            t = files[s, b][0]
            equity = 1e5 + np.concatenate([[0.0], t.net.cumsum().to_numpy()[:-1]]) if len(t) else []
            for x, e in zip(t.itertuples(), equity):
                m = hold(x.opened_at, x.closed_at)
                expo.loc[m, s] += x.direction * x.lots * i.contract * (d[m] if i.quote_is_usd else 1.0) / e
                events.append(dict(event=f"{s}|{x.opened_at}", market=s, side=x.direction, decided_at=x.decided_at, opened_at=x.opened_at, closed_at=x.closed_at, days=x.days, unit="R",
                                   net=x.r, gross=x.gross / x.risk_usd, spread=x.spread_cost / x.risk_usd, swap=x.swap / x.risk_usd, mfe=x.mfe_r, mae=x.mae_r, exit=x.exit_reason))
    share = n.reindex(calendar()).ffill()
    return net.mean(axis=1), gross.mean(axis=1), expo.div(share, axis=0), events


def pair_excursion(t):
    """Largest open gain and loss of a pair trade on hourly closes of both legs, without costs."""
    a, b = (hourly(s) for s in t["pair"].split("/"))
    x = []
    for (at, o, c), w in ((a, t["wa"]), (b, t["wb"])):
        i, j = np.searchsorted(at, t["opened_at"]), np.searchsorted(at, t["closed_at"])
        x.append(pd.Series(w * (c[i:max(j, i + 1)] / o[i] - 1), at[i:max(j, i + 1)]))
    p = pd.concat(x, axis=1).ffill().fillna(0).sum(axis=1)
    return max(0.0, p.max()), min(0.0, p.min())


@lru_cache(maxsize=None)
def hourly(symbol):
    h, _ = market(symbol)
    r = h.opened_at.to_numpy("int64"), h.open.to_numpy(np.float64), h.close.to_numpy(np.float64)
    market.cache_clear()
    return r


def pair_rule(name):
    k, days = PAIRS[name], calendar()
    R = {b: read(f"results/pairs_{b}_{k}.json") for b in BLOCKS}
    book = {c: both([pd.DataFrame({n: series(v) for n, v in R[b]["daily"][c].items()}).sort_index().mean(axis=1) for b in BLOCKS]) for c in ("net", "free")}
    symbols = sorted({s for b in BLOCKS for t in R[b]["trades"]["net"] for s in t["pair"].split("/")})
    expo, events = pd.DataFrame(0.0, index=days, columns=symbols), []
    for b in BLOCKS:
        alive = pd.DataFrame({n: series(v) for n, v in R[b]["daily"]["net"].items()}).sort_index().notna().sum(axis=1).reindex(days).ffill()
        capital = alive * (5 if name.startswith("B6") else 1)      # B6: five pairs per monthly book
        for t in R[b]["trades"]["net"]:
            m = hold(t["opened_at"], t["closed_at"])
            for s, w in zip(t["pair"].split("/"), (t["wa"], t["wb"])):
                expo.loc[m, s] += w / capital[m]
            up, down = pair_excursion(t)
            events.append(dict(event=f"{t.get('book', '')}|{t['pair']}|{t['opened_at']}", market=t["pair"], side=t["side"], decided_at=t["decided_at"], opened_at=t["opened_at"], closed_at=t["closed_at"], days=(t["closed_at"] - t["opened_at"]) / 86400,
                               unit="capital of the pair", net=t["net"], gross=t["gross"], spread=t["spread_cost"], swap=t["swap"], mfe=up, mae=down, exit=t["exit"]))
    return book["net"], book["free"], expo, events


def ranking_rule(name):
    old = C10.get(name) or A3[name]
    R = {b: read(f"results/ranking_{b}.json")[old] for b in BLOCKS}
    net, gross = (both([series(R[b]["daily"][c]) for b in BLOCKS]) for c in ("net", "free"))
    held = pd.concat([pd.DataFrame(R[b]["held"]).T for b in BLOCKS]).fillna(0.0)
    held.index = pd.DatetimeIndex(held.index)
    expo = held.reindex(calendar()).shift(1).ffill().fillna(0.0)        # decided at one close, filled the next morning
    expo = expo * [-1.0 if c.startswith("USD") and c.endswith(".Z") else 1.0 for c in expo]      # weights own the foreign currency; the table is in the direction of the symbol
    events, at = [], held.index
    for i, d in enumerate(at):
        w = held.iloc[i]
        end = at[i + 1] if i + 1 < len(at) else net.index[-1]
        x, g = (y[(y.index > d) & (y.index <= end)] for y in (net, gross))
        if not (w != 0).any() or x.empty:
            continue
        path = g.cumsum()
        events.append(dict(event=str(d.date()), market="basket", side=0, decided_at=int(d.timestamp()) + 22 * 3600, opened_at=int(x.index[0].timestamp()), closed_at=int(end.timestamp()) + 22 * 3600, days=len(x) * 7 / 5,
                           unit="capital", net=x.sum(), gross=g.sum(), spread=np.nan, swap=np.nan, mfe=max(0.0, path.max()), mae=min(0.0, path.min()), exit="rebalancing"))
    return net, gross, expo, events


def jump_rule(name):
    R, days = {b: read(f"results/jump_{b}.json") for b in BLOCKS}, calendar()
    use = JUMP[name]
    net, gross = (both([pd.concat([series(R[b][s]["daily"][c]) for s in use], axis=1, sort=True).mean(axis=1) for b in BLOCKS]) for c in ("net", "gross"))
    cases = pd.concat([pd.DataFrame(R[b][s]["cases"]).assign(symbol=s) for b in BLOCKS for s in use])
    cases["day"] = pd.DatetimeIndex(cases.day)
    expo, events = pd.DataFrame(0.0, index=days, columns=list(use)), []
    labels = {s: pd.DatetimeIndex(sorted({d for b in BLOCKS for d in R[b][s]["daily"]["net"]})) for s in use}
    alive = both([pd.concat([series(R[b][s]["daily"]["net"]) for s in use], axis=1, sort=True).notna().sum(axis=1) for b in BLOCKS]).reindex(days).ffill().bfill()
    for c in cases.itertuples():
        d = days[min(days.searchsorted(c.day), len(days) - 1)]
        expo.loc[d, c.symbol] = c.side / alive[d]
        at, o, cl = hourly(c.symbol)
        k = labels[c.symbol].searchsorted(c.day)
        before = labels[c.symbol][k - 1] if k else c.day - pd.offsets.BDay(1)      # the first day of the series has no label before it
        i, j = np.searchsorted(at, ny16(before)), np.searchsorted(at, ny16(c.day))
        p = c.side * (cl[i:max(j, i + 1)] / o[i] - 1)
        assert abs(p[-1] - c.gross) < 1e-6, (c.symbol, c.day, p[-1], c.gross)
        events.append(dict(event=str(c.day.date()), market=c.symbol, side=c.side, decided_at=ny16(before), opened_at=int(at[i]), closed_at=ny16(c.day), days=(ny16(c.day) - int(at[i])) / 86400,
                           unit="capital of the index", net=c.net, gross=c.gross, spread=c.spread, swap=c.swap, mfe=max(0.0, p.max()), mae=min(0.0, p.min()), exit="next close"))
    return net, gross, expo, events


def rule(name):
    kind = trend_rule if name in A1 | A2 else ranking_rule if name in A3 | C10 else jump_rule if name in JUMP else pair_rule
    return kind(*(("a1", A1[name]) if name in A1 else ("a2", A2[name]) if name in A2 else (name,)))


def loaded():
    """net, gross (days x implementations), events, exposure (day, implementation, market)."""
    x = pd.read_csv("results/m5_returns.csv", index_col=[0, 1], parse_dates=[1])
    return x.loc["net"], x.loc["gross"], pd.read_csv("results/m5_events.csv", low_memory=False), pd.read_parquet(CACHE / "m5_exposure.parquet")


def config_hash(name):
    return f"{zlib.crc32(name.encode()):08x}"


def main():
    net, gross, events, expo = {}, {}, [], []
    for s in {m for m in (*SIX, *NEW)}:
        day_table(s)            # written once, before the workers start
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 3) as pool:
        ready = dict(zip(IMPLEMENTATIONS, pool.map(rule, IMPLEMENTATIONS)))
    for n, (a, b, e, ev) in ready.items():
        net[n], gross[n] = to_calendar(a), to_calendar(b)
        e = e[e.index >= net[n].index[0]].stack()
        expo.append(e[e != 0].rename("weight").rename_axis(["day", "market"]).reset_index().assign(implementation=n))
        events += [{"implementation": n, **q} for q in ev]
        print(n, net[n].index[0].date(), len(ev), flush=True)
    x = pd.concat({"net": pd.DataFrame(net), "gross": pd.DataFrame(gross)}, names=["kind", "day"])
    x[list(IMPLEMENTATIONS)].round(9).to_csv("results/m5_returns.csv", lineterminator="\n")
    pd.DataFrame(events).to_csv("results/m5_events.csv", index=False, float_format="%.7g", lineterminator="\n")
    pd.concat(expo).to_parquet(CACHE / "m5_exposure.parquet")


if __name__ == "__main__":
    main()
