"""Smoke tests for the SignalJudge eval harness.

Validates that:
- The judge correctly scores well-formed signals
- The judge handles malformed responses gracefully
- Score parsing works for the signal-specific axes
- Report formatting produces valid output

Uses a stub AI provider so no real API calls are made.
"""

from __future__ import annotations



from booksmart.ai.eval import (
    SIGNAL_AXES,
    AxisScore,
    SignalJudge,
    JudgeResult,
    _parse_judge_response,
    format_eval_report,
)
from booksmart.ai.providers import AIResponse, ProviderManager


# ── Sample data ─────────────────────────────────────────────────────────────

SAMPLE_SIGNAL = """\
SIGNAL TYPE: LONG
PERSISTENCE EVIDENCE: SVI ABSORBING regime held for 14 min with signed_pressure_long
+0.31 → +0.38 (increasing). 4 HELD absorptions at 2345 over 12 min.
RED-TEAM SUMMARY: Strongest case against is CPI in 45 min — event risk could
invalidate the absorption-based thesis if data surprises to the downside.

Entry Zone: 2345.50 - 2346.00
Stop Loss: 2343.20 (below put wall at 2340, 23 ticks risk)
T1: 2348.50 (prior break-retest level, 1:1 R:R)
T2: 2351.00 (heatmap void ceiling, 2:1 R:R)
T3: 2354.00 (call wall, 3.3:1 R:R)

Confidence: HIGH

Micro Confirmation:
- SVI ABSORBING with signed_pressure_long +0.38 and persistence_lag1 +0.38
  (self-reinforcing, GATE 4b passed: lead_corr_k +0.22 stable)
- 4 HELD absorptions at 2345 in 12 min (structural bid defense)
- Delta alignment +0.62 across 3 timeframes (institutional accumulation)

Macro Alignment: Upstream bias BULLISH (P=0.55, MEDIUM confidence).
Signal direction aligned. No regime-change trigger needed.

Invalidation:
- SVI flow_regime flips to TRENDING_SELL
- Absorption at 2345 shows BROKEN
- Delta alignment flips to bearish (alignment_score crosses zero)
- Price closes below 2343.00 on 5-minute candle
"""

VALID_JUDGE_RESPONSE = """\
{
  "macro_alignment": {"score": 5, "justification": "Explicitly cites upstream bias and notes alignment."},
  "persistence_evidence": {"score": 5, "justification": "Quotes 14-min SVI persistence and 12-min absorption hold."},
  "framework_confirmation": {"score": 5, "justification": "3 frameworks for HIGH confidence matches tier rules."},
  "target_sourcing": {"score": 4, "justification": "T1 from prior level, T2/T3 from heatmap/options. T1 could cite source more explicitly."},
  "invalidation_specificity": {"score": 5, "justification": "All conditions match template vocabulary exactly."},
  "adverse_flow_awareness": {"score": 4, "justification": "SVI addressed but void analysis on stop side not explicit."},
  "exhaustion_awareness": {"score": 5, "justification": "GATE 4b explicitly passed with lead_corr_k evidence."}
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


def _build_judge(response_text: str) -> tuple[SignalJudge, _StubProvider]:
    """Build a SignalJudge with a stub provider."""
    stub = _StubProvider(response_text)
    providers = ProviderManager(default="stub")
    providers.register("stub", stub)
    judge = SignalJudge(providers, judge_provider="stub", judge_model="stub-model")
    return judge, stub


# ── Tests ────────────────────────────────────────────────────────────────────


async def test_signal_judge_scores_valid():
    """Judge should return 7 axis scores for a well-formed signal."""
    judge, stub = _build_judge(VALID_JUDGE_RESPONSE)
    result = await judge.score(SAMPLE_SIGNAL)

    assert result.error is None
    assert len(result.axis_scores) == 7
    assert all(1 <= a.score <= 5 for a in result.axis_scores)
    assert result.mean_score > 4.0
    assert stub.calls == 1


async def test_signal_judge_scores_dict():
    """scores_dict should return axis -> score mapping."""
    judge, _ = _build_judge(VALID_JUDGE_RESPONSE)
    result = await judge.score(SAMPLE_SIGNAL)

    d = result.scores_dict
    assert d["macro_alignment"] == 5
    assert d["target_sourcing"] == 4
    assert d["exhaustion_awareness"] == 5


async def test_signal_judge_passes_threshold():
    """High-quality signal should pass the 4.2 threshold."""
    judge, _ = _build_judge(VALID_JUDGE_RESPONSE)
    result = await judge.score(SAMPLE_SIGNAL)
    # Mean of [5,5,5,4,5,4,5] = 4.714
    assert result.passes_threshold(4.2)
    assert result.passes_threshold(4.7)


async def test_signal_judge_handles_error():
    """Judge should return error result on provider failure."""
    providers = ProviderManager(default="stub")

    class _FailProvider:
        def is_available(self) -> bool:
            return True

        async def generate(self, *args, **kwargs):
            raise ConnectionError("timeout")

    providers.register("stub", _FailProvider())
    judge = SignalJudge(providers, judge_provider="stub", judge_model="stub-model")

    result = await judge.score(SAMPLE_SIGNAL)
    assert result.error is not None
    assert "timeout" in result.error


async def test_signal_judge_batch():
    """score_batch processes multiple signals."""
    judge, stub = _build_judge(VALID_JUDGE_RESPONSE)
    results = await judge.score_batch([SAMPLE_SIGNAL] * 3)

    assert len(results) == 3
    assert all(r.error is None for r in results)
    assert stub.calls == 3


def test_signal_parse_all_axes():
    """All 7 signal axes should be parsed correctly."""
    scores = _parse_judge_response(VALID_JUDGE_RESPONSE, SIGNAL_AXES)
    assert len(scores) == 7
    axes_found = {s.axis for s in scores}
    assert axes_found == set(SIGNAL_AXES)


def test_signal_report_format():
    """format_eval_report with signal axes should produce valid output."""
    scores = [
        AxisScore(axis=ax, score=4, justification="ok") for ax in SIGNAL_AXES
    ]
    results = [JudgeResult(axis_scores=scores)]
    report = format_eval_report(results, axes=SIGNAL_AXES, title="Signal Test")
    assert "Signal Test" in report
    assert "macro_alignment" in report
    assert "4.00" in report
