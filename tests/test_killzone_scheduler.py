"""Regression tests for what survives of the killzone scheduler.

The per-killzone schedule (KILLZONES, get_current_killzone, get_next_killzone,
get_most_recent_killzone_start/end) was narrowed into the four-session model, so
the tests for those symbols went with them. What remains:

1. ``_is_dst_active()`` at DST boundary timestamps — still the frontend's twin
2. ``KillzoneScheduler.get_current_session()`` at its four UTC boundaries
3. ``session_group_window_utc()`` — the frozen spans the hi/lo calibration reads
4. ``recent_trading_dates()`` — weekend/holiday skipping
"""

from __future__ import annotations

from datetime import date, datetime, timezone
from unittest.mock import patch as _patch

import pytest

from booksmart.killzones.scheduler import (
    KillzoneScheduler,
    _is_dst_active,
    recent_trading_dates,
    session_group_window_utc,
)


# ── Phase 4a — DST Detection Regression ──────────────────────────────────────


class TestDSTDetection:
    """Verify _is_dst_active() at exact DST boundary timestamps.

    These timestamps correspond to what the frontend isUsDst() also computes.
    Both functions must agree at every boundary to keep killzone schedules aligned.
    """

    # 2026: DST starts March 8, 07:00 UTC / ends November 1, 06:00 UTC
    # 2025: DST starts March 9, 07:00 UTC / ends November 2, 06:00 UTC

    def _utc(self, year: int, month: int, day: int, hour: int, minute: int = 0) -> datetime:
        return datetime(year, month, day, hour, minute, tzinfo=timezone.utc)

    # ── 2026 March boundary ──

    def test_2026_before_dst_start_is_standard(self):
        """One minute before DST starts (March 8 06:59 UTC) → standard time."""
        dt = self._utc(2026, 3, 8, 6, 59)
        assert not _is_dst_active(dt)

    def test_2026_at_dst_start_is_dst(self):
        """Exactly at DST start (March 8 07:00 UTC) → DST active."""
        dt = self._utc(2026, 3, 8, 7, 0)
        assert _is_dst_active(dt)

    def test_2026_after_dst_start_is_dst(self):
        """One minute after DST starts (March 8 07:01 UTC) → DST active."""
        dt = self._utc(2026, 3, 8, 7, 1)
        assert _is_dst_active(dt)

    # ── 2026 November boundary ──

    def test_2026_before_dst_end_is_dst(self):
        """One minute before DST ends (November 1 05:59 UTC) → DST active."""
        dt = self._utc(2026, 11, 1, 5, 59)
        assert _is_dst_active(dt)

    def test_2026_at_dst_end_is_standard(self):
        """Exactly at DST end (November 1 06:00 UTC) → standard time."""
        dt = self._utc(2026, 11, 1, 6, 0)
        assert not _is_dst_active(dt)

    def test_2026_after_dst_end_is_standard(self):
        """One minute after DST ends (November 1 06:01 UTC) → standard time."""
        dt = self._utc(2026, 11, 1, 6, 1)
        assert not _is_dst_active(dt)

    # ── 2025 boundaries ──

    def test_2025_before_dst_start_is_standard(self):
        """2025: one minute before DST (March 9 06:59 UTC) → standard."""
        dt = self._utc(2025, 3, 9, 6, 59)
        assert not _is_dst_active(dt)

    def test_2025_at_dst_start_is_dst(self):
        """2025: exactly at DST start (March 9 07:00 UTC) → DST active."""
        dt = self._utc(2025, 3, 9, 7, 0)
        assert _is_dst_active(dt)

    def test_2025_at_dst_end_is_standard(self):
        """2025: exactly at DST end (November 2 06:00 UTC) → standard."""
        dt = self._utc(2025, 11, 2, 6, 0)
        assert not _is_dst_active(dt)

    # ── Mid-season ──

    def test_mid_summer_is_dst(self):
        """July is always DST."""
        dt = self._utc(2026, 7, 15, 12, 0)
        assert _is_dst_active(dt)

    def test_mid_winter_is_standard(self):
        """January is always standard."""
        dt = self._utc(2026, 1, 15, 12, 0)
        assert not _is_dst_active(dt)


# ── Current session (four-session model) ──────────────────────────────────────


