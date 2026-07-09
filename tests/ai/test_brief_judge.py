"""Smoke tests for the BriefJudge eval harness.

Validates that:
- The judge correctly scores well-formed briefs
- The judge handles malformed responses gracefully
- Score parsing works for edge cases
- Report formatting produces valid output

Uses a stub AI provider so no real API calls are made.
"""

from __future__ import annotations



import pytest

from booksmart.ai.eval import (
    BRIEF_AXES,
    AxisScore,
    BriefJudge,
    JudgeResult,
    _parse_judge_response,
    format_eval_report,
)
from booksmart.ai.providers import AIResponse, ProviderManager


# ── Sample data ─────────────────────────────────────────────────────────────

SAMPLE_BRIEF = """\
## PRIMARY HYPOTHESIS
MMs defending 2345 into pre-CPI compression; informed bid absorbing while
range tightens.
Confidence: MEDIUM · Probability: 0.55

## ALTERNATIVE HYPOTHESES
- CPI catalyst breaks 2345, cascades through void to 2354 - P: 0.25
- 2345 absorption is stop-hunt magnet - P: 0.10

## KEY EVIDENCE
- SVI ABSORBING (signed_pressure_long +0.31, persistence_lag1 +0.38)
- Positive GEX with put wall 2340 / call wall 2360
- 4 HELD absorptions at 2345 in 12 min

## KEY LEVELS & TRIGGERS
- Support: 2345 (4 HELD absorptions, persistence > 12 min)
- Resistance: 2354 (void ceiling)
- Trigger: BROKEN absorption at 2345 → regime shift

## ACTION WINDOW
Next 45 min until CPI release. Trigger: SVI flow_regime flip to TRENDING_SELL.
"""

VALID_JUDGE_RESPONSE = """\
{
  "regime_accuracy": {"score": 4, "justification": "Correctly identifies mean-reverting regime with GEX support."},
  "evidence_specificity": {"score": 5, "justification": "All bullets cite specific metrics from two indicator families."},
  "probability_calibration": {"score": 4, "justification": "Non-round probabilities that sum to 0.90, leaving room for tail."},
  "intent_inference": {"score": 5, "justification": "Names defending and absorbing as participant intents."},
  "action_window_precision": {"score": 4, "justification": "Time-bounded with specific SVI trigger."},
  "blind_spot_acknowledgment": {"score": 3, "justification": "No explicit mention of data staleness."}
}
"""


# ── Helpers ──────────────────────────────────────────────────────────────────


class _StubProvider:
    """Stub provider that returns a fixed response."""

    def __init__(self, response_text: str) -> None:
        self._response = response_text
        self.calls = 0

    def is_available(self) -> bool:
        return True

    async def generate(self, system, user, **kwargs) -> AIResponse:
        self.calls += 1
        return AIResponse(
            text=self._response,
            provider="stub",
            model="stub-model",
            prompt_tokens=100,
            completion_tokens=50,
            total_tokens=150,
            latency_ms=10.0,
        )


def _build_judge(response_text: str) -> tuple[BriefJudge, _StubProvider]:
    """Build a BriefJudge with a stub provider."""
    stub = _StubProvider(response_text)
    providers = ProviderManager(default="stub")
    providers.register("stub", stub)
    judge = BriefJudge(providers, judge_provider="stub", judge_model="stub-model")
    return judge, stub


# ── Tests ────────────────────────────────────────────────────────────────────


async def test_judge_scores_valid_brief():
    """Judge should return axis scores for a well-formed brief."""
    judge, stub = _build_judge(VALID_JUDGE_RESPONSE)
    result = await judge.score(SAMPLE_BRIEF)

    assert result.error is None
    assert len(result.axis_scores) == 6
    assert all(1 <= a.score <= 5 for a in result.axis_scores)
    assert result.mean_score > 0
    assert stub.calls == 1


