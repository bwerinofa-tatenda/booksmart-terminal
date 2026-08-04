"""Tests for the NO_SIGNAL gate-attribution contract.

Covers both:
1. The skill-side contract (`trader_expert.md` carries the contract subsection
   with required regex shape and worked examples).
2. The parser-side extraction (`_parse_signal_response` populates the
   `failed_gate` field on `signal_type == NO_SIGNAL`).
"""

from __future__ import annotations

from pathlib import Path

from booksmart.ai.orchestrator import AIOrchestrator, _extract_failed_gate

SKILLS_DIR = Path(__file__).parent.parent.parent / "skills"


def _load_micro_skill() -> str:
    return (SKILLS_DIR / "gc" / "trader_expert.md").read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# Skill-side contract


class TestNoSignalContractSection:
    def test_contract_section_present(self):
        content = _load_micro_skill()
        assert "## NO_SIGNAL Output Contract" in content

    def test_contract_describes_structured_first_line(self):
        content = _load_micro_skill()
        # The contract must explicitly describe the first-line shape.
        assert "first line after `</analysis>`" in content
        assert "NO SIGNAL: GATE_<N>" in content

    def test_contract_lists_valid_gate_tokens(self):
        content = _load_micro_skill()
        # Verify all gate tokens that the parser will accept are documented.
        for token in ("1", "2", "3", "4", "4b", "5", "6", "7", "8", "PERSISTENCE"):
            assert token in content

    def test_contract_documents_unknown_fallback(self):
        content = _load_micro_skill()
        assert "GATE_UNKNOWN" in content

    def test_contract_has_at_least_three_worked_examples(self):
        content = _load_micro_skill()
        # Count NO_SIGNAL examples in the contract section by scanning fenced
        # code blocks under "## NO_SIGNAL Output Contract".
        start = content.find("## NO_SIGNAL Output Contract")
        end = content.find("## Gold-Specific Knowledge")
        assert start != -1 and end != -1
        section = content[start:end]
        examples = section.count("NO SIGNAL: GATE_") + section.count("NO SIGNAL: PERSISTENCE")
        # 5 worked examples + at least one in the contract description = >= 5.
        assert examples >= 4, f"expected >= 4 NO_SIGNAL examples, found {examples}"


# ---------------------------------------------------------------------------
# Parser-side extraction


class TestFailedGateExtraction:
    def test_extracts_single_gate(self):
        text = "NO SIGNAL: GATE_4b — TRENDING_LONG with 3-of-4 SVI degradation signals"
        assert _extract_failed_gate(text) == "GATE_4b"

    def test_extracts_single_gate_dash(self):
        # ASCII dash also accepted (model may emit '-' instead of '—').
        text = "NO SIGNAL: GATE_3 - only OFI and delta confirm"
        assert _extract_failed_gate(text) == "GATE_3"

    def test_extracts_persistence_token(self):
        text = "NO SIGNAL: PERSISTENCE — no SESSION or STRUCTURAL frame"
        assert _extract_failed_gate(text) == "PERSISTENCE"

    def test_extracts_multi_gate(self):
        text = "NO SIGNAL: GATE_6 + GATE_2 — no Liquidity Targets and frames TACTICAL only"
        assert _extract_failed_gate(text) == "GATE_6+GATE_2"

    def test_extracts_multi_gate_with_4b(self):
        text = "NO SIGNAL: GATE_4b + GATE_5 — exhaustion AND stop-hunt magnet adjacent"
        assert _extract_failed_gate(text) == "GATE_4b+GATE_5"

    def test_extracts_unknown_fallback(self):
        text = "NO SIGNAL: GATE_UNKNOWN — analysis stopped early; cannot attribute gate"
        assert _extract_failed_gate(text) == "GATE_UNKNOWN"

    def test_returns_none_for_legacy_freeform(self):
        # Legacy output during the pre-contract rollover window should not raise.
        text = "NO SIGNAL — frameworks missing: SVI in TRENDING_SHORT opposing LONG"
        assert _extract_failed_gate(text) is None

    def test_returns_none_for_emitted_signal(self):
        text = "SIGNAL TYPE: LONG\nCONFIDENCE: MEDIUM\nENTRY: 3372.50\n"
        assert _extract_failed_gate(text) is None

    def test_case_insensitive_no_signal(self):
        text = "no signal: gate_3 — only ofi confirms"
        assert _extract_failed_gate(text) == "GATE_3"


