"""WP7c — dealer-flow enrichment wired through OptionsEngine (CBOE path only).

Pins the additive contract: the CBOE analytics arm produces zero_delta / net_vanna
/ net_charm in the snapshot + hedging payloads (and per profile-carrying DTE
bucket), the spec-gated profile grid switches to gflows' 0.5x-1.5x / 300, and the
GC/Rithmic path is byte-identical (no keys, ±5% / 201 grid). Also pins the one
added prompt-hedging line and the one Telegram-digest line, both rendered ONLY
when the dealer-flow fields are present.
"""

from __future__ import annotations

import math
from datetime import datetime, timezone

from booksmart.ai.prompt_builder import PromptBuilder
from booksmart.core.types import HedgingDirection, HedgingPressureUpdate, HedgingRegime
from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.types import OptionsChainSnapshot, OptionQuote, OptionType
from booksmart.products.base import CboeIndexOptionsSpec
from booksmart.telegram.formatters import format_hedging_pressure

NOW = datetime(2026, 6, 5, 12, 0, tzinfo=timezone.utc)
EXP_0DTE = datetime(2026, 6, 5, 20, 0, tzinfo=timezone.utc)  # same date → 0DTE
EXP_DTE20 = datetime(2026, 6, 25, 18, 0, tzinfo=timezone.utc)
SPOT = 5000.0

_CURVE = {
    "1mo": 0.043,
    "3mo": 0.044,
    "6mo": 0.045,
    "1yr": 0.046,
    "2yr": 0.047,
    "5yr": 0.050,
    "10yr": 0.052,
}


class _GreeksFeed:
    def provides_greeks(self) -> bool:
        return True


def _q(strike, ot, exp, *, oi=0, vol=0, gamma=0.01, iv=0.20):
    return OptionQuote(
        symbol=f"X{'C' if ot is OptionType.CALL else 'P'}{int(strike)}",
        underlying="ES",
        strike=strike,
        expiration=exp,
        option_type=ot,
        bid=10.0,
        ask=11.0,
        volume=vol,
        open_interest=oi,
        timestamp=NOW,
        gamma=gamma,
        iv=iv,
    )


def _chain(quotes):
    return OptionsChainSnapshot(
        underlying="ES", spot_price=SPOT, quotes=quotes, timestamp=NOW, provider="cboe"
    )


def _cboe_engine(profile_range=0.50):
    spec = CboeIndexOptionsSpec(
        underlying_symbol="ES",
        endpoint_path="delayed_quotes/options/_SPX.json",
        rth_only=False,
        profile_range=profile_range,
    )
    return OptionsEngine(
        feed=_GreeksFeed(),
        config=OptionsEngineConfig(symbol="ES"),
        options_spec=spec,
        risk_free_curve_provider=lambda: _CURVE,
    )


def _gc_engine():
    return OptionsEngine(feed=_GreeksFeed(), config=OptionsEngineConfig(symbol="GC"))


# Two-sided DTE20 book: OI-backed call below spot + put above spot.
def _two_sided():
    return [
        _q(4900, OptionType.CALL, EXP_DTE20, oi=600),
        _q(5100, OptionType.PUT, EXP_DTE20, oi=600),
    ]


# ── Spec field ────────────────────────────────────────────────────────────────


def test_cboe_spec_profile_range_default():
    spec = CboeIndexOptionsSpec(
        underlying_symbol="ES", endpoint_path="x", rth_only=False
    )
    assert spec.profile_range == 0.50


# ── Profile grid is spec-gated ────────────────────────────────────────────────


def test_profile_grid_cboe_vs_gc():
    assert _cboe_engine()._profile_grid() == (300, 0.50)
    assert _gc_engine()._profile_grid() == (201, 0.05)
    # A non-default profile_range flows through.
    assert _cboe_engine(profile_range=0.40)._profile_grid() == (300, 0.40)


