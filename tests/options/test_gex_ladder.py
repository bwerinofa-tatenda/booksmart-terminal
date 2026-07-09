"""GEX ladder: 5 highest-|net GEX| strikes above and below spot (A2, user req).

WHAT this pins on the snapshot ``gex_ladder``:
- basis "oi" when any strike carries open interest (OI-only net GEX surface);
- exactly 5 entries per side when more are available, selected by |net_gex|;
- each side ordered strike-descending; above-spot strictly > spot, below-spot <= spot;
- volume-only chains fall back to basis "mixed";
- sparse chains yield short lists; ladder["spot"] echoes the chain spot.

WHY: the Telegram post renders this ladder around spot, so selection (top |net|),
the above/below split, and the spot anchor must be exact.

Feed stub declares provides_greeks()=True (deterministic per-quote gamma).
"""

from __future__ import annotations

from datetime import datetime, timezone

from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.types import OptionsChainSnapshot, OptionQuote, OptionType


_EXP = datetime(2026, 6, 19, 17, 30, tzinfo=timezone.utc)
NOW = datetime(2026, 6, 5, 12, 0, tzinfo=timezone.utc)
SPOT = 2000.0


class _GreeksFeed:
    def provides_greeks(self) -> bool:
        return True


def _engine() -> OptionsEngine:
    return OptionsEngine(feed=_GreeksFeed(), config=OptionsEngineConfig(symbol="GC"))


def _quote(
    strike: float,
    option_type: OptionType,
    *,
    open_interest: int,
    volume: int = 100,
    gamma: float = 0.01,
) -> OptionQuote:
    return OptionQuote(
        symbol=f"OG{'C' if option_type is OptionType.CALL else 'P'}{int(strike)}",
        underlying="GC",
        strike=strike,
        expiration=_EXP,
        option_type=option_type,
        bid=10.0,
        ask=11.0,
        volume=volume,
        open_interest=open_interest,
        timestamp=NOW,
        gamma=gamma,
    )


def _chain(quotes: list[OptionQuote]) -> OptionsChainSnapshot:
    return OptionsChainSnapshot(
        underlying="GC", spot_price=SPOT, quotes=quotes, timestamp=NOW, provider="test"
    )


def _strikes(entries: list[dict]) -> list[float]:
    return [e["strike"] for e in entries]


def test_oi_ladder_top_five_per_side_strike_descending():
    """Six strikes above and six below, all OI-backed. The strike with the tiniest
    |net_gex| on each side (OI 10) is dropped, leaving five per side ordered
    strike-descending, with the above/below split anchored at spot."""
    above = [
        _quote(s, OptionType.CALL, open_interest=(10 if s == 2010.0 else 500))
        for s in (2010.0, 2020.0, 2030.0, 2040.0, 2050.0, 2060.0)
    ]
    below = [
        _quote(s, OptionType.PUT, open_interest=(10 if s == 1940.0 else 500))
        for s in (1990.0, 1980.0, 1970.0, 1960.0, 1950.0, 1940.0)
    ]
    snap = _engine()._calculate_from_chain(_chain(above + below), now=NOW)
    ladder = snap["gex_ladder"]

    assert ladder["basis"] == "oi"
    assert ladder["spot"] == SPOT

    above_entries = ladder["above"]
    below_entries = ladder["below"]
    assert len(above_entries) == 5
    assert len(below_entries) == 5

    above_strikes = _strikes(above_entries)
    below_strikes = _strikes(below_entries)
    # Sorted strike-descending for display.
    assert above_strikes == sorted(above_strikes, reverse=True)
    assert below_strikes == sorted(below_strikes, reverse=True)
    # Split at spot: above strictly greater, below at or under spot.
    assert all(s > SPOT for s in above_strikes)
    assert all(s <= SPOT for s in below_strikes)
    # Lowest-|net| strike on each side dropped by the top-5 selection.
    assert 2010.0 not in above_strikes
    assert 1940.0 not in below_strikes
    # Each entry exposes strike + net_gex.
    for entry in above_entries + below_entries:
        assert "strike" in entry
        assert "net_gex" in entry


def test_volume_only_chain_falls_back_to_mixed_basis():
    """No open interest anywhere -> the OI-only surface is empty, so the ladder
    falls back to the mixed-weight net with basis "mixed"."""
    quotes = [
        _quote(2030.0, OptionType.CALL, open_interest=0, volume=200),
        _quote(1970.0, OptionType.PUT, open_interest=0, volume=200),
    ]
    snap = _engine()._calculate_from_chain(_chain(quotes), now=NOW)
    ladder = snap["gex_ladder"]
    assert ladder["basis"] == "mixed"
    assert ladder["spot"] == SPOT


def test_sparse_chain_yields_short_lists():
    """A two-strike chain (one above, one below, both OI-backed) yields one entry
    per side — never padded to five."""
    quotes = [
        _quote(2040.0, OptionType.CALL, open_interest=500),
        _quote(1960.0, OptionType.PUT, open_interest=500),
    ]
    snap = _engine()._calculate_from_chain(_chain(quotes), now=NOW)
    ladder = snap["gex_ladder"]
    assert len(ladder["above"]) == 1
    assert len(ladder["below"]) == 1
    assert _strikes(ladder["above"]) == [2040.0]
    assert _strikes(ladder["below"]) == [1960.0]
