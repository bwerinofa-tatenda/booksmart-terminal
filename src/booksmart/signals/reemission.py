"""First-loop re-emission classification for mech signals (D517)."""

from __future__ import annotations

from datetime import datetime

FIRST_LOOP_SECONDS = 660.0
"""Bound on the first loop after a directive flip. See plan O4-2 for the margin."""


def classify_reemission(
    signal_ts: datetime, run_start: datetime | None
) -> tuple[str, float | None]:
    """Classify a mech signal against the start of its directive run.

    Args:
        signal_ts: the signal's own timestamp, tz-aware UTC.
        run_start: the first directive of the run in force, or None.

    Returns:
        ("first" | "repeat" | "unknown", seconds since the flip or None).
    """
    if run_start is None:
        return ("unknown", None)
    seconds = (signal_ts - run_start).total_seconds()
    return ("first" if seconds < FIRST_LOOP_SECONDS else "repeat", seconds)
