"""Tests for Black-Scholes greeks calculator."""

from __future__ import annotations

import math
import time
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.options.greeks import (
    MIN_TIME_TO_EXPIRY_YEARS,
    GreeksCalculator,
    b76_gamma,
)
from booksmart.options.types import OptionQuote, OptionType


class TestGreeksCalculator:
    """Test suite for GreeksCalculator."""

    @pytest.fixture
    def calculator(self) -> GreeksCalculator:
        """Standard calculator with spot=100, r=5%."""
        return GreeksCalculator(spot_price=100.0, risk_free_rate=0.05)

    @pytest.fixture
    def gold_calculator(self) -> GreeksCalculator:
        """Calculator for gold options with spot=3000."""
        return GreeksCalculator(spot_price=3000.0, risk_free_rate=0.05)


class TestIVSolver(TestGreeksCalculator):
    """Tests for implied volatility solver."""

    def test_iv_converges_atm_call(self, calculator: GreeksCalculator) -> None:
        """IV solver converges for ATM call."""
        iv = calculator.calculate_iv(
            price=5.0,
            strike=100.0,
            time_to_expiry=0.25,
            is_call=True,
        )
        assert iv is not None
        assert 0.01 < iv < 2.0

    def test_iv_converges_atm_put(self, calculator: GreeksCalculator) -> None:
        """IV solver converges for ATM put."""
        iv = calculator.calculate_iv(
            price=5.0,
            strike=100.0,
            time_to_expiry=0.25,
            is_call=False,
        )
        assert iv is not None
        assert 0.01 < iv < 2.0

    def test_iv_converges_otm_call(self, calculator: GreeksCalculator) -> None:
        """IV solver converges for OTM call."""
        iv = calculator.calculate_iv(
            price=2.0,
            strike=110.0,
            time_to_expiry=0.25,
            is_call=True,
        )
        assert iv is not None
        assert 0.01 < iv < 2.0

    def test_iv_converges_otm_put(self, calculator: GreeksCalculator) -> None:
        """IV solver converges for OTM put."""
        iv = calculator.calculate_iv(
            price=2.0,
            strike=90.0,
            time_to_expiry=0.25,
            is_call=False,
        )
        assert iv is not None
        assert 0.01 < iv < 2.0

    def test_iv_converges_itm_call(self, calculator: GreeksCalculator) -> None:
        """IV solver converges for ITM call."""
        iv = calculator.calculate_iv(
            price=12.0,
            strike=90.0,
            time_to_expiry=0.25,
            is_call=True,
        )
        assert iv is not None
        assert 0.01 < iv < 2.0

    def test_iv_converges_itm_put(self, calculator: GreeksCalculator) -> None:
        """IV solver converges for ITM put."""
        iv = calculator.calculate_iv(
            price=12.0,
            strike=110.0,
            time_to_expiry=0.25,
            is_call=False,
        )
        assert iv is not None
        assert 0.01 < iv < 2.0

    def test_iv_converges_short_expiry(self, calculator: GreeksCalculator) -> None:
        """IV solver converges for short-dated options (0DTE-like)."""
        iv = calculator.calculate_iv(
            price=1.0,
            strike=100.0,
            time_to_expiry=1 / 365,
            is_call=True,
        )
        assert iv is not None
        assert 0.01 < iv < 5.0

    def test_iv_converges_long_expiry(self, calculator: GreeksCalculator) -> None:
        """IV solver converges for long-dated options."""
        iv = calculator.calculate_iv(
            price=15.0,
            strike=100.0,
            time_to_expiry=1.0,
            is_call=True,
        )
        assert iv is not None
        assert 0.01 < iv < 2.0

    def test_iv_returns_none_for_zero_price(self, calculator: GreeksCalculator) -> None:
        """IV solver returns None for zero price."""
        iv = calculator.calculate_iv(
            price=0.0,
            strike=100.0,
            time_to_expiry=0.25,
            is_call=True,
        )
        assert iv is None

    def test_iv_returns_none_for_expired(self, calculator: GreeksCalculator) -> None:
        """IV solver returns None for expired options."""
        iv = calculator.calculate_iv(
            price=5.0,
            strike=100.0,
            time_to_expiry=0.0,
            is_call=True,
        )
        assert iv is None

    def test_iv_roundtrip(self, calculator: GreeksCalculator) -> None:
        """IV solver produces consistent roundtrip: price -> IV -> price."""
        original_iv = 0.25
        strike = 100.0
        time_to_expiry = 0.25

        price = calculator._bs_price(strike, time_to_expiry, original_iv, is_call=True)
        solved_iv = calculator.calculate_iv(price, strike, time_to_expiry, is_call=True)

        assert solved_iv is not None
        assert abs(solved_iv - original_iv) < 0.001


