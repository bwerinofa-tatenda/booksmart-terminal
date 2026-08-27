"""Tests for the CRB-overhaul prompt scaffolding in ``ai.prompt_builder``:

- the ``<dimensions>`` confluence legend (CRB 0.1) and the ``dimension="flow"``
  attribute on the flow-duo sections (delta / svi) must appear in
  BOTH the canonical-brief (macro) prompt and the signal (micro) prompt, since
  both consumers count confluence over INDEPENDENT dimensions; and
- the signal prompt must render the brief's machine-readable
  ``<brief_directive>`` block into a ``<macro_directive>`` block (parsed via
  ``bias_tracker.parse_brief_directive`` — not keyword-guessed), with a
  ``malformed="true"`` fallback when the brief carries no usable directive.
"""

from __future__ import annotations

import time

from booksmart.ai.dimension_ledger import DIMENSION_COUNT, DIMENSION_ROWS
from booksmart.ai.prompt_builder import PromptBuilder
from booksmart.ai.specialists.contract import Finding
from booksmart.ai.specialists.fusion import fuse_panel, render_panel_block
from booksmart.ai.specialists.runtime import SpecialistPanel


def _flow_context() -> dict:
    """A context populating exactly the two flow-duo sections (delta / svi)
    plus the frame essentials."""
    return {
        "timestamp": "2026-06-03T14:00:00Z",
        "session": "US",
        "delta": {
            "session_cvd": 5,
            "timeframes": {"5m": {"delta": 10, "returns_points": 1.0, "returns_pct": 0.02}},
        },
        "svi": {
            "flow_regime": "TRENDING_LONG", "buckets_completed": 30,
            "signed_pressure_short": 0.3, "signed_pressure_long": 0.2,
            "persistence_lag1": 0.2, "run_length": 5, "sign_flip_rate": 0.1,
            "lead_corr_k": 0.1, "cum_signed_volume": 100,
            "pressure_price_divergence": False, "signed_imbalance": 0.1,
            "bucket_duration_seconds": 45, "window_fill_pct": 0.9, "window_seconds": 1240,
        },
        "_freshness_meta": {
            "delta": {"freshness": "live"},
            "svi": {"freshness": "live", "warmup": "complete", "bucket_duration_s": 45},
        },
    }