async def test_judge_scores_dict():
    """scores_dict should return axis -> score mapping."""
    judge, _ = _build_judge(VALID_JUDGE_RESPONSE)
    result = await judge.score(SAMPLE_BRIEF)

    d = result.scores_dict
    assert d["regime_accuracy"] == 4
    assert d["evidence_specificity"] == 5
    assert d["blind_spot_acknowledgment"] == 3


async def test_judge_passes_threshold():
    """passes_threshold checks mean score against 4.2."""
    # Mean of [4,5,4,5,4,3] = 4.167 → below 4.2
    judge, _ = _build_judge(VALID_JUDGE_RESPONSE)
    result = await judge.score(SAMPLE_BRIEF)
    assert not result.passes_threshold(4.2)
    assert result.passes_threshold(4.0)


async def test_judge_handles_markdown_fences():
    """Judge should parse JSON even when wrapped in markdown code fences."""
    fenced = f"```json\n{VALID_JUDGE_RESPONSE}\n```"
    judge, _ = _build_judge(fenced)
    result = await judge.score(SAMPLE_BRIEF)
    assert result.error is None
    assert len(result.axis_scores) == 6


async def test_judge_handles_provider_error():
    """Judge should return error result when provider fails."""
    providers = ProviderManager(default="stub")

    class _FailProvider:
        def is_available(self) -> bool:
            return True

        async def generate(self, *args, **kwargs):
            raise RuntimeError("API down")

    providers.register("stub", _FailProvider())
    judge = BriefJudge(providers, judge_provider="stub", judge_model="stub-model")

    result = await judge.score(SAMPLE_BRIEF)
    assert result.error is not None
    assert "API down" in result.error


def test_parse_judge_response_valid():
    """_parse_judge_response handles well-formed JSON."""
    scores = _parse_judge_response(VALID_JUDGE_RESPONSE, BRIEF_AXES)
    assert len(scores) == 6
    assert scores[0].axis == "regime_accuracy"
    assert scores[0].score == 4


def test_parse_judge_response_clamps_scores():
    """Scores outside 1-5 should be clamped."""
    bad_json = '{"regime_accuracy": {"score": 0, "justification": "bad"}}'
    scores = _parse_judge_response(bad_json, ["regime_accuracy"])
    assert scores[0].score == 1  # Clamped from 0 to 1


def test_parse_judge_response_handles_bare_int():
    """Parser should handle bare integer scores."""
    bare = '{"regime_accuracy": 4}'
    scores = _parse_judge_response(bare, ["regime_accuracy"])
    assert scores[0].score == 4
    assert scores[0].justification == ""


def test_parse_judge_response_rejects_no_json():
    """Parser should raise ValueError when no JSON found."""
    with pytest.raises(ValueError, match="No JSON"):
        _parse_judge_response("I think this brief is great!", ["regime_accuracy"])


async def test_score_batch():
    """score_batch should process multiple briefs sequentially."""
    judge, stub = _build_judge(VALID_JUDGE_RESPONSE)
    results = await judge.score_batch([SAMPLE_BRIEF, SAMPLE_BRIEF, SAMPLE_BRIEF])

    assert len(results) == 3
    assert all(r.error is None for r in results)
    assert stub.calls == 3


def test_format_eval_report():
    """format_eval_report should produce a readable report."""
    scores = [
        AxisScore(axis="regime_accuracy", score=4, justification="good"),
        AxisScore(axis="evidence_specificity", score=5, justification="great"),
    ]
    results = [
        JudgeResult(axis_scores=scores),
        JudgeResult(axis_scores=scores),
    ]
    report = format_eval_report(
        results,
        axes=["regime_accuracy", "evidence_specificity"],
        title="Test Report",
    )
    assert "Test Report" in report
    assert "regime_accuracy" in report
    assert "4.50" in report  # Mean of 4+5


def test_format_eval_report_handles_errors():
    """Report should note error count."""
    results = [
        JudgeResult(error="API failed"),
        JudgeResult(
            axis_scores=[AxisScore(axis="x", score=3, justification="ok")]
        ),
    ]
    report = format_eval_report(results, axes=["x"], title="With Errors")
    assert "Errors: 1" in report
