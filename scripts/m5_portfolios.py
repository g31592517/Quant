"""Phase 3B, step 4: complementarity and portfolios. Usage: m5_portfolios.py register | votes | run

register: writes all 45 configurations to the register, before any of them runs.   votes: V1 to V3 (needs hourly data).
run: correlations, portfolios, pairs. Definitions: docs/M5_3B_PROTOCOL.md, sections 6 to 8.
"""
import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations

import numpy as np
import pandas as pd

from hqte.experiments import REGISTER, commit, log
from hqte.portfolio import allocate as al
from hqte.portfolio.analysis import ANNUAL, curve_metrics, one_sided, sharpe_gain, walk_forward, yearly_interval
from hqte.stats.metrics import benjamini_hochberg, deflated_sharpe, pbo
from scripts.m5_benchmark import half_spreads
from scripts.m5_dataset import A1, A2, A3, BLOCKS, IMPLEMENTATIONS, PAIRS, REPRESENTATIVE, SIX, STRATEGY, calendar, day_table, hold, loaded, read
from scripts.m5_regimes import PAIR_MARKETS, universe

S7 = ("A1", "A2", "A3", "B5", "B6", "B7", "C10")
SETS, METHODS = {"S7": S7, "S8": (*S7, "C10f")}, ("EC", "ER", "IV", "CA", "RG1", "RG2")
FROM = "2020-01-01"
VOTES = {"V1 trend vote": "8 rules of A1 and A2, margin 4, six markets, 1/6 x 10 % / volatility of 126 days, at most 1", "V2 currency vote": "5 look-backs of A3, at least 3 agree, gross 2", "V3 pairs vote": "B5, B7 fitted, B7 one-year without screening, at least 2 agree, 1/14 each"}
COMMON = {"capital": 100_000, "target_vol": al.TARGET, "warm_up_days": al.WARM, "gross_cap": al.GROSS_CAP, "net_cap_per_market": al.NET_CAP, "rebalancing": "first trading day of the month", "costs": "spread and swap as in every single test, half a spread for resizing",
          "volatility": {"ER": "all days", "IV": 63, "CA": 252, "RG1": "all days", "RG2": "all days", "EC": None}, "correlation": "252 days, halved, below zero = 0 (CA only)", "margin": "0.25 % currencies and indices, 0.5 % gold, 2 % silver and oil", "from": FROM}
MARGIN = lambda s: 0.005 if s == "XAUUSD" else 0.02 if s in ("XAGUSD", "UKOIL.S", "USOIL.S") else 0.0025
LIST = [*(f"{s} {m}" for s in SETS for m in METHODS), "ALL28", "WF", *VOTES]
TWO = [f"{a}+{b}" for a, b in combinations(SETS["S8"], 2)]


def config(name):
    kind = {"set": SETS[name[:2]], "method": name[3:]} if name[:2] in SETS else {"pair": name.split("+"), "method": "ER"} if "+" in name else {"rule": VOTES.get(name, "protocol, section 7")}
    c = {"name": name, "members": {k: v for k, v in REPRESENTATIVE.items()}, **COMMON, **kind}
    return c, hashlib.sha256(json.dumps(c, sort_keys=True).encode()).hexdigest()[:12]


def register():
    data = hashlib.sha256(open("results/m5_returns.csv", "rb").read()).hexdigest()[:12]
    log([{"id": f"M5|{n}|{config(n)[1]}", "purpose": "exploratory portfolio, 2026 is development data", "config": config(n)[0] if n == LIST[0] else {"name": n, "hash": config(n)[1]}, "data": data, "code": commit(), "status": "started"} for n in [*LIST, *TWO]])


def members(net, names):
    return pd.DataFrame({s: net[list(REPRESENTATIVE[s])].mean(axis=1, skipna=False) for s in names})


# ---------------------------------------------------------------- votes

