"""Entry, geometry, the forward race, one trade at a time and the paired controls.

The rules are P8 to P10 of the CONTRACT in ``tasks/first-screen-2026-09-25.md``. Every price here
is a real price: a firing found on the mirrored session has already been turned back.
"""

from __future__ import annotations

import random
from bisect import bisect_left
from collections import defaultdict
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from statistics import fmean
from typing import NamedTuple

from booksmart.products.base import MarketHoursSpec
from booksmart.research.signal_outcomes import TargetVerdict, score_constructed
from scripts.first_screen_arms import Context, Firing
from scripts.first_screen_data import MAX_HOLE, PULL_END, SESSION_MINUTES, MinuteBar
from scripts.first_screen_features import SLOT_MINUTES, Session, trend_side
from scripts.score_state_expectancy import COST_TICKS

MINUTE = timedelta(minutes=1)
HORIZON = timedelta(minutes=240)
ENTRY_SLACK = 5
STOP_FLOOR_T3 = 2 / 3
TARGET_R = 2.0
CONTROL_DRAWS = 20


@dataclass(frozen=True)
class Tape:
    """One contract's bars in time order, with their stamps for bisection."""

    bars: list[MinuteBar]
    stamps: list[datetime]


class Outcome(NamedTuple):
    kind: str
    gross: float
    exit_at: datetime


@dataclass(frozen=True)
class Trade:
    arm: str
    product: str
    day: date
    side: str
    key: int
    entry_at: datetime
    minute: int
    d: float
    reach: float
    kind: str
    gross: float
    net: float
    exit_at: datetime
    control: float | None = None

    @property
    def slot(self) -> int:
        return self.minute // SLOT_MINUTES


@dataclass(frozen=True, slots=True)
class Candidate:
    """One bar a control may enter at, with the 1h trend at the minute before it."""

    day: date
    minute: int
    contract: str
    index: int
    trend: str | None


Pool = dict[int, list[Candidate]]


def tapes_of(bars: list[MinuteBar]) -> dict[str, Tape]:
    grouped: dict[str, list[MinuteBar]] = defaultdict(list)
    for bar in bars:
        grouped[bar.instrument].append(bar)
    tapes = {}
    for name, series in grouped.items():
        series.sort(key=lambda bar: bar.at)
        tapes[name] = Tape(series, [bar.at for bar in series])
    return tapes


def entry_bar(session: Session, trigger_end: int) -> tuple[int, MinuteBar] | None:
    """The first bar of ``[trigger_end, trigger_end + 5]`` inside the session (P8)."""
    for minute in range(trigger_end, min(trigger_end + ENTRY_SLACK + 1, SESSION_MINUTES)):
        bar = session.bars[minute]
        if bar is not None:
            return minute, bar
    return None


def geometry(
    side: str,
    entry: float,
    stop_level: float,
    target: float | None,
    t3: float,
    floor_t3: float = STOP_FLOOR_T3,
    target_r: float = TARGET_R,
) -> tuple[float, float] | str:
    """The stop and target distances in points, or the reason the firing is dropped (P8)."""
    sign = 1.0 if side == "LONG" else -1.0
    risk = sign * (entry - stop_level)
    if risk <= 0:
        return "stop through"
    d = max(risk, floor_t3 * t3)
    reach = target_r * d if target is None else sign * (target - entry)
    if reach <= 0:
        return "target reached"
    return d, reach


def _hole(last: datetime, following: datetime, hours: MarketHoursSpec) -> bool:
    """More than 15 open minutes with no bar strictly between ``last`` and ``following``."""
    missing = (following - last) // MINUTE - 1
    if missing <= MAX_HOLE:
        return False
    return sum(hours.is_open(last + k * MINUTE) for k in range(1, missing + 1)) > MAX_HOLE


def forward_window(
    tape: Tape, index: int, hours: MarketHoursSpec
) -> tuple[list[MinuteBar], bool]:
    """The bars of ``[entry, entry + 240 minutes)`` before the first hole, and completeness."""
    end = tape.stamps[index] + HORIZON
    window = [tape.bars[index]]
    for bar in tape.bars[index + 1 : bisect_left(tape.stamps, end, lo=index)]:
        if _hole(window[-1].at, bar.at, hours):
            return window, False
        window.append(bar)
    return window, end <= PULL_END and not _hole(window[-1].at, end, hours)


