"""Contract tests for the macro skill file (market_macro.md).

Verify that all required sections from the DeepSeek strategy are present
in the rendered system prompt.
"""

from pathlib import Path

SKILLS_DIR = Path(__file__).parent.parent.parent / "skills"


def _load_macro_skill() -> str:
    path = SKILLS_DIR / "gc" / "market_macro.md"
    assert path.exists(), f"Macro skill file not found at {path}"
    return path.read_text(encoding="utf-8")


class TestMacroSkillContract:
    """Ensure the macro skill contains all required strategic sections."""

    def test_analysis_block_requirement(self):
        content = _load_macro_skill()
        assert "<analysis>" in content
        assert "</analysis>" in content
        assert "stripped before delivery" in content.lower()

    def test_cognitive_frameworks_present(self):
        content = _load_macro_skill()
        assert "## Cognitive Frameworks" in content

    def test_all_seven_frameworks(self):
        content = _load_macro_skill()
        frameworks = [
            "PARTICIPANT MAP",
            "INTENT INFERENCE",
            "PAIN TRADE",
            "EVENT RELEVANCE FILTER",
            "POSITIONING vs DYNAMICS",
            "THE BLIND SPOT",
            "PROBABILITY CONSTRUCTION",
        ]
        for fw in frameworks:
            assert fw in content, f"Framework '{fw}' missing from macro skill"

    def test_probability_construction_section(self):
        content = _load_macro_skill()
        assert "## Probability Construction" in content
        assert "confidence qualifier mapping" in content.lower() or "Confidence qualifier" in content

    def test_evidence_selection_section(self):
        content = _load_macro_skill()
        assert "## Evidence Selection" in content
        assert "3-5 bullets" in content

    def test_schema_requires_cross_references(self):
        content = _load_macro_skill()
        assert "cross-referencing at least two indicator families" in content

    def test_schema_requires_participant_intent(self):
        content = _load_macro_skill()
        assert "participant intent" in content

    def test_exemplar_briefs_present(self):
        content = _load_macro_skill()
        assert "## Reference Briefs" in content
        assert "<exemplar" in content
        assert "</exemplar>" in content

    def test_four_exemplar_regimes(self):
        content = _load_macro_skill()
        regimes = [
            'regime="defended_range"',
            'regime="cascade_prone"',
            'regime="pre_event"',
            'regime="insufficient_data"',
        ]
        for regime in regimes:
            assert regime in content, f"Exemplar {regime} missing from macro skill"

    def test_every_exemplar_directive_has_squeeze_watch(self):
        """Every <brief_directive> inside an <exemplar> must carry a squeeze_watch: line."""
        content = _load_macro_skill()
        segments = content.split("<exemplar")[1:]
        assert segments, "no <exemplar> sections found in macro skill"
        for seg in segments:
            directive = seg.split("<brief_directive>")[1].split("</brief_directive>")[0]
            assert "squeeze_watch:" in directive, (
                "an <exemplar> brief_directive is missing its squeeze_watch: line"
            )

    def test_exhaustion_intent(self):
        """Exhaustion intent must be documented in the frameworks."""
        content = _load_macro_skill()
        assert "Exhaust?" in content
        assert "late entrants" in content.lower() or "late-entrant" in content.lower()

    def test_no_thinking_out_loud_removed(self):
        """The old 'no thinking-out-loud' rule should be replaced."""
        content = _load_macro_skill()
        assert "no thinking-out-loud" not in content.lower()

    def test_regime_vocabulary_preserved(self):
        content = _load_macro_skill()
        assert "## Regime Vocabulary" in content

    def test_gold_knowledge_preserved(self):
        content = _load_macro_skill()
        assert "## Gold-Specific Knowledge" in content
        assert "LON2" in content
        assert "NY2" in content

    def test_large_trade_alert_interpretation_rules(self):
        """Macro skill must mark large trade alerts as SESSION confluence evidence."""
        content = _load_macro_skill()
        lowered = content.lower()
        assert "large trade alert" in lowered
        assert "session execution evidence" in lowered
        assert "follow-through alerts" in lowered
        assert "100 contracts in 1m" in lowered
        assert "500 contracts in 5m" in lowered
        assert "confluence" in lowered or "never stand alone" in lowered
        assert "20 contracts" in content
