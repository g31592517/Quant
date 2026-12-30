"""Other exits for the same entries, one change at a time, measured in R per setup. Original exit = baseline.

One market: hourly high and low; inside one hour the unfavourable level counts first; a gap fills at the open.
Several legs: the value of the whole position at an hourly close decides, filled one hour later. Never holds longer than the original.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Exit:
    name: str
    target: float = 0.0          # close all at this gain
    part: float = 0.0            # share closed at +1 R
    even: bool = False           # after +1 R: stop at the entry price plus costs
    trail: float = 0.0           # stop this far behind the best value
    loss: float = 0.0            # loss limit for rules without a stop


VARIANTS = (Exit("target 1 R", target=1.0), Exit("target 1.5 R", target=1.5), Exit("target 2 R", target=2.0), Exit("target 3 R", target=3.0), Exit("a quarter closed at +1 R", part=0.25), Exit("half closed at +1 R", part=0.5),
            Exit("break-even after +1 R", even=True), Exit("trailing 1 R", trail=1.0))
HARD_STOP = Exit("loss limit at -1 R", loss=1.0)


def planned(s) -> float:
    """1 R in USD for one unit of the setup."""
    return s.basis.of(s.lots1, 1.0)


def original(s, refund: float = 0.0) -> float:
    return (float(s.lots1 @ (s.gross + s.swap_all - s.open_cost - s.close_cost)) + refund) / planned(s)


def replay(s, x: Exit, refund_in: float = 0.0, refund_out: float = 0.0) -> tuple[float, float, bool]:
    """Net R, days held, and whether the change acted. `refund_in`, `refund_out`: USD saved because legs continue from the setup before
    and into the next one; the second is lost when the position is closed early."""
    one, w = planned(s), s.lots1
    base = original(s, refund_in + refund_out)
    whole = (s.closed - s.opened) / 86400
    n = len(s.hours)
    if not n:
        return base, whole, False
    close, swap = w @ s.path, w @ s.swap
    single = s.high is not None
    if single:
        up, down = float(w[0]) * s.high, float(w[0]) * s.low
        first = float(w[0]) * s.first                         # value at the open of each hour, gaps included
    else:
        up = down = close
    entry, leave = float(w @ s.open_cost), float(w @ s.close_cost)
    net = lambda value, k: (value + swap[k] - entry - leave + refund_in) / one          # value: USD without costs
    level_even = entry + leave                                                          # break-even after spread; swap so far is added below
    done, part_r, stop = 0.0, 0.0, -x.loss * one if x.loss else -np.inf
    best, armed = 0.0, False

    def result(value, k):
        r = part_r + (1 - done) * net(value, k)
        return r, (s.hours[min(k + (0 if single else 1), n - 1)] - s.opened) / 86400, True

    for k in range(n):
        if down[k] <= stop:
            if single:
                return result(min(stop, first[k]) if np.isfinite(stop) else stop, k)
            j = min(k + 1, n - 1)
            return result(close[j], j)
        if x.target and up[k] >= x.target * one:
            if single:
                return result(max(x.target * one, first[k]), k)
            j = min(k + 1, n - 1)
            return result(close[j], j)
        if not armed and up[k] >= one and (x.part or x.even):
            armed = True
            if x.part:
                j = k if single else min(k + 1, n - 1)
                done, part_r = x.part, x.part * net(max(one, first[k]) if single else close[j], j)
        if armed and x.even:
            stop = max(stop, level_even - swap[k])
        if x.trail:
            best = max(best, up[k])
            stop = max(stop, best - x.trail * one)
    if done:
        return part_r + (1 - done) * base, whole, True
    return base, whole, False
