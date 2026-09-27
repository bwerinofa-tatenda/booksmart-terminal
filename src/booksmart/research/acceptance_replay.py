"""Segment stored minute closes into value-area runs, and derive their events.

The live tracker in ``indicators.volume_profile.acceptance`` counts a run of
minute closes outside one edge and publishes as it goes. A replay needs that
same count with no clock, no event bus and no feed, so the run is segmented
from minutes read out of storage and the events it would have published are
derived from the segmented run afterwards, which is what lets a scored replay
be compared against the stored ledger instead of re-running the tape.

Every input arrives as an argument and every output is a value, so a test of
this module needs nothing but the tape it is handed.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import date, datetime
from zoneinfo import ZoneInfo

NEW_YORK = ZoneInfo("America/New_York")
KINDS = ("session", "pvah", "pval", "pdh", "pdl")
AWAY = {"pvah": "above", "pdh": "above", "pval": "below", "pdl": "below"}
VERDICT_KINDS = {
    "session": ("session",),
    "prior_va": ("pvah", "pval"),
    "prior_extremes": ("pdh", "pdl"),
}


@dataclass(frozen=True)
class Print:
    """One contract at one price. The volume is always above zero."""

    price: float
    volume: int


@dataclass(frozen=True)
class TapeMinute:
    """One minute of stored tape, before anything is judged against it.

    ``start`` is the UTC minute start. A minute whose ``close`` is None carried
    no live trade and is profile-only, and ``live`` says whether the close
    belongs to one.
    """

    start: datetime
    close: float | None
    live: bool
    prints: tuple[Print, ...]


@dataclass(frozen=True)
class Judged:
    """One minute of tape with the value area it was judged against."""

    start: datetime
    close: float
    val: float | None
    vah: float | None
    prints: tuple[Print, ...]


@dataclass(frozen=True)
class Close:
    """One judged minute inside a run, and the run's totals as it stood.

    ``at`` is the judged minute's start, and ``edge_now`` the edge on the run's
    side at that minute, which moves with the value area while the run's own
    edge stays where it anchored.
    """

    at: datetime
    edge_now: float
    cum_closes: int
    cum_volume: int


@dataclass(frozen=True)
class Run:
    """A run of minute closes outside one edge, and what ended it.

    ``session`` indexes the sessions passed in, ``edge`` is where the run
    anchored at its first close, and ``end`` is ``inside``, ``flip``, ``gone``,
    ``reset`` or ``open``. ``ended_at`` is the minute that ended it, which is
    None for a reset and for a run still open at the last session.
    """

    session: int
    side: str
    edge: float
    closes: tuple[Close, ...]
    end: str
    ended_at: datetime | None


@dataclass(frozen=True)
class ArmEvent:
    """One event the live tracker would have published, with its totals.

    ``kind`` is ``STARTED``, ``ACCEPTED`` or ``REJECTED``.
    """

    kind: str
    side: str
    edge: float
    closes: int
    volume: int
    minute: datetime


def cme_day(ts: datetime) -> date:
    """The CME trading day a UTC timestamp falls in."""
    raise NotImplementedError


def counted_volume(prints: Sequence[Print], side: str, edge: float, rule: str) -> int:
    """The volume of a minute that counts toward a run's floor."""
    raise NotImplementedError


def with_level(session: Sequence[Judged], level: float | None) -> list[Judged]:
    """Re-level a session's judged minutes, or blank the value area."""
    raise NotImplementedError


def segment_runs(sessions: Sequence[Sequence[Judged]], rule: str) -> list[Run]:
    """Segment each session's judged minutes into the runs they contain."""
    raise NotImplementedError


def expected_events(runs: Sequence[Run], min_closes: int, min_volume: int) -> list[ArmEvent]:
    """The events the live tracker would publish for these runs, in order."""
    raise NotImplementedError


def accepted_at(run: Run, min_closes: int, floor_at: Callable[[Close], float]) -> Close | None:
    """The first close of a run that meets both gates, or None."""
    raise NotImplementedError


def prints_from_bar(low: float, high: float, volume: int, close: float, tick: float) -> tuple[Print, ...]:
    """Spread a bar's volume over the tick grid between its low and its high."""
    raise NotImplementedError