class TestDelta(TestGreeksCalculator):
    """Tests for delta calculation."""

    def test_call_delta_range(self, calculator: GreeksCalculator) -> None:
        """Call delta is in [0, 1]."""
        for strike in [80, 90, 100, 110, 120]:
            delta = calculator.calculate_delta(
                strike=float(strike),
                time_to_expiry=0.25,
                sigma=0.20,
                is_call=True,
            )
            assert 0.0 <= delta <= 1.0, f"Call delta {delta} out of range for strike {strike}"

    def test_put_delta_range(self, calculator: GreeksCalculator) -> None:
        """Put delta is in [-1, 0]."""
        for strike in [80, 90, 100, 110, 120]:
            delta = calculator.calculate_delta(
                strike=float(strike),
                time_to_expiry=0.25,
                sigma=0.20,
                is_call=False,
            )
            assert -1.0 <= delta <= 0.0, f"Put delta {delta} out of range for strike {strike}"

    def test_atm_call_delta_near_half(self, calculator: GreeksCalculator) -> None:
        """ATM call delta is approximately 0.5."""
        delta = calculator.calculate_delta(
            strike=100.0,
            time_to_expiry=0.25,
            sigma=0.20,
            is_call=True,
        )
        assert 0.45 < delta < 0.65

    def test_atm_put_delta_near_minus_half(self, calculator: GreeksCalculator) -> None:
        """ATM put delta is approximately -0.5 (adjusted for forward price effect)."""
        delta = calculator.calculate_delta(
            strike=100.0,
            time_to_expiry=0.25,
            sigma=0.20,
            is_call=False,
        )
        assert -0.60 < delta < -0.40

    def test_deep_itm_call_delta_near_one(self, calculator: GreeksCalculator) -> None:
        """Deep ITM call delta approaches 1."""
        delta = calculator.calculate_delta(
            strike=70.0,
            time_to_expiry=0.25,
            sigma=0.20,
            is_call=True,
        )
        assert delta > 0.95

    def test_deep_otm_call_delta_near_zero(self, calculator: GreeksCalculator) -> None:
        """Deep OTM call delta approaches 0."""
        delta = calculator.calculate_delta(
            strike=130.0,
            time_to_expiry=0.25,
            sigma=0.20,
            is_call=True,
        )
        assert delta < 0.05

    def test_deep_itm_put_delta_near_minus_one(self, calculator: GreeksCalculator) -> None:
        """Deep ITM put delta approaches -1."""
        delta = calculator.calculate_delta(
            strike=130.0,
            time_to_expiry=0.25,
            sigma=0.20,
            is_call=False,
        )
        assert delta < -0.95

    def test_deep_otm_put_delta_near_zero(self, calculator: GreeksCalculator) -> None:
        """Deep OTM put delta approaches 0."""
        delta = calculator.calculate_delta(
            strike=70.0,
            time_to_expiry=0.25,
            sigma=0.20,
            is_call=False,
        )
        assert delta > -0.05

    def test_call_put_delta_parity(self, calculator: GreeksCalculator) -> None:
        """Call delta - Put delta ≈ 1 (with dividend adjustment)."""
        strike = 100.0
        time_to_expiry = 0.25
        sigma = 0.20

        call_delta = calculator.calculate_delta(strike, time_to_expiry, sigma, is_call=True)
        put_delta = calculator.calculate_delta(strike, time_to_expiry, sigma, is_call=False)

        assert abs((call_delta - put_delta) - 1.0) < 0.01


