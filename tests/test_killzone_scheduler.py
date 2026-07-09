"""Sprint 3 Phase 4: Regression tests for killzone scheduler DST detection and schedule.

Tests verify:
1. _is_dst_active() produces correct results at DST boundary timestamps
2. KILLZONES dict times match the frontend KILLZONE_SCHEDULE
3. get_current_killzone() correctly applies DST offset at boundaries
"""

from __future__ import annotations

from datetime import date, datetime, timezone
from unittest.mock import patch as _patch

from booksmart.killzones.scheduler import (
    KILLZONES,
    KillzoneScheduler,
    _is_dst_active,
    _killzone_datetime_utc,
    _parse_time,
    get_most_recent_killzone_end,
    get_most_recent_killzone_start,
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


# ── Phase 4b — Killzone Schedule Alignment ────────────────────────────────────


class TestKillzoneSchedule:
    """Verify KILLZONES dict has correct UTC+2 source times."""

    def test_all_expected_killzones_present(self):
        """Every killzone the frontend knows about must exist in the backend dict."""
        expected = {"ASIA1", "ASIA2", "ASIA3", "LON1", "LON2", "LON3", "LON4",
                    "NY1", "NY2", "NY3", "NY4", "NY5", "NY6", "NY7"}
        assert expected == set(KILLZONES.keys())

    def test_lon1_standard_times(self):
        """LON1 source schedule remains 06:30–07:25 in UTC+2 definitions."""
        start, end = KILLZONES["LON1"]
        assert start == "06:30"
        assert end == "07:25"

    def test_lon1_utc_plus_2_conversion(self):
        """LON1 converts to 04:30 UTC from UTC+2 source definitions."""
        start, _ = KILLZONES["LON1"]
        parsed = _parse_time(start)
        assert parsed.hour == 4
        assert parsed.minute == 30

    def test_ny2_standard_times(self):
        """NY2 source schedule remains 13:40–14:30 in UTC+2 definitions."""
        start, end = KILLZONES["NY2"]
        assert start == "13:40"
        assert end == "14:30"

    def test_ny2_utc_plus_2_conversion(self):
        """NY2 converts to 11:40 UTC from UTC+2 source definitions."""
        start, _ = KILLZONES["NY2"]
        parsed = _parse_time(start)
        assert parsed.hour == 11
        assert parsed.minute == 40

    def test_asia1_converts_from_utc_plus_2_and_wraps_day(self):
        """ASIA1 00:00 UTC+2 converts to 22:00 UTC on the prior UTC day."""
        start, _ = KILLZONES["ASIA1"]
        parsed = _parse_time(start)
        assert parsed.hour == 22
        assert parsed.minute == 0

    def test_asia3_standard_times(self):
        """ASIA3 source schedule is 03:40-04:40 in UTC+2 definitions."""
        start, end = KILLZONES["ASIA3"]
        assert start == "03:40"
        assert end == "04:40"

    def test_asia3_utc_plus_2_conversion(self):
        """ASIA3 converts to 01:40 UTC from UTC+2 source definitions."""
        start, _ = KILLZONES["ASIA3"]
        parsed = _parse_time(start)
        assert parsed.hour == 1
        assert parsed.minute == 40

    def test_ny5_standard_times(self):
        """NY5 (formerly LONCLOSE) source schedule is 16:40-17:30 in UTC+2 definitions."""
        start, end = KILLZONES["NY5"]
        assert start == "16:40"
        assert end == "17:30"

    def test_ny5_utc_plus_2_conversion(self):
        """NY5 (formerly LONCLOSE) converts to 14:40 UTC from UTC+2 source definitions."""
        start, _ = KILLZONES["NY5"]
        parsed = _parse_time(start)
        assert parsed.hour == 14
        assert parsed.minute == 40

    def test_no_killzone_windows_overlap(self):
        """No two killzone windows overlap in the UTC+2 source schedule.

        Each window is [start, end] in UTC+2 minutes-since-midnight; sorted by
        start, every window must end strictly before the next one begins.
        """
        def _minutes(value: str) -> int:
            hour_str, minute_str = value.split(":")
            return int(hour_str) * 60 + int(minute_str)

        windows = sorted(
            ((_minutes(start), _minutes(end)) for start, end in KILLZONES.values()),
            key=lambda window: window[0],
        )
        for (start, end), (next_start, _next_end) in zip(windows, windows[1:]):
            assert end < next_start, (
                f"window ending at {end} overlaps the next starting at {next_start}"
            )

    def test_asia3_sits_in_asia2_to_lon1_gap(self):
        """ASIA3 starts after ASIA2 ends and ends before LON1 starts (UTC+2)."""
        def _minutes(value: str) -> int:
            hour_str, minute_str = value.split(":")
            return int(hour_str) * 60 + int(minute_str)

        asia2_end = _minutes(KILLZONES["ASIA2"][1])
        asia3_start = _minutes(KILLZONES["ASIA3"][0])
        asia3_end = _minutes(KILLZONES["ASIA3"][1])
        lon1_start = _minutes(KILLZONES["LON1"][0])
        assert asia2_end < asia3_start
        assert asia3_end < lon1_start

    def test_ny5_sits_in_ny4_to_ny6_gap(self):
        """NY5 (formerly LONCLOSE) starts after NY4 ends and ends before NY6 starts (UTC+2)."""
        def _minutes(value: str) -> int:
            hour_str, minute_str = value.split(":")
            return int(hour_str) * 60 + int(minute_str)

        ny4_end = _minutes(KILLZONES["NY4"][1])
        ny5_start = _minutes(KILLZONES["NY5"][0])
        ny5_end = _minutes(KILLZONES["NY5"][1])
        ny6_start = _minutes(KILLZONES["NY6"][0])
        assert ny4_end < ny5_start
        assert ny5_end < ny6_start


# ── Phase 4c — get_current_killzone DST boundary ──────────────────────────────


class TestGetCurrentKillzoneDST:
    """Integration: scheduler correctly reports active killzone at DST boundaries."""

    scheduler = KillzoneScheduler()

    @staticmethod
    def _fake_now(year: int, month: int, day: int, hour: int, minute: int = 0) -> datetime:
        return datetime(year, month, day, hour, minute, tzinfo=timezone.utc)

    def test_lon1_active_during_standard_time(self):
        """LON1 is active at 04:35 UTC in standard time (UTC+2 source converted)."""
        fake_now = self._fake_now(2026, 1, 15, 4, 35)
        with _patch("booksmart.killzones.scheduler.datetime", wraps=datetime) as mock_dt:
            mock_dt.now.return_value = fake_now
            result = self.scheduler.get_current_killzone()
        assert result is not None
        assert result["name"] == "LON1"

    def test_lon1_active_during_dst_at_dst_adjusted_time(self):
        """During DST, LON1 still follows the UTC+2 source schedule."""
        fake_now = self._fake_now(2026, 7, 15, 4, 45)
        with _patch("booksmart.killzones.scheduler.datetime", wraps=datetime) as mock_dt:
            mock_dt.now.return_value = fake_now
            result = self.scheduler.get_current_killzone()
        assert result is not None
        assert result["name"] == "LON1"

    def test_lon1_not_active_during_dst_at_standard_start_time(self):
        """LON1 is not active before its UTC+2 source-time conversion."""
        fake_now = self._fake_now(2026, 7, 15, 4, 25)
        with _patch("booksmart.killzones.scheduler.datetime", wraps=datetime) as mock_dt:
            mock_dt.now.return_value = fake_now
            result = self.scheduler.get_current_killzone()
        assert result is None or result["name"] != "LON1"

    def test_lon1_not_active_after_end_standard(self):
        """Standard time: LON1 ends at 05:25 UTC. At 05:30 UTC it should NOT be active."""
        fake_now = self._fake_now(2026, 1, 15, 5, 30)
        with _patch("booksmart.killzones.scheduler.datetime", wraps=datetime) as mock_dt:
            mock_dt.now.return_value = fake_now
            result = self.scheduler.get_current_killzone()
        assert result is None or result["name"] != "LON1"

    def test_saturday_closed_market_has_no_active_killzone(self):
        fake_now = self._fake_now(2026, 5, 2, 11, 45)
        with _patch("booksmart.killzones.scheduler.datetime", wraps=datetime) as mock_dt:
            mock_dt.now.return_value = fake_now
            result = self.scheduler.get_current_killzone()
        assert result is None

    def test_asia3_active_during_standard_time(self):
        """ASIA3 (03:40-04:40 UTC+2 = 01:40-02:40 UTC) is active at 02:00 UTC."""
        fake_now = self._fake_now(2026, 1, 15, 2, 0)
        with _patch("booksmart.killzones.scheduler.datetime", wraps=datetime) as mock_dt:
            mock_dt.now.return_value = fake_now
            result = self.scheduler.get_current_killzone()
        assert result is not None
        assert result["name"] == "ASIA3"

    def test_asia3_active_during_dst(self):
        """During DST, ASIA3 still follows the UTC+2 source schedule (02:00 UTC)."""
        fake_now = self._fake_now(2026, 7, 15, 2, 0)
        with _patch("booksmart.killzones.scheduler.datetime", wraps=datetime) as mock_dt:
            mock_dt.now.return_value = fake_now
            result = self.scheduler.get_current_killzone()
        assert result is not None
        assert result["name"] == "ASIA3"

    def test_no_killzone_in_asia2_to_asia3_gap(self):
        """At 01:00 UTC, after ASIA2 ends (00:50 UTC) and before ASIA3 (01:40 UTC)."""
        fake_now = self._fake_now(2026, 1, 15, 1, 0)
        with _patch("booksmart.killzones.scheduler.datetime", wraps=datetime) as mock_dt:
            mock_dt.now.return_value = fake_now
            result = self.scheduler.get_current_killzone()
        assert result is None

    def test_no_killzone_in_asia3_to_lon1_gap(self):
        """At 03:00 UTC, after ASIA3 ends (02:40 UTC) and before LON1 (04:30 UTC)."""
        fake_now = self._fake_now(2026, 1, 15, 3, 0)
        with _patch("booksmart.killzones.scheduler.datetime", wraps=datetime) as mock_dt:
            mock_dt.now.return_value = fake_now
            result = self.scheduler.get_current_killzone()
        assert result is None

    def test_ny5_active_during_standard_time(self):
        """NY5 (formerly LONCLOSE; 16:40-17:30 UTC+2 = 14:40-15:30 UTC) is active at 15:00 UTC."""
        fake_now = self._fake_now(2026, 1, 15, 15, 0)
        with _patch("booksmart.killzones.scheduler.datetime", wraps=datetime) as mock_dt:
            mock_dt.now.return_value = fake_now
            result = self.scheduler.get_current_killzone()
        assert result is not None
        assert result["name"] == "NY5"

    def test_ny5_active_during_dst(self):
        """During DST, NY5 (formerly LONCLOSE) still follows the UTC+2 source schedule (15:00 UTC)."""
        fake_now = self._fake_now(2026, 7, 15, 15, 0)
        with _patch("booksmart.killzones.scheduler.datetime", wraps=datetime) as mock_dt:
            mock_dt.now.return_value = fake_now
            result = self.scheduler.get_current_killzone()
        assert result is not None
        assert result["name"] == "NY5"

    def test_no_killzone_in_ny4_to_ny5_gap(self):
        """At 14:30 UTC, after NY4 ends (14:20 UTC) and before NY5 (14:40 UTC)."""
        fake_now = self._fake_now(2026, 1, 15, 14, 30)
        with _patch("booksmart.killzones.scheduler.datetime", wraps=datetime) as mock_dt:
            mock_dt.now.return_value = fake_now
            result = self.scheduler.get_current_killzone()
        assert result is None

    def test_no_killzone_in_ny5_to_ny6_gap(self):
        """At 16:00 UTC, after NY5 ends (15:30 UTC) and before NY6 (16:40 UTC)."""
        fake_now = self._fake_now(2026, 1, 15, 16, 0)
        with _patch("booksmart.killzones.scheduler.datetime", wraps=datetime) as mock_dt:
            mock_dt.now.return_value = fake_now
            result = self.scheduler.get_current_killzone()
        assert result is None


# ── Production Bug Fix — get_next_killzone() Wrap-around ───────────────────────


class TestGetNextKillzoneWrapAround:
    """Regression: after the last converted killzone of the UTC day,
    get_next_killzone() must wrap around to the next day's ASIA1 and return
    the actual seconds until it starts.

    The original bug: the wrap-around code computed
        next_start = now.replace(hour=0, minute=0, ...)
    without checking whether that time was already in the past on the *same*
    calendar day — so between NY7-end and midnight it would compute a
    next_start that was today at 00:00 (already past), yielding a negative
    or ~86400s result instead of the correct time to tomorrow 00:00.
    """

    scheduler = KillzoneScheduler()

    def _fake_now(self, year: int, month: int, day: int, hour: int, minute: int = 0):
        """Return a UTC datetime for use as a patched now()."""
        return datetime(year, month, day, hour, minute, tzinfo=timezone.utc)

    def test_post_ny7_returns_seconds_to_next_open_killzone_not_86400(self):
        """At 21:50 UTC standard time, ASIA1 is during maintenance so ASIA2 is next.

        Before the fix this either raised or returned ~86400 (1 day) when the
        wrap-around branch failed to advance the date by one day.
        """
        fake_now = self._fake_now(2026, 1, 15, 21, 50)
        with _patch(
            "booksmart.killzones.scheduler.datetime",
            wraps=datetime,
        ) as mock_dt:
            mock_dt.now.return_value = fake_now
            result = self.scheduler.get_next_killzone()

        assert result is not None
        next_kz, seconds_until = result
        assert next_kz["name"] == "ASIA2", (
            f"Expected next KZ to be ASIA2, got {next_kz['name']}"
        )
        assert seconds_until < 7_200, (
            f"Expected seconds_until < 7200 (2h) for wrap-around to ASIA2, "
            f"got {seconds_until}s ({seconds_until / 3600:.2f}h). "
            "This indicates the wrap-around fix is not working correctly."
        )
        assert seconds_until > 0, f"seconds_until must be positive, got {seconds_until}"

    def test_post_ny7_one_minute_after_end(self):
        """At 21:41 UTC standard time, wrap-around returns ASIA2 at 23:30 UTC."""
        fake_now = self._fake_now(2026, 1, 15, 21, 41)
        with _patch(
            "booksmart.killzones.scheduler.datetime",
            wraps=datetime,
        ) as mock_dt:
            mock_dt.now.return_value = fake_now
            result = self.scheduler.get_next_killzone()

        assert result is not None
        next_kz, seconds_until = result
        assert next_kz["name"] == "ASIA2"
        assert 6500 <= seconds_until <= 6600, (
            f"Expected ~6540s until ASIA2, got {seconds_until}s"
        )

    def test_one_minute_before_midnight_returns_asia3(self):
        """At 23:59 UTC (inside ASIA2), the next future killzone is ASIA3,
        whose 03:40 UTC+2 source start converts to 01:40 UTC the next day."""
        fake_now = self._fake_now(2026, 1, 15, 23, 59)
        with _patch(
            "booksmart.killzones.scheduler.datetime",
            wraps=datetime,
        ) as mock_dt:
            mock_dt.now.return_value = fake_now
            result = self.scheduler.get_next_killzone()

        assert result is not None
        next_kz, seconds_until = result
        assert next_kz["name"] == "ASIA3"
        assert 6_000 <= seconds_until <= 6_120, (
            f"Expected ~6060s until ASIA3 at 23:59, got {seconds_until}s"
        )

    def test_mid_session_returns_correct_next_killzone(self):
        """Sanity: at 12:00 UTC (standard) NY1/NY2 have passed, so next is NY3.
        """
        fake_now = self._fake_now(2026, 1, 15, 12, 0)
        with _patch(
            "booksmart.killzones.scheduler.datetime",
            wraps=datetime,
        ) as mock_dt:
            mock_dt.now.return_value = fake_now
            result = self.scheduler.get_next_killzone()

        assert result is not None
        next_kz, seconds_until = result
        assert next_kz["name"] == "NY3", (
            f"Expected NY3 as next KZ at 12:00 UTC standard, got {next_kz['name']}"
        )
        assert 2300 <= seconds_until <= 2500, (
            f"Expected ~2400s until NY3 at 12:00 UTC, got {seconds_until}s"
        )


# ── Startup recovery helper — get_most_recent_killzone_end ────────────────────


class TestGetMostRecentKillzoneEnd:
    """``get_most_recent_killzone_end`` powers the startup-recovery window.

    It must return the UTC end of the most recently completed killzone,
    walking back across day boundaries when needed.
    """

    def test_between_lon2_and_lon3_returns_lon2_end(self):
        """At 06:43 UTC on Mon May 18 2026 (08:43 CAT) we are between
        LON2 (ends 06:30 CAT / 04:30 UTC) and LON3 (starts 09:40 CAT)."""
        now = datetime(2026, 5, 18, 6, 43, tzinfo=timezone.utc)
        result = get_most_recent_killzone_end(now)

        assert result is not None
        # LON2 ends 08:30 CAT = 06:30 UTC.
        assert result == datetime(2026, 5, 18, 6, 30, tzinfo=timezone.utc)

    def test_inside_lon3_returns_lon2_end(self):
        """At 08:00 UTC = 10:00 CAT we are inside LON3 (09:40 - 10:25 CAT)."""
        now = datetime(2026, 5, 18, 8, 0, tzinfo=timezone.utc)
        result = get_most_recent_killzone_end(now)

        # LON2 still the most recent COMPLETED killzone.
        assert result is not None
        assert result == datetime(2026, 5, 18, 6, 30, tzinfo=timezone.utc)

    def test_pre_asia1_uses_previous_day(self):
        """At 21:55 UTC = 23:55 CAT, before ASIA1 (00:00 CAT next day),
        the most recent end is NY7 from the same UTC day."""
        now = datetime(2026, 5, 18, 21, 55, tzinfo=timezone.utc)
        result = get_most_recent_killzone_end(now)

        assert result is not None
        # NY7 (formerly NY6) ends 21:40 CAT = 19:40 UTC.
        assert result == datetime(2026, 5, 18, 19, 40, tzinfo=timezone.utc)

    def test_naive_datetime_is_treated_as_utc(self):
        now_naive = datetime(2026, 5, 18, 6, 43)
        result = get_most_recent_killzone_end(now_naive)

        assert result is not None
        assert result.tzinfo is timezone.utc


# ── Startup recovery helper — get_most_recent_killzone_start ──────────────────


class TestGetMostRecentKillzoneStart:
    """``get_most_recent_killzone_start`` returns the UTC start of the most
    recently opened killzone, used to anchor the recovery window."""

    def test_between_lon2_and_lon3_returns_lon2_start(self):
        """At 06:43 UTC on Mon May 18 2026 (08:43 CAT) we are between
        LON2 (starts 07:40 CAT / 05:40 UTC) and LON3 (starts 09:40 CAT)."""
        now = datetime(2026, 5, 18, 6, 43, tzinfo=timezone.utc)
        result = get_most_recent_killzone_start(now)

        assert result is not None
        # LON2 starts 07:40 CAT = 05:40 UTC.
        assert result == datetime(2026, 5, 18, 5, 40, tzinfo=timezone.utc)

    def test_inside_lon3_returns_lon3_start(self):
        """At 08:00 UTC = 10:00 CAT we are inside LON3 (09:40 - 10:25 CAT).
        The most recent start is LON3 itself."""
        now = datetime(2026, 5, 18, 8, 0, tzinfo=timezone.utc)
        result = get_most_recent_killzone_start(now)

        assert result is not None
        # LON3 starts 09:40 CAT = 07:40 UTC.
        assert result == datetime(2026, 5, 18, 7, 40, tzinfo=timezone.utc)

    def test_pre_asia1_uses_previous_day(self):
        """At 21:55 UTC = 23:55 CAT, before ASIA1 (00:00 CAT next day),
        the most recent start is NY7 from the same UTC day."""
        now = datetime(2026, 5, 18, 21, 55, tzinfo=timezone.utc)
        result = get_most_recent_killzone_start(now)

        assert result is not None
        # NY7 (formerly NY6) starts 21:20 CAT = 19:20 UTC.
        assert result == datetime(2026, 5, 18, 19, 20, tzinfo=timezone.utc)

    def test_naive_datetime_is_treated_as_utc(self):
        now_naive = datetime(2026, 5, 18, 6, 43)
        result = get_most_recent_killzone_start(now_naive)

        assert result is not None
        assert result.tzinfo is timezone.utc


# ── Session-group window span (multi-horizon hi/lo) ───────────────────────────


class TestSessionGroupWindowUtc:
    """``session_group_window_utc`` brackets all killzones in a group."""

    def test_ny_span_on_dst_date_runs_ny1_start_to_ny7_end(self):
        # 2026-07-15 is DST-active; the span must run from NY1's start to NY7's
        # end in UTC, derived via the same DST-aware converter.
        source_date = date(2026, 7, 15)
        start, end = session_group_window_utc("NY", source_date)
        assert start == _killzone_datetime_utc(source_date, KILLZONES["NY1"][0])
        assert end == _killzone_datetime_utc(source_date, KILLZONES["NY7"][1])
        assert start < end
        assert start.tzinfo is timezone.utc

    def test_lon_span_brackets_all_lon_killzones(self):
        source_date = date(2026, 7, 15)
        start, end = session_group_window_utc("LON", source_date)
        assert start == _killzone_datetime_utc(source_date, KILLZONES["LON1"][0])
        assert end == _killzone_datetime_utc(source_date, KILLZONES["LON4"][1])

    def test_asia_span_brackets_all_asia_killzones(self):
        source_date = date(2026, 7, 15)
        start, end = session_group_window_utc("ASIA", source_date)
        assert start == _killzone_datetime_utc(source_date, KILLZONES["ASIA1"][0])
        assert end == _killzone_datetime_utc(source_date, KILLZONES["ASIA3"][1])

    def test_unknown_group_raises(self):
        import pytest

        with pytest.raises(ValueError):
            session_group_window_utc("TOKYO", date(2026, 7, 15))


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

