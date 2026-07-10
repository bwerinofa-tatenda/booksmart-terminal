"""LLM-judge evaluation harness for macro briefs and micro signals.

Provides ``BriefJudge`` and ``SignalJudge`` classes that score AI outputs
against fixed rubrics using an external LLM (default: DeepSeek).

Usage:
    from booksmart.ai.eval import BriefJudge, SignalJudge

    judge = BriefJudge(provider_manager)
    result = await judge.score(brief_text)
    print(result.mean_score, result.axis_scores)

The rubrics are derived from the strategy document (A.15, B.11).
"""

from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass, field

from .providers import ProviderManager

logger = logging.getLogger(__name__)


# ── Rubric definitions ──────────────────────────────────────────────────────

BRIEF_RUBRIC = """\
Score this market brief 1-5 on each axis. For each axis, output a JSON object
with "score" (integer 1-5) and "justification" (one sentence).

Output a JSON object with exactly these keys:
{
  "regime_accuracy": {"score": N, "justification": "..."},
  "evidence_specificity": {"score": N, "justification": "..."},
  "probability_calibration": {"score": N, "justification": "..."},
  "intent_inference": {"score": N, "justification": "..."},
  "action_window_precision": {"score": N, "justification": "..."},
  "blind_spot_acknowledgment": {"score": N, "justification": "..."}
}

Axis definitions:
- regime_accuracy: Does the brief correctly classify the market regime
  (trending / mean-reverting / fragile / contested) with supporting data?
- evidence_specificity: Does KEY EVIDENCE cite specific metrics and reference
  at least two indicator families per bullet?
- probability_calibration: Are probabilities mechanically constructed (not
  round numbers, spread is reasonable, sum <= 1.0)?
- intent_inference: Does the brief name what participants are TRYING to do
  (defending, accumulating, distributing), not just direction?
- action_window_precision: Is ACTION WINDOW time-bounded with a specific
  observable trigger (falsifiable)?
- blind_spot_acknowledgment: Does the brief surface the weakest data point
  or stale source in the confidence qualifier?

Output ONLY the JSON object. No markdown fences, no preamble."""


SIGNAL_RUBRIC = """\
Score this signal proposal 1-5 on each axis. For each axis, output a JSON
object with "score" (integer 1-5) and "justification" (one sentence).

Output a JSON object with exactly these keys:
{
  "macro_alignment": {"score": N, "justification": "..."},
  "persistence_evidence": {"score": N, "justification": "..."},
  "framework_confirmation": {"score": N, "justification": "..."},
  "target_sourcing": {"score": N, "justification": "..."},
  "invalidation_specificity": {"score": N, "justification": "..."},
  "adverse_flow_awareness": {"score": N, "justification": "..."},
  "exhaustion_awareness": {"score": N, "justification": "..."}
}

Axis definitions:
- macro_alignment: Respects upstream macro bias or cites a valid
  regime-change trigger when opposing it.
- persistence_evidence: Quotes specific data establishing 10+ minute
  pattern persistence (not just a single snapshot).
- framework_confirmation: Confirmation count matches the stated confidence
  tier (HIGH = 3+, MEDIUM = 2+).
- target_sourcing: Targets (T1..Tn, a ladder that may extend beyond T3) are
  sourced from Liquidity Targets, options walls, or heatmap key levels — not
  round numbers. Reward block-backed (Tier-A) sourcing where a target sits at
  a large resting order, the stated tier and source per target, and
  front-of-wall placement (the price is set in front of the wall, not on it).
- invalidation_specificity: Each invalidation condition is a single
  measurable observable (matches template vocabulary).
- adverse_flow_awareness: SVI flow_regime (including DRIFT_* directional
  but unconfirmed, and ABSORBING one-sided pressure absorbed at a level),
  signed_pressure_*, and voids on the stop side are considered explicitly.
- exhaustion_awareness: For TRENDING_* continuation trades, GATE 4b is
  addressed with cross-indicator evidence. For reversal trades, exhaustion
  fingerprint is cited as persistence evidence.

Output ONLY the JSON object. No markdown fences, no preamble."""


