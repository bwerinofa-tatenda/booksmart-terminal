"""Human-readable signal codes: ``DDMMYY`` + session abbreviation + sequence.

A signal's id is ``DDMMYY`` (source-tz date) followed by a session
abbreviation (``ASIA`` / ``SYD`` / ``LON`` / ``NY`` / ``OFF``) and a running per-session
sequence number, e.g. the first New-York signal on 05/06/2026 is ``050626NY1``
and the second is ``050626NY2``. The sequence is derived by the orchestrator
from the persisted count for the ``DDMMYY``+session prefix, so it is race-free
under the single signal-loop coroutine (save runs before the next emit).
"""

from __future__ import annotations

import re
from datetime import date, datetime

from ..killzones.scheduler import KILLZONE_SOURCE_TZ

# Validates an already-built signal code so the backfill stays idempotent.
SIGNAL_CODE_RE = re.compile(r"^\d{6}(ASIA|SYD|LON|NY|OFF)\d+$")

# Marks an episode emission, which shares the signals table with AI signals but
# is not one: it carries no geometry, so no reader keyed on a real signal may
# take it. Named here so the emitter and every filter read one string (D458).
EPISODE_CODE_PREFIX = "EP"


def not_episode_code_sql(column: str) -> str:
    """A raw-SQL predicate admitting every row except an episode emission.

    The ``IS NULL`` limb is load-bearing: ``NOT (col LIKE 'EP%')`` is NULL,
    not true, so without it every pre-code row is dropped too (D462).
    """
    return f"({column} IS NULL OR {column} NOT LIKE '{EPISODE_CODE_PREFIX}%')"


def session_abbrev(session: str | None) -> str:
    """Map a session label to a signal-code abbreviation.

    ``ASIA`` -> ``ASIA``, ``SYDNEY`` -> ``SYD``, ``LONDON`` -> ``LON``,
    ``NEW_YORK`` -> ``NY``, and ``OFF_HOURS`` / missing -> ``OFF``.
    """
    if session == "ASIA":
        return "ASIA"
    if session == "SYDNEY":
        return "SYD"
    if session == "LONDON":
        return "LON"
    if session == "NEW_YORK":
        return "NY"
    return "OFF"


def source_date_for(now: datetime) -> date:
    """Return the SOURCE-tz calendar date for ``now`` (UTC instant)."""
    return now.astimezone(KILLZONE_SOURCE_TZ).date()


def build_signal_code(source_date: date, session: str, seq: int) -> str:
    """Assemble a signal code from its date, session abbreviation, and sequence."""
    return f"{source_date.strftime('%d%m%y')}{session}{seq}"
