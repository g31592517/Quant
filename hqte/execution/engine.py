"""Execution layer: parent setups, child orders, safe handling of several legs. Works with any broker that offers the small
interface below; the only broker that exists here is the simulated one. No strategy rule lives in this file.

Switched off by default (config/risk_profiles.toml, [execution]). There is no live mode.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Protocol

from hqte.risk.manager import RiskManager


@dataclass
class ChildOrder:
    order_id: str
    symbol: str
    side: int                 # +1 buy, -1 sell
    volume: float
    purpose: str = "open"     # open, close, unwind
    filled: float = 0.0
    price: float = 0.0
    status: str = "new"       # new, filled, partial, failed
    tries: int = 0


@dataclass
class ParentSetup:
    setup_id: str
    strategy: str
    rule: str
    config_hash: str
    signal_at: int
    entry_method: str
    exit_method: str
    risk_budget: float
    planned_risk: float
    risk_kind: str            # stop, limit, estimate
    legs: list                # (symbol, side, volume), hardest to trade first
    stops: dict = field(default_factory=dict)       # symbol -> protective stop, where the strategy has one
    orders: list = field(default_factory=list)
    status: str = "planned"   # planned, open, closed, refused, unwound, unhedged
    reason: str = ""

    def position(self) -> dict[str, float]:
        out = {}
        for o in self.orders:
            out[o.symbol] = round(out.get(o.symbol, 0.0) + o.side * o.filled, 8)
        return {s: v for s, v in out.items() if v}


class Broker(Protocol):
    """In MT5 terms: check = OrderCheck, OrderCalcMargin and OrderCalcProfit; send = OrderSend; positions = PositionsTotal by magic number and comment."""
    def check(self, order: ChildOrder) -> str: ...            # empty = accepted
    def send(self, order: ChildOrder) -> tuple[float, float]: ...   # filled volume, price; 0 = nothing
    def positions(self) -> dict[str, dict[str, float]]: ...   # setup id -> symbol -> signed volume
    def is_demo(self) -> bool: ...


class ExecutionEngine:
    def __init__(self, broker: Broker, risk: RiskManager, settings: dict, log_path: str | Path | None = None):
        self.broker, self.risk, self.settings, self.setups, self.log = broker, risk, settings, {}, []
        self.log_path = Path(log_path) if log_path else None
        if settings["mode"] not in ("simulation", "demo"):
            raise PermissionError("only simulation and demo exist")

    def note(self, what: str, **more) -> None:
        self.log.append({"event": what, **more})
        if self.log_path:
            with self.log_path.open("a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps({"event": what, **more}, default=str) + "\n")

    def _send(self, s: ParentSetup, symbol: str, side: int, volume: float, purpose: str) -> ChildOrder:
        o = ChildOrder(f"{s.setup_id}#{len(s.orders)}", symbol, side, volume, purpose)
        s.orders.append(o)
        while o.tries <= self.settings["retries"] and o.filled < volume - 1e-9:
            o.tries += 1
            part = ChildOrder(o.order_id, symbol, side, round(volume - o.filled, 8), purpose)
            why = self.broker.check(part)
            if why:
                self.note("order rejected", order=o.order_id, symbol=symbol, reason=why)
                break
            got, price = self.broker.send(part)
            if got:
                o.price = (o.price * o.filled + price * got) / (o.filled + got)
                o.filled = round(o.filled + got, 8)
        o.status = "filled" if o.filled >= volume - 1e-9 else "partial" if o.filled else "failed"
        self.note("order", **asdict(o))
        return o

    def open(self, s: ParentSetup) -> ParentSetup:
        """All legs or none. A second leg that cannot be filled closes what is already open."""
        if s.setup_id in self.setups or s.setup_id in self.broker.positions():
            self.note("duplicate refused", setup=s.setup_id)
            return self.setups.get(s.setup_id, s)
        why = "execution is switched off" if not self.settings["enabled"] else "not a demo account" if self.settings["mode"] == "demo" and not self.broker.is_demo() else self.risk.blocked()
        if why or not s.legs:
            s.status, s.reason = "refused", why or "no legs"
            self.note("setup refused", setup=s.setup_id, reason=s.reason)
            return s
        self.setups[s.setup_id] = s
        ratio = 1.0
        for k, (symbol, side, volume) in enumerate(s.legs):
            o = self._send(s, symbol, side, round(volume * ratio, 8), "open")
            if not o.filled:
                return self._unwind(s, f"{symbol} not filled")
            got = o.filled / volume
            if got < ratio - 1e-9 and k:              # an earlier leg is now too large: cut it back to the same share
                for sym, sd, vol in s.legs[:k]:
                    extra = round(abs(s.position().get(sym, 0.0)) - vol * got, 8)
                    if extra > 1e-9 and self._send(s, sym, -sd, extra, "unwind").status != "filled":
                        return self._unwind(s, f"{sym} could not be cut to the hedge")
            ratio = min(ratio, got)
        s.planned_risk *= ratio
        s.status = "open"
        self.risk.opened(s.setup_id, s.strategy, s.planned_risk)
        self.note("setup open", setup=s.setup_id, share=ratio, position=s.position())
        return s

    def _unwind(self, s: ParentSetup, reason: str) -> ParentSetup:
        s.reason = reason
        for symbol, volume in s.position().items():
            self._send(s, symbol, -1 if volume > 0 else 1, abs(volume), "unwind")
        left = s.position()
        s.status = "unhedged" if left else "unwound"
        if left:
            self.risk.opened(s.setup_id, s.strategy, s.planned_risk)       # it keeps counting as open risk
            self.risk.stop(f"unhedged position in {s.setup_id}")
        self.note("setup " + s.status, setup=s.setup_id, reason=reason, position=left)
        return s

    def close(self, setup_id: str, reason: str, emergency: bool = False) -> ParentSetup:
        """`reason` is the strategy's own exit; `emergency` marks an exit forced by risk control. Works also when new risk is blocked."""
        s = self.setups[setup_id]
        for symbol, volume in s.position().items():
            self._send(s, symbol, -1 if volume > 0 else 1, abs(volume), "close")
        left = s.position()
        s.reason = reason
        if left:
            s.status = "unhedged" if len(left) < len(s.legs) else "open"
            self.risk.stop(f"{setup_id} could not be closed completely")
        else:
            s.status = "closed"
            self.risk.closed(setup_id)
        self.note("setup closed" if not left else "close incomplete", setup=setup_id, reason=reason, emergency=emergency, position=left)
        return s

    def reconcile(self) -> list[str]:
        """Compares our book with the broker's. A difference blocks new risk until a person has looked at it."""
        ours = {k: s.position() for k, s in self.setups.items() if s.position()}
        theirs = {k: v for k, v in self.broker.positions().items() if v}
        bad = sorted(k for k in ours.keys() | theirs.keys() if ours.get(k) != theirs.get(k))
        if bad:
            self.risk.stop("book differs from the broker: " + ", ".join(bad))
        self.note("reconciled", differences=bad)
        return bad


class SimBroker:
    """Fills from a script. `script`: symbol -> list of shares of the volume that the next orders get (1 = full, 0 = nothing)."""

    def __init__(self, prices: dict[str, float], script: dict[str, list[float]] | None = None, volumes=None, demo=True):
        self.prices, self.script, self.volumes, self.book, self.demo, self.sent = prices, script or {}, volumes or {}, {}, demo, 0

    def check(self, o: ChildOrder) -> str:
        v = self.volumes.get(o.symbol)
        if o.symbol not in self.prices:
            return "unknown symbol"
        if v and o.volume < v.low - 1e-12:
            return "below the smallest volume"
        return ""

    def send(self, o: ChildOrder) -> tuple[float, float]:
        self.sent += 1
        todo = self.script.get(o.symbol)
        got = round(o.volume * (todo.pop(0) if todo else 1.0), 8)
        if got:
            b = self.book.setdefault(o.order_id.split("#")[0], {})
            b[o.symbol] = round(b.get(o.symbol, 0.0) + o.side * got, 8)
            if not b[o.symbol]:
                del b[o.symbol]
        return got, self.prices[o.symbol]

    def positions(self):
        return {k: dict(v) for k, v in self.book.items() if v}

    def is_demo(self):
        return self.demo
