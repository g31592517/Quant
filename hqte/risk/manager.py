"""Central risk manager: one per account, for all strategies on it. It knows nothing about signals and only reduces or refuses.

Used by the account simulation and by the execution layer alike. Equity may be given in any unit as long as it is always the
same. A reached limit is stored and survives a restart; only a new day, a new week or an authorised review lifts it.
"""
from __future__ import annotations

import json
import os
import tomllib
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np

CONFIG = Path(__file__).resolve().parents[2] / "config" / "risk_profiles.toml"
DAY, NO_LIMIT = 86400, 1e18
TOUCH = 1 + 1e-12         # a limit that is reached exactly counts as reached, whatever the last binary digit says


def config(path=CONFIG) -> dict:
    return tomllib.loads(Path(path).read_text(encoding="utf-8"))


@dataclass(frozen=True)
class Profile:
    key: str
    name: str
    risk_per_setup: float
    open_risk: float
    daily_loss: float
    weekly_loss: float
    drawdown: float

    def __post_init__(self):
        if not 0 < self.risk_per_setup <= self.open_risk < 1:
            raise ValueError("risk per setup must be above zero and not above the combined open risk")
        if min(self.daily_loss, self.weekly_loss, self.drawdown) <= 0:
            raise ValueError("limits must be above zero")


def profiles(path=CONFIG) -> dict[str, Profile]:
    return {k: Profile(k, **v) for k, v in config(path)["profiles"].items()}


@dataclass
class Decision:
    status: str               # approved, reduced, refused
    budget: float             # money this setup may lose by plan
    reason: str = ""


@dataclass
class State:
    peak: float = 0.0
    equity: float = 0.0
    day: int = -1
    day_start: float = 0.0
    day_hit: bool = False
    week: int = -1
    week_start: float = 0.0
    week_hit: bool = False
    drawdown_hit_at: int | None = None       # server seconds
    emergency_stop: str = ""
    open: dict = field(default_factory=dict)  # setup id -> strategy, risk, margin, exposure per symbol
    day_hits: int = 0
    week_hits: int = 0
    drawdown_hits: int = 0
    worst_fall: float = 0.0
    reviews: list = field(default_factory=list)


def week_of(day):
    """Weeks start on Monday; day 0 (1 January 1970) was a Thursday."""
    return (day + 3) // 7


