"""Regression guard: the signal prompt must not surface the categorical
``signal_horizon`` label to the micro model.

Durability/horizon judgment was moved out of indicator categorical tags and into
the AI's reasoning (see ``skills/trader_expert.md``). Indicators still stamp
``signal_horizon`` on their payloads — other consumers (persistence to
``signal_attempts``, websocket serializers, frontend) rely on it — but the signal
prompt withholds it so the model reasons about durability from the raw
``window_seconds`` / ``window_fill_pct`` / recency fields instead.

This populates every section that carries the tag (delta timeframes, program,
SVI, absorption, absorption_sweeps, heatmap key levels) and asserts the label
never reaches the rendered prompt, while the raw substrate is retained. It would
fail against the pre-change code, which dumped the absorption / sweeps rows
(and the delta timeframes) verbatim.
"""
from __future__ import annotations

import copy

from booksmart.ai.prompt_builder import PromptBuilder
from booksmart.signals.bias_tracker import BiasStatus


def _full_context() -> dict:
    return {
        "instrument": "GCQ6:COMEX",
        "timestamp": "2026-05-29T11:29:00+00:00",
        "delta": {
            "session_cvd": -124,
            "timeframes": {
                "5m": {
                    "delta": 25, "returns_points": 7.2, "returns_pct": 0.16,
                    "window_fill_pct": 0.31, "bucket_count": 93,
                    "window_seconds": 300, "signal_horizon": "SESSION",
                },
                "1h": {
                    "delta": -274, "returns_points": 7.3, "returns_pct": 0.16,
                    "window_fill_pct": 0.39, "bucket_count": 1399,
                    "window_seconds": 3600, "signal_horizon": "STRUCTURAL",
                },
            },
        },
        "program": {
            "regime": "SELL_PROGRAM", "since": "x",
            "signal_horizon": "STRUCTURAL", "duration_seconds": 2580,
            "window_fill_pct": 1.0,
        },
        "svi": {
            "flow_regime": "NEUTRAL", "buckets_completed": 36,
            "signed_pressure_short": -0.114, "signed_pressure_long": -0.005,
            "persistence_lag1": 0.11, "run_length": 3, "sign_flip_rate": 0.4,
            "lead_corr_k": 0.0, "cum_signed_volume": -828,
            "pressure_price_divergence": False, "signed_imbalance": -0.03,
            "bucket_duration_seconds": 45, "window_fill_pct": 0.95,
            "window_seconds": 1240, "signal_horizon": "STRUCTURAL",
        },
        "absorption": [{
            "state": "HELD", "price": 4560.0, "side": "SELL", "resilience": 1.0,
            "window_seconds": 180, "window_fill_pct": 0.6,
            "signal_horizon": "STRUCTURAL",
        }],
        "absorption_sweeps": [{
            "detection_method": "IMPACT", "price": 4560.0, "side": "SELL",
            "window_seconds": 30, "signal_horizon": "TACTICAL",
        }],
        "heatmap_key_levels": [{
            "price_zone": 4560.0, "above_price": True, "persistence_pct": 0.77,
            "traded_volume": 100, "ask_volume": 50, "distance_ticks": 1,
            "distance_category": "near", "trend": "thinning", "resilience": 1.0,
            "signal_horizon": "STRUCTURAL",
        }],
        "_freshness_meta": {
            "delta": {"freshness": "live"},
            "program": {"freshness": "live"},
            "svi": {"freshness": "live", "warmup": "complete", "bucket_duration_s": 45},
            "absorption": {"freshness": "live"},
            "absorption_sweeps": {"freshness": "live"},
            "heatmap": {"freshness": "live", "regime": "BREAKOUT_IMMINENT"},
        },
    }


def test_signal_prompt_omits_categorical_horizon_label():
    builder = PromptBuilder()
    _, user = builder.build_signal_prompt(_full_context(), macro_brief="Macro brief.")

    # The categorical label must not reach the model in ANY section: neither the
    # raw JSON key (delta / absorption / sweeps dumps) nor the rendered label
    # (program / SVI sections).
    assert "signal_horizon" not in user
    assert "Horizon:" not in user

    # The raw substrate the model now reasons from must remain present.
    assert "window_seconds" in user
    assert "window_fill_pct" in user


def test_signal_prompt_dimensions_and_bias_status_carry_no_horizon_label():
    """The CRB-overhaul additions (<dimensions> legend, dimension="flow" tags,
    and the <bias_status> block) must appear in the signal prompt WITHOUT
    reintroducing the categorical horizon label."""
    builder = PromptBuilder()
    bias_status = BiasStatus(
        status="FLIPPED", new_bias="SHORT", fired_trigger="SVI_REGIME:TRENDING_SHORT"
    )
    _, user = builder.build_signal_prompt(
        _full_context(), macro_brief="Macro brief.", bias_status=bias_status
    )

    # The new structural additions are present.
    assert "<dimensions" in user
    assert "FLOW (collinear -> ONE vote): delta + program + svi" in user
    # The flow-trio sections carry the flow dimension attribute.
    assert 'dimension="flow">' in user
    # The bias-status handoff block renders with its STATUS:NEW_BIAS + trigger.
    # The opening tag now also carries the Phase-E squeeze attributes.
    assert (
        '<bias_status squeeze_watch="NONE" armed_minutes="0">FLIPPED:SHORT '
        "— fired_trigger: SVI_REGIME:TRENDING_SHORT</bias_status>"
        in user
    )

    # The invariant still holds across the new blocks: NO categorical horizon.
    assert "signal_horizon" not in user
    assert "Horizon:" not in user


def test_building_signal_prompt_does_not_mutate_context():
    builder = PromptBuilder()
    ctx = _full_context()
    before = copy.deepcopy(ctx)

    # Pass a bias_status too, so the <bias_status>/<macro_directive> path is
    # exercised — the source context must still be left untouched.
    builder.build_signal_prompt(
        ctx,
        macro_brief="Macro brief.",
        bias_status=BiasStatus(status="HOLDS"),
    )

    # The tag is stripped on a copy: the source payloads (persisted to
    # signal_attempts and read by other consumers) must be untouched.
    assert ctx == before
    assert ctx["delta"]["timeframes"]["1h"]["signal_horizon"] == "STRUCTURAL"
    assert ctx["absorption"][0]["signal_horizon"] == "STRUCTURAL"
    assert ctx["absorption_sweeps"][0]["signal_horizon"] == "TACTICAL"
