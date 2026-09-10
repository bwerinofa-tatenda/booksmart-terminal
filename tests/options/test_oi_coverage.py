"""OI coverage of the GEX surface (A2 L4).

WHAT this pins: ``oi_coverage`` is the OI-weighted fraction of total GEX weight.
Per-quote weight = open_interest when OI>0, else session volume. oi_coverage is the
sum of weights from OI-backed quotes divided by the sum of all weights, or None when
nothing carries weight or spot is non-positive, so an unmeasured chain never reads
as an OI outage (D543). It lets the AI discount GEX/walls built mostly from volume.

WHY hand-computed: a mixed OI/volume chain must yield an exact, auditable fraction;
an all-OI chain is 1.0 and an all-volume chain is 0.0. The hedging dict carries the
rounded value through to the prompt.

Feed stub declares provides_greeks()=True so gamma is used as-is — oi_coverage is a
pure weight ratio independent of gamma, so this keeps the chain deterministic.
"""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.types import OptionQuote, OptionsChainSnapshot, OptionType

_EXP = datetime(2026, 6, 19, 17, 30, tzinfo=timezone.utc)
NOW = datetime(2026, 6, 5, 12, 0, tzinfo=timezone.utc)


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
    volume: int,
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
        underlying="GC", spot_price=2000.0, quotes=quotes, timestamp=NOW, provider="test"
    )


def test_mixed_chain_oi_coverage_is_hand_computed_fraction():
    """One OI-backed call (OI 300 -> weight 300) plus one volume-only call
    (OI 0, volume 100 -> weight 100): coverage == 300 / 400 == 0.75."""
    engine = _engine()
    snap = engine._calculate_from_chain(
        _chain(
            [
                _quote(2000.0, OptionType.CALL, open_interest=300, volume=120),
                _quote(2050.0, OptionType.CALL, open_interest=0, volume=100),
            ]
        ),
        now=NOW,
    )
    assert snap["oi_coverage"] == pytest.approx(0.75)
    # The hedging dict carries the (rounded) value through to the prompt.
    hp = engine._compute_hedging_pressure(snap)
    assert hp["oi_coverage"] == pytest.approx(0.75)


def test_all_oi_chain_coverage_is_one():
    """Every quote OI-backed -> coverage 1.0."""
    snap = _engine()._calculate_from_chain(
        _chain(
            [
                _quote(2000.0, OptionType.CALL, open_interest=400, volume=10),
                _quote(1950.0, OptionType.PUT, open_interest=200, volume=10),
            ]
        ),
        now=NOW,
    )
    assert snap["oi_coverage"] == pytest.approx(1.0)


def test_all_volume_chain_coverage_is_zero():
    """Every quote volume-only (OI 0) -> coverage 0.0."""
    engine = _engine()
    snap = engine._calculate_from_chain(
        _chain(
            [
                _quote(2000.0, OptionType.CALL, open_interest=0, volume=150),
                _quote(1950.0, OptionType.PUT, open_interest=0, volume=90),
            ]
        ),
        now=NOW,
    )
    hp = engine._compute_hedging_pressure(snap)
    assert snap["oi_coverage"] == pytest.approx(0.0)
    assert hp["oi_coverage"] == pytest.approx(0.0)


@pytest.mark.parametrize(
    "quotes",
    [
        [],
        [
            _quote(2000.0, OptionType.CALL, open_interest=0, volume=0),
            _quote(1950.0, OptionType.PUT, open_interest=0, volume=0),
        ],
    ],
    ids=["no_quotes", "no_open_interest_and_no_volume"],
)
def test_a_chain_with_nothing_to_weight_reports_coverage_as_unmeasured(quotes):
    engine = _engine()
    snap = engine._calculate_from_chain(_chain(quotes), now=NOW)
    hp = engine._compute_hedging_pressure(snap)
    assert snap["oi_coverage"] is None
    assert hp["oi_coverage"] is None


def test_a_non_positive_spot_reports_coverage_as_unmeasured():
    engine = _engine()
    chain = OptionsChainSnapshot(
        underlying="GC",
        spot_price=0.0,
        quotes=[_quote(2000.0, OptionType.CALL, open_interest=300, volume=120)],
        timestamp=NOW,
        provider="test",
    )
    snap = engine._calculate_from_chain(chain, now=NOW)
    hp = engine._compute_hedging_pressure(snap)
    assert snap["oi_coverage"] is None
    assert hp["oi_coverage"] is None
