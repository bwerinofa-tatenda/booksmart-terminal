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
    "killzone, expected",
    [
        ("ASIA1", "ASIA"),
        ("ASIA3", "ASIA"),
        ("LON1", "LON"),
        ("LON4", "LON"),
        ("LONCLOSE", "LON"),
        ("NY1", "NY"),
        ("NY7", "NY"),
    ],
)
def test_session_abbrev_from_killzone_prefix(killzone, expected):
    # Killzone prefix wins regardless of the (possibly conflicting) session.
    assert session_abbrev(killzone, None) == expected
    assert session_abbrev(killzone, "OFF_HOURS") == expected


@pytest.mark.parametrize(
    "session, expected",
    [
        ("ASIA", "ASIA"),
        ("LONDON", "LON"),
        ("NEW_YORK", "NY"),
        ("OFF_HOURS", "OFF"),
        (None, "OFF"),
        ("", "OFF"),
    ],
)
def test_session_abbrev_from_session_when_no_killzone(session, expected):
    assert session_abbrev(None, session) == expected
    assert session_abbrev("", session) == expected


def test_session_abbrev_unknown_killzone_falls_back_to_session():
    # A killzone that matches no prefix falls through to the session label.
    assert session_abbrev("WEEKLY", "NEW_YORK") == "NY"
    assert session_abbrev("WEEKLY", None) == "OFF"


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
    for session in ("ASIA", "LON", "NY", "OFF"):
        code = build_signal_code(date(2026, 6, 5), session, 7)
        assert SIGNAL_CODE_RE.match(code), code


def test_signal_code_regex_rejects_non_codes():
    assert SIGNAL_CODE_RE.match("3") is None  # legacy int id
    assert SIGNAL_CODE_RE.match("050626XYZ1") is None  # bad session
    assert SIGNAL_CODE_RE.match("050626NY") is None  # missing sequence
    assert SIGNAL_CODE_RE.match("5626NY1") is None  # short date
    assert SIGNAL_CODE_RE.match("") is None
