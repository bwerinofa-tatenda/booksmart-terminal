# Brief: the chart shift toggle, and live graphics that run to the end of the chart (D629)

You are `sonnet-implementer-high`. This file is your contract. The plan behind it is
`tasks/chart-shift-2026-10-05.md`; read its `## CONTRACT` and `## Decisions` once, and work from
this file. The decision row is D629 in `docs/work-inventory.md`; you don't edit that file.

## 1. Where you work

- Worktree: `D:\bs-worktrees\bs-chart-shift`, branch `chart-shift`.
- Base: the sha the dispatch line gives you. Your first command is
  `git -C D:\bs-worktrees\bs-chart-shift rev-parse HEAD`, and it must print that sha.
- `frontend\node_modules` in the worktree is a link into the main tree. Never run `npm install`,
  `npm ci`, `git clean` or `npm run build`. Never remove that link.
- PowerShell is the shell. Start each command with `Set-Location D:\bs-worktrees\bs-chart-shift\frontend;`.
- Report file: `tasks/chart-shift-report-2026-10-05.md` in the worktree. Create it with its `STATUS`
  block before your first edit. Commit it with each commit it describes.

## 2. Before every vitest run

Run this, and go on only when it prints `0`:

```powershell
@(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*deploy[.]ps1*' }).Count
```

If it prints anything else, wait two minutes and ask again. After five tries, stop and report.

Every vitest command carries `--maxWorkers=2 --minWorkers=1`, because the host is short of memory.

## 3. What the change is

Two things, shipped together.

1. A toggle on the chart toolbar. With it on, the gap to the right of the newest bar is at least 10%
   of the plot width.
2. A rule: a graphic that is continuous and still live runs to the plot's right edge and doesn't
   stop at the newest bar. Two graphics stop there today: the heatmap, and the session shading.

## 4. Names and literals that are already decided

Use these exactly. Each is a decision, not a suggestion.

| Thing | Value |
| --- | --- |
| Store field | `shift: boolean` on `ProductChartSettings`, default `false` |
| Store version | `CHART_SETTINGS_VERSION = 3` |
| Engine and controller method | `setChartShift(on: boolean): void` |
| Engine constant | `SHIFT_BARS_PER_GAP_SLOT = 9`, with the one comment line `// One gap slot per nine bars is 10% of the plot (D629).` |
| Toolbar group | `<div className="seg tf" role="group" aria-label="Chart shift">` |
| Toolbar button title | `Shift end of chart from right border` |
| Toolbar icon | `ArrowLeftToLine` from `lucide-react`, `size={12} strokeWidth={1.6}` |
| Region field | `holdFromMs?: number` on `HeatRegion` and on `DrawRegion` |
| Window field | `holdFromMs?: number` on `TimeWindowQuery` and on the window `setWindow` takes |
| View field | `hold: number` on `TimeWindowView` |
| Shared test | `holdsNewest(newest: number, holdFromMs: number \| undefined, periodMs: number): boolean`, exported from `timeWindow.ts` |
| Shader uniform | `uHold` (int) |
| Readout | `sampleAt(tMs: number, price: number, holdFromMs?: number)` |

## 5. Step 0: baselines

Before any edit, run the existing test files of section 8 once (the guard first) and write each
file's `passed` count in the report. Every one must pass. If one fails before your change, stop.

## 6. The behaviour, file by file

Write the code yourself. Each item names the file, the symbol, and what it must do. A comment
carries only a why the code can't show, in at most three lines.

### 6.1 `frontend/src/store/chartSettings.ts`

- `ProductChartSettings` gains `shift`. `CHART_DEFAULTS.shift` is `false`.
- `withChartDefaults` coerces it with the same `bool` helper `markerInfo` and `heatmap` use.
- `CHART_SETTINGS_VERSION` becomes 3. The comment above it already says why a new field needs it.

### 6.2 `frontend/src/features/chart/ChartToolbar.tsx`

- Directly after the wheel `Seg` (`ariaLabel="Scroll wheel mode"`), add the group of section 4 with
  one `button type="button"`. `aria-pressed` is `chart.shift`. A click writes
  `setChart(product, { shift: !chart.shift })`.
- It is a pressed icon button, like the marker info button in the same file. No new CSS and no
  inline style: the `seg tf` classes already carry the tokens and the focus ring.

### 6.3 `frontend/src/features/chart/ChartPage.tsx` and `ChartController.ts`

- `ChartPage`: one more effect beside the `setMarkerInfo` one, calling
  `controller?.setChartShift(chart.shift)`, keyed on `[controller, chart.shift]`.
