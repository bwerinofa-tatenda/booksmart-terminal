"""WP8 — EquityIndexContractCalendar (ES / NQ) tests.

ES and NQ trade the quarterly cycle H/M/U/Z (Mar/Jun/Sep/Dec), cash-settled, with
Last Trade Date = the third Friday of the contract month (holiday-adjusted) and
First Notice Date := expiry (no delivery notice). Verified against the known 2026
third Fridays: Mar 20, Jun 19, Sep 18, Dec 18 — with June's third Friday (June 19)
falling on Juneteenth, so the LTD rolls back to Thursday June 18.
"""

from datetime import date

import pytest

from booksmart.core.contract_calendar import EquityIndexContractCalendar

# Raw third Fridays (weekday 4) for the quarterly months.
_2026_THIRD_FRIDAYS = {
    "H": date(2026, 3, 20),
    "M": date(2026, 6, 19),
    "U": date(2026, 9, 18),
    "Z": date(2026, 12, 18),
}
# Holiday-adjusted Last Trade Dates: June 2026's third Friday (June 19) is
# Juneteenth (a CME holiday), so the LTD rolls back to the prior business day.
_2026_LTD = {**_2026_THIRD_FRIDAYS, "M": date(2026, 6, 18)}


def _es() -> EquityIndexContractCalendar:
    return EquityIndexContractCalendar(root="ES", exchange="CME")


def _nq() -> EquityIndexContractCalendar:
    return EquityIndexContractCalendar(root="NQ", exchange="CME")


class TestThirdFridayExpiry:
    @pytest.mark.parametrize("month_code,expected", list(_2026_LTD.items()))
    def test_expiry_is_third_friday(self, month_code: str, expected: date) -> None:
        cal = _es()
        got = cal.calculate_expiry(month_code, 2026)
        assert got == expected
        # Every LTD is a business day (Friday, or the prior business day when the
        # third Friday is a holiday).
        assert got.weekday() < 5

    def test_juneteenth_holiday_adjusts_june_expiry(self) -> None:
        """June 2026's third Friday is Juneteenth (June 19) → LTD rolls to June 18."""
        cal = _es()
        assert _2026_THIRD_FRIDAYS["M"].weekday() == 4  # June 19 is a Friday
        got = cal.calculate_expiry("M", 2026)
        assert got == date(2026, 6, 18)  # holiday-adjusted, NOT June 19
        assert got.weekday() == 3  # Thursday

    @pytest.mark.parametrize("month_code,expected", list(_2026_LTD.items()))
    def test_first_notice_equals_expiry(self, month_code: str, expected: date) -> None:
        """Cash-settled: FND := expiry (roll window measured off it)."""
        cal = _es()
        assert cal.calculate_first_notice(month_code, 2026) == expected

    def test_nq_shares_the_same_calendar_rule(self) -> None:
        nq = _nq()
        for mc, expected in _2026_LTD.items():
            assert nq.calculate_expiry(mc, 2026) == expected


class TestContractIdentity:
    def test_build_symbol_and_instrument(self) -> None:
        es, nq = _es(), _nq()
        assert es.build_symbol("ES", "U", 2026) == "ESU6"
        assert nq.build_symbol("NQ", "Z", 2026) == "NQZ6"
        assert es.get_contract("U", 2026).instrument == "ESU6:CME"
        assert nq.get_contract("H", 2026).instrument == "NQH6:CME"

    def test_contract_months_are_quarterly(self) -> None:
        assert _es().contract_months == (3, 6, 9, 12)


class TestFrontMonthAndRoll:
    def test_front_month_before_expiry(self) -> None:
        """The day before Sep 18 expiry, the Sep (U) contract is still front."""
        front = _es().get_front_month(date(2026, 9, 17))
        assert front.symbol == "ESU6"
        assert front.month_code == "U"

    def test_front_month_after_expiry_rolls_to_next_quarter(self) -> None:
        """The day after Sep 18 expiry, the front rolls to Dec (Z)."""
        front = _es().get_front_month(date(2026, 9, 19))
        assert front.symbol == "ESZ6"
        assert front.month_code == "Z"

    def test_next_contract_sequence_wraps_year(self) -> None:
        cal = _nq()
        z6 = cal.get_contract("Z", 2026)
        h7 = cal.get_next_contract(z6)
        assert h7.symbol == "NQH7"
        assert h7.month_code == "H"
        assert h7.year == 2027

    def test_should_roll_within_window(self) -> None:
        cal = EquityIndexContractCalendar(root="ES", exchange="CME", roll_days=5)
        u6 = cal.get_contract("U", 2026)
        # 2 business days before the third Friday → inside the 5-day roll window.
        test_date = cal._subtract_business_days(u6.first_notice_date, 2)
        assert cal.should_roll(test_date) is True

    def test_should_not_roll_outside_window(self) -> None:
        cal = EquityIndexContractCalendar(root="ES", exchange="CME", roll_days=5)
        u6 = cal.get_contract("U", 2026)
        test_date = cal._subtract_business_days(u6.first_notice_date, 12)
        assert cal.should_roll(test_date) is False

    def test_chain_is_quarterly_sequence(self) -> None:
        # Feb 2026 (before H expiry) → H, M, U, Z front-to-back.
        chain = _es().get_contract_chain(date(2026, 2, 2), count=4)
        assert [c.month_code for c in chain] == ["H", "M", "U", "Z"]


def test_expiry_holds_across_a_second_year() -> None:
    """Third-Friday rule is year-agnostic (2027 sample cross-check)."""
    cal = _nq()
    # Sep 2027: Fridays 3,10,17,24 → third = Sep 17.
    assert cal.calculate_expiry("U", 2027) == date(2027, 9, 17)