class TestGamma(TestGreeksCalculator):
    """Tests for gamma calculation."""

    def test_gamma_positive_for_calls(self, calculator: GreeksCalculator) -> None:
        """Gamma is positive for all calls."""
        for strike in [80, 90, 100, 110, 120]:
            gamma = calculator.calculate_gamma(
                strike=float(strike),
                time_to_expiry=0.25,
                sigma=0.20,
            )
            assert gamma > 0, f"Gamma {gamma} not positive for call at strike {strike}"

    def test_gamma_positive_for_puts(self, calculator: GreeksCalculator) -> None:
        """Gamma is positive for all puts (same as calls)."""
        for strike in [80, 90, 100, 110, 120]:
            gamma = calculator.calculate_gamma(
                strike=float(strike),
                time_to_expiry=0.25,
                sigma=0.20,
            )
            assert gamma > 0, f"Gamma {gamma} not positive for put at strike {strike}"

    def test_gamma_highest_atm(self, calculator: GreeksCalculator) -> None:
        """Gamma is highest for ATM options."""
        gamma_atm = calculator.calculate_gamma(strike=100.0, time_to_expiry=0.25, sigma=0.20)
        gamma_otm = calculator.calculate_gamma(strike=120.0, time_to_expiry=0.25, sigma=0.20)
        gamma_itm = calculator.calculate_gamma(strike=80.0, time_to_expiry=0.25, sigma=0.20)

        assert gamma_atm > gamma_otm
        assert gamma_atm > gamma_itm

    def test_gamma_increases_near_expiry(self, calculator: GreeksCalculator) -> None:
        """ATM gamma increases as expiry approaches."""
        gamma_30d = calculator.calculate_gamma(strike=100.0, time_to_expiry=30 / 365, sigma=0.20)
        gamma_7d = calculator.calculate_gamma(strike=100.0, time_to_expiry=7 / 365, sigma=0.20)
        gamma_1d = calculator.calculate_gamma(strike=100.0, time_to_expiry=1 / 365, sigma=0.20)

        assert gamma_7d > gamma_30d
        assert gamma_1d > gamma_7d