- `ChartController.setChartShift` forwards to the engine, like `setHeatmapShown`.

### 6.4 `frontend/src/features/chart/engine/ChartEngine.ts`: the gap

- `setChartShift(on)` stores the value and calls `this.invalidate()`, as `setHeatmapShown` does.
- `rightEdgePad`: where it returns 0 today, it still returns 0. Where it returns a pad today, and the
  shift is on, it returns the larger of that pad and `Math.ceil(vc / SHIFT_BARS_PER_GAP_SLOT)`. That
  is the smallest whole number of slots that is at least 10% of the plot, from
  `pad / (vc + pad) >= 0.1`. Keep it in whole numbers: `81 * 0.1 / 0.9` is `9.000000000000002` in
  floating point, and its ceiling is 10. This covers the narrow-pane branch too.
- Change nothing else about the view. `view.cnt` doesn't move when the toggle does.

### 6.5 `frontend/src/features/chart/engine/ChartEngine.ts`: the session shading

- In `draw`, in the session shading loop: when the view has a right-edge pad (`slots` is greater
  than the count of visible bars) and the band holds the newest visible bar (`band.to` is the last
  index of the visible bars), the fill's right edge is the plot's right edge, `W - gut`.
- Every other band keeps the edge it has today. The label, the per-session gate and the
  `!this.heatmapShown` condition don't change.

### 6.6 `frontend/src/features/heatmap/chart/heatRegions.ts`

- When the last run gets its pad, it also gets `holdFromMs`: the open of its last bar, in
  milliseconds. No other run carries the field, and a view with no pad carries it nowhere.
- `unionWindow` doesn't change.

### 6.7 `frontend/src/features/heatmap/engine/timeWindow.ts`

- `holdsNewest(newest, holdFromMs, periodMs)` is true when `holdFromMs` is given and
  `newest >= absIdxOfClose(holdFromMs, periodMs)`. In words: the newest column's bucket closes at
  or after that instant.
- `resolveTimeWindow` returns `hold`: the count of window columns after the last drawn one that
  repeat it. It is `windowLast - lastAbsIdx` when all three hold, and 0 otherwise:
  1. `count > 0`;
  2. the last drawn column is the ring's newest (`lastAbsIdx === newest`);
  3. `holdsNewest(newest, holdFromMs, periodMs)`.
- `hold` never changes `count`, `firstOffset`, `firstAbsIdx`, `firstSlot` or `windowColumns`.
- `viewForRing`: its `window` parameter accepts the optional `holdFromMs` and passes it on. Its two
  early returns (no column, and a `null` window) return `hold: 0`.

### 6.8 `frontend/src/features/heatmap/engine/HeatmapEngine.ts`

- `setWindow` and the private `window` field accept the optional `holdFromMs`.
- `draw(regions)`: the window it sets for each region carries that region's `holdFromMs`.
- `drawQuad` uploads `view.hold` to `uHold`, and `initGl` registers the uniform with the others.
- Fragment shader, `main`: a pixel whose `k` is in `[uCount, uCount + uHold)` samples the last
  drawn column (`k = uCount - 1`) and goes on down the normal path. A pixel with `k < 0`, or with
  `k >= uCount + uHold`, paints `uUnseeded` as today. Keep the comment to three lines.
- `sampleAt(tMs, price, holdFromMs?)`: when `tMs` falls after the newest column
  (`absIdxOf(tMs, periodMs) > lastAbsIdx`) and `holdsNewest` is true for the newest column, it
  samples the newest column. In every other case it does what it does today.

### 6.9 `frontend/src/features/heatmap/chart/useChartHeatmap.ts`

- `onPointerMove` passes the region's `holdFromMs` as `sampleAt`'s third argument.

### 6.10 `frontend/scripts/headless-heatmap.mjs`: one new phase

Write it. Don't run it; the caller runs it. Put it straight after phase 3, and add its lines to the
header comment that lists the phases.

- Draw through `probe.sampleRegions(y, regions)`, the way the two-region phase does, with ONE region
  over the whole canvas width that carries phase 3's `fromMs` and `toMs`. This is the path the
  chart uses, and a whole-canvas `setWindow` would not exercise it.
- Arm 1, held: `holdFromMs` equal to the window's `fromMs`. Every pixel of phase 3's `future` set
  differs from `UNSEEDED`, and equals the pixel that samples the newest column. Derive that pixel's
  index from the view (the last pixel whose window column is `firstOffset + count - 1`), the way
  phase 2's `colAt2` maps a pixel to a column. Don't hardcode it.
