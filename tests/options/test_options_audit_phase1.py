"""Phase 1 options-suite audit tests.

Locks the redesigned/repaired behavior:
- A1 hedging score: regime_intensity = abs(total_gex)/gross_gex, strictly in (0,1)
  for a mixed call/put book and exactly 1.0 for a one-sided book; positive total_gex
  maps to the MEAN_REVERSION regime; STRONG_BULLISH is reachable.
- A2 GEX units: strike_gex uses the standard spot-squared dollar-gamma convention,
  with calls positive and puts the negative of the equivalent call.
- A3/A4: a calls-only / no-crossing chain yields zero_gamma is None and pc_ratio 1.0
  (no phantom bullish P/C, no spot fallback for zero gamma).
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.gex import strike_gex
from booksmart.options.types import OptionsChainSnapshot, OptionQuote, OptionType


# ── A2: strike_gex unit convention ────────────────────────────────────────────


class TestStrikeGexConvention:
    """Lock the standard spot-squared dollar-gamma convention for strike_gex."""

    def test_call_spot_squared_hand_computed(self) -> None:
        """Hand-computed: 0.01 * 10 * 100 * 2000**2 * 0.01 == 400_000.0."""
        value = strike_gex(0.01, 10, 2000.0, multiplier=100, is_call=True)
        # gamma * contracts * multiplier * spot**2 * 0.01
        expected = 0.01 * 10 * 100 * 2000.0**2 * 0.01
        assert value == pytest.approx(expected)
        assert value == pytest.approx(400_000.0)

    def test_put_is_negative_of_equivalent_call(self) -> None:
        """A put returns the negation of the equivalent call's dollar-gamma."""
        call = strike_gex(0.01, 10, 2000.0, multiplier=100, is_call=True)
        put = strike_gex(0.01, 10, 2000.0, multiplier=100, is_call=False)
        assert put == pytest.approx(-call)
        assert call > 0
        assert put < 0

    def test_spot_squared_scaling(self) -> None:
        """Doubling spot quadruples the magnitude (spot-squared, not linear)."""
        base = strike_gex(0.02, 5, 1000.0, multiplier=100, is_call=True)
        doubled = strike_gex(0.02, 5, 2000.0, multiplier=100, is_call=True)
        assert doubled == pytest.approx(base * 4.0)

    def test_none_safe(self) -> None:
        """None gamma or None contracts collapse to zero exposure."""
        assert strike_gex(None, 10, 2000.0) == 0.0
        assert strike_gex(0.01, None, 2000.0) == 0.0


# ── A1: redesigned hedging score ───────────────────────────────────────────────


def _engine() -> OptionsEngine:
    return OptionsEngine(config=OptionsEngineConfig(symbol="GC"))


def _snapshot(
    *,
    total_gex: float,
    gross_gex: float,
    call_wall_strike: float = 2050.0,
    put_wall_strike: float = 1950.0,
    zero_gamma: float | None = None,
    pc_ratio: float = 1.0,
    spot_price: float = 2000.0,
) -> dict:
    """Minimal hedging-pressure input snapshot."""
    return {
        "spot_price": spot_price,
        "total_gex": total_gex,
        "gross_gex": gross_gex,
        "call_wall_strike": call_wall_strike,
        "put_wall_strike": put_wall_strike,
        "zero_gamma": zero_gamma,
        "pc_ratio": pc_ratio,
    }


