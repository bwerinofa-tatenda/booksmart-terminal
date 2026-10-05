# Chart shift: a toggle for room to the right, and live graphics that run to the end of the chart

```
STATUS: MERGED AND PUSHED, NOT DEPLOYED. The three commits are on `main` (`039f7110`, `25ad0d65`, `6b482a51`) on the operator's "merge now" of 2026-10-05T11:34:11Z, with every gate green. The worktree and the branch are gone and nothing is running. It ships with the next `scripts/deploy.ps1` from any session. The request and my readings of it are in `tasks/operator-rulings.md` (2026-10-05, the three chart shift entries) and the decision row is D629.
LAST UPDATED: 2026-10-05T11:46:29Z (pasted), by the dispatching session, after the merge, the push and the worktree's removal.
DONE:
- The ruling entry and D629 (`d0b3a520`).
- The read of the chart and heatmap engines on `211d6751`; the Premises below.
- This plan and the brief (`3acb14de`).
- The worktree `D:\bs-worktrees\bs-chart-shift`, branch `chart-shift`, cut from `3acb14de`. Its `frontend\node_modules` is a junction to the main tree's.
- Leg 1 (`sonnet-implementer-high`, dispatched 07:21Z, back 07:39Z): red `1c779f8e`, green `b897c1fe`, on `chart-shift` only. Its report is `tasks/chart-shift-report-2026-10-05.md` on that branch: 349 tests before in the section 8 files and 381 after, 0 failed; `src/store` 147, `src/features/chart` 978, `src/features/heatmap` 421, 0 failed.
- The caller's gates on `b897c1fe`:
  - The green diff read against the brief's sections 6.1 to 6.10: it matches.
  - `npx tsc -p tsconfig.node.json --noEmit` exit 0; `check:no-legacy-client` clean.
  - `node scripts/headless-heatmap.mjs`: exit 0, 135 `ok` lines (129 before, plus the 6 of phase 3b), 82.6 s. Phase 3's "nothing is drawn past the newest column" still passes.
  - Three mutants, each killed by the arm named and then reverted. The hold given whenever a `holdFromMs` exists: `timeWindow.test.ts`, the boundary pair, `expected 5 to be +0`. The pad returning the shift's slots alone: `plotFrame.test.ts`, the 20-bar arm, `expected 23 to be 24`. The shader repeating column 0 in place of the newest: the pixel gate, "a held window repeats the newest column over the gap", 134 `ok` and 1 failed.
  - FAILED: `npx tsc -p tsconfig.app.json --noEmit` exit 2, four `TS2339` at `ChartEngine.test.ts:1704` and `:1717`. The `veils` helper still types its rects as `{ y, h }`.
- The fix leg (`sonnet-implementer-high`, dispatched 07:48Z, brief `tasks/chart-shift-fix-brief-2026-10-05.md`): `87331199` on `chart-shift`, two lines. `veils` is generic over its rect type, and the gate's `newestAbs` no longer adds the offset. Its report is the section `## Fix round 1` of the report file on that branch.
- The caller's gates on `87331199`, with the worktree clean before and after:
  - `npx tsc -p tsconfig.app.json --noEmit` exit 0, and the same for `tsconfig.node.json`.
  - The whole `npx vitest run --maxWorkers=2 --minWorkers=1`: exit 0, 186 files and 2557 tests passed, 0 failed, 291.9 s.
  - `node scripts/headless-heatmap.mjs`: exit 0, 135 `ok` lines, 71.6 s.
  - The wrong-column shader mutant again, because the gate's script changed: exit 1, 134 `ok`, and the one failure is "a held window repeats the newest column over the gap". Reverted.
