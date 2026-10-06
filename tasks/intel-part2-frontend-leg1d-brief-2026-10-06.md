# Brief: Intel redesign part 2, frontend leg 1d (plan steps 5.15 to 5.18)

You continue a leg that ended after its seventh commit. Your brief is two files, and both are in
your instructions:

1. This file, which gives the state you start from, your scope, and one working rule.
2. `intel-part2-frontend-leg1b-brief-2026-10-06.md`, the brief of the leg you continue. Everything
   in it holds for you, except what this file replaces.

**Where the two files disagree, this file is current.** It replaces three things in the other
one: the section "The state you start from", the section "Step 5.8", and the baselines table
under "Commands". Step 5.8 is done.

## The state you start from

Measured at 2026-10-06T07:56:09Z. Your first two commands check it. Stop and report if either
prints something else.

```
git -C D:\bs-worktrees\bs-intel-part2 log --oneline -4
git -C D:\bs-worktrees\bs-intel-part2 status --porcelain
```

- Worktree `D:\bs-worktrees\bs-intel-part2`, branch `intel-part2`, HEAD `1a321ee1`.
- `status --porcelain` prints nothing.
- **Steps 5.1 to 5.14 are committed and done.** Don't edit, amend, reorder, squash, or repeat them,
  and don't edit a test that they committed. The caller ran the type check on them, and it
  passes. The three newest:

  | step | commit | what it left |
  |---|---|---|
  | 5.12 G | `8fdd8a17` | `features/intel/outlook/outlookRun.ts`: `normalizeLeanRun`, `normalizeRun`, and the types `OutlookRunLean` and `OutlookRun`; 17 passed |
  | 5.13 R | `3aeec37a` | `features/intel/wording.test.ts` |
  | 5.14 G | `1a321ee1` | `features/intel/wording.ts`; 16 passed |

Your scope is **steps 5.15 to 5.18, in order.** Stop after step 5.18.

## Work in small writes

The leg before you ended inside step 5.15 with nothing written. One of its responses spent the
whole of its output budget on thinking about the test file, and no tool call came out. The run
then ended. So that this doesn't happen to you:

- **Never plan a whole file in one thought.** Write a file in pieces, and make each piece its own
  tool call. A piece is one fixture builder, or three or four tests, or one exported function.
- **Don't work the plan's expected values out again.** Every value in the tables of steps 5.15 and
  5.17 was worked out and checked when the plan was written (its notes N49, N51, N54, and N56).
  Copy a value from the table into the test. If a value is wrong, the green step shows it, and
  the brief says what to do then.
- **Let the test run do the checking.** For a green step, write one function, run the test file,
  and read which tests pass. Don't reason about all 21 tests before you write the first line.

The order of the pieces of step 5.15:

1. In `testFixtures.ts`: `findingRow` and `fusionRow`. The plan's fixtures table gives every
   field (lines 2716 and 2717), and the two field lists are in lines 67 and 68 of
   `frontend/contract/ws_contract.json`.
2. In `testFixtures.ts`: `cycleRows`, `cyclesOf`, and then `C0900`, `C1000`, `C1030`, `C1100`
   (lines 2718 to 2723).
3. A new `intelView.test.ts` with its imports, one local helper that calls `gridModel` with the
   defaults of the step's first paragraph, and the first three tests of the table.
4. The other tests, three or four with each edit, in the table's order.
5. The verify, and the commit.

The order of the pieces of step 5.16: `voteOf` and `cycleInForce`; then `biasRunAt` and
`resolveSelection`; then `gridModel`, one returned field at a time (`columns`, `dayGroups`,
`rows` with the merging and the aria text, `spanLine`, `deferred`, `rule`). Run the test file
after each piece and watch the count of passing tests go up.

Steps 5.17 and 5.18 go the same way: the tests of one table at a time, and then one exported
function at a time.

## The names that exist already

`intelView.ts` uses these, and adds no second name for the same thing:

| name | from | use |
|---|---|---|
| `Grain`, `Frame` | `./intelTime` | the grid's grain and the bias frame |
| `nyHm`, `utcHm`, `latestFrameClose`, `gridColumns`, `nextRunAt`, `tradingDayParts`, `calendarDayParts`, `OUTLOOK_SETTLE_S`, `SPECIALIST_VALID_S`, `STALE_AFTER_S` | `./intelTime` | every clock rule. Don't write a second copy of one |
| `MarketPhase`, `frameLabel`, and every sentence | `./wording` | the type of `phase`, and the words |
| `OutlookRunLean` | `./outlook/outlookRun` | a bias run, as `import type` |
| `SpecialistCycle`, `SpecialistFinding`, `FusionPanel`, `DeltaCells`, `CandleCells` | `./specialists/specialistCycle` | the cycle's types, as `import type` |

`wording.ts` also exports a type `BiasFrame`, and `outlookRun.ts` a type `OutlookFrame`. Both are
the same two values as `Frame`. Leave them as they are, and use `Frame` in `intelView.ts`.

## Baselines at `1a321ee1`

Measured by the caller. Don't measure them again; start from them.

| command, from `frontend/` | at `1a321ee1` |
|---|---|
| `npx vitest run src/features/intel/outlook/outlookRun.test.ts` | 17 passed |
| `npx vitest run src/features/intel/wording.test.ts` | 16 passed |
| `npx vitest run src/features/intel/intelView.test.ts` | the file doesn't exist yet |
| `npx vitest run src/features/intel src/app` | `Test Files  15 passed (15)` and `Tests  176 passed (176)` |
| `npx eslint` over the three files of the three newest commits | no output |

After step 5.18 the fourth command prints 16 files with 243 passed, by addition. Nobody has
measured that, so report the line you see.

## The report

The report file exists: `D:\bs-worktrees\intel-part2-leg1b-report.md`. **Don't create it again and
don't rewrite its rows for steps 5.8 to 5.14.** Read it first. Then, after each of your commits,
replace that step's `pending` row with the commit and the lines you saw, and add to its other
sections as the other brief says. Where the other brief says `7a8aefc8..HEAD` for the last log
command, keep it: the report covers steps 5.8 to 5.18 as one record.
