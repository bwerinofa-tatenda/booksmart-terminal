"""Session reference prices for FAILED_AUCTION, shared by the live path and the census.

Moved from ``scripts/failed_auction_census.py`` so the live detector reads the
references the census counted (tasks/book1-route-a-plan-2026-09-27.md, D2). No
live module imports ``booksmart.research``, so the prior-window extremes are
computed here rather than taken from ``research.signal_capture``.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone

from ...core.market_hours import ET_TZ
from ...products.base import MarketHoursSpec, expected_open_minutes

CASH_OPEN = time(9, 30)
CASH_CLOSE = time(16, 0)
PIT_WINDOW = (time(8, 20), time(13, 30))           # GC only
COVERAGE_MIN = 0.95
SESSION_START = time(18, 0)
SESSION_END = time(17, 0)
LOOKBACK_DAYS = 10
# A Sunday trading day's prior-week Monday is 13 days back; 14 keeps a day spare.
LOAD_DAYS = 14
# A hole in the last stored minutes must not hold a phase's references back
# (tasks/book1-route-a-plan-2026-09-27.md, W36).
READY_FALLBACK_S = 600.0
UTC = timezone.utc


@dataclass(frozen=True)
class MinuteRow:
    """One row of ``public.minute_bars``; ``at`` is the bar's start in UTC."""

    at: datetime
    instrument: str
    open: float
    high: float
    low: float
    close: float
    volume: float
    bid_volume: float | None
    ask_volume: float | None


@dataclass(frozen=True)
class Ref:
    """One reference price and the span in which a probe of it counts."""

    name: str
    price: float
    kind: str
    live_from: datetime
    live_until: datetime

    @property
    def fade_side(self) -> str:
        return "SHORT" if self.kind == "high" else "LONG"


@dataclass(frozen=True)
class Extremes:
    """The high and low of one named window."""

    high: float
    low: float
    session_date: date


def _et(day: date, at: time) -> datetime:
    return datetime.combine(day, at, tzinfo=ET_TZ).astimezone(UTC)


def trading_day(at: datetime) -> date:
    """The trading day a bar belongs to: 18:00 ET opens the next day."""
    return (at.astimezone(ET_TZ) + timedelta(hours=6)).date()


def day_bounds(day: date) -> tuple[datetime, datetime]:
    """``[18:00 ET on day - 1, 17:00 ET on day)`` in UTC."""
    return _et(day - timedelta(days=1), SESSION_START), _et(day, SESSION_END)


def in_window(rows: Sequence[MinuteRow], start: datetime, end: datetime) -> list[MinuteRow]:
    return [row for row in rows if start <= row.at < end]


def group_by_day(rows: Sequence[MinuteRow]) -> dict[date, list[MinuteRow]]:
    grouped: dict[date, list[MinuteRow]] = defaultdict(list)
    for row in sorted(rows, key=lambda r: (r.at, r.instrument)):
        grouped[trading_day(row.at)].append(row)
    return dict(grouped)


def expected_minutes(hours: MarketHoursSpec, start: datetime, end: datetime) -> int:
    return expected_open_minutes(hours, start, end)


def _covered(rows: Sequence[MinuteRow], hours: MarketHoursSpec, start: datetime,
             end: datetime) -> bool:
    expected = expected_minutes(hours, start, end)
    return expected > 0 and len(in_window(rows, start, end)) / expected >= COVERAGE_MIN


def prior_window_extremes(
    bars: Sequence[MinuteRow], at: datetime, open_: time, close: time
) -> Extremes | None:
    """The most recent ``[open_, close)`` New York window that had closed by ``at``."""
    inside = [
        bar
        for bar in bars
        if bar.at < at
        and open_ <= bar.at.astimezone(ET_TZ).time() < close
        and datetime.combine(bar.at.astimezone(ET_TZ).date(), close, tzinfo=ET_TZ) <= at
    ]
    if not inside:
        return None
    day = max(bar.at.astimezone(ET_TZ).date() for bar in inside)
    members = [bar for bar in inside if bar.at.astimezone(ET_TZ).date() == day]
    return Extremes(
        high=max(bar.high for bar in members),
        low=min(bar.low for bar in members),
        session_date=day,
    )


def _prior_cash_date(day: date, hours: MarketHoursSpec) -> date | None:
    for back in range(1, LOOKBACK_DAYS + 1):
        candidate = day - timedelta(days=back)
        if expected_minutes(hours, _et(candidate, CASH_OPEN), _et(candidate, CASH_CLOSE)):
            return candidate
    return None


