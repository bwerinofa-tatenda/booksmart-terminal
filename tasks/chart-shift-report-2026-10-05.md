# Chart shift: implementer report

```
STATUS: RED COMMITTED (sha in DONE). Green not started.
LAST UPDATED: 2026-10-05, at the red commit
DONE:
- Step 0 baselines: 12 existing section 8 files, 349 passed, 0 failed (table below).
- Red commit: see the sha line under "Red" below (filled in by the green commit's report update).
NEXT: green commit: section 6 implementation incl. headless-heatmap.mjs phase 3b, then the section 8 files and the three directory runs.
OPEN:
- The headless phase is written but not run (caller runs it). It sits in the GREEN commit, because it
  fails without the implementation.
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
