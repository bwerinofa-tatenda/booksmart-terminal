# Brief: Intel redesign part 2, frontend leg 1b (plan steps 5.8 to 5.18)

You are the implementer for one slice of a planned task, and you continue a leg that was stopped
part way. The plan is written and every design decision is taken. You write the code and the tests
that the plan describes, one commit per step, and you report what happened. You don't redesign
anything, and you don't redo anything that is already committed.

## The state you start from

Measured at 2026-10-06T07:19Z. Your first two commands check it. Stop and report if either prints
something else.

```
git -C D:\bs-worktrees\bs-intel-part2 log --oneline -8
git -C D:\bs-worktrees\bs-intel-part2 status --porcelain
```

- Worktree `D:\bs-worktrees\bs-intel-part2`, branch `intel-part2`, HEAD `7a8aefc8`.
- **Steps 5.1 to 5.7 are committed and done.** Don't edit, amend, reorder, squash, or repeat them,
  and don't edit a test that they committed. They were read line by line by the caller.

  | step | commit | what it left |
  |---|---|---|
  | 5.1 P | `1b7eb8d8` | `features/intel/specialists/pageRange.ts` |
  | 5.2 P | `05a733de` | `SpecialistCyclesResult` in `specialistCache.ts` |
  | 5.3 R | `24064b6f` | three names out of `terminal_unused` in the contract file |
  | 5.4 G | `df1ab465` | `OUTLOOK`, `SPECIALIST_CYCLE`, `outlook_runs` declared, with mock builders |
  | 5.5 R | `4e9fb843` | `describe('intel actions')` in `MockDataSource.test.ts` |
  | 5.6 G | `7bc447bd` | the mock's four actions |
  | 5.7 R | `7a8aefc8` | `features/intel/intelTime.test.ts`, and `testFixtures.ts` with `NY_CAL`, `NOW_S` |

- **One untracked file:** `frontend/src/features/intel/intelTime.ts`, 155 lines. It is the stopped
  leg's draft of step 5.8, and it is yours to finish. "Step 5.8" below says what is wrong with it.
- Nothing else is modified, and `status --porcelain` prints that one line only.

Your scope is **steps 5.8 to 5.18, in order.** Stop after step 5.18. Steps 5.19 onwards belong to
another leg.

## Where things are

- The plan: `tasks/intel-redesign-part2-plan-2026-10-05.md` in the worktree. It is 9,076 lines, so
  read it by line range and never whole.
- The mockup the plan cites: `docs/intel-redesign-mockup.html` in the worktree. Read only.
- Paths in the plan's phase 5 are under `frontend/src` unless a step says otherwise.

The plan's line numbers for itself, measured on 2026-10-06:

| lines of the plan | what it is |
|---|---|
| 2674 to 2728 | Phase 5's rules and the fixtures table. Binding for every step. Read this first |
| 2819 to 2837 | Step 5.8 |
| 2839 to 2868 | Steps 5.9 and 5.10 |
| 2870 to 2900 | Steps 5.11 and 5.12 |
| 2902 to 2931 | Steps 5.13 and 5.14 |
| 2933 to 2984 | Steps 5.15 and 5.16 |
| 2986 to 3075 | Steps 5.17 and 5.18 |
| 963 to 990 | Table W, "Wording the mockup doesn't have". Step 5.13 copies its text by character |
| 762 to 783 | Data shapes: the stored `cells` value (steps 5.9, 5.10) |
| 785 to 809 | Data shapes: `outlook_runs` and its two wire rows (steps 5.11, 5.12) |
| 510, 526, 559 | Decisions K17, K19, K22. Each is a bullet that starts `- **K17.` |
| 635, 652, 678, 687 | Decisions K29, K30, K32, K33 |
| 906, 912, 914, 915, 919 | Departures M5, M11, M13, M14, M18. Each is a table row that starts with its identifier |
| 7230 | Note N49: every clock value the tests use, worked out |
| 7545, 7698 | Notes N51 and N53 |

If a line doesn't hold what this table says, find the identifier with your Grep tool. **`rg` is
not installed on this host**, so don't call it from the shell.

**Where a step and a note disagree, the step is current.** The notes are a dated record and some
are superseded. The known case: N53 says that step 5.17 adds 45 tests and that step 5.18 ends at
66. The step says 46 and 67, and the step is right.

