"""Attempts to break the result of C10f, description only, no rule is chosen here. Written without the code of run_jump and behaviour."""
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from scripts.run_pairs import market

IDX = ("USA100", "USA500", "USA30", "GER40", "FRA40", "UK100")


def rebuild(s, delay=0, spread_x=1.0):
    h, m = market(s)
    ny = pd.to_datetime(h.opened_at, unit="s", utc=True).dt.tz_convert("America/New_York")
    h = h.assign(hr=ny.dt.hour, d=(ny.dt.tz_localize(None) + pd.Timedelta(hours=8)).dt.normalize(), lr=np.log(h.close).diff())
    h["sq"] = 0.0
    h.loc[(h.opened_at.diff() != 3600) | h.hr.isin([16, 17, 18]), "lr"] = np.nan
    h["sq"] = h.lr**2
    core = h[~h.hr.isin([16, 17, 18])]
    g = core.groupby("d")
    D = pd.DataFrame({"close": g.close.last(), "at": g.closed_at.last(), "rv": g.sq.sum(), "n": g.size()})
    D = D[D.n >= (15 if s.startswith("USA") else 12)]
    ratio = D.rv / D.rv.rolling(22).mean().shift(1)
    limit = pd.Series([np.nan if ratio.iloc[max(0, i - 250): i].notna().sum() < 120 else np.nanquantile(ratio.iloc[max(0, i - 250): i], 0.9) for i in range(len(D))], D.index)
    side, out = -np.sign(np.log(D.close).diff()), []
    o, sp, st, cl = h.open.to_numpy(), h.spread.to_numpy(float), h.server_time.to_numpy("int64"), h.close.to_numpy()
    opened, closed = h.opened_at.to_numpy("int64"), h.closed_at.to_numpy("int64")
    ats, side_, ratio_, limit_ = D["at"].to_numpy("int64"), side.to_numpy(), ratio.to_numpy(), limit.to_numpy()
    for i in range(len(D) - 1):
        a = int(np.searchsorted(opened, ats[i])) + delay
        b = int(np.searchsorted(closed, ats[i + 1]))
        if a > b or not side_[i] or side_[i] != side_[i]:
            continue
        r = side_[i] * (cl[b] / o[a] - 1)
        k = a if side_[i] > 0 else b
        px = o[a] if side_[i] > 0 else cl[b]
        cost = spread_x * max(sp[k], m.floor_spread_pts * px / m.ref_price) * m.point / px
        n = sum((3 if (q + 3) % 7 == m.triple_weekday else 0 if (q + 3) % 7 >= 5 else 1) for q in range(st[a] // 86400, st[b] // 86400))
        out.append((D.index[i + 1], side_[i], r, r - cost + n * (m.swap_long if side_[i] > 0 else m.swap_short), bool(ratio_[i] > limit_[i])))
    return pd.DataFrame(out, columns=["day", "side", "gross", "net", "jump"]).set_index("day")


if __name__ == "__main__":
    new, rng = IDX[1:], np.random.default_rng(1)
    variants = {"base": {}, "one hour later": {"delay": 1}, "three hours later": {"delay": 3}, "spread x3": {"spread_x": 3.0}, "spread x10": {"spread_x": 10.0}}
    with ProcessPoolExecutor(3) as pool:
        jobs = {(n, s): pool.submit(rebuild, s, **kw) for n, kw in variants.items() for s in (IDX if n == "base" else new)}
        full = {k: f.result() for k, f in jobs.items()}
    for block in ("seen", "holdout"):
        J = json.load(open(f"results/jump_{block}.json", encoding="utf-8"))
        cut = lambda x: x[x.index < "2026"] if block == "seen" else x[x.index >= "2026-01-02"]
        base = {s: cut(full["base", s]) for s in IDX}
        print(f"\n== {block}: cases and mean net, independent / project")
        print("  " + "; ".join(f"{s} {base[s].jump.sum()} {base[s].net[base[s].jump].mean():+.3%} / {len(J[s]['cases'])} {pd.DataFrame(J[s]['cases']).net.mean():+.3%}" for s in IDX))
        pool = pd.concat([base[s][base[s].jump].assign(m=s) for s in new])
        day = pool.groupby(level=0).net.sum() / 5
        top = day.sort_values(ascending=False)
        print(f"  {len(pool)} cases on {len(day)} different days; sum {day.sum():+.2%}; without the best 1 / 3 / 5 days {top[1:].sum():+.2%} / {top[3:].sum():+.2%} / {top[5:].sum():+.2%}; without best and worst 3 {top[3:-3].sum():+.2%}")
        print("  best days:", {str(d.date()): f"{v:+.2%}" for d, v in top[:5].items()}, "worst:", {str(d.date()): f"{v:+.2%}" for d, v in top[-3:].items()})
        z = day.to_numpy()
        flips = np.abs((rng.integers(0, 2, (100_000, len(z))) * 2 - 1) @ z)
        print(f"  random signs per day (one-sided): p = {(flips >= abs(z.sum())).mean() / 2:.4f}")
        rnd = np.zeros(20_000)                              # the same number of reversal trades per market, random days
        for m_ in new:
            v, k = base[m_].net.dropna().to_numpy(), int(base[m_].jump.sum())
            rnd += v[rng.integers(0, len(v), (20_000, k))].sum(1) / 5
        print(f"  the same rule on random days instead of jump days: mean {rnd.mean():+.2%}, share as good {np.mean(rnd >= z.sum()):.4f}")
        print("  against the market's own mean move:", "; ".join(f"{s} {(x.net - x.side * (x.gross * x.side).mean())[x.jump].mean():+.3%}" for s, x in base.items()))
        for name in list(variants)[1:]:
            q = [cut(full[name, s]) for s in new]
            print(f"  {name}: sum {sum(x.net[x.jump].sum() for x in q) / 5:+.2%}")