def votes():
    from hqte.backtest.basket import panel, simulate
    from scripts.run_pairs import market
    from scripts.run_ranking import CURRENCIES
    _, _, _, expo = loaded()
    days, out = calendar(), {}

    def side(names, markets):
        x = expo[expo.implementation.isin(names) & expo.market.isin(markets)]
        t = np.sign(x.pivot_table(index=["implementation", "day"], columns="market", values="weight", aggfunc="sum")).reindex(columns=list(markets)).fillna(0)
        return {n: t.loc[n].reindex(days).fillna(0) if n in t.index.get_level_values(0) else pd.DataFrame(0.0, days, list(markets)) for n in names}

    def play(markets, W):
        """W in the direction of the symbols; a row is a decision only when a target changes or a month starts."""
        data = {}
        for s in markets:
            data[s] = market(s)
            market.cache_clear()
        p = panel(data, "EURUSD.Z" if "EURUSD.Z" in markets else markets[0])
        del data
        assert p.days.equals(days)
        turn = np.array([-1.0 if s.startswith("USD") and s.endswith(".Z") else 1.0 for s in markets])
        T = W.reindex(days).fillna(0.0).to_numpy() * turn
        new = np.append(True, (np.sign(T[1:]) != np.sign(T[:-1])).any(1))
        new[al.month_starts(days)] = True
        D = np.where(new[:, None], T, np.nan)
        a = int(np.flatnonzero((T != 0).any(1))[0])
        return pd.DataFrame({k: pd.Series(simulate(p, D, a, len(days), *c)["net"], days[a:]) for k, c in (("net", (1, 1)), ("free", (0, 0)), ("spread x1.5", (1.5, 1)), ("slippage 1", (3, 1)), ("swap x1.5", (1, 1.5)))})

    v = sum(side((*A1, *A2), SIX).values())
    close = pd.DataFrame({s: day_table(s).set_index("day").close.reindex(days).ffill() for s in SIX})
    vol = close.pct_change().rolling(126).std() * ANNUAL**0.5
    out["V1 trend vote"] = play(SIX, np.sign(v).where(v.abs() >= 4, 0.0) * (0.10 / vol).clip(upper=1).fillna(0) / 6)
    s = side(tuple(A3), CURRENCIES)
    up, down = (sum((x == q).astype(int) for x in s.values()) >= 3 for q in (1, -1))
    out["V2 currency vote"] = play(CURRENCIES, vote_weights(up, down))
    names, total = ("B5 without screening", "B7 fitted speed, without screening", "B7 one-year memory, without screening"), pd.DataFrame(0.0, days, list(PAIR_MARKETS))
    T = {n: [t for b in BLOCKS for t in read(f"results/pairs_{b}_{PAIRS[n]}.json")["trades"]["net"]] for n in names}
    for pair in sorted({t["pair"] for x in T.values() for t in x}):
        a, b = pair.split("/")
        state = np.zeros((len(names), len(days), 3))
        for i, n in enumerate(names):
            for t in T[n]:
                if t["pair"] == pair:
                    state[i, hold(t["opened_at"], t["closed_at"])] = t["side"], t["wa"], t["wb"]
        for q in (1, -1):
            yes = state[:, :, 0] == q
            on = yes.sum(0) >= 2
            for k, m in ((1, a), (2, b)):
                total.loc[on, m] += (state[:, :, k] * yes).sum(0)[on] / yes.sum(0)[on] / 14
    out["V3 pairs vote"] = play(PAIR_MARKETS, total)
    x = pd.concat(out, axis=1)
    x.columns = [f"{a}|{b}" for a, b in x.columns]
    x.round(9).to_csv("results/m5_votes.csv", index_label="day", lineterminator="\n")
    print(x.count().iloc[::5].to_dict())


def vote_weights(up, down):
    """Equal weights inside each side, one unit of capital per side. Bought and sold are counted in currencies, not symbols."""
    flip = pd.Series([c.startswith("USD") for c in up], up.columns)
    own, owe = up.where(~flip, down), down.where(~flip, up)
    w = own.div(own.sum(axis=1).replace(0, np.nan), axis=0).fillna(0) - owe.div(owe.sum(axis=1).replace(0, np.nan), axis=0).fillna(0)
    return w * np.where(flip, -1.0, 1.0)


# ---------------------------------------------------------------- portfolios

def keep_table(r, method, states=None):
    """RG1 and RG2: members held in each month, from the state at the last close before it."""
    states = pd.read_csv("results/m5_regime_states.csv", index_col=[0, 1], parse_dates=[1]) if states is None else states
    trend, out = {s: states.loc[universe(REPRESENTATIVE[s][0])].trend.reindex(r.index) for s in r}, {}
    for k in al.month_starts(r.index):
        if k == 0:
            continue
        row = {}
        for s in r:
            now = trend[s].iloc[k - 1]
            if method == "RG1":
                row[s] = s == "C10f" or now == ("trending" if s in ("A1", "A2", "A3") else "ranging")
            else:
                x = r[s].iloc[1:k][(trend[s].iloc[:k - 1] == now).to_numpy()].dropna()       # results of days that followed this state
                row[s] = len(x) >= 120 and x.mean() > 0
        out[r.index[k]] = row
    return pd.DataFrame(out).T


