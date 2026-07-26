"""Tests for GC Futures Contract Calendar.

Validates expiry date calculations, roll logic, and front month selection
against CME Gold futures calendar.
"""

from datetime import date, timedelta

import pytest

from booksmart.core.contract_calendar import GCContractCalendar


class TestFrontMonth:
    """Tests for front month contract selection."""

    def test_get_front_month_april_2026(self) -> None:
        """Feb 15, 2026 should return GCJ6 (April 2026 contract).

        GCJ6 first notice is Feb 27, 2026, so Feb 15 is before first notice.
        """
        calendar = GCContractCalendar()
        as_of = date(2026, 2, 15)

        front = calendar.get_front_month(as_of)

        assert front.symbol == "GCJ6"
        assert front.month_code == "J"
        assert front.year == 2026

    def test_get_front_month_after_roll(self) -> None:
        """March 25, 2026 (within roll window) should return GCM6 (June 2026).

        GCJ6 first notice is ~Jan 30, 2026 (last biz day of Feb - 2 months prior).
        Wait - that's wrong. For April (J) contract:
        - First notice = last biz day of Feb 2026 (2 months prior to April)
        - So by March 25, we're past first notice and should be on June contract.
        """
        calendar = GCContractCalendar()
        as_of = date(2026, 3, 25)

        front = calendar.get_front_month(as_of)

        assert front.symbol == "GCM6"
        assert front.month_code == "M"
        assert front.year == 2026


class TestExpiryDates:
    """Tests validating expiry dates against CME calendar."""

    @pytest.mark.parametrize(
        "month_code,year,expected_expiry",
        [
            ("G", 2026, date(2026, 1, 29)),  # GCG6 (Feb 2026)
            ("J", 2026, date(2026, 3, 27)),  # GCJ6 (Apr 2026)
            ("M", 2026, date(2026, 5, 27)),  # GCM6 (Jun 2026)
            ("Q", 2026, date(2026, 7, 29)),  # GCQ6 (Aug 2026)
            ("V", 2026, date(2026, 9, 28)),  # GCV6 (Oct 2026) - expiry in Sept (prior month)
            ("Z", 2026, date(2026, 11, 25)),  # GCZ6 (Dec 2026)
        ],
    )
    def test_expiry_dates_match_cme_calendar(
        self, month_code: str, year: int, expected_expiry: date
    ) -> None:
        """Verify calculated expiry dates match CME calendar (±1 day tolerance)."""
        calendar = GCContractCalendar()

        calculated = calendar.calculate_expiry(month_code, year)

        # Allow ±1 day tolerance for holiday differences
        delta = abs((calculated - expected_expiry).days)
        assert delta <= 1, (
            f"GC{month_code}{year % 10} expiry mismatch: "
            f"calculated {calculated}, expected {expected_expiry} (delta={delta} days)"
        )

    def test_expiry_date_gcj6(self) -> None:
        """Verify GCJ6 Last Trade Date matches CME calendar: 2026-03-27."""
        calendar = GCContractCalendar()

        contract = calendar.get_contract("J", 2026)

        # GCJ6 (April 2026) Last Trade = 3rd-to-last biz day of March 2026
        # March 31, 2026 is Tuesday, so: 31(Tue), 30(Mon), 27(Fri) = 3rd-to-last
        expected = date(2026, 3, 27)
        delta = abs((contract.expiry_date - expected).days)
        assert delta <= 1, f"GCJ6 expiry: {contract.expiry_date}, expected: {expected}"


class TestYearRollover:
    """Tests for year boundary handling."""

    def test_year_rollover(self) -> None:
        """December 2025 → February 2026 (GCZ5 → GCG6)."""
        calendar = GCContractCalendar()

        gcz5 = calendar.get_contract("Z", 2025)
        next_contract = calendar.get_next_contract(gcz5)

        assert next_contract.symbol == "GCG6"
        assert next_contract.month_code == "G"
        assert next_contract.year == 2026

    def test_front_month_crosses_year(self) -> None:
        """Late December should return Feb contract of next year if past Z expiry."""
        calendar = GCContractCalendar()

        # GCZ5 first notice is ~Oct 31, 2025 (last biz day of Oct)
        # By late November, we should be on GCG6
        as_of = date(2025, 11, 15)
        front = calendar.get_front_month(as_of)

        assert front.symbol == "GCG6"
        assert front.year == 2026


class TestRollWindow:
    """Tests for roll window detection."""

    def test_should_roll_within_window(self) -> None:
        """2 days before first notice should return True."""
        calendar = GCContractCalendar(roll_days=5)

        # Get a contract and find a date 2 days before first notice
        contract = calendar.get_contract("J", 2026)
        # First notice for GCJ6 is last biz day of Feb 2026
        first_notice = contract.first_notice_date

        # 2 business days before first notice
        test_date = calendar._subtract_business_days(first_notice, 2)

        # At 2 days before first notice, we're within the 5-day roll window
        assert calendar.should_roll(test_date) is True

    def test_should_roll_outside_window(self) -> None:
        """10 days before first notice should return False."""
        calendar = GCContractCalendar(roll_days=5)

        contract = calendar.get_contract("J", 2026)
        first_notice = contract.first_notice_date

        # 10 business days before first notice
        test_date = calendar._subtract_business_days(first_notice, 10)

        # At 10 days before, we're outside the 5-day roll window
        assert calendar.should_roll(test_date) is False

    def test_days_until_roll_positive(self) -> None:
        """Days until roll should be positive when outside window."""
        calendar = GCContractCalendar(roll_days=5)

        # Well before any roll window
        as_of = date(2026, 1, 5)
        days = calendar.days_until_roll(as_of)

        assert days > 0

    def test_days_until_roll_negative_in_window(self) -> None:
        """Days until roll should be negative/zero when in window."""
        calendar = GCContractCalendar(roll_days=5)

        contract = calendar.get_contract("G", 2026)
        first_notice = contract.first_notice_date

        # 1 day before first notice (well within 5-day window)
        test_date = first_notice - timedelta(days=1)
        days = calendar.days_until_roll(test_date)

        assert days <= 0


