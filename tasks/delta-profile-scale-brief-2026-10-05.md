# Brief: the delta tip is drawn at 12x (D630)

The plan is `tasks/delta-profile-scale-2026-10-05.md`. Two commits on the branch `delta-scale-12`:
the red tests, then the constant and its comments. This brief names each place and what it must
say afterwards. You write the code and the comment wording.

## Where you work

- Worktree: `D:\bs-worktrees\bs-heatmap-look`, branch `delta-scale-12`, status clean.
- First command: `git -C D:\bs-worktrees\bs-heatmap-look rev-parse HEAD`. It must print the sha the
  dispatch line gives you. Then `git -C D:\bs-worktrees\bs-heatmap-look rev-parse --abbrev-ref HEAD`
  must print `delta-scale-12`.
- Shell: PowerShell. The frontend commands run in `D:\bs-worktrees\bs-heatmap-look\frontend`, so
  start each one with `Set-Location "D:\bs-worktrees\bs-heatmap-look\frontend"`.
- The worktree is outside your working directory, so `Read` a file before you `Edit` it.
- You may edit two files and no others, both in `frontend\src\features\chart\engine\`:
  `profileBand.test.ts` and `profileBand.ts`.
- The one file you write outside the worktree is the report (last section).
- Line numbers below are for the worktree's copy. Anchor on the quoted text, not on the number.

## Two rules of this host

1. `frontend\node_modules` in your worktree is a junction into another tree. Never run
   `npm install`, `npm ci`, `git clean`, or anything else that writes or deletes under it.
2. A deploy on this host rewrites that directory. Before EVERY vitest run, run this guard:

   ```powershell
   @(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*deploy[.]ps1*' }).Count
   ```

   It must print `0`. If it prints another number, don't run vitest. Run the guard again every 60
   seconds, for up to 20 minutes. If it still isn't `0` then, stop and report.

The host is short of memory. Run only the commands this brief names, one at a time.

## Decisions already taken

Don't change any of them.

1. `DELTA_SCALE` becomes 12. It stays one constant for every product.
2. The shared fixture `BINS` keeps its volumes (10, 30, 20). Its deltas become -0.5, 2, and 0.
3. The saturation case uses two bins of volume 120: delta 9 at price 2649 and delta 10 at 2650.
4. In the thin-tail case, the 2649 bin's delta becomes -0.01. Its volume stays 0.2.
5. In `profileBand.ts` the only code change is the constant's value. Everything else is comments.
6. No test case is added and none is removed: 35 tests before and after.
7. The tip gets no floor, and the band's width, colours, alpha, row fill and re-bin don't change.

## Step 0: the baseline

Run the guard, then:

```powershell
npx vitest run src/features/chart/engine/profileBand.test.ts src/features/chart/engine/ChartEngine.test.ts src/features/chart/overlays/draw.test.ts
```

Allow 180 seconds. Write down the three counts. `profileBand.test.ts` must print 35 passed. If any
test fails here, stop and report: a test that fails before your change is not yours to fix.

## Step 1: the red tests, committed alone

All five edits are in `profileBand.test.ts`.

| # | Where | What it must say afterwards |
|---|---|---|
| 1.1 | `const BINS` (line 41) and the comment above it (lines 31 to 40) | Deltas -0.5 and 2 (decision 2). The comment says the two deltas are 5% and 6.7% of their bins, under the clamp at one twelfth and near the measured median lean (D630), and that a fixture at or past the clamp can't see the tip's length. The 20% and 17% figures and the sentence about 60% and 67% go. |
| 1.2 | The case `floors the volume bar at the study 2 %, so a thin tail bin still draws` (line 111) | The 2649 bin's delta is -0.01 (decision 4). The comment's arithmetic follows: 0.01 against a maximum of 30 is 0.378 px at 12x. No assertion changes. |
| 1.3 | The case `draws the delta coincident inside the volume bar, from the same edge` (line 179) | `delta[0].w` is close to `0.5 * perContract * 12` and `delta[1].w` to `2 * perContract * 12`. The two ratio assertions read `delta[0].w / (0.5 * perContract)` and `delta[1].w / (2 * perContract)`, each close to 12. The two `toBeLessThan(vol[n].w)` assertions and the same-row assertion stay as they are. The comments say twelve times and one twelfth where they said three times and one third. |
| 1.4 | The saturation case and the comment above it (lines 274 to 298) | The title is `saturates a tip at its own bar once the row is one-twelfth one-sided`. The bins are those of decision 3: 0.075 is under the threshold and 0.0833 is exactly on it. The three assertions stay as they are, and the line comment reads `0.075 * 12 = 0.90`. The comment above says the threshold is one twelfth, and that 20.5% (ES), 34.3% (GC) and 29.1% (NQ) of rows sit at or past it (D630). The sentence that a row that far one-sided "is close to the truth anyway" goes, because it is false at one twelfth. |
| 1.5 | Any other comment in the file that says `3x`, three times, or one third about the scale as it is now | Make it true at 12. |

Then run the guard, and:

```powershell
npx vitest run src/features/chart/engine/profileBand.test.ts
```

It must print `2 failed | 33 passed (35)`. The two failures, and the assertion each must fail on:

- The case of 1.3, on `delta[0].w`: it gets 4.725 and expects 18.9.
- The case of 1.4, on `atDelta.w` against `atVol.w`: it gets 23.625 and expects 94.5.

If any other case fails, read its assertion. If it reads a number off the deltas of `BINS`, make its
arithmetic follow the fixture and say so in the report. If not, stop and report.

Commit the test file alone. The subject is
`test(chart): pin the delta tip at twelve times its scale`. Write a short body in your own words:
what the tests now pin, and that they fail until the constant moves. Gate the message first with
`python scripts/hooks/commit_msg_check.py <message file>`, run from `D:\bs-worktrees\bs-heatmap-look`.
No em dash, no `--` used as a dash, and no attribution footer of any kind.

## Step 2: the constant and its comments

All of it is in `profileBand.ts`.

| # | Where | What it must say afterwards |
|---|---|---|
| 2.1 | `const DELTA_SCALE` (line 99) | The value is 12. |
| 2.2 | The comment on that constant (lines 93 to 98) | D342 brought in the multiplier at 3. D630, the operator on 2026-10-05, set it to 12, because at 3 a typical tip was 1 to 3 px. The clamp's threshold is `1 / DELTA_SCALE`, so one twelfth. The sentence that begins "Three, because" goes, with its 14 to 21 per cent and its 3.4 to 5.8 per cent. |
| 2.3 | The VD3 bullet of the file's header (lines 27 to 33) | The August measurement stays, as history. Where it says `DELTA_SCALE` is the answer and D342 is the decision, it also says that D630 set the value to 12. |
| 2.4 | The comment above `const deltaW` (lines 282 to 295) | Two sentences are false at 12 and are replaced. The one that begins "Priced before it was taken" becomes the cost at 12: 20% to 34% of rows sit on the clamp (D630), which the operator took for a tip that can be seen. The one that ends "a tip at 0.3 per cent of the maximum is still sub-pixel after it" becomes a true statement of the same point: the multiplier is proportional, so a balanced row still draws no tip. |
| 2.5 | Any other comment in the file that says `3x`, three times, one third, or those percentages about the scale as it is now | Make it true at 12. |

Keep each comment you write short. The numbers of the measurement live in the D630 row, so a comment
cites D630 and doesn't repeat the table.

Then run the guard, and the three-file command of step 0. `profileBand.test.ts` must print 35
passed. The other two files must print the counts of step 0 with no failure. If one of those two
files fails, stop and report the assertion: they aren't yours to edit.

Check the diff before the commit: `git -C D:\bs-worktrees\bs-heatmap-look diff --stat` names
`profileBand.ts` only, and the one changed line that isn't a comment is the constant.

Commit that file alone. The subject is `fix(chart): draw the delta tip at twelve times its scale`.
The body says why in a sentence or two and cites D630. Gate the message the same way.

## What you don't do

- No whole `npx vitest run`, no `npx tsc`, no build, and no `npm` command but the two above. Those
  gates are the caller's.
- No edit outside the two files. No edit to `docs/` or to another file in `tasks/`.
- No push, no merge, no change of branch.

## The report

Write `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\tasks\delta-profile-scale-report-2026-10-05.md`.
Start it when you start, with a STATUS block at the top (STATUS, LAST UPDATED, DONE, NEXT, OPEN),
and update it after each commit. It holds:

- the two shas, red and green;
- each command you ran, with its summary line, and the three counts of step 0;
- the two red failures with the message each assertion printed;
- every place where you did something other than what this brief says, with the reason;
- anything you left behind in the worktree.
