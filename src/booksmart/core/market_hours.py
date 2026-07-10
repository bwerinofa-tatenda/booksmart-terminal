"""COMEX Gold futures market hours and maintenance windows.

The canonical trading-hours logic now lives on ``products.MarketHoursSpec``
(see ``products/gc.py``). ``is_gc_market_open`` / ``get_closure_reason`` are
deprecated shims that delegate to the GC spec (single source of truth); new
code should resolve ``products.get_product(...).market_hours`` directly. The
CME holiday table moved to ``products.cme_holidays`` and is re-exported here
(via ``__getattr__``) for backward compatibility. ``ET_TZ`` and
``is_maintenance_window`` stay here as Rithmic platform facts.
"""

from __future__ import annotations

from datetime import datetime, time, timezone
from zoneinfo import ZoneInfo


# CME/COMEX Gold futures trading hours (US/Eastern exchange time)
COMEX_GOLD_HOURS = {
    "open": time(18, 0),
    "close": time(17, 0),
    "daily_break_start": time(17, 0),
    "daily_break_end": time(18, 0),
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
    """Deprecated shim — delegates to the GC product spec (single source of truth).

    Retained for the internal ``is_market_open`` / ``get_market_status`` chain
    and external callers; new code should use the product's
    ``market_hours.is_open(...)``.
    """
    from ..products.gc import GC

    return GC.market_hours.is_open(now_utc)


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
    """Deprecated shim — delegates to the GC product spec's market hours."""
    from ..products.gc import GC

    return GC.market_hours.get_closure_reason(now_utc, holiday_name=holiday_name)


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


def __getattr__(name: str):
    # Compatibility re-export: the shared CME holiday table moved to
    # ``products.cme_holidays`` in WP1b. Existing ``from ..core.market_hours
    # import CME_HOLIDAYS_2026`` imports keep working via PEP 562.
    if name in ("CME_HOLIDAYS_2026", "CME_HOLIDAY_NAMES"):
        from ..products import cme_holidays

        return getattr(cme_holidays, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
