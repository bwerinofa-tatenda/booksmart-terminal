from datetime import datetime, timezone

import pytest

from booksmart.ai.context_engine import ContextEngine


_BASE_TS = datetime(2026, 5, 15, 8, 0, tzinfo=timezone.utc)

_FAKE_ABSORPTION = [
    {
        "instrument": "GCM6",
        "timestamp": _BASE_TS.isoformat(),
        "price_level": 3350.0,
        "volume": 120,
        "side": "BUY",
        "detection_method": "VOLUME_DELTA",
    }
]

_FAKE_SWEEPS = [
    {
        "instrument": "GCM6",
        "timestamp": _BASE_TS.isoformat(),
        "price_level": 3348.0,
        "volume": 200,
        "side": "SELL",
        "time_window_ms": 30000,
        "aggressor_trades": 15,
        "detection_method": "IMPACT",
        "price_impact": 3.5,
        "volume_delta_ratio": 0.82,
    },
    {
        "instrument": "GCM6",
        "timestamp": _BASE_TS.isoformat(),
        "price_level": 3352.0,
        "volume": 150,
        "side": "BUY",
        "time_window_ms": 30000,
        "aggressor_trades": 10,
        "detection_method": "RATIO",
        "price_impact": None,
        "volume_delta_ratio": 0.75,
    },
]


class FakeAbsorptionDetector:
    async def get_recent(self, instrument, minutes=30, now=None):
        return _FAKE_ABSORPTION

    async def get_recent_sweeps(self, instrument, minutes=30, now=None):
        return _FAKE_SWEEPS


class FakeHeatmap:
    def __init__(self, key_levels):
        self._key_levels = key_levels

    async def get_heatmap_summary(self, instrument):
        return {"key_levels": self._key_levels}


@pytest.mark.asyncio
async def test_build_context_includes_absorption_sweeps():
    engine = ContextEngine(absorption_detector=FakeAbsorptionDetector())
    ctx = await engine.build_context("GCM6")

    assert "absorption_sweeps" in ctx
    assert len(ctx["absorption_sweeps"]) == 2
    assert ctx["absorption_sweeps"][0]["detection_method"] == "IMPACT"
    assert ctx["absorption_sweeps"][1]["detection_method"] == "RATIO"


@pytest.mark.asyncio
async def test_freshness_meta_includes_sweeps():
    engine = ContextEngine(absorption_detector=FakeAbsorptionDetector())
    ctx = await engine.build_context("GCM6")

    meta = ctx["_freshness_meta"]
    assert "absorption_sweeps" in meta
    assert meta["absorption_sweeps"]["freshness"] == "live"


@pytest.mark.asyncio
async def test_session_snapshot_includes_sweep_counts():
    engine = ContextEngine(absorption_detector=FakeAbsorptionDetector())
    snapshot = await engine.capture_session_snapshot("GCM6")

    assert snapshot["sweep_count"] == 2
    assert snapshot["sweep_impact_count"] == 1
    assert snapshot["sweep_ratio_count"] == 1


@pytest.mark.asyncio
async def test_session_snapshot_key_levels_include_nearest_bracket():
    key_levels = [
        {
            "price_zone": 3365.0,
            "role": "resistance",
            "above_price": True,
            "distance_ticks": 30,
            "score": 100.0,
        },
        {
            "price_zone": 3370.0,
            "role": "resistance",
            "above_price": True,
            "distance_ticks": 40,
            "score": 90.0,
        },
        {
            "price_zone": 3375.0,
            "role": "resistance",
            "above_price": True,
            "distance_ticks": 50,
            "score": 80.0,
        },
        {
            "price_zone": 3352.0,
            "role": "resistance",
            "above_price": True,
            "distance_ticks": 5,
            "score": 20.0,
        },
        {
            "price_zone": 3348.0,
            "role": "support",
            "above_price": False,
            "distance_ticks": 4,
            "score": 10.0,
        },
        {
            "price_zone": 3340.0,
            "role": "support",
            "above_price": False,
            "distance_ticks": 25,
            "score": 120.0,
        },
    ]
    engine = ContextEngine(liquidity_heatmap=FakeHeatmap(key_levels))
    snapshot = await engine.capture_session_snapshot("GCM6")

    assert snapshot["key_levels"] == [
        {"price": 3352.0, "role": "resistance"},
        {"price": 3348.0, "role": "support"},
        {"price": 3340.0, "role": "support"},
    ]


@pytest.mark.asyncio
async def test_session_snapshot_includes_nearest_confluence_hilo_no_hilo_field():
    # A confluence hi/lo nearest the mid is still selected by the existing
    # nearest-bracket logic (no hi/lo-specific path); the terse snapshot stays
    # confirm-only: just price+role, no source-tag or horizon leakage into [:3].
    key_levels = [
        {
            "price_zone": 3352.0,
            "role": "resistance",
            "above_price": True,
            "distance_ticks": 5,
            "score": 20.0,
            "level_type": "confluence",
            "sources": ["resting", "dhi:0610"],
        },
        {
            "price_zone": 3365.0,
            "role": "resistance",
            "above_price": True,
            "distance_ticks": 30,
            "score": 100.0,
            "level_type": "structure",
            "sources": ["mhi:Jun"],
        },
        {
            "price_zone": 3348.0,
            "role": "support",
            "above_price": False,
            "distance_ticks": 4,
            "score": 10.0,
            "level_type": "resting",
            "sources": ["resting"],
        },
    ]
    engine = ContextEngine(liquidity_heatmap=FakeHeatmap(key_levels))
    snapshot = await engine.capture_session_snapshot("GCM6")

    # Nearest resistance (the confluence hi/lo at 3352) is in the bracket.
    assert {"price": 3352.0, "role": "resistance"} in snapshot["key_levels"]
    # Confirm-only: entries carry price+role only (no sources / horizon).
    for entry in snapshot["key_levels"]:
        assert set(entry.keys()) == {"price", "role"}


class EmptyAbsorptionDetector:
    async def get_recent(self, instrument, minutes=30, now=None):
        return []

    async def get_recent_sweeps(self, instrument, minutes=30, now=None):
        return []


@pytest.mark.asyncio
async def test_empty_sweeps_omitted_from_freshness_and_snapshot():
    engine = ContextEngine(absorption_detector=EmptyAbsorptionDetector())
    ctx = await engine.build_context("GCM6")

    assert ctx.get("absorption_sweeps") == []
    assert "absorption_sweeps" not in ctx["_freshness_meta"]

    snapshot = await engine.capture_session_snapshot("GCM6")
    assert "sweep_count" not in snapshot
