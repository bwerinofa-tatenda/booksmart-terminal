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

import asyncio
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field, replace
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from ..core.event_bus import EventBus
from ..core.types import Side, TradeEvent, ValueAreaAcceptanceEvent, ValueAreaExcursionEvent
from ..episodes.detectors.break_accept import BreakAcceptDetector
from ..episodes.events import EpisodeEvent
from ..indicators.volume_profile.acceptance import COUNT_RULES, ValueAreaAcceptanceTracker
from ..indicators.volume_profile.config import VolumeProfileConfig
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


# The prior the arms count against, stated once because the arms and the
# cross-check must judge the same runs by the same two numbers.
_MIN_CLOSES = 2
_MIN_VOLUME = 150
_ACCEPTANCE_CONFIG = VolumeProfileConfig(
    acceptance_min_closes=_MIN_CLOSES, acceptance_min_volume=_MIN_VOLUME
)
_LEVEL_NAMES = ("pvah", "pval", "pdh", "pdl")
# The close a minute is stamped with, and the bar that follows it. Both sit
# inside their own minute so a floored event and a bar close cannot collide.
_CLOSE_OFFSET = timedelta(seconds=59)
_BAR_OFFSET = timedelta(seconds=60)


@dataclass
class _Arm:
    """One tracker with its own bus, and what that bus collected.

    ``drained`` is how far the detector has read, because only arm 0 reaches
    it and it must read each of its events exactly once.
    """

    kind: str
    rule: str
    tracker: ValueAreaAcceptanceTracker
    collected: list[ValueAreaExcursionEvent | ValueAreaAcceptanceEvent] = field(
        default_factory=list
    )
    drained: int = 0


@dataclass
class _Boundary:
    """What every arm's value-area callable reads as a minute closes.

    The session kind reads the settled pair and each fixed kind its own
    level, and both are written once a minute rather than per trade, so a
    close is judged against the value area it closed on.
    """

    value_area: tuple[float | None, float | None] = (None, None)
    levels: dict[str, float | None] = field(default_factory=dict)


def _arm_area(
    boundary: _Boundary, kind: str
) -> Callable[[], "tuple[float | None, float | None]"]:
    if kind == "session":
        return lambda: boundary.value_area

    def fixed() -> tuple[float | None, float | None]:
        level = boundary.levels.get(kind)
        return (None, None) if level is None else (level, level)

    return fixed


def _build_arm(boundary: _Boundary, kind: str, rule: str) -> _Arm:
    bus = EventBus()
    arm = _Arm(
        kind=kind,
        rule=rule,
        tracker=ValueAreaAcceptanceTracker(
            _ACCEPTANCE_CONFIG, bus, value_area=_arm_area(boundary, kind), count_rule=rule
        ),
    )
    # One list behind both collectors, so the events stay in the order the bus
    # published them, which is the order the detector has to see them in.
    bus.subscribe(ValueAreaExcursionEvent, arm.collected.append)
    bus.subscribe(ValueAreaAcceptanceEvent, arm.collected.append)
    return arm


def _drain(detector: BreakAcceptDetector, arm: _Arm) -> list[EpisodeEvent]:
    """Hand the session arm's new events to the detector, mapped as the runner maps them."""
    resolved: list[EpisodeEvent] = []
    for event in arm.collected[arm.drained :]:
        if isinstance(event, ValueAreaAcceptanceEvent):
            resolved.extend(
                detector.on_acceptance(
                    at=event.timestamp,
                    side=event.side,
                    consecutive_closes=event.consecutive_closes,
                    volume_outside=event.volume_outside,
                )
            )
        else:
            resolved.extend(
                detector.on_excursion(
                    at=event.timestamp,
                    kind=event.kind,
                    side=event.side,
                    edge_price=event.edge_price,
                    closes=event.closes,
                    volume_outside=event.volume_outside,
                    min_closes=event.min_closes,
                    min_volume=event.min_volume,
                    instant_regime="UNKNOWN",
                    confirmed_regime="UNKNOWN",
                )
            )
    arm.drained = len(arm.collected)
    return resolved


