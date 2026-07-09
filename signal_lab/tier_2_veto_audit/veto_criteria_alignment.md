# Veto Criteria Alignment

**Status:** implemented (branch `low-tier-activation-2026-06-14`; UNMERGED/UNDEPLOYED). `_veto_signal` now takes the proposed signal's `confidence` and applies a tiered dimension threshold (HIGH >= 3 / MEDIUM >= 2 / LOW >= 1 + structural stop); the declared confidence is injected into the veto user prompt. As-built keeps the existing 6-criterion prompt structure (criterion 1 made confidence-adjusted) rather than the full rewrite proposed below — same thresholds. Shipped as the prerequisite for LOW-tier activation (`../tier_3_skill_softening/low_tier_activation.md`).

## Problem

`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\ai\orchestrator.py:696-707` defines the veto prompt criteria:

> 1. Are there at least 3 independent confirming frameworks?
> 2. Does the signal pass the exhaustion check (persistence_lag1 and lead_corr_k not degrading)?
> 3. Is the stop loss at a structurally meaningful level?
> 4. Is there an imminent calendar event that could invalidate?
> 5. Could the opposite case be stronger?

Criterion 1 ("3+ frameworks") is the GATE 3 **HIGH** threshold from `trader_expert.md`. Yet the skill's MEDIUM threshold (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\skills\trader_expert.md:59-61`) allows 2+ frameworks + dynamics-confirming + a SESSION/STRUCTURAL frame.

Net effect: **any MEDIUM signal the skill explicitly allows can be vetoed by criterion 1 alone.** The veto is stricter than the skill it's auditing.

## Scope

Change the veto prompt so its framework-count threshold matches the *confidence level* of the signal being audited, not a global hard "3+".

## Proposed contract

```python
veto_system = (
    "You are a risk-management auditor for gold futures (GC) signals.\n"
    "You will receive a proposed trade signal with its declared confidence.\n"
    "Your job is to steelman the OPPOSITE case ({opposite}).\n\n"
    "Confidence-adjusted criteria:\n"
    "- For HIGH-confidence signals: at least 3 independent confirming frameworks "
    "AND clean exhaustion check.\n"
    "- For MEDIUM-confidence signals: at least 2 independent confirming "
    "frameworks AND clean exhaustion check.\n"
    "- For LOW-confidence signals: at least 1 confirming framework with a "
    "structural stop AND clean exhaustion check.\n\n"
    "Also evaluate:\n"
    "- Stop loss at a structurally meaningful level\n"
    "- No imminent calendar event that invalidates\n"
    "- Could the opposite case be stronger given the declared confidence?\n\n"
    "Output exactly one of:\n"
    "- PASS\n"
    "- VETO: <one-line reason>"
)
```

The orchestrator passes `signal["confidence"]` into the veto user prompt so the auditor knows which threshold to apply.

## Files touched

- Modified: `src/booksmart/ai/orchestrator.py::_veto_signal` — accept the proposed signal's confidence and inject it into the user prompt; widen the veto prompt's criteria to be confidence-adjusted
- Modified: `tests/ai/test_signal_veto.py` — add three new tests:
  - MEDIUM signal with exactly 2 confirming frameworks → veto PASS (was previously VETO)
  - HIGH signal with only 2 confirming frameworks → veto VETO (preserved)
  - LOW signal with 1 confirming framework + structural stop → veto PASS

## Tests

- `test_veto_medium_two_frameworks_pass` — MEDIUM with 2 frameworks no longer vetoed
- `test_veto_high_two_frameworks_veto` — HIGH still demands 3+, so vetoed
- `test_veto_low_single_framework_pass` — LOW tier (post-Tier 3) accepted with 1 framework + structural stop
- `test_veto_low_no_structural_stop_veto` — LOW without structural stop still rejected

## Definition of Done

1. Veto prompt is confidence-adjusted.
2. Tests pass for all three confidence tiers.
3. After ≥ 5 trading days using Tier 1 instrumentation, VETO rate of MEDIUM signals drops at least 30% and quality metrics are unchanged.

## Dependencies

- Tier 1 (`attempt_counter`) for measurement before/after.
- Optional dependency on Tier 3 (`low_tier_activation.md`) — until LOW emit is shipped, the LOW branch of the veto criteria is effectively dead code (the skill never emits LOW). Ship MEDIUM/HIGH branches first; LOW becomes meaningful when Tier 3 ships.

## Risk

If lowering the threshold to 2 frameworks for MEDIUM lets through low-quality signals, the Tier 5 emission-rate regression test will catch it via quality degradation — but quality isn't measured by the regression directly. Operator must spot-check the new MEDIUM emissions during the measurement window.

## Status notes

_Update this section as work progresses._