def test_cboe_engine_dealer_flow_enabled_gc_not():
    assert _cboe_engine()._dealer_flow_enabled is True
    assert _gc_engine()._dealer_flow_enabled is False


# ── CBOE snapshot + hedging carry the additive fields ─────────────────────────


def test_cboe_snapshot_carries_dealer_flow():
    snap = _cboe_engine()._calculate_from_chain(_chain(_two_sided()), now=NOW)
    assert "zero_delta" in snap and "net_vanna" in snap and "net_charm" in snap
    zd = snap["zero_delta"]
    assert isinstance(zd, float)
    # Flip sits inside the wide gflows grid and brackets the two strikes.
    assert SPOT * 0.5 < zd < SPOT * 1.5
    assert 4900.0 < zd < 5100.0
    assert math.isfinite(snap["net_vanna"]) and math.isfinite(snap["net_charm"])


def test_cboe_hedging_payload_carries_dealer_flow():
    eng = _cboe_engine()
    snap = eng._calculate_from_chain(_chain(_two_sided()), now=NOW)
    hp = eng._compute_hedging_pressure(snap)
    assert hp["zero_delta"] == snap["zero_delta"]
    assert hp["net_vanna"] == snap["net_vanna"]
    assert hp["net_charm"] == snap["net_charm"]


# ── GC path is byte-identical (no keys, ±5%/201 grid) ─────────────────────────


def test_gc_snapshot_has_no_dealer_flow_keys():
    eng = _gc_engine()
    snap = eng._calculate_from_chain(_chain(_two_sided()), now=NOW)
    assert "zero_delta" not in snap
    assert "net_vanna" not in snap
    assert "net_charm" not in snap
    # zero_gamma still computes on the unchanged ±5%/201 grid.
    assert isinstance(snap["zero_gamma"], float)
    hp = eng._compute_hedging_pressure(snap)
    assert "net_vanna" not in hp and "zero_delta" not in hp


# ── Per-DTE bucket: only profile-carrying views (all + 0dte) get dealer flow ──


def test_dealer_flow_per_bucket_matches_zero_gamma_gating():
    eng = _cboe_engine()
    quotes = [
        _q(4950, OptionType.CALL, EXP_0DTE, vol=400),
        _q(5050, OptionType.PUT, EXP_0DTE, vol=400),
        _q(4900, OptionType.CALL, EXP_DTE20, oi=600),
        _q(5100, OptionType.PUT, EXP_DTE20, oi=600),
    ]
    buckets = eng._compute_buckets(_chain(quotes), NOW)
    # all + 0dte compute the flip profile → carry dealer flow.
    for name in ("all", "0dte"):
        assert "net_vanna" in buckets[name]["snapshot"], name
        assert "net_vanna" in buckets[name]["hedging"], name
    # monthly does NOT compute the profile → no dealer flow (same gate as zero_gamma).
    assert "net_vanna" not in buckets["monthly"]["snapshot"]
    assert buckets["monthly"]["snapshot"]["zero_gamma"] is None


# ── ES fixture → sign / magnitude sanity ──────────────────────────────────────


def test_es_fixture_magnitude_and_placement_sanity():
    """A realistic 5-strike ES book → finite flip near spot + scaled net exposures.

    Magnitude sanity: net vanna/charm are nonzero and small (the gflows /1e9 scale
    is applied — an unscaled value would be ~1e6+), never NaN/inf."""
    eng = _cboe_engine()
    quotes = [
        _q(4800, OptionType.CALL, EXP_DTE20, oi=900),
        _q(4900, OptionType.CALL, EXP_DTE20, oi=1100),
        _q(5000, OptionType.CALL, EXP_DTE20, oi=700),
        _q(5000, OptionType.PUT, EXP_DTE20, oi=800),
        _q(5100, OptionType.PUT, EXP_DTE20, oi=1300),
        _q(5200, OptionType.PUT, EXP_DTE20, oi=1000),
    ]
    snap = eng._calculate_from_chain(_chain(quotes), now=NOW)
    assert SPOT * 0.85 < snap["zero_delta"] < SPOT * 1.15
    for key in ("net_vanna", "net_charm"):
        value = snap[key]
        assert math.isfinite(value)
        assert 0.0 < abs(value) < 10.0  # nonzero + /1e9-scaled magnitude


