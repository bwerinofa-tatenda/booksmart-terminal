# Report: lower-is-better for inflation and policy rates

STATUS: done, steps 1 to 4 complete
LAST UPDATED: 2026-10-05, after step 4 revert (status clean, 78 passed)
DONE: 3cd7b3f0 (step 1), 8e06615c (step 2), eb2d89c6 (step 3); step 4 had no commit
NEXT: caller reviews and merges branch news-lower-is-better-all
OPEN: see "Differences" below

| Step | Command | Summary line | Commit |
| --- | --- | --- | --- |
| 1 fixture rename | `npx vitest run src/features/chart/markerCardContent.test.ts` | `Tests  73 passed (73)` | 3cd7b3f0 |
| 2 red tests | same | `Tests  4 failed \| 74 passed (78)` | 8e06615c |
| 3 change | same | `Tests  78 passed (78)` | eb2d89c6 |
| 4 A5 mutant | same | `Tests  1 failed \| 77 passed (78)`, then after revert `Tests  78 passed (78)` | none |

Each commit stat said `1 file changed`. The pre-commit hook passed all three.

## Step 2 failures (first assert line of each)

- A1: `Core CPI m/m: expected 'beat fc by 0.1pp' to be 'missed fc by 0.1pp'` (test file line 742)
- A2: `Core CPI y/y: expected 'missed fc by 0.1pp' to be 'beat fc by 0.1pp'` (line 767)
- A3: `Federal Funds Rate: expected 'beat fc by 0.25pp' to be 'missed fc by 0.25pp'` (line 782)
- A4: `Federal Funds Rate: expected 'missed fc by 0.25pp' to be 'beat fc by 0.25pp'` (line 797)

## Step 4

Mutant: `|rate` appended to the end of the pattern (diff present: 1 file, 1 insertion, 1 deletion).

- Mutant run: `Tests  1 failed | 77 passed (78)`. Failure is A5, `keeps a rate that is no policy rate on the default side`:
  `AssertionError: Capacity Utilization Rate: expected 'missed fc by 0.2pp' to be 'beat fc by 0.2pp'`
- After `git checkout --` of the file: `git status --porcelain` printed nothing; run gave `Tests  78 passed (78)`.

## End state

```
eb2d89c6 fix(chart): widen the news card's lower-is-better rule
8e06615c test(chart): pin the wider lower-is-better reading
3cd7b3f0 test(chart): name the news card fixture after a sales print
37d1adaa tasks: plan the wider lower-is-better card rule
```

`git status --porcelain` at the end: empty.

## Differences from the brief

- Layout only: F5 and F6 each put the `Non-Farm Employment Change` release's `econ({...})` call on several lines, because the one-line form exceeds 100 columns. Same values.
- A1 to A4 rows with long names are laid out one property per line for the same reason; values are the brief's.
- A5 is a one-case list with the same loop shape as the others, as the brief asked ("one case").
- Rule is one regex written inline in the arrow body of `isLowerBetter`, with one comment line ("Labour, then inflation, then policy rates."). The docstring cites D632 and D634.
- The brief's first check printed the main tree's HEAD when I ran it without the worktree path; I re-ran it against the worktree: HEAD 37d1adaabe95fc44dd0b38ff7ba6bc9aa98395eb, status clean.
- Not in the brief, noticed after the end: `npx prettier --check` on the two files warns for both. I didn't check whether the base commit already warned, and I didn't run `--write` (outside the brief). Caller may want to check whether the repo's gate includes prettier.
