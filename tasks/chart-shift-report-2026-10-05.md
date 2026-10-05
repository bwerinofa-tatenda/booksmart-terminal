# Chart shift: implementer report

```
STATUS: FIX ROUND 1 COMMITTED (see "Fix round 1" at the end of this file; sha via git log).
LAST UPDATED: 2026-10-05, fix round 1 on base b897c1fef51248766eb403bc4d4ed98d25a8c2c1
DONE:
- Step 0 baselines: 12 existing section 8 files, 349 passed, 0 failed (table below).
- Red commit 1c779f8e: test(chart): pin the chart shift and the held heat column
- Green commit: feat(chart): add the chart shift and hold live graphics (section 6 plus headless phase 3b).
- Section 8 files plus the new store file: 381 passed, 0 failed. Directory totals below.
NEXT: the caller runs npx tsc -b, the whole npx vitest run and the headless pixel gate.
OPEN:
- tsc, whole vitest and the headless pixel gate: not run (the caller's). Phase 3b passes
  `node --check` only; it has never run against a browser.
- Decision on the pixel reference, see "Decisions" below.
```

## Baselines (step 0), before any edit

Deploy guard printed `0` before the run. Base sha checked: `3acb14de421be1d2c7f48399970fa4e1736da3b2`.

| File | passed | failed |
| --- | --- | --- |
| src/store/chartSettings.migration.test.ts | 12 | 0 |
| src/store/chartSettingsHeatmap.test.ts | 4 | 0 |
| src/features/chart/ChartToolbar.test.tsx | 4 | 0 |
| src/features/chart/ChartPage.settings.test.tsx | 13 | 0 |
| src/features/chart/ChartController.test.ts | 39 | 0 |
| src/features/chart/engine/plotFrame.test.ts | 8 | 0 |
| src/features/chart/engine/ChartEngine.test.ts | 152 | 0 |
| src/features/heatmap/chart/heatRegions.test.ts | 11 | 0 |
| src/features/heatmap/chart/useChartHeatmap.test.tsx | 68 | 0 |
| src/features/heatmap/engine/engineBins.test.ts | 26 | 0 |
| src/features/heatmap/engine/engineWindow.test.ts | 4 | 0 |
| src/features/heatmap/engine/timeWindow.test.ts | 8 | 0 |
| total | 349 | 0 |

`chartSettingsShift.test.ts` is new, so it has no baseline.

## Red

Stubs: `ChartEngine.setChartShift` and `ChartController.setChartShift`, empty bodies.

| File | failed | passed | First line of one failure |
| --- | --- | --- | --- |
| chartSettings.migration.test.ts | 1 | 11 | expected { timeframe: '1H', ... (4) } to deeply equal { ... (5) } |
| chartSettingsHeatmap.test.ts | 1 | 3 | same, one field short |
| chartSettingsShift.test.ts (new) | 4 | 0 | expected undefined to be false |
| ChartToolbar.test.tsx | 3 | 4 | Unable to find an element with the title: Shift end of chart from right border |
| ChartPage.settings.test.tsx | 2 | 13 | expected "spy" to be called with arguments: [ false ] |
| ChartController.test.ts | 1 | 39 | expected last "setChartShift" call to have been called with [ true ] |
| plotFrame.test.ts | 2 | 11 | expected 96 to be 100 |
| ChartEngine.test.ts | 3 | 153 | right edge of the LONDON fill: expected 225.43 to be close to 526 |
| heatRegions.test.ts | 3 | 10 | last run of the padded gapped view: expected undefined to be 2100000 |
| timeWindow.test.ts | 8 | 6 | (holdsNewest) TypeError: holdsNewest is not a function |
| engineWindow.test.ts | 3 | 2 | expected undefined to be 5 |
| engineBins.test.ts | 1 | 28 | expected null to deeply equal { price: 3400.7, ... } |
| useChartHeatmap.test.tsx | 1 | 68 | holdFromMs over the padded last run: expected undefined to be 2100000 |

Every arm that was there before and that I didn't touch passes. The arms I changed (the whole-object
expectations that gained `shift: false`, `holdFromMs` or `hold: 0`) fail on that missing field, which
is the intent.

New arms that are controls and pass at red (7):

- plotFrame: shift off at 90 bars (96); shift on scrolled back (90); shift on at 20 bars (24).
- ChartEngine: the session control, LONDON followed by NEW_YORK stops at its own bar.
- heatRegions: a view with no pad carries no `holdFromMs`.
- engineBins: `sampleAt` after the newest column with no `holdFromMs` is null; with a `holdFromMs` the
  newest column doesn't reach is null.

Two deviations from the brief's red expectation, both caused by the field not existing yet:

