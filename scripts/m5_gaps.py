"""Phase 3B, Part 1: the measurements the strategy reports still missed. Usage: m5_gaps.py

Reads results/m5_returns.csv, m5_events.csv, m5_rerun_*.json and the stored results. Writes results/m5_gaps.json and
docs/results/M5_MEASUREMENTS.md. No rule is changed or chosen here.
"""
import json

import numpy as np
import pandas as pd

from hqte.experiments import commit, log
from hqte.portfolio.analysis import curve_metrics, event_metrics, monte_carlo_drawdown, one_sided, walk_forward
from hqte.stats.metrics import deflated_sharpe, pbo
from scripts.m5_dataset import A1, A2, A3, BLOCKS, C10, IMPLEMENTATIONS, JUMP, PAIRS, SIX, STRATEGY, loaded, read, series

SPLIT = pd.Timestamp("2026-01-01")
FEE = 7 / 100_000        # 7 USD per lot and round turn, share of the value of a currency position (slightly too much for EUR, GBP, AUD, NZD)
f = lambda v, s=".2f": "n/a" if v is None or v != v else format(v, s)
table = lambda head, rows: ["| " + " | ".join(head) + " |", "|" + "---|" * len(head), *("| " + " | ".join(r) + " |" for r in rows)]


def part(x, block):
    return x[x.index < SPLIT] if block == "seen" else x[x.index >= SPLIT]


def events_of(ev, name, block, net, gross):
    """One row per independent event. C10f: all indices of one evening together."""
    e = ev[ev.implementation == name]
    if name.startswith("C10f"):
        r, g = net[name].dropna(), gross[name].dropna()
        on = r.index[(r != 0) | (g != 0)]
        by = e.assign(day=pd.to_datetime(e.event)).groupby("day")[["mfe", "mae", "days"]].mean().reindex(on)
        e = pd.DataFrame({"net": r[on], "gross": g[on], "side": 0, "opened": on, "mfe": by.mfe, "mae": by.mae, "days": by.days})
    else:
        e = e.assign(opened=pd.to_datetime(e.opened_at, unit="s"))
    return e[(e.opened < SPLIT) == (block == "seen")]


def book_share(name):
    """What one event moves in the whole book, for the shuffled drawdown."""
    return 0.005 / 6 if name in A1 | A2 else 1.0 if name not in PAIRS else 1 / 30 if name.startswith("B6") else 1 / 14


def sides(ev, name, block, ranking):
    """Number and mean of buys and sells; rankings: yearly result of the two halves."""
    if name in A3 | C10:
        old = C10.get(name) or A3[name]
        x = {k: part(series(ranking[f"{old}|{block}"][k]), block) for k in ("bought", "sold")}
        return {k: {"events": None, "result": v.mean() * 252} for k, v in x.items()}
    e = ev[(ev.implementation == name)]
    e = e[(pd.to_datetime(e.opened_at, unit="s") < SPLIT) == (block == "seen")]
    return {k: {"events": int((e.side == s).sum()), "result": e.net[e.side == s].mean()} for k, s in (("bought", 1), ("sold", -1))}