- The branch against the moved `main` (`283fa66a`, 11:11Z): `main` changed 7 files under `frontend` since the base and the branch changed 23, with none in common; `git merge-tree --write-tree main chart-shift` exits 0.
- The rebase for the merge (11:35Z): `git rebase main` in the worktree, onto `4f1ecd02`. The three commits are now `12811b3f` (red), `8328ef54` (green) and `0be384f8` (the fix). `git patch-id --stable` of the branch's whole diff is the same before and after, `f88e9d79`. On `0be384f8`, `npx tsc -p tsconfig.app.json --noEmit` and the same for `tsconfig.node.json` both exit 0. The scheduled check `75a05dfc` is deleted.
- The whole suite on the rebased head `0be384f8`, which is `main` at `4f1ecd02` plus the three commits, in the worktree: exit 0, 186 files and 2564 tests passed, 0 failed, 377 s.
- `main` moved twice while the suite ran. First by D634's commits, which change `markerCardContent.ts` and its test and no file the branch changes. On the branch rebased onto `2a4fc7ca`: both `npx tsc -p ... --noEmit` checks exit 0, and `npx vitest related src/features/chart/markerCardContent.ts src/features/chart/markerCardContent.test.ts --run` passes, 11 files and 152 tests. Those are the test files whose result the move could change, because a test file that imports neither file loads the same modules as in the whole run. Then by four files under `tasks/`, which needed no gate.
- THE MERGE (2026-10-05T11:44:35Z, pasted): `git merge --ff-only chart-shift` on `main`, from `24a8080e`. The commits on `main` are `039f7110` (red), `25ad0d65` (green) and `6b482a51` (the fix), with the implementer's report `tasks/chart-shift-report-2026-10-05.md`. The patch-id of the three together is still `f88e9d79`. The pixel gate didn't run again: `main` changed no file under `frontend/src/features/heatmap` or `frontend/scripts` since the branch's base.
- On `main` at `6b482a51`: `npx tsc -b --force` exit 0 in 30.7 s, `check:no-legacy-client` exit 0, and `frontend/dist` untouched (its mtime is 06:05:34Z before and after). Pushed at 11:45Z, and `origin/main` holds the three.
- The worktree and the branch are gone: the junction removed first (the main tree's `node_modules` still has its 298 entries), then `git worktree remove` and `git branch -d chart-shift`.
- D629 in `docs/work-inventory.md` carries the three shas, the two deploy rulings, the gates and the revert order.
NEXT: nothing until a deploy. D629 is on `main` and NOT deployed; the next `scripts/deploy.ps1` from any session ships it, and that is the operator's to call. After that deploy, one look on the live chart, which nobody has had yet: turn the toggle on at the live edge, check the gap and the heatmap's held column, and watch that column across a bar open (the OPEN line below).
- `graphify update .` was not run by hand. The graph was 18 minutes old at the merge, the Stop hook (`scripts/graphify_autoupdate.sh`) rebuilds it at the first turn end after it passes 30 minutes, and the operator is closing sessions to free memory.
DECIDED:
- The implementer's reference for the pixel arm stands: it draws a one-column window on the newest column and compares the gap to that colour. The brief asked for the pixel that samples the newest column, and at about 1.9 window columns per device pixel that column may own no pixel. The wrong-column mutant above shows the arm is sensitive.
- At red, three `resolveTimeWindow` control arms failed on the missing `hold` field, where the brief expected them to pass. That follows from the field not existing yet, and it changes nothing at green.
- Not fixed, with the reason: `sampleAt` holds one case the shader doesn't. When the last run is a single bar and the newest column closes exactly at that bar's open, the shader draws nothing (`count` is 0) and the readout reads the newest column. By mechanism (P11) that state lasts until the next live column, and closing it needs the run's `fromMs` as a fourth argument.
- `npx eslint` over the 23 changed files reports one error, `react-hooks/set-state-in-effect` at `useChartHeatmap.ts:121`. The main tree's copy of the file gives the same error without this change, and the records already carry it, so it isn't this task's.
- The design decisions S1 to S9 in `## Decisions` (mine).
- This plan was written by the dispatching session on Opus 5.5, not by a planner leg: the engines were already read in this session, and a planner would have read them again to reach the same nine decisions.
- Review need check: no review leg. The change is frontend only and two reverts undo it. Its one part a unit test can't show, the shader branch, gets a pixel phase in the headless gate, and the dispatching session reads the green diff against the brief, runs the gates, and runs two mutants: the stale-heat condition and the `max` in the pad.
- The implementer is `sonnet-implementer-high`. The dispatching session keeps the type check, the whole vitest run, ESLint on the changed files, the pixel gate and the mutants.
- No deploy by this session. The bundle goes out with the operator's next `scripts/deploy.ps1`.
- THE MERGE TO `main` IS HELD (2026-10-05T07:33:36Z, pasted). The heatmap session (e0) reported that the operator confirmed one deploy today, 21:00Z to 22:00Z, run by that session from `main`, so anything on `main` at that hour ships. D629 has the operator's go for the code and no word on a deploy. The red and green commits stay on `chart-shift` until the operator says to ship D629 with that deploy, or until e0 reports the deploy ended. The gates of `## Steps` 1 to 4 run in the worktree and don't wait. No whole vitest run, pixel gate, or other heavy job from 20:55Z until e0's "deploy ended".
- THE HOLD ABOVE NOW ENDS WITH TODAY'S DEPLOY (operator ruling 2026-10-05T10:56:22Z: "it ships with the next deploy"). My reading, not the operator's words: "the next deploy" is the one after today's, because the question offered "tonight's 21:00Z deploy, or wait for the next one" and the answer uses the second choice's words. The other reading, today's deploy, is possible. I took the one that can still be corrected, and the reply of 11:15Z tells the operator which. A deploy that slips past today isn't covered by the ruling.
- THE HOLD IS OVER (operator ruling 2026-10-05T11:34:11Z: "merge now"). It overrules the line above. D629 goes onto `main` now and ships with the next deploy from any session, today's 21:00Z one included if it runs. The operator was told that before they answered. Still no deploy by this session.
- The merge lands by a rebase in the worktree and a fast-forward of `main`, not by the cherry-pick planned earlier: the suite then runs on the combined tree before anything is on `main`, and it runs on a tree with no other session's uncommitted files in it.
OPEN:
- Closed by the operator's "merge now": whether D629 ships with today's 21:00Z deploy. It does, if that deploy runs.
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