class TestGetCurrentSession:
    """``KillzoneScheduler.get_current_session()`` at its four UTC boundaries.

    This is the successor to the deleted ``get_current_killzone()`` DST tests. It
    feeds the 30s KILLZONE_UPDATE broadcast and the brief session labels, and is
    mocked everywhere else, so these are its only direct assertions. The four
    bands are contiguous and cover all 24h — there is no OFF_HOURS gap.
    """

    def _at(self, hour: int, minute: int = 0, second: int = 0) -> str:
        """Evaluate get_current_session() as if the UTC clock read this time."""
        frozen = datetime(2026, 7, 15, hour, minute, second, tzinfo=timezone.utc)
        with _patch("booksmart.killzones.scheduler.datetime", wraps=datetime) as mock_dt:
            mock_dt.now.return_value = frozen
            return KillzoneScheduler().get_current_session()

    def test_each_band_opens_on_its_boundary_minute(self):
        assert self._at(21, 0) == "SYDNEY"
        assert self._at(0, 0) == "ASIA"
        assert self._at(7, 0) == "LONDON"
        assert self._at(13, 0) == "NEW_YORK"

    def test_each_band_still_holds_one_second_before_the_next(self):
        assert self._at(23, 59, 59) == "SYDNEY"
        assert self._at(6, 59, 59) == "ASIA"
        assert self._at(12, 59, 59) == "LONDON"
        assert self._at(20, 59, 59) == "NEW_YORK"

    def test_every_hour_of_the_day_lands_in_a_band(self):
        # No OFF_HOURS band exists; an unmapped hour would be a silent gap in the
        # KILLZONE_UPDATE broadcast rather than a visible failure.
        seen = {self._at(h) for h in range(24)}
        assert seen == {"SYDNEY", "ASIA", "LONDON", "NEW_YORK"}


# ── Session-group window span (multi-horizon hi/lo) ───────────────────────────


class TestSessionGroupWindowUtc:
    """``session_group_window_utc`` spans, pinned to literal UTC.

    The spans are FROZEN: they reproduce the windows the former killzone-derived
    schedule produced, because the liquidity-heatmap hi/lo calibration reads them
    and must stay byte-for-byte unchanged. Asserting literals rather than
    re-deriving from ``_SESSION_GROUP_SPANS`` is the point — a test that recomputed
    from the same dict would agree with any edit to it.
    """

    SOURCE_DATE = date(2026, 7, 15)  # source TZ is a fixed UTC+2, so DST is irrelevant

    def test_ny_span_is_1100_to_1940_utc(self):
        start, end = session_group_window_utc("NY", self.SOURCE_DATE)
        assert start == datetime(2026, 7, 15, 11, 0, tzinfo=timezone.utc)
        assert end == datetime(2026, 7, 15, 19, 40, tzinfo=timezone.utc)
        assert start < end
        assert start.tzinfo is timezone.utc

    def test_lon_span_is_0430_to_0930_utc(self):
        start, end = session_group_window_utc("LON", self.SOURCE_DATE)
        assert start == datetime(2026, 7, 15, 4, 30, tzinfo=timezone.utc)
        assert end == datetime(2026, 7, 15, 9, 30, tzinfo=timezone.utc)

    def test_asia_span_starts_on_the_previous_utc_day(self):
        # ASIA opens at 00:00 in the UTC+2 source schedule, so its UTC start is
        # 22:00 the day BEFORE the source date — the one span that crosses midnight.
        start, end = session_group_window_utc("ASIA", self.SOURCE_DATE)
        assert start == datetime(2026, 7, 14, 22, 0, tzinfo=timezone.utc)
        assert end == datetime(2026, 7, 15, 2, 40, tzinfo=timezone.utc)
        assert start.date() != self.SOURCE_DATE

    def test_unknown_group_raises(self):
        with pytest.raises(ValueError):
            session_group_window_utc("TOKYO", self.SOURCE_DATE)


# ── Recent trading dates (holiday/weekend skipping) ───────────────────────────


class TestRecentTradingDates:
    def test_skips_memorial_day_and_weekend(self):
        # From Fri 2026-05-29: the prior five trading dates skip Memorial Day
        # (Mon 2026-05-25) and the 23/24 weekend.
        now = datetime(2026, 5, 29, 12, 0, tzinfo=timezone.utc)
        result = recent_trading_dates(5, now=now)
        assert result == [
            date(2026, 5, 29),
            date(2026, 5, 28),
            date(2026, 5, 27),
            date(2026, 5, 26),
            date(2026, 5, 22),
        ]
        assert date(2026, 5, 25) not in result  # Memorial Day skipped

    def test_zero_returns_empty(self):
        assert recent_trading_dates(0) == []

    def test_naive_now_treated_as_utc(self):
        result = recent_trading_dates(1, now=datetime(2026, 5, 29, 12, 0))
        assert result == [date(2026, 5, 29)]

