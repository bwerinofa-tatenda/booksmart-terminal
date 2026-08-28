"""``options_0dte`` context block (Phase E / D12).

WHAT this pins: ``ContextEngine.build_context`` lifts the already-computed 0dte
expiry bucket out of the hedging-pressure output into a flat ``options_0dte``
view (spot/walls/zero-gamma/total-GEX + hedging score/direction/regime +
timestamp), reusing the bucket verbatim. When there is no 0DTE expiration today
the ``0dte`` bucket key is absent, so ``options_0dte`` is omitted entirely.

WHY: the locked options emphasis leans dimension 4 toward same-day dealer
positioning; the prompt renders a 0DTE sub-block from this context field. No new
options computation happens here — the bucket is the same output that feeds the
dedicated 0DTE Telegram broadcast.
"""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from booksmart.ai.context_engine import ContextEngine


class FakeOptionsEngine:
    def __init__(self, snapshot: dict, hedging: dict) -> None:
        self._snapshot = snapshot
        self._hedging = hedging

    async def get_latest_snapshot(self) -> dict:
        return self._snapshot

    async def get_latest_hedging_pressure(self) -> dict:
        return self._hedging


def _hedging_with_0dte() -> dict:
    ts = datetime.now(timezone.utc).isoformat()
    bucket_snapshot = {
        "timestamp": ts,
        "spot_price": 3348.0,
        "total_gex": -1_200_000,
        "call_wall_strike": 3360.0,
        "put_wall_strike": 3320.0,
        "zero_gamma": 3345.0,
    }
    bucket_hedging = {
        "score": -0.42,
        "direction": "BEARISH",
        "regime": "MOMENTUM",
    }
    return {
        "score": 0.1,
        "direction": "NEUTRAL",
        "regime": "MEAN_REVERSION",
        "buckets": {
            "0dte": {
                "snapshot": bucket_snapshot,
                "hedging": bucket_hedging,
                "quote_count": 42,
            },
            "all": {"snapshot": {}, "hedging": {}, "quote_count": 100},
        },
    }


@pytest.mark.asyncio
async def test_options_0dte_built_from_bucket():
    snapshot = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "spot_price": 3348.0,
        "total_gex": 1.0,
        "gross_gex": 1.0,
    }
    engine = ContextEngine(
        options_engine=FakeOptionsEngine(snapshot, _hedging_with_0dte())
    )
    ctx = await engine.build_context("GCM6")

    o = ctx["options_0dte"]
    assert o["spot_price"] == 3348.0
    assert o["call_wall_strike"] == 3360.0
    assert o["put_wall_strike"] == 3320.0
    assert o["zero_gamma"] == 3345.0
    assert o["total_gex"] == -1_200_000
    assert o["hedging_score"] == -0.42
    assert o["hedging_direction"] == "BEARISH"
    assert o["regime"] == "MOMENTUM"
    assert o["timestamp"] is not None


@pytest.mark.asyncio
async def test_options_0dte_carries_the_zero_gamma_status():
    # The flat view is an EXPLICIT key list, so anything not named there is
    # dropped and the prompt cannot tell a one-sided book from an unknown.
    hedging = _hedging_with_0dte()
    bucket_snapshot = hedging["buckets"]["0dte"]["snapshot"]
    bucket_snapshot["zero_gamma"] = None
    bucket_snapshot["zero_gamma_status"] = "one_sided"
    snapshot = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "spot_price": 3348.0,
        "total_gex": 1.0,
        "gross_gex": 1.0,
    }
    engine = ContextEngine(options_engine=FakeOptionsEngine(snapshot, hedging))
    ctx = await engine.build_context("GCM6")

    assert ctx["options_0dte"]["zero_gamma"] is None
    assert ctx["options_0dte"]["zero_gamma_status"] == "one_sided"


@pytest.mark.asyncio
async def test_options_0dte_omitted_when_no_0dte_bucket():
    snapshot = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "spot_price": 3348.0,
        "total_gex": 1.0,
        "gross_gex": 1.0,
    }
    # Hedging output with no 0dte bucket (no 0DTE expiration today).
    hedging = {
        "score": 0.1,
        "direction": "NEUTRAL",
        "regime": "MEAN_REVERSION",
        "buckets": {"all": {"snapshot": {}, "hedging": {}, "quote_count": 100}},
    }
    engine = ContextEngine(options_engine=FakeOptionsEngine(snapshot, hedging))
    ctx = await engine.build_context("GCM6")
    assert "options_0dte" not in ctx


@pytest.mark.asyncio
async def test_options_0dte_omitted_when_no_buckets_key():
    snapshot = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "spot_price": 3348.0,
        "total_gex": 1.0,
        "gross_gex": 1.0,
    }
    hedging = {"score": 0.1, "direction": "NEUTRAL", "regime": "MEAN_REVERSION"}
    engine = ContextEngine(options_engine=FakeOptionsEngine(snapshot, hedging))
    ctx = await engine.build_context("GCM6")
    assert "options_0dte" not in ctx
