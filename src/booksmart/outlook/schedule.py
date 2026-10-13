"""When each frame's outlook is due: a candle close or a session open, plus a settle delay."""

from __future__ import annotations

from datetime import datetime, time, timedelta, timezone
from typing import TYPE_CHECKING

from .sessions import UTC_OPEN_HOURS

if TYPE_CHECKING:
    from collections.abc import Mapping
    from zoneinfo import ZoneInfo

    from booksmart.products.base import MarketHoursSpec

# A trading day opens at 18:00 and the 4h candles run 18-22, 22-02, 02-06, 06-10, 10-14, then
# 14-17, so the last one is three hours. Close times as minutes after exchange midnight.
CLOSES = {
    "30m": tuple(range(0, 24 * 60, 30)),
    "4h": tuple(hour * 60 for hour in (2, 6, 10, 14, 17, 22)),
}

# A candle counts as closed this long after its end, so its closing minute bar is written.
SETTLE_SECONDS = 150

# The 30m frame answers on the desk bell's cadence instead: its run fires 1,740 s
# past its close, one minute before the next half-hour chime, and binds the same
# close the settle path binds (operator 2026-10-13, tasks/bias-chime-sast-2026-10-13.md).
PRE_CHIME_LAG_S = 1_740

# The session frame's marks are session opens, not candle closes. The day frame has no marks:
# it runs only on request.
SESSION = "session"
SCHEDULED = (*CLOSES, SESSION)
SESSION_OPEN = time(18, 0)  # Sydney opens with the trading day, on the exchange clock


def frame_of(value: object) -> str:
    """The scheduled frame a caller asked for; anything else is the 30m frame."""
    text = str(value or "").strip().lower()
    return text if text in SCHEDULED else "30m"


def lag_seconds(frame: str, override: int | None) -> int:
    """The seconds past a mark when its runs are due: a caller's value, or the frame's own."""
    if override is not None:
        return override
    return PRE_CHIME_LAG_S if frame_of(frame) == "30m" else SETTLE_SECONDS


def _marks_on(date, frame: str, tz: ZoneInfo) -> list[datetime]:
    """The frame's marks that fall on one exchange date, oldest first."""
    frame = frame_of(frame)
    if frame == SESSION:
        # 00:00 UTC is the evening before on the exchange clock, so it is read off the next date.
        utc_opens = [
            datetime.combine(date + timedelta(days=hour == 0), time(hour), tzinfo=timezone.utc)
            for hour in UTC_OPEN_HOURS
        ]
        marks = [mark.astimezone(tz) for mark in utc_opens]
        return sorted([*marks, datetime.combine(date, SESSION_OPEN, tzinfo=tz)])
    return [
        datetime.combine(date, time(minute // 60, minute % 60), tzinfo=tz)
        for minute in CLOSES[frame]
    ]


def next_refresh(
    now: datetime, frame: str, *, tz: ZoneInfo, settle_seconds: int | None = None
) -> datetime:
    """The first mark that is due after ``now``, a candle close or a session open.

    The lag past the mark is the frame's own: the 30m frame answers a minute
    before the next chime, the others wait out the settle delay. A naive ``now``
    is local time and so is the result; an aware ``now`` gets an aware result in
    its own zone.
    """
    settle = timedelta(seconds=lag_seconds(frame, settle_seconds))
    ny_now = (now.astimezone() if now.tzinfo is None else now).astimezone(tz)
    for day in range(2):  # a close is always at most one exchange day away
        date = ny_now.date() + timedelta(days=day)
        for mark in _marks_on(date, frame, tz):
            due = mark + settle
            if due > ny_now:
                if now.tzinfo is None:
                    return due.astimezone().replace(tzinfo=None)
                return due.astimezone(now.tzinfo)
    raise AssertionError("every day has a candle close")  # pragma: no cover


def latest_close(
    now: datetime, frame: str, *, tz: ZoneInfo, settle_seconds: int | None = None
) -> datetime:
    """The newest mark of the frame whose run has come due at ``now``."""
    settle = timedelta(seconds=lag_seconds(frame, settle_seconds))
    ny_now = now.astimezone(tz)
    for day in range(2):  # the newest settled close is at most one exchange day back
        date = ny_now.date() - timedelta(days=day)
        for close in reversed(_marks_on(date, frame, tz)):
            if close + settle <= ny_now:
                return close.astimezone(now.tzinfo)
    raise AssertionError("every day has a candle close")  # pragma: no cover


def is_scheduled_close(close_at: datetime, market_hours: MarketHoursSpec) -> bool:
    """True when the candle that closes at ``close_at`` traded: the market was open just before."""
    return market_hours.is_open(close_at - timedelta(seconds=1))


def is_scheduled_mark(frame: str, mark: datetime, market_hours: MarketHoursSpec) -> bool:
    """True when the frame runs for ``mark``: a session opened into an open market, or a candle traded."""
    if frame == SESSION:
        return market_hours.is_open(mark)
    return is_scheduled_close(mark, market_hours)


def due_runs(
    now: datetime, armed: Mapping[str, datetime], market_hours: MarketHoursSpec
) -> tuple[list[tuple[str, datetime]], dict[str, datetime]]:
    """The frames to run at ``now`` and the armed times after it. ``armed`` isn't changed."""
    tz = market_hours.tz
    runs: list[tuple[str, datetime]] = []
    after = dict(armed)
    for frame in armed:
        if now < armed[frame]:
            continue
        close = latest_close(now, frame, tz=tz)
        if is_scheduled_mark(frame, close, market_hours):
            runs.append((frame, close))
        after[frame] = next_refresh(now, frame, tz=tz)
    return runs, after
