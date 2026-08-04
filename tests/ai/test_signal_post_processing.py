"""Tests for <analysis> block stripping in signal post-processing."""

from booksmart.ai.orchestrator import AIOrchestrator, _strip_analysis_block


class TestSignalAnalysisStripping:
    """Verify that <analysis> blocks are stripped from signal output."""

    def test_strips_gate_audit_from_signal(self):
        raw = (
            "<analysis>\n"
            "GATE 1 MACRO: bias BULLISH at 0.55. Proposed LONG -> aligned. PASS.\n"
            "GATE 2 PERSISTENCE: 4 HELD over 12 min. PASS.\n"
            "GATE 3 FRAMEWORKS: 5 confirming. PASS.\n"
            "GATE 4 ADVERSE-FLOW: No adverse. PASS.\n"
            "GATE 5 STOP HUNT: Iceberg defending. PASS.\n"
            "GATE 6 TARGETS: All sourced. PASS.\n"
            "GATE 7 INVALIDATION: 4 template-compliant. PASS.\n"
            "GATE 8 RED TEAM: SHORT needs CPI catalyst. Proceed LONG.\n"
            "</analysis>\n\n"
            "SIGNAL TYPE: LONG\n"
            "CONFIDENCE: HIGH\n\n"
            "PERSISTENCE EVIDENCE: 4 HELD absorptions at 2345 over 12 min.\n"
            "RED-TEAM SUMMARY: CPI in 47 min could break 2345.\n\n"
            "Entry Zone: 2345.20 - 2346.00"
        )
        result = _strip_analysis_block(raw)
        assert "<analysis>" not in result
        assert "GATE 1" not in result
        assert "SIGNAL TYPE: LONG" in result
        assert "PERSISTENCE EVIDENCE" in result
        assert "RED-TEAM SUMMARY" in result
        assert "Entry Zone: 2345.20" in result

    def test_no_signal_without_analysis(self):
        """NO SIGNAL output may not have an analysis block at all."""
        raw = (
            "SIGNAL TYPE: NO SIGNAL\n\n"
            "Frameworks missing: SVI in TRENDING_SHORT opposing proposed LONG. "
            "Delta alignment conflicted (2/4 TFs)."
        )
        result = _strip_analysis_block(raw)
        assert result == raw.strip()

    def test_strips_analysis_preserves_signal_structure(self):
        raw = (
            "<analysis>\n"
            "Quick check: GATE 4b exhaustion not triggered.\n"
            "</analysis>\n\n"
            "SIGNAL TYPE: SHORT\n"
            "CONFIDENCE: MEDIUM\n\n"
            "PERSISTENCE EVIDENCE: Program regime SELL since 14 min ago.\n"
            "RED-TEAM SUMMARY: HELD absorption at 2340 may hold.\n\n"
            "Entry Zone: 2342.00 - 2343.00\n"
            "Stop Loss: 2345.00 (above key level)\n"
            "Targets:\n"
            "  T1: 2338.00 (heatmap target)\n"
            "  T2: 2334.00 (void edge)\n"
            "  T3: 2330.00 (put wall)"
        )
        result = _strip_analysis_block(raw)
        assert "SIGNAL TYPE: SHORT" in result
        assert "T1: 2338.00" in result
        assert "T3: 2330.00" in result
        assert "Quick check" not in result



# Mechanical geometry is the sole author of stop_loss/targets, so a directional
# parse needs a live price and a level to anchor on; an empty context correctly
# yields NO_SIGNAL. This is the minimal GC-shaped context that lets the parse
# tests below measure what they are about.
def _geo_ctx(price: float) -> dict:
    return {
        "instrument": "GCZ6:COMEX",
        "delta": {"last_price": price},
        "volume_profile": {
            "value_area_high": price + 0.3,
            "value_area_low": price - 0.3,
        },
    }


class TestSignalParsing:
    def test_parses_explicit_signal_type_and_confidence_lines_only(self):
        orchestrator = object.__new__(AIOrchestrator)
        text = (
            "SIGNAL TYPE: LONG\n"
            "CONFIDENCE: MEDIUM\n\n"
            "PERSISTENCE EVIDENCE: SVI signed_pressure_short remains positive.\n"
            "RED-TEAM SUMMARY: SVI flow_regime flips to TRENDING_SHORT would invalidate.\n"
            "Invalidation if:\n"
            "- SVI flow_regime flips to TRENDING_SHORT against trade direction\n"
            "- HIGH-impact CPI invalidates setup if price closes below 2345"
        )

        signal = orchestrator._parse_signal_response(text, _geo_ctx(2345.0))

        assert signal["signal_type"] == "LONG"
        assert signal["confidence"] == "MEDIUM"

    def test_no_signal_does_not_become_long_from_reasoning_text(self):
        orchestrator = object.__new__(AIOrchestrator)
        text = (
            "SIGNAL TYPE: NO SIGNAL\n\n"
            "Frameworks missing: SVI in TRENDING_SHORT opposing proposed LONG. "
            "HIGH impact event risk prevents entry."
        )

        signal = orchestrator._parse_signal_response(text, {})

        assert signal["signal_type"] == "NO_SIGNAL"
        assert signal["confidence"] == "LOW"

    def test_explicit_low_confidence_is_marked_explicit(self):
        orchestrator = object.__new__(AIOrchestrator)
        text = "SIGNAL TYPE: LONG\nCONFIDENCE: LOW\nEntry Zone: 3350.0\n"

        signal = orchestrator._parse_signal_response(text, _geo_ctx(3350.0))

        assert signal["signal_type"] == "LONG"
        assert signal["confidence"] == "LOW"
        assert signal["confidence_explicit"] is True

    def test_missing_confidence_defaults_low_but_not_explicit(self):
        """A directional signal omitting its CONFIDENCE line defaults to LOW but
        is NOT marked explicit, so the LOW-broadcast gate won't suppress it."""
        orchestrator = object.__new__(AIOrchestrator)
        text = "SIGNAL TYPE: LONG\nEntry Zone: 3350.0\n"

        signal = orchestrator._parse_signal_response(text, {})

        assert signal["confidence"] == "LOW"
        assert signal["confidence_explicit"] is False
