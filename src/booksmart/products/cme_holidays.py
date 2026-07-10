"""Shared CME holiday table (relocated from ``core.market_hours`` in WP1b).

All CME products (GC today; ES/NQ later) close on these dates. ``core.market_hours``
re-exports ``CME_HOLIDAYS_2026`` for backward compatibility so existing imports
(``killzones/scheduler.py``, ``ai/specialists/history.py``) keep working.
"""

from __future__ import annotations

from datetime import date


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
