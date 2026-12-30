"""Phase 3B, step 2: annual benchmark. Usage: m5_benchmark.py. Writes results/m5_annual.csv, results/m5_normalised.csv, docs/results/M5_BENCHMARK.md."""
import json

import numpy as np
import pandas as pd

from hqte.experiments import commit, log
from hqte.portfolio.allocate import exposure_cube, first_active, simulate, vol_estimates
from hqte.portfolio.analysis import ANNUAL, curve_metrics, event_metrics, yearly_interval
from scripts.m5_dataset import A1, A2, A3, C10, IMPLEMENTATIONS, JUMP, STRATEGY, loaded, read, series
from scripts.m5_gaps import f, table

ALIAS = {"B7 fitted speed, without screening": "B7 fitted, unscreened", "B7 one-year memory, without screening": "B7 one-year, unscreened", "B7 Kalman, fitted speed": "B7 fitted", "B7 Kalman, one-year memory": "B7 one-year",
         "B5 cointegration": "B5 published", "B5 without screening": "B5 unscreened", "C10e Nasdaq against S&P 500": "C10e Nasdaq / S&P 500"}
short = lambda n: ALIAS.get(n, n)
STATUS = {"A1": "implemented, tested", "A2": "implemented, tested, compared with MT5", "A3": "implemented, tested", "A4": "**not implemented:** no futures curve", "B5": "implemented, tested", "B6": "implemented, tested", "B7": "implemented, tested",
          "C8": "**not implemented:** no interest rates", "C9": "**not implemented:** no prices per expiry", "C10": "implemented, tested", "C11": "**not implemented:** no price indices", "D12": "**not implemented:** no commodity futures"}


def half_spreads(markets):
    """Half the smallest spread used in the tests, share of the value. Stored, so that later steps need no hourly data."""
    from pathlib import Path
    path = Path("results/m5_half_spread.json")
    if not path.exists():
        from scripts.run_pairs import market
        out = {}
        for s in markets:
            m = market(s)[1]
            out[s] = m.floor_spread_pts * m.point / m.ref_price / 2
            market.cache_clear()
        path.write_text(json.dumps(out, indent=0), encoding="utf-8", newline="\n")
    h = read(path)
    return np.array([h[s] for s in markets])


def normalised(net, expo):
    """10 % volatility each, factor of the month from earlier days only."""
    out, factor = {}, {}
    for n in net:
        r = net[[n]].dropna()
        w = (0.10 / vol_estimates(r, 126)).replace([np.inf, -np.inf], np.nan)
        cube, markets = exposure_cube(expo, {n: (n,)}, r.index)
        s = simulate(r, w, cube, half_spreads(sorted(expo.market.unique()))[[sorted(expo.market.unique()).index(m) for m in markets]], net_cap=np.inf)
        live = r.index >= w[n].first_valid_index()
        out[n], factor[n] = s["net"][live], s["factors"].iloc[:, 0][live]
    return pd.DataFrame(out).reindex(net.index), pd.DataFrame(factor).reindex(net.index)


def halves():
    """Daily result of the bought and the sold half of the rankings."""
    R, out = read("results/m5_rerun_ranking.json"), {}
    for n, old in {**A3, **C10}.items():
        a, b = (pd.DataFrame({k: series(R[f"{old}|{x}"][k]) for k in ("bought", "sold")}) for x in ("seen", "holdout"))
        out[n] = pd.concat([a, b[b.index > a.index[-1]]])
    return out


