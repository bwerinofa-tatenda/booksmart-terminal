# Brief: Intel redesign part 2, frontend leg 3b (plan steps 5.28 to 5.32)

You continue a leg that stopped inside step 5.28, after its fourth commit. The provider's rate
limit stopped it, and not a fault in its work. Your brief is two files, and both are in your
instructions:

1. This file, which gives the state you start from, your scope, how to finish step 5.28, and two
   mends for the end.
2. `intel-part2-frontend-leg3-brief-2026-10-06.md`, the brief of the leg you continue. Everything
   in it holds for you, except what this file replaces.

**Where the two files disagree, this file is current.** It replaces three things in the other
one: the section "The state you start from", the baselines table under "Commands", and the
report's path under "The report".

## The state you start from

Measured at 2026-10-06T09:09:17Z. Your first two commands check it. Stop and report if either
prints something else.

```
git -C D:\bs-worktrees\bs-intel-part2 log --oneline -4
git -C D:\bs-worktrees\bs-intel-part2 status --porcelain
```

- Worktree `D:\bs-worktrees\bs-intel-part2`, branch `intel-part2`, HEAD `124823eb`.
- `status --porcelain` prints these two lines and no other:

  ```
  ?? frontend/src/features/intel/specialists/CandlesCard.tsx
  ?? frontend/src/features/intel/specialists/DeltaCard.tsx
  ```

- **Steps 5.1 to 5.27 are committed and done.** Don't edit, amend, reorder, squash, or repeat
  them. The four newest commits:

  | step | commit | what it left |
  |---|---|---|
  | 5.25 R | `1f2edc9a` | `specialists/SpecialistCard.test.tsx` with 10 tests, `specialists/FusionLine.test.tsx` with 5 tests, and `finding(key, over?)` in `testFixtures.ts` |
  | 5.26 G | `60b3a8dc` | `specialists/SpecialistCard.tsx`, which exports `SpecialistCard` and `VoteChip`, and `specialists/FusionLine.tsx`; 15 passed |
  | 5.27 R | `ed7901c0` | `specialists/DeltaCard.test.tsx` with 13 tests, and `specialists/CandlesCard.test.tsx` with 10 tests |
  | a mend of 5.27 | `124823eb` | `draw();` added to seven tests of `DeltaCard.test.tsx` that queried a cell before anything was drawn |

- **The two untracked files are the two components of step 5.28.** The leg before you wrote them
  and stopped before it committed them. The caller read both whole against the plan's step 5.28
  (lines 3379 to 3404) and ran the tests on them. They do what the step says, with the one fault
  that "Step 5.28" below names. **Don't rewrite them and don't delete them.**

Your scope, in order: finish step 5.28, then steps 5.29 to 5.32, then the two mends under "After
step 5.32". Stop after them.

## Step 5.28: what is left of it

What the caller measured at `124823eb`, with the two untracked files in place, from `frontend/`:

- The type check prints `tsc_exit=2` and one error:

  ```
  src/features/intel/specialists/CandlesCard.tsx(10,27): error TS6196: 'CandleCells' is declared but never used.
  ```

- `npx eslint src/features/intel` prints one error, the same unused name at `10:27`.
- `npx vitest run src/features/intel/specialists src/features/intel/outlook` prints these two
  lines:

  ```
   Test Files  1 failed | 13 passed (14)
        Tests  4 failed | 189 passed (193)
  ```

The four failed tests are all in `CandlesCard.test.tsx`, and the fault is in the tests. So finish
the step in this order:

1. **Mend `CandlesCard.test.tsx`, in a commit of its own.**
   - Four tests query a cell before anything is drawn: 'flat flow, no lean', 'flow with the move',
     'flow against the move', and 'a missing word draws a dash'. Add `draw();` as the first line
     of each. It is the slip that `124823eb` mended in the delta card's tests.
   - The test 'the cells are named in the stored order, daily as 1d, with their tags' checks that
     the `1h` cell and the `1d` cell don't contain `STATE`. The plan's row (line 3368) says they
     contain neither tag. Add the two checks that they don't contain `H12`.
   - End the file with one newline. It has none now.
   - Change no other line.

   Then the step's verify command prints `Test Files  2 passed (2)` and `Tests  23 passed (23)`.
   Commit this one file. A subject that the hook accepts:
   `test(intel): render the card in four candle tests`.
2. **Mend `CandlesCard.tsx`.** Its line 10 imports the type `CandleCells`, and nothing uses it.
   Take that one name out of the import. End `CandlesCard.tsx` and `DeltaCard.tsx` with one
   newline; neither has one now.
