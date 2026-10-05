# Brief: the session veil comes off under the heatmap (D628)

Phase A of `tasks/heatmap-look-plan-2026-10-04.md`. Two commits on the branch `heatmap-look-a`: the
red tests, then the product code. The plan holds the exact text of every edit; this brief says
where to read it, what to run, and when to stop.

## Where you work

- Worktree: `D:\bs-worktrees\bs-heatmap-look`, branch `heatmap-look-a`, status clean.
- First command: `git -C D:\bs-worktrees\bs-heatmap-look rev-parse HEAD`. It must print the sha the
  dispatch line gives you. Then `git -C D:\bs-worktrees\bs-heatmap-look log --oneline main..HEAD`
  must print nothing.
- Shell: PowerShell. The frontend commands run from `D:\bs-worktrees\bs-heatmap-look\frontend`, so
  start each one with `Set-Location "D:\bs-worktrees\bs-heatmap-look\frontend"`.
- Read the plan from your worktree: `D:\bs-worktrees\bs-heatmap-look\tasks\heatmap-look-plan-2026-10-04.md`.
  The line numbers below are for that copy.
- The worktree is outside your working directory, so `Read` a file before you `Edit` it.
- You may edit six files and no others, all under `frontend\src\features\chart\`:
  `engine\ChartEngine.test.ts`, `ChartController.test.ts`, `ChartPage.settings.test.tsx`,
  `engine\ChartEngine.ts`, `ChartController.ts`, `ChartPage.tsx`.
- The one file you write outside the worktree is the report (last section).

## Two rules of this host

1. `frontend\node_modules` in your worktree is a junction into another tree. Never run
   `npm install`, `npm ci`, `git clean`, or anything else that writes or deletes under it.
2. A deploy on this host rewrites that directory. Before EVERY vitest run, run this guard:

   ```powershell
   @(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*deploy[.]ps1*' }).Count
   ```

   It must print `0`. If it prints another number, a deploy is armed or running: don't run vitest.
   Run the guard again every 60 seconds, for up to 20 minutes. If it still isn't `0` then, stop
   and report. Write the guard exactly as shown; the brackets keep it from counting itself.

The host is short of memory. Run only the commands this brief names, one at a time.

## Decisions already taken

They are DA1 to DA5 in the plan (lines 118 to 122 of your copy). In short:

1. The seam is `ChartEngine.setHeatmapShown(shown)`, fed from `ChartPage` with `heatLive`.
2. Only the fill is gated. The label line doesn't change.
3. No prefactor. Red, then green.
4. The test finds the veil by its geometry (y 0, height `H - PAD_B`), with its own small recorder.
5. The controller's forward is pinned with a spy on the engine method.

Don't change any of them. Don't edit an existing test or helper.

## Step 1: the red tests, committed alone

Make the edits of the plan's step A1, as written:

| Step | File | Plan lines |
|---|---|---|
| A1.1 | `engine\ChartEngine.test.ts` | 177 to 271 |
| A1.2 | `ChartController.test.ts` | 273 to 289 |
| A1.3 | `ChartPage.settings.test.tsx` | 291 to 351 |

Each find text matches once. Copy the code blocks character for character, the `—` in the
`describe` titles included.

Then run the three commands below, one at a time, with the guard before each. The first vitest run
of a session is slow (about 50 seconds); allow 180 seconds for each.

```powershell
npx vitest run src/features/chart/engine/ChartEngine.test.ts
```

Expected: `2 failed | 150 passed (152)`. The two failures are "drops the veil and keeps the label
while the heatmap is shown" and "brings the veil back on its own when the heatmap stops painting",
both with `engine.setHeatmapShown is not a function`. The arm "draws the veil and the label while
the heatmap is not shown" must PASS.

```powershell
npx vitest run src/features/chart/ChartController.test.ts
```

Expected: `1 failed | 38 passed (39)`. The failure is "forwards the value it was given".

```powershell
npx vitest run src/features/chart/ChartPage.settings.test.tsx
```

Expected: `4 failed | 9 passed (13)`. Each of the four new arms fails at its first
`expect(setHeatmapShown).toHaveBeenCalledWith(...)` with `Number of calls: 0`.

Copy each summary line and each failed arm's name and message into the report.

Commit the three test files alone. The message is already written and gated:

```powershell
Set-Location "D:\bs-worktrees\bs-heatmap-look"
git commit --only -F "C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\2a305b44-2ea8-4bb4-826c-8303ab40c892\scratchpad\hl-a-red-msg.txt" -- frontend/src/features/chart/engine/ChartEngine.test.ts frontend/src/features/chart/ChartController.test.ts frontend/src/features/chart/ChartPage.settings.test.tsx
```

## Step 2: the product code

Make the edits of the plan's step A2, as written:

| Step | File | Plan lines |
|---|---|---|
| A2.1 | `engine\ChartEngine.ts`, three edits | 367 to 412 |
| A2.2 | `ChartController.ts` | 414 to 429 |
| A2.3 | `ChartPage.tsx` | 431 to 446 |

Each find text matches once. The comments cite `D628`; keep them as the plan writes them.

Run the same three vitest commands, with the guard before each.

Expected: `152 passed (152)`, `39 passed (39)`, and `13 passed (13)`.

Commit the three product files alone:

```powershell
Set-Location "D:\bs-worktrees\bs-heatmap-look"
git commit --only -F "C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\2a305b44-2ea8-4bb4-826c-8303ab40c892\scratchpad\hl-a-green-msg.txt" -- frontend/src/features/chart/engine/ChartEngine.ts frontend/src/features/chart/ChartController.ts frontend/src/features/chart/ChartPage.tsx
```

Then `git status --porcelain` must print nothing.

## What you do not do

- No edit outside the six files. Nothing of the plan's phase B or phase C, and not step A3: the
  type checks, the whole test run and the mutant are the caller's.
- No whole `npx vitest run`, no `npx tsc`, no `npm run build`, no headless script, no Docker
  command, no deploy.
- No `git push`, `git stash`, `git clean`, `git reset`, `git merge`, or `--no-verify`.
- No edit to `docs/work-inventory.md` or to the plan. The D628 row is already filed.
- No attribution line of any kind in a commit message. Use the two message files as they are.

## When to stop

Stop, change nothing more, and report what you saw if:

- the control arm fails at step 1 ("draws the veil and the label while the heatmap is not shown").
  That means the plan is wrong, not the code; don't adjust the filter;
- a find text matches a different number of times than once;
- a test count or a failure reason differs from what this brief states;
- a commit hook refuses a commit for a reason you can't fix inside the six files;
- the guard doesn't return to `0` within 20 minutes.

## The report

Write it to
`C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\tasks\heatmap-look-phase-a-report-2026-10-05.md`.
Create it before your first edit, with a `STATUS` block at its top, and update it at each commit.
Keep it short:

1. A table with one row per vitest run: the step, the command, the summary line it printed, and
   the commit sha of that step.
2. For step 1, the name and the message of each failed arm.
3. The output of `git log --oneline -3` and of `git status --porcelain` at the end.
4. Anything that differed from this brief or from the plan.