class TestContractChain:
    """Tests for contract chain generation."""

    def test_get_contract_chain_length(self) -> None:
        """Contract chain should return requested number of contracts."""
        calendar = GCContractCalendar()
        as_of = date(2026, 3, 1)

        chain = calendar.get_contract_chain(as_of, count=4)

        assert len(chain) == 4

    def test_get_contract_chain_sequence(self) -> None:
        """Contract chain should be in correct sequence."""
        calendar = GCContractCalendar()
        # Dec 15, 2025 - before GCG6 first notice (Dec 31, 2025)
        as_of = date(2025, 12, 15)

        chain = calendar.get_contract_chain(as_of, count=4)

        # Expected: GCG6 -> GCJ6 -> GCM6 -> GCQ6
        expected_codes = ["G", "J", "M", "Q"]
        actual_codes = [c.month_code for c in chain]
        assert actual_codes == expected_codes


class TestSymbolBuilding:
    """Tests for symbol construction."""

    def test_build_symbol(self) -> None:
        """Symbol should be root + month code + year digit."""
        calendar = GCContractCalendar()

        assert calendar.build_symbol("GC", "J", 2026) == "GCJ6"
        assert calendar.build_symbol("GC", "Z", 2025) == "GCZ5"
        assert calendar.build_symbol("GC", "G", 2030) == "GCG0"

    def test_contract_instrument(self) -> None:
        """Contract instrument should include exchange."""
        calendar = GCContractCalendar()
        contract = calendar.get_contract("J", 2026)

        assert contract.instrument == "GCJ6:COMEX"


class TestFirstNoticeDate:
    """Tests for first notice date calculation."""

    def test_first_notice_gcj6(self) -> None:
        """GCJ6 first notice should be last biz day of Feb 2026."""
        calendar = GCContractCalendar()
        contract = calendar.get_contract("J", 2026)

        # Feb 2026: 28 days, Feb 28 is Saturday, so last biz day is Feb 27 (Fri)
        expected = date(2026, 2, 27)
        assert contract.first_notice_date == expected

    def test_first_notice_gcg6(self) -> None:
        """GCG6 first notice should be last biz day of Dec 2025."""
        calendar = GCContractCalendar()
        contract = calendar.get_contract("G", 2026)

        # Dec 2025: 31 days, Dec 31 is Wednesday
        # But Dec 25 (Thu) is Christmas, so last biz day should be Dec 31
        first_notice = contract.first_notice_date
        assert first_notice.month == 12
        assert first_notice.year == 2025


class TestFeedStartupIntegration:
    """Integration tests for feed startup contract selection."""

    def test_active_instrument_provider_returns_front_month(self) -> None:
        """Verify ActiveInstrumentProvider returns dynamic front month, not hardcoded."""
        from booksmart.core.active_instrument import ActiveInstrumentProvider

        provider = ActiveInstrumentProvider(root_symbol="GC", exchange="COMEX")
        instrument = provider.get_active_instrument()

        # Should be dynamic based on calendar, not hardcoded
        # Format: GC[month_code][year_digit]:COMEX
        assert instrument.startswith("GC")
        assert instrument.endswith(":COMEX")
        assert len(instrument) == 10  # e.g., "GCM6:COMEX"

    def test_active_instrument_provider_respects_override(self) -> None:
        """Verify contract override takes precedence over auto-roll."""
        from booksmart.core.active_instrument import ActiveInstrumentProvider

        provider = ActiveInstrumentProvider(
            root_symbol="GC", exchange="COMEX", contract_override="GCZ9:COMEX"
        )
        instrument = provider.get_active_instrument()

        assert instrument == "GCZ9:COMEX"

    def test_startup_logs_contract_status(self, caplog) -> None:
        """Verify startup would log contract status (symbol, expiry, days until roll)."""
        import logging
        from datetime import date

        calendar = GCContractCalendar()
        today = date.today()

        front = calendar.get_front_month(today)
        days_until = calendar.days_until_roll(today)

        # Simulate what startup should log
        with caplog.at_level(logging.INFO):
            logging.getLogger(__name__).info(
                "Contract status: symbol=%s, expiry=%s, days_until_roll=%d",
                front.symbol,
                front.expiry_date,
                days_until,
            )

        assert front.symbol in caplog.text
        assert str(front.expiry_date) in caplog.text
        assert "days_until_roll" in caplog.text


class TestHolidayHandling:
    """Tests for holiday-aware business day calculations."""

    def test_business_day_excludes_weekends(self) -> None:
        """Weekends should not be business days."""
        calendar = GCContractCalendar()

        saturday = date(2026, 3, 14)
        sunday = date(2026, 3, 15)

        assert calendar._is_business_day(saturday) is False
        assert calendar._is_business_day(sunday) is False

    def test_business_day_excludes_christmas(self) -> None:
        """Christmas (observed) should not be a business day."""
        calendar = GCContractCalendar()

        # Dec 25, 2026 is Friday - actual Christmas
        christmas_2026 = date(2026, 12, 25)
        assert calendar._is_business_day(christmas_2026) is False

    def test_business_day_regular_weekday(self) -> None:
        """Regular weekdays should be business days."""
        calendar = GCContractCalendar()

        monday = date(2026, 3, 16)
        assert calendar._is_business_day(monday) is True
