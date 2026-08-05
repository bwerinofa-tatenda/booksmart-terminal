# Specialist Runtime Fix Decisions — 2026-06-22

This note records the implementation decisions taken for the specialist runtime audit fixes on 2026-06-22.

## Scope

- Implemented: F1, F4, F5.
- Instrumented for measurement: F2.
- Left unchanged by design: F3.

## Decisions

### 1. `dimensions_aligned` is now validated against the emitted bias, not the dominant side

- Kept `FusionPanel.alignment_score` and `FusionPanel.dimensions_aligned` as dominant-side telemetry because they are still useful for audit/debug visibility.
- Added direction-resolved tallies on `FusionPanel`:
  - `long_alignment_score`
  - `short_alignment_score`
  - derived `long_dimensions_aligned`
  - derived `short_dimensions_aligned`
  - `dominant_side`
- `validate_directive(...)` now resolves the expected code count from the brief's emitted bias:
  - `LONG` -> `long_dimensions_aligned`
  - `SHORT` -> `short_dimensions_aligned`
  - `NEUTRAL` / missing / malformed -> `0`
- If the repair pass changes bias, the validator recomputes the expected code count for that repaired bias before accepting or failing the brief.

Why:

- This directly fixes the audit's core F1 issue: a dominant-side count was being force-mapped into a direction-tied field.

Tradeoff:

- The internal `dimensions_aligned` field still exists as dominant-side telemetry, so the rendered panel had to become more explicit to prevent the model from anchoring on the wrong field.

### 2. Exact ties are treated as count `0`; no broader forced-WAIT rule was added

- Implemented the narrow recommendation only:
  - if the fused panel is an exact LONG/SHORT tie, prompt instructions treat directional confluence as `0`
  - `NEUTRAL` / `WAIT` directives also map to `0`
- Did not add a broader "flow-vs-structure disagreement must force WAIT" rule.

Why:

- The audit clearly supported exact ties mapping to no directional confluence.
- It did not define a deterministic threshold for every contested split, and I did not want to smuggle in new trading doctrine without an explicit rule.

Tradeoff:

- This keeps the fix surgical and prevents hidden policy drift, but it also means more aggressive WAIT behavior remains a future design choice rather than part of this patch.

### 3. The panel render now exposes explicit side-specific fusion fields

- The rendered `<fusion .../>` block now exposes:
  - `dominant_dimensions_aligned`
  - `dominant_alignment_score`
  - `long_dimensions_aligned`
  - `short_dimensions_aligned`
  - `long_alignment_score`
  - `short_alignment_score`
  - `dominant_side`
- Prompt instructions now point the model at the side-specific fields and explicitly say the dominant-side fields are telemetry only.

Why:

- This reduces the chance that the model will reuse the dominant-side number as if it were already tied to the emitted bias.

### 4. Panel-present prompts now have one legend and one voting contract

- When `specialist_panel` is present:
  - `_format_context_sections(...)` suppresses the legacy six-dimension legend
  - the raw sections are still wrapped in `<evidence_only>`
  - the task text now tells the model to vote only from `<fusion>` / `<flow_vote>`
- When `specialist_panel` is empty:
  - the prompt path is unchanged
  - prod byte identity remains preserved

Why:

- This addresses F4 by removing the duplicate/incompatible legend inside `evidence_only` and replacing the ambiguous task language with panel-specific instructions.

### 5. Flow agreement labels were split into disagreement vs inconclusive

- Kept vote behavior unchanged:
  - coherent aligned flow -> `+1` / `-1`
  - otherwise -> `0`
- Changed the reason label:
  - opposing non-zero healthy legs -> `INTERNAL_DISAGREE`
  - healthy flat/mixed-flat legs -> `INCONCLUSIVE`
  - degraded non-SVI present legs -> `INCONCLUSIVE`
  - degraded/missing SVI warmup gate -> `WARMING`

Why:

- This fixes F5 without altering the voting doctrine itself.

Tradeoff:

- I grouped degraded non-SVI legs with `INCONCLUSIVE` instead of `INTERNAL_DISAGREE` so "no usable flow read" is distinct from active opposition.

### 6. F2 measurement uses existing primary-level persistence plus new fusion telemetry

- Did not change the 1.5 co-location bonus behavior.
- Added extra staging fields on `staging_fusion_panels`:
  - `long_alignment_score`
  - `short_alignment_score`
  - `dominant_side`
  - `shared_level_weight`
- Kept F2 live-rate measurement anchored on the already-persisted `staging_specialist_findings.primary_level` fields rather than introducing a second source of truth.

Why:

- The audit's F2 recommendation was to instrument, not redesign.
- The repo already persisted the primary-level inputs needed to measure emission rates; the new fusion telemetry makes the resulting confluence shape easier to inspect without changing the bonus logic itself.

### 7. F3 stayed untouched

- No changes were made to own-data rendering / `repr(dict)` transport.

Why:

- The audit treated F3 as open / design-preference, not a confirmed bug.
- Changing it here would have expanded scope beyond the accepted fixes.

## Persistence changes

- `staging_fusion_panels` now persists direction-resolved fusion telemetry.
- `staging_market_briefs.code_dimensions_aligned` now stores the bias-resolved code count that the validator actually enforced, not the dominant-side count by default.

## Verification

- Focused seam before edits: `56 passed`.
- Focused seam after edits: `61 passed`.
- Full AI suite after edits: `468 passed`.
- Targeted lint on touched files: `ruff` passed.

## Adversarial follow-up

- A second review confirmed that exact-tie handling was incomplete: prompts required
  a directional confluence count of `0`, but `dimensions_for_bias(...)` still returned
  the tied side's raw count. The enforcement helper now returns `0` for either
  directional bias when `dominant_side == "TIE"`, and the repair hint states this
  explicitly.
- Directive parsing now marks a primary `bias` outside
  `LONG | SHORT | NEUTRAL` as malformed. Prompt wording was clarified to distinguish
  `bias: NEUTRAL` from `conviction: WAIT`.
- `INCONCLUSIVE` is now listed in the runtime flow-agreement contract.
- The claim that panel prompts still had two authoritative voting contracts was
  refuted: the panel legend is singular and the appended system override explicitly
  supersedes the base six-dimension fallback. No further prompt restructuring was made.
- Follow-up verification: focused regression seam `70 passed`; full AI suite
  `470 passed`; bias-tracker/stateful/brief-formatting seam `67 passed`; targeted
  `ruff` passed.
