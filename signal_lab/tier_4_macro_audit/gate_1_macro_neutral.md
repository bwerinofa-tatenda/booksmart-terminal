# GATE 1 — Macro NEUTRAL Handling

**Status:** not_started

## Problem

`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\skills\trader_expert.md:31-36`:

```
GATE 1 — MACRO ALIGNMENT
- Quote the upstream macro brief's directional bias.
- If your proposed signal opposes a STRONG macro bias, you must cite a
  regime-change trigger from the data (program reversal + delta flip +
  BROKEN absorption at key level). Otherwise NO SIGNAL.
- If macro is NEUTRAL: only HIGH confidence micro setups proceed.
```

The macro skill (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\skills\market_macro.md:86-88`) requires `PRIMARY >= 0.65` for a HIGH macro brief. With probability mass spread across PRIMARY + 2-3 ALTERNATIVES summing to ≤ 0.95, HIGH macro is structurally hard to produce. The empirical macro confidence distribution is heavily MEDIUM, with some LOW and rare HIGH.

When macro returns MEDIUM (effectively NEUTRAL-ish from the micro's perspective if no strong directional bias is declared), GATE 1 forces HIGH micro. Most micro signals are MEDIUM. Result: a large fraction of attempts collapse to NO_SIGNAL on GATE 1 alone, even when the macro is *not directionally opposed* to the micro thesis.

## Scope

Distinguish three macro brief states cleanly and let MEDIUM macro pair with MEDIUM micro:

1. **STRONG macro bias** (HIGH macro brief with clear directional verdict) — keep current rule
2. **MEDIUM macro with directional bias** — allow MEDIUM micro to proceed if aligned; HIGH micro to proceed regardless of alignment (with regime-change trigger if opposed)
3. **NEUTRAL / LOW macro** — keep "only HIGH micro proceeds"

## Proposed edit

Replace lines 31-36 with:

```
GATE 1 — MACRO ALIGNMENT
- Quote the upstream macro brief's directional bias and its declared
  confidence (HIGH / MEDIUM / LOW or NEUTRAL).
- STRONG macro bias (HIGH confidence with clear BULLISH or BEARISH verdict):
    - Aligned micro signals proceed at the micro's own confidence.
    - Opposed micro signals require an explicit regime-change trigger
      (program reversal + delta flip + BROKEN absorption at key level).
      Otherwise NO SIGNAL.
- MEDIUM macro bias (MEDIUM confidence with directional verdict):
    - Aligned MEDIUM or HIGH micro signals proceed.
    - Opposed micro signals require the regime-change trigger or NO SIGNAL.
- LOW or NEUTRAL macro:
    - Only HIGH-confidence micro setups proceed.
    - MEDIUM and LOW micro setups require an explicit structural trigger
      (HELD absorption + SVI ABSORBING with one-sided pressure on the
      proposed side, or BROKEN absorption + program reversal in the
      proposed direction); otherwise NO SIGNAL.
```

This preserves the strict path (opposed macro / NEUTRAL macro still demands HIGH or a structural trigger) but creates a clean MEDIUM-aligned-MEDIUM channel.

## Files touched

- Modified: `skills/trader_expert.md` GATE 1
- Modified: `tests/ai/test_micro_skill_contract.py` — adjust GATE 1 contract test
- New: `tests/ai/test_gate_1_three_state_macro.py` — assert the three new branches are present and explicit

## Tests

- `test_gate_1_strong_macro_branch_present`
- `test_gate_1_medium_macro_aligned_branch_present`
- `test_gate_1_neutral_macro_branch_preserved`
- `test_gate_1_structural_trigger_clause_for_neutral_macro`

## Definition of Done

1. Skill edit lands; contract tests pass.
2. After 5+ trading days of measurement, `failed_gate=GATE_1` bin shrinks by ≥ 40%.
3. New MEDIUM-MEDIUM emissions show win-rate / RR statistically indistinguishable from MEDIUM-HIGH baseline.

## Dependencies

- Tier 1 instrumentation for measurement.
- Soft dependency on `gate_attribution`: without structured gate attribution we can't tell whether GATE 1 is the dominant rejector.
- Independent of other Tier 3 items but should ship AFTER `low_tier_activation` if both are planned, so LOW micro can use the NEUTRAL macro branch.

## Risk

- Loosening GATE 1 may let through micro signals that lack macro support entirely. Mitigation: the "aligned" requirement is preserved for opposed signals; only the *aligned* MEDIUM-MEDIUM path is new.
- If macro briefs go through a period of poor calibration (e.g. a provider degrades), this gate's loosening would propagate that poorness downstream. Mitigation: Tier 5 emission-rate regression catches the surface; quality regression detection is operator-side.

## Status notes

_Update this section as work progresses._
