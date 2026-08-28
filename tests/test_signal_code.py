"""Unit tests for the human-readable signal-code helpers."""

from __future__ import annotations

from datetime import date, datetime, timezone

import pytest

from booksmart.signals.signal_code import (
    SIGNAL_CODE_RE,
    build_signal_code,
    session_abbrev,
    source_date_for,
)


@pytest.mark.parametrize(
    "session, expected",
    [
        ("SYDNEY", "SYD"),
        ("ASIA", "ASIA"),
        ("LONDON", "LON"),
        ("NEW_YORK", "NY"),
    ],
)
def test_session_abbrev_maps_each_live_session(session, expected):
    assert session_abbrev(session) == expected


@pytest.mark.parametrize("session", ["OFF_HOURS", None, "", "WEEKLY", "NY1", "new_york"])
def test_session_abbrev_falls_back_to_off(session):
    # Anything outside the four-session model — including the retired killzone
    # names and a wrong-case label — is OFF rather than an error.
    assert session_abbrev(session) == "OFF"


def test_every_session_the_scheduler_emits_survives_into_a_valid_code():
    """Cross-module pin: get_current_session() ▸ session_abbrev() ▸ SIGNAL_CODE_RE.

    A session the scheduler can return but ``session_abbrev`` does not know would
    silently label every signal in that band ``OFF``, and a code the regex rejects
    breaks the backfill's idempotence check. Neither failure is visible from
    inside either module alone.
    """
    from unittest.mock import patch

    from booksmart.killzones.scheduler import KillzoneScheduler

    sessions = set()
    with patch("booksmart.killzones.scheduler.datetime", wraps=datetime) as mock_dt:
        for hour in range(24):
            mock_dt.now.return_value = datetime(2026, 6, 5, hour, tzinfo=timezone.utc)
            sessions.add(KillzoneScheduler().get_current_session())
    assert sessions == {"SYDNEY", "ASIA", "LONDON", "NEW_YORK"}

    for session in sessions:
        abbrev = session_abbrev(session)
        assert abbrev != "OFF", session
        assert SIGNAL_CODE_RE.match(build_signal_code(date(2026, 6, 5), abbrev, 1))


def test_build_signal_code_format():
    assert build_signal_code(date(2026, 6, 5), "NY", 1) == "050626NY1"
    assert build_signal_code(date(2026, 6, 5), "NY", 2) == "050626NY2"
    assert build_signal_code(date(2026, 6, 5), "ASIA", 3) == "050626ASIA3"
    assert build_signal_code(date(2026, 12, 31), "OFF", 10) == "311226OFF10"


def test_source_date_uses_killzone_source_tz():
    # 12:00 UTC -> 14:00 UTC+2, same calendar date.
    midday = datetime(2026, 6, 5, 12, 0, tzinfo=timezone.utc)
    assert source_date_for(midday) == date(2026, 6, 5)


def test_source_date_rollover_past_2200_utc():
    # 22:30 UTC -> 00:30 UTC+2 the NEXT day: the source date rolls forward.
    late = datetime(2026, 6, 5, 22, 30, tzinfo=timezone.utc)
    assert source_date_for(late) == date(2026, 6, 6)


def test_signal_code_regex_matches_built_codes():
    for session in ("SYD", "ASIA", "LON", "NY", "OFF"):
        code = build_signal_code(date(2026, 6, 5), session, 7)
        assert SIGNAL_CODE_RE.match(code), code


@pytest.mark.parametrize(
    "column, table",
    [("signal_code", "signals"), ("s.signal_code", "signals s")],
)
def test_not_episode_code_sql_keeps_ai_rows_and_legacy_nulls_but_drops_emissions(column, table):
    """The raw-SQL half of the filter every non-ORM reader of ``signals`` needs.

    Two replay harnesses read that table with their own SQL and neither could
    exclude an emission: the construction replay filters only
    ``signal_type IN ('LONG','SHORT')``, which an emission matches because
    ``BiasLedger.SIDES`` is that exact pair, and the emission-decision replay
    has no ``WHERE`` clause at all.

    Executed against an engine rather than pattern-matched, because the defect
    it pins is three-valued logic: ``NOT (NULL LIKE 'EP%')`` is NULL and not
    true, so the ``IS NULL`` limb is the whole of what keeps a pre-code legacy
    row in the population (D462).

    The alias arm shows the output survives aliasing; it does NOT pin the
    qualification, and a mutant ignoring ``column`` survives both arms.
    """
    import sqlite3

    from booksmart.signals.signal_code import not_episode_code_sql

    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE signals (signal_code TEXT)")
    db.executemany(
        "INSERT INTO signals VALUES (?)",
        [("250826NY1",), (None,), ("EP250826NY1",)],
    )
    rows = db.execute(
        f"SELECT signal_code FROM {table} WHERE {not_episode_code_sql(column)}"
    ).fetchall()
    assert {r[0] for r in rows} == {"250826NY1", None}


def test_signal_code_regex_rejects_non_codes():
    assert SIGNAL_CODE_RE.match("3") is None  # legacy int id
    assert SIGNAL_CODE_RE.match("050626XYZ1") is None  # bad session
    assert SIGNAL_CODE_RE.match("050626NY") is None  # missing sequence
    assert SIGNAL_CODE_RE.match("5626NY1") is None  # short date
    assert SIGNAL_CODE_RE.match("") is None
