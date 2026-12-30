#!/usr/bin/env python3
"""Forward record of the volatility-jump rule (docs/FORWARD_PROTOCOL.md). Places no orders; reads exported bars and writes CSV rows.

Usage: recorder.py <export folder> <record folder>. Standard library only. Exit 0: up to date, 2: prices of the last day still missing.
Times inside are New York + 7 hours, so that a day runs from 23:00 to 23:00. The broker's server usually shows the same time, but not
always (from 25 to 31 October 2026 it was one hour behind), so its distance to UTC is measured every week, as in the tests.
"""
import csv
import json
import math
import sys
from bisect import bisect_left, bisect_right
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

NY, HOUR, DAY = ZoneInfo("America/New_York"), 3600, 86400
WEEK, FX = 7 * DAY, "EURUSD.Z"
START = datetime(2027, 1, 1, tzinfo=timezone.utc).timestamp()
MASK = (23, 0, 1)                                   # 16, 17, 18 h New York
MAIN = ("USA500", "USA30", "GER40", "FRA40", "UK100")
BARS = ("time", "open", "high", "low", "close", "spread")
FILES = {
    "days": ("recorded_at", "symbol", "day", "variance_ratio", "limit", "jump", "side", "decided_at", "counted", "late"),
    "results": ("recorded_at", "symbol", "signal_day", "day", "side", "opened_at", "open", "closed_at", "close", "gross", "spread", "swap", "net", "counted"),
    "quotes": ("recorded_at", "symbol", "bid", "ask", "swap_long", "swap_short", "triple_weekday"),
    "changes": ("recorded_at", "symbol", "time", "first_seen", "now"),
}


def utc(t):
    """New York + 7 h -> UTC, in seconds."""
    return datetime.fromtimestamp(t - 7 * HOUR, timezone.utc).replace(tzinfo=NY).timestamp()


def ny7(u):
    """UTC -> New York + 7 h, in seconds."""
    return u + datetime.fromtimestamp(u, NY).utcoffset().total_seconds() + 7 * HOUR


def week_of(server):
    return (server - 2 * DAY) // WEEK * WEEK + 2 * DAY        # Saturday 00:00; 3 January 1970 was a Saturday


def offsets(fx_times):
    """Server time minus UTC per week in hours, from the opening of the foreign exchange week (Sunday 17:00 New York).

    Second value: weeks whose opening does not give 2 or 3 hours; they take the last measured value."""
    first = {}
    for t in fx_times:
        first.setdefault(week_of(t), t)
    out, unclear, last = {}, [], None
    for w, t in first.items():
        d = datetime.fromtimestamp(w + DAY, timezone.utc)
        off = (t - datetime(d.year, d.month, d.day, 17, tzinfo=NY).timestamp()) / HOUR
        if off in (2, 3):
            last = off
        else:
            unclear.append(w)
        out[w] = last
    known = next((v for v in out.values() if v), None)
    return {w: v or known for w, v in out.items()}, unclear


def convert(bars, clock):
    """Raw bars (server time first) -> bars with New York + 7 h first and the server time last."""
    weeks, out, w, off = sorted(clock), [], None, None
    for b in bars:
        if week_of(b[0]) != w:
            w = week_of(b[0])
            off = clock[weeks[max(0, bisect_right(weeks, w) - 1)]]
            shift = ny7(b[0] - off * HOUR) - b[0]              # constant inside a week: clocks change at weekends
        out.append((int(b[0] + shift), *b[1:], b[0]))
    return out