BRIEF_AXES = [
    "regime_accuracy",
    "evidence_specificity",
    "probability_calibration",
    "intent_inference",
    "action_window_precision",
    "blind_spot_acknowledgment",
]

SIGNAL_AXES = [
    "macro_alignment",
    "persistence_evidence",
    "framework_confirmation",
    "target_sourcing",
    "invalidation_specificity",
    "adverse_flow_awareness",
    "exhaustion_awareness",
]


# ── Result types ────────────────────────────────────────────────────────────


@dataclass(slots=True)
class AxisScore:
    """Score + justification for a single rubric axis."""

    axis: str
    score: int
    justification: str


@dataclass(slots=True)
class JudgeResult:
    """Complete judge output for one brief or signal."""

    axis_scores: list[AxisScore] = field(default_factory=list)
    raw_response: str = ""
    error: str | None = None

    @property
    def mean_score(self) -> float:
        if not self.axis_scores:
            return 0.0
        return sum(a.score for a in self.axis_scores) / len(self.axis_scores)

    @property
    def scores_dict(self) -> dict[str, int]:
        return {a.axis: a.score for a in self.axis_scores}

    def passes_threshold(self, threshold: float = 4.2) -> bool:
        """Return True if mean score meets the quality threshold."""
        return self.mean_score >= threshold


# ── Parsing ─────────────────────────────────────────────────────────────────

_JSON_BLOCK_RE = re.compile(r"\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}", re.DOTALL)


def _parse_judge_response(
    raw: str,
    expected_axes: list[str],
) -> list[AxisScore]:
    """Parse the judge's JSON response into AxisScore objects.

    Tolerant of markdown fences and preamble text.
    """
    # Strip markdown code fences if present
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*\n?", "", cleaned)
        cleaned = re.sub(r"\n?```\s*$", "", cleaned)

    # Find the outermost JSON object
    match = _JSON_BLOCK_RE.search(cleaned)
    if not match:
        raise ValueError(f"No JSON object found in judge response: {raw[:200]}")

    data = json.loads(match.group())
    scores: list[AxisScore] = []

    for axis in expected_axes:
        entry = data.get(axis, {})
        if isinstance(entry, dict):
            score = int(entry.get("score", 0))
            justification = str(entry.get("justification", ""))
        elif isinstance(entry, (int, float)):
            score = int(entry)
            justification = ""
        else:
            score = 0
            justification = f"Unexpected format: {entry}"

        scores.append(AxisScore(axis=axis, score=max(1, min(5, score)), justification=justification))

    return scores


# ── Judge classes ───────────────────────────────────────────────────────────


class BriefJudge:
    """Scores macro briefs against the A.15 rubric.

    Uses an LLM (default: DeepSeek) as the judge model.
    """

    def __init__(
        self,
        provider_manager: ProviderManager,
        *,
        judge_provider: str = "deepseek",
        judge_model: str = "deepseek-v4-pro",
    ) -> None:
        self._providers = provider_manager
        self._judge_provider = judge_provider
        self._judge_model = judge_model

    async def score(self, brief_text: str) -> JudgeResult:
        """Score a single brief against the rubric."""
        from ..products import get_active_product

        system = (
            f"You are an expert evaluator of {get_active_product().prose.noun_hyphen} "
            "macro analysis briefs. "
            "You evaluate briefs against a fixed rubric and output structured JSON scores."
        )
        user = f"{BRIEF_RUBRIC}\n\n## Brief to Evaluate\n\n{brief_text}"

        try:
            response = await self._providers.generate(
                system,
                user,
                preferred_provider=self._judge_provider,
                model=self._judge_model,
                temperature=0.10,
                max_tokens=2048,
            )

            scores = _parse_judge_response(response.text, BRIEF_AXES)
            return JudgeResult(axis_scores=scores, raw_response=response.text)

        except Exception as exc:
            logger.warning("Brief judge failed: %s", exc, exc_info=True)
            return JudgeResult(raw_response="", error=str(exc))

    async def score_batch(
        self,
        briefs: list[str],
    ) -> list[JudgeResult]:
        """Score multiple briefs sequentially."""
        results = []
        for i, brief in enumerate(briefs, 1):
            logger.info("Judging brief %d/%d", i, len(briefs))
            result = await self.score(brief)
            results.append(result)
        return results


