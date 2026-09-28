"""New broadcast-event serializer tests (frontend v2 plan §4.3 + D27 size caps)."""

from __future__ import annotations

import json
from datetime import datetime, timezone

from _events import (
    EPISODE_OPENED_AT,
    TS,
    make_episode,
    make_killzone_update,
    make_large_trade,
    make_large_trade_ft,
    make_level_reaction,
)

from booksmart.core.types import BBO, Side, TradeEvent
from booksmart.episodes.events import EpisodeVerdict
from booksmart.feeds.rithmic.order_book import OrderBook
from booksmart.indicators.liquidity.cob import (
    CobBlock,
    CobConfig,
    CobRow,
    CobSnapshot,
    build_cob_snapshot,
)
from booksmart.indicators.volume_profile.tracker import VolumeProfileTracker
from booksmart.websocket import serializers as S

SIZE_CAP = 256 * 1024


def _contract_fields(event_type: str) -> set[str]:
    with open("frontend/contract/ws_contract.json", encoding="utf-8") as handle:
        return set(json.load(handle)["events"][event_type])


def _encoded_size(payload: dict) -> int:
    return len(json.dumps(payload).encode("utf-8"))


# ── LARGE_TRADE / LARGE_TRADE_FT (3rd subscription to bus events) ────────────


def test_large_trade_fields_and_values() -> None:
    out = S.serialize(make_large_trade())
    assert out["eventType"] == "LARGE_TRADE"
    assert _contract_fields("LARGE_TRADE") <= set(out.keys())
    assert out["price"] == 2352.25
    assert out["volume"] == 48
    assert out["side"] == "SELL"
    assert out["threshold"] == 20
    assert out["trade_id"] == "lt-1"


def test_large_trade_ft_fields_and_values() -> None:
    out = S.serialize(make_large_trade_ft())
    assert out["eventType"] == "LARGE_TRADE_FT"
    assert _contract_fields("LARGE_TRADE_FT") <= set(out.keys())
    assert out["stage"] == "1m"
    assert out["volume_total"] == 140
    assert out["contributing_trades"] == 8
    assert out["originating_trade_id"] == "lt-1"



def test_level_reaction_fields_and_naked_flag() -> None:
    out = S.serialize(make_level_reaction(naked=False, scenario="S1_CONFIRMED"))
    assert out["eventType"] == "LEVEL_REACTION"
    assert _contract_fields("LEVEL_REACTION") <= set(out.keys())
    assert out["level_price"] == 2348.0
    assert out["kind"] == "support"
    assert out["state"] == "S1_CONFIRMED"
    assert out["prev_state"] == "TEST"
    assert out["outcome"] == "S1_CONFIRMED"
    assert out["naked"] is False


def test_level_reaction_naked_path_and_null_outcome() -> None:
    out = S.serialize(make_level_reaction(naked=True, scenario=None))
    assert out["naked"] is True
    # Non-terminal transition → outcome (scenario) is null, never coerced.
    assert out["outcome"] is None


# ── VOLUME_PROFILE ───────────────────────────────────────────────────────────


def _vp_state(n_hvns: int = 9) -> dict:
    return {
        "instrument": "GCQ6",
        "poc": 2350.0,
        "poc_volume": 12000,
        "poc_delta": 400,
        "value_area_high": 2360.0,
        "value_area_low": 2340.0,
        "value_area_pct": 0.7,
        "session_high": 2375.0,
        "session_low": 2325.0,
        "high_volume_nodes": [
            {"price": 2340.0 + i, "volume": 5000 - i, "delta": 10 - i} for i in range(n_hvns)
        ],
        "prior_day": {
            "date": "2026-06-19",
            "poc": 2345.0,
            "value_area_high": 2355.0,
            "value_area_low": 2335.0,
        },
    }


def test_volume_profile_fields_and_mapping() -> None:
    out = S.serialize_volume_profile_state(_vp_state(), timestamp=TS)
    assert out["eventType"] == "VOLUME_PROFILE"
    assert _contract_fields("VOLUME_PROFILE") <= set(out.keys())
    assert out["poc"] == 2350.0
    assert out["vah"] == 2360.0
    assert out["val"] == 2340.0
    assert out["prior_day"]["vah"] == 2355.0
    assert out["hvns"][0] == {"price": 2340.0, "volume": 5000, "delta": 10}