def bracket(
    side: str, entry: float, d: float, reach: float, window: list[MinuteBar], complete: bool
) -> Outcome | None:
    """Race the stop ``d`` away against the target ``reach`` away; None when unscorable."""
    sign = 1.0 if side == "LONG" else -1.0
    stop, target = entry - sign * d, entry + sign * reach
    score = score_constructed(side, entry, stop, [target], window, window_complete=complete)
    verdict = score.targets[0]
    if verdict is TargetVerdict.UNSCORABLE:
        return None
    if verdict is TargetVerdict.HIT_BEFORE_STOP:
        return Outcome("TARGET", reach / d, score.target_hit_at[0])
    if verdict is TargetVerdict.NEITHER:
        return Outcome("TIMEOUT", sign * (window[-1].close - entry) / d, window[-1].at)
    kind = "STOP" if verdict is TargetVerdict.STOP_FIRST else "AMBIGUOUS"
    return Outcome(kind, -1.0, score.stop_hit_at)


def net_r(gross: float, tick: float, d: float) -> float:
    """Gross R less a round trip of two ticks over the stop distance."""
    return gross - COST_TICKS * tick / d


def race(
    tape: Tape, index: int, side: str, d: float, reach: float, hours: MarketHoursSpec
) -> Outcome | None:
    """A bracket entered at the open of ``tape.bars[index]``."""
    window, complete = forward_window(tape, index, hours)
    return bracket(side, tape.bars[index].open, d, reach, window, complete)


def score_firing(
    firing: Firing, ctx: Context, tapes: dict[str, Tape], hours: MarketHoursSpec, product: str
) -> Trade | str:
    """One firing scored by P8, or the reason it was dropped."""
    found = entry_bar(ctx.session, firing.trigger_end)
    if found is None:
        return "no entry bar"
    minute, bar = found
    tuned = () if ctx.params is None else (ctx.params.stop_floor_t3, ctx.params.target_r)
    sized = geometry(firing.side, bar.open, firing.stop_level, firing.target, ctx.t3, *tuned)
    if isinstance(sized, str):
        return sized
    d, reach = sized
    tape = tapes[ctx.session.contract]
    outcome = race(tape, bisect_left(tape.stamps, bar.at), firing.side, d, reach, hours)
    if outcome is None:
        return "unscorable"
    return Trade(
        arm=firing.arm,
        product=product,
        day=ctx.session.day,
        side=firing.side,
        key=firing.key,
        entry_at=bar.at,
        minute=minute,
        d=d,
        reach=reach,
        kind=outcome.kind,
        gross=outcome.gross,
        net=net_r(outcome.gross, ctx.tick, d),
        exit_at=outcome.exit_at,
    )


def take_non_overlapping(trades: list[Trade]) -> list[Trade]:
    """P10: in entry order, a trade is taken only after the last taken trade has exited."""
    taken: list[Trade] = []
    for trade in sorted(trades, key=lambda t: (t.entry_at, t.side, t.key)):
        if not taken or trade.entry_at > taken[-1].exit_at:
            taken.append(trade)
    return taken


def build_pool(contexts: list[Context], tapes: dict[str, Tape]) -> Pool:
    """Every bar of the given sessions by slot, in date and minute order (P9)."""
    pool: Pool = defaultdict(list)
    for ctx in sorted(contexts, key=lambda c: c.session.day):
        session = ctx.session
        stamps = tapes[session.contract].stamps
        for minute, bar in enumerate(session.bars):
            if bar is None:
                continue
            trend = trend_side(ctx.features, ctx.norms, minute - 1)
            index = bisect_left(stamps, bar.at)
            pool[minute // SLOT_MINUTES].append(
                Candidate(session.day, minute, session.contract, index, trend)
            )
    return pool


def control_r(
    trade: Trade, pool: Pool, tapes: dict[str, Tape], hours: MarketHoursSpec, tick: float
) -> float | None:
    """The mean net R of up to 20 entries in the trade's slot of other sessions (P9)."""
    candidates = [
        c
        for c in pool.get(trade.slot, [])
        if c.day != trade.day and (trade.arm != "A5" or c.trend == trade.side)
    ]
    rng = random.Random(f"{trade.arm}|{trade.product}|{trade.entry_at.isoformat()}")
    nets = []
    for c in rng.sample(candidates, min(CONTROL_DRAWS, len(candidates))):
        outcome = race(tapes[c.contract], c.index, trade.side, trade.d, trade.reach, hours)
        if outcome is not None:
            nets.append(net_r(outcome.gross, tick, trade.d))
    return fmean(nets) if nets else None


def with_controls(
    trades: list[Trade], pool: Pool, tapes: dict[str, Tape], hours: MarketHoursSpec, tick: float
) -> tuple[list[Trade], int]:
    """Each trade with its control R, and the count dropped as ``no control``."""
    kept = []
    for trade in trades:
        control = control_r(trade, pool, tapes, hours, tick)
        if control is not None:
            kept.append(replace(trade, control=control))
    return kept, len(trades) - len(kept)
