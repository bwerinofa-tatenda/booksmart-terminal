"""Contract tests for the micro skill file (trader_expert.md).

Verify that all required sections from the DeepSeek strategy are present
in the rendered system prompt.
"""

from pathlib import Path

SKILLS_DIR = Path(__file__).parent.parent.parent / "skills"


def _load_micro_skill() -> str:
    path = SKILLS_DIR / "trader_expert.md"
    assert path.exists(), f"Micro skill file not found at {path}"
    return path.read_text(encoding="utf-8")


class TestMicroSkillContract:
    """Ensure the micro skill contains all required strategic sections."""

    def test_analysis_block_requirement(self):
        content = _load_micro_skill()
        assert "<analysis>" in content
        assert "</analysis>" in content
        assert "stripped before delivery" in content.lower()

    def test_pre_signal_audit_gates_section(self):
        content = _load_micro_skill()
        assert "## Pre-Signal Audit Gates" in content

    def test_all_eight_gates(self):
        content = _load_micro_skill()
        gates = [
            "GATE 1",
            "GATE 2",
            "GATE 3",
            "GATE 4 ",  # trailing space to distinguish from 4b
            "GATE 4b",
            "GATE 5",
            "GATE 6",
            "GATE 7",
            "GATE 8",
        ]
        for gate in gates:
            assert gate in content, f"'{gate}' missing from micro skill"

    def test_gate_1_macro_alignment(self):
        content = _load_micro_skill()
        assert "MACRO ALIGNMENT" in content

    def test_gate_2_persistence_audit(self):
        content = _load_micro_skill()
        assert "PERSISTENCE AUDIT" in content

    def test_gate_3_framework_count(self):
        content = _load_micro_skill()
        assert "FRAMEWORK COUNT" in content

    def test_gate_4_adverse_flow(self):
        content = _load_micro_skill()
        assert "ADVERSE-FLOW CHECK" in content

    def test_gate_4b_exhaustion_check(self):
        content = _load_micro_skill()
        assert "EXHAUSTION CHECK" in content
        assert "degradation signals" in content.lower()
        assert "run_length" in content
        assert "lead_corr_k" in content

    def test_gate_5_stop_hunt(self):
        content = _load_micro_skill()
        assert "STOP HUNT AWARENESS" in content

    def test_gate_6_target_sourcing(self):
        content = _load_micro_skill()
        assert "TARGET SOURCING" in content

    def test_gate_6_tier_preference(self):
        """GATE 6 must describe tier-ranked targets, front-run placement,
        the near-band T1 flag, and a variable-length ladder."""
        content = _load_micro_skill()
        # Tier preference vocabulary (deterministic Tier-A/B/C ranking)
        assert "tier:A" in content or "Tier-A" in content
        # Front-run placement instruction (use the pre-computed place: price)
        assert "place:" in content
        lowered = content.lower()
        assert "front-run" in lowered or "front of" in lowered
        # Near-band T1 relaxation flag
        assert "t1ok" in content
        # Variable-length / extended ladder language
        assert "T1..Tn" in content
        assert "extend" in lowered

    def test_gate_7_invalidation_specificity(self):
        content = _load_micro_skill()
        assert "INVALIDATION SPECIFICITY" in content

    def test_gate_8_red_team(self):
        content = _load_micro_skill()
        assert "PRE-TRADE RED TEAM" in content
        assert "Steelman the OPPOSITE" in content

    def test_invalidation_vocabulary_section(self):
        content = _load_micro_skill()
        assert "## Invalidation Vocabulary" in content

    def test_level_reaction_reading_block(self):
        """The skill must teach how to read the level-reaction monitor:
        the <level_reaction> section name and the S3/trap fade guidance."""
        content = _load_micro_skill()
        assert "<level_reaction>" in content
        lowered = content.lower()
        # S3 / trap = the strongest fade; fade the failed break, do not chase.
        assert "trap" in lowered
        assert "fade the failed break" in lowered
        # A recent confirmation at a Tier-A level is actionable confluence.
        assert "_CONFIRMED" in content

    def test_level_reaction_invalidation_tokens(self):
        """The three scenario trigger tokens must appear in the vocabulary."""
        content = _load_micro_skill()
        vocab = content.split("## Invalidation Vocabulary", 1)[1]
        for token in ("S1_REVERSAL@", "S3_TRAP@", "S2_BREAK@"):
            assert token in vocab, f"Level-reaction token '{token}' missing from vocabulary"

    def test_invalidation_templates(self):
        content = _load_micro_skill()
        templates = [
            "SVI flow_regime flips to TRENDING_{opposite}",
            "Absorption at {price} shows BROKEN",
            "Delta flips: majority of timeframes reverse direction",
            "Buy/sell program reverses to {SELL|BUY}",
            "Pulling events at {price} within {N} minutes",
        ]
        for template in templates:
            assert template in content, f"Invalidation template '{template}' missing"

    def test_confirmation_selection_section(self):
        content = _load_micro_skill()
        assert "## Confirmation Selection" in content
        assert "3-5 bullets" in content

    def test_persistence_evidence_output_field(self):
        content = _load_micro_skill()
        assert "PERSISTENCE EVIDENCE:" in content

    def test_red_team_summary_output_field(self):
        content = _load_micro_skill()
        assert "RED-TEAM SUMMARY:" in content

    def test_output_format_section(self):
        content = _load_micro_skill()
        assert "## Output Format" in content
        assert "SIGNAL TYPE: LONG / SHORT / NO SIGNAL" in content

    def test_output_format_targets_tier_annotation(self):
        """The Output Format Targets block keeps the line-anchored T1: shape
        and now carries the (tier: annotation parsed by a later phase."""
        content = _load_micro_skill()
        assert "T1:" in content
        assert "(tier:" in content

    def test_no_narrative_prose_removed(self):
        """The old 'no narrative prose' rule should be replaced with analysis requirement."""
        content = _load_micro_skill()
        # The old rule was "No narrative prose, no thinking-out-loud"
        # Now it should say to use <analysis> instead
        assert "## Reasoning Requirement" in content

    def test_original_frameworks_preserved(self):
        content = _load_micro_skill()
        frameworks = [
            "### 1. Order Flow Imbalance",
            "### 2. Absorption / Exhaustion",
            "### 3. SVI",
            "### 4. Liquidity Structure",
            "### 5. Liquidity Dynamics",
            "### 6. Institutional Flow",
            "### 7. Resting Blocks",
        ]
        for fw in frameworks:
            assert fw in content, f"Original framework '{fw}' missing"

    def test_gold_knowledge_preserved(self):
        content = _load_micro_skill()
        assert "## Gold-Specific Knowledge" in content
        assert "LON2" in content
        assert "NY2" in content

    def test_large_trade_alerts_framework_present(self):
        """Micro skill must include single-print large-trade and follow-through rules."""
        content = _load_micro_skill()
        assert "### 8. Large Trade Alerts" in content
        lowered = content.lower()
        assert "single-print execution evidence" in lowered
        assert "follow-through alert" in lowered
        assert "100 in 1m" in lowered
        assert "500 in 5m" in lowered
        assert "standalone persistence anchor" in lowered or "standalone signal" in lowered
        assert "20 contracts" in content
        assert "stop-hunt" in lowered or "counter-flow" in lowered

    def test_low_tier_in_gate_3(self):
        """GATE 3 must define an emittable LOW tier with a named trigger anchor
        and a reversal-stop (was: N=1 required a structural key level)."""
        content = _load_micro_skill()
        assert "persistence_pct >= 0.5" in content
        assert "max 5-tick" in content
        assert "If no trigger anchor can be named" in content

    def test_low_tier_in_output_format(self):
        content = _load_micro_skill()
        assert "CONFIDENCE: HIGH / MEDIUM / LOW" in content

    def test_low_tier_emission_profile_section(self):
        content = _load_micro_skill()
        assert "## LOW Tier Emission Profile" in content
        lowered = content.lower()
        assert "half size" in lowered
        assert "no averaging in" in lowered

    def test_low_tier_stale_suppression_language_removed(self):
        """The old 'LOW is never emitted (runtime floor)' claim must be gone."""
        content = _load_micro_skill()
        assert "LOW is not emitted" not in content
        assert "runtime floor" not in content