def test_volume_profile_prior_day_null_when_absent() -> None:
    state = _vp_state()
    state["prior_day"] = None
    out = S.serialize_volume_profile_state(state, timestamp=TS)
    assert out["prior_day"] is None


def test_volume_profile_size_cap() -> None:
    out = S.serialize_volume_profile_state(_vp_state(n_hvns=64), timestamp=TS)
    assert _encoded_size(out) < SIZE_CAP


def test_volume_profile_carries_price_buckets_from_a_real_tracker() -> None:
    """VP/DP sprint V1: the live frame ships the per-bin distribution.

    Driven through a real VolumeProfileTracker rather than a hand-built state
    dict, because the guard this test exists for spans both files: a tracker
    that emitted {price, volume} only would leave the serializer passing a
    dict through unchanged and nothing here would notice.
    """
    tracker = VolumeProfileTracker(bin_size=2.5)
    for price, volume, side in (
        (2500.0, 5, Side.BUY),
        (2502.5, 30, Side.SELL),
        (2505.0, 12, Side.BUY),
    ):
        tracker.on_trade(
            TradeEvent(
                instrument="GCQ6",
                exchange_timestamp=TS,
                price=price,
                volume=volume,
                side=side,
            )
        )

    out = S.serialize_volume_profile_state(tracker.get_state("GCQ6"), timestamp=TS)

    assert out["price_buckets"] == [
        {"price": 2500.0, "volume": 5, "buy_volume": 5, "sell_volume": 0},
        {"price": 2502.5, "volume": 30, "buy_volume": 0, "sell_volume": 30},
        {"price": 2505.0, "volume": 12, "buy_volume": 12, "sell_volume": 0},
    ]


def test_volume_profile_price_buckets_default_to_empty() -> None:
    """A state dict without the key must not raise. Older callers and the
    tests that build a state by hand both hand one in."""
    out = S.serialize_volume_profile_state(_vp_state(), timestamp=TS)
    assert out["price_buckets"] == []



def _cob_snapshot(n_rows: int = 150, n_blocks: int = 5) -> CobSnapshot:
    return CobSnapshot(
        mid=2350.0,
        rows=[
            CobRow(bin_price=2300.0 + i, bid=1000 + i, ask=900 + i, newest_age_s=1.0)
            for i in range(n_rows)
        ],
        blocks=[
            CobBlock(price=2350.0 + i, side="BID", size=500, age_s=3.0) for i in range(n_blocks)
        ],
    )


def _dynamics() -> dict:
    return {
        "bid_total": 10000,
        "ask_total": 9000,
        "near_bid": 500,
        "near_ask": 400,
        "regime": "RANGE",
        "regime_confidence": 0.7,
    }


def test_cob_snapshot_fields_bins_capped_and_balance() -> None:
    out = S.serialize_cob_snapshot(
        _cob_snapshot(), _dynamics(), instrument="GCQ6", timestamp=TS
    )
    assert out["eventType"] == "COB_SNAPSHOT"
    assert _contract_fields("COB_SNAPSHOT") <= set(out.keys())
    # 150 rows → capped at the 120-bin wire limit.
    assert len(out["bins"]) == 120
    assert out["bins"][0] == {"price": out["bins"][0]["price"], "bid": out["bins"][0]["bid"], "ask": out["bins"][0]["ask"]}
    assert out["balance"]["bid_pct"] == round(10000 / 19000, 4)
    # A dynamics dict predating D490 carries none of the three, and each must
    # reach the wire as null rather than be omitted from the block.
    assert out["regime"] == {
        "state": "RANGE",
        "confidence": 0.7,
        "shift_ticks": None,
        "shift_basis": None,
        "dwell_s": None,
    }


def test_cob_snapshot_regime_carries_the_shift_and_the_dwell() -> None:
    """D490. The chip reads LABEL +X.Xt - Nm, and none of the three can be
    derived on the client from the state and the confidence alone.

    The dwell ships as a duration rather than as D490's absolute epoch. That
    epoch was justified by the client animating between broadcasts, and the
    chip has no ticker, so it never animated; what it did instead was subtract
    an exchange stamp from the browser wall clock (D499 council F4).
    """
    dyn = _dynamics() | {
        "regime_shift_ticks": 4.25,
        "regime_shift_basis": "avg",
        "regime_dwell_seconds": 742.5,
    }
    out = S.serialize_cob_snapshot(
        _cob_snapshot(), dyn, instrument="GCQ6", timestamp=TS
    )
    assert out["regime"] == {
        "state": "RANGE",
        "confidence": 0.7,
        "shift_ticks": 4.25,
        "shift_basis": "avg",
        "dwell_s": 742.5,
    }


