"""Risk profiles: one whole account again with separately written code (no hqte.risk). Usage: rp_recheck.py

A2 Donchian 20/10 on gold and on EURUSD, profiles A to D, 50 USD, three account forms, from the raw trade files of the old test and
hourly bars. Compares end equity, number of trades, rejections and the day on which the account was closed.
"""
import json
import tomllib

import numpy as np
import pandas as pd

RULE, HASH = "A2 Donchian 20/10", "28393d005bc3"
DAY = 86400
bad = 0


def offsets():
    from hqte.data.load import clock
    c = clock()
    return [(int(w - h * 3600), int(h * 3600)) for w, h in zip(c.week, c.offset_h)]


def play(symbol, contract, usd_quote, p, start, unit_lots, off):
    """unit_lots: smallest volume and step; 0 = none."""
    h = dict(np.load(f"data/cache/H1_{symbol}.npz"))
    opened, closed, op, cl = h["opened"], h["closed"], h["open"], h["close"]
    k, tr = 0, pd.concat([pd.read_csv(f"results/a2_{b}_{symbol}_{HASH}.csv") for b in ("seen", "holdout")])
    starts = np.array([a for a, _ in off])
    server = lambda t: t + off[int(np.searchsorted(starts, t, side="right")) - 1][1]
    cash = start
    peak = start
    dead = None
    day = week = None
    day0 = week0 = equity = start
    day_bad = week_bad = False
    done = refused = 0

    def look(t, e):
        nonlocal day, week, day0, week0, day_bad, week_bad, peak, dead, equity
        d = server(t) // DAY
        w = (d + 3) // 7
        if d != day:
            day, day0, day_bad = d, equity, False
        if w != week:
            week, week0, week_bad = w, equity, False
        day_bad |= e <= day0 * (1 - p["daily_loss"]) * (1 + 1e-12)
        week_bad |= e <= week0 * (1 - p["weekly_loss"]) * (1 + 1e-12)
        peak = max(peak, e)
        if dead is None and e <= peak * (1 - p["drawdown"]) * (1 + 1e-12):
            dead = t
        equity = e

    for x in tr.itertuples():
        look(x.opened_at, cash)
        budget = equity * p["risk_per_setup"]
        per_lot = x.risk_usd / x.lots
        lots = budget / per_lot
        if unit_lots:
            lots = int(lots / unit_lots + 1e-9) * unit_lots
        if dead is not None or day_bad or week_bad or lots < max(unit_lots, 1e-15):
            refused += 1
            continue
        i = int(np.searchsorted(opened, x.opened_at))
        d, paid, swap = x.direction, -x.spread_cost / x.lots, x.swap / x.lots
        # nights so far, as a share of all nights of the trade
        j = i
        while j < len(closed) and closed[j] <= x.closed_at + (3600 if x.exit_reason == "end" else 0):
            j += 1
        sday = h["server"][i: j + 1] // DAY
        n, count = [], 0
        for a, b in zip(np.concatenate([[sday[0]], sday[:-1]]), sday):
            for q in range(a, b):
                wd = (q + 3) % 7
                count += 0 if wd >= 5 else 3 if wd == 2 else 1
            n.append(count)
        n = n[: j - i]
        total = max(n[-1] if n else 1, 1)
        for m in range(i, j):
            move = d * (cl[m] - op[i]) * contract
            if not usd_quote:
                move /= cl[m]
            look(int(closed[m]), cash + lots * (move + swap * n[m - i] / total - (paid if d > 0 else 0.0)))
        cash += lots * x.net / x.lots
        look(x.closed_at, cash)
        done += 1
    return cash, done, refused, dead


def main():
    global bad
    off = offsets()
    P = tomllib.loads(open("config/risk_profiles.toml", encoding="utf-8").read())["profiles"]
    R = {(r["rule"], r["market"], r["form"], r["profile"], r["start"]): r for r in json.load(open("results/rp_main_trend.json", encoding="utf-8"))}
    for symbol, contract, usd in (("XAUUSD", 100, True), ("EURUSD.Z", 100_000, True), ("USDJPY.Z", 100_000, False)):
        for key, p in P.items():
            for form, unit, start in (("standard", 0.01, 50.0), ("cent", 0.0001, 50.0), ("no volume limits", 0.0, 10.0)):
                c, n, r, dead = play(symbol, contract, usd, p, start, unit, off)
                t = R[RULE, symbol, form, key, start]
                ok = abs(c - t["end"]) < 1e-5 * start and n == t["setups"] and r == t["rejected"] and (dead or 0) == (t["closed_since"] and closed_utc(t["closed_since"], off) or 0)
                bad += not ok
                print(f"{symbol:9s} {key} {form:17s} end {c:.6f} / {t['end']:.6f}  trades {n} / {t['setups']}  refused {r} / {t['rejected']}  closed {dead} {'ok' if ok else 'DIFFERENT'}")
    r = []                                    # target at 1 R for the same rule, all six markets
    for symbol, contract, usd in (("XAUUSD", 100, True), ("USA100", 1, True), ("EURUSD.Z", 100_000, True), ("GBPUSD.Z", 100_000, True), ("USDJPY.Z", 100_000, False), ("USDCAD.Z", 100_000, False)):
        h = dict(np.load(f"data/cache/H1_{symbol}.npz"))
        for x in pd.concat([pd.read_csv(f"results/a2_{b}_{symbol}_{HASH}.csv") for b in ("seen", "holdout")]).itertuples():
            one, res, i = x.risk_usd / x.lots, x.r, int(np.searchsorted(h["opened"], x.opened_at))
            p0, last = h["open"][i], x.closed_at + (3600 if x.exit_reason == "end" else 0)
            worth = lambda p: x.direction * (p - p0) * contract / (1 if usd else p)
            total = nights_between(h["server"], i, i + int(((h["closed"] > x.opened_at) & (h["closed"] <= last)).sum()) - 1, 4 if symbol == "USA100" else 2)
            m = i
            while m < len(h["closed"]) and h["closed"][m] <= last:
                if worth(h["high"][m] if x.direction > 0 else h["low"][m]) >= one:
                    part = nights_between(h["server"], i, m, 4 if symbol == "USA100" else 2) / max(total, 1)
                    res = (max(one, worth(h["open"][m])) + x.swap / x.lots * part + x.spread_cost / x.lots) / one
                    break
                m += 1
            r.append(res)
    t = next(q for q in json.load(open("results/rp_exits_trend.json", encoding="utf-8")) if q["rule"] == RULE and q["exit"] == "target 1 R")
    ok = abs(np.mean(r) - t["mean"]) < 1e-5 and len(r) == t["setups"]
    bad += not ok
    print(f"target 1 R, {len(r)} trades: mean {np.mean(r):+.6f} / {t['mean']:+.6f} {'ok' if ok else 'DIFFERENT'}")
    print("ALL AGREE" if not bad else f"{bad} DIFFERENT")


def nights_between(server, i, j, triple):
    count = 0
    for a, b in zip(server[i:j] // DAY, server[i + 1: j + 1] // DAY):
        for q in range(int(a), int(b)):
            wd = (q + 3) % 7
            count += 0 if wd >= 5 else 3 if wd == triple else 1
    return count


def closed_utc(server_s, off):
    """The project stores server seconds, this check UTC."""
    for a, o in reversed(off):
        if server_s - o >= a:
            return server_s - o
    return server_s


if __name__ == "__main__":
    main()
