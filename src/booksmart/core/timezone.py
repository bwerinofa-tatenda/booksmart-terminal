"""Timezone utilities for client-facing display.

All internal storage and computation uses UTC. This module provides
utilities for converting to local time (CAT = UTC+2) for display.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

# Central Africa Time (CAT) = UTC+2, no DST
CAT = timezone(timedelta(hours=2))


def to_local(dt: datetime) -> datetime:
    """Convert UTC datetime to CAT (UTC+2) for display.

    Args:
        dt: Datetime object (assumed UTC if naive)

    Returns:
        Datetime in CAT timezone
    """
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(CAT)


def format_local(dt: datetime, fmt: str = "%H:%M") -> str:
    """Format UTC datetime as CAT string.

    Args:
        dt: Datetime object (assumed UTC if naive)
        fmt: strftime format string (default: "%H:%M")

    Returns:
        Formatted string in CAT timezone
    """
    return to_local(dt).strftime(fmt)


def format_local_datetime(dt: datetime) -> str:
    """Format UTC datetime as full CAT datetime string.

    Args:
        dt: Datetime object (assumed UTC if naive)

    Returns:
        Formatted string like "2026-03-31 13:45"
    """
    return to_local(dt).strftime("%Y-%m-%d %H:%M")
