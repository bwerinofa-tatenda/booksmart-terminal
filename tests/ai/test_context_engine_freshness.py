"""Structural freshness for the options dimension (M3 / A4).

WHAT this pins: the options + hedging-pressure freshness is graded on the STRUCTURAL
pipeline horizon (30-min ``PIPELINE_INTERVAL_SEC``), not the 5/10-min tactical clock.
A snapshot 900s old is still "live" with complete coverage; a snapshot 3700s old
(> 2x the horizon) is "stale" with incomplete coverage. The hedging_pressure block
inherits the options grading.

WHY: options structure refreshes every 30 minutes, so the old tactical freshness
labels falsely flagged healthy options data as stale.

The options engine is stubbed with async accessors returning a snapshot dict whose
ISO ``timestamp`` is a fixed age behind ``now`` — the engine computes its own ``now``
during ``build_context``, so age is measured live but the second-scale margins hold.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.ai.context_engine import ContextEngine


class FakeOptionsEngine:
    """Minimal options-engine stub: async snapshot + hedging accessors."""

    def __init__(self, snapshot: dict, hedging: dict) -> None:
        self._snapshot = snapshot
        self._hedging = hedging

    async def get_latest_snapshot(self) -> dict:
        return self._snapshot

    async def get_latest_hedging_pressure(self) -> dict:
        return self._hedging


def _engine_with_age(age_seconds: float) -> ContextEngine:
    snap_time = datetime.now(timezone.utc) - timedelta(seconds=age_seconds)
    snapshot = {
        "timestamp": snap_time.isoformat(),
        "spot_price": 2000.0,
        "total_gex": 1.0,
        "gross_gex": 1.0,
    }
    hedging = {"score": 0.1, "direction": "NEUTRAL", "regime": "MEAN_REVERSION"}
    return ContextEngine(options_engine=FakeOptionsEngine(snapshot, hedging))


@pytest.mark.asyncio
async def test_options_900s_old_is_live_and_complete():
    """900s < 1800s pipeline horizon -> options "live", coverage complete; the
    hedging_pressure block inherits both."""
    ctx = await _engine_with_age(900).build_context("GCM6")
    meta = ctx["_freshness_meta"]

    assert meta["options"]["freshness"] == "live"
    assert meta["options"]["coverage_complete"] is True
    assert meta["hedging_pressure"]["freshness"] == "live"
    assert meta["hedging_pressure"]["coverage_complete"] is True


@pytest.mark.asyncio
async def test_options_3700s_old_is_stale_and_incomplete():
    """3700s > 2x horizon (3600s) -> options "stale", coverage incomplete; the
    hedging_pressure block inherits both."""
    ctx = await _engine_with_age(3700).build_context("GCM6")
    meta = ctx["_freshness_meta"]

    assert meta["options"]["freshness"] == "stale"
    assert meta["options"]["coverage_complete"] is False
    assert meta["hedging_pressure"]["freshness"] == "stale"
    assert meta["hedging_pressure"]["coverage_complete"] is False