3. Run `npx eslint` over the two components and the two test files, which must print nothing. Run
   the type check, which must print `tsc_exit=0`. Run the step's verify command again.
4. Commit the two components as step 5.28, with `Plan step 5.28.` in a body line.

If a test still fails after item 1, read the failed assertion against the plan's tables (lines
3344 to 3373) and against the step (lines 3379 to 3404). Correct the component where it departs
from the step. Don't write either file again from the start.

## After step 5.32: two mends

Each is a commit of its own.

**The names of two tests.** The plan's table has one test, 'a short side, and no side', with two
rows (line 3306). `FusionLine.test.tsx` has them as two top-level tests named 'a short side' and
'no side at all'. Put the two inside `describe('a short side, and no side', ...)`, the way
`DeltaCard.test.tsx` holds 'a negative delta, a flat cell and a divergent one'. Change no
assertion. The file still prints 5 passed.

**The file endings.** Files that this task added under `frontend/src/features/intel` end without
a final newline: 13 committed files at `124823eb`. Every file that you write must end with one,
and this mend corrects the others. Run these from `frontend/`, each as one line.

The check:

```
"no_final_newline=" + @(Get-ChildItem src\features\intel -Recurse -File | Where-Object { $t = [IO.File]::ReadAllText($_.FullName); $t.Length -gt 0 -and $t[-1] -ne [char]10 }).Count
```

The mend, which appends each file's own line ending and prints the name of each file it changed:

```
Get-ChildItem src\features\intel -Recurse -File | ForEach-Object { $t = [IO.File]::ReadAllText($_.FullName); if ($t.Length -gt 0 -and $t[-1] -ne [char]10) { $eol = [string][char]10; if ($t.Contains([string][char]13 + [char]10)) { $eol = [string][char]13 + [char]10 }; [IO.File]::AppendAllText($_.FullName, $eol); $_.Name } }
```

Then:

1. The check prints `no_final_newline=0`.
2. `git -C D:\bs-worktrees\bs-intel-part2 status --porcelain` lists only modified files under
   `frontend/src/features/intel`. If it lists anything else, stop and report.
3. `git -C D:\bs-worktrees\bs-intel-part2 diff --stat` shows one insertion and one deletion in
   each file, which is the last line gaining its ending.
4. For this commit only, stage with
   `git -C D:\bs-worktrees\bs-intel-part2 add -u -- frontend/src/features/intel`. A subject that
   the hook accepts: `style(intel): end each file with one newline`.

Don't change a line ending anywhere else, and don't reformat a file.

## The closing run

After the two mends, run these three from `frontend/` and put what each prints in the report:

| command | what it prints |
|---|---|
| `npx vitest run src/features/intel/specialists src/features/intel/outlook` | `Test Files  16 passed (16)` and `Tests  240 passed (240)` |
| the type check | `tsc_exit=0`, and nothing else |
| `npx eslint src/features/intel` | nothing |

The first command's count by step, by addition: 193 passed after step 5.28, 207 after step 5.30,
and 240 after step 5.32. Report the lines you see.

## The report

Your report is a new file, `D:\bs-worktrees\intel-part2-leg3b-report.md`. Create it before your
first commit and add to it after every commit. The report of the leg before you,
`D:\bs-worktrees\intel-part2-leg3-report.md`, isn't yours: read it if you want, and don't edit it.

It holds what the other brief lists, with three changes:

- The table has a row for each of your commits: the mend of the candle tests, step 5.28 G, steps
  5.29 R to 5.32 G, and the two mends at the end.
- The list of `itl-` class names covers all six component files, the ones of the leg before you
  among them. This command prints it, from `frontend/`, as one line:

  ```
  Get-ChildItem src\features\intel\specialists\SpecialistCard.tsx, src\features\intel\specialists\FusionLine.tsx, src\features\intel\specialists\DeltaCard.tsx, src\features\intel\specialists\CandlesCard.tsx, src\features\intel\specialists\CycleGrid.tsx, src\features\intel\outlook\BiasCard.tsx | Select-String -Pattern 'itl-[A-Za-z0-9_-]+' -AllMatches -CaseSensitive | ForEach-Object { $_.Matches } | ForEach-Object { $_.Value } | Sort-Object -Unique -CaseSensitive
  ```

- The last log command is `git -C D:\bs-worktrees\bs-intel-part2 log --oneline 124823eb..HEAD`.