def _pair(
    name: str, high: float | None, low: float | None, live_from: datetime, live_until: datetime
) -> dict[str, Ref | None]:
    return {
        f"{name}_high": None if high is None else Ref(f"{name}_high", high, "high",
                                                      live_from, live_until),
        f"{name}_low": None if low is None else Ref(f"{name}_low", low, "low",
                                                    live_from, live_until),
    }


def _session_pair(
    name: str,
    extremes: Extremes | None,
    session: date | None,
    window: tuple[time, time],
    rows: Sequence[MinuteRow],
    hours: MarketHoursSpec,
    live: tuple[datetime, datetime],
) -> dict[str, Ref | None]:
    # A whole missing session makes the helper return an older one; that is
    # a stale level, not a reference, so the date must be the calendar's.
    if extremes is None or session is None or extremes.session_date != session:
        return _pair(name, None, None, *live)
    if not _covered(rows, hours, _et(session, window[0]), _et(session, window[1])):
        return _pair(name, None, None, *live)
    return _pair(name, extremes.high, extremes.low, *live)


def _rows_pair(
    name: str, rows: Sequence[MinuteRow], covered: bool, live: tuple[datetime, datetime]
) -> dict[str, Ref | None]:
    if not covered or not rows:
        return _pair(name, None, None, *live)
    return _pair(name, max(r.high for r in rows), min(r.low for r in rows), *live)


def references(
    day: date,
    contract: str,
    rows_by_day: Mapping[date, Sequence[MinuteRow]],
    hours: MarketHoursSpec,
    *,
    pit: bool,
) -> dict[str, Ref | None]:
    """Every reference for ``day``, read from ``contract``'s bars only."""
    start, end = day_bounds(day)
    live = (start, end)

    def own(d: date) -> list[MinuteRow]:
        return [r for r in rows_by_day.get(d, ()) if r.instrument == contract]

    history = [
        r for back in range(LOOKBACK_DAYS, 0, -1) for r in own(day - timedelta(days=back))
    ]
    session = _prior_cash_date(day, hours)
    refs = _session_pair(
        "prior_rth", prior_window_extremes(history, start, CASH_OPEN, CASH_CLOSE), session,
        (CASH_OPEN, CASH_CLOSE), history, hours, live,
    )
    if pit:
        refs |= _session_pair(
            "pit", prior_window_extremes(history, start, *PIT_WINDOW), session,
            PIT_WINDOW, history, hours, live,
        )

    cash_open = _et(day, CASH_OPEN)
    overnight = in_window(own(day), start, cash_open)
    refs |= _rows_pair(
        "overnight", overnight, _covered(overnight, hours, start, cash_open), (cash_open, end)
    )

    prior = max((d for d, rows in rows_by_day.items() if d < day and rows), default=None)
    if prior is None:
        refs |= _pair("prior_day", None, None, *live)
    else:
        lo, hi = day_bounds(prior)
        rows = in_window(own(prior), lo, hi)
        refs |= _rows_pair("prior_day", rows, _covered(rows, hours, lo, hi), live)

    monday = day - timedelta(days=day.weekday() + 7)
    week = [monday + timedelta(days=k) for k in range(5)]
    rows, expected = [], 0
    for d in week:
        lo, hi = day_bounds(d)
        rows += in_window(own(d), lo, hi)
        expected += expected_minutes(hours, lo, hi)
    week_covered = expected > 0 and len(rows) / expected >= COVERAGE_MIN
    refs |= _rows_pair("prior_week", rows, week_covered, live)
    return refs


def reference_phase(now: datetime) -> tuple[date, bool]:
    """The trading day ``now`` falls in, and whether that day's cash session has opened."""
    day = trading_day(now)
    return day, now >= _et(day, CASH_OPEN)


def phase_boundary(phase: tuple[date, bool]) -> datetime:
    """When a phase's references go live: the cash open, else the session start."""
    day, cash_opened = phase
    return _et(day, CASH_OPEN) if cash_opened else day_bounds(day)[0]


def last_open_minute_before(hours: MarketHoursSpec, at: datetime) -> datetime | None:
    """The start of the last whole minute before ``at`` in which the market was open."""
    cursor = at.replace(second=0, microsecond=0) - timedelta(minutes=1)
    floor = at - timedelta(days=LOOKBACK_DAYS)
    while cursor >= floor:
        if hours.is_open(cursor):
            return cursor
        cursor -= timedelta(minutes=1)
    return None


def live_references(
    day: date, contract: str, rows: Sequence[MinuteRow], hours: MarketHoursSpec, *, pit: bool
) -> list[Ref]:
    """The references ``day`` carries for ``contract``; on GC the pit window replaces RTH."""
    refs = references(day, contract, group_by_day(rows), hours, pit=pit)
    if pit:
        del refs["prior_rth_high"], refs["prior_rth_low"]
    return [ref for ref in refs.values() if ref is not None]
