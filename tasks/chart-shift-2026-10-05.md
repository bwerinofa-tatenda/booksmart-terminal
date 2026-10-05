# Chart shift: a toggle for room to the right, and live graphics that run to the end of the chart

```
STATUS: THE IMPLEMENTER IS RUNNING. Nothing is merged and nothing is deployed. The request and my readings of it are in `tasks/operator-rulings.md` (2026-10-05, the chart shift entry) and the decision row is D629.
LAST UPDATED: 2026-10-05T07:21:27Z (pasted), by the dispatching session, at the dispatch.
DONE:
- The ruling entry and D629 (`d0b3a520`).
- The read of the chart and heatmap engines on `211d6751`; the Premises below.
- This plan and the brief (`3acb14de`).
- The worktree `D:\bs-worktrees\bs-chart-shift`, branch `chart-shift`, cut from `3acb14de`. Its `frontend\node_modules` is a junction to the main tree's.
NEXT: DISPATCHED at 2026-10-05T07:21Z, `sonnet-implementer-high` (Sonnet 5.5 at high), one leg.
- Scope: `tasks/chart-shift-brief-2026-10-05.md`, whole, in the worktree above. Red commit, then green.
- Commit it reads: `3acb14de`. A line it cites resolves with `git show 3acb14de:<path>`.
- Report path: `D:\bs-worktrees\bs-chart-shift\tasks\chart-shift-report-2026-10-05.md`.
- What it left: `git -C D:\bs-worktrees\bs-chart-shift log --oneline 3acb14de..HEAD`, then `git -C D:\bs-worktrees\bs-chart-shift status --short`.
- When it returns, or if this session died: read the report, then run the steps under `## Steps`. If the log shows a red commit and no green one, re-dispatch on the same brief with the report as the starting point.
DECIDED:
- The design decisions S1 to S9 in `## Decisions` (mine).
- This plan was written by the dispatching session on Opus 5.5, not by a planner leg: the engines were already read in this session, and a planner would have read them again to reach the same nine decisions.
- Review need check: no review leg. The change is frontend only and two reverts undo it. Its one part a unit test can't show, the shader branch, gets a pixel phase in the headless gate, and the dispatching session reads the green diff against the brief, runs the gates, and runs two mutants: the stale-heat condition and the `max` in the pad.
- The implementer is `sonnet-implementer-high`. The dispatching session keeps the type check, the whole vitest run, ESLint on the changed files, the pixel gate and the mutants.
- No deploy by this session. The bundle goes out with the operator's next `scripts/deploy.ps1`.
- THE MERGE TO `main` IS HELD (2026-10-05T07:33:36Z, pasted). The heatmap session (e0) reported that the operator confirmed one deploy today, 21:00Z to 22:00Z, run by that session from `main`, so anything on `main` at that hour ships. D629 has the operator's go for the code and no word on a deploy. The red and green commits stay on `chart-shift` until the operator says to ship D629 with that deploy, or until e0 reports the deploy ended. The gates of `## Steps` 1 to 4 run in the worktree and don't wait. No whole vitest run, pixel gate, or other heavy job from 20:55Z until e0's "deploy ended".
OPEN:
- The operator's: does D629 ship with the 21:00Z deploy, or wait for the next one? Asked in the reply of 2026-10-05T07:33Z. To ship today, the merge has to be on `main` before 20:55Z with the gates green.
- Not measured: how long the hold drops at a bar open on the live feed. By mechanism (P11) it is at most the time to the next live column. It is read in the look after the deploy.
```

## CONTRACT

**FROZEN:** 2026-10-05

Deliverables.

1. A toggle on the chart toolbar, straight after the scroll wheel control, with a left-pointing
   arrow-to-line icon. Off by default, kept per product, and it survives a reload.
2. With the toggle on and the chart at its live edge, the gap between the newest bar and the price
   axis is at least 10% of the plot width. With it off, the chart is laid out as it is today.
3. While the heatmap's newest column reaches the open of the developing bar, the heatmap draws that
   column from where its data stops to the plot's right edge, and the readout under the pointer
   reads it there.
4. With the heatmap not painting, the shaded band of the session that holds the newest bar ends at
   the plot's right edge.

The checks that decide done.

- The tests of the brief's section 8 are committed red first and pass after the green commit.
- `npx tsc -b` exits 0, and the whole `npx vitest run` shows no failure.
- `node scripts/headless-heatmap.mjs` exits 0 with its new phase, and phases 1 to 3 unchanged.
- Two mutants are killed: the hold with its staleness condition removed, and the pad with the
  larger-of replaced by the shift's value.

Anti-goals.

- No change to the count of bars in view, to panning, or to zooming.
- No hold on a heat feed that stopped before the developing bar opened.
- No new setting beyond the one toggle, and no draggable margin.
- No change to the level lines, the last-price line or the drawings.
- No deploy by this session.

## Premises

Read on `211d6751` on 2026-10-05. Nothing under `frontend/` changed between it and the worktree's
base: `git diff --name-only 211d6751 3acb14de -- frontend` lists 0 files, and the same command
without the path lists 6.

| # | Claim | Label | Evidence |
| --- | --- | --- | --- |
| P1 | One function decides the gap right of the newest bar, and the x layout, the crosshair, the drag, the zoom anchor and the plot frame take it from there. | measured | `ChartEngine.ts:852-865` (`rightEdgePad`); its callers at `:874`, `:1006` and `:1212` |
| P2 | That function returns 0 unless the newest bar is the rightmost bar in view. | measured | `ChartEngine.ts:860`, `if (n <= 0 \|\| vo + vc < n) return 0` |
| P3 | The heatmap's last run already spans the gap, and no fetch asks for its time. | measured | `heatRegions.ts:47-55` and `:64-67`; pinned at `heatRegions.test.ts:32` and `:90` |
| P4 | The colour stops at the newest column because the shader paints `uUnseeded` for `k >= uCount`. | measured | `HeatmapEngine.ts:99-102` |
| P5 | `draw(regions)` builds each region's window from `fromMs` and `toMs` alone. | measured | `HeatmapEngine.ts:839` |
| P6 | jsdom has no WebGL2, so the unit seam for the shader's integers is `engine.view`, and only the headless gate sees a pixel. | measured | `engineWindow.test.ts:12`; `drawableRegions.ts:7-8` |
| P7 | The headless gate's phase 3 asserts that nothing is drawn past the newest column, on a window with no hold. | measured | `headless-heatmap.mjs:404-453` |
| P8 | Lines already reach the plot's right edge: level, option and zero-gamma lines, the last-price line, and a drawn horizontal line. | measured | `levelsOverlay.ts` (`W - gut`); `ChartEngine.ts:1459`; `drawings.ts:78` |
| P9 | A session band's fill ends at its last bar's slot, and is off while the heatmap paints. | measured | `ChartEngine.ts:1230-1235` |
| P10 | A column's bucket is `ceil(ts / period) - 1`, so bucket `i` covers `(i * period, (i + 1) * period]`. | measured | `ring.ts:46-48` |
| P11 | The hook drains the live mailbox onto the grid every frame, so the newest bucket follows the clock. | mechanism | `useChartHeatmap.ts:11-13`; not timed |
| P12 | A boolean toolbar setting is a pressed icon button in a `seg tf` group, and a new store field needs a version bump. | measured | `ChartToolbar.tsx:136-140`; `chartSettings.ts:85-89` |
| P13 | `ArrowLeftToLine` is in the installed `lucide-react`. | measured | `find node_modules/lucide-react/dist -name "arrow-left-to-line*"` returned the `.mjs`; the `.d.ts` names it 5 times |
| P14 | `sampleAt` returns `null` where the ring holds no column, and the hover reads time linearly inside the run under the pointer. | measured | `HeatmapEngine.ts:637-645`; `useChartHeatmap.ts:385-392` |
| P15 | Today's gap is 4 slots, with a floor of 28 px. | measured | `ChartEngine.ts:90` and `:92` |
| P16 | A 4-slot gap is under 10% of the plot once more than 36 bars are in view. | mechanism | `4 / (36 + 4) = 0.1` |
| P17 | `81 * 0.1 / 0.9` is not 9 in floating point, so the gap is computed in whole numbers. | mechanism | IEEE 754 doubles; the brief's boundary arm at 81 and 82 bars pins it |

## Decisions

All mine. The operator's words are in `tasks/operator-rulings.md`.

- **S1, the gap.** With the shift on, `rightEdgePad` returns the larger of today's pad and
  `ceil(bars in view / 9)`. Under about 36 bars in view today's gap is already 10% or more, and the
  toggle changes nothing there (P16).
- **S2, the view.** The count of bars in view doesn't change, so the bars get about a tenth
  narrower. Rejected: dropping bars off the left to keep the bar width, which moves the zoom the
  trader set.
- **S3, the setting.** `shift` on `ProductChartSettings`, default `false`, version 2 to 3.
- **S4, the button.** A pressed icon button in its own group straight after the wheel control. Its
  title is MetaTrader's name for the same thing, which is the name the operator used.
- **S5, the hold.** The last run carries `holdFromMs`, the open of the developing bar. The window
  view gains `hold`, the count of columns after the last drawn one that repeat it, and the shader
  repeats the last drawn column that many times.
- **S6, still live.** The hold applies only while the newest column's bucket closes at or after
  `holdFromMs` (P10). A column that closes exactly at the bar's open counts, so the hold doesn't
  blink at every bar open when the grid lines up with the bars.
- **S7, the readout.** `sampleAt` takes the same `holdFromMs` and reads the newest column after it,
  through the one shared test `holdsNewest`.
- **S8, the session shading.** The band that holds the newest bar ends at the plot edge when the
  view has a gap.
- **S9, the pixel gate.** One new phase in `scripts/headless-heatmap.mjs`, drawn through
  `sampleRegions`, because that is the path the chart takes (P5) and a whole-canvas window isn't.

## Steps

The steps, the tests and the commands are the brief's: `tasks/chart-shift-brief-2026-10-05.md`.
After the implementer returns, the dispatching session:

1. reads the green diff against the brief;
2. runs `npx tsc -p tsconfig.app.json --noEmit` and the same for `tsconfig.node.json` in the
   worktree, then ESLint on the changed files;
3. runs the two mutants and reverts each;
4. runs `npx vitest run --maxWorkers=2 --minWorkers=1` and `node scripts/headless-heatmap.mjs`;
5. once the hold in STATUS lifts, cherry-picks red then green onto `main`, runs
   `npx tsc -b --force` there, and pushes;
6. removes the `node_modules` link with `cmd /c rmdir`, then the worktree and the branch.
