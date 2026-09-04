# WP-C report: overlay row renames and the liquidity zone removal (2026-09-04)

**STATUS:** IN PROGRESS. All three commits are in; the mutation pass is next.
**LAST UPDATED:** 2026-09-04
**DONE:**
- `71038e80` test(chart): pin that liquidity zones compose nothing. Three failing
  arms, measured: `composeKeyLevels` composes a line from a `LIQUIDITY_KEY_LEVEL`
  input (two arms), and `withOverlayDefaults` keeps `showLiquidity` /
  `labelLiquidity` on the coerced gear (one arm).
- `d0ad6458` fix(chart): rename the key levels and resting orders rows.
- the deletion commit this block ships with, which turns all three red arms
  green. Sha recorded in the next update.
**NEXT:** the mutation pass at the two seams (the composed `lines` array; the
coerced gear), then `npx tsc -b` and `npx vitest run` from `frontend/`.
**DECIDED:**
- The red arms assert at the seam the user observes: the composed `lines` array
  from `composeKeyLevels`, and the coerced gear object from `withOverlayDefaults`.
- `KeyLevelsInput.firstSeen` and `KeyLevelsInput.samples` STAY on the interface.
  Removing them would force an edit to `overlays/compose.ts` and
  `useOverlayData.ts`, neither of which this package owns.
- `docs/work-inventory.md` is NOT edited here. The DE-42 closure is a later
  package's, to avoid a shared-file race with WP-A's D-row append.
- `l.alpha ??` STAYS in the `kl` branch of `levelsOverlay.ts`. It is the same
  read the `gex`, `zg` and `hist` branches make of a shared optional field on
  `LevelLine`, and `engine/types.ts` is not this package's. Only the two things
  the scope named, the heatline and the 2 px stroke, are removed.
- Two `keyLevels.test.ts` arms were REWRITTEN rather than deleted, because the
  behaviour they pin survives and only their liquidity fixture did not: the
  nearest-in-range COB suffix (now a POC and a VAH two ticks apart) and the
  structural chip suppression.
**OPEN:** two files outside this package still carry the old row label:
`frontend/src/app/sections.ts:30` (a CHART section chip list) and
`frontend/src/components/KitchenSink.tsx:220,224` (the component gallery).
Neither is owned by WP-C, so both are left as they are and reported.

---

## Scope

Plan: `tasks/heatmap-zoom-bins-2026-09-04.md`, section 3.7, work package WP-C.

1. Rename the two overlay rows: `Key levels + descriptions` to `Key Levels`;
   `High resting orders (COB)` to `Resting orders`, and its gear title
   `HIGH RESTING ORDERS` to `RESTING ORDERS`.
2. Remove the liquidity zone lines and the two gear fields (`showLiquidity`,
   `labelLiquidity`) end to end.

## Commits

(filled in as they land)

## Deleted tests

(filled in with the deletion commit)

## Mutation pass

(filled in after the deletion commit)

## Gates

(filled in at close)
