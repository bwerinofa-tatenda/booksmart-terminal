"""Trading-day days-to-expiry, shared by the engine, the UOA detector and history.

DTE counts sessions rather than calendar days, so a Friday read of a Monday
expiry is 1. Weekends and the CME holiday table are skipped. A past expiry
keeps its negative sign and is counted the same way.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

from ..products.cme_holidays import CME_HOLIDAYS_2026

_HOLIDAYS = frozenset(CME_HOLIDAYS_2026)


def _is_session(day: date) -> bool:
    return day.weekday() < 5 and day not in _HOLIDAYS


def trading_dte(expiration: datetime, now: datetime | None = None) -> int:
    """Sessions from ``now`` to ``expiration``, counting the expiry day itself."""
    ref = (now or datetime.now(timezone.utc)).date()
    target = expiration.date()
    if target == ref:
        return 0
    step = timedelta(days=1 if target > ref else -1)
    day, count = ref, 0
    while day != target:
        day += step
        if _is_session(day):
            count += 1
    return count if target > ref else -count
