"""Holiday names and semantics for the contract calendar.

Full closures carry names; early closes carry names with an unsourced
time. EARLY_CLOSE means the day is known short with the hour unsourced,
while UNKNOWN means nothing is known: only EARLY_CLOSE may be named in
a fact line, and neither may render as an ordinary trading day.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, time, timedelta
from enum import Enum

import structlog

from .contract_calendar import GCContractCalendar

logger = structlog.get_logger(__name__)


class HolidaySemantics(Enum):
    """What a date means: shut, short with unsourced hour, or unknown."""

    FULL_CLOSURE = "full_closure"
    EARLY_CLOSE = "early_close"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class HolidayInfo:
    """Resolution of one date: semantics plus naming and timing facts."""

    semantics: HolidaySemantics
    name: str | None
    close_time: time | None
    time_source: str
    # This module never certifies an ordinary day, so unknown is not ordinary.
    is_ordinary_trading_day: bool


# Name-keyed so a date moving year to year keeps its meaning. The nine
# products/cme_holidays.py names are verbatim; the generator also emits plain
# "Independence Day" (2028 on) and Juneteenth, and the early closes are ours.
HOLIDAY_SEMANTICS: dict[str, HolidaySemantics] = {
    "New Year's Day": HolidaySemantics.FULL_CLOSURE,
    "Martin Luther King Jr. Day": HolidaySemantics.FULL_CLOSURE,
    "Presidents' Day": HolidaySemantics.FULL_CLOSURE,
    "Good Friday": HolidaySemantics.FULL_CLOSURE,
    "Memorial Day": HolidaySemantics.FULL_CLOSURE,
    "Juneteenth National Independence Day": HolidaySemantics.FULL_CLOSURE,
    "Independence Day": HolidaySemantics.FULL_CLOSURE,
    "Independence Day (Observed)": HolidaySemantics.FULL_CLOSURE,
    "Labor Day": HolidaySemantics.FULL_CLOSURE,
    "Thanksgiving": HolidaySemantics.FULL_CLOSURE,
    "Christmas Day": HolidaySemantics.FULL_CLOSURE,
    "Day after Thanksgiving": HolidaySemantics.EARLY_CLOSE,
    "Christmas Eve": HolidaySemantics.EARLY_CLOSE,
    "Day before Independence Day": HolidaySemantics.EARLY_CLOSE,
}

# One year past the shipped CME table, which covers 2026; extend with it.
CALENDAR_HORIZON_END: date = date(2027, 12, 31)


def get_early_closes(year: int) -> dict[date, str]:
    """Rule-derived early closes for one year, keyed by date."""
    first = date(year, 11, 1)
    thanksgiving = first + timedelta(days=(3 - first.weekday()) % 7 + 21)
    closes = {thanksgiving + timedelta(days=1): "Day after Thanksgiving"}
    eves = ((date(year, 12, 24), "Christmas Eve"), (date(year, 7, 3), "Day before Independence Day"))
    for day, name in eves:
        # On a Friday the eve is the observed holiday itself, a full closure.
        if day.weekday() <= 3:
            closes[day] = name
    return closes


def resolve_holiday(day: date) -> HolidayInfo:
    """Resolve one date to full closure, early close, or unknown."""
    early = get_early_closes(day.year)
    if day in early:
        name = early[day]
        if HOLIDAY_SEMANTICS.get(name) is HolidaySemantics.EARLY_CLOSE:
            return HolidayInfo(HolidaySemantics.EARLY_CLOSE, name, None, "unsourced", False)
        return HolidayInfo(HolidaySemantics.UNKNOWN, name, None, "unknown", False)
    full = GCContractCalendar()._get_us_holidays(day.year)
    if day in full:
        name = full[day]
        if HOLIDAY_SEMANTICS.get(name) is HolidaySemantics.FULL_CLOSURE:
            return HolidayInfo(HolidaySemantics.FULL_CLOSURE, name, None, "n/a", False)
        return HolidayInfo(HolidaySemantics.UNKNOWN, name, None, "unknown", False)
    return HolidayInfo(HolidaySemantics.UNKNOWN, None, None, "unknown", False)


@dataclass(frozen=True)
class CoverageReport:
    """Whether a date range is answerable, plus the horizon end."""

    covered: bool
    horizon_end: date


def validate_coverage(start: date, end: date) -> CoverageReport:
    """Whether every date in the range can be answered, and the horizon end."""
    if end > CALENDAR_HORIZON_END:
        return CoverageReport(False, CALENDAR_HORIZON_END)
    remaining = (CALENDAR_HORIZON_END - end).days
    if remaining <= 60:
        logger.warning("calendar.horizon_near", days_remaining=remaining)
    return CoverageReport(True, CALENDAR_HORIZON_END)
