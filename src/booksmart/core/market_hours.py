"""COMEX Gold futures market hours and maintenance windows."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo


# CME/COMEX Gold futures trading hours (US/Eastern exchange time)
COMEX_GOLD_HOURS = {
    "open": time(18, 0),
    "close": time(17, 0),
    "daily_break_start": time(17, 0),
    "daily_break_end": time(18, 0),
}

CME_HOLIDAYS_2026: list[date] = [
    date(2026, 1, 1),
    date(2026, 1, 19),
    date(2026, 2, 16),
    date(2026, 4, 3),
    date(2026, 5, 25),
    date(2026, 7, 3),
    date(2026, 9, 7),
    date(2026, 11, 26),
    date(2026, 12, 25),
]

CME_HOLIDAY_NAMES: dict[date, str] = {
    date(2026, 1, 1): "New Year's Day",
    date(2026, 1, 19): "Martin Luther King Jr. Day",
    date(2026, 2, 16): "Presidents' Day",
    date(2026, 4, 3): "Good Friday",
    date(2026, 5, 25): "Memorial Day",
    date(2026, 7, 3): "Independence Day (Observed)",
    date(2026, 9, 7): "Labor Day",
    date(2026, 11, 26): "Thanksgiving",
    date(2026, 12, 25): "Christmas Day",
}

ET_TZ = ZoneInfo("America/New_York")

# Rithmic maintenance windows (typical times, check Rithmic status page)
# Usually Saturday/Sunday maintenance and brief daily maintenance
RITHMIC_MAINTENANCE_WINDOWS = [
    # Weekend maintenance while GC is fully closed on Saturday.
    {"days": [5], "start": time(0, 0), "end": time(23, 59)},
    # Daily maintenance window (very brief, typically around 22:00-23:00 UTC)
    {"days": [0, 1, 2, 3, 4], "start": time(22, 0), "end": time(22, 15)},
]


def _coerce_utc(now_utc: datetime | None) -> datetime:
    now = now_utc or datetime.now(timezone.utc)
    if now.tzinfo is None:
        return now.replace(tzinfo=timezone.utc)
    return now.astimezone(timezone.utc)


def is_gc_market_open(now_utc: datetime | None = None) -> bool:
    """Check if COMEX Gold futures market is currently open."""
    now_et = _coerce_utc(now_utc).astimezone(ET_TZ)
    day = now_et.weekday()
    current_time = now_et.time()

    if now_et.date() in CME_HOLIDAYS_2026:
        return False

    if day == 5:
        return False

    if day == 4 and current_time >= COMEX_GOLD_HOURS["close"]:
        return False

    if day == 6 and current_time < COMEX_GOLD_HOURS["open"]:
        return False

    if day in (0, 1, 2, 3):
        if (
            COMEX_GOLD_HOURS["daily_break_start"]
            <= current_time
            < COMEX_GOLD_HOURS["daily_break_end"]
        ):
            return False

    return True


def is_market_open(now_utc: datetime | None = None) -> bool:
    return is_gc_market_open(now_utc)


def is_maintenance_window(now_utc: datetime | None = None) -> bool:
    """Check if currently in a Rithmic maintenance window."""
    now = _coerce_utc(now_utc)
    day = now.weekday()
    current_time = now.time()

    for window in RITHMIC_MAINTENANCE_WINDOWS:
        if day in window["days"]:
            if window["start"] <= current_time <= window["end"]:
                return True
    return False


def get_closure_reason(
    now_utc: datetime | None = None, holiday_name: str | None = None
) -> dict | None:
    """Return a dict describing why the market is closed, or ``None`` if open.

    Extended closures (holidays, weekends) return a dict; the daily
    17:00-18:00 ET maintenance break returns ``None`` so callers can
    distinguish broadcast-worthy closures from routine breaks.
    """
    now = _coerce_utc(now_utc)
    now_et = now.astimezone(ET_TZ)
    day = now_et.weekday()
    current_time = now_et.time()

    if is_gc_market_open(now):
        return None

    if now_et.date() in CME_HOLIDAYS_2026:
        name = holiday_name or CME_HOLIDAY_NAMES.get(now_et.date(), "CME Holiday")
        key = f"holiday:{now_et.date().isoformat()}"
        return {"type": "holiday", "name": name, "next_open": "Next business day 18:00 ET", "key": key}

    # Weekend closure spans Friday close → Sunday open; use the Friday date as stable key
    if day == 5:
        friday = now_et.date() - timedelta(days=1)
        return {"type": "weekend", "name": "Weekend", "next_open": "Sunday 18:00 ET", "key": f"weekend:{friday.isoformat()}"}
    if day == 4 and current_time >= COMEX_GOLD_HOURS["close"]:
        return {"type": "weekend", "name": "Weekend", "next_open": "Sunday 18:00 ET", "key": f"weekend:{now_et.date().isoformat()}"}
    if day == 6 and current_time < COMEX_GOLD_HOURS["open"]:
        friday = now_et.date() - timedelta(days=2)
        return {"type": "weekend", "name": "Weekend", "next_open": "Today 18:00 ET", "key": f"weekend:{friday.isoformat()}"}

    # Daily break — not an extended closure
    return None


def get_market_status(now_utc: datetime | None = None) -> dict:
    """Get comprehensive market status for monitoring."""
    now = _coerce_utc(now_utc)
    now_et = now.astimezone(ET_TZ)

    market_open = is_market_open(now)
    in_maintenance = is_maintenance_window(now)

    next_open = None
    if not market_open:
        day = now_et.weekday()
        if day == 5:
            next_open = "Sunday 18:00 ET"
        elif day == 6:
            next_open = "Today 18:00 ET"
        elif day == 4 and now_et.time() >= COMEX_GOLD_HOURS["close"]:
            next_open = "Sunday 18:00 ET"
        else:
            next_open = "Today 18:00 ET (after daily break)"

    return {
        "market_open": market_open,
        "in_maintenance": in_maintenance,
        "day_of_week": now.strftime("%A"),
        "utc_time": now.strftime("%H:%M:%S"),
        "next_open": next_open,
        "expect_data": market_open and not in_maintenance,
    }