def main():
    log([{"id": "M5-benchmark", "purpose": "annual comparison, no new rule", "code": commit(), "status": "started"}])
    net, gross, ev, expo = loaded()
    norm, factor = normalised(net, expo)
    norm.round(9).to_csv("results/m5_normalised.csv", lineterminator="\n")
    side, rows = halves(), []
    ev["day"] = pd.to_datetime(ev.closed_at, unit="s")
    for n in IMPLEMENTATIONS:
        e = ev[ev.implementation == n]
        if n in JUMP:
            r = net[n].dropna()
            on = r.index[(r != 0) | (gross[n].reindex(r.index) != 0)]
            e = pd.DataFrame({"net": r[on].to_numpy(), "gross": gross[n][on].to_numpy(), "day": on, "mfe": 0.0, "mae": 0.0, "days": 1.1})
        for y in sorted({d.year for d in net[n].dropna().index}):
            r, g, q = (x[n][x.index.year == y].dropna() for x in (net, gross, norm))
            c, q, m = curve_metrics(r), curve_metrics(q), event_metrics(e[e.day.dt.year == y])
            total = curve_metrics(g)["return"]
            if n in side:
                b = side[n][side[n].index.year == y].sum()
            else:
                t = ev[(ev.implementation == n) & (ev.day.dt.year == y)]
                b = {"bought": t.net[t.side > 0].mean(), "sold": t.net[t.side < 0].mean()}
            whole = 2018 < y < 2026 and r.index[0].dayofyear < 12
            rows.append({"implementation": n, "strategy": STRATEGY[n], "year": y, "complete": whole, **{f"native_{k}": v for k, v in c.items()}, "native_gross_return": total,
                         "costs_share_of_gross": (total - c["return"]) / total if total > 0 else np.nan, **{f"normalised_{k}": v for k, v in q.items()}, **{k: v for k, v in m.items() if not k.startswith(("mfe", "mae"))}, "bought": b["bought"], "sold": b["sold"]})
    a = pd.DataFrame(rows)
    a.to_csv("results/m5_annual.csv", index=False, float_format="%.6g", lineterminator="\n")
    report(net, gross, norm, factor, a)
    log([{"id": "M5-benchmark", "status": "done", "implementations": len(IMPLEMENTATIONS), "rows": len(a)}])


