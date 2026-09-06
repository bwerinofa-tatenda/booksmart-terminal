"""Measure what a signal captured past its last target, and what was on offer.

Pure arithmetic over ``Bar``, the same shape as ``signal_outcomes``, whose race
this reuses through ``score_constructed`` rather than reimplementing, so the
touch convention is identical by construction and not merely similar.

Two departures from that module, both deliberate. The excursion here stops at
the stop, which ``excursion_r`` deliberately does not, because the operator's
question has two readings: what the plan could have taken with its stop in
place, and what the tape offered regardless. And a rung's R is read off its
price rather than off its index, because two shipped mechanisms move a rung off
its nominal multiple: ``_target_prices`` floors T1 at the product's minimum-T1
distance, and ``_clamp_targets_to_blocks`` pulls a rung back onto a heatmap
block. A rung labelled 1R is therefore not always 1R away.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, datetime, time

from ..core.market_hours import ET_TZ
from .episode_outcomes import Bar
from .signal_outcomes import (
    TargetVerdict,
    check_side,
    risk_points,
    score_constructed,
    stop_touched,
)

CASH_OPEN = time(9, 30)
CASH_CLOSE = time(16, 0)
"""The New York cash session, which is where the prior-session extremes come
from. Read in ``ET_TZ`` so the boundary follows daylight saving."""

ATR_MULTIPLES = (1.0, 1.5, 2.0, 3.0)
"""The candidate ladder measured in hourly average true range, per the brief."""

LEVEL_HEADING = "## KEY LEVELS & TRIGGERS"

_LEVEL_LINE = re.compile(r"^-\s*([0-9]+(?:\.[0-9]+)?)\s*\((.+)\)\s*$")
_TRIGGER_LEVEL = re.compile(
    r"\b((?:STACKING|PULLING)_AT_LEVEL):([0-9]+(?:\.[0-9]+)?)"
)


@dataclass(frozen=True)
class CappedExcursion:
    """The best excursion reached before the stop, signed, in points and R."""

    mfe_points: float | None
    mfe_r: float | None
    at: datetime | None
    stopped: bool
    """Whether a bar in the window touched the stop at all."""
    bars_used: int


@dataclass(frozen=True)
class Candidate:
    """One price that could have been a target, and where it came from."""

    price: float
    name: str
    family: str


@dataclass(frozen=True)
class KeyLevels:
    """The parsed level block, plus every line that did not parse."""

    levels: tuple[Candidate, ...]
    unparsed: tuple[str, ...]


@dataclass(frozen=True)
class CandidateRace:
    """One candidate raced against the stop, on the scorer's own convention."""

    price: float
    name: str
    family: str
    distance_r: float
    beyond_t3: bool
    verdict: TargetVerdict
    first_touch_at: datetime | None


@dataclass(frozen=True)
class LadderScore:
    """A ladder scored as the mechanical one is: the last rung reached."""

    r: float | None
    """R of the last rung reached before the stop, -1 when the stop won it,
    and None when nothing was decided or there was no rung to score."""
    rungs: tuple[float, ...]
    verdicts: tuple[TargetVerdict, ...]
    last_index: int


@dataclass(frozen=True)
class Extremes:
    """The high and low of one named session."""

    high: float
    low: float
    session_date: date


def mfe_before_stop(
    side: str, entry: float, stop: float, bars: Sequence[Bar]
) -> CappedExcursion:
    """The best excursion before the first bar that touches the stop.

    The stop bar is excluded whatever it holds. A minute that reaches both the
    high of the move and the stop cannot be ordered inside itself, and a plan
    with a resting stop does not get to keep the better half of it.

    Args:
        side: LONG or SHORT.
        entry: the printed fill, which the excursion is measured from.
        stop: the printed stop, which sets R and ends the window.
        bars: the forward window, in any order; this reads them by ``at``.

    Raises:
        ValueError: on an unknown side or a zero R.
    """
    check_side(side)
    risk = risk_points(entry, stop)
    best: float | None = None
    at: datetime | None = None
    used = 0
    stopped = False
    for bar in sorted(bars, key=lambda b: b.at):
        if stop_touched(side, bar, stop):
            stopped = True
            break
        used += 1
        reach = bar.high - entry if side == "LONG" else entry - bar.low
        if best is None or reach > best:
            best, at = reach, bar.at
    if best is None:
        return CappedExcursion(None, None, None, stopped, used)
    return CappedExcursion(best, best / risk, at, stopped, used)


def ladder_score(
    side: str,
    entry: float,
    stop: float,
    rungs: Sequence[float],
    bars: Sequence[Bar],
    *,
    window_complete: bool = True,
) -> LadderScore:
    """Score any ladder the way the shipped one is scored.

    The rungs are ordered by distance from the entry in the trade direction, so
    a candidate set gathered from several families can be handed over as it
    comes. Each one races the stop on its own, exactly as the shipped targets
    do, and the R credited is that of the furthest rung reached first.

    Raises:
        ValueError: on an unknown side or a zero R.
    """
    check_side(side)
    risk = risk_points(entry, stop)
    ordered = tuple(sorted(rungs, reverse=side == "SHORT"))
    if not ordered:
        return LadderScore(None, (), (), -1)
    scored = score_constructed(
        side, entry, stop, ordered, bars, window_complete=window_complete
    )
    last = -1
    for index, verdict in enumerate(scored.targets):
        if verdict is TargetVerdict.HIT_BEFORE_STOP:
            last = index
    if last >= 0:
        captured = abs(ordered[last] - entry) / risk
        return LadderScore(captured, ordered, scored.targets, last)
    lost = any(v is TargetVerdict.STOP_FIRST for v in scored.targets)
    return LadderScore(-1.0 if lost else None, ordered, scored.targets, -1)