# ---------------------------------------------------------------------------
# Parser integration via _parse_signal_response


class TestParseSignalResponsePopulatesFailedGate:
    def test_no_signal_with_structured_first_line_populates_failed_gate(self):
        orchestrator = object.__new__(AIOrchestrator)
        text = (
            "SIGNAL TYPE: NO SIGNAL\n"
            "NO SIGNAL: GATE_4b — TRENDING_LONG with 3-of-4 SVI degradation signals; "
            "no continuation cross-indicator\n\n"
            "Frameworks missing: SVI in TRENDING_LONG with degradation signals."
        )
        signal = orchestrator._parse_signal_response(text, {})  # type: ignore[arg-type]
        assert signal["signal_type"] == "NO_SIGNAL"
        assert signal["failed_gate"] == "GATE_4b"

    def test_no_signal_without_structured_line_leaves_failed_gate_none(self):
        """Legacy free-form NO_SIGNAL output should not crash; failed_gate is None."""
        orchestrator = object.__new__(AIOrchestrator)
        text = (
            "SIGNAL TYPE: NO SIGNAL\n\n"
            "Frameworks missing: SVI in TRENDING_SHORT opposing proposed LONG. "
            "Need cross-indicator confirmation before signal can fire."
        )
        signal = orchestrator._parse_signal_response(text, {})  # type: ignore[arg-type]
        assert signal["signal_type"] == "NO_SIGNAL"
        assert signal["failed_gate"] is None

    def test_emitted_signal_has_failed_gate_none(self):
        """Emitted signals should never have failed_gate populated."""
        orchestrator = object.__new__(AIOrchestrator)
        text = (
            "SIGNAL TYPE: LONG\n"
            "CONFIDENCE: MEDIUM\n"
            "Entry Zone: 3372.50\n"
            "STOP: 3370.00\n"
            "T1: 3375.00\n"
        )
        # Mechanical geometry is the sole author of the stop, so an emitted
        # directional parse needs a level to anchor on; an empty context would
        # (correctly) yield NO_SIGNAL with failed_gate=NO_MECHANICAL_STOP.
        ctx = {"volume_profile": {"value_area_low": 3372.20}}
        signal = orchestrator._parse_signal_response(text, ctx)  # type: ignore[arg-type]
        assert signal["signal_type"] == "LONG"
        assert signal["failed_gate"] is None

    def test_no_signal_multi_gate_attribution(self):
        orchestrator = object.__new__(AIOrchestrator)
        text = (
            "SIGNAL TYPE: NO SIGNAL\n"
            "NO SIGNAL: GATE_6 + GATE_2 — no Liquidity Targets in proposed LONG direction; "
            "supporting frames all TACTICAL"
        )
        signal = orchestrator._parse_signal_response(text, {})  # type: ignore[arg-type]
        assert signal["failed_gate"] == "GATE_6+GATE_2"

    def test_persistence_token_populates_failed_gate(self):
        orchestrator = object.__new__(AIOrchestrator)
        text = (
            "SIGNAL TYPE: NO SIGNAL\n"
            "NO SIGNAL: PERSISTENCE — no SESSION or STRUCTURAL frame supports proposed SHORT"
        )
        signal = orchestrator._parse_signal_response(text, {})  # type: ignore[arg-type]
        assert signal["failed_gate"] == "PERSISTENCE"
