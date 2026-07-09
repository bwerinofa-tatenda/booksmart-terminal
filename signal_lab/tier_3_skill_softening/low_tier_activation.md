# LOW Tier Activation

**Status:** implemented (branch `low-tier-activation-2026-06-14`; UNMERGED/UNDEPLOYED). Skill GATE 3 + Conviction Tiers + Output Format + new "## LOW Tier Emission Profile" landed; `format_signal` LOW treatment + `AI_BROADCAST_LOW_SIGNALS` gate (ships dark, default OFF); confidence-adjusted veto shipped alongside (the prerequisite — see `../tier_2_veto_audit/veto_criteria_alignment.md`). Deviations: text `LOW SIGNAL` prefix instead of `LOW │` box-char (plain-text Telegram rule); flag defaults OFF not `true` (controlled rollout — so DoD #3/#4 require setting the env to begin the measurement week).

## Problem

`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\ai\orchestrator.py:783` already defaults to `"confidence": "LOW"` in the parser. The downstream code accepts LOW. But the skill (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\skills\trader_expert.md`) never instructs the model to **emit** LOW — only HIGH and MEDIUM are documented in the Output Format and GATE 3.

Net effect: there is an entire confidence tier the system supports structurally but never uses. Every marginal setup that doesn't quite earn MEDIUM gets discarded as NO_SIGNAL instead of surfaced as LOW.

## Scope

Activate the LOW tier as a deliberate emission channel for marginal-but-actionable setups. Document its requirements, risk profile, and Telegram broadcast styling so operators can distinguish LOW from MEDIUM/HIGH at a glance.

## Proposed LOW tier definition

Add to `skills/trader_expert.md` GATE 3 section:

```
- LOW: 1 confirming framework at SESSION or STRUCTURAL horizon
  AND entry within 2 ticks of a STRUCTURAL key level (heatmap key level
  with persistence_pct >= 0.5, HELD absorption price, or iceberg location)
  AND stop at the key level itself (no wide stops; max 5-tick stop distance)
  AND SVI not in TRENDING_{opposite} or DRIFT_{opposite}.
  No T3 required (T1 + T2 sufficient).
```

Add to Output Format:

```
SIGNAL TYPE: LONG / SHORT / NO SIGNAL
CONFIDENCE: HIGH / MEDIUM / LOW
```

Add to a new "## LOW Tier Emission Profile" section explaining:

- LOW emissions are exploratory by design; size should be half of MEDIUM
- Stop is the key level, not an ATR multiple
- Invalidation must be the level breaking (BROKEN absorption, close beyond level)
- No averaging in on LOW signals
- LOW emissions still must pass GATE 4 (adverse flow), GATE 5 (stop hunt), GATE 6 (target sourcing — but T2 is the last required target), GATE 7 (invalidation specificity)

## Telegram broadcast styling

LOW signals get a visually distinct prefix in the Telegram broadcast, e.g. `LOW │ LONG GCM6`, and explicit "exploratory — half size" text in the body. Code change is in `src/booksmart/telegram/formatters.py::format_signal`.

## Files touched

- Modified: `skills/trader_expert.md` — add LOW tier definition to GATE 3, Output Format, and a new "## LOW Tier Emission Profile" section
- Modified: `src/booksmart/telegram/formatters.py::format_signal` — distinct visual treatment for `confidence == "LOW"`
- Modified: `tests/ai/test_micro_skill_contract.py` — add LOW-tier presence assertions
- Modified: `tests/test_telegram_formatters.py` — add LOW-tier rendering test
- Modified: `tests/ai/test_signal_post_processing.py` — accept LOW as a valid confidence (it may already; verify)

## Tests

- `test_low_tier_present_in_gate_3` — GATE 3 mentions LOW with the four required conjuncts
- `test_low_tier_output_format` — Output Format lists `LOW` as a valid CONFIDENCE value
- `test_low_emission_profile_section` — `## LOW Tier Emission Profile` exists with size guidance
- `test_format_signal_low_visual_treatment` — LOW signal renders with `LOW │` prefix and exploratory note
- `test_orchestrator_accepts_low_confidence` — `generate_signal` returns a saved signal when model emits LOW

## Definition of Done

1. Skill edits land; contract tests pass.
2. Telegram formatter visually distinguishes LOW.
3. At least one LOW emission appears during a measurement week.
4. Operators confirm LOW emissions read as exploratory, not as primary signals.

## Dependencies

- Strongly recommended to ship `uncertainty_defaults.md` AFTER this item, because that item depends on LOW being a real emission target.

## Risk

- LOW signals might overwhelm the Telegram thread volume. Mitigation: gate LOW-tier broadcasts on a config flag (`AI_BROADCAST_LOW_SIGNALS=true`) so operators can disable them quickly if noisy.
- Operators might trade LOW as full-size by mistake. Mitigation: explicit visual treatment + "half size" text in every LOW broadcast.

## Status notes

_Update this section as work progresses._
