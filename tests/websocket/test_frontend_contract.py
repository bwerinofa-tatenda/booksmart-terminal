"""ws_contract.json conformance (frontend v2 plan §4.8).

Loads the checked-in contract and asserts every listed event's serializer and
every listed history domain's normalizer actually emit the required fields —
the single source of truth that kills mock/live and history/live drift.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone

import _events as E
import pytest

from booksmart.core.booksmart_data_models import (
    BdRegimeTransitionModel,
    FlowAbsorptionEventModel,
    LevelReactionModel,
    MarketBriefModel,
    OptionsSnapshotModel,
    OptionsStrikeDataModel,
    OutlookRunModel,
    SignalAttemptModel,
    SignalEventModel,
    StagingFusionPanelModel,
    StagingMarketBriefModel,
    StagingMechDirectiveModel,
    StagingSpecialistFindingModel,
)
from booksmart.core.models import (
    AbsorptionEventModel,
    DailyBarModel,
    DataCoverageModel,
    DeltaMetricModel,
    EpisodeLogModel,
    HedgingPressureModel,
    LargeTradeAlertModel,
    LargeTradeFollowThroughModel,
    LiquidityDynamicsModel,
    LiquidityKeyLevelModel,
    LiquidityRegimeModel,
    SessionCVDModel,
    SVIAlertModel,
    SVIMetricModel,
    SweepEventModel,
    TradeModel,
    UOAEventModel,
    VolumeProfileSnapshotModel,
)
from booksmart.websocket import serializers as S
from booksmart.websocket.hello import build_hello
from booksmart.websocket.history_api import DOMAINS
from booksmart.websocket.server import _build_news_state_payload, _build_options_status_payload

TS = datetime(2026, 6, 20, 12, 0, 0, tzinfo=timezone.utc)

with open("frontend/contract/ws_contract.json", encoding="utf-8") as _handle:
    CONTRACT = json.load(_handle)


def test_contract_is_valid_and_versioned() -> None:
    assert CONTRACT["ws_contract"] == 2
    assert isinstance(CONTRACT["events"], dict)
    assert isinstance(CONTRACT["history"], dict)


def test_contract_lists_the_seven_new_events() -> None:
    for event_type in (
        "LARGE_TRADE",
        "LARGE_TRADE_FT",
        "VOLUME_PROFILE",
        "COB_SNAPSHOT",
        "REGIME_UPDATE",
        "LEVEL_REACTION",
        "OPTIONS_LADDER",
    ):
        assert event_type in CONTRACT["events"]


# ── events ───────────────────────────────────────────────────────────────────


def _serializer_event_payloads() -> dict[str, dict]:
    """eventType → a representative serialized payload for every event."""
    return {
        "HELLO": build_hello(),
        "TRADE": S.serialize(E.make_trade()),
        "PRICE_TICK": S.serialize_price_tick(E.make_trade()),
        "DELTA": S.serialize(E.make_delta()),
        "SVI": S.serialize(E.make_svi()),
        "SVI_ALERT": S.serialize(E.make_svi_alert()),
        "ABSORPTION": S.serialize(E.make_absorption()),
        "SWEEP": S.serialize(E.make_sweep()),
        "LIQUIDITY_MARKER": S.serialize(E.make_liquidity_marker()),
        "LIQUIDITY_KEY_LEVEL": S.serialize(E.make_key_level()),
        "ECONOMIC_CALENDAR": S.serialize(E.make_calendar()),
        "HEDGING_PRESSURE": S.serialize(E.make_hedging()),
        "SIGNAL_CREATED": S.serialize(E.make_signal_created()),
        "SIGNAL_UPDATED": S.serialize(E.make_signal_updated()),
        "MARKET_BRIEF": S.serialize(E.make_market_brief()),
        "MARKET_HOLIDAY": S.serialize(E.make_market_holiday()),
        "UOA": S.serialize(E.make_uoa()),
        "OPTIONS_STATUS": _build_options_status_payload(False, "msg"),
        "UOA_STATUS": {
            "eventType": "UOA_STATUS",
            "degraded": False,
            "message": "",
            "supported_signals": [],
        },
        "DEPTH_SNAPSHOT": {"eventType": "DEPTH_SNAPSHOT", "t": 1.0, "mid": 1.0, "levels": []},
        "LARGE_TRADE": S.serialize(E.make_large_trade()),
        "LARGE_TRADE_FT": S.serialize(E.make_large_trade_ft()),
        "LEVEL_REACTION": S.serialize(E.make_level_reaction()),
        "VOLUME_PROFILE": S.serialize_volume_profile_state(_vp_state(), timestamp=TS),
        "COB_SNAPSHOT": S.serialize_cob_snapshot(_cob(), _dyn(), instrument="GCQ6", timestamp=TS),
        "REGIME_UPDATE": S.serialize_regime_update(_regime_state(), timestamp=TS),
        "OPTIONS_LADDER": S.serialize_options_ladder(
            hedging=_ladder_hedging(), snapshot=_ladder_snapshot(), symbol="GC", timestamp=TS
        ),
        "KILLZONE_UPDATE": S.serialize(E.make_killzone_update()),
        "OUTLOOK": S.serialize(E.make_outlook_run_completed()),
        "SPECIALIST_CYCLE": S.serialize(E.make_specialist_cycle_stored()),
        "REGIME_TRANSITION": S.serialize(E.make_regime_transition()),
        "EPISODE": S.serialize(E.make_episode()),
        # Built by the poll rather than by a serializer, so the builder is what this
        # calls. The rows are the shape `news/store.py`'s two readers project.
        "NEWS_STATE": _build_news_state_payload(
            [
                {
                    "key": "2026-06-20|12:00|USD|Core CPI m/m",
                    "name": "Core CPI m/m",
                    "country": "USD",
                    "ts": TS.timestamp(),
                    "actual": "0.2%",
                    "forecast": "0.1%",
                    "previous": "0.1%",
                }
            ],
            [{"key": "https://ff/news/1", "title": "Fed speaker crosses the wires", "ts": TS.timestamp()}],
        ),
    }


def _vp_state() -> dict:
    return {
        "instrument": "GCQ6",
        "poc": 1.0,
        "poc_volume": 2,
        "poc_delta": 0,
        "value_area_high": 3.0,
        "value_area_low": 1.0,
        "value_area_pct": 0.7,
        "session_high": 4.0,
        "session_low": 0.0,
        "high_volume_nodes": [],
        "prior_day": None,
    }


def _cob():
    from booksmart.indicators.liquidity.cob import CobRow, CobSnapshot

    return CobSnapshot(mid=2350.0, rows=[CobRow(bin_price=2350.0, bid=1, ask=1, newest_age_s=1.0)], blocks=[])


def _dyn() -> dict:
    return {"bid_total": 1, "ask_total": 1, "near_bid": 1, "near_ask": 1, "regime": "RANGE", "regime_confidence": 0.5}


def _regime_state() -> dict:
    return {
        "instrument": "GCQ6",
        "timeframes": {"5m": {"price_regime": "DRIFT_UP", "vol_regime": "QUIET", "returns_points": 1.0, "range_points": 2.0}},
    }


def _ladder_hedging() -> dict:
    bucket = {
        "snapshot": {
            "total_gex": 1.0,
            "gross_gex": 2.0,
            "call_wall_strike": 2400.0,
            "call_wall_gex": 1.0,
            "put_wall_strike": 2300.0,
            "put_wall_gex": 1.0,
            "zero_gamma": 2345.0,
            "pc_ratio": 1.1,
            "gex_ladder": {"above": [{"strike": 2400.0, "net_gex": 1.0}], "below": [{"strike": 2300.0, "net_gex": -1.0}]},
        },
        "hedging": {
            "score": 0.5,
            "direction": "BULLISH",
            "regime": "MOMENTUM",
            "regime_intensity": 0.3,
            "wall_gravity": 0.1,
            "oi_shift_score": 0.4,
        },
    }
    return {"buckets": {"all": bucket}}


def _ladder_snapshot() -> dict:
    return {"spot_price": 2350.0, "oi_coverage": 0.8, "gex_basis": "oi"}


@pytest.mark.parametrize("event_type", sorted(CONTRACT["events"]))
def test_every_event_serializer_emits_contract_fields(event_type: str) -> None:
    payloads = _serializer_event_payloads()
    assert event_type in payloads, f"no fixture for contract event {event_type}"
    payload = payloads[event_type]
    if event_type == "HELLO":
        # HELLO's fields live under data.
        actual = set(payload["data"].keys())
    else:
        actual = set(payload.keys())
    required = set(CONTRACT["events"][event_type])
    missing = required - actual
    assert not missing, f"{event_type} serializer missing {missing}"


def test_every_contract_event_has_a_fixture() -> None:
    # Guards against a new contract event slipping in without a serializer check.
    assert set(CONTRACT["events"]) == set(_serializer_event_payloads())


# ── history domains ──────────────────────────────────────────────────────────


def _history_model_instances() -> dict[str, object]:
    """domain → a minimal in-memory model row for the normalizer."""
    return {
        "delta": DeltaMetricModel(
            timestamp=TS, instrument="GCQ6", timeframe="5m", delta=1, buy_volume=2,
            sell_volume=1, imbalance=0.1, delta_rate=0.5, trade_count=3,
        ),
        "session_cvd": SessionCVDModel(timestamp=TS, instrument="GCQ6", window_cvd=100),
        "daily_bars": DailyBarModel(
            trade_date=datetime(2026, 6, 18).date(), instrument="GCQ6", open=1.0, high=2.0,
            low=0.5, close=1.5, volume=100, bid_volume=50, ask_volume=50, source="t",
        ),
        "svi": SVIMetricModel(
            timestamp=TS, instrument="GCQ6", bucket_volume=1, buckets_completed=1,
            bucket_duration_seconds=30.0, signed_imbalance=0.1, signed_pressure_short=0.2,
            signed_pressure_long=0.1, signed_pressure_ema=None, cum_signed_volume=5,
            persistence_lag1=0.1, persistence_lag_k=[0.1], run_length=1, sign_flip_rate=0.1,
            imbalance_dispersion=0.1, lead_corr_k=0.1, pressure_price_divergence=False,
            flow_regime="DRIFT_LONG",
        ),
        "svi_alerts": SVIAlertModel(
            ts=TS, instrument="GCQ6", flow_regime="TRENDING_LONG", previous_regime="DRIFT_LONG",
            signed_pressure_short=0.4, persistence_lag1=0.2, message="m",
        ),
        # The three stamps are deliberately distinct, so an arm that reads the wrong one
        # cannot pass by coincidence (D456).
        "absorption": AbsorptionEventModel(
            instrument="GCQ6", timestamp=TS, price_level=2350.0, volume=200, side="SELL",
            first_trade_time=datetime(2026, 6, 20, 11, 55, 0, tzinfo=timezone.utc),
            last_trade_time=datetime(2026, 6, 20, 11, 58, 20, tzinfo=timezone.utc),
            time_window_ms=1500, aggressor_trades=12, detection_method="v", threshold_used=150,
            price_impact=0.4, volume_delta_ratio=0.6, measurement_windows_minutes=[1, 5],
        ),
        "sweeps": SweepEventModel(
            instrument="GCQ6", timestamp=TS, price_level=2351.0, volume=180, side="BUY",
            time_window_ms=800, aggressor_trades=9, detection_method="s", threshold_used=120,
            price_impact=0.5, volume_delta_ratio=0.7,
        ),
        "flow_absorption": FlowAbsorptionEventModel(
            ts=TS, instrument="GCQ6", detection_method="d", timeframe="5m", window_seconds=60.0,
            side="BUY", returns_points=1.0, directional_return_points=1.0, returns_floor_points=0.5,
            delta=10.0, delta_threshold=5.0, ft_volume_total=100.0, originating_trade_id="x",
            signal_horizon="SESSION",
        ),
        "large_trades": LargeTradeAlertModel(
            ts=TS, instrument="GCQ6", threshold_contracts=20, trade_volume=40, side="BUY",
            price=2350.0, trade_id="lt-1",
        ),
        # side is Rithmic's aggressor code here, not the Side enum large_trades carries
        # (nats_feed._AGGRESSOR_BUY); normalize_trade_history translates it (D383).
        "trades": TradeModel(
            ts=TS, instrument="GCQ6", price=2350.0, volume=12, side=1, aggressor_raw=1,
            trade_id="GCQ6:1750000000:41", source="live",
        ),
        "large_trade_fts": LargeTradeFollowThroughModel(
            triggered_at=TS, instrument="GCQ6", side="BUY", stage="1m", window_start=TS,
            window_end=TS, threshold=60, volume_total=140, opposite_volume_total=20,
            net_volume=120, contributing_trades=8, originating_trade_id="lt-1",
        ),
        "liquidity_levels": LiquidityKeyLevelModel(
            timestamp=TS, instrument="GCQ6", price_zone=2348.0, zone_width_ticks=4, avg_volume=500,
            role="support", event_type="NEW_LEVEL", persistence_pct=0.8, distance_ticks=12,
        ),
        "liquidity_markers": LiquidityDynamicsModel(
            timestamp=TS, instrument="GCQ6", event_type="STACKING", price_level=2349.0, side="BID",
            volume_delta=40, volume_before=100, volume_after=140, at_key_level=True, order_count=1,
            stacking_count=1, pulling_count=0, dominant="STACKING", implication="",
            mbo_add_count=1, mbo_delete_count=0, mbo_modify_count=0, size_bucket="MEDIUM",
            window_seconds=60.0, sample_count=1,
        ),
        "liquidity_regimes": LiquidityRegimeModel(
            timestamp=TS, instrument="GCQ6", regime="RANGE", previous_regime="UPTREND",
            bid_imbalance_ratio=1.0, near_imbalance_ratio=1.1, confidence=0.7,
        ),
        "level_reactions": LevelReactionModel(
            id=1, created_at=TS, instrument="GCQ6", price=2348.0, role="support", tier="A",
            state="S1_CONFIRMED", scenario="S1_CONFIRMED", evidence_json={"path": "eaten"},
        ),
        "volume_profile": VolumeProfileSnapshotModel(
            date=datetime(2026, 6, 18).date(), instrument="GCQ6", poc_price=2350.0,
            value_area_high=2360.0, value_area_low=2340.0, session_high=2375.0, session_low=2325.0,
            total_volume=10000, price_buckets=[{"price": 2350.0, "volume": 100}],
        ),
        "hedging": HedgingPressureModel(
            timestamp=TS, symbol="GC", score=0.5, direction="BULLISH", regime="MOMENTUM",
            regime_intensity=0.3, call_wall_strike=2400.0, put_wall_strike=2300.0, narrative="n",
        ),
        "options_snapshots": OptionsSnapshotModel(
            id=1, symbol="GC", provider="rithmic", fetched_at=TS, spot_price=2350.0,
            total_gex_oi=1.0, top_5_gex=[],
        ),
        "options_strikes": OptionsStrikeDataModel(
            fetched_at=TS, snapshot_id=1, strike=2400.0, expiration=TS.isoformat(), option_type="call",
        ),
        "uoa": UOAEventModel(
            ts=TS, symbol="OGQ6C2400", underlying="GC", strike=2400.0, expiry=TS,
            option_type="CALL", signal_type="BLOCK_TRADE", severity="HIGH", volume=500,
            open_interest=100, volume_oi_ratio=5.0, volume_vs_adv=3.0, delta=0.5, premium=1000.0,
            trade_side="BUY", dte=7, moneyness="OTM", event_seq=0,
        ),
        "signal_events": SignalEventModel(
            id=1, ts=TS, signal_id="sig-1", update_type="TARGET_HIT", target_index=0,
            instrument="GCQ6", signal_type="LONG", confidence="HIGH",
        ),
        "market_briefs": MarketBriefModel(
            id=1, instrument="GC", content="x", session="NEW_YORK", generated_at=TS, brief_type="market",
        ),
        "coverage": DataCoverageModel(
            data_type="bars", instrument="GCQ6", start_ts=TS, end_ts=TS, source="rithmic",
        ),
        "specialist_findings": StagingSpecialistFindingModel(
            generated_at=TS, cycle_id="cyc-1", panel_id="pan-1", specialist_key="svi",
            bias="LONG", state="TRENDING_LONG", trajectory="STRENGTHENING", confidence=0.7,
            one_line="flow leads long", primary_level=2350.0, primary_level_role="support",
            degraded=False, failure_class=None, retry_count=0, latency_ms=1200,
            provider="anthropic", model="claude",
        ),
        "fusion_panels": StagingFusionPanelModel(
            generated_at=TS, cycle_id="cyc-1", panel_id="pan-1", alignment_score=3.5,
            dimensions_aligned=3, long_alignment_score=3.5, short_alignment_score=0.0,
            dominant_side="LONG", shared_level_weight=1.5,
            flow_vote='{"direction": "LONG", "vote": 1, "agreement": "COHERENT", "quality": "durable"}',
            cycle_mode="FULL", cycle_complete=True,
        ),
        "staging_market_briefs": StagingMarketBriefModel(
            generated_at=TS, cycle_id="cyc-1", panel_id="pan-1", session="NEW_YORK",
            dimensions_aligned=3, code_dimensions_aligned=3, directive_ok=True,
            directive_repaired=False,
            content="<brief_directive>\nregime: TREND\nbias: LONG\nconviction: HIGH\nprimary_p: 0.6\n</brief_directive>",
        ),
        "mech_directives": StagingMechDirectiveModel(
            generated_at=TS, created_at=TS, cycle_id="cyc-1", panel_id="pan-1",
            instrument="GC", brief_mode="shadow", bias="LONG", brain_bias="SHORT",
            match_bias=False,
        ),
        "signal_attempts": SignalAttemptModel(
            created_at=TS, instrument="GC", outcome="GATED", signal_id="sig-1",
            signal_type="LONG", confidence="HIGH", failed_gate="SCORE_BELOW_FLOOR",
            veto_reason=None, bias_status="HOLDS", suppressed_duplicate=False,
            decision_json='{"emit": false, "final_tier": "LOW", "net": 1.0, "gates": {}, '
            '"components": {}, "primary_reason": "SCORE_BELOW_FLOOR", "mode": "enforce"}',
        ),
        "regime_transitions": BdRegimeTransitionModel(
            created_at=TS, instrument="GCQ6", axis="PRICE", window="15m",
            previous_label="BALANCED", new_label="DRIFT_UP", kind="ONSET", magnitude=3.5,
            vol_regime="ELEVATED", window_fill_pct=0.9, confirmed_minutes=3, grade="WATCH",
            conjunction_json='{"C1_VOL": true, "C3_FLOW": true, "C4_BRIEF": false, "grade": "WATCH"}',
            advisory_sent=True,
        ),
        # transitions carries ISO STRINGS, not datetimes — the column is JSONB and the
        # writer converts (core.models episode_event_to_row_dict).
        "pattern_episodes": EpisodeLogModel(
            episode_type="STOP_RUN_RECLAIM", instrument="GCQ6", side="LONG",
            level_price=2348.0, verdict="PROMOTED",
            opened_at=TS, resolved_at=TS, duration_seconds=180.0,
            session_bucket="NEW_YORK", instant_regime="TRENDING_LONG",
            confirmed_regime="DRIFT_LONG",
            transitions=[["SWEPT", TS.isoformat()], ["RECLAIMED", TS.isoformat()]],
            priors={"reclaim_window_minutes": 5},
        ),
        "outlook_runs": OutlookRunModel(
            id=7, instrument="GC", contract="GCZ6",
            generated_at=TS, as_of=TS, frame="30m", close_at=TS,
            trigger="scheduled", status="answered",
            permission="LONG", confidence="MEDIUM",
            answer={"permission": "LONG"}, facts={"head": "h", "facts": []},
            model="deepseek-v4.1-flash", attempts=["x"], error="e",
        ),
    }


def test_every_contract_history_domain_is_registered() -> None:
    assert set(CONTRACT["history"]) == set(DOMAINS)


@pytest.mark.parametrize("domain", sorted(CONTRACT["history"]))
def test_every_history_normalizer_emits_contract_fields(domain: str) -> None:
    instances = _history_model_instances()
    assert domain in instances, f"no fixture for history domain {domain}"
    normalize = DOMAINS[domain].normalize
    out = normalize(instances[domain])
    required = set(CONTRACT["history"][domain])
    missing = required - set(out.keys())
    assert not missing, f"{domain} normalizer missing {missing}"


def test_absorption_normalizer_carries_the_episode_close() -> None:
    # The key-presence test above cannot see WHICH end of the episode the hydrate path
    # carries, and the chart anchors its square on this column (D456).
    out = DOMAINS["absorption"].normalize(_history_model_instances()["absorption"])

    assert out["last_trade_time"] == "2026-06-20T11:58:20+00:00"
    assert out["timestamp"] == "2026-06-20T12:00:00+00:00"