class TestEnrichQuote(TestGreeksCalculator):
    """Tests for enrich_quote method."""

    def _make_quote(
        self,
        strike: float = 100.0,
        bid: float = 4.5,
        ask: float = 5.5,
        option_type: OptionType = OptionType.CALL,
        days_to_expiry: int = 30,
        delta: float | None = None,
        gamma: float | None = None,
        iv: float | None = None,
    ) -> OptionQuote:
        """Create a test quote."""
        expiration = datetime.now(timezone.utc) + timedelta(days=days_to_expiry)
        return OptionQuote(
            symbol="TEST",
            underlying="TEST",
            strike=strike,
            expiration=expiration,
            option_type=option_type,
            bid=bid,
            ask=ask,
            volume=100,
            open_interest=1000,
            timestamp=datetime.now(timezone.utc),
            delta=delta,
            gamma=gamma,
            iv=iv,
        )

    def test_enrich_fills_missing_greeks(self, calculator: GreeksCalculator) -> None:
        """enrich_quote fills in missing delta, gamma, iv."""
        quote = self._make_quote()
        enriched = calculator.enrich_quote(quote)

        assert enriched.delta is not None
        assert enriched.gamma is not None
        assert enriched.iv is not None

    def test_enrich_preserves_existing_greeks(self, calculator: GreeksCalculator) -> None:
        """enrich_quote returns unchanged quote if greeks already present."""
        quote = self._make_quote(delta=0.5, gamma=0.02, iv=0.25)
        enriched = calculator.enrich_quote(quote)

        assert enriched is quote
        assert enriched.delta == 0.5
        assert enriched.gamma == 0.02
        assert enriched.iv == 0.25

    def test_enrich_call_delta_in_range(self, calculator: GreeksCalculator) -> None:
        """Enriched call has delta in [0, 1]."""
        quote = self._make_quote(option_type=OptionType.CALL)
        enriched = calculator.enrich_quote(quote)

        assert enriched.delta is not None
        assert 0.0 <= enriched.delta <= 1.0

    def test_enrich_put_delta_in_range(self, calculator: GreeksCalculator) -> None:
        """Enriched put has delta in [-1, 0]."""
        quote = self._make_quote(option_type=OptionType.PUT)
        enriched = calculator.enrich_quote(quote)

        assert enriched.delta is not None
        assert -1.0 <= enriched.delta <= 0.0

    def test_enrich_gamma_positive(self, calculator: GreeksCalculator) -> None:
        """Enriched quote has positive gamma."""
        quote = self._make_quote()
        enriched = calculator.enrich_quote(quote)

        assert enriched.gamma is not None
        assert enriched.gamma > 0

    def test_enrich_returns_original_for_zero_mid(self, calculator: GreeksCalculator) -> None:
        """enrich_quote returns original if mid price is zero."""
        quote = self._make_quote(bid=0.0, ask=0.0)
        enriched = calculator.enrich_quote(quote)

        assert enriched is quote
        assert enriched.delta is None

    def test_enrich_returns_original_for_expired(self, calculator: GreeksCalculator) -> None:
        """enrich_quote returns original if option is expired."""
        quote = self._make_quote(days_to_expiry=-1)
        enriched = calculator.enrich_quote(quote)

        assert enriched is quote
        assert enriched.delta is None


class TestPerformance(TestGreeksCalculator):
    """Performance tests for greeks calculation."""

    def test_enrich_quote_under_10ms(self, calculator: GreeksCalculator) -> None:
        """Single quote enrichment completes in <10ms."""
        expiration = datetime.now(timezone.utc) + timedelta(days=30)
        quote = OptionQuote(
            symbol="TEST",
            underlying="TEST",
            strike=100.0,
            expiration=expiration,
            option_type=OptionType.CALL,
            bid=4.5,
            ask=5.5,
            volume=100,
            open_interest=1000,
            timestamp=datetime.now(timezone.utc),
        )

        start = time.perf_counter()
        calculator.enrich_quote(quote)
        elapsed_ms = (time.perf_counter() - start) * 1000

        assert elapsed_ms < 10.0, f"Enrichment took {elapsed_ms:.2f}ms, expected <10ms"

    def test_batch_enrichment_performance(self, calculator: GreeksCalculator) -> None:
        """Batch of 100 quotes enriched in reasonable time."""
        expiration = datetime.now(timezone.utc) + timedelta(days=30)
        quotes = [
            OptionQuote(
                symbol=f"TEST{i}",
                underlying="TEST",
                strike=90.0 + i * 0.5,
                expiration=expiration,
                option_type=OptionType.CALL if i % 2 == 0 else OptionType.PUT,
                bid=4.0 + i * 0.1,
                ask=5.0 + i * 0.1,
                volume=100,
                open_interest=1000,
                timestamp=datetime.now(timezone.utc),
            )
            for i in range(100)
        ]

        start = time.perf_counter()
        for quote in quotes:
            calculator.enrich_quote(quote)
        elapsed_ms = (time.perf_counter() - start) * 1000

        assert elapsed_ms < 500.0, f"Batch took {elapsed_ms:.2f}ms, expected <500ms"


