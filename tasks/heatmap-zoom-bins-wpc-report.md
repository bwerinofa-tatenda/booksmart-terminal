# WP-C report: overlay row renames and the liquidity zone removal (2026-09-04)

**STATUS:** IN PROGRESS. Red and the rename are committed; the deletion is next.
**LAST UPDATED:** 2026-09-04
**DONE:**
- `71038e80` test(chart): pin that liquidity zones compose nothing. Three failing
  arms, measured: `composeKeyLevels` composes a line from a `LIQUIDITY_KEY_LEVEL`
  input (two arms), and `withOverlayDefaults` keeps `showLiquidity` /
  `labelLiquidity` on the coerced gear (one arm).
- the rename commit this block ships with: `ROWS` labels and the `RESTING ORDERS`
  gear title, plus the three matching strings in `OverlayPopover.test.tsx`.
  23 popover tests pass. Sha recorded in the next update.
**NEXT:** the deletion commit, which must carry `overlaySettings.ts`,
`keyLevels.ts`, `levelsOverlay.ts` and `OverlayPopover.tsx` TOGETHER: the popover
reads both deleted gear fields, so a store-only deletion fails `npx tsc -b`. Then
the mutation pass at the two seams and the two gates from `frontend/`:
`npx tsc -b` and `npx vitest run`.
**DECIDED:**
- The red arms assert at the seam the user observes: the composed `lines` array
  from `composeKeyLevels`, and the coerced gear object from `withOverlayDefaults`.
- `KeyLevelsInput.firstSeen` and `KeyLevelsInput.samples` STAY on the interface.
  Removing them would force an edit to `overlays/compose.ts` and
  `useOverlayData.ts`, neither of which this package owns.
- `docs/work-inventory.md` is NOT edited here. The DE-42 closure is a later
  package's, to avoid a shared-file race with WP-A's D-row append.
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