def build(net, expo, names, method):
    r = members(net, names)
    cube, markets = al.exposure_cube(expo, {s: REPRESENTATIVE[s] for s in names}, r.index)
    w = al.weights(r, "ER" if method.startswith("RG") else method, keep_table(r, method) if method.startswith("RG") else None)
    return al.simulate(r, w, cube, half_spreads(markets)), markets


def all28(net, expo):
    names = [n for n in IMPLEMENTATIONS if "Nasdaq (found" not in n]
    r = net[names]
    vol = al.vol_estimates(r, None)
    group = pd.Series({n: STRATEGY[n] for n in names})
    inside = vol.notna().T.groupby(group).sum().T
    w = al.TARGET / vol / pd.DataFrame({n: inside[STRATEGY[n]] for n in names}).replace(0, np.nan)
    w = w.div(np.sqrt((inside > 0).sum(axis=1)), axis=0).fillna(0.0)
    cube, markets = al.exposure_cube(expo, {n: (n,) for n in names}, r.index)
    x = al.simulate(r, w, cube, half_spreads(markets))
    x["parts"] = x["parts"].T.groupby(group).sum().T
    return x, markets


def stress(result, extra):
    """Yearly result under higher costs: every member's own extra cost a year, times its mean factor."""
    g = result["factors"][FROM:"2025"].mean()
    return {k: float(sum(g.get(s, 0) * v for s, v in e.items())) for k, e in extra.items()}


def extra_costs():
    G, out = read("results/m5_gaps.json")["implementations"], {"spread x1.5": {}, "slippage 0.5": {}, "slippage 1": {}, "swap x1.5": {}}
    for s, names in REPRESENTATIVE.items():
        for k in out:
            src, share = ("slippage 0.5", 0.5) if k == "spread x1.5" else (k, 1.0)
            out[k][s] = share * float(np.mean([G[n]["seen"]["costs"][src] - G[n]["seen"]["costs"]["net"] for n in names]))
    return out


def relation(a, b, on_a, on_b):
    """Everything of protocol section 6 for two daily series."""
    x = pd.concat([a, b], axis=1, keys=["a", "b"]).dropna()
    old = x[:"2025"]
    c = lambda z: float(z.a.corr(z.b)) if len(z) > 30 and (z.std() > 0).all() else np.nan
    together = old[(on_a & on_b).reindex(old.index).fillna(False)]
    dd = old.apply(lambda s: (1 + s).cumprod()).pipe(lambda v: v / v.cummax() - 1)
    m = old.groupby(old.index.to_period("M")).sum()
    la, lb = (m.a < 0).mean(), (m.b < 0).mean()
    da, db = (old.a < 0).mean(), (old.b < 0).mean()
    roll = old.a.rolling(126).corr(old.b).dropna()
    deep = lambda s: dd[s] <= dd[s].quantile(0.25)
    return {"days": len(old), "pearson": c(old), "spearman": float(old.a.corr(old.b, method="spearman")), "losing_days": c(old[(old.a < 0) | (old.b < 0)]), "both_lose": c(old[(old.a < 0) & (old.b < 0)]), "held_together": len(together), "pearson_together": c(together),
            "rolling_low": roll.min(), "rolling_high": roll.max(), "drawdowns": float(dd.a.corr(dd.b)), "days_both_lose": float(((old.a < 0) & (old.b < 0)).mean()), "days_by_chance": da * db, "months_both_lose": float(((m.a < 0) & (m.b < 0)).mean()), "months_by_chance": la * lb,
            "b_in_drawdown_of_a": old.b[deep("a")].mean() * ANNUAL, "a_in_drawdown_of_b": old.a[deep("b")].mean() * ANNUAL, "pearson_2026": c(x["2026":])}


def halves(r):
    return [curve_metrics(r[a:b])["sharpe"] for a, b in (("2020", "2022"), ("2023", "2025"))]


def gains(jobs):
    """Bootstrap comparisons in three processes: {name: (a, b)} -> {name: result}."""
    with ProcessPoolExecutor(3) as pool:
        return dict(zip(jobs, pool.map(sharpe_gain, *zip(*jobs.values()))))