def _arm_event(event: ValueAreaExcursionEvent | ValueAreaAcceptanceEvent) -> ArmEvent:
    """One published event as the segmented half states it."""
    minute = event.timestamp.replace(second=0, microsecond=0)
    if isinstance(event, ValueAreaAcceptanceEvent):
        return ArmEvent(
            "ACCEPTED",
            event.side,
            event.edge_price,
            event.consecutive_closes,
            event.volume_outside,
            minute,
        )
    return ArmEvent(
        event.kind, event.side, event.edge_price, event.closes, event.volume_outside, minute
    )


def _judged(minute: TapeMinute, boundary: _Boundary, kind: str) -> Judged:
    """The minute as this kind judged it, against the boundary it judged against."""
    if kind == "session":
        val, vah = boundary.value_area
    else:
        val = vah = boundary.levels.get(kind)
    return Judged(start=minute.start, close=minute.close, val=val, vah=vah, prints=minute.prints)


def _four_levels(snapshot: dict | None) -> dict[str, float | None]:
    """The four fixed levels the next session of this contract runs against."""
    if snapshot is None:
        return dict.fromkeys(_LEVEL_NAMES, None)
    return {
        "pvah": snapshot["value_area_high"],
        "pval": snapshot["value_area_low"],
        "pdh": snapshot["session_high"],
        "pdl": snapshot["session_low"],
    }


async def replay(
    sessions: Sequence[Session], profile_factory: Callable[[], VolumeProfileTracker]
) -> ReplayResult:
    """Drive the live tracker over stored tape, once per kind and count rule.

    Ten arms take the same trades, so the session value area and the four
    prior levels are counted the way the product counts them rather than the
    way this file segments them, and `cross_check` can hold the two against
    each other. The profile is read back only after the arms have been fed,
    which is what makes a close land on the value area it closed on.
    """
    profile = profile_factory()
    boundary = _Boundary()
    arms = {
        (kind, rule): _build_arm(boundary, kind, rule) for kind in KINDS for rule in COUNT_RULES
    }
    result = ReplayResult(
        judged={kind: [] for kind in KINDS},
        events={key: [] for key in arms},
        episodes=[],
        levels=[],
        profile_only=0,
    )
    # Rebuilt on the first session and on every roll, so it is never None
    # anywhere inside the loop.
    detector = None
    previous_levels: dict[str, float | None] | None = None
    previous_instrument: str | None = None

    for session in sessions:
        same_contract = previous_levels is not None and session.instrument == previous_instrument
        if not same_contract:
            detector = BreakAcceptDetector(instrument=session.instrument)
        boundary.levels = (
            dict(previous_levels) if same_contract else dict.fromkeys(_LEVEL_NAMES, None)
        )
        result.levels.append(boundary.levels)
        judged: dict[str, list[Judged]] = {kind: [] for kind in KINDS}
        last_fed: datetime | None = None

        for minute in session.minutes:
            trades = [
                TradeEvent(
                    instrument=session.instrument,
                    exchange_timestamp=minute.start,
                    price=printed.price,
                    volume=printed.volume,
                    side=Side.BUY,
                )
                for printed in minute.prints
            ]
            for trade in trades:
                profile.on_trade(trade)
            if minute.close is None:
                result.profile_only += 1
                continue
            if last_fed is not None:
                result.episodes.extend(detector.on_bar(closed_at=last_fed + _BAR_OFFSET))
            closing = TradeEvent(
                instrument=session.instrument,
                exchange_timestamp=minute.start + _CLOSE_OFFSET,
                price=minute.close,
                volume=0,
                side=Side.BUY,
            )
            for arm in arms.values():
                for trade in trades:
                    arm.tracker.on_trade(trade)
                arm.tracker.on_trade(closing)
            # The bus publishes sync by scheduling onto this loop, so the
            # collectors have not run until control comes back here.
            await asyncio.sleep(0)
            result.episodes.extend(_drain(detector, arms[("session", "minute")]))
            state = profile.get_state(session.instrument)
            boundary.value_area = (state["value_area_low"], state["value_area_high"])
            for kind in KINDS:
                judged[kind].append(_judged(minute, boundary, kind))
            last_fed = minute.start

        for kind in KINDS:
            result.judged[kind].append(judged[kind])
        result.episodes.extend(
            detector.reset(
                at=last_fed + _CLOSE_OFFSET
                if last_fed is not None
                else session.minutes[0].start
            )
        )
        previous_levels = _four_levels(profile.snapshot(session.day, session.instrument))
        previous_instrument = session.instrument
        profile.reset_session()
        for arm in arms.values():
            arm.tracker.reset_session()
        boundary.value_area = (None, None)

    for arm in arms.values():
        result.events[(arm.kind, arm.rule)] = [_arm_event(event) for event in arm.collected]
    return result


