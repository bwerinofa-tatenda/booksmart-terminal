"""Per-strike wall aggregation across expirations (A2 _calculate_from_chain).

WHAT this pins: the call/put wall is the strike with the largest GEX SUMMED across
expirations, not the single largest per-quote GEX. Two weekly+monthly quotes at the
same strike whose GEX sums past a lone, individually-bigger quote at another strike
must win the wall.

WHY it matters: GC lists overlapping weekly and monthly expiries at the same strike;
the pre-fix per-quote max picked the lone fat quote and mislabeled the wall.

The feed stub declares provides_greeks()=True so the explicit per-quote gamma is used
as-is (no client-side enrichment) and the arithmetic stays deterministic. Expiry dates
are fixed and only differ to represent distinct expirations.
"""

from __future__ import annotations

from datetime import datetime, timezone

from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.types import OptionsChainSnapshot, OptionQuote, OptionType


_EXP_A = datetime(2026, 6, 19, 17, 30, tzinfo=timezone.utc)
_EXP_B = datetime(2026, 6, 26, 17, 30, tzinfo=timezone.utc)
NOW = datetime(2026, 6, 5, 12, 0, tzinfo=timezone.utc)


class _GreeksFeed:
    """Feed stub: declares provider greeks so per-quote gamma is used as-is."""

    def provides_greeks(self) -> bool:
        return True


def _engine() -> OptionsEngine:
    return OptionsEngine(feed=_GreeksFeed(), config=OptionsEngineConfig(symbol="GC"))


def _quote(
    strike: float,
    option_type: OptionType,
    expiration: datetime,
    *,
    gamma: float,
    open_interest: int = 500,
) -> OptionQuote:
    return OptionQuote(
        symbol=f"OG{'C' if option_type is OptionType.CALL else 'P'}{int(strike)}",
        underlying="GC",
        strike=strike,
        expiration=expiration,
        option_type=option_type,
        bid=10.0,
        ask=11.0,
        volume=100,
        open_interest=open_interest,
        timestamp=NOW,
        gamma=gamma,
    )


def test_call_wall_aggregates_same_strike_across_expirations():
    """Two 2050 calls (gamma 0.01 each, OI 500 -> 20M each, 40M summed) beat a lone
    2100 call (gamma 0.015, OI 500 -> 30M). Per-quote max would pick 2100; the
    aggregated wall is 2050."""
    chain = OptionsChainSnapshot(
        underlying="GC",
        spot_price=2000.0,
        quotes=[
            _quote(2050.0, OptionType.CALL, _EXP_A, gamma=0.01),
            _quote(2050.0, OptionType.CALL, _EXP_B, gamma=0.01),
            _quote(2100.0, OptionType.CALL, _EXP_A, gamma=0.015),
        ],
        timestamp=NOW,
        provider="test",
    )
    snap = _engine()._calculate_from_chain(chain, now=NOW)
    assert snap["call_wall_strike"] == 2050.0


def test_put_wall_aggregates_same_strike_across_expirations():
    """Mirror for puts: two 1950 puts (0.01 each, 40M summed |GEX|) beat a lone 1900
    put (0.015, 30M). The aggregated put wall is 1950."""
    chain = OptionsChainSnapshot(
        underlying="GC",
        spot_price=2000.0,
        quotes=[
            _quote(1950.0, OptionType.PUT, _EXP_A, gamma=0.01),
            _quote(1950.0, OptionType.PUT, _EXP_B, gamma=0.01),
            _quote(1900.0, OptionType.PUT, _EXP_A, gamma=0.015),
        ],
        timestamp=NOW,
        provider="test",
    )
    snap = _engine()._calculate_from_chain(chain, now=NOW)
    assert snap["put_wall_strike"] == 1950.0
