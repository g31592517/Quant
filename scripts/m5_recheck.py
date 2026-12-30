"""Phase 3B: key figures again, with code written separately (plain loops, no hqte.portfolio, no m5 modules). Usage: m5_recheck.py

Starts from the raw result files of the single tests and prints both values and the largest difference.
"""
import json
from datetime import date, timedelta
from math import sqrt

import numpy as np
import pandas as pd

J = lambda p: json.load(open(p, encoding="utf-8"))
SIX = ("XAUUSD", "USA100", "EURUSD.Z", "GBPUSD.Z", "USDJPY.Z", "USDCAD.Z")
bad = []


def compare(name, mine, theirs, tol=1e-6):
    d = abs(mine - theirs)
    bad.extend([name] if d > tol else [])
    print(f"{name:58s} {mine:+.6f} {theirs:+.6f} {'ok' if d <= tol else 'DIFFERENT'}")


def mean_of(columns):
    """Mean over the series that have a value on a day."""
    out = {}
    for c in columns:
        for d, v in c.items():
            out.setdefault(d, []).append(v)
    return {d: sum(v) / len(v) for d, v in out.items()}


def glued(kind):
    a, b = kind("seen"), kind("holdout")
    return a | {d: v for d, v in b.items() if d > max(a)}


def trend(tag, config):
    return mean_of([glued(lambda b: next(r["daily"] for r in J(f"results/{tag}_{b}_{s}.json") if r["config"] == config)) for s in SIX])


def pairs(k):
    return glued(lambda b: mean_of(J(f"results/pairs_{b}_{k}.json")["daily"]["net"].values()))


def ranking(n):
    return glued(lambda b: J(f"results/ranking_{b}.json")[n]["daily"]["net"])


def jump(b):
    x = J(f"results/jump_{b}.json")
    return mean_of([x[s]["daily"]["net"] for s in ("USA500", "USA30", "GER40", "FRA40", "UK100")])


def on_calendar(x, days):
    """Results of other days are compounded into the next calendar day."""
    first, out, carry = min(x), {}, 1.0
    keys = sorted(x)
    i = 0
    for d in days:
        while i < len(keys) and keys[i] <= d:
            carry *= 1 + x[keys[i]]
            i += 1
        if d >= first:
            out[d] = carry - 1
            carry = 1.0
    return out


def average(list_of):
    days = set.intersection(*(set(x) for x in list_of))
    return {d: sum(x[d] for x in list_of) / len(list_of) for d in days}


def sharpe(v):
    m = sum(v) / len(v)
    return m / sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1)) * sqrt(252)