def candidate_races(
    side: str,
    entry: float,
    stop: float,
    t3: float,
    candidates: Sequence[Candidate],
    bars: Sequence[Bar],
    *,
    window_complete: bool = True,
) -> tuple[CandidateRace, ...]:
    """Race every candidate that lies on the signal side beyond the entry.

    A level at or behind the entry is dropped rather than raced: it is not a
    target, and racing it would credit the plan for a price it started on.
    Order is the order the candidates arrived in.

    Raises:
        ValueError: on an unknown side or a zero R.
    """
    check_side(side)
    risk = risk_points(entry, stop)
    out = []
    for candidate in candidates:
        if not _beyond(side, entry, candidate.price):
            continue
        scored = score_constructed(
            side,
            entry,
            stop,
            [candidate.price],
            bars,
            window_complete=window_complete,
        )
        out.append(
            CandidateRace(
                price=candidate.price,
                name=candidate.name,
                family=candidate.family,
                distance_r=abs(candidate.price - entry) / risk,
                beyond_t3=_beyond(side, t3, candidate.price),
                verdict=scored.targets[0],
                first_touch_at=scored.target_hit_at[0],
            )
        )
    return tuple(out)


def parse_key_levels(macro_brief: str | None) -> KeyLevels:
    """The ``KEY LEVELS & TRIGGERS`` block of a stored brief.

    Two line shapes occur in the window: ``- 4538.0 (VAH)`` and
    ``- 4470.0 (liquidity, SUPPORT)``. The whole parenthesis is kept as the
    name, so the role travels with the level instead of being thrown away.
    A line that does not parse is returned in ``unparsed`` and counted, because
    a level silently dropped is a target the report claims was never offered.
    """
    if not macro_brief or LEVEL_HEADING not in macro_brief:
        return KeyLevels((), ())
    block = macro_brief.split(LEVEL_HEADING, 1)[1]
    levels: list[Candidate] = []
    unparsed: list[str] = []
    for raw in block.splitlines()[1:]:
        line = raw.strip()
        if not line or line.startswith("##"):
            break
        match = _LEVEL_LINE.match(line)
        if match is None:
            unparsed.append(line)
            continue
        levels.append(
            Candidate(
                price=float(match.group(1)),
                name=match.group(2).strip(),
                family="key_level",
            )
        )
    return KeyLevels(tuple(levels), tuple(unparsed))


def parse_trigger_levels(trigger: str | None) -> tuple[Candidate, ...]:
    """The ``STACKING_AT_LEVEL`` and ``PULLING_AT_LEVEL`` prices of a trigger."""
    if not trigger:
        return ()
    return tuple(
        Candidate(price=float(price), name=name, family="trigger")
        for name, price in _TRIGGER_LEVEL.findall(trigger)
    )


def atr_candidates(
    side: str,
    entry: float,
    atr_points: float | None,
    multiples: Sequence[float] = ATR_MULTIPLES,
) -> tuple[Candidate, ...]:
    """Multiples of the hourly average true range, measured from the entry.

    Empty when no range was recorded. Eight of the 45 rows in the review window
    carry a null ``atr_points``, and a substituted default would report a
    candidate the pipeline could not have placed. Which cause produced each
    null is now on the row as ``atr_reason`` (D520).
    """
    check_side(side)
    if not atr_points or atr_points <= 0:
        return ()
    sign = 1.0 if side == "LONG" else -1.0
    return tuple(
        Candidate(
            price=round(entry + sign * multiple * atr_points, 4),
            name=f"{multiple:g} ATR",
            family="atr",
        )
        for multiple in multiples
    )


def prior_day_extremes(bars: Sequence[Bar], at: datetime) -> Extremes | None:
    """The most recent New York day before the one the signal was written on.

    The generation day is excluded whole, not truncated at ``at``: a level
    taken from the hours before the signal on the same day was not a prior-day
    level, and using one would let the signal's own session set its target.
    """
    return _extremes_of_last_day(
        [b for b in bars if b.at < at and _et_date(b.at) != _et_date(at)]
    )


def prior_cash_session_extremes(
    bars: Sequence[Bar], at: datetime
) -> Extremes | None:
    """The most recent 09:30 to 16:00 New York session that had already closed.

    A session still running at ``at`` is not a prior session, even when the
    signal is written inside it, so a mid-morning signal reads yesterday's
    range and an evening one reads today's.
    """
    inside = [
        bar
        for bar in bars
        if bar.at < at
        and CASH_OPEN <= bar.at.astimezone(ET_TZ).time() < CASH_CLOSE
        and _cash_close(_et_date(bar.at)) <= at
    ]
    return _extremes_of_last_day(inside)


def _beyond(side: str, reference: float, price: float) -> bool:
    return price > reference if side == "LONG" else price < reference


def _et_date(at: datetime) -> date:
    return at.astimezone(ET_TZ).date()


def _cash_close(day: date) -> datetime:
    return datetime.combine(day, CASH_CLOSE, tzinfo=ET_TZ)


def _extremes_of_last_day(bars: Sequence[Bar]) -> Extremes | None:
    if not bars:
        return None
    day = max(_et_date(bar.at) for bar in bars)
    members = [bar for bar in bars if _et_date(bar.at) == day]
    return Extremes(
        high=max(bar.high for bar in members),
        low=min(bar.low for bar in members),
        session_date=day,
    )
