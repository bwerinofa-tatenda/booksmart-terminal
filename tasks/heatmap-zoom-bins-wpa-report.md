# WP-A progress log: heatmap zoom bins, style, hover, settings

Plan: `tasks/heatmap-zoom-bins-2026-09-04.md` (§3.1 to §3.4, `setPriceHidden` and
`DrawContext.tickSize` from §3.5, §5 WP-A order, §9 D-row). Base commit `066f8933`.

## STATUS

- **STATUS**: COMPLETE. All ten WP-A steps committed and mutated, all four gates green,
  §6 checked item by item below.
- **LAST UPDATED**: 2026-09-04, resumed after the first agent died on a rate limit
  mid-mutation-pass at step 7.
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
  - `b9cdef68` test(heatmap): pin the style feed and the hover readout (red,
    13 arms, 48 existing arms still passing).
  - `aba23284` feat(heatmap): feed the style and draw the hover readout (green;
    heatmap suite 320 of 320, `npx tsc -b` exit 0, G1 to G14 and H1 to H4 killed).
  - `f8337173` test(chart): pin hiding the price layer (red, 9 arms across
    `ChartEngine.test.ts`, `ChartController.test.ts` and `ChartPage.settings.test.tsx`;
    the controller arm's positive control draws its 3 candles first, so the failure is
    the missing method and not an empty pane).
  - `855c6854` feat(chart): hide the price layer behind the heatmap (green; whole
    frontend suite 2,534 of 2,534 in 192 files, `npx tsc -b` exit 0, E1 to E8, C1, C2
    and P1 to P4 killed, two survivors closed by two new arms).
  - `fce0055e` test(heatmap): pin the settings popover and its button (red;
    `HeatmapPopover.test.tsx` fails to resolve `./HeatmapPopover`, and three new
    `ChartToolbar.heatmap.test.tsx` arms fail on the absent `Heatmap settings` button.
    The file's three existing arms still pass, which is the positive control that the
    flame button's `title` and `aria-pressed` are untouched).
  - `fc0c8e55` feat(heatmap): add the settings popover and its button (green; whole
    frontend suite 2,549 of 2,549 in 193 files, `npx tsc -b` exit 0, K1 to K13 and B1 to
    B5 killed, one survivor closed by one new arm).
  - `<this commit>` tasks(heatmap): close wp-a with the gate tails (step 10, this file
    alone; the four gate tails and the §6 check are in "WP-A close" below). It is the
    last commit to touch this file, so `git log -1 --oneline -- <this file>` resolves it;
    the sha cannot be written into the commit that carries it.
- **NEXT**: nothing in WP-A. The next work on this plan is WP-B, §5's second package
  (resting bars and profile rows bin the same way, `restingBand.ts` and `profileBand.ts`),
  which is a different session's scope and touches files WP-A is locked out of. To verify
  this package from cold: `cd frontend; npx tsc -b; npx vitest run; npm run
  headless:heatmap; npm run check:no-legacy-client`.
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
  - Step 8 runs before step 9, which is the plan's own §5 order. The resume prompt lists
    the popover first while naming §5 as the authority; §5 wins because WP-B is blocked
    on `DrawContext.tickSize`, so landing step 8 first unblocks it a commit earlier.
- **OPEN**
  - Nothing. The WP-C red arms that were open here closed with WP-C itself (`71038e80`,
    `d0ad6458`, `f0c02e11`, `34a5ba7c`); the whole suite is re-run at the close.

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
6. **The hover readout's bin extent is `(2445.0-2445.9)` with a HYPHEN.** §3.3 writes it
   with an en dash. The operator's ruling of 2026-08-18 bans the en dash outright and
   Google's guide, the base layer under it, says to use a hyphen in a range, so the two
   agree against the plan. The implementation's own docstring already used a hyphen while
   the string used an en dash, so this also removes an inconsistency inside one function.
7. **`ChartPage.tsx` gains the `settings` prop at step 7, not at step 10.** `settings` is
   a required field of `ChartHeatmapOptions`, so `npx tsc -b` cannot pass without it. The
   `setPriceHidden` effect §3.4 puts beside it is still step 8's.
8. **Four `DrawContext` fixture builders outside WP-A gain one `tickSize` line each, and
   one of them is in a file the dispatch locked.** `tickSize` is a required field of
   `DrawContext`, so every test that builds one by hand stops compiling: `overlays/
   draw.test.ts`, `overlays/drawings.test.ts`, `overlays/rollMarker.test.ts` and
   `useDrawings.test.tsx`. Three are outside the lock. `draw.test.ts` is inside it on the
   widest reading, since it imports `levelsOverlay`, `profileBand` and `restingBand`,
   though it is a shared overlay-drawing test rather than any one of their test files.
   The edit is one line in an arrange, changes no assertion, and the file had no
   uncommitted edits from the other session at the time. Leaving it would have kept
   `npx tsc -b` red, which is a gate this work has to show green. The alternative
   considered and rejected was declaring `tickSize?: number`, which buys the lock at the
   cost of a third state (`undefined`) in a contract WP-B is about to count ticks in.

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
| G1 | `useChartHeatmap` | `settings` joins the mount effect's dependency list | KILLED |
| G2 | `useChartHeatmap` | the style is set after the draw, not before | KILLED |
| G3 | `useChartHeatmap` | the pointer always reads run 0 | KILLED |
| G4 | `useChartHeatmap` | a run's right edge is not checked | KILLED |
| G5 | `useChartHeatmap` | the price axis is not inverted | KILLED |
| G6 | `useChartHeatmap` | the hover-info setting is not consulted | KILLED |
| G7 | `useChartHeatmap` | the band prints at one tick too | KILLED |
| G8 | `useChartHeatmap` | the side named is the smaller of the two | KILLED |
| G9 | `useChartHeatmap` | the card ignores the plot's top pad | KILLED |
| G10 | `useChartHeatmap` | a null sample leaves the card up | KILLED |
| G11 | `useChartHeatmap` | the readout outlives the mount | KILLED |
| G12 | `useChartHeatmap` | the decimals ignore the tick size | KILLED |
| G13 | `useChartHeatmap` | `pointerleave` is never wired | KILLED |
| G14 | `useChartHeatmap` | the card starts visible | KILLED |
| H1 | `styleOf` | the two thresholds are swapped | KILLED |
| H2 | `styleOf` | the filter is on whatever the setting says | KILLED |
| H3 | `styleOf` | light mode never reaches the engine | KILLED |
| H4 | `styleOf` | the palette is hardcoded to thermal | KILLED |
| E1 | `ChartEngine` | `setPriceHidden` ignores its argument | KILLED |
| E2 | `ChartEngine` | the price gate is inverted | KILLED |
| E3 | `ChartEngine` | the gate covers the candles alone, not the line | KILLED |
| E4 | `ChartEngine` | the setter books no frame | KILLED (second pass) |
| E5 | `ChartEngine` | hiding latches, so the round trip never returns | KILLED |
| E6 | `DrawContext` | `tickSize` is hardcoded to 0 | KILLED |
| E7 | `DrawContext` | a zero tick is defaulted to 1 | KILLED |
| E8 | `DrawContext` | `tickSize` carries the decimals instead | KILLED |
| C1 | `ChartController` | the forward is dropped | KILLED |
| C2 | `ChartController` | the forward is inverted | KILLED |
| P1 | `ChartPage` | the gate drops the heatmap half | KILLED |
| P2 | `ChartPage` | the gate drops the hide-candles half | KILLED (second pass) |
| P3 | `ChartPage` | the wire is dead, always false | KILLED |
| P4 | `ChartPage` | `heat.hideCandles` leaves the dependency list | KILLED |
| K1 | `HeatmapPopover` | Show heatmap writes the heatmap slice | KILLED |
| K2 | `HeatmapPopover` | the pressed palette is fixed at thermal | KILLED |
| K3 | `HeatmapPopover` | every palette click writes thermal | KILLED |
| K4 | `HeatmapPopover` | the filter block is never disabled | KILLED |
| K5 | `HeatmapPopover` | the filter block is always disabled | KILLED |
| K6 | `HeatmapPopover` | the threshold never swaps to contracts | KILLED |
| K7 | `HeatmapPopover` | the unit checkbox is inverted | KILLED |
| K8 | `HeatmapPopover` | Hide candles never shows as checked | KILLED |
| K9 | `HeatmapPopover` | Light mode writes hover info | KILLED |
| K10 | `HeatmapPopover` | the panel READS a fixed product | KILLED (second pass) |
| K11 | `HeatmapPopover` | the panel WRITES a fixed product | KILLED |
| K12 | `HeatmapPopover` | the percent slider writes its default | KILLED |
| K13 | `HeatmapPopover` | the contracts field writes its default | KILLED |
| B1 | `ChartToolbar` | the settings button toggles the map | KILLED |
| B2 | `ChartToolbar` | `aria-expanded` is stuck false | KILLED |
| B3 | `ChartToolbar` | the settings button opens but never closes | KILLED |
| B4 | `ChartToolbar` | the panel is handed a fixed product | KILLED |
| B5 | `ChartToolbar` | the flame's title changes under the icon swap | KILLED |

### E4 and P2 survived their first pass, and the two arms that closed them

**E4, the setter that books no frame.** Every arm in the price-layer describe calls
`engine.draw()` by hand, which is the arrange the other arms need and is also what makes
them blind: a `setPriceHidden` that changes the field and never calls `this.invalidate()`
passes all three. The defect is a toggle in a popover that appears to do nothing until
something else repaints the pane, and on a closed market nothing else does.

The arm that observes it injects a `RafLike` collecting the booked callbacks and runs
them, so the only draw in the act is the one the setter asked for. Two details are
load-bearing and both were found by the arm failing first. The act is the **unhide**,
because hiding is indistinguishable from a frame that never ran and would pass
vacuously. And the arrange's frames are **run** rather than discarded: `RafScheduler`
collapses repeated invalidates onto one booked frame, so dropping the pending callback
leaves `dirty` true and the frame the act asks for is never booked at all.

**P2, the gate that reads only the heatmap.** `chart.heatmap && heat.hideCandles`
mutated to `chart.heatmap` alone survived all three page arms: the first two set
`hideCandles` true or the heatmap false, and the third clears the spy after mount so the
mount call is never read. The uncovered corner is the heatmap on with hide candles off,
which is the **default pair**, so the defect blanks the pane for everyone who turns the
map on and never asked for this. The new arm reads that pair at mount and asserts both
sides, `toHaveBeenCalledWith(false)` and `not.toHaveBeenCalledWith(true)`.

### K10 survived its first pass, and the read side is why

The panel's product reaches it twice, once to read the slice it displays and once to
write. K11 mutates the write and dies on the toolbar arm that renders nq. K10 mutates the
**read** and survived every arm, because each of them writes first and then asserts on the
store: a panel showing gc's palette while writing nq's passes all of them.

The defect is the panel disagreeing with the chart. The trader on nq sees THERMAL pressed
and Hide candles clear while nq is drawn on grey with the candles off, and every click
still lands correctly, so nothing in the panel looks wrong. The arm renders nq with its own
stored settings and reads the pressed palette and the checkbox back, which is the assertion
none of the write arms could make.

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

### G14 survived its first pass, and the arm that closed it

`info.hidden = false` at creation survived the thirteen arms of the red commit, because
every one of them hovered first and each of the two hiding arms then asserted `hidden`
after an event that sets it. Nothing observed the card between mount and the first
pointer, which is a real defect rather than a bookkeeping one: the readout would sit over
the candles as an empty bordered box from mount until the pointer first entered the plot,
and on a chart nobody hovers it would never come down. The arm that kills it is
`starts down, before any pointer has moved`, asserting `hidden` and an empty
`textContent` on a mounted-and-framed hook with no pointer event at all.

Two neighbouring arms were rewritten in the same pass for the same reason: `hides where
the engine has no sample` and `asks nothing past the last run` both used to assert
`hidden` on a card that had never been shown, so they passed vacuously against a
`hideInfo` that does nothing. Each now shows the card first and asserts the transition
down, which is what kills G10 and G4.

### Headless GPU gate

`cd frontend; npm run headless:heatmap` runs on this host and passes with the binning live:
all 48 checks `ok`, zero console errors, ending `HEATMAP GATE OK`. The three
`colours.size >= 8` arms, both price-window band arms and both scar arms hold, and the
"pane above or below the texture draws unseeded" arms still hold because the
`row < 0 || row >= uTexRows` early return fires ahead of the aggregation loop. The dim ratio
moved 0.435 to 0.439 against a band of 0.45 plus or minus 0.12. That number is the arm that
settles the aggregate: a SUM over 13 rows would saturate `t` and collapse the distinct
colour count, and MAX leaves the ratio where it was.

## WP-A close

### The gates, whole, at `fc0c8e55`

Run from `frontend/` except the last, which is from the repo root.

```
> npx tsc -b
tsc exit=0

> npx vitest run
 Test Files  193 passed (193)
      Tests  2549 passed (2549)
   Duration  100.62s

> npm run headless:heatmap
HEATMAP GATE OK - ring wrapped, getError zero, book drawn, the injected gap is a scar
and nothing else is, the distrusted run drew a dimmed book; zero console errors.
Shot in .artifacts/p3-heatmap-dev.png

> npm run check:no-legacy-client
check-no-legacy-client: CLEAN - no residual client/ references.   (exit 0)

> python -m ruff check --no-cache src scripts tests
All checks passed!                                               (exit 0)
```

Ruff is run because §6 asks for it. WP-A touches no Python, so it is a control rather
than a result: it says the tree the frontend work sits on is clean, not that anything in
this package was linted by it.

### §6, item by item

WP-A owns five of the eight criteria. The other three are WP-B and WP-C, and they are
listed here with who owns them so the close is not read as a claim about them.

| §6 criterion | Owner | State |
| --- | --- | --- |
| Resting level at least 4 CSS px at max zoom-out | WP-A (arithmetic) and WP-B (resting band) | The arithmetic is pinned by `priceBins.test.ts` and live in the shader; the headless gate paints a 13-tick bin on its pane. The resting BAND is WP-B. |
| Settings popover with §3.4's controls; OVERLAYS carries no heatmap control | WP-A | Built, `HeatmapPopover.tsx`, 14 arms. The OVERLAYS half was already true at the base commit and is not WP-A's to change. |
| Flame icon toggle; the three existing toolbar tests pass unchanged | WP-A | Done. The three arms are untouched in `fc0c8e55` and are the positive control for the icon swap. |
| "Key Levels" and "Resting orders" labels; DE-42 | WP-C | Closed by WP-C at `71038e80`, `d0ad6458`, `f0c02e11`, `34a5ba7c`. Not WP-A's files. |
| Resting bars never overlap; sizes sum when merged | WP-B | Not started. |
| Profile rows never thinner than 4 px; POC still highlighted | WP-B | Not started. |
| Four gates clean; red commit before every behaviour commit; mutation results in the report | WP-A | Gates above. Seven behaviour commits, each with its own red commit ahead of it: `fb646f10`/`6370d2c0`, `c4387b87`/`a23a926c`, `e55f181f`/`4e4653f7`, `65880588`/`f2e4f206`, `b9cdef68`/`aba23284`, `f8337173`/`855c6854`, `fce0055e`/`fc0c8e55`. The two are not always adjacent in `git log`, because the other session's WP-C commits and this file's own `tasks(heatmap):` commits land between them; they are adjacent among WP-A's own. 95 mutant rows across the tables in this file. |
| D-row appended; STATUS block current; reviewer report on disk | WP-A for the first two | D500 is in `docs/work-inventory.md` at `81831418`. This STATUS block is current as of this commit. The reviewer report is the operator's dispatch to make and is not on disk for WP-A. |

**One discrepancy in §6 itself, and it is the criterion's arithmetic rather than the
build.** It reads "the nine controls of §3.4" and §3.4 lists eight distinct controls: six
checkboxes (Show heatmap, Volume filter, Use contracts, Hover info, Light mode, Hide
candles), the palette `Seg`, and the threshold control. All eight are built. Nine is
reachable only by counting the threshold as two, which is exactly what the panel must not
do: the threshold is ONE control whose identity follows the unit, so the field on screen
is always the one the shader reads, and `swaps to the contracts field when the unit
changes` is the arm that pins it. Read the criterion as eight.

### What WP-A leaves for whoever picks up the plan

- The `ChartPage` wiring the plan schedules as step 10 landed early, in `aba23284` and
  `855c6854`, because both halves were needed for `npx tsc -b` to pass at their own steps.
  Step 10 is therefore the close alone.
- `DrawContext.tickSize` is now REQUIRED and is fed from the HELLO facts, reading `0`
  until they land. WP-B bins in ticks off that field and must fall back rather than divide
  by zero. Four test fixture builders were widened to carry it (Deviation 8).
- `Check` and `NumberField` in `components/fields.tsx` gained an optional `disabled`.
  `OverlayPopover.tsx` does not pass it and is unchanged by it, so WP-C is unaffected.
