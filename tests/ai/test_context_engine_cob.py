"""COB blocks + tier-ranked targets in build_context (Phase A integration).

ContextEngine.build_context pulls live COB blocks from the heatmap and tags the
liquidity targets with tier preference metadata when a mid price is available.
When the order book is empty (mid is None), cob_blocks degrades to [] and the
ranked list falls back to the unranked targets untouched.
"""

from __future__ import annotations

import pytest

from booksmart.ai.context_engine import ContextEngine
from booksmart.indicators.liquidity.config import HeatmapConfig


class FakeHeatmap:
    """Minimal heatmap stub: async summary + sync cob context + real config."""

    def __init__(
        self,
        targets: list[dict],
        cob: dict,
        removed_levels: list[dict] | None = None,
        dynamics: dict | None = None,
    ) -> None:
        self._targets = targets
        self._cob = cob
        self._removed_levels = removed_levels or []
        self._dynamics = dynamics or {}
        self.config = HeatmapConfig()

    async def get_heatmap_summary(self, instrument: str) -> dict:
        return {
            "key_levels": [],
            "targets": self._targets,
            "dynamics": self._dynamics,
            "regime": {},
            "recent_removed_levels": self._removed_levels,
        }

    def get_cob_context(self) -> dict:
        return self._cob


def _target() -> dict:
    return {
        "above_price": True,
        "price_zone": 3360.0,
        "zone_width_ticks": 20,
        "level_type": "resting",
        "sources": ["resting", "hvn"],
        "block_flag": True,
        "resting_volume": 400,
        "largest_resting_level": 85,
        "largest_resting_age_s": 200.0,
        "distance_ticks": 50,
        "distance_category": "medium",
        "trend": "stable",
    }


@pytest.mark.asyncio
async def test_build_context_adds_cob_blocks_and_ranked_targets():
    cob = {
        "mid": 3330.0,
        "blocks": [{"price": 3360.0, "side": "ASK", "size": 90, "age_s": 200.0}],
    }
    engine = ContextEngine(liquidity_heatmap=FakeHeatmap([_target()], cob))
    ctx = await engine.build_context("GCM6")

    assert ctx["cob_blocks"] == cob["blocks"]
    ranked = ctx["heatmap_targets_ranked"]
    assert len(ranked) == 1
    row = ranked[0]
    assert row["tier"] == "A"
    assert row["qualifies_t1"] is True
    assert row["placement_price"] is not None
    # originals are not mutated — the ranked copy carries the new keys
    assert "tier" not in ctx["heatmap_targets"][0]


@pytest.mark.asyncio
async def test_build_context_admits_far_stacks_into_the_ranked_grid():
    """LIQ.3 end to end. A MAGNET_TARGET names a target at its own price and until
    now reached no target list, because targets come off the clustering path. The
    dynamics summary is already on the context, so this is a wire between two keys
    the engine assembles rather than a new computation."""
    cob = {"mid": 3330.0, "blocks": []}
    dynamics = {
        "active_stacking": [
            {"price": 3400.0, "marker_state": "MAGNET_TARGET", "distance_ticks": 700},
            {"price": 3332.0, "marker_state": "DEFENDED_LEVEL", "distance_ticks": 20},
        ],
        "active_pulling": [],
    }
    engine = ContextEngine(
        liquidity_heatmap=FakeHeatmap([_target()], cob, dynamics=dynamics)
    )
    ctx = await engine.build_context("GCM6")

    ranked = ctx["heatmap_targets_ranked"]
    prices = [r["price_zone"] for r in ranked]
    assert 3400.0 in prices
    # The near DEFENDED_LEVEL is a level being defended where price is, not a
    # target elsewhere, so it must not arrive on the grid.
    assert 3332.0 not in prices

    admitted = next(r for r in ranked if r["price_zone"] == 3400.0)
    assert admitted["sources"] == ["far_stack"]
    assert admitted["tier"] == "C"
    assert admitted["placement_price"] is None
    # The clustering-path row is untouched by the admission.
    assert "far_stack" not in (ctx["heatmap_targets"][0].get("sources") or [])


