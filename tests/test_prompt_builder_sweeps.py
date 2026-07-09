from booksmart.ai.prompt_builder import PromptBuilder


_SWEEP_CONTEXT = {
    "absorption_sweeps": [
        {
            "instrument": "GCM6",
            "timestamp": "2026-05-15T08:00:00+00:00",
            "price_level": 3348.0,
            "volume": 200,
            "side": "SELL",
            "time_window_ms": 30000,
            "aggressor_trades": 15,
            "detection_method": "IMPACT",
            "price_impact": 3.5,
            "volume_delta_ratio": 0.82,
        }
    ],
    "_freshness_meta": {
        "absorption_sweeps": {"freshness": "live", "coverage_complete": True},
    },
}


def test_format_context_sections_includes_sweep_xml():
    pb = PromptBuilder()
    output = pb._format_context_sections(_SWEEP_CONTEXT)

    assert "<absorption_sweeps" in output
    assert 'freshness="live"' in output
    assert "IMPACT" in output
    assert "3348.0" in output


def test_format_context_sections_omits_sweeps_when_empty():
    pb = PromptBuilder()
    output = pb._format_context_sections({"absorption_sweeps": [], "_freshness_meta": {}})

    assert "<absorption_sweeps" not in output


def test_decision_relevance_includes_sweep():
    ctx = {
        "absorption_sweeps": [
            {
                "detection_method": "RATIO",
                "price_level": 3352.0,
                "side": "BUY",
                "volume": 150,
            }
        ],
    }
    output = PromptBuilder._format_decision_relevance(ctx)

    assert "Sweep" in output
    assert "RATIO" in output
    assert "3352.00" in output


def test_decision_relevance_no_sweep_when_empty():
    output = PromptBuilder._format_decision_relevance({"absorption_sweeps": []})

    assert "Sweep" not in output