def iso(t):
    return datetime.fromtimestamp(utc(t), timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def date(day):
    return datetime.fromtimestamp(day * DAY, timezone.utc).strftime("%Y-%m-%d")


def quantile(values, q):
    v = sorted(values)
    x = (len(v) - 1) * q
    lo = int(x)
    return v[lo] + (x - lo) * (v[min(lo + 1, len(v) - 1)] - v[lo])


def signals(bars, min_hours):
    """One dict per complete day. `bars`: rows of `convert`, sorted by time."""
    groups, before = {}, None
    for t, _, _, _, c, *_ in bars:
        hour = t // HOUR % 24
        r = math.log(c) - math.log(before[1]) if before and t - before[0] == HOUR and hour not in MASK else 0.0
        before = (t, c)
        if hour in MASK:
            continue
        g = groups.setdefault((t + HOUR) // DAY, {"rv": 0.0, "hours": 0})
        g["rv"] += r * r
        g["hours"] += 1
        g["at"], g["close"] = t + HOUR, c
    D = [{"day": d, **g} for d, g in sorted(groups.items()) if g["hours"] >= min_hours]
    end = bars[-1][0] + HOUR if bars else 0
    while D and end < D[-1]["day"] * DAY + 23 * HOUR:      # not yet at 16:00 New York and no later bar
        D.pop()
    for i, d in enumerate(D):
        d["ratio"] = d["rv"] / (math.fsum(x["rv"] for x in D[i - 22:i]) / 22) if i >= 22 else None
        past = [x["ratio"] for x in D[max(0, i - 250):i] if x["ratio"] is not None]
        d["limit"] = quantile(past, 0.9) if len(past) >= 120 else None
        d["jump"] = d["limit"] is not None and d["ratio"] > d["limit"]
        d["side"] = (d["close"] < D[i - 1]["close"]) - (d["close"] > D[i - 1]["close"]) if i else 0
    return D


def nights(first, last, triple):
    """Swap nights between two server days: Saturday and Sunday none, the triple weekday three (Monday = 0)."""
    w = [(d + 3) % 7 for d in range(first, last)]
    return sum(0 if x >= 5 else 3 if x == triple else 1 for x in w)


def result(bars, times, d, following, cost):
    """The trade of signal day `d`, closed at the end of the day `following`. None if it could not be opened."""
    i, j = bisect_left(times, d["at"]), bisect_left(times, following["at"] - HOUR)
    if not d["side"] or i >= len(bars) or j <= i or times[i] - d["at"] > 5 * DAY:
        return None
    a, b, s = bars[i], bars[j], d["side"]
    bar, px = (a, a[1]) if s > 0 else (b, b[4])
    spread = max(bar[5], cost["floor_spread_pts"] * px / cost["ref_price"]) * cost["point"] / px
    swap = cost["swap_long" if s > 0 else "swap_short"] * nights(a[6] // DAY, b[6] // DAY, cost["triple_weekday"]) + 0.0
    gross = s * (b[4] / a[1] - 1)
    return {"side": s, "opened_at": iso(a[0]), "open": a[1], "closed_at": iso(b[0] + HOUR), "close": b[4], "gross": gross, "spread": -spread, "swap": swap, "net": gross - spread + swap}


# --- files ---------------------------------------------------------------------------------------------------------

def read(path):
    if not path.exists():
        return []
    with open(path, encoding="ascii") as f:
        return list(csv.DictReader(f))


def append(path, fields, rows):
    new = not path.exists()
    with open(path, "a", encoding="ascii", newline="\n") as f:
        w = csv.DictWriter(f, fields, extrasaction="ignore", lineterminator="\n")
        if new:
            w.writeheader()
        w.writerows({k: f"{v:.10g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)


def load_bars(path):
    if not path.exists():
        return []
    with open(path, encoding="ascii") as f:
        header = f.readline().strip().split(",")
        where = [header.index(k) for k in BARS]
        rows = (line.split(",") for line in f)
        return [(int(r[where[0]]), *[float(r[k]) for k in where[1:]]) for r in rows]


def specs(folder):
    lines = (folder / "manifest.txt").read_text(encoding="ascii").splitlines()
    if not lines or not lines[-1].startswith("DONE"):
        raise SystemExit("export incomplete: no DONE line")
    out = {}
    for line in lines[:-1]:
        name, *kv = line.split(";")
        out[name] = dict(x.split("=", 1) for x in kv)
    return out


def rates(spec, price):
    """Swap per night as a share of the position's value, at the price of the moment (last close if there is no quote)."""
    mode, bid = int(spec["swap_mode"]), float(spec["bid"]) or price
    if mode not in (1, 3) or bid <= 0:
        raise SystemExit(f"swap mode {mode} not handled")
    unit = float(spec["point"]) / bid if mode == 1 else 1 / (float(spec["contract"]) * bid)
    return {"swap_long": float(spec["swap_long"]) * unit, "swap_short": float(spec["swap_short"]) * unit, "triple_weekday": int(spec["swap_triple_day"]) - 1}


def merge(folder, symbol, incoming, stamp):
    """Stored bars stay as first seen; missing ones are added, differing ones are noted once per new value."""
    path = folder / "bars" / f"{symbol}.csv"
    stored = {b[0]: b for b in load_bars(path)}
    new = [b for b in incoming if b[0] not in stored]
    noted = {(r["symbol"], r["time"], r["now"]) for r in read(folder / "changes.csv")}
    text = lambda b: " ".join(f"{x:.10g}" for x in b[1:])
    differ = [{"recorded_at": stamp, "symbol": symbol, "time": b[0], "first_seen": text(stored[b[0]]), "now": text(b)} for b in incoming if b[0] in stored and stored[b[0]] != b]
    append(folder / "changes.csv", FILES["changes"], [r for r in differ if (symbol, str(r["time"]), r["now"]) not in noted])
    append(path, BARS, [dict(zip(BARS, b)) for b in new])
    return sorted([*stored.values(), *new])


def run(export, folder, now=None):
    now = now or datetime.now(timezone.utc).timestamp()
    stamp = datetime.fromtimestamp(now, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    (folder / "bars").mkdir(parents=True, exist_ok=True)
    settings, spec, pending, notes = json.loads((folder / "settings.json").read_text(encoding="ascii")), specs(export), [], []
    raw = {s: load_bars(export / f"{s}_H1.csv") for s in (*settings, FX) if "error" not in spec.get(s, {"error": 1})}
    if FX not in raw:
        raise SystemExit(f"{FX} missing: the server clock cannot be measured")
    clock, unclear = offsets([b[0] for b in merge(folder, FX, raw[FX], stamp)])
    if week_of(raw[FX][-1][0]) in unclear:
        notes.append("the clock of this week could not be measured (holiday?); the last known one is used")
    quotes = [{"recorded_at": stamp, "symbol": s, "bid": spec[s]["bid"], "ask": spec[s]["ask"], **rates(spec[s], raw[s][-1][4])} for s in settings if s in raw]
    append(folder / "quotes.csv", FILES["quotes"], quotes)
    quotes = read(folder / "quotes.csv")
    today = int(ny7(now) + HOUR) // DAY - 1                    # the last day that has ended
    for s, c in settings.items():
        if s not in raw:
            notes.append(f"{s}: no prices in this export")
            pending.append(s)
            continue
        incoming = [b[6:] + b[1:6] for b in convert(raw[s], clock) if b[0] + HOUR <= ny7(now) + 60]
        if len(incoming) < len(raw[s]):
            notes.append(f"{s}: bars from the future; the clocks do not agree")
        bars = convert(merge(folder, s, incoming, stamp), clock)
        times, D = [b[0] for b in bars], signals(bars, c["min_hours"])
        if (today + 3) % 7 < 5 and (not times or times[-1] + HOUR < today * DAY + 23 * HOUR):
            pending.append(s)
        known = {r["day"]: r for r in read(folder / "days.csv") if r["symbol"] == s}
        done = {r["signal_day"] for r in read(folder / "results.csv") if r["symbol"] == s}
        rows, closed = [], []
        for i, d in enumerate(D):
            name = date(d["day"])
            if d["limit"] is None or (name < min(known) if known else i < len(D) - 6):    # the record begins with the last days before its first run
                continue
            old = known.get(name)
            if old is None and known and name < max(known):
                notes.append(f"{s} {name}: this day appeared later and is noted late")
            if old is None:
                i0 = bisect_left(times, d["at"])
                entry = utc(times[i0]) if i0 < len(times) else utc(d["at"])
                old = {"recorded_at": stamp, "symbol": s, "day": name, "variance_ratio": d["ratio"], "limit": d["limit"], "jump": int(d["jump"]), "side": d["side"] if d["jump"] else 0,
                       "decided_at": iso(d["at"]), "counted": "yes" if utc(d["at"]) >= START else "practice", "late": int(now > entry + HOUR)}
                rows.append(old)
            elif int(old["jump"]) != int(d["jump"]) or int(old["side"]) != (d["side"] if d["jump"] else 0):
                notes.append(f"{s} {name}: noted as jump={old['jump']} side={old['side']}, now jump={int(d['jump'])} side={d['side']}")
            if int(old["jump"]) and int(old["side"]) and name not in done and i + 1 < len(D):
                q = [r for r in quotes if r["symbol"] == s]
                at = next((r for r in q if r["recorded_at"] >= old["recorded_at"]), q[-1])   # rate noted together with the signal
                cost = {**c, "swap_long": float(at["swap_long"]), "swap_short": float(at["swap_short"]), "triple_weekday": int(at["triple_weekday"])}
                x = result(bars, times, {**d, "side": int(old["side"])}, D[i + 1], cost)
                if not x:
                    notes.append(f"{s} {name}: the trade could not be opened within five days and is left out, as in the tests")
                else:
                    closed.append({"recorded_at": stamp, "symbol": s, "signal_day": name, "day": date(D[i + 1]["day"]), "counted": old["counted"], **x})
        append(folder / "days.csv", FILES["days"], rows)
        append(folder / "results.csv", FILES["results"], closed)
    status(folder, stamp, date(today), pending, notes)
    return pending


def status(folder, stamp, today, pending, notes):
    days, res = read(folder / "days.csv"), read(folder / "results.csv")
    changes = len(read(folder / "changes.csv"))
    out = [f"# Forward record, {stamp}", "", f"Last finished day: {today}. Prices still missing for: {', '.join(pending) or 'none'}. Bars changed by the broker afterwards: {changes}.", ""]
    finished = {(r["symbol"], r["signal_day"]) for r in res}
    last = {}
    for r in days:
        last[r["symbol"]] = max(last.get(r["symbol"], ""), r["day"])
    waiting = [r for r in days if r["jump"] == "1" and r["side"] != "0" and (r["symbol"], r["day"]) not in finished]
    out += ["## Waiting for their result", ""] + ([f"- {r['symbol']}: {'buy' if r['side'] == '1' else 'sell'} after {r['day']} ({r['counted']})" for r in waiting] or ["None."]) + [""]
    for kind, title in (("yes", "Counted (from 1 January 2027)"), ("practice", "Practice, never counted")):
        out += [f"## {title}", "", "| Market | Days noted | Signals | Late | Results | Won | Sum after costs |", "|---|---|---|---|---|---|---|"]
        for s, names in [*((m, (m,)) for m in MAIN), ("**Five together, 1/5 each**", MAIN), ("USA100 (kept apart)", ("USA100",))]:
            d = [r for r in days if r["symbol"] in names and r["counted"] == kind]
            x = [float(r["net"]) for r in res if r["symbol"] in names and r["counted"] == kind]
            sig = [r for r in d if r["jump"] == "1"]
            out.append(f"| {s} | {len(d)} | {len(sig)} | {sum(r['late'] == '1' for r in sig)} | {len(x)} | {sum(v > 0 for v in x)} | {sum(x) / len(names):+.2%} |")
        out.append("")
    out += ["No decision follows from these numbers before the looks of 31 December 2027 and 2028.", ""] + (["## Notes", ""] + [f"- {n}" for n in notes] + [""] if notes else [])
    (folder / "STATUS.md").write_text("\n".join(out), encoding="ascii")


if __name__ == "__main__":
    missing = run(Path(sys.argv[1]), Path(sys.argv[2]))
    print("record written; still missing:", ", ".join(missing) or "none")
    sys.exit(2 if missing else 0)
