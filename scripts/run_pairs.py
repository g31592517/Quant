"""B5, B7 and B6 on the fixed list of 17 pairs. Usage: run_pairs.py seen|holdout <config number ...>

Writes results/pairs_<block>_<number>.json. Results are shares of the capital given to one pair.
"""
import json
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

from hqte.backtest.pairs import from_spec, pair_table, simulate
from hqte.costs.model import INSTRUMENTS
from hqte.data.bars import quality, to_utc
from hqte.data.load import RAW, clock
from hqte.experiments import commit, log
from hqte.strategies.pairs import B5, B5_ALL, B6, B7, B7_ALL, B7_SLOW, B7_SLOW_ALL, FORMATION, ssd, window

GROUPS = (("USA100", "USA500", "USA30", "USA2000"), ("GER40", "FRA40", "UK100"), ("EURUSD.Z", "GBPUSD.Z", "AUDUSD.Z", "NZDUSD.Z"), ("XAUUSD", "XAGUSD"), ("UKOIL.S", "USOIL.S"))
PAIRS = tuple(p for g in GROUPS for p in combinations(g, 2))
REGISTERED = (("USA100", "USA500"), ("USA100", "USA30"), ("EURUSD.Z", "GBPUSD.Z"))   # named in Phase 1
CONFIGS = (B5, B5_ALL, B7, B7_SLOW, B7_ALL, B7_SLOW_ALL, *B6)
NOMINATED = 5
COSTS = {"net": (1.0, 1.0), "free": (0.0, 0.0), "spread x1.5": (1.5, 1.0), "spread x2": (2.0, 1.0), "no swap": (1.0, 0.0)}
YEAR = pd.Timestamp("2026-01-01")


@lru_cache
def manifests():
    out = {}
    for f in ("manifest.json", "manifest_pairs.json", "manifest_fx.json"):
        if (RAW / f).exists():
            out |= json.loads((RAW / f).read_text(encoding="utf-8"))["symbols"]
    return out


@lru_cache
def market(s):
    raw, spec = pd.read_parquet(RAW / f"{s}_H1.parquet"), manifests()[s]["spec"]
    q = quality(raw, spec["point"])
    if not q["ok"]:
        raise ValueError(f"{s} rejected: {q['fatal']}")
    if s in INSTRUMENTS:
        i = INSTRUMENTS[s]
        m = from_spec(s, spec, i.floor_spread_pts, i.ref_price, i.first_hour)
    else:       # the larger of the spread at the export and the median of the bars of 2026
        recent = raw.spread[raw.time >= YEAR.timestamp()].median()
        m = from_spec(s, spec, max(spec["spread"], recent), first_hour=0 if s.endswith(".Z") else 1)
    return to_utc(raw, clock()), m


@lru_cache(maxsize=None)
def table(a, b):
    (ha, ma), (hb, mb) = market(a), market(b)
    return pair_table(ha, hb, ma, mb), ma, mb


def windows(days: pd.DatetimeIndex, months: int, every: int):
    """Start and end positions of trading windows. Blocks start in January; `every` months a new one begins."""
    first = days[0].to_period("M").asfreq("Y").asfreq("M", "start")
    for k in range(0, 12 * 40, every):
        a = first + k
        i, j = days.searchsorted(a.start_time), days.searchsorted((a + months).start_time)
        if i >= len(days):
            return
        if i >= FORMATION and j > i:
            yield i, j


def play(pair, cfg, i, j, costs=COSTS, cut=None):
    """One pair in one window. `cut`: number of rows that may be used at all. None if the pair is not traded."""
    t, ma, mb = table(*pair)
    j = min(j, cut) if cut else j
    s = window(t.a.to_numpy()[i - FORMATION:j], t.b.to_numpy()[i - FORMATION:j], FORMATION, cfg)
    if s is None:
        return None
    w = t.iloc[i:j].reset_index(drop=True)
    out = {}
    for name, (sx, wx) in costs.items():
        r, tr = simulate(w, s, ma, mb, cfg.stop, cfg.max_days, sx, wx)
        out[name] = (pd.Series(r, index=pd.DatetimeIndex(w.day)), tr)
    return out, s.attrs