def costs(name, block, net, ranking, pairs):
    """Yearly net result under stress. Slippage of half (one) spread per side doubles (triples) the spread paid."""
    base = part(net[name].dropna(), block)
    y = lambda x: float(x.mean() * 252)
    if name in A1 | A2:
        tag, c = ("a1", A1[name]) if name in A1 else ("a2", A2[name])
        r = [q for s in SIX for q in read(f"results/{tag}_{block}_{s}.json") if q["config"] == c]
        change = lambda k: np.mean([(q["costs"][k]["net"] - q["costs"]["base"]["net"]) / 1e5 / (len(q["daily"]) / 252) for q in r])
        return {"net": y(base), "slippage 0.5": y(base) + change("slip 0.5"), "slippage 1": y(base) + change("slip 1"), "swap x1.5": y(base) + change("swap x1.5"), "commission 7 USD": y(base) + change("commission 7")}
    if name in A3 | C10:
        old = C10.get(name) or A3[name]
        two = part(series(read(f"results/ranking_{block}.json")[old]["daily"]["spread x2"]), block)
        r = {k: part(series(v), block) for k, v in ranking[f"{old}|{block}"].items()}
        stored = read(f"results/ranking_{block}.json")[old]
        fee = 0.0 if "Nasdaq" in name else stored["parts"]["traded"] * FEE / 2 / (len(base) / 252)
        return {"commission 7 USD": y(base) - fee, "net": y(base), "slippage 0.5": y(two), "slippage 1": y(r["spread x3"]), "swap x1.5": y(r["swap x1.5"])}
    if name in PAIRS:
        two = pd.DataFrame({n: series(v) for n, v in read(f"results/pairs_{block}_{PAIRS[name]}.json")["daily"]["spread x2"].items()}).sort_index().mean(axis=1)
        r = {k: series(v) for k, v in pairs[name][block].items() if k != "trades"}
        stored = read(f"results/pairs_{block}_{PAIRS[name]}.json")
        alive = pd.DataFrame({n: series(v) for n, v in stored["daily"]["net"].items()}).sort_index().notna().sum(axis=1) * (5 if name.startswith("B6") else 1)
        fee = sum(sum(abs(w) for w, m in zip((t["wa"], t["wb"]), t["pair"].split("/")) if m.endswith(".Z")) * FEE / alive.asof(pd.Timestamp(t["opened_at"], unit="s").normalize()) for t in stored["trades"]["net"])
        return {"commission 7 USD": y(base) - fee / (len(base) / 252), "net": y(base), "slippage 0.5": y(two), "slippage 1": y(r["spread x3"]), "swap x1.5": y(r["swap x1.5"])}
    J, out = read(f"results/jump_{block}.json"), {}
    for k, (sx, wx) in {"slippage 0.5": (2, 1), "slippage 1": (3, 1), "swap x1.5": (1, 1.5)}.items():
        d = []
        for s in JUMP[name]:
            c = pd.DataFrame(J[s]["cases"])
            x = series(J[s]["daily"]["net"]) * 0.0
            x[pd.DatetimeIndex(c.day)] = (c.gross + sx * c.spread + wx * c.swap).to_numpy()
            d.append(x)
        out[k] = y(pd.concat(d, axis=1, sort=True).mean(axis=1))
    return {"net": y(base), "commission 7 USD": y(base), **out}         # indices are not in the .Z group


def trials(strategy, net):
    """Daily Sharpe ratios of everything tried for a strategy, to 2025."""
    daily = {n: part(net[n].dropna(), "seen") for n in net if STRATEGY[n] == strategy}
    if strategy in ("A1", "A2"):
        daily |= {f"{s} {q['config']}": series(q["daily"]) for s in SIX for q in read(f"results/{strategy.lower()}_seen_{s}.json")}
    if strategy in ("B5", "B7"):
        for k in ((1,) if strategy == "B5" else (4, 5)):
            daily |= {f"{k} {n}": series(v) for n, v in read(f"results/pairs_seen_{k}.json")["daily"]["net"].items()}
    if strategy == "C10f":
        daily |= {s: series(v["daily"]["net"]) for s, v in read("results/jump_seen.json").items() if s != "USA100"}
    return {n: x.mean() / x.std(ddof=1) for n, x in daily.items() if x.std() > 0}


def currency_days(name):
    """Mean number of calendar days a currency stays on the same side."""
    old, stays = C10.get(name) or A3[name], []
    held = pd.concat([pd.DataFrame(read(f"results/ranking_{b}.json")[old]["held"]).T for b in BLOCKS]).fillna(0.0)
    held.index = pd.DatetimeIndex(held.index)
    for c in held:
        s = np.sign(held[c])
        run = (s != s.shift()).cumsum()
        for _, g in s.groupby(run):
            if g.iloc[0]:
                k = held.index.get_loc(g.index[-1])
                stays.append((held.index[min(k + 1, len(held) - 1)] - g.index[0]).days)
    return float(np.mean(stays))


