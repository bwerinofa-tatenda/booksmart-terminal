"""Score segmented acceptance runs against the tape that came after them.

The replay segments runs of minute closes outside one edge. Scoring asks what
the tape did next, once per cell of the gate grid, and every input is a value,
so a cell is read from a hand-built tape rather than from a re-run.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta

from .acceptance_replay import Close, Judged, Run
from .episode_outcomes import RaceVerdict

DISTANCE = {"GC": 6.1, "ES": 5.375, "NQ": 20.0}
NQ_SENSITIVITY = 20.5
HORIZON = timedelta(minutes=60)
GRID_CLOSES = (1, 2, 3, 4, 5, 6, 8, 10)
GRID_Q = (0, 0.25, 0.5, 1, 2, 4, 8)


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
    raise NotImplementedError


def race_table(series, stamps, minutes, distance, hours) -> dict[datetime, RaceVerdict]:
    """Every minute's race verdict, taken from the close it was written at."""
    raise NotImplementedError


def tally(events: Iterable[tuple[datetime, str]], races: Mapping[datetime, RaceVerdict]) -> Tally:
    """Decide the events a race table covers, and count the continuations."""
    raise NotImplementedError


def hourly_up_rate(races: Mapping[datetime, RaceVerdict]) -> dict[int, float]:
    """The share of decided races that went up, per UTC hour."""
    raise NotImplementedError


def base_rate(events, hourly) -> tuple[float | None, int]:
    """What an event's own direction was worth at its own hour's rate."""
    raise NotImplementedError


def ny_minute_of_day(ts: datetime) -> int:
    """Minutes past New York midnight, so a slot means the same on any day."""
    raise NotImplementedError


def minute_volume_medians(minutes: Iterable[Judged]) -> tuple[float, dict[int, float]]:
    """The median minute volume overall, and per New York minute of day."""
    raise NotImplementedError


def absolute_floors(median_minute_volume: float) -> tuple[int, ...]:
    """The grid's contract floors over a median minute, plus the weekly 150."""
    raise NotImplementedError


def share_floor_at(q, by_minute_of_day, overall) -> Callable[[Close], float]:
    """A floor that is a share of the volume that slot of day usually carries."""
    raise NotImplementedError


def scored_runs(
    runs, kind, min_closes, floor_at
) -> tuple[list[tuple[datetime, str]], list[tuple[datetime, str]]]:
    """A kind's acceptances and rejections, each at the minute it happened."""
    raise NotImplementedError


def best_cell(scores: Mapping[Cell, tuple[Tally, Tally]], min_decided: int = 30) -> Cell | None:
    """The cell with the widest gap between its accepted and rejected rates."""
    raise NotImplementedError


def product_verdict(acc: Tally, rej: Tally, base: float | None, min_decided: int = 20) -> str:
    """Whether one product's cell beat both the rejected runs and the base rate."""
    raise NotImplementedError


def kind_verdict(per_product: Mapping[str, str]) -> str:
    """The kind's verdict, which is the strictest of its three products'."""
    raise NotImplementedError


def reclaims(runs: Sequence[Run], kind: str) -> list[tuple[datetime, str]]:
    """The other side accepting in the same session after an away acceptance."""
    raise NotImplementedError
