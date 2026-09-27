"""GEX weight rule, structural safety valve, and oi_coverage decoupling.

WHAT this pins (per the WP shared contracts):
- WEIGHT RULE (per quote, dte = engine._bucket_dte(q.expiration, NOW)):
    dte <= 0 -> weight = volume, full stop (OI is WITHHELD at/past expiry, B3)
    dte == 1 -> weight = volume if volume > 0 else open_interest
                (volume preferred; OI is structurally stale for 0/1DTE)
    dte >= 2 -> weight = open_interest if open_interest > 0 else
                (volume if the chain-wide valve fired else 0)
                (OI-strict; volume is flow, not inventory)
- SAFETY VALVE (scoped to the DTE>=2 structural subset ONLY): accumulate
    structural_avail_total += (oi if oi>0 else volume) and
    structural_oi_avail += same-when-oi>0; the valve fires iff
    structural_avail_total > 0 and structural_oi_avail/structural_avail_total < 0.20.
    snap["gex_basis"] == "volume_fallback" when fired, else "oi". A chain with no
    DTE>=2 quotes -> valve vacuous -> "oi". The DTE<=1 rule is NEVER altered.
- oi_coverage DECOUPLING: oi_coverage stays the availability diagnostic — denominator
    all_weight_total += (oi if oi>0 else volume) per quote, numerator
    oi_weight_total += that-when-oi>0 — INDEPENDENT of the GEX weight actually used.
    OI-strict zeros must NOT inflate coverage.

WHY hand-computed: every expected GEX is derived from the strike_gex formula
(gamma*weight*100*spot^2*0.01, puts negative) so the weight actually chosen is
auditable, not inferred. The feed stub declares provides_greeks()=True so the
explicit per-quote gamma is used as-is (no client-side enrichment).
"""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.gex import strike_gex
from booksmart.options.types import OptionQuote, OptionsChainSnapshot, OptionType

# Fixed reference instant, a Friday. DTE counts sessions, so 2026-06-05 reads DTE0,
# 2026-06-08 reads DTE1 and 2026-06-25 reads DTE14 regardless of intraday time.
NOW = datetime(2026, 6, 5, 12, 0, tzinfo=timezone.utc)
EXP_DTE0 = datetime(2026, 6, 5, 18, 0, tzinfo=timezone.utc)
EXP_DTE20 = datetime(2026, 6, 25, 18, 0, tzinfo=timezone.utc)

# strike_gex(gamma=0.01, weight, spot=2000) == 0.01 * weight * 100 * 2000**2 * 0.01
# == weight * 40000  (calls positive, puts negative).
SPOT = 2000.0
GAMMA = 0.01


class _GreeksFeed:
    """Provider-greeks feed stub: engine uses the explicit per-quote gamma/iv as-is,
    so no client-side enrichment runs and the GEX arithmetic stays deterministic."""

    def provides_greeks(self) -> bool:
        return True


def _engine() -> OptionsEngine:
    return OptionsEngine(feed=_GreeksFeed(), config=OptionsEngineConfig(symbol="GC"))


def _quote(
    strike: float,
    expiration: datetime,
    option_type: OptionType,
    *,
    open_interest: int,
    volume: int,
    gamma: float = GAMMA,
    iv: float = 0.20,
) -> OptionQuote:
    return OptionQuote(
        symbol=f"OG{'C' if option_type is OptionType.CALL else 'P'}{int(strike)}",
        underlying="GC",
        strike=strike,
        expiration=expiration,
        option_type=option_type,
        bid=10.0,
        ask=11.0,
        volume=volume,
        open_interest=open_interest,
        timestamp=NOW,
        gamma=gamma,
        iv=iv,
    )


def _chain(quotes: list[OptionQuote]) -> OptionsChainSnapshot:
    return OptionsChainSnapshot(
        underlying="GC", spot_price=SPOT, quotes=quotes, timestamp=NOW, provider="test"
    )


# ── DTE<=1: volume preferred over OI ─────────────────────────────────────────


def test_dte0_prefers_volume():
    """A single DTE0 call OI=200/vol=100 -> weight = volume (100), NOT OI.

    total_gex == strike_gex(0.01, 100, 2000) == 100 * 40000 == 4_000_000.
    No DTE>=2 quotes exist, so the structural valve is vacuous -> gex_basis "oi".
    """
    snap = _engine()._calculate_from_chain(
        _chain([_quote(2000.0, EXP_DTE0, OptionType.CALL, open_interest=200, volume=100)]),
        now=NOW,
    )
    expected = strike_gex(GAMMA, 100, SPOT, multiplier=100, is_call=True)
    assert expected == pytest.approx(4_000_000.0)
    assert snap["total_gex"] == pytest.approx(expected)
    assert snap["gex_basis"] == "oi"


