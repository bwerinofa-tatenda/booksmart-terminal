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
from booksmart.ai.prompt_builder import PromptBuilder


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


def _engine_with_hedging_only(**hedging_over) -> ContextEngine:
    """No snapshot, hedging only — the state ``hydrate_latest`` creates (T20).

    A restart leaves ``_latest_snapshot`` cold on purpose: ``gex_ladder`` is
    persisted nowhere, so a rebuilt snapshot would be a fiction. Only the
    hedging payload is restored, and it arrives carrying its own provenance.
    """
    hedging = {"score": 0.1, "direction": "NEUTRAL", "regime": "MEAN_REVERSION"}
    hedging.update(hedging_over)
    return ContextEngine(options_engine=FakeOptionsEngine(None, hedging))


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


# ── T20: a restored read must not inherit "live" from an absent snapshot ─────


@pytest.mark.asyncio
async def test_restored_hedging_is_graded_from_its_own_timestamp():
    """A hydrated payload is graded on its own age, not on the missing options.

    With no options snapshot there is no ``meta["options"]`` to inherit, and the
    ``.get(..., "live")`` default would label a 16-hour-old restored read as
    live. That is the manufacture-a-read defect, one layer down from where A3
    was killed for it.
    """
    ts = datetime.now(timezone.utc) - timedelta(hours=16)
    engine = _engine_with_hedging_only(timestamp=ts.isoformat(), source="persistence")

    ctx = await engine.build_context("GCM6")
    meta = ctx["_freshness_meta"]

    assert "options" not in meta  # the premise: nothing to inherit from
    assert meta["hedging_pressure"]["freshness"] == "stale"
    assert meta["hedging_pressure"]["coverage_complete"] is False
    assert meta["hedging_pressure"]["source"] == "persistence"
    assert meta["hedging_pressure"]["data_age_seconds"] >= 16 * 3600


@pytest.mark.asyncio
async def test_restored_hedging_inside_the_horizon_reads_live():
    """The other side of the same guard: a fresh restore is not punished.

    900s < the 1800s structural horizon, so a hydrate taken shortly after the
    last pipeline run grades exactly as the live value would.
    """
    ts = datetime.now(timezone.utc) - timedelta(seconds=900)
    engine = _engine_with_hedging_only(timestamp=ts.isoformat(), source="persistence")

    meta = (await engine.build_context("GCM6"))["_freshness_meta"]

    assert meta["hedging_pressure"]["freshness"] == "live"
    assert meta["hedging_pressure"]["coverage_complete"] is True
    assert meta["hedging_pressure"]["source"] == "persistence"


@pytest.mark.asyncio
async def test_live_hedging_without_a_timestamp_keeps_the_default_grade():
    """Control. ``_compute_hedging_pressure`` emits no ``timestamp`` and no
    ``source``, so the live payload must still read live and be attributed to
    the engine. Only a payload carrying its own timestamp changes behaviour."""
    meta = (await _engine_with_hedging_only().build_context("GCM6"))["_freshness_meta"]

    assert meta["hedging_pressure"]["freshness"] == "live"
    assert meta["hedging_pressure"]["coverage_complete"] is True
    assert meta["hedging_pressure"]["source"] == "options_engine"


@pytest.mark.asyncio
async def test_the_model_is_told_the_read_was_restored():
    """The meta is only honest if it reaches the prompt, so pin the whole chain.

    The hedging XML attributes were hardcoded to ``source="options_engine"``,
    which would have rendered a restored read as a live engine read whatever
    the meta said.
    """
    ts = datetime.now(timezone.utc) - timedelta(hours=16)
    engine = _engine_with_hedging_only(timestamp=ts.isoformat(), source="persistence")

    ctx = await engine.build_context("GCM6")
    rendered = PromptBuilder()._format_context_sections(ctx)

    assert '<hedging_pressure freshness="stale" source="persistence"' in rendered


@pytest.mark.asyncio
async def test_a_live_read_still_renders_as_the_engines_own():
    """Control on the assertion above: the live attributes are unchanged."""
    ctx = await _engine_with_hedging_only().build_context("GCM6")
    rendered = PromptBuilder()._format_context_sections(ctx)

    assert '<hedging_pressure freshness="live" source="options_engine"' in rendered