- Arm 2, the data survives: the `past` set still holds at least 8 distinct colours.
- Arm 3, the control: `holdFromMs` equal to the window's `toMs`. The `future` set is `UNSEEDED`
  again, as phase 3 found it.
- Phases 4 onward must read the state they read today. `sampleRegions` restores the window itself;
  confirm that in the engine and say so in the report.

## 7. The red commit

One commit: the test changes of section 8, plus two inert stubs so each arm fails on its assertion
and not on a missing method: `ChartEngine.setChartShift` and `ChartController.setChartShift`, each
with an empty body. Nothing else under `src/` that isn't a test.

Run the files of section 8 (the guard first). In the report, give for each file the `failed` and
`passed` counts and the first line of one failure. Every new arm that describes changed behaviour
fails on its assertion. The one exception is the `holdsNewest` arm, which fails because the function
isn't there yet. A new arm that is a control (the shift off, a view scrolled back, a window with no
`holdFromMs`) passes at red; list those in the report so the count can be checked. Every arm that
was there before, and that you didn't touch, passes.

## 8. Tests

Assert through the seam: a return value, a rendered attribute, a recorded draw call, a store read.
No assert on a private field. No sleep. The name says the intent.

### 8.1 `frontend/src/store/chartSettingsShift.test.ts` (new)

Follow `chartSettingsHeatmap.test.ts`. The seeded blob is `version: 2` and carries the six fields
that slice has today.

- Every product rehydrates `shift === false`, and not `undefined`.
- One whole-object arm: a product keeps every field the blob carried, plus `shift: false`.
- An explicit `shift: true` survives a fresh store.
- With nothing stored, `shift` is `false`.

In `chartSettings.migration.test.ts` and `chartSettingsHeatmap.test.ts`, the one whole-object
expectation of each gains `shift: false`. The slice is the contract there, and it grew.

### 8.2 `frontend/src/features/chart/ChartToolbar.test.tsx`

A new `describe`, shaped like the marker info one.

- Rendered with defaults, the button titled `Shift end of chart from right border` has
  `aria-pressed="false"`.
- A click writes `shift: true` for `gc`, leaves `nq` at `false`, and the button reads
  `aria-pressed="true"`. A second click returns it.
- In `#chartbar`, the `Chart shift` group is the child straight after the `Scroll wheel mode` group
  (its index is the wheel group's plus one).

### 8.3 `ChartPage.settings.test.tsx` and `ChartController.test.ts`

- Page: `setChartShift` joins the named controller spies. It is called with `false` at mount and
  with `true` after the store's `shift` turns on, like the `setMarkerInfo` arms.
- Controller: `setChartShift(true)` reaches the engine's `setChartShift` with `true`, like the
  `setHeatmapShown` forward.

### 8.4 `frontend/src/features/chart/engine/plotFrame.test.ts`: the gap, as integers

`getPlotFrame().slots` is the seam. Derive each expected number from the fixture and write it as a
literal with a one-line comment, as the file's existing arms do. Check that today's pad in each
fixture is below the shift's, or the arm pins nothing; widen the pane if it isn't.

- Control: shift off, 90 bars in view at the live edge. `slots` is what it is today.
- Shift on, same view: `slots` is `90 + 10`.
- The boundary of the ceiling: 81 bars in view gives `81 + 9`, and 82 gives `82 + 10`.
- Shift on, scrolled back from the live edge: `slots` equals the bars in view.
- Shift on, 20 bars in view at the live edge: `slots` is the same as with the shift off, because
  today's pad is already more than 10% there.

### 8.5 `frontend/src/features/chart/engine/ChartEngine.test.ts`

Beside the right-edge gap `describe`:

- Shift on, at the live edge: the newest candle's centre is at `(vc - 0.5) / slots` of the plot
  width, with the `slots` of 8.4, and the same view with the shift off puts it further right.
- The setter books its own frame: with a recording `raf`, as the session shading `describe` does,
  `setChartShift(true)` followed by running the booked frames moves the newest candle. No draw is
  called by hand.

Beside the session shading `describe`. The recorder there keeps only `y` and `h`; let it keep `x`
and `w` as well, which changes no existing arm.

- At the live edge with the heatmap not shown, the LONDON fill's right edge (`x + w`) is the plot's
  right edge. Today it is `3 / slots` of it.
- The control: bars that run from LONDON into the session after it. The LONDON fill ends at its own
  last bar's slot and doesn't reach the plot edge. Read `golden.sessions` for the hour.

### 8.6 `frontend/src/features/heatmap/chart/heatRegions.test.ts`

- The two whole-object expectations with a pad gain `holdFromMs`: `600_000` for the three-bar
  fixture, `2_100_000` for the gapped one.
- In the gapped padded fixture, the first run has no `holdFromMs`.
- A view with no pad has no `holdFromMs` on any run.

### 8.7 `frontend/src/features/heatmap/engine/timeWindow.test.ts`

Each existing whole-object expectation gains `hold: 0`. New arms, on `resolveTimeWindow`:

- A window that runs 5 columns past the newest, with a `holdFromMs` the newest column reaches:
  `hold` is 5 and `count` is what it is without the hold.
- The same window with no `holdFromMs`: `hold` is 0.
- The boundary, as a pair: `holdFromMs` at the newest column's close gives a hold above 0, and one
  millisecond later gives 0.
- A window that ends at or before the newest column, with a reached `holdFromMs`: `hold` is 0.
- A window entirely after the ring, with a `holdFromMs` at or before the ring's newest close:
  `count` is 0 and `hold` is 0.

And on `holdsNewest`: `undefined` gives false.

### 8.8 `engineWindow.test.ts`, `engineBins.test.ts`, `useChartHeatmap.test.tsx`

- `engineWindow.test.ts`: the two whole-object expectations gain `hold: 0`. New arm: after
  `setWindow` with a window 5 columns past the newest and a reached `holdFromMs`, `engine.view.hold`
  is 5.
- `engineBins.test.ts`, where `sampleAt` is tested: at a time after the newest column, with a
  reached `holdFromMs`, `sampleAt` returns what it returns at the newest column's own time (first
  show that one is not `null`). With no `holdFromMs` it returns `null`. With a `holdFromMs` the
  newest column doesn't reach, it returns `null`.