@pytest.mark.asyncio
async def test_build_context_no_mid_falls_back_to_unranked():
    engine = ContextEngine(
        liquidity_heatmap=FakeHeatmap([_target()], {"mid": None, "blocks": []})
    )
    ctx = await engine.build_context("GCM6")

    assert ctx["cob_blocks"] == []
    # No mid -> ranked list is the unranked list (no tier keys added)
    assert ctx["heatmap_targets_ranked"] == ctx["heatmap_targets"]
    assert "tier" not in ctx["heatmap_targets_ranked"][0]


@pytest.mark.asyncio
async def test_build_context_lifts_recent_removed_levels():
    removed = [
        {"price": 3349.0, "role": "support", "swept": True, "age_s": 240.0}
    ]
    engine = ContextEngine(
        liquidity_heatmap=FakeHeatmap(
            [_target()], {"mid": None, "blocks": []}, removed
        )
    )
    ctx = await engine.build_context("GCM6")

    assert ctx["heatmap_removed_levels"] == removed


@pytest.mark.asyncio
async def test_build_context_no_heatmap_sets_empty_cob_blocks():
    engine = ContextEngine()
    ctx = await engine.build_context("GCM6")

    assert ctx["cob_blocks"] == []
    assert "heatmap_targets_ranked" not in ctx


# --- Level-reaction monitor plumbing (Phase C) -----------------------------


class FakeMonitor:
    """Stub level-reaction monitor: canned state + phantom price set."""

    def __init__(self, state: dict, phantom: set[float]) -> None:
        self._state = state
        self._phantom = phantom
        self.get_state_calls: list[str] = []

    def get_state(self, instrument: str) -> dict:
        self.get_state_calls.append(instrument)
        return self._state

    def phantom_prices(self) -> set[float]:
        return set(self._phantom)


@pytest.mark.asyncio
async def test_build_context_adds_level_reaction_state():
    state = {
        "tracked": [{"price": 3360.0, "role": "resistance", "tier": "A",
                     "state": "APPROACH", "scenario": None, "confidence": 0.0,
                     "block_size": 90, "block_age_s": 200.0, "distance_ticks": 5,
                     "test_count": 0, "evidence": {}}],
        "phantom_prices": [],
        "last_confirmation": None,
    }
    monitor = FakeMonitor(state, set())
    engine = ContextEngine(
        liquidity_heatmap=FakeHeatmap([_target()], {"mid": 3330.0, "blocks": []}),
        level_reaction_monitor=monitor,
    )
    ctx = await engine.build_context("GCM6")

    assert ctx["level_reaction"] == state
    assert monitor.get_state_calls == ["GCM6"]


@pytest.mark.asyncio
async def test_phantom_prices_demote_tier_in_ranking():
    # The target price_zone is flagged phantom -> classify_target_tier demotes
    # the block-backed level from A to B (spec 1.3.3 / S6). This proves
    # monitor.phantom_prices() is plumbed into the rank_targets call.
    cob = {"mid": 3330.0, "blocks": []}
    monitor = FakeMonitor({"tracked": [], "phantom_prices": [3360.0],
                           "last_confirmation": None}, {3360.0})
    engine = ContextEngine(
        liquidity_heatmap=FakeHeatmap([_target()], cob),
        level_reaction_monitor=monitor,
    )
    ctx = await engine.build_context("GCM6")

    assert ctx["heatmap_targets_ranked"][0]["tier"] == "B"


@pytest.mark.asyncio
async def test_no_monitor_omits_level_reaction_key():
    engine = ContextEngine(
        liquidity_heatmap=FakeHeatmap([_target()], {"mid": 3330.0, "blocks": []})
    )
    ctx = await engine.build_context("GCM6")

    assert "level_reaction" not in ctx
