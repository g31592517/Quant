"""One virtual account trading a fixed list of setups through the central risk manager.

The setups (signals, entries, exits) are the same for every account. The account only decides how large, or not at all.
Setups offer the fields described in scripts/rp_setups.py.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

import numpy as np

from hqte.risk.manager import DAY, Profile, RiskManager
from hqte.risk.sizing import AccountForm, size
from hqte.stats.metrics import longest


@dataclass(frozen=True)
class Costs:
    spread_x: float = 1.0       # slippage of k spreads per side = spread x (1 + 2k)
    swap_x: float = 1.0
    fee: float = 0.0            # USD per standard lot and round turn, .Z symbols only


@dataclass(frozen=True)
class Policy:
    """At most one of these differs from the default in any experiment."""
    name: str = "base"
    limits: bool = True
    halve_after: int = 0
    halve_to: float = 1.0
    scaled_floor: float = 1.0
    pause_after: int = 0
    pause_days: int = 0
    review_days: int = 0


class Live:
    """An open setup."""
    __slots__ = ("s", "lots", "risk", "open_cost", "swap_x", "at", "budget")

    def __init__(self, s, lots, risk, open_cost, swap_x, budget):
        self.s, self.lots, self.risk, self.open_cost, self.swap_x, self.at, self.budget = s, lots, risk, open_cost, swap_x, 0, budget

    def marks(self, t):
        """Value at moments t: last known hourly value, without the cost of closing."""
        k = np.searchsorted(self.s.hours, t, side="right") - 1
        v = self.lots @ self.s.path + self.swap_x * (self.lots @ self.s.swap)
        return np.where(k >= 0, v[np.maximum(k, 0)] if len(v) else 0.0, 0.0) - self.open_cost


def account(setups, profile: Profile, start: float, form: AccountForm, volumes: dict, rules: dict, server, costs=Costs(), policy=Policy(), shares=None, order=None, margin=lambda s: 0.0025, ledger=False) -> dict:
    """`setups` sorted by opening time. `server`: function from UTC to server seconds. `order`: strategy -> place when several open at once."""
    m = RiskManager(profile, start, rules, shares, limits=policy.limits)
    cash = low_cash = peak_cash = start
    live, last, rows, why = {}, {}, [], Counter()
    results = {}                                  # parent -> [net, gross, planned risk, opened, closed, up, down]
    fall_cash = worst_open = worst_margin = worst_gross = worst_net = planned = 0.0
    paid = Counter()
    lost_in_row, pause_until, orders, legs, accepted = 0, -1, 0, 0, 0
    clock = setups[0].opened if setups else 0

    def look(until):
        """Equity at every hour up to `until`."""
        nonlocal clock
        if live:
            h = [x.s.hours[np.searchsorted(x.s.hours, clock, side="right"): np.searchsorted(x.s.hours, until, side="right")] for x in live.values()]
            t = np.unique(np.concatenate(h)) if len(h) > 1 else h[0]
            if len(t):
                m.observe(server(t), cash + sum(x.marks(t) for x in live.values()))
        clock = until

    def close(x):
        nonlocal cash, peak_cash, fall_cash, lost_in_row, pause_until
        s = x.s
        k = costs.spread_x * (x.lots @ s.close_cost) + fees(s, x.lots) / 2
        gross, swap = float(x.lots @ s.gross), costs.swap_x * float(x.lots @ s.swap_all)
        net = gross + swap - x.open_cost - k
        cash += net
        paid["spread"] -= costs.spread_x * float(x.lots @ (s.close_cost + s.open_cost))
        paid["swap"] += swap
        paid["commission"] -= fees(s, x.lots)
        peak_cash = max(peak_cash, cash)
        fall_cash = max(fall_cash, 1 - cash / peak_cash)
        v = x.lots @ s.path + costs.swap_x * (x.lots @ s.swap) if len(s.hours) else np.zeros(1)
        r = results.setdefault(s.parent, [0.0, 0.0, 0.0, s.opened, s.closed, 0.0, 0.0])
        r[0] += net
        r[1] += gross
        r[2] += x.risk
        r[4] = max(r[4], s.closed)
        r[5] += max(0.0, float(v.max())) if len(v) else 0.0
        r[6] += min(0.0, float(v.min())) if len(v) else 0.0
        m.closed(s.id)
        last[s.rule] = (s, x.lots) if s.rolls else None
        if r[0] <= 0:
            lost_in_row += 1
        else:
            lost_in_row = 0
        if policy.pause_after and lost_in_row >= policy.pause_after:
            pause_until, lost_in_row = int(server(np.array([s.closed]))[0]) + policy.pause_days * DAY, 0
        if ledger:
            rows.append(dict(id=s.id, parent=s.parent, strategy=s.strategy, rule=s.rule, instruments="/".join(s.symbols), signal=s.decided, opened=s.opened, closed=s.closed, entry=s.entry, exit=s.exit, risk_kind=s.kind, budget=x.budget, planned_risk=x.risk,
                             child_orders=";".join(f"{s.id}#{i}:{'buy' if d > 0 else 'sell'} {q:.6g} {y}" for i, (y, d, q) in enumerate(zip(s.symbols, s.side, x.lots))), gross=gross, swap=swap, spread=-(x.open_cost + k - fees(s, x.lots)), commission=-fees(s, x.lots), net=net, r_net=net / x.risk, r_gross=gross / x.risk, equity_after=cash, status="closed", reason=""))
        m.observe(server(np.array([s.closed])), cash + sum(y.marks(np.array([s.closed])) for q, y in live.items() if y is not x))

    def fees(s, lots):
        return costs.fee * sum(q for q, y in zip(lots, s.symbols) if y.endswith(".Z")) if costs.fee else 0.0

    def finish(until):
        while live:
            x = min(live.values(), key=lambda q: q.s.closed)
            if x.s.closed > until:
                break
            look(x.s.closed)
            close(x)
            del live[x.s.id]
        look(until)

    queue = sorted(setups, key=lambda s: (s.opened, (order or {}).get(s.strategy, 0), s.id))
    for s in queue:
        finish(s.opened)
        now = int(server(np.array([s.opened]))[0])
        m.observe(now, cash + sum(x.marks(np.array([s.opened])) for x in live.values()))
        if policy.review_days and m.state.drawdown_hit_at is not None and now >= m.state.drawdown_hit_at + policy.review_days * DAY:
            m.review("assumed review of the experiment", now)
        factor = 1.0
        if policy.halve_after and lost_in_row >= policy.halve_after:
            factor = policy.halve_to
        if policy.scaled_floor < 1:
            factor = 1 - (1 - policy.scaled_floor) * min(1.0, (1 - m.state.equity / m.state.peak) / profile.drawdown)
        d = m.approve(s.id, s.strategy, max(0.0, factor), s.share)
        reason = d.reason if d.status == "refused" else "pause after losses" if now < pause_until else ""
        if not reason:
            z = size(d.budget, s.lots1, s.basis, [form.volume(volumes[y]) for y in s.symbols], rules["max_ratio_error"])
            reason = z.reason
        if not reason:
            need = float(sum(q * v * margin(y) for q, v, y in zip(z.lots, s.value, s.symbols)))
            if need > m.margin_left():
                reason = "margin"
        if reason:
            why[reason] += 1
            if ledger:
                rows.append(dict(id=s.id, parent=s.parent, strategy=s.strategy, rule=s.rule, instruments="/".join(s.symbols), signal=s.decided, opened=s.opened, closed=None, entry=s.entry, exit=s.exit, risk_kind=s.kind, budget=d.budget, planned_risk=None, equity_after=cash, status="rejected", reason=reason))
            continue
        if d.status == "reduced":
            why["(reduced, still opened)"] += 1
        saved, old = 0.0, last.get(s.rule)
        traded = np.ones(len(z.lots), bool)
        if s.rolls and old and old[0].closed == s.opened:          # continuing legs trade only the difference: give back what both sides booked
            before = {(y, k): i for i, (y, k) in enumerate(zip(old[0].symbols, old[0].side))}
            for i, (y, k) in enumerate(zip(s.symbols, s.side)):
                if (y, k) in before:
                    q = min(z.lots[i], old[1][before[y, k]])
                    saved += q * (s.open_cost[i] + old[0].close_cost[before[y, k]]) * costs.spread_x
                    traded[i] = z.lots[i] != old[1][before[y, k]]
        x = Live(s, z.lots, z.risk, costs.spread_x * float(z.lots @ s.open_cost) - saved + fees(s, z.lots) / 2, costs.swap_x, d.budget)
        paid["spread"] += saved
        live[s.id] = x
        m.opened(s.id, s.strategy, z.risk, need, dict(zip(s.symbols, z.lots * s.value * s.side)))
        orders += int(traded.sum())
        legs += len(z.lots)
        accepted += 1
        planned += z.risk / m.state.equity
        e = m.exposure()
        worst_open = max(worst_open, m.open_risk() / m.state.equity)
        worst_gross = max(worst_gross, e["gross"] / m.state.equity)
        worst_net = max(worst_net, max(abs(v) for v in e["net"].values()) / m.state.equity)
        worst_margin = max(worst_margin, sum(q["margin"] for q in m.state.open.values()) / m.state.equity)
    finish(10**11)
    n, st = np.array([r[0] for r in results.values()]), m.state
    R = np.array([[r[0] / r[2], r[1] / r[2], r[5] / r[2], r[6] / r[2], (r[4] - r[3]) / 86400] for r in results.values()]) if len(n) else np.full((1, 5), np.nan)
    w, l = n[n > 0], n[n <= 0]
    years = max((queue[-1].closed - queue[0].opened) / (365.25 * DAY), 0.1) if queue else 0.1
    out = {"start": start, "end": cash, "net": cash - start, "return": cash / start - 1, "per_year": (max(cash, 0) / start) ** (1 / years) - 1, "drawdown_equity": st.worst_fall, "drawdown_balance": fall_cash, "signals": len({s.parent for s in setups}), "setups": len(n), "orders": orders, "legs": legs,
           "wins": len(w), "losses": len(l), "win_rate": len(w) / len(n) if len(n) else np.nan, "avg_win": w.mean() if len(w) else np.nan, "avg_loss": l.mean() if len(l) else np.nan, "profit_factor": w.sum() / -l.sum() if l.sum() < 0 else np.nan, "expectancy": n.mean() if len(n) else np.nan,
           "r_net": R[:, 0].mean(), "r_gross": R[:, 1].mean(), "mfe_r": R[:, 2].mean(), "mae_r": R[:, 3].mean(), "days_held": R[:, 4].mean(), "worst_r": R[:, 0].min(), "beyond_1r": float((R[:, 0] < -1.05).mean()) if len(n) else np.nan, "wins_in_a_row": longest(n > 0), "losses_in_a_row": longest(n <= 0),
           "planned_risk": planned / accepted if accepted else np.nan, "open_risk_max": worst_open, "gross_max": worst_gross, "net_max": worst_net, "margin_max": worst_margin, "day_hits": st.day_hits, "week_hits": st.week_hits, "drawdown_hits": st.drawdown_hits, "closed_since": st.drawdown_hit_at,
           "spread": paid["spread"], "swap": paid["swap"], "commission": paid["commission"], "rejected": sum(v for k, v in why.items() if k[0] != "("), "reasons": dict(why), "partial_fills": 0}
    if ledger:
        out["ledger"] = rows
    return out
