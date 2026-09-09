"""Holiday names and semantics (mech-calendar plan step 2)."""

from datetime import date

import pytest
from booksmart.core.market_holidays import (
    CALENDAR_HORIZON_END,
    HolidaySemantics,
    resolve_holiday,
    validate_coverage,
)

from booksmart.core.contract_calendar import GCContractCalendar


@pytest.mark.small
def test_named_full_closure_resolves() -> None:
    info = resolve_holiday(date(2026, 12, 25))
    assert info.semantics == HolidaySemantics.FULL_CLOSURE
    assert info.name == "Christmas Day"


@pytest.mark.small
def test_early_close_is_named_and_its_time_is_explicitly_unsourced() -> None:
    info = resolve_holiday(date(2026, 11, 27))
    assert info.semantics == HolidaySemantics.EARLY_CLOSE
    assert info.close_time is None
    assert "unsourced" in info.time_source


@pytest.mark.small
def test_unnamed_date_is_unknown_not_ordinary() -> None:
    info = resolve_holiday(date(2026, 3, 17))
    assert info.semantics == HolidaySemantics.UNKNOWN
    assert info.semantics != HolidaySemantics.FULL_CLOSURE
    assert info.is_ordinary_trading_day is False


@pytest.mark.small
def test_early_close_is_still_a_business_day() -> None:
    assert resolve_holiday(date(2026, 11, 27)).semantics == HolidaySemantics.EARLY_CLOSE
    assert GCContractCalendar()._is_business_day(date(2026, 11, 27)) is True
    assert GCContractCalendar().calculate_option_expiry("Z", 2026) == date(2026, 11, 24)


@pytest.mark.small
def test_coverage_validation_reports_the_horizon_end() -> None:
    report = validate_coverage(date(2026, 1, 1), date(2026, 12, 31))
    assert report.covered is True
    assert report.horizon_end == CALENDAR_HORIZON_END
