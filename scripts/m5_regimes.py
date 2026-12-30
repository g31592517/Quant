"""Phase 3B, step 3: results by market regime. Usage: m5_regimes.py. Writes results/m5_regimes.csv, m5_regime_states.csv, docs/results/M5_REGIMES.md."""
import numpy as np
import pandas as pd
from scipy.stats import norm

from hqte.experiments import commit, log
from hqte.portfolio.analysis import ANNUAL, curve_metrics, event_metrics, yearly_interval
from hqte.portfolio.regimes import DIMENSIONS, known_before, scores, universe_regimes
from hqte.stats.metrics import benjamini_hochberg
from scripts.m5_benchmark import short
from scripts.m5_dataset import A1, A2, A3, IMPLEMENTATIONS, JUMP, PAIRS, SIX, STRATEGY, calendar, day_table, loaded
from scripts.m5_gaps import events_of, f, table
from scripts.run_jump import NEW
from scripts.run_ranking import CURRENCIES

PAIR_MARKETS = ("USA100", "USA500", "USA30", "GER40", "FRA40", "UK100", "EURUSD.Z", "GBPUSD.Z", "AUDUSD.Z", "NZDUSD.Z", "XAUUSD", "XAGUSD", "UKOIL.S", "USOIL.S")
UNIVERSES = {"six markets": SIX, "currencies": CURRENCIES, "pair markets": PAIR_MARKETS, "two US indices": ("USA100", "USA500"), "five indices": NEW, "Nasdaq": ("USA100",)}
STATES = [(d, s) for d, names in DIMENSIONS.items() for s in names]


def universe(n):
    return "six markets" if n in A1 | A2 else "pair markets" if n in PAIRS else "five indices" if n == "C10f five indices" else "Nasdaq" if n in JUMP else "two US indices" if n.startswith("C10e") else "currencies"


def states():
    s = {m: scores(day_table(m)) for m in dict.fromkeys(x for u in UNIVERSES.values() for x in u)}
    return {k: universe_regimes({m: s[m] for m in u}, calendar()) for k, u in UNIVERSES.items()}


def difference(r, inside, lags=10):
    """Mean inside minus mean outside with a Newey-West error."""
    X = np.column_stack([np.ones(len(r)), inside.astype(float)])
    if X[:, 1].sum() < 30 or (1 - X[:, 1]).sum() < 30 or r.std() == 0:
        return np.nan, np.nan
    A = np.linalg.inv(X.T @ X)
    b = A @ X.T @ r
    u = X * (r - X @ b)[:, None]
    S = u.T @ u + sum((1 - k / (lags + 1)) * (u[k:].T @ u[:-k] + u[:-k].T @ u[k:]) for k in range(1, lags + 1))
    t = b[1] / np.sqrt((A @ S @ A)[1, 1])
    return b[1] * ANNUAL, float(2 * norm.sf(abs(t)))


def main():
    log([{"id": "M5-regimes", "purpose": "conditional results", "tests": len(IMPLEMENTATIONS) * len(STATES), "code": commit(), "status": "started"}])
    net, gross, ev, _ = loaded()
    S = states()
    pd.concat({k: v for k, v in S.items()}, names=["universe"]).to_csv("results/m5_regime_states.csv", lineterminator="\n")
    ends = day_table("EURUSD.Z").closed_at.to_numpy("int64")
    rows = []
    for n in IMPLEMENTATIONS:
        reg, r = S[universe(n)], net[n].dropna()
        r = r[r.index >= r.index[np.flatnonzero(r.to_numpy() != 0)[0]]]
        now = known_before(reg).reindex(r.index)
        e = pd.concat([events_of(ev, n, b, net, gross) for b in ("seen", "holdout")])
        if "decided_at" in e:
            k = np.searchsorted(ends, e.decided_at.to_numpy("int64"), side="right") - 1
        else:                               # C10f: an evening is dated by the day of its result
            k = calendar().searchsorted(e.opened) - 1
        at = reg.iloc[np.clip(k, 0, None)].reset_index(drop=True)
        for d, s in STATES:
            inside, known = (now[d] == s).to_numpy(), now[d].notna().to_numpy()
            old = r.index < "2026"
            x, z = r[inside & old], r[inside & ~old]
            q, m = curve_metrics(x), event_metrics(e[((at[d] == s).to_numpy()) & (e.opened < "2026").to_numpy()])
            diff, p = difference(r[known & old].to_numpy(), inside[known & old])
            years = {}
            for y in range(2018, 2026):
                a, b = r[inside & (r.index.year == y)], r[known & ~inside & (r.index.year == y)]
                if min(len(a), len(b)) >= 20 and (a != 0).any():
                    years[y] = a.mean() - b.mean()
            mean, lo, hi = yearly_interval(x) if len(x) > 30 and x.std() > 0 else (np.nan,) * 3
            out = r[known & ~inside & ~old]
            agree = np.mean([np.sign(v) == np.sign(diff) for v in years.values()]) if years and diff == diff else np.nan
            rows.append({"implementation": n, "strategy": STRATEGY[n], "universe": universe(n), "dimension": d, "state": s, "days": len(x), "active_days": int((x != 0).sum()), "active_years": int(sum((x[x.index.year == y] != 0).any() for y in range(2018, 2026))),
                         "events": m["events"], "win_rate": m.get("win_rate"), "profit_factor": m.get("profit_factor"), "expectancy": m.get("expectancy"), "sum": x.sum(), "mean_year": mean, "low": lo, "high": hi, "sharpe": q["sharpe"], "max_drawdown": q["max_drawdown"],
                         "difference_year": diff, "p": p, "years": len(years), "years_agree": agree, "days_2026": len(z), "mean_year_2026": z.mean() * ANNUAL if len(z) else np.nan, "difference_2026": (z.mean() - out.mean()) * ANNUAL if len(z) >= 20 and len(out) >= 20 else np.nan})
    x = pd.DataFrame(rows)
    x["enough"] = (x.active_days >= 120) & (x.active_years >= 3)
    x["passes"] = False
    x.loc[x.enough, "passes"] = benjamini_hochberg(x.p[x.enough])
    x["repeated"] = (x.years_agree >= 2 / 3) & (np.sign(x.difference_2026) == np.sign(x.difference_year))
    x["strength"] = x.enough & x.passes & x.repeated & (x.mean_year > 0) & (x.difference_year > 0)
    x.to_csv("results/m5_regimes.csv", index=False, float_format="%.6g", lineterminator="\n")
    report(x, S)
    log([{"id": "M5-regimes", "status": "done", "enough": int(x.enough.sum()), "passes": int(x.passes.sum()), "strength": int(x.strength.sum())}])