def main():
    eur = pd.read_parquet("data/cache/D1_EURUSD.Z.parquet")
    days = [str(d.date()) for d in eur.day]
    raw = {"A1": trend("a1", "TSMOM 12/1"), "A3": ranking("A3 MOM 1/1"), "B5": pairs(0), "B7": pairs(2), "C10": ranking("C10a monthly residual"), "C10f": glued(jump)}
    raw = {k: on_calendar(v, days) for k, v in raw.items()}
    raw["A2"] = average([on_calendar(trend("a2", c), days) for c in ("SMA 20/100", "SMA 50/200", "Donchian 20/10", "Donchian 55/20")])
    raw["B6"] = average([on_calendar(pairs(k), days) for k in (6, 7, 8)])
    order = ("A1", "A2", "A3", "B5", "B6", "B7", "C10", "C10f")

    table = pd.read_csv("results/m5_returns.csv", index_col=[0, 1])
    for k, n in {"A1": "A1 12 months", "A3": "A3 1 month", "B5": "B5 cointegration", "B7": "B7 Kalman, fitted speed", "C10": "C10a monthly residual", "C10f": "C10f five indices"}.items():
        s = table.loc["net"][n].dropna()
        worst = max(abs(raw[k][d] - v) for d, v in s.items())
        compare(f"{k}: largest difference of a day", worst, 0.0, 2e-8)

    annual = pd.read_csv("results/m5_annual.csv").set_index(["implementation", "year"])
    for n, k, y in (("A3 1 month", "A3", 2022), ("C10f five indices", "C10f", 2025), ("B5 cointegration", "B5", 2024), ("A1 12 months", "A1", 2023)):
        e = peak = 1.0
        worst = 0.0
        for d in days:
            if d[:4] == str(y):
                e *= 1 + raw[k][d]
                peak = max(peak, e)
                worst = max(worst, 1 - e / peak)
        compare(f"{n} {y}: return", e - 1, annual.native_return[n, y])
        compare(f"{n} {y}: drawdown", worst, annual.native_max_drawdown[n, y])

    # equal risk portfolio with limits and resizing cost, day by day; positions from the stored table, spreads from the stored list
    J5, port = J("results/m5_portfolios.json"), pd.read_csv("results/m5_portfolio_returns.csv", index_col=0)
    half, x = J("results/m5_half_spread.json"), pd.read_parquet("data/cache/m5_exposure.parquet")
    rules = {"A1 12 months": "A1", "A3 1 month": "A3", "B5 cointegration": "B5", "B7 Kalman, fitted speed": "B7", "C10a monthly residual": "C10", "C10f five indices": "C10f", "A2 SMA 20/100": "A2", "A2 SMA 50/200": "A2", "A2 Donchian 20/10": "A2", "A2 Donchian 55/20": "A2",
             "B6 distance": "B6", "B6 cointegration": "B6", "B6 copula": "B6"}
    share, held = {"A2": 0.25, "B6": 1 / 3}, {}
    for t in x[x.implementation.isin(list(rules))].itertuples():
        k = rules[t.implementation]
        book = held.setdefault(str(t.day.date()), {}).setdefault(k, {})
        book[t.market] = book.get(t.market, 0.0) + t.weight * share.get(k, 1.0)
    for name, group in (("S7 ER", order[:7]), ("S8 ER", order)):
        factor, res, month, last = {}, {}, None, dict.fromkeys(group, 0.0)
        for i, d in enumerate(days):
            if d[:7] != month:
                month, factor = d[:7], {}
                for k in group:
                    past = [raw[k][q] for q in days[:i] if q in raw[k]]
                    while past and past[0] == 0:
                        past.pop(0)
                    if len(past) >= 126:
                        m = sum(past) / len(past)
                        factor[k] = 0.10 / (sqrt(sum((v - m) ** 2 for v in past) / (len(past) - 1)) * sqrt(252))
                factor = {k: v / sqrt(len(factor)) for k, v in factor.items()}
            evening = held.get(days[i - 1], {}) if i else {}
            total, market = 0.0, {}
            for k in group:
                for s, w in evening.get(k, {}).items():
                    total += abs(w) * factor.get(k, 0.0)
                    market[s] = market.get(s, 0.0) + w * factor.get(k, 0.0)
            largest = max((abs(v) for v in market.values()), default=0.0)
            less = min(1.0, 6.0 / total if total else 1.0, 1.5 / largest if largest else 1.0)
            res[d] = 0.0
            for k in group:
                now = factor.get(k, 0.0) * less
                res[d] += now * raw[k].get(d, 0.0) - abs(now - last[k]) * sum(abs(w) * half[s] for s, w in evening.get(k, {}).items())
                last[k] = now
        theirs = port[name].dropna()
        compare(f"{name}: largest difference of a day", max(abs(res[d] - v) for d, v in theirs.items()), 0.0, 5e-8)
        compare(f"{name}: Sharpe to 2025", sharpe([res[d] for d in days if "2020" <= d < "2026"]), J5["portfolios"][name]["sharpe"], 1e-5)
    for a, b in (("A1", "A3"), ("A2", "C10f"), ("B5", "B7"), ("A3", "C10")):
        common = [d for d in days if d < "2026" and d in raw[a] and d in raw[b]]
        compare(f"correlation {a}, {b}", float(np.corrcoef([raw[a][d] for d in common], [raw[b][d] for d in common])[0, 1]), J5["two"][f"{a}+{b}"]["relation"]["pearson"], 1e-6)

    # trend state of the six markets, bar by bar
    states = pd.read_csv("results/m5_regime_states.csv")
    states = states[states.universe == "six markets"].set_index("day").trend
    strong = {}
    for s in SIX:
        x = pd.read_parquet(f"data/cache/D1_{s}.parquet")
        h, l, c, day = x.high.tolist(), x.low.tolist(), x.close.tolist(), [str(d.date()) for d in x.day]
        for i in range(100, len(c)):
            tr = [max(h[j], c[j - 1]) - min(l[j], c[j - 1]) for j in range(i - 19, i + 1)]
            strong.setdefault(s, {})[day[i]] = abs(c[i] - sum(c[i - 99: i + 1]) / 100) / (sum(tr) / 20) >= 3
    wrong = tested = 0
    for i in range(300, len(days), 7):
        votes = []
        for s in SIX:
            v = next((strong[s][days[j]] for j in range(i, max(i - 6, 0), -1) if days[j] in strong[s]), None)
            votes += [v] if v is not None else []
        tested += 1
        wrong += ("trending" if sum(votes) >= len(votes) / 2 else "ranging") != states[days[i]]
    compare(f"trend state of the six markets, {tested} days: differences", wrong, 0, 0)

    gaps = J("results/m5_gaps.json")["implementations"]
    t = [x["net"] for x in J("results/pairs_seen_6.json")["trades"]["net"]]
    compare("B6 distance: profit factor", sum(x for x in t if x > 0) / -sum(x for x in t if x <= 0), gaps["B6 distance"]["seen"]["events"]["profit_factor"])
    run = best = 0
    for x in t:
        run = run + 1 if x <= 0 else 0
        best = max(best, run)
    compare("B6 distance: losses in a row", best, gaps["B6 distance"]["seen"]["events"]["losses_in_a_row"], 0)
    v = [raw["C10f"][d] for d in days if d in raw["C10f"] and d < "2026"]
    compare("C10f: Sortino", sum(v) / len(v) / sqrt(sum(min(x, 0) ** 2 for x in v) / len(v)) * sqrt(252), gaps["C10f five indices"]["seen"]["curve"]["sortino"])
    print("\nALL AGREE" if not bad else f"\nDIFFERENT: {bad}")


if __name__ == "__main__":
    main()
