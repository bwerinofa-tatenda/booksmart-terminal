"""Score segmented acceptance runs against the tape that came after them.

The replay segments runs of minute closes outside one edge. Scoring asks what
the tape did next, once per cell of the gate grid, and every input is a value,
so a cell is read from a hand-built tape rather than from a re-run.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from .acceptance_replay import AWAY, KINDS, Close, Judged, Run, accepted_at
from .episode_outcomes import RaceVerdict, first_touch_race, forward_window

NEW_YORK = ZoneInfo("America/New_York")
DISTANCE = {"GC": 6.1, "ES": 5.375, "NQ": 20.0}
NQ_SENSITIVITY = 20.5
HORIZON = timedelta(minutes=60)
GRID_CLOSES = (1, 2, 3, 4, 5, 6, 8, 10)
GRID_Q = (0, 0.25, 0.5, 1, 2, 4, 8)

_RECLAIM_CLOSES = 2
_RECLAIM_VOLUME = 150
_DIRECTIONS = {"above": "UP", "LONG": "UP", "below": "DOWN", "SHORT": "DOWN"}


@dataclass(frozen=True)
class Tally:
    """How many events had a decided race, and how many of those continued."""

    decided: int
    cont: int

    @property
    def rate(self) -> float | None:
        """The share of decided events that continued, or None before any."""
        return None if self.decided == 0 else self.cont / self.decided


@dataclass(frozen=True)
class Cell:
    """One cell of the gate grid, and the floor form it was scored in.

    ``form`` is ``absolute`` or ``share``, and ``floor`` is the contracts of an
    absolute cell, which is None on a share cell because that one reads its
    floor off the minute of day instead.
    """

    rule: str
    form: str
    min_closes: int
    q: float
    floor: int | None


def direction(side: str) -> str:
    """The race direction a run's side is scored in."""
    return _DIRECTIONS[side]


def race_table(series, stamps, minutes, distance, hours) -> dict[datetime, RaceVerdict]:
    """Every minute's race verdict, taken from the close it was written at."""
    table: dict[datetime, RaceVerdict] = {}
    for minute in minutes:
        reference, window, complete = forward_window(series, stamps, minute, HORIZON, hours=hours)
        table[minute] = (
            RaceVerdict.UNSCORABLE
            if reference is None
            else first_touch_race(reference, distance, window, window_complete=complete)
        )
    return table


def tally(events: Iterable[tuple[datetime, str]], races: Mapping[datetime, RaceVerdict]) -> Tally:
    """Decide the events a race table covers, and count the continuations."""
    decided = 0
    cont = 0
    for minute, way in events:
        race = races.get(minute)
        if race not in (RaceVerdict.UP, RaceVerdict.DOWN):
            continue
        decided += 1
        if race == way:
            cont += 1
    return Tally(decided, cont)


def hourly_up_rate(races: Mapping[datetime, RaceVerdict]) -> dict[int, float]:
    """The share of decided races that went up, per UTC hour.

    The minutes are UTC, so the key is the hour as it reads on the tape, and an
    hour whose races are all undecided is absent rather than zero.
    """
    up: dict[int, int] = {}
    decided: dict[int, int] = {}
    for minute, race in races.items():
        if race not in (RaceVerdict.UP, RaceVerdict.DOWN):
            continue
        decided[minute.hour] = decided.get(minute.hour, 0) + 1
        if race == RaceVerdict.UP:
            up[minute.hour] = up.get(minute.hour, 0) + 1
    return {hour: up.get(hour, 0) / count for hour, count in decided.items()}


def base_rate(events, hourly) -> tuple[float | None, int]:
    """What an event's own direction was worth at its own hour's rate.

    Returns the mean over the events whose hour the tape decided, and how many
    were left out for want of one, which is None at no events at all.
    """
    total = 0.0
    counted = 0
    skipped = 0
    for minute, way in events:
        share = hourly.get(minute.hour)
        if share is None:
            skipped += 1
            continue
        total += share if way == "UP" else 1.0 - share
        counted += 1
    return (total / counted if counted else None, skipped)


def ny_minute_of_day(ts: datetime) -> int:
    """Minutes past New York midnight, so a slot means the same on any day."""
    local = ts.astimezone(NEW_YORK)
    return local.hour * 60 + local.minute