def _first_difference(expected: Sequence[ArmEvent], published: Sequence[ArmEvent]) -> int:
    """Where the two lists part company, which is the end of the shorter one."""
    for index in range(min(len(expected), len(published))):
        if expected[index] != published[index]:
            return index
    return min(len(expected), len(published))


def _shown(events: Sequence[ArmEvent], index: int) -> str:
    return str(events[index]) if index < len(events) else "no further event"


def cross_check(result: ReplayResult) -> None:
    """Raise unless every arm published exactly what its judged minutes segment into.

    The two halves are built independently, so their agreement is the
    evidence that the driver's feeding order and this module's segmentation
    still describe one count rather than two.
    """
    for kind in KINDS:
        for rule in COUNT_RULES:
            expected = expected_events(
                segment_runs(result.judged[kind], rule), _MIN_CLOSES, _MIN_VOLUME
            )
            published = result.events[(kind, rule)]
            if expected == published:
                continue
            index = _first_difference(expected, published)
            raise ReplayMismatch(
                f"{kind}/{rule} differs at event {index}: segmented "
                f"{_shown(expected, index)}, published {_shown(published, index)}; "
                f"{len(expected)} segmented against {len(published)} published"
            )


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
    """Match the stored rows against the replayed ones as multisets of whole keys.

    Both unmatched lists keep their input order, so a caller can read the
    first disagreement off the result without re-sorting anything.
    """
    pool: Counter[EpisodeKey] = Counter(replayed)
    used: Counter[EpisodeKey] = Counter()
    unmatched_stored: list[EpisodeKey] = []
    for key in stored:
        if pool[key] > 0:
            pool[key] -= 1
            used[key] += 1
        else:
            unmatched_stored.append(key)
    seen: Counter[EpisodeKey] = Counter()
    unmatched_replayed: list[EpisodeKey] = []
    for key in replayed:
        seen[key] += 1
        if seen[key] > used[key]:
            unmatched_replayed.append(key)
    return sum(used.values()), unmatched_stored, unmatched_replayed


def _one_minute_apart(stored: EpisodeKey, replayed: EpisodeKey) -> bool:
    return (
        replace(stored, minute=replayed.minute) == replayed
        and abs((replayed.minute - stored.minute).total_seconds()) == 60.0
    )


def near_matches(
    unmatched_stored: Sequence[EpisodeKey], unmatched_replayed: Sequence[EpisodeKey]
) -> int:
    """Count the pairs agreeing on everything but a minute exactly one minute away.

    Each key answers once, because one replayed row a minute out from two
    stored rows is one disagreement described twice, not two.
    """
    remaining = list(unmatched_replayed)
    pairs = 0
    for key in unmatched_stored:
        for index, other in enumerate(remaining):
            if _one_minute_apart(key, other):
                remaining.pop(index)
                pairs += 1
                break
    return pairs
