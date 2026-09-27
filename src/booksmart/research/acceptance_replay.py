"""Segment stored minute closes into value-area runs, and derive their events.

The live tracker in ``indicators.volume_profile.acceptance`` counts a run of
minute closes outside one edge and publishes as it goes. A replay needs that
same count with no clock, no event bus and no feed, so the run is segmented
from minutes read out of storage and the events it would have published are
derived from the segmented run afterwards, which is what lets a scored replay
be compared against the stored ledger instead of re-running the tape.

The second half of this module drives the real tracker rather than segmenting.
``replay`` feeds stored tape through a live ``VolumeProfileTracker`` and ten
``ValueAreaAcceptanceTracker`` arms, one per kind and count rule, and collects
what they publish, so a replayed episode can be matched against the stored
ledger instead of only against the pure half above. That half needs more than
the tape, because its question is whether the live code and this file still
agree.

Every input arrives as an argument and every output is a value, so a test of
this module needs nothing but the tape it is handed.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field, replace
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from ..episodes.events import EpisodeEvent
from ..indicators.volume_profile.acceptance import COUNT_RULES
from ..indicators.volume_profile.tracker import VolumeProfileTracker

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
    """The CME trading day a UTC timestamp falls in.

    The day turns over at 17:00 New York, which is 21:00Z in summer and 22:00Z
    in winter, so the local clock is read before the offset is added.
    """
    return (ts.astimezone(NEW_YORK) + timedelta(hours=7)).date()


def counted_volume(prints: Sequence[Print], side: str, edge: float, rule: str) -> int:
    """The volume of a minute that counts toward a run's floor.

    Raises:
        ValueError: the rule is neither of the two the tracker counts by.
    """
    if rule not in COUNT_RULES:
        raise ValueError(f"unknown count rule {rule!r}")
    if rule == "minute":
        return sum(p.volume for p in prints)
    if side == "above":
        return sum(p.volume for p in prints if p.price > edge)
    return sum(p.volume for p in prints if p.price < edge)


def with_level(session: Sequence[Judged], level: float | None) -> list[Judged]:
    """Re-level a session's judged minutes, or blank the value area.

    A replay arm judges the same minutes against one fixed level rather than
    the settled value area, and a session with no level has no boundary to
    judge against, which is the same state the tracker reads as gone.
    """
    return [replace(minute, val=level, vah=level) for minute in session]


@dataclass
class _Open:
    """The run in progress, mutable only while it is open."""

    session: int
    side: str
    edge: float
    closes: list[Close] = field(default_factory=list)
    cum_volume: int = 0


def _file(runs: list[Run], op: _Open | None, end: str, at: datetime | None) -> None:
    """File the open run, or do nothing when no run is open.

    A run that never opened has no verdict to publish, which is the tracker's
    own route: ending nothing is not a verdict.
    """
    if op is None:
        return
    runs.append(
        Run(
            session=op.session,
            side=op.side,
            edge=op.edge,
            closes=tuple(op.closes),
            end=end,
            ended_at=at,
        )
    )


def segment_runs(sessions: Sequence[Sequence[Judged]], rule: str) -> list[Run]:
    """Segment each session's judged minutes into the runs they contain.

    This is the tracker's own count with the state and the clock removed, so
    it walks the same three outcomes per minute in the same order: a value
    area that has gone ends the run, a close back inside ends it, a close on
    the other side ends it and starts another, and a close on the same side
    extends it.
    """
    runs: list[Run] = []
    for index, session in enumerate(sessions):
        op: _Open | None = None
        # The last minute of a session is never judged, because nothing closes
        # it: the tracker's minute is closed by the trade that opens the next.
        for minute in session[:-1]:
            val, vah = minute.val, minute.vah
            if val is None or vah is None:
                _file(runs, op, "gone", minute.start)
                op = None
                continue
            if minute.close > vah:
                side, edge = "above", vah
            elif minute.close < val:
                side, edge = "below", val
            else:
                _file(runs, op, "inside", minute.start)
                op = None
                continue
            if op is None or op.side != side:
                # The old run dies before the new one is anchored, so a flip
                # files the rejection against the edge and the totals it held.
                _file(runs, op, "flip", minute.start)
                op = _Open(session=index, side=side, edge=edge)
            volume = counted_volume(minute.prints, op.side, op.edge, rule)
            op.cum_volume += volume
            op.closes.append(
                Close(
                    at=minute.start,
                    edge_now=edge,
                    cum_closes=len(op.closes) + 1,
                    cum_volume=op.cum_volume,
                )
            )
        if op is not None:
            # A session end is the tracker's reset, which drops the run
            # silently; the last session has nothing after it to reset into.
            _file(runs, op, "open" if index == len(sessions) - 1 else "reset", None)
    return runs


_SAME_MINUTE_ORDER = {"REJECTED": 0, "STARTED": 1, "ACCEPTED": 2}


def expected_events(runs: Sequence[Run], min_closes: int, min_volume: int) -> list[ArmEvent]:
    """The events the live tracker would publish for these runs, in order.

    A run that already accepted is never rejected afterwards, the same as the
    tracker, and a reset or an open run is never rejected at all.
    """
    events: list[ArmEvent] = []
    for run in runs:
        first = run.closes[0]
        events.append(
            ArmEvent(
                kind="STARTED",
                side=run.side,
                edge=run.edge,
                closes=1,
                volume=first.cum_volume,
                minute=first.at,
            )
        )
        accepted = accepted_at(run, min_closes, lambda _close: min_volume)
        if accepted is not None:
            events.append(
                ArmEvent(
                    kind="ACCEPTED",
                    side=run.side,
                    edge=accepted.edge_now,
                    closes=accepted.cum_closes,
                    volume=accepted.cum_volume,
                    minute=accepted.at,
                )
            )
        elif run.end in ("inside", "flip", "gone"):
            last = run.closes[-1]
            events.append(
                ArmEvent(
                    kind="REJECTED",
                    side=run.side,
                    edge=run.edge,
                    closes=last.cum_closes,
                    volume=last.cum_volume,
                    minute=run.ended_at,
                )
            )
    return sorted(events, key=lambda event: (event.minute, _SAME_MINUTE_ORDER[event.kind]))


def accepted_at(run: Run, min_closes: int, floor_at: Callable[[Close], float]) -> Close | None:
    """The first close of a run that meets both gates, or None.

    ``floor_at`` reads the volume floor off the close, so a fit can raise the
    floor with the run while a fixed rule holds it still.
    """
    for close in run.closes:
        if close.cum_closes >= min_closes and close.cum_volume >= floor_at(close):
            return close
    return None


def prints_from_bar(low: float, high: float, volume: int, close: float, tick: float) -> tuple[Print, ...]:
    """Spread a bar's volume over the tick grid between its low and its high.

    A bar carries one high, one low and a total, and a replay needs the prints
    inside it, so the total is shared out evenly and the contracts that do not
    divide land on the prices nearest the close, which is where the tape put
    the rest of the minute.
    """
    count = round((high - low) / tick) + 1
    prices = [round(low + i * tick, 6) for i in range(count)]
    each = volume // count
    spread = dict.fromkeys(prices, each)
    for price in sorted(prices, key=lambda p: (abs(p - close), p))[: volume - count * each]:
        spread[price] += 1
    return tuple(Print(price, spread[price]) for price in prices if spread[price] > 0)


@dataclass(frozen=True)
class Session:
    """One CME day of stored tape for one contract.

    ``minutes`` ascends by ``start``, and a minute whose ``close`` is None is
    profile-only: it builds volume but closes nothing to be judged.
    """

    instrument: str
    day: date
    minutes: tuple[TapeMinute, ...]


@dataclass
class ReplayResult:
    """What one replay produced, in the four shapes a caller compares.

    ``judged`` holds one list of judged minutes per session for each kind, and
    ``events`` the events each kind and count rule published at two closes and
    150 contracts. ``episodes`` is what the BREAK_ACCEPT detector resolved off
    the session arm, ``levels`` the four fixed levels every session ran
    against, and ``profile_only`` the minutes skipped for want of a close.
    """

    judged: dict[str, list[list[Judged]]]
    events: dict[tuple[str, str], list[ArmEvent]]
    episodes: list[EpisodeEvent]
    levels: list[dict[str, float | None]]
    profile_only: int


class ReplayMismatch(Exception):
    """An arm's own events disagree with the runs segmented from its judged minutes."""


async def replay(
    sessions: Sequence[Session], profile_factory: Callable[[], VolumeProfileTracker]
) -> ReplayResult:
    raise NotImplementedError


def cross_check(result: ReplayResult) -> None:
    raise NotImplementedError


@dataclass(frozen=True)
class EpisodeKey:
    """The four fields of an episode row a parity comparison reads."""

    instrument: str
    side: str
    verdict: str
    minute: datetime


def match_parity(
    stored: Sequence[EpisodeKey], replayed: Sequence[EpisodeKey]
) -> tuple[int, list[EpisodeKey], list[EpisodeKey]]:
    raise NotImplementedError


def near_matches(
    unmatched_stored: Sequence[EpisodeKey], unmatched_replayed: Sequence[EpisodeKey]
) -> int:
    raise NotImplementedError