class RiskManager:
    def __init__(self, profile: Profile, equity: float, rules: dict | None = None, shares: dict[str, float] | None = None, path: str | Path | None = None, limits=True):
        """`shares`: part of the combined open risk each strategy may use; None = one strategy may use all of it.
        `path`: state file. An existing one is continued, never overwritten with a fresh start. `limits`: False only for the comparison without account limits."""
        self.profile, self.rules, self.shares, self.limits = profile, rules or config()["rules"], shares, limits
        self.path = Path(path) if path else None
        self.state = State(peak=equity, equity=equity, day_start=equity, week_start=equity)
        if self.path and self.path.exists():
            d = json.loads(self.path.read_text(encoding="utf-8"))
            if d["profile"] != asdict(profile):
                raise ValueError("the state file belongs to another profile; a change of profile needs a review")
            self.state = State(**d["state"])

    # ------------------------------------------------------------ equity

    def observe(self, server_s, equity) -> None:
        """Equity (closed and floating) at one or many moments in server seconds, in order."""
        t, e, s = np.atleast_1d(np.asarray(server_s, "int64")), np.atleast_1d(np.asarray(equity, float)), self.state
        if not len(t):
            return
        before = np.concatenate([[s.equity], e[:-1]])
        for unit, limit in (("day", self.profile.daily_loss), ("week", self.profile.weekly_loss)):
            k = t // DAY if unit == "day" else week_of(t // DAY)
            first = np.flatnonzero(np.append(k[0] != getattr(s, unit), k[1:] != k[:-1]))       # first look in every new day or week
            begin = np.concatenate([[getattr(s, unit + "_start")], before[first]])              # it starts with the last equity known before
            part = np.searchsorted(first, np.arange(len(t)), side="right")
            low = e <= begin[part] * (1 - limit) * TOUCH
            hit = np.zeros(len(begin), bool)
            np.logical_or.at(hit, part, low)
            old = getattr(s, unit + "_hit")
            setattr(s, unit + "_hits", getattr(s, unit + "_hits") + int(hit.sum()) - int(hit[0] and old))
            hit[0] |= old
            setattr(s, unit, int(k[-1])), setattr(s, unit + "_start", float(begin[part[-1]])), setattr(s, unit + "_hit", bool(hit[part[-1]]))
        top = np.maximum.accumulate(np.maximum(e, s.peak))
        fall = 1 - e / top
        s.worst_fall = max(s.worst_fall, float(fall.max()))
        out = e <= top * (1 - self.profile.drawdown) * TOUCH
        if s.drawdown_hit_at is None and self.limits and out.any():
            s.drawdown_hit_at = int(t[np.argmax(out)])
            s.drawdown_hits += 1
        s.peak, s.equity = float(top[-1]), float(e[-1])
        self.save()

    # ------------------------------------------------------------ new risk

    def open_risk(self, strategy: str | None = None) -> float:
        return sum(x["risk"] for x in self.state.open.values() if strategy in (None, x["strategy"]))

    def blocked(self) -> str:
        s = self.state
        if s.emergency_stop:
            return "emergency stop"
        if not self.limits:
            return ""
        return "largest fall reached" if s.drawdown_hit_at is not None else "weekly limit" if s.week_hit else "daily limit" if s.day_hit else ""

    def approve(self, setup_id: str, strategy: str, factor: float = 1.0, share: float = 1.0) -> Decision:
        """`factor`: reduction of an experiment; `share`: part of one parent setup when several books share it. Neither may exceed 1."""
        if not (0 <= factor <= 1 and 0 < share <= 1):
            raise ValueError("risk is never raised")
        why = self.blocked()
        if why:
            return Decision("refused", 0.0, why)
        if setup_id in self.state.open:
            return Decision("refused", 0.0, "duplicate setup")
        if len(self.state.open) >= self.rules["max_setups"]:
            return Decision("refused", 0.0, "too many setups")
        e, p = self.state.equity, self.profile
        want = e * p.risk_per_setup * factor * share
        if want <= 0:
            return Decision("refused", 0.0, "no risk allowed")
        room = NO_LIMIT
        if self.limits:
            room = e * p.open_risk - self.open_risk()
            if self.shares is not None:
                room = min(room, e * p.open_risk * self.shares.get(strategy, 0.0) - self.open_risk(strategy))
        if room < want * self.rules["min_reduced_share"]:
            return Decision("refused", 0.0, "open risk used up")
        return Decision("approved", want) if room >= want * (1 - 1e-9) else Decision("reduced", room, "reduced to the open risk left")

    def margin_left(self) -> float:
        return self.state.equity * self.rules["max_margin_share"] - sum(x["margin"] for x in self.state.open.values())

    def opened(self, setup_id: str, strategy: str, risk: float, margin: float = 0.0, exposure: dict[str, float] | None = None) -> None:
        self.state.open[setup_id] = {"strategy": strategy, "risk": risk, "margin": margin, "exposure": exposure or {}}
        self.save()

    def closed(self, setup_id: str) -> None:
        self.state.open.pop(setup_id, None)
        self.save()

    # ------------------------------------------------------------ exposure

    def exposure(self) -> dict:
        """Gross and net value per market and per currency, all strategies together."""
        net, cur, gross = {}, {}, 0.0
        for x in self.state.open.values():
            for s, v in x["exposure"].items():
                net[s] = net.get(s, 0.0) + v
                gross += abs(v)
                for c, w in currencies(s).items():
                    cur[c] = cur.get(c, 0.0) + w * v
        return {"gross": gross, "net": net, "currency": cur}

    # ------------------------------------------------------------ switches

    def stop(self, reason: str) -> None:
        self.state.emergency_stop = reason or "stopped"
        self.save()

    def review(self, authorised_by: str, server_s: int, new_peak: bool = True) -> None:
        """The only way out of the largest fall and of the emergency stop. Needs a name; it is kept."""
        if not authorised_by.strip():
            raise PermissionError("a review needs the name of the person who authorises it")
        s = self.state
        s.reviews.append({"by": authorised_by, "at": int(server_s), "equity": s.equity, "old_peak": s.peak})
        s.drawdown_hit_at, s.emergency_stop = None, ""
        if new_peak:
            s.peak = s.equity
        self.save()

    def save(self) -> None:
        if self.path:
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps({"profile": asdict(self.profile), "state": asdict(self.state)}, indent=1), encoding="utf-8")
            os.replace(tmp, self.path)          # never a half-written file


def currencies(symbol: str) -> dict[str, float]:
    """What one unit of value in a market means in currencies: EURUSD bought = EUR owned, USD owed."""
    s = symbol.split(".")[0]
    if len(s) == 6 and s[:3] != "USA" and (s.startswith("USD") or s.endswith("USD")):
        return {s[:3]: 1.0, s[3:]: -1.0}
    return {s: 1.0}
