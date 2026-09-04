# WP-A progress log: heatmap zoom bins, style, hover, settings

Plan: `tasks/heatmap-zoom-bins-2026-09-04.md` (§3.1 to §3.4, `setPriceHidden` and
`DrawContext.tickSize` from §3.5, §5 WP-A order, §9 D-row). Base commit `066f8933`.

## STATUS

- **STATUS**: in progress, step 6 of 10 committed and mutated, step 7 next.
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
  - `f2e4f206` feat(heatmap): bin the shader by zoom and sample the bin (green;
    heatmap suite 306 of 306, `npx tsc -b` exit 0, headless gate 48 of 48, E1 to E12
    and F1 to F7 killed, E13 an equivalent mutant kept as a guard).
  - `950408d0` tasks(heatmap): correct the measured bin and log the mutants.
  - `<this commit>` test(heatmap): pin the style feed and the hover readout (red,
    13 arms, 48 existing arms still passing).
- **NEXT**: make those 13 green in
  `frontend/src/features/heatmap/chart/useChartHeatmap.ts`: add `settings` to
  `ChartHeatmapOptions`, hold it in a ref updated by its own effect and keep it OUT of
  the mount effect's dependency array at `:334-344`, call `engine.setStyle(styleOf(...))`
  immediately before `engine.draw(regions)` at `:315-316`, and append a `div#heatinfo`
  to `wrap` driven by `pointermove`/`pointerleave` listeners reading `engine.sampleAt`.
  `styleOf` is a new pure function in `engine/palettes.ts`. Then mutate with the
  scratchpad harness (`mutate.ps1 <target> <spec.json>`), which restores from memory in
  a `finally` and never uses `git checkout --`.
- **DECIDED**
  - `OverlayPopover.tsx` is off-limits to WP-A from `f41b9d04` onward.
  - The D-row is D500. D499 was the highest allocated at the edit.
  - Where the plan's folded-in code disagrees with the real file, the real file wins on
    names and shapes and the plan wins on behaviour. Deviations are listed below.
  - The headless gate BINS. It drives `/dev/heatmap` with no price window, so `rowSpan`
    is `TEX_ROWS` and the bin is 13 on its pane. That is correct rather than an
    artifact: in that mode the shader really does map 4,096 ticks onto the pane, so 12
    of every 13 rows are unreachable today and binning is the fix. Forcing the bin to 1
    when `priceWindow` is null was rejected as a behaviour carve-out written to protect
    a test.
  - The bin is 13 because the gate's canvas is 1362 CSS px, not the 1440 of its
    viewport. Measured with playwright rather than read off the gate's source, after
    the reasoned 12 went into D500 and had to be corrected there. `clientWidth` came
    back 2504, which matches the pixel counts the gate prints, so the probe read the
    right canvas.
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
   `TEX_ROWS` and its pane bins at 13. The gate's expectations therefore have to hold
   under a bin, not under `binTicks == 1`, and measured they do: 48 of 48, dim ratio
   0.439 where it was 0.435.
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
| C1 | `palettes` | thermal's first midpoint stop moved | KILLED |
| C2 | `palettes` | thermal's high stop moved one channel | KILLED |
| C3 | `palettes` | viridis stops reversed | KILLED |
| C4 | `palettes` | the grey palette dropped | KILLED |
| C5 | `palettes` | a channel leaves 0 to 1 | KILLED |
| C6 | `palettes` | dark ground drifts off the old shader constant | KILLED |
| C7 | `palettes` | the light set is not lighter | KILLED |
| C8 | `palettes` | light scar collapses onto its ground | KILLED |
| C9 | `palettes` | inferno loses a stop, so the ramp is four | KILLED |
| E1 | `HeatmapEngine.binTicks` | the four-pixel floor stops binding | KILLED |
| E2 | `HeatmapEngine.binTicks` | bin measured on the width, not the height | KILLED |
| E3 | `HeatmapEngine.binTicks` | bin ignores the zoom and reads `TEX_ROWS` | KILLED |
| E4 | `HeatmapEngine.binPhase` | phase is always zero | KILLED |
| E5 | `HeatmapEngine.binPhase` | phase is complemented | KILLED |
| E6 | `HeatmapEngine.sampleAt` | hover reads a column drawn from metadata | KILLED |
| E7 | `HeatmapEngine.sampleAt` | hover names the bin's first level, not its max | KILLED |
| E8 | `HeatmapEngine.sampleAt` | rows resolved against the texture base | KILLED |
| E9 | `HeatmapEngine.sampleAt` | the bin starts at the pointer tick | KILLED |
| E10 | `HeatmapEngine.sampleAt` | the bin extent is reported half-open | KILLED |
| E11 | `HeatmapEngine.sampleAt` | hover reads the neighbouring column | KILLED |
| E12 | `HeatmapEngine.sampleAt` | an empty bin still reports a sample | KILLED |
| E13 | `HeatmapEngine.sampleAt` | out-of-band rows are read | SURVIVED, equivalent |
| F1 | `styleUniforms` | light mode is ignored | KILLED |
| F2 | `styleUniforms` | the filter unit codes are swapped | KILLED |
| F3 | `styleUniforms` | the filter level is dropped | KILLED |
| F4 | `styleUniforms` | the filter never resolves to off | KILLED |
| F5 | `DEFAULT_STYLE` | the default palette moves off thermal | KILLED |
| F6 | `styleUniforms` | every style resolves to thermal | KILLED |
| F7 | `DEFAULT_STYLE` | the default turns the filter on | KILLED |

### E13 is an equivalent mutant, and it is measured rather than argued

Widening `row < 0 || row >= COLUMN_ROWS` to `row < -COLUMN_ROWS || row >= 2 * COLUMN_ROWS`
changes nothing observable. `slot.dense` is a `Uint16Array.subarray`, and a read outside a
typed array's own range returns `undefined` whichever side it falls on, which a node probe
confirmed for both directions. So `undefined + undefined` is `NaN`, `NaN > best` is false,
and the widened loop skips exactly the rows the guard skipped.

The guard STAYS. Deleting it would make a correctness property depend on unstated
typed-array semantics, and the next reader would have to re-derive that probe to see why
the loop is safe. Recorded here rather than passed off as a kill, per "an equivalent
mutant is a prompt, not a pass".

### Headless GPU gate

`cd frontend; npm run headless:heatmap` runs on this host and passes with the binning live:
all 48 checks `ok`, zero console errors, ending `HEATMAP GATE OK`. The three
`colours.size >= 8` arms, both price-window band arms and both scar arms hold, and the
"pane above or below the texture draws unseeded" arms still hold because the
`row < 0 || row >= uTexRows` early return fires ahead of the aggregation loop. The dim ratio
moved 0.435 to 0.439 against a band of 0.45 plus or minus 0.12. That number is the arm that
settles the aggregate: a SUM over 13 rows would saturate `t` and collapse the distinct
colour count, and MAX leaves the ratio where it was.
