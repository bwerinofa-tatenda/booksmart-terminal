# WP-C report: overlay row renames and the liquidity zone removal (2026-09-04)

**STATUS:** IN PROGRESS. Red committed; waiting on WP-A's prefactor.
**LAST UPDATED:** 2026-09-04
**DONE:** the red commit this block ships with. Three failing arms, measured:
`composeKeyLevels` composes a line from a `LIQUIDITY_KEY_LEVEL` input (two arms),
and `withOverlayDefaults` keeps `showLiquidity` / `labelLiquidity` on the coerced
gear (one arm). Sha recorded in the next update.
**NEXT:** poll `git log --oneline -5 -- frontend/src/features/chart/OverlayPopover.tsx`
every 60 s (up to 20 minutes) for the subject
`refactor(chart): share the popover field helpers` (WP-A's prefactor). Do not
touch `OverlayPopover.tsx` before it lands. After it lands: the rename commit
(`ROWS` labels plus the `HIGH RESTING ORDERS settings` strings in
`OverlayPopover.test.tsx`), then the deletion commit, which must carry
`overlaySettings.ts`, `keyLevels.ts`, `levelsOverlay.ts` and `OverlayPopover.tsx`
TOGETHER: the popover reads both deleted gear fields, so a store-only deletion
fails `npx tsc -b`.
**DECIDED:**
- The red arms assert at the seam the user observes: the composed `lines` array
  from `composeKeyLevels`, and the coerced gear object from `withOverlayDefaults`.
- `KeyLevelsInput.firstSeen` and `KeyLevelsInput.samples` STAY on the interface.
  Removing them would force an edit to `overlays/compose.ts` and
  `useOverlayData.ts`, neither of which this package owns.
- `docs/work-inventory.md` is NOT edited here. The DE-42 closure is a later
  package's, to avoid a shared-file race with WP-A's D-row append.
**OPEN:** WP-A's prefactor has not landed, so `OverlayPopover.tsx` is untouched.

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