class SignalJudge:
    """Scores micro signals against the B.11 rubric.

    Uses an LLM (default: DeepSeek) as the judge model.
    """

    def __init__(
        self,
        provider_manager: ProviderManager,
        *,
        judge_provider: str = "deepseek",
        judge_model: str = "deepseek-v4-pro",
    ) -> None:
        self._providers = provider_manager
        self._judge_provider = judge_provider
        self._judge_model = judge_model

    async def score(self, signal_text: str) -> JudgeResult:
        """Score a single signal against the rubric."""
        from ..products import get_active_product

        system = (
            f"You are an expert evaluator of {get_active_product().prose.noun_hyphen} "
            "trade signals. "
            "You evaluate signal proposals against a fixed rubric and output "
            "structured JSON scores."
        )
        user = f"{SIGNAL_RUBRIC}\n\n## Signal to Evaluate\n\n{signal_text}"

        try:
            response = await self._providers.generate(
                system,
                user,
                preferred_provider=self._judge_provider,
                model=self._judge_model,
                temperature=0.10,
                max_tokens=2048,
            )

            scores = _parse_judge_response(response.text, SIGNAL_AXES)
            return JudgeResult(axis_scores=scores, raw_response=response.text)

        except Exception as exc:
            logger.warning("Signal judge failed: %s", exc, exc_info=True)
            return JudgeResult(raw_response="", error=str(exc))

    async def score_batch(
        self,
        signals: list[str],
    ) -> list[JudgeResult]:
        """Score multiple signals sequentially."""
        results = []
        for i, signal in enumerate(signals, 1):
            logger.info("Judging signal %d/%d", i, len(signals))
            result = await self.score(signal)
            results.append(result)
        return results


# ── Reporting ───────────────────────────────────────────────────────────────


def format_eval_report(
    results: list[JudgeResult],
    *,
    axes: list[str],
    title: str = "Evaluation Report",
) -> str:
    """Format a batch of JudgeResults into a human-readable report."""
    lines = [f"# {title}", f"Total items: {len(results)}", ""]

    # Filter successful results
    valid = [r for r in results if r.error is None and r.axis_scores]
    errors = [r for r in results if r.error is not None]

    if errors:
        lines.append(f"Errors: {len(errors)}")
        lines.append("")

    if not valid:
        lines.append("No valid results to report.")
        return "\n".join(lines)

    # Per-axis stats
    lines.append("## Per-Axis Scores")
    lines.append("")
    lines.append("| Axis | Mean | Min | Max |")
    lines.append("|---|---|---|---|")

    for axis in axes:
        axis_scores = [
            a.score for r in valid for a in r.axis_scores if a.axis == axis
        ]
        if axis_scores:
            mean = sum(axis_scores) / len(axis_scores)
            lines.append(
                f"| {axis} | {mean:.2f} | {min(axis_scores)} | {max(axis_scores)} |"
            )

    # Overall
    means = [r.mean_score for r in valid]
    overall = sum(means) / len(means) if means else 0
    passing = sum(1 for r in valid if r.passes_threshold())
    lines.extend([
        "",
        "## Overall",
        f"- Mean: {overall:.2f}",
        f"- Passing (>= 4.2): {passing}/{len(valid)}",
    ])

    return "\n".join(lines)
