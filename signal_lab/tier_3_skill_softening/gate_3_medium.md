# GATE 3 MEDIUM Tier

**Status:** not_started

## Problem

`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\skills\trader_expert.md:59-61`:

> - MEDIUM: 2+ confirming + SVI not in adverse regime (not TRENDING_{opposite} and not DRIFT_{opposite}) + dynamics confirming + at least one supporting frame at SESSION or STRUCTURAL horizon.

The "dynamics confirming" conjunct is the brittle one. Stacking/pulling events are intermittent; they fire when there's active stack/pull activity at the level. Many otherwise-valid setups occur in *between* stack/pull bursts. When `dynamics` is silent, MEDIUM is locked out and the model collapses to NO_SIGNAL or to a HIGH attempt it can't justify.

## Scope

Demote "dynamics confirming" from a **hard conjunct** to a **soft warning**: if dynamics is silent (no recent stack/pull events), MEDIUM still emits but the model must note "dynamics silent — confirmation reliance on {SVI, absorption, delta, ...}".

## Proposed edit

Replace lines 59-61 with:

```
- MEDIUM: 2+ confirming
  + SVI not in adverse regime (not TRENDING_{opposite} and not DRIFT_{opposite})
  + at least one supporting frame at SESSION or STRUCTURAL horizon
  + (dynamics confirming OR dynamics silent with an explicit note).
  If dynamics is silent, the analysis block must explicitly state "dynamics
  silent — confirmation rests on {list other frameworks}" and at least one
  of the other 2+ frameworks must be at SESSION or STRUCTURAL horizon (already
  required by the SESSION/STRUCTURAL conjunct).
```

The discriminator vs the current behavior: instead of requiring an active dynamics event, we require an *acknowledgement* when it's silent. This forces the model to think about whether the silence matters, rather than silently NO_SIGNAL-ing.

## Files touched

- Modified: `skills/trader_expert.md` GATE 3 MEDIUM line
- Modified: `tests/ai/test_micro_skill_contract.py` — adjust MEDIUM contract test
- New: `tests/ai/test_gate_3_medium_dynamics_silent.py` — assert silent-dynamics acknowledgement clause is present

## Tests

- `test_gate_3_medium_two_plus_frameworks_still_required` — preserved
- `test_gate_3_medium_svi_adverse_still_blocks` — preserved
- `test_gate_3_medium_session_or_structural_still_required` — preserved
- `test_gate_3_medium_dynamics_silent_path_present` — new clause appears
- `test_gate_3_medium_dynamics_silent_requires_acknowledgement` — new clause requires the "dynamics silent — confirmation rests on …" wording

## Definition of Done

1. Skill edit lands; contract tests pass.
2. After 5+ trading days of measurement, MEDIUM emissions tagged "dynamics silent" appear and the `GATE_3` bin of the gate histogram shrinks for the "dynamics absent" sub-reason.
3. Quality of MEDIUM-with-silent-dynamics signals is within ±5% win-rate of MEDIUM-with-dynamics-confirming signals over the measurement window.

## Dependencies

- Tier 1 instrumentation for measurement.
- Independent of other Tier 3 items.

## Risk

- If dynamics is silent because the indicator is genuinely uninformative (e.g. low-liquidity Asia session), the acknowledgement may become a rubber-stamp. Mitigation: the regression test in Tier 5 watches MEDIUM signal quality and would catch a drift down.

## Status notes

_Update this section as work progresses._
