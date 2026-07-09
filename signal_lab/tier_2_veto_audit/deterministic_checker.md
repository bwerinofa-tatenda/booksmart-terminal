# Deterministic Veto Checker

**Status:** not_started

## Problem

The current veto pass at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\ai\orchestrator.py:678-741` is a **second LLM call** (DeepSeek) per emitted LONG/SHORT signal. Costs:

- Latency: 200–800ms typical, adding to per-signal cycle time
- Tokens: ~500 tokens per call
- Determinism: the same input can produce slightly different VETO/PASS verdicts on retries
- Auditability: VETO reasons are free-form prose — hard to histogram, hard to debug

Most of the veto's actual criteria are already structured: "are there 3+ confirming frameworks?", "is the stop at a structurally meaningful level?", "imminent calendar event?". These can be deterministically extracted from the signal output and the context dict that produced it.

## Scope

Replace the LLM-based `_veto_signal` with a deterministic parse-and-check function. Keep the LLM only as a fallback for the one criterion that genuinely needs natural-language reasoning ("could the opposite case be stronger given current regime?"), and that fallback should be optional.

## Proposed contract

```python
def _veto_signal_deterministic(
    self,
    signal: dict,
    context: dict,
) -> str | None:
    """Returns veto reason if signal fails any deterministic check, else None."""
    # 1. Framework count check (confidence-adjusted)
    confirming = _count_confirming_frameworks(signal["raw_response"])
    confidence = signal["confidence"]
    required = {"HIGH": 3, "MEDIUM": 2, "LOW": 1}[confidence]
    if confirming < required:
        return f"insufficient_frameworks: {confirming} < required {required} for {confidence}"

    # 2. Stop loss structural check
    if not _stop_at_structural_level(signal["stop_loss"], context):
        return "stop_not_at_structural_level"

    # 3. Exhaustion check (skill's GATE 4b inputs)
    if signal.get("signal_type") in ("LONG", "SHORT"):
        svi = context.get("svi", {})
        if _exhaustion_signature_present(svi, signal["signal_type"]):
            if not _has_continuation_confirmation(context, signal["signal_type"]):
                return "exhaustion_signature_without_continuation_confirm"

    # 4. Imminent calendar event check
    calendar = context.get("calendar", {})
    if _has_imminent_high_impact_event(calendar, minutes=30):
        return "imminent_high_impact_event_within_30m"

    return None  # PASS
```

The helper functions live in `src/booksmart/signals/veto.py` and are unit-tested in isolation.

## Files touched

- New: `src/booksmart/signals/veto.py` — pure functions for the four deterministic checks
- Modified: `src/booksmart/ai/orchestrator.py` — replace `_veto_signal` body with the deterministic checker; keep the LLM path behind a fallback flag (`AI_VETO_LLM_FALLBACK=true`, default false)
- Modified: `tests/ai/test_signal_veto.py` — replace LLM-stubbed tests with deterministic-input tests
- New: `tests/signals/test_veto_helpers.py` — unit tests for `_count_confirming_frameworks`, `_stop_at_structural_level`, `_exhaustion_signature_present`, `_has_continuation_confirmation`, `_has_imminent_high_impact_event`

## Tests

For each helper, table-driven tests covering:

- `_count_confirming_frameworks` — recognises the "Micro Confirmation" 3-5 bullet block; counts unique frameworks; tolerates abbreviations
- `_stop_at_structural_level` — accepts stop within N ticks of any key-level / absorption / iceberg price; rejects stops at round numbers absent structural backing
- `_exhaustion_signature_present` — true when SVI is TRENDING_* AND ≥2 degradation signals (run_length, persistence_lag1, lead_corr_k, bucket_duration_seconds) trip thresholds; false otherwise
- `_has_continuation_confirmation` — checks the cross-indicator continuation list from GATE 4b
- `_has_imminent_high_impact_event` — checks Forex Factory calendar for HIGH-impact events within window

## Definition of Done

1. Deterministic checker implements all four criteria with 100% test coverage on each helper.
2. Median per-signal latency drops by ≥150ms.
3. Token cost on the signal cycle drops by ~500 tokens per emitted signal.
4. Tier 1 measurement after one trading week shows VETO rate within ±2pp of pre-change baseline (we are replacing the mechanism, not the threshold; behaviour should be roughly equivalent).
5. If VETO rate moves more than 2pp, that's a bug — investigate before declaring DoD met.

## Dependencies

- Should ship after `veto_criteria_alignment.md` has been measured, so we know what the correct threshold is *before* freezing it into code.
- Requires Tier 1 instrumentation for the post-change measurement.

## Risk

- Deterministic checkers may miss subtle regime calls that the LLM caught. Mitigation: keep the LLM fallback path behind a flag for one release cycle; if no quality regression appears, remove it.
- Stop-loss structural check depends on the context dict layout — if `heatmap_key_levels` keys change, the checker silently mis-classifies. Mitigation: snapshot-test the context-key contract.

## Status notes

_Update this section as work progresses._