def run(cfg, block, pairs=PAIRS):
    """Daily results per cost set and pair (untraded = 0, no history = missing), and all trades."""
    daily, trades, info = {c: {} for c in COSTS}, {c: [] for c in COSTS}, []
    if cfg.months == 4:
        for p in pairs:
            t = table(*p)[0]
            days = pd.DatetimeIndex(t.day)
            cut = len(days) if block == "holdout" else days.searchsorted(YEAR)
            parts = {c: [] for c in COSTS}
            for i, j in windows(days, 4, 4):
                if (days[i] >= YEAR) != (block == "holdout") or i >= cut:
                    continue
                x = play(p, cfg, i, j, cut=cut)
                info.append({"pair": "/".join(p), "start": str(days[i].date()), "traded": x is not None, **(x[1] if x else {})})
                for c in COSTS:
                    parts[c].append(x[0][c][0] if x else pd.Series(0.0, index=days[i:min(j, cut)]))
                    trades[c] += [{"pair": "/".join(p), **q} for q in (x[0][c][1] if x else [])]
            for c in COSTS:
                if parts[c]:
                    daily[c]["/".join(p)] = pd.concat(parts[c])
        return {c: pd.DataFrame(v).sort_index() for c, v in daily.items()}, trades, info
    # B6: a new portfolio of the five closest pairs every month, held six months; the mean of the portfolios alive
    months = {}
    for p in pairs:
        t = table(*p)[0]
        days = pd.DatetimeIndex(t.day)
        cut = len(days) if block == "holdout" else days.searchsorted(YEAR)
        for i, j in windows(days, 6, 1):
            if (days[i] >= YEAR) == (block == "holdout") and i < cut:
                months.setdefault(days[i].to_period("M"), []).append((ssd(t.a.to_numpy()[i - FORMATION:i], t.b.to_numpy()[i - FORMATION:i]), p, i, j, cut))
    ready = {}
    if cfg.method == "copula":      # slow fits, the nominated pairs are known beforehand: three processes
        jobs = [(p, cfg, i, j, COSTS, cut) for cand in months.values() if len(cand) >= NOMINATED for _, p, i, j, cut in sorted(cand)[:NOMINATED]]
        with ProcessPoolExecutor(3) as pool:
            ready = {(q[0], q[2]): x for q, x in zip(jobs, pool.map(play, *zip(*jobs), chunksize=4))}
    books = {c: {} for c in COSTS}
    for m, cand in sorted(months.items()):
        if len(cand) < NOMINATED:
            continue
        got = 0
        parts = {c: [] for c in COSTS}
        for _, p, i, j, cut in sorted(cand):
            if got == NOMINATED:
                break
            x = ready[p, i] if ready else play(p, cfg, i, j, cut=cut)
            if x is None:
                continue
            got += 1
            info.append({"pair": "/".join(p), "start": str(m), "traded": True, **x[1]})
            for c in COSTS:
                parts[c].append(x[0][c][0])
                trades[c] += [{"pair": "/".join(p), "book": str(m), **q} for q in x[0][c][1]]
        days = pd.DatetimeIndex(table(*sorted(cand)[0][1])[0].day)
        i, j, cut = sorted(cand)[0][2:]
        for c in COSTS:
            s = pd.concat(parts[c], axis=1, sort=True).fillna(0).sum(axis=1) / NOMINATED if parts[c] else pd.Series(0.0, index=days[i:min(j, cut)])
            books[c][str(m)] = s
    return {c: pd.DataFrame(v).sort_index() for c, v in books.items()}, trades, info


def main(block, numbers):
    code = commit()
    for k in map(int, numbers):
        cfg = CONFIGS[k]
        key = dict(id=f"{cfg.name}|{zlib.crc32(repr(cfg).encode()):08x}|{block}", strategy=cfg.name, block=block, code=code)
        log([{**key, "status": "started"}])
        daily, trades, info = run(cfg, block)
        res = {**key, "daily": {c: {n: {str(d.date()): round(v, 8) for d, v in x[n].dropna().items()} for n in x} for c, x in daily.items()}, "trades": trades, "windows": info}
        Path(f"results/pairs_{block}_{k}.json").write_text(json.dumps(res, default=float), encoding="utf-8", newline="\n")
        log([{**key, "status": "done", "trades": len(trades["net"]), "mean_daily": float(daily["net"].mean(axis=1).mean()) if len(daily["net"]) else None}])
        print(cfg.name, "done", len(trades["net"]), "trades", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