- The `holdsNewest` arm fails because the function is missing, as the brief said.
- Three `resolveTimeWindow` control arms (no `holdFromMs`; window at or before the newest; window
  after the ring) and the boundary pair assert on `hold`, and at red `hold` is `undefined`, so they
  fail on `expected undefined to be 0` (the pair on a TypeError from `toBeGreaterThan`). They can't
  pass until the field exists. The 8 timeWindow failures are: 2 whole-object, 1 new behaviour, those 3
  controls, the pair, and `holdsNewest`.
- The toolbar arms fail on a missing element (the button isn't rendered yet), not on an `aria-pressed`
  value.

## Green

Deploy guard printed `0` before every vitest run below. Command per file set:
`npx vitest run <files> --maxWorkers=2 --minWorkers=1 --reporter=json`.

| File | baseline passed | green passed | failed | delta |
| --- | --- | --- | --- | --- |
| src/store/chartSettings.migration.test.ts | 12 | 12 | 0 | 0 |
| src/store/chartSettingsHeatmap.test.ts | 4 | 4 | 0 | 0 |
| src/store/chartSettingsShift.test.ts (new) | n/a | 4 | 0 | +4 |
| src/features/chart/ChartController.test.ts | 39 | 40 | 0 | +1 |
| src/features/chart/ChartPage.settings.test.tsx | 13 | 15 | 0 | +2 |
| src/features/chart/ChartToolbar.test.tsx | 4 | 7 | 0 | +3 |
| src/features/chart/engine/ChartEngine.test.ts | 152 | 156 | 0 | +4 |
| src/features/chart/engine/plotFrame.test.ts | 8 | 13 | 0 | +5 |
| src/features/heatmap/chart/heatRegions.test.ts | 11 | 13 | 0 | +2 |
| src/features/heatmap/chart/useChartHeatmap.test.tsx | 68 | 69 | 0 | +1 |
| src/features/heatmap/engine/engineBins.test.ts | 26 | 29 | 0 | +3 |
| src/features/heatmap/engine/engineWindow.test.ts | 4 | 5 | 0 | +1 |
| src/features/heatmap/engine/timeWindow.test.ts | 8 | 14 | 0 | +6 |
| total | 349 | 381 | 0 | +32 |

Directory totals (each run whole, `--maxWorkers=2 --minWorkers=1`):

| Directory | files | tests passed | failed |
| --- | --- | --- | --- |
| src/store | 12 | 147 | 0 |
| src/features/chart | 48 | 978 | 0 |
| src/features/heatmap | 33 | 421 | 0 |

No file outside section 8 failed, so none outside it was edited. Files touched outside section 8:
none. `ChartPage.tsx`, `ChartToolbar.tsx`, `chartSettings.ts`, `HeatmapEngine.ts`,
`timeWindow.ts`, `heatRegions.ts`, `useChartHeatmap.ts`, `ChartController.ts`, `ChartEngine.ts` and
`scripts/headless-heatmap.mjs` are the section 6 targets.

## Decisions

- Pixel reference in headless phase 3b. About 1.9 window columns map to each device pixel in phase 3,
  so the newest column can own no pixel of its own. Instead of deriving the reference pixel from the
  view, the phase draws a separate one-column window on the newest column with no hold and reads its
  colour on the same row; held future pixels must equal it. This differs from the brief's wording and
  is the reading closest to its intent (the held tail shows the newest column).
- `sampleRegions` restores the window it was given (`HeatmapEngine.ts`, the `const held = this.window;`
  and `this.window = held;` pair in `draw`), so the phase's several windows don't leak between reads.
- The ChartEngine session band that holds the newest bar ends at `W - gut` only when `slots > vn`
  and `band.to === vn - 1`; the label, the per-session gate and the `!heatmapShown` condition are
  unchanged.

## Fix round 1

Brief: `tasks/chart-shift-fix-brief-2026-10-05.md` (main, da6f2eb5). Base sha checked: `b897c1fef51248766eb403bc4d4ed98d25a8c2c1`.

- Fix 1: make the `veils` helper in `ChartEngine.test.ts` generic so its result keeps `x` and `w`.
- Fix 2: `newestAbs` in headless phase 3b stops adding `firstOffset`.

Results:

| Command | Result |
| --- | --- |
| `npx tsc -p tsconfig.app.json --noEmit` | no output, exit 0 |
| deploy guard | `0` |
| `npx vitest run src/features/chart/engine/ChartEngine.test.ts` | 156 passed, 0 failed |
| `node --check scripts/headless-heatmap.mjs` | no output, exit 0 |

The pixel gate and the whole vitest run: not run (the caller's). OPEN: none.
