# Uncertainty Defaults

**Status:** not_started

## Problem

`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\skills\trader_expert.md:124-126`:

> Exhaustion is the highest-failure-rate read in the SVI framework because the surface signal is identical to healthy continuation. Be conservative: when uncertain whether the move is continuing or exhausting, NO SIGNAL.

This is the single most aggressive uncertainty default in the skill. Most live microstructure has *some* ambiguity at any moment; "when uncertain → NO_SIGNAL" collapses a wide grey zone to no-emit.

Similar wording at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\skills\trader_expert.md:24`:

> If you cannot find at least one SESSION or STRUCTURAL frame that supports the proposed direction, the answer is NO SIGNAL.

And at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\skills\trader_expert.md:49`:

> Pure TACTICAL or warming-up evidence is noise. If all supporting frames are TACTICAL or WARM, the answer is NO SIGNAL.

These three uncertainty defaults compound.

## Scope

Demote each uncertainty default from hard NO_SIGNAL to a soft confidence cap, paired with a specific invalidation requirement. The model still says NO_SIGNAL in the *truly* ambiguous cases, but ambiguous-but-actionable cases now emit at LOW or MEDIUM with a tighter-than-usual risk profile.

## Proposed edits

### 1. GATE 4b uncertainty (line 124-126)

Replace:
> Be conservative: when uncertain whether the move is continuing or exhausting, NO SIGNAL.

With:
> When uncertain whether the move is continuing or exhausting:
> - **HIGH-confidence draft:** demote to MEDIUM, and require an explicit exhaustion-watch invalidation ("SVI persistence_lag1 drops below 0 against trade direction" or "lead_corr_k decays below {value}").
> - **MEDIUM-confidence draft:** demote to LOW (see `## Output Format`), or NO_SIGNAL if no LOW tier yet.
> - **LOW-confidence draft:** NO_SIGNAL.
>
> NO_SIGNAL is reserved for cases where the exhaustion signature is **active** (≥2 degradation signals AND no continuation cross-indicator), not for cases where it is merely possible.

### 2. Persistence Rule (line 24)

Replace:
> If you cannot find at least one SESSION or STRUCTURAL frame that supports the proposed direction, the answer is NO SIGNAL.

With:
> If you cannot find at least one SESSION or STRUCTURAL frame that supports the proposed direction:
> - **NO_SIGNAL** for HIGH and MEDIUM confidence drafts.
> - **LOW emit allowed** only if (a) at least three TACTICAL frames align, (b) the entry is within 2 ticks of a STRUCTURAL key level acting as support/resistance, and (c) invalidation is at the key level itself (no wide stops).

### 3. GATE 2 TACTICAL/WARM (line 48-49)

Same softening pattern: TACTICAL-only evidence allows LOW emit when entry hugs a STRUCTURAL level, otherwise NO_SIGNAL.

## Files touched

- Modified: `skills/trader_expert.md` — three edits above
- Modified: `tests/ai/test_micro_skill_contract.py` — adjust assertions that key on the old wording while preserving the required tokens (`"NO SIGNAL"`, `"GATE 4b"`, `"exhaustion"`)
- New: `tests/ai/test_uncertainty_softening_present.py` — assert the three new "demote to MEDIUM / LOW" patterns are present

## Tests

- `test_gate_4b_softening_present` — the new HIGH→MEDIUM→LOW demotion language appears
- `test_persistence_rule_softening_present` — LOW emit clause appears with structural-key-level constraint
- `test_gate_2_softening_present` — TACTICAL-only LOW emit clause appears with the same constraint
- Existing contract tests still pass (all hard tokens preserved)

## Definition of Done

1. The three edits land; contract tests pass.
2. After 5+ trading days of measurement, NO_SIGNAL rate falls ≥ 5pp, with the fall composed of:
   - Some attempts moving to LOW emit
   - Some attempts moving to MEDIUM emit
   - No attempts moving to HIGH (we didn't loosen HIGH)
3. Quality review of new LOW/MEDIUM emissions shows no degradation versus prior MEDIUM/HIGH emissions.

## Dependencies

- `low_tier_activation.md` ideally lands first, otherwise the "demote to LOW" branch can't actually emit and falls back to NO_SIGNAL.

## Risk

- Without LOW tier active, the softening is partial — the "demote to MEDIUM" branch still helps but the "demote to LOW" branch is dead. Document this clearly in commit notes.
- Operators may interpret LOW emissions as full-conviction signals. Telegram broadcast must visually distinguish LOW (e.g. `[LOW]` prefix or distinct emoji). That's part of `low_tier_activation.md`, not this item.

## Status notes

_Update this section as work progresses._
