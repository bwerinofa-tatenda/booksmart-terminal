"""DTE is a session count, not a calendar diff, on every seam that displays it.

Friday's read of a Monday expiry is 1 DTE. The three seams are the engine's
bucket filter (the dashboard's DTE chips), the UOA detector (the 0d/1d/7d row
labels) and the history API's persisted strike rows.
"""

from __future__ import annotations

from datetime import datetime, timezone

from booksmart.options.engine import OptionsEngine
from booksmart.websocket.history_api import HistoryApi

# 2026-06-04 Thu, 06-05 Fri, 06-08 Mon. 2026-11-26 is Thanksgiving (CME closed).
THU = datetime(2026, 6, 4, 12, 0, tzinfo=timezone.utc)
FRI = datetime(2026, 6, 5, 12, 0, tzinfo=timezone.utc)
MON = datetime(2026, 6, 8, 12, 0, tzinfo=timezone.utc)


def test_monday_expiry_read_on_friday_is_one() -> None:
    assert OptionsEngine._bucket_dte(MON.replace(hour=18), FRI) == 1


def test_holiday_is_not_a_session() -> None:
    wed = datetime(2026, 11, 25, 12, 0, tzinfo=timezone.utc)
    fri_after_thanksgiving = datetime(2026, 11, 27, 18, 0, tzinfo=timezone.utc)
    assert OptionsEngine._bucket_dte(fri_after_thanksgiving, wed) == 1


def test_expiry_day_stays_zero_all_day() -> None:
    evening = datetime(2026, 6, 5, 22, 0, tzinfo=timezone.utc)
    assert OptionsEngine._bucket_dte(FRI.replace(hour=18), evening) == 0


def test_past_expiry_keeps_its_sign_and_counts_sessions() -> None:
    assert OptionsEngine._bucket_dte(THU.replace(hour=18), MON) == -2


def test_history_strike_dte_counts_sessions() -> None:
    assert HistoryApi._strike_dte("2026-06-08T18:00:00+00:00", FRI) == 1