def test_cob_snapshot_dwell_never_carries_the_retired_epoch() -> None:
    """D501 F2 dropped ``regime_since`` from the summary, so this arm is about
    the serializer rather than the producer: an epoch reaching ``dwell_s`` is
    silent, because 1756000000 seconds formats on the chip as a plausible
    ``20324d`` rather than as anything obviously wrong. The dict is built here
    with the retired key present precisely because no producer sends it now.
    """
    dyn = _dynamics() | {"regime_since": 1756000000.0, "regime_dwell_seconds": None}
    out = S.serialize_cob_snapshot(
        _cob_snapshot(), dyn, instrument="GCQ6", timestamp=TS
    )
    assert out["regime"]["dwell_s"] is None
    assert "since" not in out["regime"]


def test_cob_snapshot_null_balance_on_empty_book() -> None:
    dyn = {"bid_total": 0, "ask_total": 0, "near_bid": 0, "near_ask": 0, "regime": None, "regime_confidence": None}
    out = S.serialize_cob_snapshot(_cob_snapshot(), dyn, instrument="GCQ6", timestamp=TS)
    assert out["balance"]["bid_pct"] is None
    assert out["balance"]["near_bid_pct"] is None


def test_cob_snapshot_publishes_the_floor_its_blocks_were_filtered_by() -> None:
    """#144 — the COB gear's MIN BLOCK SIZE filters a size the backend has ALREADY
    floored (``cob.py:108`` drops every level below ``block_min_size``), so any gear
    value under that floor excludes nothing and reads as a broken filter. The floor
    differs 100x by product (GC 20 / ES 2000 / NQ 50) and is live config, so the client's
    only honest source is the wire — a frontend copy would go stale on the next retune.

    Resolved through the production path — ``CobConfig`` → ``build_cob_snapshot`` →
    serializer — because what must reach the client is the gate that was actually
    applied, not a plausible number the payload happens to carry. 50 is chosen precisely
    because it is NOT ``CobConfig()``'s default 20: emitting the default, or any constant,
    passes a snapshot built at the default and fails here.

    The surviving sizes are hand-derived from the levels below rather than read back off
    the config: 80 and 50 clear a floor of 50 and 30 and 12 do not, with 50 included
    because the gate is ``>=``. That pins the wire number to BE the gate rather than
    merely be present.
    """
    book = OrderBook()
    book.update_bbo(BBO(bid=4495.0, bid_size=1, ask=4497.0, ask_size=1, timestamp=TS))
    book.replace_mbp_levels(
        [(4495.0, 80), (4494.0, 30)],
        [(4497.0, 50), (4498.0, 12)],
        update_type=7,
    )
    snapshot = build_cob_snapshot(book, CobConfig(block_min_size=50))
    assert snapshot is not None

    out = S.serialize_cob_snapshot(snapshot, _dynamics(), instrument="ESU6", timestamp=TS)
    assert out["block_min_size"] == 50
    assert sorted(block["size"] for block in out["blocks"]) == [50, 80]


def test_cob_snapshot_carries_the_signal_floor() -> None:
    book = OrderBook()
    book.update_bbo(BBO(bid=4495.0, bid_size=1, ask=4497.0, ask_size=1, timestamp=TS))
    book.replace_mbp_levels([(4495.0, 80)], [(4497.0, 50)], update_type=7)
    snapshot = build_cob_snapshot(book, CobConfig(block_min_size=1))
    assert snapshot is not None
    snapshot.signal_block_min_size = 300

    out = S.serialize_cob_snapshot(snapshot, _dynamics(), instrument="ESU6", timestamp=TS)
    assert out["signal_block_min_size"] == 300


def test_cob_snapshot_size_cap() -> None:
    out = S.serialize_cob_snapshot(
        _cob_snapshot(), _dynamics(), instrument="GCQ6", timestamp=TS
    )
    assert _encoded_size(out) < SIZE_CAP