def main():
    log([{"id": "M5-gaps", "purpose": "missing measurements, no rule changed", "code": commit(), "status": "started"}])
    net, gross, ev, _ = loaded()
    ranking = read("results/m5_rerun_ranking.json")
    pairs = {n: read(f"results/m5_rerun_pairs_{k}.json") for n, k in PAIRS.items()}
    out = {}
    for n in IMPLEMENTATIONS:
        out[n] = {"strategy": STRATEGY[n]}
        for b in BLOCKS:
            r, e = part(net[n].dropna(), b), events_of(ev, n, b, net, gross)
            out[n][b] = {"from": str(r.index[0].date()), "to": str(r.index[-1].date()), "curve": curve_metrics(r), "events": event_metrics(e), "p": one_sided(r),
                         "sides": sides(ev, n, b, ranking), "costs": costs(n, b, net, ranking, pairs), "shuffled": monte_carlo_drawdown(e.net, book_share(n))}
        if n in A3 | C10:
            out[n]["currency_days"] = currency_days(n)
    strategies = list(dict.fromkeys(STRATEGY.values()))
    best = {}
    for s in strategies:
        t = trials(s, net)
        own = {n: t[n] for n in net if STRATEGY[n] == s and n in t}
        top = max(own, key=own.get)
        many = 32 if s == "C10f" else 1         # the rule was found among the 216 tests of H1 to H7: counted as 7 x 32 = 224 trials of the same spread
        best[s] = {x: {"trials": len(t) * many, "dsr": deflated_sharpe(part(net[x].dropna(), "seen"), list(t.values()) * many)} for x in ([top] if s != "C10f" else own)}
    single = pd.concat([pd.DataFrame({f"{k} {n}": series(v) for n, v in read(f"results/pairs_seen_{k}.json")["daily"]["net"].items()}) for k in (1, 4, 5)], axis=1).sort_index().dropna()
    ranks = part(net[[*A3, *C10]].dropna(), "seen")
    over = {"pairs": {"columns": single.shape[1], "days": len(single), "pbo": pbo(single.to_numpy())}, "A3 and C10": {"columns": ranks.shape[1], "days": len(ranks), "pbo": pbo(ranks.to_numpy())}}
    forward = {}
    for s in strategies:
        v = net[[n for n in IMPLEMENTATIONS if STRATEGY[n] == s]]
        if v.shape[1] < 2 or s == "C10f":
            continue
        first = max(2020, min(x.dropna().index[0].year for _, x in v.items()) + 1)
        w, chosen = walk_forward(v, first)
        even = v[v.index.year >= first].mean(axis=1)
        forward[s] = {"from": first, "chosen": chosen, "to 2025": w[:"2025"].mean() * 252, "mean of variants to 2025": even[:"2025"].mean() * 252, "p": one_sided(w[:"2025"]), "2026": w["2026":].mean() * 252, "mean of variants 2026": even["2026":].mean() * 252}
    json.dump({"implementations": out, "deflated": best, "pbo": over, "walk_forward": forward}, open("results/m5_gaps.json", "w", encoding="utf-8", newline="\n"), default=float, indent=0)
    log([{"id": "M5-gaps", "status": "done", "implementations": len(out)}])
    report(out, best, over, forward)


