"""Trading-session scheduling and detection utilities.

Retains the ``KILLZONE_SOURCE_TZ`` source-timezone constant and the
``KillzoneScheduler`` class name for low-churn compatibility; the killzone-slot
machinery (slot table, activation/next-slot lookups, pre-brief run planning) has
been removed.
"""

from __future__ import annotations

import logging
from datetime import date, datetime, time, timedelta, timezone

from ..core.market_hours import CME_HOLIDAYS_2026, ET_TZ

logger = logging.getLogger(__name__)

KILLZONE_SOURCE_TZ = timezone(timedelta(hours=2))


def _is_dst_active(dt: datetime) -> bool:
    """Check if US Eastern DST is active for the given UTC datetime.

    DST starts: second Sunday in March at 2:00 AM EST (07:00 UTC)
    DST ends: first Sunday in November at 2:00 AM EDT (06:00 UTC)
    """
    year = dt.year

    # Find second Sunday in March
    march_1 = datetime(year, 3, 1, tzinfo=timezone.utc)
    days_until_sunday = (6 - march_1.weekday()) % 7
    first_sunday_march = march_1 + timedelta(days=days_until_sunday)
    second_sunday_march = first_sunday_march + timedelta(days=7)
    dst_start = second_sunday_march.replace(hour=7, minute=0)  # 2 AM EST = 7 AM UTC

    # Find first Sunday in November
    nov_1 = datetime(year, 11, 1, tzinfo=timezone.utc)
    days_until_sunday = (6 - nov_1.weekday()) % 7
    first_sunday_nov = nov_1 + timedelta(days=days_until_sunday)
    dst_end = first_sunday_nov.replace(hour=6, minute=0)  # 2 AM EDT = 6 AM UTC

    return dst_start <= dt < dst_end


# Session-group spans in the UTC+2 source schedule as ((start_h, start_m),
# (end_h, end_m)); converted to UTC in ``session_group_window_utc`` exactly as
# the former killzone-derived windows were, so the liquidity-heatmap hi/lo
# calibration is byte-for-byte unchanged.
_SESSION_GROUP_SPANS: dict[str, tuple[tuple[int, int], tuple[int, int]]] = {
    "ASIA": ((0, 0), (4, 40)),
    "LON": ((6, 30), (11, 30)),
    "NY": ((13, 0), (21, 40)),
}


def session_group_window_utc(group: str, source_date: date) -> tuple[datetime, datetime]:
    """Return the UTC (start, end) span of a session group on a date.

    ``group`` is one of ``ASIA`` / ``LON`` / ``NY``. The span is defined in the
    UTC+2 source schedule and converted to UTC (matching the historical
    windows the liquidity heatmap hi/lo calibration depends on). Raises
    ``ValueError`` for an unknown group.
    """
    span = _SESSION_GROUP_SPANS.get(group)
    if span is None:
        raise ValueError(f"unknown session group: {group!r}")
    (start_h, start_m), (end_h, end_m) = span
    start = datetime(
        source_date.year,
        source_date.month,
        source_date.day,
        start_h,
        start_m,
        tzinfo=KILLZONE_SOURCE_TZ,
    ).astimezone(timezone.utc)
    end = datetime(
        source_date.year,
        source_date.month,
        source_date.day,
        end_h,
        end_m,
        tzinfo=KILLZONE_SOURCE_TZ,
    ).astimezone(timezone.utc)
    return start, end


def _is_trading_date(d: date) -> bool:
    """True when ``d`` is a CME trading date (weekday, not a CME holiday).

    Saturday/Sunday are not trading dates; the Sunday-evening session belongs to
    Monday's trading date under the ET-session convention.
    """
    if d.weekday() >= 5:
        return False
    return d not in CME_HOLIDAYS_2026


def recent_trading_dates(n: int, *, now: datetime | None = None) -> list[date]:
    """Return the last ``n`` CME trading dates (ET), newest first.

    Walks backward from the ET trading date of ``now`` (or current UTC),
    skipping weekends and CME holidays. The current date is included only when
    it is itself a trading date.
    """
    if n <= 0:
        return []
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None:
        current = current.replace(tzinfo=timezone.utc)
    cursor = current.astimezone(ET_TZ).date()

    dates: list[date] = []
    guard = 0
    while len(dates) < n and guard < n + 30:
        if _is_trading_date(cursor):
            dates.append(cursor)
        cursor -= timedelta(days=1)
        guard += 1
    return dates


# The UTC hour each session in get_current_session's four-session model opens
# on. Kept beside it so the two cannot drift apart.
_SESSION_START_HOUR_UTC = {"SYDNEY": 21, "ASIA": 0, "LONDON": 7, "NEW_YORK": 13}


class KillzoneScheduler:
    """Trading-session detection by UTC clock time."""

    def get_current_session(self, at: datetime | None = None) -> str:
        """Return the trading session ``at`` falls in, defaulting to now (UTC).

        Four-session model (continuous 24h, no OFF_HOURS band). Boundaries are
        UTC-stable and chosen to align with the standard FX/gold session
        conventions, biased so the NY session (GC's home, highest liquidity)
        spans the US trading day:

            SYDNEY    21:00–00:00 UTC   (Sydney open; covers the GC session-open hour)
            ASIA      00:00–07:00 UTC   (Tokyo dominance after midnight UTC)
            LONDON    07:00–13:00 UTC   (London pre-open through NY pre-open)
            NEW_YORK  13:00–21:00 UTC   (New York / COMEX core)

        The CME/COMEX daily maintenance break (17:00–18:00 ET) falls inside the
        NY→SYDNEY handoff; ``is_gc_market_open()`` handles the closed-market skip
        independently, so the session buckets stay correct year-round.

        ``at`` exists for the episode layer, which stamps a session bucket onto
        tape it is replaying rather than onto the moment of the replay. Without
        it a fixture rerun at any other hour carries the replaying machine's
        session, which would corrupt the per-session-bucket fits those rows
        exist to produce. Callers that mean "now" pass nothing and are
        unaffected.
        """
        moment = at if at is not None else datetime.now(timezone.utc)
        now = moment.astimezone(timezone.utc).time()

        if now >= time(21, 0):
            # 21:00:00–23:59:59.999 — Sydney open (wraps midnight into ASIA).
            return "SYDNEY"
        if now < time(7, 0):
            # 00:00:00–06:59:59 — Tokyo dominance.
            return "ASIA"
        if now < time(13, 0):
            # 07:00:00–12:59:59 — London.
            return "LONDON"
        # 13:00:00–20:59:59 — New York / COMEX core.
        return "NEW_YORK"

    def session_start(self, at: datetime) -> datetime:
        """Return the UTC instant the session occurrence containing ``at`` began.

        For anything that must name an occurrence rather than a moment: a
        per-session sequence, a budget, a bucket key. The source-tz calendar
        date taken at ``at`` itself splits SYDNEY in two at 22:00Z, since UTC+2
        rolls there with two hours of that session still to run.

        No session crosses midnight UTC, so the start always falls on ``at``'s
        own UTC date.
        """
        moment = at.astimezone(timezone.utc)
        return moment.replace(
            hour=_SESSION_START_HOUR_UTC[self.get_current_session(moment)],
            minute=0,
            second=0,
            microsecond=0,
        )