def test_regime_update_nine_rungs_nulls_preserved() -> None:
    state = {
        "instrument": "GCQ6",
        "timeframes": {
            "5m": {
                "price_regime": "DRIFT_UP",
                "vol_regime": "QUIET",
                "returns_points": 1.0,
                "range_points": 2.0,
            },
            # 30m present but axes null (window unfilled / off-ladder).
            "30m": {
                "price_regime": None,
                "vol_regime": None,
                "returns_points": None,
                "range_points": None,
            },
        },
    }
    out = S.serialize_regime_update(state, timestamp=TS)
    assert out["eventType"] == "REGIME_UPDATE"
    assert _contract_fields("REGIME_UPDATE") <= set(out.keys())
    # All 9 fixed rungs present.
    assert list(out["timeframes"].keys()) == ["5m", "10m", "15m", "30m", "1h", "4h", "8h", "12h", "24h"]
    assert out["timeframes"]["5m"]["price_regime"] == "DRIFT_UP"
    # Missing rung → all-null row, never coerced.
    assert out["timeframes"]["1h"] == {
        "price_regime": None,
        "vol_regime": None,
        "returns_points": None,
        "range_points": None,
    }
    assert out["timeframes"]["30m"]["price_regime"] is None


def test_regime_update_anchors_key_is_always_present() -> None:
    # A caller with no detector still emits the key, empty. Omitting it would let
    # a consumer read "no detector" and "detector with nothing confirmed" as the
    # same state — and the frontend distinguishes them (empty = fall back to the
    # published history; non-empty = the detector is authoritative).
    out = S.serialize_regime_update({"instrument": "GCQ6", "timeframes": {}}, timestamp=TS)
    assert out["anchors"] == []


def test_regime_update_carries_the_anchors_verbatim() -> None:
    anchors = [
        {
            "axis": "PRICE",
            "window": "15m",
            "confirmed_label": "DRIFT_UP",
            "label_started": "2026-06-20T11:12:00+00:00",
        },
        # A seeded label: the start is unknown and stays null, never backfilled
        # with the frame's own timestamp.
        {
            "axis": "VOL",
            "window": "1h",
            "confirmed_label": "QUIET",
            "label_started": None,
        },
    ]
    out = S.serialize_regime_update(
        {"instrument": "GCQ6", "timeframes": {}}, timestamp=TS, anchors=anchors
    )
    assert out["anchors"] == anchors
    assert out["anchors"][1]["label_started"] is None
    # Copied, not aliased — a later mutation of the detector's list must not
    # reach a payload already handed to the broadcaster.
    anchors.append({"axis": "PRICE", "window": "1h"})
    assert len(out["anchors"]) == 2


# ── OPTIONS_LADDER ───────────────────────────────────────────────────────────


def _ladder_bucket(zero_gamma) -> dict:
    return {
        "snapshot": {
            "total_gex": 1.0e9,
            "gross_gex": 2.0e9,
            "call_wall_strike": 2400.0,
            "call_wall_gex": 5.0e8,
            "put_wall_strike": 2300.0,
            "put_wall_gex": 4.0e8,
            "zero_gamma": zero_gamma,
            "pc_ratio": 1.1,
            "gex_ladder": {
                "above": [{"strike": 2400.0 + i, "net_gex": 1.0e8} for i in range(12)],
                "below": [{"strike": 2300.0 - i, "net_gex": -1.0e8} for i in range(12)],
            },
        },
        "hedging": {
            "score": 0.5,
            "direction": "BULLISH",
            "regime": "MOMENTUM",
            "regime_intensity": 0.3,
            "wall_gravity": 0.1,
            "zero_gamma_score": 0.2,
            "pc_trend_score": 0.05,
            "oi_shift_score": 0.4,
            "call_wall_strike": 2400.0,
            "put_wall_strike": 2300.0,
            "oi_coverage": 0.8,
            "gex_basis": "oi",
            "narrative": "text",
        },
    }


def _ladder_hedging(bucket_names) -> dict:
    return {"buckets": {name: _ladder_bucket(2345.0 if name in ("all", "0dte") else None) for name in bucket_names}}