def test_dte0_volume_zero_never_borrows_oi():
    """DTE0 call OI=200/vol=0 -> weight 0: OI is withheld at expiry (B3).

    total_gex == 0, and the bucket carrying it is published unavailable with
    the ledger's reason rather than showing an OI-derived surface.
    """
    snap = _engine()._calculate_from_chain(
        _chain([_quote(2000.0, EXP_DTE0, OptionType.CALL, open_interest=200, volume=0)]),
        now=NOW,
    )
    assert snap["total_gex"] == pytest.approx(0.0)
    assert snap["gex_basis"] == "oi"


def test_friday_read_of_monday_expiry_prefers_volume():
    """A Monday expiry read on Friday is 1 session, so volume is the weight (B1).

    NOW is Friday 2026-06-05 and the expiry is Monday 2026-06-08: three calendar
    days, one session. OI=200/vol=100 therefore weights by volume (100), giving
    strike_gex(0.01, 100, 2000) == 4_000_000. Under the calendar diff the same
    quote reads DTE3, takes the OI-strict branch at weight 200, and doubles to
    8_000_000. This is the only arm in the file that spans a weekend.
    """
    exp_mon = datetime(2026, 6, 8, 18, 0, tzinfo=timezone.utc)
    snap = _engine()._calculate_from_chain(
        _chain([_quote(2000.0, exp_mon, OptionType.CALL, open_interest=200, volume=100)]),
        now=NOW,
    )
    expected = strike_gex(GAMMA, 100, SPOT, multiplier=100, is_call=True)
    assert expected == pytest.approx(4_000_000.0)
    assert snap["total_gex"] == pytest.approx(expected)


# ── DTE>=2: OI-strict (no valve), with coverage decoupling ───────────────────


def test_dte2plus_oi_strict_zeroes_no_oi_quote():
    """Two DTE20 calls: q1 OI=300/vol=120, q2 OI=0/vol=500 (different strikes).

    Structural OI availability share = 300 / (300 + 500) == 0.375 >= 0.20, so the
    valve does NOT fire. OI-strict therefore zeroes q2 (no OI), and total_gex is
    q1 alone at weight 300: strike_gex(0.01, 300, 2000) == 12_000_000. gex_basis "oi".

    Decoupling lock: oi_coverage's availability denominator STILL counts q2's 500
    (oi if oi>0 else volume), so coverage == 300 / 800 == 0.375 — the OI-strict zero
    must NOT inflate it to 1.0.
    """
    snap = _engine()._calculate_from_chain(
        _chain(
            [
                _quote(2000.0, EXP_DTE20, OptionType.CALL, open_interest=300, volume=120),
                _quote(2050.0, EXP_DTE20, OptionType.CALL, open_interest=0, volume=500),
            ]
        ),
        now=NOW,
    )
    expected = strike_gex(GAMMA, 300, SPOT, multiplier=100, is_call=True)
    assert expected == pytest.approx(12_000_000.0)
    assert snap["total_gex"] == pytest.approx(expected)
    assert snap["gex_basis"] == "oi"
    assert snap["oi_coverage"] == pytest.approx(300 / 800)


def test_safety_valve_chainwide_volume_fallback():
    """Several DTE20 calls ALL OI=0 with volumes -> structural OI share == 0.0 < 0.20,
    so the valve FIRES: gex_basis "volume_fallback" and volume becomes the weight.

    total_gex reflects volume weights (150 + 250 + 100 == 500): strike_gex(0.01, 500,
    2000) == 20_000_000 (nonzero). oi_coverage is computed independently from
    availability weights and stays 0.0 (every quote is volume-only) — NOT inflated.
    """
    snap = _engine()._calculate_from_chain(
        _chain(
            [
                _quote(1980.0, EXP_DTE20, OptionType.CALL, open_interest=0, volume=150),
                _quote(2000.0, EXP_DTE20, OptionType.CALL, open_interest=0, volume=250),
                _quote(2020.0, EXP_DTE20, OptionType.CALL, open_interest=0, volume=100),
            ]
        ),
        now=NOW,
    )
    expected = strike_gex(GAMMA, 500, SPOT, multiplier=100, is_call=True)
    assert expected == pytest.approx(20_000_000.0)
    assert snap["gex_basis"] == "volume_fallback"
    assert snap["total_gex"] == pytest.approx(expected)
    assert snap["total_gex"] != 0.0
    assert snap["oi_coverage"] == pytest.approx(0.0)


