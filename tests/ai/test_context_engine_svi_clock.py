"""SVI volume-clock staleness threshold (bug register M1, svi warmup arm 2).

WHAT this pins: ``_compute_freshness_meta`` grades the SVI suite stale when a
volume bucket takes longer than **1800s**, not 600s.

WHY it matters: the threshold is not cosmetic. ``runtime.py`` gates the whole
SVI specialist on it (``_svi_defer_class`` returns a class for any non-"live"
freshness), and ``fusion.py`` zeroes the flow vote when the SVI finding is
degraded — so a mislabelled bucket silently removes a dimension from the panel,
and a directional regime needs every dimension to report.

WHY 1800: the old 600s ceiling sat BETWEEN GC's p50 (440s) and p75 (722s), so a
quiet overnight tape was being graded a stalled clock. On LIVE PANEL CYCLES —
the unit the gate samples — 600s gated SVI out of 59.6% of GC cycles; 1800s
gates 14.6%. It is a judgement cut through a shoulder, NOT a gap in the
distribution: 1.4-3.5% of the mass lies between p95 (1206-1572s) and 1800s.

Two caveats this file deliberately does NOT paper over. The change is a measured
no-op on ES (0 of 111 cycles flip; 99.1% are warmup-gated). And the per-bucket
percentiles quoted above are NOT the operational rate — ``svi_metrics`` is one
row per closed bucket, so long buckets are clock-overweighted.

The regression case below (722s) is GC's measured p75 — a value the old
threshold demonstrably got wrong on normal operation.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.ai.context_engine import ContextEngine


class FakeSVITracker:
    """Minimal SVI stub: async state accessor returning fixed clock values."""

    def __init__(
        self,
        bucket_duration_seconds: float,
        buckets_completed: int,
        last_update_timestamp: str | None = None,
    ) -> None:
        self._state = {
            "bucket_duration_seconds": bucket_duration_seconds,
            "buckets_completed": buckets_completed,
            # Defaults to "just now" so the clock-threshold tests below isolate
            # the bucket-duration arm; the age arm has its own test.
            "last_update_timestamp": (
                last_update_timestamp or datetime.now(timezone.utc).isoformat()
            ),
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
    actually removes SVI from the panel is ``_svi_defer_class`` — it returns a
    failure class for any non-"live" freshness and the runtime then forces a
    degraded defer regardless of what the model emitted. Without this the suite
    would still pass if that consumer stopped reading freshness at all.
    """
    from booksmart.ai.specialists.runtime import SpecialistRuntime

    healthy = {"_freshness_meta": {"svi": await _svi_meta(722)}}
    stalled = {"_freshness_meta": {"svi": await _svi_meta(1801)}}
    warming = {"_freshness_meta": {"svi": await _svi_meta(440, buckets_completed=19)}}

    assert SpecialistRuntime._svi_defer_class(healthy) is None
    # The two arms must stay DISTINGUISHABLE: they were both "warmup", which
    # made the effect of changing either unmeasurable after the fact, and they
    # have different remedies (feed stability vs clock threshold).
    assert SpecialistRuntime._svi_defer_class(stalled) == "stale_clock"
    assert SpecialistRuntime._svi_defer_class(warming) == "warmup"


@pytest.mark.asyncio
async def test_stalled_update_is_caught_even_when_the_last_bucket_was_short():
    """The AGE arm — the reason loosening the bucket ceiling is safe.

    ``bucket_duration_seconds`` is the LAST CLOSED bucket, so during an
    in-progress stall it stays frozen at a short value and reads healthy. Only
    the age of the newest update can see that. Without this arm, raising the
    bucket ceiling to 1800s would be strictly WORSE on the stall axis than the
    old 600s (time-weighted, GC's votable-on-frozen-data share would have gone
    17.7% -> 27.7%).
    """
    stale_update = (datetime.now(timezone.utc) - timedelta(seconds=3600)).isoformat()
    engine = ContextEngine(
        svi_tracker=FakeSVITracker(240, 30, last_update_timestamp=stale_update)
    )
    ctx = await engine.build_context("GCQ6")

    assert ctx["_freshness_meta"]["svi"]["freshness"] == "stale"
    assert ctx["_freshness_meta"]["svi"]["coverage_complete"] is False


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
