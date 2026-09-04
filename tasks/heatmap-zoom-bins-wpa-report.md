# WP-A progress log: heatmap zoom bins, style, hover, settings

Plan: `tasks/heatmap-zoom-bins-2026-09-04.md` (§3.1 to §3.4, `setPriceHidden` and
`DrawContext.tickSize` from §3.5, §5 WP-A order, §9 D-row). Base commit `066f8933`.

## STATUS

- **STATUS**: in progress, step 6 of 10 committed, mutation pass on it still to run.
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
  - `8a412ff0` tasks(heatmap): log the wpa progress through step 4.
  - `e55f181f` test(heatmap): pin the four palettes and both grounds (red).
  - `4e4653f7` feat(heatmap): add the palette and ground colour data (green, 7 arms,
    9 of 9 mutants killed).
  - `65880588` test(heatmap): pin the zoom bin and the hover sample (red, 20 arms
    failing on absent `binTicks`, `binPhase`, `sampleAt` and `styleUniforms`).
  - `<this commit>` feat(heatmap): bin the shader by zoom and sample the bin (green;
    heatmap suite 306 of 306, `npx tsc -b` exit 0).
- **NEXT**: run the mutation pass on step 6 with the scratchpad harness
  (`mutate.ps1`, spec file `spec-engine.json`), over
  `frontend/src/features/heatmap/engine/HeatmapEngine.ts` and `palettes.ts`, then
  `cd frontend; npm run headless:heatmap` for the GPU half. After that, step 7 is
  `useChartHeatmap`: hold `settings` in a ref, keep it OUT of the mount effect's
  dependency array, call `engine.setStyle(...)` before `engine.draw(regions)`, and add
  the `pointermove`/`pointerleave` listeners that write `div#heatinfo`.
- **DECIDED**
  - `OverlayPopover.tsx` is off-limits to WP-A from `f41b9d04` onward.
  - The D-row is D500. D499 was the highest allocated at the edit.
  - Where the plan's folded-in code disagrees with the real file, the real file wins on
    names and shapes and the plan wins on behaviour. Deviations are listed below.
  - The headless gate BINS. It drives `/dev/heatmap` with no price window, so `rowSpan`
    is `TEX_ROWS` and the bin is 12 on its pane. That is correct rather than an
    artifact: in that mode the shader really does map 4,096 ticks onto the pane, so 11
    of every 12 rows are unreachable today and binning is the fix. Forcing the bin to 1
    when `priceWindow` is null was rejected as a behaviour carve-out written to protect
    a test.
- **OPEN**
  - `npx vitest run` on the whole suite was red in `src/store/overlaySettings.test.ts`
    and `src/features/chart/overlays/keyLevels.test.ts`, which are WP-C's red arms in
    files WP-A does not own. `npx tsc -b` is now exit 0, so WP-C's green has landed for
    the type half. Re-run the whole suite at the close.

## Deviations from the plan

1. **The dispatch's own reorder**: the prefactor is the first commit, ahead of the
   D-row, so WP-C is unblocked on `OverlayPopover.tsx`.
2. **§3.2's premise about the headless gate is false.** It says "the headless gate's
   thermal expectations are unchanged when `binTicks == 1`, which is every zoom-in
   case". The gate sets no price window, so it is not a zoom-in case: `rowSpan` is
   `TEX_ROWS` and its pane bins at 12. The gate's expectations therefore have to hold
   under a bin, not under `binTicks == 1`.
3. **`binTicks` is a getter, not a `lastBinTicks` field.** §3.3 says to store the value
   `draw()` last used. A getter satisfies the same requirement more strongly, because a
   stored one is stale for every hover landing between a zoom and the next frame, and it
   is reachable without a GL context, which is what lets the arithmetic be pinned in a
   unit suite at all. `draw()` reads the same getter, so there is still one source.
4. **`HeatmapStyle` lives in `palettes.ts`, not on the engine.** §3.2 puts it under
   "Engine API addition". The resolution from a style to the shader's uniforms is
   colour data work, and putting it beside the ramps makes it a pure function
   (`styleUniforms`) that a unit test can reach, leaving the `gl.uniform*` calls as
   effects. `HeatmapEngine.setStyle` takes the type from there.
5. **`binPhase` is exposed as a getter.** The plan computes it inline in `draw()`. It is
   the second of the two numbers handed to the shader and nothing else could observe it,
   so it is a seam for the same reason `priceView` is one.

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