The plan's line numbers for the source (`:593-594`) are hints from before the seven commits. Find
a symbol by its name.

## Step 5.8: finish the draft, don't start it again

The draft was run by the caller against the committed test of step 5.7:
`npx vitest run src/features/intel/intelTime.test.ts` prints `Tests  1 failed | 23 passed (24)`.
The one failure is 'the window starts 4,500 seconds before the 24th four-hour close': `expected
1790949720 to be 1790613900`. Keep what works, and change these:

| where in the draft | what is wrong | the behaviour the plan asks for |
|---|---|---|
| `windowStart` | It is a stub. It always returns `nowS - 4500`, and it carries dead code (`seen`, `void seen`) | The 24th newest scheduled four-hour close at or before `nowS`, less 4,500 s. When the walk reaches its bound with fewer than 24, the oldest one found, less 4,500 s. With none found, `nowS - 4500` |
| `nextRunAt` | The value is right, and the walk is wasteful: when the newest close doesn't qualify, it goes on back over all 1,008 steps before it walks forward. Measured: 19 to 29 ms a call, against under 1 ms when it returns early. The page calls it on a ticking clock | Closes are at least 1,800 s apart, so at or before `nowS` only the newest close on the frame can have `c + 150 > nowS`. Test that one close, then walk forward |
| `utcHm` | `d.getUTCDate() === d.getUTCDate() ? d.getUTCHours() : 0` compares a value with itself | Read the UTC hour directly |
| `dayParts` | It builds the weekday through the local-time `Date` constructor | The tree's way, as `isOpenIgnoringBreaks` does it: `new Date(Date.UTC(year, month - 1, day)).getUTCDay()` |
| the header comment | It names the plan step. A comment says why the code is as it is, never how the work was done | No plan step, no history. Three comment lines together at most |

Then run the verify, run `npx eslint src/features/intel/intelTime.ts`, and commit the one file as
step 5.8.

## Existing code that the next steps use

Read each file before you write beside it, and match its imports, its naming, and its test style.
An earlier run of this route failed on exactly this: it wrote a new pattern where the tree already
had one.

| symbol | file under `frontend/src` | what to know |
|---|---|---|
| `etFields(ms)` | `products/tradingDay.ts` | New York wall-clock fields of an instant. It takes **milliseconds** |
| `isOpenIgnoringBreaks(cal, ms)` | `products/tradingCalendar.ts` | Takes **milliseconds** too |
| `MarketCalendar` | `types/hello.ts` | `{tz, open, close, holidays}` |
| `isObject`, `isArray`, `finiteNumber`, `str`, `bool` | `lib/guard.ts` | The guards every normalizer in the tree uses. Use them; don't write new ones |
| `normalizeHistoryRows(rows, cursorField)` | `lib/historyRow.ts` | Turns `ts`, `timestamp`, and the cursor field from ISO text into epoch seconds. **Every other field stays as it arrived** |
| `normalizeFinding`, `normalizeFusion`, `parseFlowVote`, `buildCycles` | `features/intel/specialists/specialistCycle.ts` | `buildCycles(findings, fusions, briefs)` returns the cycles in ascending `generatedAt`. A cycle's `findings` is a `Map` keyed by the specialist key, and its `key` is the cycle id. `parseFlowVote` takes an object or JSON text |
| `AXIS_R_VERDICTS`, `AxisRVerdict` | `types/events.ts` | Near line 616 now |
| the field lists of `history.specialist_findings` (18) and `history.fusion_panels` (12) | lines 67 and 68 of `frontend/contract/ws_contract.json` | `findingRow` and `fusionRow` of step 5.15 carry exactly these keys |

Two things that follow from this table and that the plan doesn't spell out:

- **A time in a bias run arrives in two forms.** The page reads `outlook_runs` through
  `normalizeHistoryRows(rows, 'generated_at')`, so `generated_at` is already a number while
  `as_of` and `close_at` are still ISO text. A row from `get_outlook_run` has all three as ISO
  text. This is why `normalizeLeanRun` (step 5.12) accepts either form for every time.
- **"Whole epoch seconds" means `Math.floor`.** The plan doesn't say floor or round. The caller
  decides it: floor, for a number and for parsed ISO text alike, because the page truncates every
  time it shows.