- `useChartHeatmap.test.tsx`, the hover `describe`: over the padded last run
  (`plotFrame({ slots: 9 })`), `sampleAt`'s third argument is that run's `holdFromMs`. Over the
  first run it is `undefined`.

## 9. The green commit

One commit with the implementation of section 6. Then:

1. Run the files of section 8 (the guard first). Every file passes. Write the counts in the report
   beside the baselines.
2. Run these three once, the guard before each, and write the totals in the report:
   `npx vitest run src/store --maxWorkers=2 --minWorkers=1`, then the same for
   `src/features/chart`, then for `src/features/heatmap`.
3. If a file outside section 8 fails only because a whole-object expectation of the chart settings
   slice, of a heat region or of `TimeWindowView` is now one field short, add the field, name the
   file in the report, and amend nothing else in it. Any other failure outside section 8: stop.

`npx tsc`, the whole `npx vitest run` and the pixel gate are the caller's. Report them as not run.

## 10. Commits

- Path-scoped: `git add <new files>`, then `git commit --only -F <message file> -- <paths>`.
- Red: `test(chart): pin the chart shift and the held heat column`.
- Green: `feat(chart): add the chart shift and hold live graphics`.
- A body of two or three plain sentences. No em dash, no double hyphen as a dash, no attribution
  line of any kind. Never `--no-verify`. If the hook refuses, fix what it names.

## 11. What you don't do

- No file outside `frontend/src/store/`, `frontend/src/features/chart/`,
  `frontend/src/features/heatmap/`, `frontend/scripts/headless-heatmap.mjs` and your report.
- No new setting, popover entry, CSS rule, or keyboard shortcut. No change to `frontend/DESIGN.md`.
- No change to how far the view pans or zooms, and none to `view.ts`.
- No change to the level lines, the last-price line or the drawings. They already reach the edge.
- No hold on any run but the last, and none on a window that has no `holdFromMs`: `/dev/heatmap`
  and phases 1 to 3 of the pixel gate must draw what they draw today.
- No deploy, no build, no `.env` file, no database, no container.

## 12. When to stop

Stop, write why in the report under `OPEN`, and return, if:

- the base sha doesn't match, or a section 8 file fails at step 0;
- the deploy guard never prints `0`;
- a test outside section 8 fails for a reason section 9 doesn't cover;
- the code contradicts this brief in a way that changes a result. Take the reading closest to
  section 3 only when the difference is a name or a line that moved.

## 13. What you return

The two commits (sha and subject), the counts per file against the baselines, the three directory
totals, any file touched outside section 8, and every `OPEN` item.
