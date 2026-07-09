"""Tests for <analysis> block stripping in brief post-processing."""

from booksmart.ai.orchestrator import _strip_analysis_block


class TestStripAnalysisBlock:
    """Verify that <analysis>...</analysis> blocks are removed."""

    def test_strips_analysis_block(self):
        raw = (
            "<analysis>\nPARTICIPANT MAP: GEX positive...\n"
            "PROBABILITY: 0.55 primary...\n</analysis>\n\n"
            "## PRIMARY HYPOTHESIS\n"
            "MMs defending 2345 into NY open.\n"
            "Confidence: MEDIUM · Probability: 0.55"
        )
        result = _strip_analysis_block(raw)
        assert "<analysis>" not in result
        assert "</analysis>" not in result
        assert "## PRIMARY HYPOTHESIS" in result
        assert "MMs defending 2345" in result

    def test_preserves_text_without_analysis(self):
        body = (
            "## PRIMARY HYPOTHESIS\n"
            "Bullish continuation.\n"
            "Confidence: HIGH · Probability: 0.65"
        )
        assert _strip_analysis_block(body) == body

    def test_strips_multiline_analysis(self):
        raw = (
            "<analysis>\n"
            "Framework 1: PARTICIPANT MAP\n"
            "- GEX positive, put wall 2340\n"
            "- Delta aligned 3 TFs\n\n"
            "Framework 2: INTENT INFERENCE\n"
            "- Defending 2345\n\n"
            "PROBABILITY CONSTRUCTION\n"
            "- PRIMARY conditions: 3/4 true -> 0.55\n"
            "</analysis>\n\n"
            "## PRIMARY HYPOTHESIS\n"
            "Defended range."
        )
        result = _strip_analysis_block(raw)
        assert "Framework 1" not in result
        assert "PROBABILITY CONSTRUCTION" not in result
        assert "## PRIMARY HYPOTHESIS" in result

    def test_strips_analysis_with_trailing_whitespace(self):
        raw = "<analysis>reasoning</analysis>   \n\n## PRIMARY HYPOTHESIS\nTest"
        result = _strip_analysis_block(raw)
        assert result.startswith("## PRIMARY HYPOTHESIS")

    def test_empty_analysis_block(self):
        raw = "<analysis></analysis>\n## PRIMARY HYPOTHESIS\nTest"
        result = _strip_analysis_block(raw)
        assert "## PRIMARY HYPOTHESIS" in result
        assert "<analysis>" not in result

    def test_no_analysis_returns_stripped(self):
        """Whitespace-only input returns empty."""
        assert _strip_analysis_block("   ") == ""

    def test_analysis_with_xml_like_content(self):
        """Ensure nested XML-like tags inside analysis don't break stripping."""
        raw = (
            "<analysis>\n"
            "Per <svi>, flow_regime is TRENDING_LONG.\n"
            "Per <absorption>, 4 HELD at 2345.\n"
            "</analysis>\n\n"
            "## PRIMARY HYPOTHESIS\nTest"
        )
        result = _strip_analysis_block(raw)
        assert "<analysis>" not in result
        assert "## PRIMARY HYPOTHESIS" in result