def _ladder_snapshot() -> dict:
    return {"spot_price": 2350.0, "oi_coverage": 0.8, "gex_basis": "oi"}


def test_options_ladder_fields_and_bucket_shape() -> None:
    out = S.serialize_options_ladder(
        hedging=_ladder_hedging(["all", "0dte", "1dte", "weekly", "monthly"]),
        snapshot=_ladder_snapshot(),
        symbol="GC",
        timestamp=TS,
    )
    assert out["eventType"] == "OPTIONS_LADDER"
    assert _contract_fields("OPTIONS_LADDER") <= set(out.keys())
    assert out["spot"] == 2350.0
    assert out["basis"] is None  # not surfaced by the engine (degradation contract)
    all_bucket = out["buckets"]["all"]
    assert all_bucket["net_gex"] == 1.0e9
    assert all_bucket["call_wall"] == {"strike": 2400.0, "gex": 5.0e8}
    assert len(all_bucket["ladder"]) == 24  # 12/side


def test_options_ladder_zero_gamma_only_all_and_0dte() -> None:
    out = S.serialize_options_ladder(
        hedging=_ladder_hedging(["all", "0dte", "1dte", "weekly", "monthly"]),
        snapshot=_ladder_snapshot(),
        symbol="GC",
        timestamp=TS,
    )
    assert out["buckets"]["all"]["zero_gamma"] == 2345.0
    assert out["buckets"]["0dte"]["zero_gamma"] == 2345.0
    # null elsewhere is correct, not a bug.
    assert out["buckets"]["1dte"]["zero_gamma"] is None
    assert out["buckets"]["monthly"]["zero_gamma"] is None


def test_options_ladder_omitted_buckets_stay_absent() -> None:
    # Engine omits empty buckets → serializer keeps them absent.
    out = S.serialize_options_ladder(
        hedging=_ladder_hedging(["all"]),
        snapshot=_ladder_snapshot(),
        symbol="GC",
        timestamp=TS,
    )
    assert set(out["buckets"].keys()) == {"all"}


def test_options_ladder_components_are_opaque_passthrough() -> None:
    out = S.serialize_options_ladder(
        hedging=_ladder_hedging(["all"]),
        snapshot=_ladder_snapshot(),
        symbol="GC",
        timestamp=TS,
    )
    components = out["buckets"]["all"]["hedging"]["components"]
    # The revived oi_shift_score flows through without a serializer change.
    assert components["oi_shift_score"] == 0.4
    assert set(components.keys()) == {
        "wall_gravity",
        "zero_gamma_score",
        "pc_trend_score",
        "oi_shift_score",
    }
    # Non-component/scalar keys are NOT in components.
    for excluded in ("score", "direction", "regime", "narrative", "call_wall_strike"):
        assert excluded not in components


def test_options_ladder_null_wall_when_engine_found_none() -> None:
    hedging = _ladder_hedging(["all"])
    hedging["buckets"]["all"]["snapshot"]["call_wall_strike"] = 0.0
    hedging["buckets"]["all"]["snapshot"]["put_wall_strike"] = 0.0
    out = S.serialize_options_ladder(
        hedging=hedging, snapshot=_ladder_snapshot(), symbol="GC", timestamp=TS
    )
    assert out["buckets"]["all"]["call_wall"] is None
    assert out["buckets"]["all"]["put_wall"] is None


def test_options_ladder_size_cap() -> None:
    out = S.serialize_options_ladder(
        hedging=_ladder_hedging(["all", "0dte", "1dte", "weekly", "monthly"]),
        snapshot=_ladder_snapshot(),
        symbol="GC",
        timestamp=TS,
    )
    assert _encoded_size(out) < SIZE_CAP


# ── KILLZONE_UPDATE (P3-0 — current session, {ts, name}) ─────────────────────


def test_killzone_update_fields_and_values() -> None:
    out = S.serialize(make_killzone_update(name="LONDON"))
    assert out["eventType"] == "KILLZONE_UPDATE"
    assert _contract_fields("KILLZONE_UPDATE") <= set(out.keys())
    # Bare session string, verbatim from the scheduler — no window/multiplier/
    # active fields (sessions are continuous 24h, always current).
    assert out["name"] == "LONDON"
    assert out["ts"] == TS.isoformat()


