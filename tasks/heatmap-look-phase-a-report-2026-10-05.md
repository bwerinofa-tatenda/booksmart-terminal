# Heatmap look phase A report (D628)

STATUS: complete; both commits made, worktree clean
LAST UPDATED: 2026-10-05
DONE: A1 red tests, 2948dca5 `test(chart): pin the session veil under the heatmap`; A2 product code, a4322778 `feat(chart): drop the session veil under the heatmap`
NEXT: the caller's step A3 (tsc -b --force, whole vitest run, check:no-legacy-client, the mutant)
OPEN: none

## Vitest runs

| Step | Command | Summary | Commit |
|---|---|---|---|
| A1 red | `npx vitest run src/features/chart/engine/ChartEngine.test.ts` | 2 failed, 150 passed (152) | 2948dca5 |
| A1 red | `npx vitest run src/features/chart/ChartController.test.ts` | 1 failed, 38 passed (39) | 2948dca5 |
| A1 red | `npx vitest run src/features/chart/ChartPage.settings.test.tsx` | 4 failed, 9 passed (13) | 2948dca5 |
| A2 green | `npx vitest run src/features/chart/engine/ChartEngine.test.ts` | 152 passed (152) | a4322778 |
| A2 green | `npx vitest run src/features/chart/ChartController.test.ts` | 39 passed (39) | a4322778 |
| A2 green | `npx vitest run src/features/chart/ChartPage.settings.test.tsx` | 13 passed (13) | a4322778 |

The deploy guard printed 0 before every run.

## Step 1 failed arms

- ChartEngine — session shading under the heatmap > drops the veil and keeps the label while the heatmap is shown: `TypeError: engine.setHeatmapShown is not a function`
- ChartEngine — session shading under the heatmap > brings the veil back on its own when the heatmap stops painting: `TypeError: engine.setHeatmapShown is not a function`
- (control arm "draws the veil and the label while the heatmap is not shown" passed)
- ChartController — the heatmap-shown wire reaches the engine > forwards the value it was given: `Error: setHeatmapShown does not exist`
- ChartPage settings > tells the engine the heatmap is shown while it paints: `expected "spy" to be called with arguments: [ true ]`, Number of calls: 0
- ChartPage settings > tells the engine the heatmap is not shown while it is off: `[ false ]`, Number of calls: 0
- ChartPage settings > tells the engine the heatmap is not shown when it is on and cannot paint: `[ false ]`, Number of calls: 0
- ChartPage settings > pushes a later change to the heatmap being shown: `[ true ]`, Number of calls: 0

## End state

```
a4322778 feat(chart): drop the session veil under the heatmap
2948dca5 test(chart): pin the session veil under the heatmap
447bfb92 tasks: log the hold on the track B plan
```

`git status --porcelain` printed nothing.

## Differences from the brief or the plan

None. Every find text matched once, every count and failure reason matched. The first shell command of the brief (`git rev-parse HEAD` through the Bash tool) failed with a spawn error (ENAMETOOLONG), so it was run in PowerShell instead; it printed the base sha, and `log main..HEAD` printed nothing.