def minute_volume_medians(minutes: Iterable[Judged]) -> tuple[float, dict[int, float]]:
    """The median minute volume overall, and per New York minute of day."""
    overall: list[float] = []
    by_slot: dict[int, list[float]] = {}
    for minute in minutes:
        volume = float(sum(p.volume for p in minute.prints))
        overall.append(volume)
        by_slot.setdefault(ny_minute_of_day(minute.start), []).append(volume)
    return statistics.median(overall), {
        slot: statistics.median(volumes) for slot, volumes in by_slot.items()
    }


def absolute_floors(median_minute_volume: float) -> tuple[int, ...]:
    """The grid's contract floors over a median minute, plus the weekly 150."""
    return tuple(sorted({math.floor(q * median_minute_volume + 0.5) for q in GRID_Q} | {150}))


def share_floor_at(q, by_minute_of_day, overall) -> Callable[[Close], float]:
    """A floor that is a share of the volume that slot of day usually carries."""

    def floor_at(close: Close) -> float:
        median = by_minute_of_day.get(ny_minute_of_day(close.at), overall)
        return q * median

    return floor_at


def _away_side(kind: str) -> str | None:
    """The side a fixed kind's runs must be on, or None when it scores both.

    Raises:
        ValueError: the kind is not one of the five the replay knows.
    """
    if kind not in KINDS:
        raise ValueError(f"unknown kind {kind!r}, expected one of {KINDS}")
    return None if kind == "session" else AWAY[kind]


def _reclaim_floor(_close: Close) -> float:
    """The fixed gate both of a reclaim's runs must reach."""
    return _RECLAIM_VOLUME


def scored_runs(
    runs, kind, min_closes, floor_at
) -> tuple[list[tuple[datetime, str]], list[tuple[datetime, str]]]:
    """A kind's acceptances and rejections, each at the minute it happened.

    A run that ended gone, reset or open without accepting was never a verdict,
    so it is neither list.
    """
    away = _away_side(kind)
    accepted: list[tuple[datetime, str]] = []
    rejected: list[tuple[datetime, str]] = []
    for run in runs:
        if away is not None and run.side != away:
            continue
        hit = accepted_at(run, min_closes, floor_at)
        if hit is not None:
            accepted.append((hit.at, direction(run.side)))
        elif run.end in ("inside", "flip"):
            rejected.append((run.ended_at, direction(run.side)))
    return accepted, rejected


def best_cell(scores: Mapping[Cell, tuple[Tally, Tally]], min_decided: int = 30) -> Cell | None:
    """The cell with the widest gap between its accepted and rejected rates."""
    eligible = [
        cell
        for cell, (acc, rej) in scores.items()
        if min(acc.decided, rej.decided) >= min_decided
    ]
    if not eligible:
        return None

    def rank(cell: Cell) -> tuple[float, int, float]:
        """Sort key, so the widest gap first and then the tightest gate."""
        acc, rej = scores[cell]
        gate = cell.floor if cell.form == "absolute" else cell.q
        return (rej.rate - acc.rate, cell.min_closes, gate)

    return min(eligible, key=rank)


def product_verdict(acc: Tally, rej: Tally, base: float | None, min_decided: int = 20) -> str:
    """Whether one product's cell beat both the rejected runs and the base rate."""
    if base is None or acc.decided < min_decided or rej.decided < min_decided:
        return "insufficient"
    if acc.rate > rej.rate and acc.rate > base:
        return "pass"
    return "fail"


def kind_verdict(per_product: Mapping[str, str]) -> str:
    """The kind's verdict, which is the strictest of its three products'."""
    if "fail" in per_product.values():
        return "fail"
    if all(verdict == "pass" for verdict in per_product.values()):
        return "pass"
    return "insufficient"


def reclaims(runs: Sequence[Run], kind: str) -> list[tuple[datetime, str]]:
    """The other side accepting in the same session after an away acceptance.

    The first other-side run after each away acceptance is the one counted, so
    a session that kept taking the other side is not read as many reclaims.
    """
    away = _away_side(kind)
    armed: int | None = None
    scored: list[tuple[datetime, str]] = []
    for run in runs:
        hit = accepted_at(run, _RECLAIM_CLOSES, _reclaim_floor)
        if hit is None:
            continue
        if run.side == away:
            armed = run.session
        elif armed == run.session:
            scored.append((hit.at, direction(run.side)))
            armed = None
    return scored
