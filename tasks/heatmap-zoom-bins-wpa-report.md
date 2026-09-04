# WP-A progress log: heatmap zoom bins, style, hover, settings

Plan: `tasks/heatmap-zoom-bins-2026-09-04.md` (§3.1 to §3.4, `setPriceHidden` and
`DrawContext.tickSize` from §3.5, §5 WP-A order, §9 D-row). Base commit `066f8933`.

## STATUS

- **STATUS**: in progress, step 4 of 10 committed.
- **LAST UPDATED**: 2026-09-04.
- **DONE**
  - `f41b9d04` refactor(chart): share the popover field helpers. The prefactor, moved
    ahead of the D-row by the dispatch so WP-C is unblocked on `OverlayPopover.tsx`.
    `GearLabel`, `Check`, `NumberField` moved verbatim into
    `frontend/src/components/fields.tsx`. No test file touched;
    `OverlayPopover.test.tsx` 23 of 23 either side, so the resilience axis is clean.
  - `81831418` docs(heatmap): record the zoom-bin decisions. D500 appended to
    `docs/work-inventory.md` after the D499 row, which is where the increasing
    sequence ends.
  - `fb646f10` test(chart): pin the price-bin arithmetic (red, fails to resolve
    `./priceBins`).
  - `6370d2c0` feat(chart): bin prices by pixels per tick (green, 12 arms, 6 of 6
    mutants killed).
  - `c4387b87` test(store): pin the heatmap settings slice (red, fails to resolve
    `./heatmapSettings`).
  - `a23a926c` feat(store): add the per-product heatmap settings (green, 11 arms,
    10 of 10 mutants killed).
- **NEXT**: red commit for
  `frontend/src/features/heatmap/engine/palettes.test.ts`, pinning the four 5-stop
  palettes and the two ground sets of plan §3.2, and pinning that the thermal ramp
  evaluated at 5 stops equals today's 3-stop ramp. Run
  `cd frontend; npx vitest run src/features/heatmap/engine/palettes` and expect it to
  fail to resolve `./palettes`, then commit the test alone.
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

Mutants are applied at the seam the test observes, never at the line the test names.

| # | Subject | Mutant | Result |
|---|---|---|---|
| A1 | `priceBins` | `Math.ceil` becomes `Math.floor` in `binTicksFor` | KILLED |
| A2 | `priceBins` | drop the `MAX_BIN_TICKS` clamp | KILLED |
| A3 | `priceBins` | drop the non-finite and non-positive guard | KILLED |
| A4 | `priceBins` | `Math.floor` becomes `Math.trunc` in `binIndex` | KILLED |
| A5 | `priceBins` | `binCentrePrice` returns the bin's low edge | KILLED |
| A6 | `priceBins` | drop `Math.abs` in `pxPerTickOf` | KILLED |
| B1 | `heatmapSettings` | palette allowlist bypassed | KILLED |
| B2 | `heatmapSettings` | filter-unit allowlist bypassed | KILLED |
| B3 | `heatmapSettings` | percent upper clamp dropped | KILLED |
| B4 | `heatmapSettings` | contracts lower clamp dropped | KILLED |
| B5 | `heatmapSettings` | integer truncation dropped | KILLED |
| B6 | `heatmapSettings` | finite guard dropped, so NaN passes | KILLED |
| B7 | `heatmapSettings` | `bool` becomes a truthiness test | KILLED |
| B8 | `heatmapSettings` | `migrate` skips the coercion | KILLED |
| B9 | `heatmapSettings` | `set` replaces the whole per-product map | KILLED |
| B10 | `heatmapSettings` | the default palette moves off thermal | KILLED |