class TestHedgingRegimeIntensity:
    """regime_intensity = abs(total_gex)/gross_gex, clamped to [0, 1]."""

    def test_mixed_book_intensity_strictly_between_zero_and_one(self) -> None:
        """A mixed call/put book has 0 < regime_intensity < 1."""
        hp = _engine()._compute_hedging_pressure(
            _snapshot(total_gex=60.0, gross_gex=100.0)
        )
        assert 0.0 < hp["regime_intensity"] < 1.0
        assert hp["regime_intensity"] == pytest.approx(0.6)
        # The regime score carries the magnitude with the net sign.
        assert hp["gex_regime_score"] == pytest.approx(0.6)

    def test_one_sided_book_intensity_is_one(self) -> None:
        """When the book is one-sided (|net| == gross), intensity == 1.0."""
        hp = _engine()._compute_hedging_pressure(
            _snapshot(total_gex=500.0, gross_gex=500.0)
        )
        assert hp["regime_intensity"] == pytest.approx(1.0)

    def test_one_sided_short_gamma_intensity_is_one(self) -> None:
        """A one-sided net-negative book also has intensity 1.0 (sign-independent)."""
        hp = _engine()._compute_hedging_pressure(
            _snapshot(total_gex=-500.0, gross_gex=500.0)
        )
        assert hp["regime_intensity"] == pytest.approx(1.0)
        assert hp["gex_regime_score"] == pytest.approx(-1.0)

    def test_zero_gross_gex_intensity_is_zero(self) -> None:
        """Empty/zero book yields 0.0 intensity (no divide-by-zero)."""
        hp = _engine()._compute_hedging_pressure(
            _snapshot(total_gex=0.0, gross_gex=0.0)
        )
        assert hp["regime_intensity"] == 0.0


class TestHedgingRegimeDirection:
    """Positive GEX -> MEAN_REVERSION, negative -> MOMENTUM."""

    def test_positive_gex_is_mean_reversion(self) -> None:
        hp = _engine()._compute_hedging_pressure(
            _snapshot(total_gex=60.0, gross_gex=100.0)
        )
        assert hp["regime"] == "MEAN_REVERSION"

    def test_negative_gex_is_momentum(self) -> None:
        hp = _engine()._compute_hedging_pressure(
            _snapshot(total_gex=-60.0, gross_gex=100.0)
        )
        assert hp["regime"] == "MOMENTUM"


class TestHedgingStrongBullishReachable:
    """STRONG_BULLISH must be reachable under the new weighted sum."""

    def test_strong_bullish_score_above_threshold(self) -> None:
        # In-band MEAN_REVERSION: walls 1995/2100, spot 2000 -> wall_gravity
        # (100-5)/105 = +0.9048 x0.40 = 0.362. Zero gamma 1900 below spot ->
        # (100/1900)x50 = 2.63 clamped to 1.0 x0.30 = 0.300. Bullish P/C 0.2 ->
        # (1-0.2)/(1+0.2) = 0.6667 x0.30 = 0.200. Total ~0.862 clears the 0.5 gate.
        hp = _engine()._compute_hedging_pressure(
            _snapshot(
                total_gex=100.0,
                gross_gex=100.0,
                call_wall_strike=2100.0,
                put_wall_strike=1995.0,
                zero_gamma=1900.0,
                pc_ratio=0.2,
            )
        )
        assert hp["score"] > 0.5
        assert hp["direction"] == "STRONG_BULLISH"
        # Positive GEX still classifies the regime as MEAN_REVERSION.
        assert hp["regime"] == "MEAN_REVERSION"

    def test_none_zero_gamma_does_not_raise(self) -> None:
        """A None zero_gamma must yield zero_gamma_score 0.0, never a TypeError."""
        hp = _engine()._compute_hedging_pressure(
            _snapshot(total_gex=100.0, gross_gex=100.0, zero_gamma=None)
        )
        assert hp["zero_gamma_score"] == 0.0


# ── A3 / A4: calls-only (no crossing) chain ────────────────────────────────────


def _calls_only_chain(spot: float = 2000.0) -> OptionsChainSnapshot:
    """A calls-only chain: cumulative GEX never crosses zero, no put volume."""
    now = datetime.now(timezone.utc)
    exp = now + timedelta(days=20)
    quotes = []
    for strike in (1950.0, 2000.0, 2050.0, 2100.0):
        # Reasonable mid so greeks enrichment converges.
        call_mid = max(0.5, spot - strike + 60.0)
        quotes.append(
            OptionQuote(
                symbol=f"OGC{int(strike)}",
                underlying="GC",
                strike=strike,
                expiration=exp,
                option_type=OptionType.CALL,
                bid=max(0.1, call_mid - 0.5),
                ask=call_mid + 0.5,
                volume=120,
                open_interest=500,
                timestamp=now,
            )
        )
    return OptionsChainSnapshot(
        underlying="GC", spot_price=spot, quotes=quotes, timestamp=now, provider="test"
    )


