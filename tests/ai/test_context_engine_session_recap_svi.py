"""The previous-session recap carries both pressure windows, and their depth.

WHAT this pins, end to end from the producer to the rendered prompt line:

1. ``ContextEngine.capture_session_snapshot`` exports the FAST pressure term and
   the bucket depth alongside the slow one, not the slow one alone.
2. ``PromptBuilder._format_previous_session`` renders both, each labelled with
   the window it came from, and prints the depth the windows actually reached.

WHY both halves are in ONE file rather than a producer test and a consumer test:
the defect this guards is a key-name mismatch between the two. A producer test
asserting ``svi_signed_pressure_short`` is written and a consumer test feeding
its own hand-built dict would both pass while the chain was broken, because
neither ever sees the other's spelling. The end-to-end case below feeds the real
snapshot straight into the real prompt.

WHY the labels matter. ``short`` and ``long`` here are LOOKBACKS, ten buckets and
fifty, not sides of the market. The recap sits a few lines from a ``flow_regime``
whose own values are ``DRIFT_LONG`` and ``TRENDING_SHORT``, where the same two
words DO mean sides. The prompt is the one surface that cannot ask what was
meant, so the window is named beside the field.

WHY the depth is printed. The slow window is the reason ``long`` belongs in a
session recap at all: fifty buckets is a session-scale span where ten is about an
hour. But at a session boundary that window is frequently not full. Measured
2026-08-13 over thirty days, 13 of 19 ES sessions and 14 of 21 NQ sessions never
reached depth fifty at all. A recap that prints the slow term with no depth
asserts a session-scale summary it may not have; printing the depth makes the
claim honest without dropping the term.
"""

from __future__ import annotations

import pytest

from booksmart.ai.context_engine import ContextEngine
from booksmart.ai.prompt_builder import PromptBuilder


class FakeSVITracker:
    """Minimal SVI stub returning one fixed state dict."""

    def __init__(self, **overrides: object) -> None:
        self._state: dict = {
            "buckets_completed": 14,
            "signed_pressure_short": 0.112,
            "signed_pressure_long": 0.031,
            "persistence_lag1": 0.240,
            "flow_regime": "TRENDING_LONG",
        }
        self._state.update(overrides)

    async def get_current_state(self, instrument: str) -> dict:
        return self._state


async def _snapshot(**overrides: object) -> dict:
    engine = ContextEngine(svi_tracker=FakeSVITracker(**overrides))
    return await engine.capture_session_snapshot("GCQ6")


@pytest.mark.asyncio
async def test_snapshot_exports_the_fast_window_and_the_depth():
    snapshot = await _snapshot()

    assert snapshot["svi_signed_pressure_short"] == 0.112
    assert snapshot["svi_signed_pressure_long"] == 0.031
    assert snapshot["svi_buckets_completed"] == 14


@pytest.mark.asyncio
async def test_recap_names_the_window_beside_each_pressure_field():
    """The field names stay, because the skills reference them by name. What is
    added is which window each one is, so neither can be read as a side."""
    recap = PromptBuilder()._format_previous_session(await _snapshot())

    assert "signed_pressure_short [fast window] +0.112" in recap
    assert "signed_pressure_long [slow window] +0.031" in recap


@pytest.mark.asyncio
async def test_recap_reports_the_depth_the_windows_reached():
    """14 buckets: the fast window is full, the slow one is 28% of the way. The
    line must say 14, not imply 50."""
    recap = PromptBuilder()._format_previous_session(await _snapshot())
    assert "over 14 buckets" in recap

    deep = PromptBuilder()._format_previous_session(await _snapshot(buckets_completed=62))
    assert "over 62 buckets" in deep


@pytest.mark.asyncio
async def test_snapshot_reaches_the_signal_prompt_intact():
    """The end-to-end arm: the producer's own dict, unmodified, into the real
    prompt. This is what a key-name mismatch fails."""
    ctx = {"_freshness_meta": {}, "previous_session": await _snapshot()}
    _, user = PromptBuilder().build_signal_prompt(ctx, macro_brief="Macro brief.")

    assert "signed_pressure_short [fast window] +0.112" in user
    assert "signed_pressure_long [slow window] +0.031" in user
    assert "over 14 buckets" in user


@pytest.mark.asyncio
async def test_no_svi_tracker_leaves_the_line_out_entirely():
    """Unchanged behaviour, kept as the control: with nothing to report the
    recap omits the SVI line rather than printing zeros that read as measured
    balance."""
    engine = ContextEngine()
    snapshot = await engine.capture_session_snapshot("GCQ6")
    recap = PromptBuilder()._format_previous_session(snapshot)

    assert "svi_signed_pressure_short" not in snapshot
    assert "- SVI:" not in recap
