"""The recorder on the server against the original code of the test. Usage: record_check.py settings | history | record <folder>

history: both rules on all stored bars from 2018 must give the same cases. record: the rows of a fetched record, recalculated from its bars."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

import scripts.run_jump as original
from hqte.backtest.pairs import PairMarket
from hqte.data.bars import clock_offsets, to_utc
from hqte.data.load import clock
from scripts.run_pairs import market
from server.record import recorder

SYMBOLS = ("USA100", *original.NEW)


def settings():
    """Frozen cost settings of the test, written once for the server."""
    out = {}
    for s in SYMBOLS:
        m = market(s)[1]
        out[s] = {"point": m.point, "floor_spread_pts": float(m.floor_spread_pts), "ref_price": m.ref_price, "min_hours": original.MIN_HOURS.get(s, 15)}
    return out


def rows(h):
    raw = list(zip(h.server_time.astype(int).tolist(), *(h[k].astype(float).tolist() for k in recorder.BARS[1:])))
    return recorder.convert(raw, recorder.offsets(clock().opened.tolist())[0])


def by_recorder(bars, cost, lo=None, hi=None):
    D, times, out = recorder.signals(bars, cost["min_hours"]), [b[0] for b in bars], []
    for d, e in zip(D, D[1:]):
        if d["jump"] and (lo is None or recorder.utc(d["at"]) >= lo) and (hi is None or recorder.utc(e["at"]) <= hi):
            x = recorder.result(bars, times, d, e, cost)
            if x:
                out.append({"day": recorder.date(e["day"]), **x})
    return pd.DataFrame(out)


def same(a, b, tol=1e-12):
    b = b.assign(day=b.day.astype(str).str[:10], spread=b.spread)
    return len(a) == len(b) and (a.day.to_numpy() == b.day.to_numpy()).all() and all((a[k] - b[k].to_numpy()).abs().max() < tol for k in ("side", "gross", "spread", "swap", "net"))


def history(s):
    h, m = market(s)
    cost, end, out = settings()[s] | {"swap_long": m.swap_long, "swap_short": m.swap_short, "triple_weekday": m.triple_weekday}, original.YEAR.timestamp(), []
    for block, part in (("seen", {"hi": end}), ("holdout", {"lo": end})):
        a, b = by_recorder(rows(h), cost, **part), original.cases(s, block)[0]
        saved = pd.DataFrame(json.load(open(f"results/jump_{block}.json", encoding="utf-8"))[s]["cases"])
        out.append(f"{block} {len(a)} cases, " + ("identical" if same(a, b) and same(a, saved.assign(day=saved.day.str[:10])) else "DIFFERENT"))
    return f"{s}: " + "; ".join(out)


def record(folder):
    """Signals and results of the record, recalculated by the original code from the stored bars."""
    f, bad = Path(folder), 0
    read = lambda n: pd.read_csv(f / f"{n}.csv")
    days, res, quotes, conf = read("days"), read("results"), read("quotes"), json.loads((f / "settings.json").read_text())
    for s, c in conf.items():
        h = to_utc(read(f"bars/{s}").sort_values("time"), clock_offsets(read("bars/EURUSD.Z").time.sort_values().to_numpy()))
        q = quotes[quotes.symbol == s]
        got = res[res.symbol == s].merge(days[days.symbol == s][["day", "recorded_at"]].rename(columns={"day": "signal_day", "recorded_at": "noted"}), on="signal_day")
        for side_rates, x in got.groupby("noted"):
            r = q[q.recorded_at >= side_rates].iloc[0]
            m = PairMarket(s, c["point"], c["floor_spread_pts"], c["ref_price"], r.swap_long, r.swap_short, int(r.triple_weekday), 1)
            original.market = lambda _: (h, m)
            y = original.cases(s, "holdout")[0]
            y = y[y.day.astype(str).str[:10].isin(x.day)]
            ok = same(x.reset_index(drop=True), y.reset_index(drop=True), 1e-8)
            bad += not ok
            print(s, "noted", side_rates, len(x), "results", "identical" if ok else "DIFFERENT")
    last = pd.Timestamp(quotes.recorded_at.max())
    print(f"{len(days)} days, {len(res)} results; last run {last}", "- MORE THAN 4 DAYS AGO" if pd.Timestamp.now("UTC") - last > pd.Timedelta(days=4) else "")
    return bad


if __name__ == "__main__":
    if sys.argv[1] == "history":
        with ProcessPoolExecutor(3) as pool:
            lines = list(pool.map(history, SYMBOLS))
        print("\n".join(lines))
        sys.exit(any("DIFFERENT" in x for x in lines))
    if sys.argv[1] == "settings":
        Path("server/record/settings.json").write_text(json.dumps(settings(), indent=1), encoding="ascii", newline="\n")
        sys.exit()
    sys.exit(record(sys.argv[2]) > 0)