def _panel() -> str:
    def _finding(key: str, bias: str, state: str):
        return Finding(
            specialist_key=key,
            bias=bias,
            state=state,
            trajectory="STABLE",
            confidence=0.7,
            one_line="x",
            report=None,
            primary_level=None,
            primary_level_role=None,
            degraded=False,
            missing_cross_inputs=(),
            retry_count=0,
            failure_class=None,
            raw="",
        )

    findings = {
        "svi": _finding("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _finding("cumulative_delta", "LONG", "TRENDING"),
        "liquidity": _finding("liquidity", "SHORT", "REVERSAL"),
        "options": _finding("options", "SHORT", "REVERSAL"),
        "large_trades": _finding("large_trades", "SHORT", "REVERSAL"),
    }
    panel = SpecialistPanel(findings=findings, generated_at=time.time(), cycle_id="c1")
    return render_panel_block(fuse_panel(panel), panel)


_WELL_FORMED_BRIEF = (
    "<brief_directive>\n"
    "regime: CONTINUATION\n"
    "bias: LONG\n"
    "conviction: STRONG\n"
    "primary_p: 0.62\n"
    "dimensions_aligned: 3\n"
    "invalidation: PROGRAM:SELL\n"
    "</brief_directive>\n\n"
    "## PRIMARY HYPOTHESIS\nGC continuation higher."
)


def test_dimensions_legend_appears_in_both_macro_and_signal_prompts():
    builder = PromptBuilder()
    ctx = _flow_context()

    _, macro_user = builder.build_brief_prompt(ctx)
    _, signal_user = builder.build_signal_prompt(ctx, macro_brief="Macro brief.")

    for label, user in (("macro", macro_user), ("signal", signal_user)):
        # The confluence legend is emitted once at the top of each prompt.
        assert "<dimensions" in user, f"{label} prompt missing <dimensions> legend"
        assert "</dimensions>" in user
        assert "FLOW (collinear -> ONE vote): delta + svi" in user, label
        assert "4. LARGE-PRINTS: large_trades" in user, label
        # A4: volume_profile is not a row. It renders as a data section but never
        # as a votable dimension, so a legend row for it would invite a fifth vote.
        assert "VOLUME-PROFILE" not in user, label
        # The flow duo is tagged dimension="flow" — exactly delta, svi.
        assert user.count('dimension="flow">') == 2, f"{label}: expected 2 flow sections"
        # And the other dimensions carry their own attribute, not "flow".
        assert 'dimension="book-liquidity"' not in user  # no book sections in this ctx


def test_signal_prompt_renders_brief_directive_into_macro_directive():
    builder = PromptBuilder()
    _, user = builder.build_signal_prompt(_flow_context(), macro_brief=_WELL_FORMED_BRIEF)

    # The brief's Contract-1 directive is parsed (not keyword-guessed) into a
    # <macro_directive> block GATE 1 reads first. The well-formed directive must
    # render the non-malformed opening tag (the Task prose elsewhere in the
    # prompt mentions malformed="true", so assert the BLOCK form specifically).
    assert "<macro_directive>\n" in user
    assert '<macro_directive malformed="true">' not in user
    assert "bias: LONG" in user
    assert "conviction: STRONG" in user
    assert "primary_p: 0.62" in user
    assert "regime: CONTINUATION" in user
    assert "dimensions_aligned: 3" in user
    # The raw long-form brief is still carried in its own block for the model.
    assert "<macro_brief>" in user
    assert "GC continuation higher." in user


def test_signal_prompt_macro_directive_malformed_when_brief_has_no_directive():
    builder = PromptBuilder()
    # A brief with no <brief_directive> block → unproven alignment fallback.
    _, user = builder.build_signal_prompt(
        _flow_context(), macro_brief="## PRIMARY HYPOTHESIS\nNarrative only, no directive."
    )

    assert '<macro_directive malformed="true">' in user
    assert "bias: NEUTRAL" in user
    assert "conviction: WAIT" in user
    assert "primary_p: 0.00" in user


def test_panel_prompt_uses_a_single_legend_and_panel_owned_counts():
    builder = PromptBuilder()
    panel = _panel()

    brief_system, brief_user = builder.build_brief_prompt(_flow_context(), specialist_panel=panel)
    signal_system, signal_user = builder.build_signal_prompt(
        _flow_context(),
        macro_brief=_WELL_FORMED_BRIEF,
        specialist_panel=panel,
    )

    for system, user in ((brief_system, brief_user), (signal_system, signal_user)):
        assert "<specialist_panel" in user
        assert "<evidence_only" in user
        assert user.count("<dimensions") == 1
        assert "long_dimensions_aligned" in user
        assert "short_dimensions_aligned" in user
        assert "<fusion dominant_dimensions_aligned=" in user
        assert "Do NOT vote from `<evidence_only>`." in user
        assert "SPECIALIST PANEL OVERRIDE" in system
        assert "dominant_dimensions_aligned" in system
        assert "dominant_side" in system

    assert "per the `<dimensions>` legend" not in brief_user
    assert "Count confluence over the INDEPENDENT dimensions in the `<dimensions>` legend" not in signal_user


def test_panel_addendum_spells_the_same_count_the_ledger_defines():
    words = {2: "TWO", 3: "THREE", 4: "FOUR", 5: "FIVE", 6: "SIX", 7: "SEVEN"}
    addendum = PromptBuilder._PANEL_SYSTEM_ADDENDUM

    assert f"There are {words[DIMENSION_COUNT]} votable dimensions" in addendum
    assert DIMENSION_ROWS.count("\n") == DIMENSION_COUNT
    for wrong in set(words.values()) - {words[DIMENSION_COUNT]}:
        assert f"There are {wrong} votable dimensions" not in addendum