def test_killzone_update_size_cap() -> None:
    out = S.serialize(make_killzone_update())
    assert _encoded_size(out) < SIZE_CAP


def test_killzone_update_carries_the_market_phase() -> None:
    """#112 — the frame is what makes a scheduled break distinguishable from silence.

    The client infers closure from the ABSENCE of these frames, so a halt that
    published nothing would be byte-identical to a dead feed. `phase` is the only
    thing on the wire that separates them, and `resumesAt` is the only reason to say
    anything more than "not now".
    """
    open_out = S.serialize(make_killzone_update())
    assert open_out["phase"] == "open"
    assert open_out["resumesAt"] is None

    resumes = datetime(2026, 6, 20, 20, 30, tzinfo=timezone.utc)
    brk = S.serialize(make_killzone_update(phase="break", resumes_at=resumes))
    assert brk["phase"] == "break"
    assert brk["resumesAt"] == resumes.isoformat()
    # The session name still rides the break frame — the killzone does not pause.
    assert brk["name"] == "NEW_YORK"


# ── DELTA extension (additive; legacy session_cvd byte-identical) ────────────


def test_delta_extension_is_additive_and_legacy_field_unchanged() -> None:
    from _events import make_delta

    out = S.serialize(make_delta())
    # Legacy field byte-identical (old client keeps working); equals killzone.
    assert out["session_cvd"] == 555
    assert out["killzone_cvd"] == 555
    # full_session_cvd is a DISTINCT accumulator — it can differ from killzone.
    assert out["full_session_cvd"] == 1200
    assert out["full_session_cvd"] != out["killzone_cvd"]
    # timeframes still carry the live shape.
    assert out["timeframes"]["5m"]["delta"] == 120


# ── EPISODE (P6 — the pattern-episode tape) ──────────────────────────────────


def test_episode_fields_and_values() -> None:
    out = S.serialize(make_episode())
    assert out["eventType"] == "EPISODE"
    assert _contract_fields("EPISODE") <= set(out.keys())
    assert out["instrument"] == "GCQ6"
    assert out["episode_type"] == "STOP_RUN_RECLAIM"
    assert out["side"] == "LONG"
    assert out["level_price"] == 2348.0
    assert out["session_bucket"] == "NEW_YORK"
    assert out["instant_regime"] == "TRENDING_LONG"
    assert out["confirmed_regime"] == "DRIFT_LONG"
    # Derived on the dataclass, so the wire cannot disagree with the stamps.
    assert out["duration_seconds"] == 180.0


def test_episode_stamp_is_resolved_at_carried_under_the_name_ts() -> None:
    """The field NAME is load-bearing here, not cosmetic.

    protocol.ts coerces ISO to epoch seconds for exactly two top-level names,
    ts and timestamp. The tape then reads the stamp through a finite-number
    guard and SKIPS any row whose stamp came back null, so a frame naming this
    field resolved_at would be dropped one row at a time with no error at
    either end. large_trade_fts already ships triggered_at under ts for the
    same reason.
    """
    out = S.serialize(make_episode())
    assert out["ts"] == TS.isoformat()
    assert "resolved_at" not in out
    assert out["opened_at"] == EPISODE_OPENED_AT.isoformat()


def test_episode_verdict_ships_as_the_bare_value() -> None:
    """EpisodeVerdict is a str-Enum, which stringifies to EpisodeVerdict.PROMOTED
    through some paths and PROMOTED through others. The row writer pins .value
    for exactly this reason and the wire has to make the same choice."""
    for verdict in EpisodeVerdict:
        out = S.serialize(make_episode(verdict=verdict))
        assert out["verdict"] == verdict.value
        assert "EpisodeVerdict" not in out["verdict"]


def test_episode_transitions_are_json_ready_pairs() -> None:
    out = S.serialize(make_episode())
    assert out["transitions"] == [
        ["SWEPT", EPISODE_OPENED_AT.isoformat()],
        ["RECLAIMED", TS.isoformat()],
    ]
    # A datetime left inside the pair raises here rather than at broadcast time.
    json.dumps(out)


def test_episode_priors_are_not_on_the_wire() -> None:
    """A detector-parameter dump the tape has nowhere to put, and the field
    DE-33 records as incomplete. It stays on the row."""
    out = S.serialize(make_episode())
    assert "priors" not in out
