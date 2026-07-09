"""Greeks calculator using Black-Scholes model.

Provides client-side computation of delta, gamma, and implied volatility
for options feeds that don't provide greeks (e.g., Rithmic).
"""

from __future__ import annotations

import math
from dataclasses import replace
from datetime import datetime, timezone

from scipy.stats import norm

from .types import OptionQuote

# Floor on time-to-expiry (one hour, in years) for greek/IV computation. It caps
# the ATM Black-76 gamma singularity (gamma ~ 1/(S*sigma*sqrt(T))) and the
# IV-solver instability that both blow up in the final hour before expiry. The
# T<=0 expiry skip and all earlier intraday decay are preserved.
MIN_TIME_TO_EXPIRY_YEARS = 3600.0 / (365.25 * 24 * 3600)


def b76_gamma(
    spot: float,
    strike: float,
    time_to_expiry: float,
    sigma: float,
    dividend_yield: float = 0.0,
) -> float:
    """Black-76 gamma, identical to both calls and puts.

    Pure function mirroring GreeksCalculator._gamma. There is NO risk-free-rate
    term: gamma is r-independent in Black-76 and the calculator runs r=0.0, so
    omitting r leaves the numerics unchanged.

    Returns 0.0 when sigma, time_to_expiry, or spot is non-positive.
    """
    if sigma <= 0 or time_to_expiry <= 0 or spot <= 0:
        return 0.0
    sqrt_t = math.sqrt(time_to_expiry)
    d1 = (
        math.log(spot / strike)
        + (-dividend_yield + 0.5 * sigma * sigma) * time_to_expiry
    ) / (sigma * sqrt_t)
    discount_div = math.exp(-dividend_yield * time_to_expiry)
    return discount_div * norm.pdf(d1) / (spot * sigma * sqrt_t)


