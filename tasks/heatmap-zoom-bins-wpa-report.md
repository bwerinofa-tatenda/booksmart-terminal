# WP-A progress log: heatmap zoom bins, style, hover, settings

Plan: `tasks/heatmap-zoom-bins-2026-09-04.md` (§3.1 to §3.4, `setPriceHidden` and
`DrawContext.tickSize` from §3.5, §5 WP-A order, §9 D-row). Base commit `066f8933`.

## STATUS

- **STATUS**: in progress, step 2 of 10 committed.
- **LAST UPDATED**: 2026-09-04.
- **DONE**
  - `f41b9d04` refactor(chart): share the popover field helpers. The prefactor, moved
    ahead of the D-row by the dispatch so WP-C is unblocked on `OverlayPopover.tsx`.
    `GearLabel`, `Check`, `NumberField` moved verbatim into
    `frontend/src/components/fields.tsx`. No test file touched;
    `OverlayPopover.test.tsx` 23 of 23 either side, so the resilience axis is clean.
  - (this commit) docs(heatmap): record the zoom-bin decisions. D500 appended to
    `docs/work-inventory.md` after the D499 row, which is where the increasing
    sequence ends.
- **NEXT**: red commit for `frontend/src/features/chart/engine/priceBins.test.ts`,
  covering `binTicksFor`, `binIndex`, `binCentrePrice`, `pxPerTickOf` per plan §3.1.
  Run `cd frontend; npx vitest run src/features/chart/engine/priceBins` and expect the
  file to fail to resolve `./priceBins`, then commit the test alone.
- **DECIDED**
  - `OverlayPopover.tsx` is off-limits to WP-A from `f41b9d04` onward.
  - The D-row is D500. D499 was the highest allocated at the edit.
  - Where the plan's folded-in code disagrees with the real file, the real file wins on
    names and shapes and the plan wins on behaviour. Deviations are listed below.
- **OPEN**
  - The headless GPU gate (`npm run headless:heatmap`) drives `/dev/heatmap` with no
    price window, so `rowSpan` is `TEX_ROWS` and `binTicksFor` returns 12 there. The
    plan asserts the gate's expectations are unchanged "when `binTicks == 1`, which is
    every zoom-in case", and that premise does not hold for the gate itself. Decide and
    record before the engine commit.
  - `npx vitest run` on the whole suite is red in `src/store/overlaySettings.test.ts`
    and `src/features/chart/overlays/keyLevels.test.ts`, which are WP-C's red arms in
    files WP-A does not own. Three failures, none in WP-A scope.

## Deviations from the plan

None yet beyond the dispatch's own reorder (prefactor before the D-row).

## Mutation table

Filled in as each green commit lands.