def test_es_net_vanna_sign_flips_with_atm_call_put_skew():
    """Through the engine, a single ATM strike flips net_vanna sign with the skew."""
    eng = _cboe_engine()

    def atm(call_oi, put_oi):
        return [
            _q(5000, OptionType.CALL, EXP_DTE20, oi=call_oi),
            _q(5000, OptionType.PUT, EXP_DTE20, oi=put_oi),
        ]

    call_heavy = eng._calculate_from_chain(_chain(atm(1200, 200)), now=NOW)
    put_heavy = eng._calculate_from_chain(_chain(atm(200, 1200)), now=NOW)
    assert call_heavy["net_vanna"] * put_heavy["net_vanna"] < 0.0


# ── Rendering: prompt line + Telegram digest line ─────────────────────────────


def _hp(with_flow: bool):
    hp = {
        "score": 0.31,
        "direction": "BULLISH",
        "regime": "MEAN_REVERSION",
        "regime_intensity": 0.64,
        "gex_regime_score": 0.41,
        "wall_gravity": -0.22,
        "zero_gamma_score": 0.15,
        "pc_trend_score": -0.10,
        "narrative": "Positive GEX regime.",
    }
    if with_flow:
        hp["zero_delta"] = 5012.5
        hp["net_vanna"] = -123456.0
        hp["net_charm"] = 98765.0
    return hp


def test_prompt_renders_dealer_flow_line_only_when_present():
    pb = PromptBuilder()
    out_flow = pb._format_context_sections(
        {"_freshness_meta": {}, "hedging_pressure": _hp(True)}
    )
    assert "Dealer flows:" in out_flow
    assert "zero_delta=$5012.50" in out_flow
    assert "net_vanna=-123,456" in out_flow
    assert "net_charm=+98,765" in out_flow

    out_gc = pb._format_context_sections(
        {"_freshness_meta": {}, "hedging_pressure": _hp(False)}
    )
    assert "Dealer flows" not in out_gc  # GC byte-identity of the hedging block


def test_prompt_dealer_flow_line_renders_na_for_missing_zero_delta():
    pb = PromptBuilder()
    hp = _hp(True)
    hp["zero_delta"] = None
    out = pb._format_context_sections(
        {"_freshness_meta": {}, "hedging_pressure": hp}
    )
    assert "zero_delta=n/a" in out


def _event():
    return HedgingPressureUpdate(
        symbol="ES",
        timestamp=NOW,
        score=0.31,
        direction=HedgingDirection.BULLISH,
        regime=HedgingRegime.MEAN_REVERSION,
        regime_intensity=0.64,
        gex_regime_score=0.41,
        wall_gravity=-0.22,
        zero_gamma_score=0.15,
        pc_trend_score=-0.10,
    )


def test_telegram_renders_dealer_flow_line_only_when_present():
    with_flow = format_hedging_pressure(
        _event(),
        dealer_flow={"zero_delta": 5012.5, "net_vanna": -1_230_000.0, "net_charm": 45_000.0},
    )
    assert "Dealer flows" in with_flow.text
    assert "zΔ" in with_flow.text
    assert "vanna -1.2M" in with_flow.text
    assert "charm +45.0K" in with_flow.text

    without = format_hedging_pressure(_event())
    assert "Dealer flows" not in without.text  # GC digest byte-identity


def test_telegram_dealer_flow_na_for_missing_zero_delta():
    msg = format_hedging_pressure(
        _event(),
        dealer_flow={"zero_delta": None, "net_vanna": 10.0, "net_charm": 20.0},
    )
    assert "Dealer flows" in msg.text
    assert "zΔ n/a" in msg.text
