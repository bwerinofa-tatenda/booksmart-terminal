"""Holiday names and semantics (mech-calendar plan step 2)."""

from datetime import date

import pytest

from booksmart.core.contract_calendar import GCContractCalendar
from booksmart.core.market_holidays import (
    CALENDAR_HORIZON_END,
    HolidaySemantics,
    resolve_holiday,
    validate_coverage,
)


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
@pytest.mark.parametrize(
    ("day", "name"),
    [
        (date(2026, 12, 24), "Christmas Eve"),
        (date(2028, 7, 3), "Day before Independence Day"),
    ],
)
def test_weekday_christmas_eve_and_july_third_are_early_closes(day: date, name: str) -> None:
    info = resolve_holiday(day)
    assert (info.semantics, info.name) == (HolidaySemantics.EARLY_CLOSE, name), day
    assert info.close_time is None


@pytest.mark.small
@pytest.mark.parametrize(
    ("day", "semantics", "name"),
    [
        (date(2026, 7, 2), HolidaySemantics.UNKNOWN, None),
        (date(2026, 7, 3), HolidaySemantics.FULL_CLOSURE, "Independence Day (Observed)"),
        (date(2027, 12, 24), HolidaySemantics.FULL_CLOSURE, "Christmas Day"),
        (date(2027, 12, 31), HolidaySemantics.UNKNOWN, None),
    ],
)
def test_early_close_rules_leave_observed_closures_and_ordinary_days_alone(
    day: date, semantics: HolidaySemantics, name: str | None
) -> None:
    info = resolve_holiday(day)
    assert (info.semantics, info.name) == (semantics, name), day


@pytest.mark.small
def test_coverage_validation_reports_the_horizon_end() -> None:
    report = validate_coverage(date(2026, 1, 1), date(2026, 12, 31))
    assert report.covered is True
    assert report.horizon_end == CALENDAR_HORIZON_END