class TestGoldOptions(TestGreeksCalculator):
    """Tests specific to gold options (GC futures)."""

    def test_gold_iv_convergence(self, gold_calculator: GreeksCalculator) -> None:
        """IV converges for typical gold option prices."""
        iv = gold_calculator.calculate_iv(
            price=50.0,
            strike=3000.0,
            time_to_expiry=30 / 365,
            is_call=True,
        )
        assert iv is not None
        assert 0.05 < iv < 1.0

    def test_gold_delta_range(self, gold_calculator: GreeksCalculator) -> None:
        """Gold option deltas are in correct range."""
        call_delta = gold_calculator.calculate_delta(
            strike=3000.0,
            time_to_expiry=30 / 365,
            sigma=0.15,
            is_call=True,
        )
        put_delta = gold_calculator.calculate_delta(
            strike=3000.0,
            time_to_expiry=30 / 365,
            sigma=0.15,
            is_call=False,
        )

        assert 0.0 <= call_delta <= 1.0
        assert -1.0 <= put_delta <= 0.0

    def test_gold_gamma_positive(self, gold_calculator: GreeksCalculator) -> None:
        """Gold option gamma is positive."""
        gamma = gold_calculator.calculate_gamma(
            strike=3000.0,
            time_to_expiry=30 / 365,
            sigma=0.15,
        )
        assert gamma > 0


class TestZeroCarryDefault:
    """A5: GreeksCalculator defaults to zero-carry Black-76 (r = q = 0.0)."""

    def test_default_risk_free_rate_is_zero(self) -> None:
        calc = GreeksCalculator(spot_price=2000.0)
        assert calc.risk_free_rate == 0.0
        assert calc.dividend_yield == 0.0

    def test_atm_call_put_delta_parity_zero_carry(self) -> None:
        """With r = q = 0, call_delta - put_delta == 1.0 exactly (no carry drift)."""
        calc = GreeksCalculator(spot_price=2000.0, risk_free_rate=0.0)
        strike, tte, sigma = 2000.0, 0.25, 0.20

        call_delta = calc.calculate_delta(strike, tte, sigma, is_call=True)
        put_delta = calc.calculate_delta(strike, tte, sigma, is_call=False)

        assert call_delta - put_delta == pytest.approx(1.0, abs=1e-9)


class TestBisectionFallback:
    """A5: when Newton's vega collapses, a bounded bisection still recovers IV."""

    def test_wing_near_expiry_returns_finite_iv(self) -> None:
        """A far-OTM near-expiry strike (vega ~ 0) yields a finite IV via bisection.

        Newton-Raphson divides by vega and stalls here; the bounded-bisection
        fallback solves on sigma in [1e-4, 10.0] using the monotonic _bs_price.
        """
        calc = GreeksCalculator(spot_price=2000.0, risk_free_rate=0.0)
        strike, tte = 2600.0, 0.002  # deep OTM, ~0.7 days to expiry

        # Confirm Newton's gradient really is negligible at a normal sigma here.
        assert calc._vega(strike, tte, 0.20) < 1e-12

        iv = calc.calculate_iv(price=0.05, strike=strike, time_to_expiry=tte, is_call=True)
        assert iv is not None
        assert 1e-4 <= iv <= 10.0

        # The recovered IV must reprice the option back to the target.
        repriced = calc._bs_price(strike, tte, iv, is_call=True)
        assert repriced == pytest.approx(0.05, abs=1e-4)

    def test_bisection_returns_none_when_unbracketed(self) -> None:
        """A target above the sigma=10 price is not bracketed -> None (not garbage)."""
        calc = GreeksCalculator(spot_price=2000.0, risk_free_rate=0.0)
        strike, tte = 2600.0, 0.002
        price_at_hi = calc._bs_price(strike, tte, 10.0, is_call=True)

        iv = calc._bisect_iv(price_at_hi + 100.0, strike, tte, is_call=True)
        assert iv is None