def report(x, S):
    md = ["# Phase 3B: results by market regime", "", "Generated by `scripts/m5_regimes.py`; definitions in [M5_3B_PROTOCOL](../M5_3B_PROTOCOL.md), section 5. All figures of every cell: `results/m5_regimes.csv`. Native size, after costs. A day's result is compared with the state known at the close **before** it. To 31 December 2025; 2026 only as a check.", "",
          "The four dimensions are separate. A day is, for example, *trending* and *high volatility* and *contraction* at the same time; it is counted in each.", "",
          "## How often each state occurred", ""]
    md += table(["Markets", *(s for _, s in STATES)], [[k, *(f((v[d].dropna() == s).mean(), ".0%") for d, s in STATES)] for k, v in S.items()])
    md += ["", "## Strategy against regime: Sharpe ratio inside the state", "", "Small print of a cell: number of events. In brackets: fewer than 120 days with a position or fewer than 3 years, **no conclusion allowed**. \\*: the difference to all other days passes the corrected test.", ""]
    cell = x.set_index(["implementation", "dimension", "state"])
    def show(n, d, s):
        c = cell.loc[(n, d, s)]
        t = f"{f(c.sharpe, '+.2f')}{' \\*' if c.passes else ''}, {c.events}"
        return t if c.enough else f"({t})"
    md += table(["Rule", *(s for _, s in STATES)], [[short(n), *(show(n, d, s) for d, s in STATES)] for n in IMPLEMENTATIONS])
    e = x[x.enough]
    md += ["", f"**Tests:** {len(x)} cells, {len(e)} with enough data, {int((e.p < 0.05).sum())} with p below 0.05 ({0.05 * len(e):.0f} expected by chance), **{int(e.passes.sum())} pass** after correction, {int(e.strength.sum())} count as a conditional strength. Trending and ranging are each other's mirror and appear twice; the cells of one strategy overlap strongly.", ""]
    md += ["## Cells that pass the corrected test or have p below 0.05", "", "Difference: yearly result inside the state minus all other days. Repeated: same direction in at least two thirds of the years and in 2026.", ""]
    y = e[(e.p < 0.05) | e.passes].sort_values("p")
    md += table(["Rule", "State", "Days", "Events", "Result a year inside", "95 % interval", "Difference", "p", "Years with the same direction", "2026 difference", "Passes", "Repeated", "Meaning"],
                [[short(c.implementation), c.state, str(c.days), str(c.events), f(c.mean_year, "+.1%"), f"{c.low:+.1%} to {c.high:+.1%}", f(c.difference_year, "+.1%"), f(c.p, ".4f"), f"{c.years_agree:.0%} of {c.years}", f(c.difference_2026, "+.1%"), "**yes**" if c.passes else "no", "yes" if c.repeated else "no",
                  "conditional strength" if c.strength else "loses less there" if c.difference_year > 0 and c.mean_year <= 0 else "gains there" if c.difference_year > 0 else "worse there"] for c in y.itertuples()])
    md += ["", "## Net result a year inside each state (native size)", ""]
    md += table(["Rule", *(s for _, s in STATES)], [[short(n), *(f(cell.loc[(n, d, s)].mean_year, "+.1%") if cell.loc[(n, d, s)].enough else "too few" for d, s in STATES)] for n in IMPLEMENTATIONS])
    md += ["", "Win rate, profit factor, expectancy and drawdown inside every state: `results/m5_regimes.csv`. The state of every day: `results/m5_regime_states.csv`.", ""]
    open("docs/results/M5_REGIMES.md", "w", encoding="utf-8", newline="\n").write("\n".join(md))


if __name__ == "__main__":
    main()