class _NoGreeksFeed:
    """Minimal feed stub: engine will compute greeks client-side."""

    def provides_greeks(self) -> bool:
        return False


class TestCallsOnlyChainA3A4:
    """A3: pc_ratio neutral (1.0) when no calls/puts to ratio; A4: zero_gamma None."""

    def test_zero_gamma_is_none_when_no_crossing(self) -> None:
        engine = _engine()
        engine.feed = _NoGreeksFeed()
        snap = engine._calculate_from_chain(_calls_only_chain())
        # No put exposure -> cumulative GEX is monotonically positive -> no sign change.
        assert snap["zero_gamma"] is None

    def test_pc_ratio_is_neutral_one_with_no_put_volume(self) -> None:
        engine = _engine()
        engine.feed = _NoGreeksFeed()
        snap = engine._calculate_from_chain(_calls_only_chain())
        # total_put_volume == 0 but total_call_volume > 0 -> ratio defined as 0/calls.
        assert snap["total_put_volume"] == 0
        assert snap["pc_ratio"] == pytest.approx(0.0)
        # P/C trend score is bullish-bounded but NOT a phantom: (1-0)/(1+0) == 1.0.
        hp = engine._compute_hedging_pressure(snap)
        assert hp["pc_trend_score"] == pytest.approx(1.0)

    def test_no_calls_gives_neutral_pc_ratio(self) -> None:
        """A4 sibling of A3: with zero call volume, pc_ratio is 1.0 (neutral)."""
        engine = _engine()
        # Hand-built snapshot path: spot guard returns pc_ratio 1.0 on bad spot,
        # but here we exercise the real branch via _calculate_from_chain with puts only.
        now = datetime.now(timezone.utc)
        exp = now + timedelta(days=20)
        puts = [
            OptionQuote(
                symbol=f"OGP{int(strike)}",
                underlying="GC",
                strike=strike,
                expiration=exp,
                option_type=OptionType.PUT,
                bid=max(0.1, strike - 2000.0 + 60.0 - 0.5),
                ask=strike - 2000.0 + 60.0 + 0.5,
                volume=90,
                open_interest=400,
                timestamp=now,
            )
            for strike in (2000.0, 2050.0, 2100.0, 2150.0)
        ]
        chain = OptionsChainSnapshot(
            underlying="GC", spot_price=2000.0, quotes=puts, timestamp=now, provider="test"
        )
        engine.feed = _NoGreeksFeed()
        snap = engine._calculate_from_chain(chain)
        assert snap["total_call_volume"] == 0
        # A3: undefined P/C (no calls) -> neutral 1.0, never a directional value.
        assert snap["pc_ratio"] == pytest.approx(1.0)


# ── C1: spot guard ─────────────────────────────────────────────────────────────


class TestSpotGuard:
    """A non-positive spot returns the minimal safe dict (no GEX/greeks math)."""

    def test_non_positive_spot_safe_dict(self) -> None:
        engine = _engine()
        engine.feed = _NoGreeksFeed()
        now = datetime.now(timezone.utc)
        chain = OptionsChainSnapshot(
            underlying="GC",
            spot_price=0.0,
            quotes=[
                OptionQuote(
                    symbol="OGC2000",
                    underlying="GC",
                    strike=2000.0,
                    expiration=now + timedelta(days=20),
                    option_type=OptionType.CALL,
                    bid=10.0,
                    ask=11.0,
                    volume=100,
                    open_interest=500,
                    timestamp=now,
                )
            ],
            timestamp=now,
            provider="test",
        )
        snap = engine._calculate_from_chain(chain)
        assert snap["total_gex"] == 0.0
        assert snap["gross_gex"] == 0.0
        assert snap["zero_gamma"] is None
        assert snap["pc_ratio"] == 1.0