def line(r):
    old = r[FROM:"2025"]
    m, lo, hi = yearly_interval(old)
    out = {**curve_metrics(old), "mean_year": m, "low": lo, "high": hi, "p": one_sided(old), "halves": halves(r), "years": {int(y): float(np.prod(1 + g) - 1) for y, g in r[FROM:].groupby(r[FROM:].index.year)},
           "2026_return": curve_metrics(r["2026":])["return"], "2026_sharpe": curve_metrics(r["2026":])["sharpe"]}
    return out


def run():
    waiting = {json.loads(x)["id"] for x in REGISTER.read_text(encoding="utf-8").splitlines() if '"M5|' in x}
    assert all(f"M5|{n}|{config(n)[1]}" in waiting for n in [*LIST, *TWO]), "register first"
    net, gross, _, expo = loaded()
    extra, daily, info = extra_costs(), {}, {}

    def note(name, x, markets):
        daily[name] = x["net"][FROM:]
        old = slice(FROM, "2025")
        margin = x["gross"] * 0 + (x["by_market"] * [MARGIN(s) for s in markets]).sum(1)
        info[name] = {"contribution": {k: float(v * ANNUAL) for k, v in x["parts"][old].mean().items()}, "contribution_2026": {k: float(v * ANNUAL) for k, v in x["parts"]["2026":].mean().items()}, "resizing": float(x["resize"][old].mean() * ANNUAL), "gross_mean": float(x["gross"][FROM:].mean()), "gross_max": float(x["gross"][FROM:].max()),
                      "netted_mean": float(x["netted"][FROM:].mean()), "market_max": float(x["by_market"].max()), "margin_max": float(margin[FROM:].max()), "shrunk": x["shrunk"], "factors": x["factors"][old].mean().to_dict()}
        if "+" in name or name[:2] in SETS:
            info[name]["stress"] = stress(x, extra)

    for s, names in SETS.items():
        for m in METHODS:
            note(f"{s} {m}", *build(net, expo, names, m))
    note("ALL28", *all28(net, expo))
    twelve = pd.DataFrame({n: daily[n] for n in LIST[:12]})
    daily["WF"], chosen = walk_forward(twelve, 2021)
    info["WF"] = {"chosen": chosen}
    v = pd.read_csv("results/m5_votes.csv", index_col=0, parse_dates=True)
    parts = {"V1 trend vote": (*A1, *A2), "V2 currency vote": tuple(A3), "V3 pairs vote": ("B5 without screening", "B7 fitted speed, without screening", "B7 one-year memory, without screening")}
    for n in VOTES:
        daily[n] = v[f"{n}|net"].dropna()[FROM:]
        info[n] = {"free": curve_metrics(v[f"{n}|free"].dropna()[FROM:"2025"])["sharpe"], "stress": {k: float((v[f"{n}|{k}"] - v[f"{n}|net"])[FROM:"2025"].mean() * ANNUAL) for k in ("spread x1.5", "slippage 1", "swap x1.5")},
                   "plain_mean": curve_metrics(net[list(parts[n])].mean(axis=1)[FROM:"2025"])["sharpe"], "plain_mean_2026": curve_metrics(net[list(parts[n])].mean(axis=1)["2026":])["sharpe"]}
    for n in TWO:
        note(n, *build(net, expo, n.split("+"), "ER"))

    single = {}
    for s in SETS["S8"]:
        x, _ = build(net, expo, (s,), "ER")
        first = int(np.flatnonzero(x["factors"].iloc[:, 0].to_numpy() > 0)[0])
        single[s] = x["net"].iloc[first:][FROM:]
    alone = {s: line(x) for s, x in single.items()}
    res, jobs = {}, {}
    for n in LIST:
        base = daily["S7 ER"] if n.startswith("S7") else daily["S8 ER"]
        res[n] = {"hash": config(n)[1], **line(daily[n]), **info[n]}
        if n[3:] != "ER":
            jobs[n, "gain_to_baseline"] = daily[n][:"2025"], base[:"2025"]
        group = SETS.get(n[:2])
        if group:
            best = max(group, key=lambda s: alone[s]["sharpe"])
            res[n]["best_member"], jobs[n, "gain_to_best"] = best, (daily[n][:"2025"], single[best][:"2025"])
    for (n, k), g in gains(jobs).items():
        res[n][k] = g
    for n in LIST[:12]:
        rivals = [alone[res[n]["best_member"]]["halves"]] + ([] if n.endswith(" ER") else [res[f"{n[:2]} ER"]["halves"]])
        res[n]["beats_both_halves"] = all(a > max(b) for a, b in zip(res[n]["halves"], zip(*rivals)))
    for k, ok in zip(LIST, benjamini_hochberg([res[n]["p"] for n in LIST])):
        res[k]["passes"] = bool(ok and res[k]["p"] < (0.01 if k.endswith((" IV", " CA")) else 0.025))       # stricter after calibration, protocol, change 1

    r = members(net, SETS["S8"])
    cube, _ = al.exposure_cube(expo, {s: REPRESENTATIVE[s] for s in SETS["S8"]}, r.index)
    on = {s: pd.Series((np.abs(cube[:, i]).sum(1) > 0) | (r[s] != 0).to_numpy(), r.index) for i, s in enumerate(SETS["S8"])}
    two, jobs = {}, {}
    for n in TWO:
        a, b = n.split("+")
        q = relation(r[a], r[b], on[a], on[b])
        start = max(single[a].index[0], single[b].index[0])
        z = line(daily[n][start:])
        better = max((a, b), key=lambda s: curve_metrics(single[s][start:"2025"])["sharpe"])
        jobs[n] = daily[n][start:"2025"], single[better][start:"2025"]
        ha, hb = halves(single[a][start:]), halves(single[b][start:])
        cand = {"correlation": q["pearson"] <= 0.20, "correlation when both hold": q["held_together"] >= 250 and q["pearson_together"] <= 0.20, "months": q["months_both_lose"] <= q["months_by_chance"] + 0.05, "better in both halves": all(x > max(y, w) for x, y, w in zip(z["halves"], ha, hb))}
        two[n] = {"hash": config(n)[1], **z, **info[n], "relation": q, "better_part": better, "checks": cand, "candidate": all(cand.values())}
    for n, g in gains(jobs).items():
        two[n]["gain"] = g
    for n, a, b in zip(TWO, benjamini_hochberg([two[n]["gain"]["p"] for n in TWO]), benjamini_hochberg([two[n]["p"] for n in TWO])):
        two[n]["supported"], two[n]["passes"] = bool(two[n]["candidate"] and a), bool(b and two[n]["p"] < 0.025)
    top = max(LIST, key=lambda n: res[n]["sharpe"])
    x = pd.DataFrame({n: daily[n] for n in LIST})[:"2025"]
    sr = [x[n].dropna().mean() / x[n].dropna().std() for n in LIST] + [daily[n][:"2025"].mean() / daily[n][:"2025"].std() for n in TWO] + [net[n][:"2025"].dropna().mean() / net[n][:"2025"].dropna().std() for n in IMPLEMENTATIONS]
    over = {"best": top, "trials": len(sr), "dsr": deflated_sharpe(x[top].dropna(), sr), "pbo": pbo(x.dropna().to_numpy()), "pbo_days": len(x.dropna()), "pbo_variants": len(LIST)}
    json.dump({"portfolios": res, "two": two, "alone": alone, "overfitting": over, "extra_costs": extra}, open("results/m5_portfolios.json", "w", encoding="utf-8", newline="\n"), default=float, indent=0)
    pd.DataFrame({**daily, **{f"alone {s}": v for s, v in single.items()}}).round(9).to_csv("results/m5_portfolio_returns.csv", index_label="day", lineterminator="\n")
    log([{"id": f"M5|{n}|{config(n)[1]}", "status": "done", "sharpe": q["sharpe"], "p": q["p"], "sharpe_2026": q["2026_sharpe"]} for n, q in {**res, **two}.items()])
    for n in LIST:
        q = res[n]
        print(f"{n:18s} {q['mean_year']:+.1%} SR {q['sharpe']:+.2f} p {q['p']:.3f} dd {q['max_drawdown']:.0%} halves {q['halves'][0]:+.2f} {q['halves'][1]:+.2f} 2026 {q['2026_sharpe']:+.2f} pass {q['passes']}")
    print({k: v for k, v in over.items()}, {n: (round(q["sharpe"], 2), q["candidate"], q["supported"], q["passes"]) for n, q in two.items() if q["candidate"] or q["passes"] or q["sharpe"] > 0})


if __name__ == "__main__":
    {"register": register, "votes": votes, "run": run}[sys.argv[1]]()