def report(out, best, over, forward):
    md = ["# Phase 3B, Part 1: the measurements that were missing", "", "Generated by `scripts/m5_gaps.py` from the stored results and from reruns of the unchanged code, which reproduced every stored day. Definitions: [M5_3B_PROTOCOL](../M5_3B_PROTOCOL.md), section 4. **Costs are modelled, not real fills.**", "",
          "**How to read the units.** Results per event: A1 and A2 in R (the money at risk); pairs in percent of the capital of that pair; A3, C10 a to e in percent of the capital per rebalancing period (the whole basket is one event); C10f in percent per evening, all indices together. **They cannot be compared across strategies.** The comparison with one common risk is in [M5_BENCHMARK](M5_BENCHMARK.md).", ""]
    unit = lambda n, v: f(v, "+.2f") + "R" if n in A1 | A2 else f(v, "+.2%")
    for b, title in (("seen", "To 31 December 2025"), ("holdout", "2026 (1 January to 30 December)")):
        md += [f"## {title}", "", "### Events and equity curve, after costs", ""]
        rows = []
        for n, r in out.items():
            c, e = r[b]["curve"], r[b]["events"]
            if not e["events"]:
                rows.append([n, r[b]["from"], "0", *["n/a"] * 14])
                continue
            rows.append([n, r[b]["from"], str(e["events"]), f(e["win_rate"], ".0%"), unit(n, e["avg_win"]), unit(n, e["avg_loss"]), unit(n, e["expectancy"]), f(e["profit_factor"]), f(e["days_held"], ".1f"), str(e["wins_in_a_row"]), str(e["losses_in_a_row"]),
                         unit(n, e["mfe"]), unit(n, e["mae"]), f(c["sharpe"], "+.2f"), f(c["sortino"], "+.2f"), f(c["recovery"], "+.2f"), f(c["skew"], "+.1f")])
        md += table(["Rule", "From", "Events", "Won", "Average win", "Average loss", "Mean", "Profit factor", "Days held", "Wins in a row", "Losses in a row", "Mean largest move for", "against", "Sharpe", "Sortino", "Recovery", "Skew"], rows)
        md += ["", "### Buying against selling, after costs", "", "A1, A2, pairs, C10f: number and mean per trade (pairs: the spread bought or sold). A3 and C10 a to e: yearly result of the bought and of the sold half; together they give the whole.", ""]
        md += table(["Rule", "Bought", "Sold"], [[n, *((f"{q['events']}: " if q["events"] is not None else "") + unit(n, q["result"]) + (" a year" if q["events"] is None else "") for q in r[b]["sides"].values())] for n, r in out.items()])
        md += ["", "### Costs under stress, net result a year", "", "Slippage per side in spreads. Commission of 7 USD per lot and round turn is an assumption; only the .Z currencies can carry one, so gold and indices are left at zero. A1 and A2: rerun; the others: 0.007 % of the value of every currency position.", ""]
        md += table(["Rule", "Base", "Slippage 0.5", "Slippage 1", "Swap x1.5", "Commission 7 USD"], [[n, *(f(r[b]["costs"].get(k, np.nan), "+.2%") for k in ("net", "slippage 0.5", "slippage 1", "swap x1.5", "commission 7 USD"))] for n, r in out.items()])
        md += ["", "### Order of the events shuffled 10,000 times: largest drawdown of the summed results", "", "Describes the risk of an unlucky order. It proves no edge. Place: share of the shuffled orders with a smaller or equal drawdown than the real one.", ""]
        md += table(["Rule", "Real order", "Median", "95 % value", "Place of the real one"], [[n, *(f(r[b]["shuffled"][k], ".1%") for k in ("real", "median", "p95")), f(r[b]["shuffled"]["place"], ".0%")] for n, r in out.items()]) + [""]
    md += ["## How long a currency stays on one side", "", ", ".join(f"{n} {r['currency_days']:.0f} days" for n, r in out.items() if "currency_days" in r) + ".", "",
           "## Was the best variant luck? (to 2025)", "", "**Deflated Sharpe:** chance that the best rule of a strategy is really above what the best of so many trials reaches by luck. 95 % is needed.", ""]
    md += table(["Strategy", "Best rule", "Trials", "Deflated Sharpe"], [[s, n, str(x["trials"]), f(x["dsr"], ".1%")] for s, y in best.items() for n, x in y.items()])
    md += ["", "C10f was found among the 216 tests of H1 to H7, so 224 trials are counted for it."]
    md += ["", "**Probability of overfitting** (chance that the best variant of one half is below the middle in the other; below 20 % is wanted): " + "; ".join(f"{k}, {x['columns']} variants, {x['days']} days: **{x['pbo']:.0%}**" for k, x in over.items()) + ". A1 81 %, A2: see their tables. C10f, B5, B6 and B7 as rules: fewer than 10 variants, **not available**.", "",
           "## Walk-forward", "", "No parameter was ever fitted, so there is nothing to refit each year. What can be tested is choosing among the published variants by their past: each January the variant with the best Sharpe ratio so far is taken for one year.", ""]
    md += table(["Strategy", "From", "Chosen variants", "Result a year to 2025", "Mean of all variants", "p (profit)", "2026", "Mean of all variants 2026"],
                [[s, str(x["from"]), ", ".join(f"{y}: {c.split(' ', 1)[1]}" for y, c in x["chosen"].items()), f(x["to 2025"], "+.2%"), f(x["mean of variants to 2025"], "+.2%"), f(x["p"], ".3f"), f(x["2026"], "+.2%"), f(x["mean of variants 2026"], "+.2%")] for s, x in forward.items()])
    md += ["", "C10f has one rule and no variants: walk-forward does not apply.", "", "## What exists now, and what still cannot be computed", ""]
    yes = "yes"
    md += table(["Measurement", "A1", "A2", "A3", "B5", "B6", "B7", "C10 a-e", "C10f"], [
        ["Average win and loss, holding time, profit factor, streaks", *[yes] * 8], ["Sortino, recovery, skew", *[yes] * 8],
        ["Largest move for and against", "hourly highs and lows", "hourly highs and lows", "daily closes of the basket", *["hourly closes of both legs"] * 3, "daily closes of the basket", "hourly closes"],
        ["Buying against selling", *[yes] * 8], ["Volatility and regimes", *["see [M5_REGIMES](M5_REGIMES.md)"] * 8], ["Slippage, swap x1.5", *[yes] * 8],
        ["Commission stress (assumed 7 USD)", *[yes] * 8], ["Deflated Sharpe", *[yes] * 8],
        ["Probability of overfitting", yes, yes, "with C10", "single pairs, with B7", "**not available**: 3 variants", "single pairs, with B5", "with A3", "**not available**: 1 rule"],
        ["Shuffled order", *[yes] * 8], ["Walk-forward by choice of variant", *[yes] * 7, "does not apply"]])
    md += ["", "**Data that would be needed for the rest:** the commission from the account's contract terms; real fills for slippage; ticks before 2026 for moves inside an hour; swap rates of earlier years.", ""]
    open("docs/results/M5_MEASUREMENTS.md", "w", encoding="utf-8", newline="\n").write("\n".join(md))


if __name__ == "__main__":
    main()