class TestTimeToExpiryFloor:
    """WP1: sub-hour time-to-expiry is floored to MIN_TIME_TO_EXPIRY_YEARS.

    The floor caps the ATM gamma singularity and IV-solver instability in the
    final hour. The T<=0 expiry skip is unaffected, and a 1-hour T is exactly
    the floor so a 2-minute quote must enrich identically to a 1-hour quote.
    """

    def _quote(self, calc_now: datetime, minutes_to_expiry: float) -> OptionQuote:
        """ATM quote (spot=2000) expiring minutes_to_expiry after calc_now."""
        return OptionQuote(
            symbol="OGM6 C2000",
            underlying="GC",
            strike=2000.0,
            expiration=calc_now + timedelta(minutes=minutes_to_expiry),
            option_type=OptionType.CALL,
            bid=4.5,
            ask=5.5,
            volume=100,
            open_interest=500,
            timestamp=calc_now,
        )

    def test_subhour_uses_floor(self) -> None:
        """A 2-minute quote enriches to the same iv/gamma as a 1-hour quote."""
        calc = GreeksCalculator(spot_price=2000.0)
        now = datetime(2026, 6, 19, 13, 0, tzinfo=timezone.utc)

        sub = calc.enrich_quote(self._quote(now, 2.0))
        one_hour = calc.enrich_quote(self._quote(now, 60.0))

        assert sub.iv is not None and one_hour.iv is not None
        assert sub.gamma is not None and one_hour.gamma is not None
        assert sub.iv == pytest.approx(one_hour.iv)
        assert sub.gamma == pytest.approx(one_hour.gamma)

    def test_expired_still_skipped(self) -> None:
        """A quote expiring before its timestamp is returned unchanged (no greeks)."""
        calc = GreeksCalculator(spot_price=2000.0)
        now = datetime(2026, 6, 19, 13, 0, tzinfo=timezone.utc)

        enriched = calc.enrich_quote(self._quote(now, -1.0))

        assert enriched.gamma is None
        assert enriched.delta is None
        assert enriched.iv is None

    def test_iv_solve_stable_at_two_minutes(self) -> None:
        """The IV solve yields a finite positive IV at 2 minutes (via the floor)."""
        calc = GreeksCalculator(spot_price=2000.0)
        now = datetime(2026, 6, 19, 13, 0, tzinfo=timezone.utc)

        enriched = calc.enrich_quote(self._quote(now, 2.0))

        assert enriched.iv is not None
        assert enriched.iv > 0
        assert math.isfinite(enriched.iv)

    @pytest.mark.parametrize(
        ("spot", "strike", "tte", "sigma"),
        [
            (2000.0, 2000.0, 0.25, 0.20),
            (100.0, 110.0, 1.0, 0.30),
            (3000.0, 2800.0, 30 / 365, 0.15),
            (2000.0, 2000.0, MIN_TIME_TO_EXPIRY_YEARS, 0.40),
        ],
    )
    def test_b76_gamma_equals_calculator(
        self, spot: float, strike: float, tte: float, sigma: float
    ) -> None:
        """b76_gamma matches GreeksCalculator gamma (default r=q=0)."""
        calc = GreeksCalculator(spot_price=spot)
        assert b76_gamma(spot, strike, tte, sigma) == pytest.approx(
            calc.calculate_gamma(strike, tte, sigma)
        )

    def test_b76_gamma_guards(self) -> None:
        """b76_gamma returns 0.0 for non-positive T, sigma, or spot."""
        assert b76_gamma(2000.0, 2000.0, 0.0, 0.20) == 0.0
        assert b76_gamma(2000.0, 2000.0, -0.1, 0.20) == 0.0
        assert b76_gamma(2000.0, 2000.0, 0.25, 0.0) == 0.0
        assert b76_gamma(2000.0, 2000.0, 0.25, -0.1) == 0.0
        assert b76_gamma(0.0, 2000.0, 0.25, 0.20) == 0.0
        assert b76_gamma(-1.0, 2000.0, 0.25, 0.20) == 0.0
