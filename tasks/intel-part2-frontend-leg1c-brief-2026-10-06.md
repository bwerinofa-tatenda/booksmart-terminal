# Brief: Intel redesign part 2, frontend leg 1c (plan steps 5.12 to 5.18)

You continue a leg that was stopped after its fourth commit. Your brief is two files, and both
are in your instructions:

1. This file, which gives the state you start from and your scope.
2. `intel-part2-frontend-leg1b-brief-2026-10-06.md`, the brief of the leg you continue. Everything
   in it holds for you, except what this file replaces.

**Where the two files disagree, this file is current.** It replaces three things in the other
one: the section "The state you start from", the section "Step 5.8", and the baselines table
under "Commands". Step 5.8 is done.

## The state you start from

Measured at 2026-10-06T07:36:39Z. Your first two commands check it. Stop and report if either
prints something else.

```
git -C D:\bs-worktrees\bs-intel-part2 log --oneline -5
git -C D:\bs-worktrees\bs-intel-part2 status --porcelain
```

- Worktree `D:\bs-worktrees\bs-intel-part2`, branch `intel-part2`, HEAD `14d65fc7`.
- `status --porcelain` prints nothing.
- **Steps 5.1 to 5.11 are committed and done.** Don't edit, amend, reorder, squash, or repeat them,
  and don't edit a test that they committed. The four newest:

  | step | commit | what it left |
  |---|---|---|
  | 5.8 G | `89ce9cdd` | `features/intel/intelTime.ts`, finished; 24 passed |
  | 5.9 R | `fad0a659` | ten red tests in `specialists/specialistCycle.test.ts` |
  | 5.10 G | `e80b0a66` | a finding's stored cells in `specialists/specialistCycle.ts`; 38 passed |
  | 5.11 R | `14d65fc7` | `features/intel/outlook/outlookRun.test.ts`, red on the unresolved import `./outlookRun`, and its fixtures in `testFixtures.ts` |

Your scope is **steps 5.12 to 5.18, in order.** Start at step 5.12: write
`features/intel/outlook/outlookRun.ts` so that the committed test of step 5.11 passes with 17
tests. Read that test and `testFixtures.ts` before you write it. Stop after step 5.18.

## Baselines at `14d65fc7`

Measured by the caller. Don't measure them again; start from them.

| command, from `frontend/` | at `14d65fc7` |
|---|---|
| `npx vitest run src/features/intel/intelTime.test.ts` | 24 passed |
| `npx vitest run src/features/intel/specialists/specialistCycle.test.ts` | 38 passed |
| `npx vitest run src/features/intel/outlook/outlookRun.test.ts` | `Test Files  1 failed (1)`, unresolved import `./outlookRun`, no test run |
| `npx vitest run src/features/intel src/app` | `Test Files  1 failed \| 13 passed (14)` and `Tests  143 passed (143)`. The one failed file is `outlookRun.test.ts` |
| `npx eslint` over the five `.ts` files of the four newest commits | no output |

After step 5.18 the last command prints 16 files with 243 passed, by addition. Nobody has
measured that, so report the line you see.

## The report

The report file exists: `D:\bs-worktrees\intel-part2-leg1b-report.md`. **Don't create it again and
don't rewrite its rows for steps 5.8 to 5.11.** Read it first. Then, after each of your commits,
replace that step's `pending` row with the commit and the lines you saw, and add to its other
sections as the other brief says. Where the other brief says `7a8aefc8..HEAD` for the last log
command, keep it: the report covers steps 5.8 to 5.18 as one record.
