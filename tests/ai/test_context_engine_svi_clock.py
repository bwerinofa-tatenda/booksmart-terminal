"""SVI volume-clock staleness threshold (bug register M1, svi warmup arm 2).

WHAT this pins: ``_compute_freshness_meta`` grades the SVI suite stale when a
volume bucket takes longer than **1800s**, not 600s.

WHY it matters: the threshold is not cosmetic. ``runtime.py`` gates the whole
SVI specialist on it (``_svi_warmup_incomplete`` returns True for any non-"live"
freshness), and ``fusion.py`` zeroes the flow vote when the SVI finding is
degraded — so a mislabelled bucket silently removes a dimension from the panel,
and a directional regime needs every dimension to report.

WHY 1800: measured over 14 days of ``svi_metrics``, the old 600s ceiling sat
BETWEEN GC's p50 (440s) and p75 (722s) — it was flagging roughly a third of
entirely normal operation as a stalled clock. A slow bucket in a quiet overnight
session is not a stall. The distribution breaks cleanly: p95 is 1206-1572s
across products, then p99 jumps to 5270-13029s, which is where real stalls
(feed outages, session gaps) live. 1800 flags 1.5-3.6% instead of 18-34%.

The regression case below (722s) is GC's measured p75 — the single most common
value the old threshold got wrong.
"""

from __future__ import annotations

import pytest

from booksmart.ai.context_engine import ContextEngine


class FakeSVITracker:
    """Minimal SVI stub: async state accessor returning fixed clock values."""

    def __init__(self, bucket_duration_seconds: float, buckets_completed: int) -> None:
        self._state = {
            "bucket_duration_seconds": bucket_duration_seconds,
            "buckets_completed": buckets_completed,
        }

    async def get_current_state(self, instrument: str) -> dict:
        return self._state


async def _svi_meta(bucket_duration_seconds: float, buckets_completed: int = 30) -> dict:
    engine = ContextEngine(
        svi_tracker=FakeSVITracker(bucket_duration_seconds, buckets_completed)
    )
    ctx = await engine.build_context("GCQ6")
    return ctx["_freshness_meta"]["svi"]


@pytest.mark.asyncio
async def test_gc_p75_bucket_is_live_not_stale():
    """722s is GC's measured p75 — normal operation, and the exact case the old
    600s ceiling misgraded. It must be "live" with complete coverage."""
    meta = await _svi_meta(722)

    assert meta["freshness"] == "live"
    assert meta["coverage_complete"] is True


@pytest.mark.asyncio
async def test_threshold_boundary_is_inclusive():
    """Exactly 1800s is still healthy; one second past it is not."""
    assert (await _svi_meta(1800))["freshness"] == "live"
    assert (await _svi_meta(1801))["freshness"] == "stale"


@pytest.mark.asyncio
async def test_genuine_stall_is_still_caught():
    """5270s is NQ's measured p99 — a real stall (feed outage / session gap).
    Raising the ceiling must not blind the gate to these."""
    meta = await _svi_meta(5270)

    assert meta["freshness"] == "stale"
    assert meta["coverage_complete"] is False


@pytest.mark.asyncio
async def test_gate_that_actually_degrades_svi_agrees_with_the_label():
    """Pin the CONSUMER, not just the label.

    Every other test here asserts on ``_freshness_meta``, but the thing that
    actually removes SVI from the panel is ``_svi_warmup_incomplete`` — it
    returns True for any non-"live" freshness and the runtime then forces a
    degraded WARMING defer regardless of what the model emitted. Without this
    assertion the suite would still pass if that consumer stopped reading
    freshness at all.
    """
    from booksmart.ai.specialists.runtime import SpecialistRuntime

    healthy = {"_freshness_meta": {"svi": await _svi_meta(722)}}
    stalled = {"_freshness_meta": {"svi": await _svi_meta(1801)}}

    assert SpecialistRuntime._svi_warmup_incomplete(healthy) is False
    assert SpecialistRuntime._svi_warmup_incomplete(stalled) is True


@pytest.mark.asyncio
async def test_warmup_arm_is_independent_of_the_clock():
    """The two arms are separate: a healthy clock still reports warmup
    incomplete below 20 buckets, and coverage stays incomplete."""
    warming = await _svi_meta(440, buckets_completed=19)
    assert warming["freshness"] == "live"
    assert warming["warmup"] == "incomplete"
    assert warming["coverage_complete"] is False

    warm = await _svi_meta(440, buckets_completed=20)
    assert warm["warmup"] == "complete"
    assert warm["coverage_complete"] is True