## Notes on the steps

These add to the plan's text. They don't replace it.

- **5.9, 5.10.** Red is `10 failed` and 28 passed; green is 38 passed. `belowFloor` is true only
  for a stored `true`. `SpecialistFinding` gains two required fields, and N53 shows that
  `normalizeFinding` is the only place that builds one, so no other file needs an edit.
- **5.11, 5.12.** New directory `features/intel/outlook/`. On the wire the key is `would_change`;
  in the type it is `wouldChange`. `attempts` is never read.
- **5.13, 5.14.** Copy each text from table W (plan lines 972 to 990), not from the step's table.
  `wording.ts` holds the exports of step 5.13 and nothing else.
- **5.15, 5.16.** `intelView.ts` imports types only from the two data modules, so those imports
  are `import type`. The day header uses `tradingDayParts`; the span line and the viewing chip use
  `calendarDayParts`. The mockup lines that the step cites: `:777-784` the selection, `:796` the
  day header's three lengths, `:822` a cell's aria text, `:830-832` the deferred count, `:834` the
  rule line, `:890` the H12 mapping.
- **5.17, 5.18.** Red is `46 failed` and 21 passed; green is 67 passed. `biasView` takes ten input
  fields. `generatingSinceMs` is in milliseconds and `nowS` is in seconds. The plan predicts that
  the first new test fails with a `TypeError` that names `stripModel`, and says that nobody has
  measured the exact text: paste what you see into the report.

## One commit per step

Each step is one commit, in the plan's order. A step marked **R** adds failing tests and no
product code. A step marked **G** adds the product code that makes them pass and doesn't edit the
test's assertions.

For each step:

1. Read the step in the plan, and the files it names.
2. Make the change.
3. Run the step's `-> verify:` command from `frontend/` and read its `Test Files` and `Tests`
   lines. For a G step, also run `npx eslint <the files of the step>`.
4. Commit only the files of that step, with repository paths, from any directory:
   `git -C D:\bs-worktrees\bs-intel-part2 add -- frontend/src/<path> ...` and then
   `git -C D:\bs-worktrees\bs-intel-part2 commit -m "<subject>" -m "<body line>" -m "<body line>"`.
5. Add the step's row to the report file ("The report" below).

Never `git add -A`, `git add .`, or `git commit -a`. Never `--no-verify`. Never amend. When a hook
refuses a commit, read its message, fix the cause, and commit again.

**If a verify prints something the plan doesn't predict, don't bend the code or the test until it
matches.** A different count, a different failing test, or a different error is a finding. Write
it in the report with the output you saw. Then carry on if the step's intent is met (red is red
for the stated reason; green is green with no failure), or stop if it isn't.

**If a G step shows that its R test has a slip of its own** (a fixture typo, a wrong import),
correct the test in a commit of its own before the G commit, and say so in the report. If the
value in the plan's own table looks wrong, stop and report. Don't choose a new value.

**If a test that existed before your change fails, stop and report.** Don't fix it and don't
delete it.

**If three attempts at one step don't give the predicted result, stop and report.** A report of
where you stopped is worth more than a commit that doesn't do what the plan says.

## Commit messages

The `commit-msg` hook refuses a message that breaks these:

- Subject: `type(scope): summary`, no full stop at the end, 72 characters at most, and the summary
  after the prefix 50 at most. The seven commits before you used `refactor(intel):`,
  `test(intel):`, `feat(intel):`, `test(mock):`, and `feat(mock):`.
- Each `-m` after the subject is a body paragraph. Keep each one line, under 72 characters. The
  first says what the step does, and one of them carries `Plan step 5.N.`
- No em dash, no double hyphen, no emoji, no attribution footer of any kind.

## Commands

The shell is Windows PowerShell 5.1: chain with `;`, not `&&`. Run every test command from
`D:\bs-worktrees\bs-intel-part2\frontend`. A command is cut off at 120 seconds, so run only
file-scoped commands, one at a time; each takes under 20 seconds.

Baselines, measured by the caller at `7a8aefc8` with the draft on disk. Don't measure them again;
start from them.