def test_valve_boundary():
    """The valve fires strictly BELOW a 0.20 structural OI-availability share.

    Share is over DTE>=2 quotes only, on availability weights (oi if oi>0 else volume).

    Below case: one OI-backed call (OI=19 -> avail 19) + one volume-only call
    (vol=81 -> avail 81). Share == 19/100 == 0.19 < 0.20 -> "volume_fallback".

    At/above case: OI=20 -> avail 20, vol=80 -> avail 80. Share == 20/100 == 0.20,
    which is NOT < 0.20 -> "oi".
    """
    below = _engine()._calculate_from_chain(
        _chain(
            [
                _quote(2000.0, EXP_DTE20, OptionType.CALL, open_interest=19, volume=5),
                _quote(2050.0, EXP_DTE20, OptionType.CALL, open_interest=0, volume=81),
            ]
        ),
        now=NOW,
    )
    assert below["gex_basis"] == "volume_fallback"

    at_threshold = _engine()._calculate_from_chain(
        _chain(
            [
                _quote(2000.0, EXP_DTE20, OptionType.CALL, open_interest=20, volume=5),
                _quote(2050.0, EXP_DTE20, OptionType.CALL, open_interest=0, volume=80),
            ]
        ),
        now=NOW,
    )
    assert at_threshold["gex_basis"] == "oi"


def test_valve_scope_is_dte2plus_subset_not_whole_chain():
    """The valve denominator is the DTE>=2 structural subset, never the whole chain.

    DTE0 call OI=0/vol=2000 (huge volume-only front quote) + DTE20 call OI=300/vol=0.
    - Subset (DTE>=2 only): structural OI share == 300 / 300 == 1.0 >= 0.20 -> "oi".
    - Whole-chain (the bug this pins): the DTE0 vol=2000 would swamp the denominator,
      300 / (300 + 2000) == 0.13 < 0.20, wrongly firing "volume_fallback".
    Asserting "oi" therefore fails a whole-chain valve and passes the subset valve.

    total_gex is unaffected by the valve: DTE0 weights by volume (2000) and DTE20 by
    OI (300), all calls -> strike_gex(0.01, 2300, 2000) == 2300 * 40000 == 92_000_000.
    """
    snap = _engine()._calculate_from_chain(
        _chain(
            [
                _quote(2000.0, EXP_DTE0, OptionType.CALL, open_interest=0, volume=2000),
                _quote(2010.0, EXP_DTE20, OptionType.CALL, open_interest=300, volume=0),
            ]
        ),
        now=NOW,
    )
    assert snap["gex_basis"] == "oi"
    expected = strike_gex(GAMMA, 2300, SPOT, multiplier=100, is_call=True)
    assert expected == pytest.approx(92_000_000.0)
    assert snap["total_gex"] == pytest.approx(expected)


def test_mixed_dte_each_quote_own_basis():
    """One chain mixing a DTE0 quote with two DTE20 quotes; each obeys its own rule.

    - DTE0 call OI=200/vol=100 -> volume preferred -> weight 100.
    - DTE20 call OI=400/vol=10 -> OI-backed -> weight 400.
    - DTE20 call OI=0/vol=50 -> structural share 400/(400+50) == 0.889 >= 0.20, so
      no valve and OI-strict zeroes it -> weight 0.

    All three are calls (additive). Hand total = strike_gex(0.01, 100, 2000) +
    strike_gex(0.01, 400, 2000) == 4_000_000 + 16_000_000 == 20_000_000.
    gex_basis "oi" (valve did not fire on the DTE>=2 subset).
    """
    snap = _engine()._calculate_from_chain(
        _chain(
            [
                _quote(2000.0, EXP_DTE0, OptionType.CALL, open_interest=200, volume=100),
                _quote(2000.0, EXP_DTE20, OptionType.CALL, open_interest=400, volume=10),
                _quote(2050.0, EXP_DTE20, OptionType.CALL, open_interest=0, volume=50),
            ]
        ),
        now=NOW,
    )
    expected = strike_gex(GAMMA, 100, SPOT, multiplier=100, is_call=True) + strike_gex(
        GAMMA, 400, SPOT, multiplier=100, is_call=True
    )
    assert expected == pytest.approx(20_000_000.0)
    assert snap["total_gex"] == pytest.approx(expected)
    assert snap["gex_basis"] == "oi"


def test_spot_guard_dict_has_gex_basis():
    """A non-positive spot hits the early-return guard, which still carries the
    nominal gex_basis "oi" and a None zero_gamma (the n/a contract end-to-end)."""
    chain = OptionsChainSnapshot(
        underlying="GC", spot_price=0.0, quotes=[], timestamp=NOW, provider="test"
    )
    snap = _engine()._calculate_from_chain(chain, now=NOW)
    assert snap["gex_basis"] == "oi"
    assert snap["zero_gamma"] is None