def report(net, gross, norm, factor, a):
    years = sorted(a.year.unique())
    cell = a.set_index(["implementation", "year"])
    get = lambda n, y, k: cell[k].get((n, y), np.nan)
    md = ["# Phase 3B: annual benchmark", "", "Generated by `scripts/m5_benchmark.py`; definitions in [M5_3B_PROTOCOL](../M5_3B_PROTOCOL.md), section 3. Every figure per rule and year, also those not printed here: `results/m5_annual.csv`. Daily returns: `results/m5_returns.csv` (native, net and gross), `results/m5_normalised.csv`.", "",
          "**Two views.** *Native:* the rule's own position size. A1 and A2 risk 0.5 % per trade on one sixth of the capital each, the rankings hold twice the capital, so the sizes of these figures say nothing about quality. *Normalised:* every rule is brought to about 10 % volatility a year with a factor that uses only earlier days. Only this view compares strategies.", "",
          "**Not complete:** 2018 (warm-up, gold and Nasdaq from September), the first year of every rule, 2026 (to 30 December). C10a and C10b start in 2021. 2026 is a used year. Modelled costs.", "",
          "## Implementation status", ""]
    md += table(["Strategy", "Status", "Rules compared here"], [[s, t, ", ".join(short(n) for n in IMPLEMENTATIONS if STRATEGY[n] == s) or "none"] for s, t in STATUS.items()])
    md += ["", "C10f, the volatility-jump rule, is the project's own observation and not one of the 12. On the Nasdaq it was found, so that line proves nothing.", ""]
    md += ["## Net return per year, normalised to 10 % volatility", "", "Compounded, from first to last equity of the year. Empty: not enough history. The largest factor shows how much a rule had to be enlarged.", ""]
    whole = {n: norm[n].dropna() for n in IMPLEMENTATIONS}
    md += table(["Rule", *map(str, years), "Median factor"], [[short(n), *("" if (n, y) not in cell.index or get(n, y, "normalised_days") < 20 else f(get(n, y, "normalised_return"), "+.1%") for y in years), f(factor[n].median(), ".1f")] for n in IMPLEMENTATIONS])
    md += ["", "## Net return per year, native size (gross in brackets)", ""]
    md += table(["Rule", *map(str, years)], [[short(n), *("" if (n, y) not in cell.index else f"{get(n, y, 'native_return'):+.1%} ({get(n, y, 'native_gross_return'):+.1%})" for y in years)] for n in IMPLEMENTATIONS])
    md += ["", "## All years together, normalised, to 31 December 2025", "", "Four separate views, no overall ranking. 95 % interval: arithmetic mean a year. Positive years: complete years only.", ""]
    rows = []
    for n in IMPLEMENTATIONS:
        r = whole[n][:"2025"]
        c, (m, lo, hi) = curve_metrics(r), yearly_interval(r)
        yy = [get(n, y, "normalised_return") for y in years if (n, y) in cell.index and get(n, y, "normalised_days") > 240 and y < 2026]
        z = whole[n]["2026":]
        rows.append([short(n), str(r.index[0].date()), f(c["per_year"], "+.1%"), f"{lo:+.1%} to {hi:+.1%}", f(c["sharpe"], "+.2f"), f(c["sortino"], "+.2f"), f(c["max_drawdown"], ".0%"), f(c["recovery"], "+.2f"), f"{sum(v > 0 for v in yy)} of {len(yy)}", f(np.std(yy), ".1%") if yy else "n/a", f(curve_metrics(z)["return"], "+.1%"), f(curve_metrics(z)["sharpe"], "+.2f")])
    md += table(["Rule", "From", "Return a year, compounded", "95 % interval", "Sharpe", "Sortino", "Largest drawdown", "Recovery", "Positive years", "Spread of the years", "2026 return", "2026 Sharpe"], rows)
    md += ["", "## Leaders and last places per year (normalised)", "", "Best three and worst rule by return, best by Sharpe ratio, smallest drawdown. Rules with fewer than 10 days with a result in the year are left out: a rule that does not trade has no drawdown.", ""]
    rows = []
    for y in years:
        x = a[(a.year == y) & (a.normalised_days >= 60) & (a.normalised_active_days >= 10)].set_index("implementation")
        if len(x) < 3:
            continue
        t = x.normalised_return.sort_values(ascending=False)
        name = lambda k, v, s: f"{short(k)} {v:{s}}"
        rows.append([str(y), str(len(x)), "; ".join(name(k, v, "+.1%") for k, v in t[:3].items()), name(t.index[-1], t.iloc[-1], "+.1%"), name(x.normalised_sharpe.idxmax(), x.normalised_sharpe.max(), "+.2f"), name(x.normalised_max_drawdown.idxmin(), x.normalised_max_drawdown.min(), ".1%"), f"{(t > 0).sum()} of {len(t)}"])
    md += table(["Year", "Rules", "Best three", "Worst", "Best Sharpe", "Smallest drawdown", "Rules above zero"], rows)
    md += ["", "The place of a rule changes strongly from year to year: rank correlation between neighbouring years " + ", ".join(f"{y}/{y + 1} {rank_corr(a, y):+.2f}" for y in range(2019, 2026)) + ". Near zero means last year's leader says nothing about the next.", ""]
    md += ["## Strongest and weakest year of every rule (native, complete years and 2026)", ""]
    rows = []
    for n in IMPLEMENTATIONS:
        x = a[(a.implementation == n) & (a.native_active_days >= 10)].set_index("year").native_return
        rows.append([short(n), f"{x.idxmax()}: {x.max():+.1%}", f"{x.idxmin()}: {x.min():+.1%}"])
    md += table(["Rule", "Strongest", "Weakest"], rows)
    md += ["", "## Trades, sides and costs per year", "", "Events: trades, or rebalancing periods for A3 and C10 a to e, or evenings for C10f. Costs as a share of the gross return only where the gross return is positive; above 100 % means costs took more than everything that was earned.", ""]
    md += table(["Rule", *map(str, years)], [[short(n), *("" if (n, y) not in cell.index or not get(n, y, "events") else f"{int(get(n, y, 'events'))}, {get(n, y, 'win_rate'):.0%} won, costs {'n/a' if get(n, y, 'costs_share_of_gross') != get(n, y, 'costs_share_of_gross') else format(get(n, y, 'costs_share_of_gross'), '.0%')}" for y in years)] for n in IMPLEMENTATIONS])
    md += ["", "Profit factor, expectancy, average win and loss, holding time, bought and sold side per year: `results/m5_annual.csv`.", ""]
    open("docs/results/M5_BENCHMARK.md", "w", encoding="utf-8", newline="\n").write("\n".join(md))


def rank_corr(a, y):
    p = a[a.normalised_active_days >= 10].pivot(index="implementation", columns="year", values="normalised_return")
    x = p[[y, y + 1]].dropna()
    return x.corr("spearman").iloc[0, 1]


if __name__ == "__main__":
    main()