class GreeksCalculator:
    """Computes delta, gamma, and IV using Black-Scholes.

    Used when feed.provides_greeks() == False (e.g., Rithmic).

    Attributes:
        spot_price: Current underlying price
        risk_free_rate: Risk-free interest rate (default 0.0 for zero-carry Black-76)
        dividend_yield: Continuous dividend yield (default 0%)
        max_iterations: Max Newton-Raphson iterations for IV solver
        tolerance: IV solver convergence tolerance
    """

    def __init__(
        self,
        spot_price: float,
        # Zero-carry Black-76: with risk_free_rate and dividend_yield both 0.0 the
        # drift term (r - q) vanishes, matching futures-option pricing where the
        # forward equals spot. This is the modelling convention for GC options.
        risk_free_rate: float = 0.0,
        dividend_yield: float = 0.0,
        max_iterations: int = 100,
        tolerance: float = 1e-6,
    ) -> None:
        self.spot_price = spot_price
        self.risk_free_rate = risk_free_rate
        self.dividend_yield = dividend_yield
        self.max_iterations = max_iterations
        self.tolerance = tolerance

    def calculate_iv(
        self,
        price: float,
        strike: float,
        time_to_expiry: float,
        is_call: bool,
    ) -> float | None:
        """Calculate implied volatility using Newton-Raphson.

        Args:
            price: Market price of the option
            strike: Strike price
            time_to_expiry: Time to expiration in years
            is_call: True for call, False for put

        Returns:
            Implied volatility as decimal (e.g., 0.25 for 25%), or None if no convergence.
        """
        return self._solve_iv(price, strike, time_to_expiry, is_call)

    def calculate_delta(
        self,
        strike: float,
        time_to_expiry: float,
        sigma: float,
        is_call: bool,
    ) -> float:
        """Calculate option delta.

        Args:
            strike: Strike price
            time_to_expiry: Time to expiration in years
            sigma: Implied volatility as decimal
            is_call: True for call, False for put

        Returns:
            Delta: [0, 1] for calls, [-1, 0] for puts.
        """
        return self._delta(strike, time_to_expiry, sigma, is_call)

    def calculate_gamma(
        self,
        strike: float,
        time_to_expiry: float,
        sigma: float,
    ) -> float:
        """Calculate option gamma.

        Args:
            strike: Strike price
            time_to_expiry: Time to expiration in years
            sigma: Implied volatility as decimal

        Returns:
            Gamma (always positive for both calls and puts).
        """
        return self._gamma(strike, time_to_expiry, sigma)

    def enrich_quote(self, quote: OptionQuote) -> OptionQuote:
        """Add computed greeks to a quote that lacks them.

        Returns a new OptionQuote with delta, gamma, and iv populated.
        If the quote already has all greeks, returns it unchanged.
        If computation fails (e.g., IV doesn't converge), returns original quote.
        """
        if quote.delta is not None and quote.gamma is not None and quote.iv is not None:
            return quote

        mid_price = quote.mid
        if mid_price <= 0:
            return quote

        time_to_expiry = self._time_to_expiry(quote.expiration, quote.timestamp)
        if time_to_expiry <= 0:
            return quote
        # Floor sub-hour T to stabilise the IV solve and ATM gamma below.
        time_to_expiry = max(time_to_expiry, MIN_TIME_TO_EXPIRY_YEARS)

        iv = self._solve_iv(
            price=mid_price,
            strike=quote.strike,
            time_to_expiry=time_to_expiry,
            is_call=quote.is_call,
        )

        if iv is None or iv <= 0:
            return quote

        delta = self._delta(quote.strike, time_to_expiry, iv, quote.is_call)
        gamma = self._gamma(quote.strike, time_to_expiry, iv)

        return replace(quote, delta=delta, gamma=gamma, iv=iv)

    def _time_to_expiry(self, expiration: datetime, valuation_time: datetime | None = None) -> float:
        """Calculate time to expiry in years."""
        now = valuation_time or datetime.now(timezone.utc)
        if now.tzinfo is None:
            now = now.replace(tzinfo=timezone.utc)
        else:
            now = now.astimezone(timezone.utc)
        if expiration.tzinfo is None:
            expiration = expiration.replace(tzinfo=timezone.utc)
        else:
            expiration = expiration.astimezone(timezone.utc)
        # TODO: verify expiration timestamp semantics for COMEX options. A date-only
        # expiry at midnight UTC can materially distort near-expiry IV/greeks.
        delta = expiration - now
        return max(delta.total_seconds() / (365.25 * 24 * 3600), 0.0)

    def _d1(self, strike: float, time_to_expiry: float, sigma: float) -> float:
        """Calculate d1 for Black-Scholes with dividend yield."""
        if sigma <= 0 or time_to_expiry <= 0:
            return 0.0
        sqrt_t = math.sqrt(time_to_expiry)
        return (
            math.log(self.spot_price / strike)
            + (self.risk_free_rate - self.dividend_yield + 0.5 * sigma * sigma) * time_to_expiry
        ) / (sigma * sqrt_t)

    def _d2(self, strike: float, time_to_expiry: float, sigma: float) -> float:
        """Calculate d2 for Black-Scholes."""
        if sigma <= 0 or time_to_expiry <= 0:
            return 0.0
        return self._d1(strike, time_to_expiry, sigma) - sigma * math.sqrt(time_to_expiry)

    def _delta(self, strike: float, time_to_expiry: float, sigma: float, is_call: bool) -> float:
        """Calculate option delta using scipy.stats.norm."""
        if sigma <= 0 or time_to_expiry <= 0:
            if is_call:
                return 1.0 if self.spot_price > strike else 0.0
            else:
                return -1.0 if self.spot_price < strike else 0.0

        d1 = self._d1(strike, time_to_expiry, sigma)
        discount_div = math.exp(-self.dividend_yield * time_to_expiry)

        if is_call:
            return discount_div * norm.cdf(d1)
        else:
            return discount_div * (norm.cdf(d1) - 1.0)

    def _gamma(self, strike: float, time_to_expiry: float, sigma: float) -> float:
        """Calculate option gamma (same for calls and puts) using scipy.stats.norm."""
        if sigma <= 0 or time_to_expiry <= 0:
            return 0.0
        return b76_gamma(self.spot_price, strike, time_to_expiry, sigma, self.dividend_yield)

    def _bs_price(self, strike: float, time_to_expiry: float, sigma: float, is_call: bool) -> float:
        """Calculate Black-Scholes option price with dividend yield."""
        if sigma <= 0 or time_to_expiry <= 0:
            if is_call:
                return max(0.0, self.spot_price - strike)
            else:
                return max(0.0, strike - self.spot_price)

        d1 = self._d1(strike, time_to_expiry, sigma)
        d2 = self._d2(strike, time_to_expiry, sigma)
        discount_rate = math.exp(-self.risk_free_rate * time_to_expiry)
        discount_div = math.exp(-self.dividend_yield * time_to_expiry)

        if is_call:
            return self.spot_price * discount_div * norm.cdf(
                d1
            ) - strike * discount_rate * norm.cdf(d2)
        else:
            return strike * discount_rate * norm.cdf(
                -d2
            ) - self.spot_price * discount_div * norm.cdf(-d1)

    def _vega(self, strike: float, time_to_expiry: float, sigma: float) -> float:
        """Calculate option vega (sensitivity to IV)."""
        if sigma <= 0 or time_to_expiry <= 0:
            return 0.0
        d1 = self._d1(strike, time_to_expiry, sigma)
        discount_div = math.exp(-self.dividend_yield * time_to_expiry)
        return self.spot_price * discount_div * norm.pdf(d1) * math.sqrt(time_to_expiry)

    def _solve_iv(
        self,
        price: float,
        strike: float,
        time_to_expiry: float,
        is_call: bool,
    ) -> float | None:
        """Solve for implied volatility using Newton-Raphson.

        Uses an initial guess based on Brenner-Subrahmanyam approximation,
        then refines with Newton-Raphson iteration.

        Returns None if solver doesn't converge.
        """
        if price <= 0 or time_to_expiry <= 0:
            return None

        # TODO: intrinsic floor uses spot-style payoff. Revisit if we switch to
        # futures-option Black-76 pricing or need settlement/discount conventions.
        intrinsic = (
            max(0.0, self.spot_price - strike) if is_call else max(0.0, strike - self.spot_price)
        )
        if price < intrinsic - self.tolerance:
            return None

        sigma = self._initial_iv_guess(price, strike, time_to_expiry)

        for _ in range(self.max_iterations):
            bs_price = self._bs_price(strike, time_to_expiry, sigma, is_call)
            vega = self._vega(strike, time_to_expiry, sigma)

            # Newton-Raphson stalls when vega is tiny on deep ITM/OTM or near-expiry
            # strikes. Fall back to bounded bisection, which does not divide by vega.
            if vega < 1e-12:
                if abs(bs_price - price) < self.tolerance:
                    return sigma
                return self._bisect_iv(price, strike, time_to_expiry, is_call)

            diff = bs_price - price
            if abs(diff) < self.tolerance:
                return sigma

            sigma = sigma - diff / vega

            if sigma <= 0.0001:
                sigma = 0.0001
            elif sigma > 10.0:
                sigma = 10.0

        return None

    def _bisect_iv(
        self,
        price: float,
        strike: float,
        time_to_expiry: float,
        is_call: bool,
    ) -> float | None:
        """Solve for IV by bisection on sigma in [1e-4, 10.0].

        _bs_price is monotonically increasing in sigma, so the target price must lie
        between the prices at the bracket endpoints. Returns None if the target is not
        bracketed (e.g. below intrinsic or above the price at sigma=10.0).
        """
        lo, hi = 1e-4, 10.0
        price_lo = self._bs_price(strike, time_to_expiry, lo, is_call)
        price_hi = self._bs_price(strike, time_to_expiry, hi, is_call)

        if price < price_lo - self.tolerance or price > price_hi + self.tolerance:
            return None

        for _ in range(self.max_iterations):
            mid = 0.5 * (lo + hi)
            bs_price = self._bs_price(strike, time_to_expiry, mid, is_call)
            if abs(bs_price - price) < self.tolerance:
                return mid
            if bs_price < price:
                lo = mid
            else:
                hi = mid

        return 0.5 * (lo + hi)

    def _initial_iv_guess(self, price: float, strike: float, time_to_expiry: float) -> float:
        """Brenner-Subrahmanyam approximation for initial IV guess."""
        sqrt_t = math.sqrt(time_to_expiry)
        if sqrt_t < 1e-10:
            return 0.20
        # TODO: this initial guess is ATM-oriented and can be poor for far OTM/ITM GC
        # strikes. Validate convergence by moneyness bucket.
        approx = (price / self.spot_price) * math.sqrt(2.0 * math.pi) / sqrt_t
        return max(0.05, min(2.0, approx))
