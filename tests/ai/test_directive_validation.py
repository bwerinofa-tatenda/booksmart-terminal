"""Phase 4 — directive validation (FORK 1): the code-owned count is enforced.

After the shadow brain emits its ``<brief_directive>``, the runtime parses
``dimensions_aligned`` and compares it to the code-owned ``FusionPanel`` count:
  * a MATCH ⇒ ok, no repair;
  * a MISMATCH ⇒ exactly ONE repair re-prompt stating the code count, then either
    the repaired directive matches (ok, repaired) or the brief FAILS (never
    silently accepted).
"""

from __future__ import annotations

import asyncio
import time

from booksmart.ai.specialists.contract import Finding
from booksmart.ai.specialists.fusion import fuse_panel, validate_directive
from booksmart.ai.specialists.runtime import SpecialistPanel


def _f(key, bias, state, *, primary_level=None, degraded=False):
    return Finding(
        specialist_key=key, bias=bias, state=state, trajectory="STABLE",
        confidence=0.7, one_line="x", report=None, primary_level=primary_level,
        primary_level_role=None, degraded=degraded, missing_cross_inputs=(),
        retry_count=0, failure_class=None, raw="",
    )


def _fusion_with_count_4():
    # flow(1) + liquidity(1) + options(1) + large_trades(1) = 4.0, the whole counted
    # set (the code-owned count the brain must match). The volume_profile finding is
    # present and co-located with liquidity on purpose: since A4 it must not move
    # this number.
    findings = {
        "svi": _f("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _f("cumulative_delta", "LONG", "TRENDING"),
        "liquidity": _f("liquidity", "LONG", "CONTINUATION", primary_level=2350.0),
        "options": _f("options", "LONG", "CONTINUATION"),
        "large_trades": _f("large_trades", "LONG", "CONTINUATION"),
        "volume_profile": _f("volume_profile", "LONG", "CONTINUATION", primary_level=2350.5),
    }
    panel = SpecialistPanel(findings=findings, generated_at=time.time(), cycle_id="c1")
    fusion = fuse_panel(panel)
    assert fusion.dimensions_aligned == 4  # floor(4.5)
    return fusion


def _fusion_with_flow_long_structure_short():
    findings = {
        "svi": _f("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _f("cumulative_delta", "LONG", "TRENDING"),
        "liquidity": _f("liquidity", "SHORT", "REVERSAL"),
        "options": _f("options", "SHORT", "REVERSAL"),
        "large_trades": _f("large_trades", "SHORT", "REVERSAL"),
    }
    panel = SpecialistPanel(findings=findings, generated_at=time.time(), cycle_id="c2")
    fusion = fuse_panel(panel)
    assert fusion.dimensions_aligned == 3
    assert fusion.long_dimensions_aligned == 1
    assert fusion.short_dimensions_aligned == 3
    return fusion


def _fusion_with_tied_sides():
    # Flow carries one LONG vote because A4 left three non-flow dimensions, and an
    # even split needs four. This used to tie liquidity/options against
    # large_trades/volume_profile.
    findings = {
        "svi": _f("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _f("cumulative_delta", "LONG", "TRENDING"),
        "liquidity": _f("liquidity", "LONG", "CONTINUATION"),
        "options": _f("options", "SHORT", "REVERSAL"),
        "large_trades": _f("large_trades", "SHORT", "REVERSAL"),
    }
    panel = SpecialistPanel(findings=findings, generated_at=time.time(), cycle_id="tie")
    fusion = fuse_panel(panel)
    assert fusion.dominant_side == "TIE"
    assert fusion.long_dimensions_aligned == 2
    assert fusion.short_dimensions_aligned == 2
    return fusion


def _brief(dims: int, *, bias: str = "LONG") -> str:
    return (
        "<brief_directive>\n"
        "regime: TREND\n"
        f"bias: {bias}\n"
        "conviction: HIGH\n"
        "primary_p: 0.6\n"
        f"dimensions_aligned: {dims}\n"
        "invalidation: PRICE_CLOSE@2340\n"
        "</brief_directive>\n"
        "PRIMARY HYPOTHESIS: up.\n"
    )


def test_matching_directive_passes_without_repair():
    fusion = _fusion_with_count_4()
    calls = {"n": 0}

    async def reprompt(hint):
        calls["n"] += 1
        return _brief(4)

    result = asyncio.run(validate_directive(fusion, _brief(4), reprompt))
    assert result.ok is True
    assert result.repaired is False
    assert calls["n"] == 0  # no repair issued on a match


def test_matching_directive_uses_the_count_for_the_emitted_bias():
    fusion = _fusion_with_flow_long_structure_short()

    async def reprompt(hint):
        raise AssertionError(f"unexpected repair: {hint}")

    long_result = asyncio.run(validate_directive(fusion, _brief(1, bias="LONG"), reprompt))
    short_result = asyncio.run(validate_directive(fusion, _brief(3, bias="SHORT"), reprompt))

    assert long_result.ok is True
    assert long_result.code_count == 1
    assert short_result.ok is True
    assert short_result.code_count == 3


def test_tied_panel_enforces_zero_for_directional_bias():
    fusion = _fusion_with_tied_sides()
    calls = {"n": 0}

    async def reprompt(hint):
        calls["n"] += 1
        assert "panel is tied" in hint
        assert "CODE count is 0" in hint
        return _brief(0, bias="LONG")

    result = asyncio.run(validate_directive(fusion, _brief(2, bias="LONG"), reprompt))
    assert result.ok is True
    assert result.repaired is True
    assert result.code_count == 0
    assert calls["n"] == 1


def test_invalid_bias_cannot_pass_on_a_zero_count():
    fusion = _fusion_with_tied_sides()
    invalid = _brief(0, bias="WAIT")
    calls = {"n": 0}

    async def reprompt(hint):
        calls["n"] += 1
        assert "bias must be LONG, SHORT, or NEUTRAL" in hint
        return invalid

    result = asyncio.run(validate_directive(fusion, invalid, reprompt))
    assert result.ok is False
    assert result.brain_count is None
    assert result.code_count == 0
    assert calls["n"] == 1


def test_mismatch_triggers_one_repair_then_succeeds():
    fusion = _fusion_with_count_4()
    calls = {"n": 0}

    async def reprompt(hint):
        calls["n"] += 1
        # The repair states the code count; the brain now complies.
        assert "4" in hint
        return _brief(4)

    # Brain first emitted 2 (wrongly re-counted / under-counted the dimensions).
    result = asyncio.run(validate_directive(fusion, _brief(2), reprompt))
    assert result.ok is True
    assert result.repaired is True
    assert result.brain_count == 4
    assert calls["n"] == 1  # EXACTLY one repair


def test_repair_can_switch_bias_and_recompute_the_code_count():
    fusion = _fusion_with_flow_long_structure_short()
    calls = {"n": 0}

    async def reprompt(hint):
        calls["n"] += 1
        assert "LONG=1" in hint
        assert "SHORT=3" in hint
        return _brief(3, bias="SHORT")

    result = asyncio.run(validate_directive(fusion, _brief(3, bias="LONG"), reprompt))
    assert result.ok is True
    assert result.repaired is True
    assert result.brain_count == 3
    assert result.code_count == 3
    assert calls["n"] == 1


def test_repair_returns_the_corrected_brief_text():
    """A successful repair surfaces the corrected brief so the caller persists IT."""
    fusion = _fusion_with_count_4()
    corrected = _brief(4)

    async def reprompt(hint):
        return corrected

    # Match path: no repair fired ⇒ repaired_text is None (caller keeps original).
    matched = asyncio.run(validate_directive(fusion, _brief(4), reprompt))
    assert matched.repaired is False
    assert matched.repaired_text is None

    # Mismatch ⇒ repair ⇒ the CORRECTED text is returned (not the pre-repair brief).
    repaired = asyncio.run(validate_directive(fusion, _brief(2), reprompt))
    assert repaired.ok is True
    assert repaired.repaired is True
    assert repaired.repaired_text == corrected
    assert "dimensions_aligned: 4" in repaired.repaired_text


def test_failed_repair_still_returns_the_reemitted_text():
    """Even when the repair fails validation, the re-emitted text is surfaced."""
    fusion = _fusion_with_count_4()
    stubborn = _brief(2)

    async def reprompt(hint):
        return stubborn

    result = asyncio.run(validate_directive(fusion, _brief(2), reprompt))
    assert result.ok is False
    assert result.repaired is True
    assert result.repaired_text == stubborn


def test_persistent_mismatch_fails_after_one_repair():
    fusion = _fusion_with_count_4()
    calls = {"n": 0}

    async def reprompt(hint):
        calls["n"] += 1
        return _brief(2)  # brain stubbornly re-emits the wrong count

    result = asyncio.run(validate_directive(fusion, _brief(2), reprompt))
    assert result.ok is False  # brief FAILS — never silently accepted
    assert result.repaired is True
    assert result.code_count == 4
    assert calls["n"] == 1  # only ONE repair, then fail (no retry loop)


def test_missing_directive_is_a_mismatch_and_repairs():
    fusion = _fusion_with_count_4()
    calls = {"n": 0}

    async def reprompt(hint):
        calls["n"] += 1
        return _brief(4)

    # No <brief_directive> at all ⇒ brain_count None ⇒ mismatch ⇒ one repair.
    result = asyncio.run(validate_directive(fusion, "no directive here", reprompt))
    assert result.ok is True
    assert result.repaired is True
    assert calls["n"] == 1
