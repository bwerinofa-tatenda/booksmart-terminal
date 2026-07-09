# GATE 6 Target Sourcing

**Status:** not_started

## Problem

`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\skills\trader_expert.md:135-139`:

> GATE 6 — TARGET SOURCING
> - T1, T2, T3 must each cite a `Liquidity Targets` row or an options call/put wall. State the source explicitly.
> - Targets pulled from intuition or round numbers are invalid.
> - If no Liquidity Targets exist in the proposed direction: NO SIGNAL.

This collapses mid-range setups to NO_SIGNAL even when the setup is otherwise valid. Heatmap cluster density varies; some sessions, all clusters sit behind the entry, leaving the proposed direction "empty" — even though ATR-projected or prior-swing targets would be reasonable.

This gate is the most arbitrary single point of NO_SIGNAL — failing on target sourcing for an otherwise valid trade is a worse outcome than emitting with cautious target sourcing.

## Scope

Hierarchical target sourcing: T1 must still cite a heatmap or options-wall source. T2 and T3 may use secondary sources when no heatmap target exists in the direction, with the source explicitly labelled.

## Proposed edit

Replace lines 135-139 with:

```
GATE 6 — TARGET SOURCING
- T1: must cite a Liquidity Targets row, an options call/put wall, or a HELD absorption price. State the source.
- T2: prefer a Liquidity Targets row or options wall. If none exists in the proposed direction, may use one of:
    - Prior-session swing high/low (label: "source: prior_swing_<date>_<value>")
    - ATR-projected target at 1.5× ATR from entry (label: "source: ATR-projection_1.5x")
  State the source explicitly. Round-number targets remain invalid.
- T3: same secondary-source rules as T2; or may be omitted at LOW confidence.
- If no T1 source exists in the proposed direction (no heatmap target, no options wall, no HELD absorption): NO SIGNAL.
```

The core constraint — T1 must have a structural source — is preserved. The release valve is on T2/T3 only.

## Files touched

- Modified: `skills/trader_expert.md` GATE 6
- Modified: `tests/ai/test_micro_skill_contract.py` — adjust GATE 6 contract test if any assertions key on exact wording
- New: `tests/ai/test_gate_6_secondary_sources.py` — assert the secondary-source list is present, T1 still requires structural source

## Tests

- `test_gate_6_t1_still_requires_structural` — T1 mandates heatmap/options/absorption
- `test_gate_6_t2_secondary_sources_present` — prior_swing and ATR-projection are listed
- `test_gate_6_round_numbers_still_invalid` — round-number language preserved
- `test_gate_6_no_t1_source_no_signal` — preserved hard NO_SIGNAL when no T1 source exists

## Definition of Done

1. Skill edit lands; contract tests pass.
2. After 5+ trading days of measurement, the `GATE_6` bin of the gate histogram shrinks meaningfully (≥ 50% reduction in `failed_gate=GATE_6` attempts).
3. Newly-emitted signals attributable to this change have valid T2/T3 sourcing (manual spot check on first 10).
4. Quality review shows no degradation.

## Dependencies

- Tier 1 instrumentation for measurement.
- Independent of other Tier 3 items.

## Risk

- Operators or the model might rationalise any T2/T3 as "ATR-projection". Mitigation: the secondary sources must include their numeric value in the label (e.g. `source: ATR-projection_1.5x_at_3372.50`); contract tests can enforce the format.

## Status notes

_Update this section as work progresses._