| command | at `7a8aefc8` |
|---|---|
| `npx vitest run src/features/intel/intelTime.test.ts` | 1 failed, 23 passed (24) |
| `npx vitest run src/features/intel/specialists/specialistCycle.test.ts` | 28 passed |
| `npx vitest run src/services/mock/fixtures/contract.test.ts` | 73 passed |
| `npx vitest run src/services/datasource/MockDataSource.test.ts` | 18 passed |
| `npx vitest run src/features/intel src/app` | 13 files; 1 failed, 132 passed (133) |
| `npx eslint` over the eleven `.ts` files of the seven commits and the draft | no output |

What each step's verify prints, from the plan:

| step | test file under `src/features/intel` | the verify prints |
|---|---|---|
| 5.8 G | `intelTime.test.ts` | 24 passed |
| 5.9 R | `specialists/specialistCycle.test.ts` | 10 failed, 28 passed |
| 5.10 G | the same | 38 passed |
| 5.11 R | `outlook/outlookRun.test.ts` | `Test Files  1 failed (1)`, unresolved import `./outlookRun`, no test run |
| 5.12 G | the same | 17 passed |
| 5.13 R | `wording.test.ts` | `Test Files  1 failed (1)`, unresolved import `./wording`, no test run |
| 5.14 G | the same | 16 passed |
| 5.15 R | `intelView.test.ts` | `Test Files  1 failed (1)`, unresolved import `./intelView`, no test run |
| 5.16 G | the same | 21 passed |
| 5.17 R | the same | 46 failed, 21 passed |
| 5.18 G | the same | 67 passed |

After step 5.18, run `npx vitest run src/features/intel src/app` once. By addition it prints 16
files and 243 passed; nobody has measured that, so report the line you see.

A command that returns no output at all has not passed: run it again and read the `Tests` line.

**Never run** `npm install`, `npm ci`, `npm run build`, `npx vite build`, `npx tsc` in any form, a
whole `npx vitest run` with no path, `git clean`, `git stash`, `git push`, a branch switch, or any
docker command. `frontend/node_modules` is a link into another tree, and `frontend/dist` is served
to the public. The caller runs the type check and the whole suite after you finish.

## Code rules

- You can't run the type check, so write for it. `tsconfig.app.json` sets `strict`,
  `noUnusedLocals`, `noUnusedParameters`, `verbatimModuleSyntax`, and `erasableSyntaxOnly`: a
  type-only import is `import type`, there is no unused local or parameter, and there is no
  `enum`. No `any`, no `@ts-ignore`, no `eslint-disable`.
- The four new modules are pure: no React, no data source, no `Date.now()`, no `new Date()`
  without an argument.
- Default to no comment. Where one is needed it is one or two lines that say why, never more than
  three comment lines together. No plan step, no history, no emoji.
- The strings a trader reads are given in the plan in quotes. Copy them by character: `…` is
  U+2026, `−` is U+2212, `·` is U+00B7, `×` is U+00D7, `—` is U+2014, and `▲`, `▼`, `○` are as
  written.
- Tests: no `setTimeout` waits, no sleeps, no mocks of modules. Assert on returned values.
- Add no export, file, option, or abstraction that the plan doesn't name.
- You may create or edit files only under `frontend/src`. Nothing else: not `tasks/`, `docs/`,
  `config/`, `skills/`, `src/`, `tests/`, `scripts/`, `frontend/contract/`, `package.json`, a lock
  file, or any dot file.
- End every file you write with one newline.

## The report

The report is `D:\bs-worktrees\intel-part2-leg1b-report.md`, outside the worktree so that the
worktree stays clean. **Create it before step 5.8 and add to it after every commit**, so that a
stop at any point leaves a record. When you finish, or when you stop early, also print it as your
last message. It holds:

1. A table with one row for each step: the step, the commit (`git -C
   D:\bs-worktrees\bs-intel-part2 log --oneline -1` after the commit), and the verify command's
   `Test Files` and `Tests` lines as printed.
2. Every place where the output differed from the plan's prediction, with the output.
3. Anything you claim but didn't run a command for, marked as not run.
4. Anything in the plan that you found ambiguous, and the reading you took.
5. At the end: the output of `git -C D:\bs-worktrees\bs-intel-part2 status --porcelain` and of
   `git -C D:\bs-worktrees\bs-intel-part2 log --oneline 7a8aefc8..HEAD`.
