# Brief: Intel redesign part 2, frontend leg 5 (plan steps 6.6a to 6.8)

You are the implementer for one slice of a planned task. The plan is written and every design
decision is taken. You write the tests and make the removals that the plan describes, one commit
per step, and you report what happened. You don't redesign anything, and you don't redo anything
that is already committed.

This leg takes out what the new Intel page replaced: the old specialists page, the briefs reader,
the names that only those two read, and the brief's event and history domains in the terminal's
own types and mock. It adds two small test changes that pin the result. **It removes exactly what
the plan names and nothing more.** The backend isn't touched: it still writes the hourly brief.

## The state you start from

Measured at 2026-10-06T10:53:32Z. Your first two commands check it. Stop and report if either prints
something else.

```
git -C D:\bs-worktrees\bs-intel-part2 log --oneline -4
git -C D:\bs-worktrees\bs-intel-part2 status --porcelain
```

- Worktree `D:\bs-worktrees\bs-intel-part2`, branch `intel-part2`, HEAD `ec01c1da`.
- `status --porcelain` prints nothing.
- **Phase 5 and steps 6.1 to 6.5 are committed and done.** Don't edit, amend, reorder, squash, or
  repeat them. The new page (`features/intel/IntelPage.tsx`) is mounted and imports none of the
  files that this leg removes. The caller has read those commits and has run the type check, the
  tests, and the lint on them.

What steps 6.1 to 6.5 left, measured by the caller at `ec01c1da`:

- The only file outside the 21 that imports one of them is `app/DetailRoute.tsx`, with its import
  of `SpecialistsPage`. Every other importer is itself one of the 21.
- `features/intel/intelView.ts` gained `engineName`, and `features/intel/IntelPage.tsx` with its
  test and `features/intel/intel.css` are the new page. None of them is edited in this leg, but
  for a comment that the count check names.
- `outlook/BiasCard.tsx` and `specialists/FusionLine.tsx` were edited in step 6.5 for class names.
  Neither is a file of this leg.
- `frontend/src/features/intel` holds 55 files, and `src/features/intel` with `src/app` holds 25
  test files. Seven of the 21 are test files, so 18 test files stay.

Your scope is **steps 6.6a, 6.6b, 6.7, and 6.8, in order.** Stop after step 6.8. Step 6.9 (the
lock file) is the caller's: you never run an npm command that installs, and you never edit
`frontend/package-lock.json`.

## Work in small edits

An earlier leg of this task ended inside a step with nothing written. One of its responses spent
its whole output budget on thinking about one file, and no tool call came out. So:

- **Never rewrite a file whole.** Each removal is one edit of one name: the function, the
  constant, or the entry, with the comment that belongs to it. Make each one its own tool call.
- **Take the names in the order of the plan's table**, and tick each off in the report file as it
  goes. Step 6.6b has about forty separate removals; a list on disk is what keeps the count.
- **Let the type check do the checking.** After a group of removals in one file, run the type
  check of "Commands". An error names a reader that you missed or a name that you took and
  shouldn't have. Don't reason about every reader before the first edit.

## Where things are

- The plan: `tasks/intel-redesign-part2-plan-2026-10-05.md` in the worktree. It is 9,076 lines, so
  read it by line range and never whole.
- Paths in the plan's phase 6 are under `frontend/src` unless a step says otherwise.

The plan's line numbers for itself, measured on 2026-10-06:

| lines of the plan | what it is |
|---|---|
| 3541 to 3566 | Phase 6's rules. Binding for every step |
| 3781 to 3792 | Step 6.6a |
| 3794 to 3867 | Step 6.6b: its three tables, and its six verifies. **Read this whole before the first removal** |
| 3869 to 3894 | Step 6.7 |
| 3896 to 3934 | Step 6.8: its table, and its five verifies |
| 1075 to 1136 | "Deletions that the go covers": the two lists of whole files, and the table as amended. The operator approved this list and no more |
| 8445 to 8550 | Note N62: what was read before these steps were written. Use it to find a reader of a name |
| 8551 to 8770 | Note N63: the counts that the verifies cite |

If a line doesn't hold what this table says, find the identifier with your Grep tool. **`rg` is
not installed on this host**, so don't call it from the shell.

**Where a step and a note disagree, the step is current.** The notes are a dated record.

**A line number that a step cites for a source file is a hint, not an address.** The steps cite
`:37`, `:190-196` and the like against a commit from before phase 5, and phase 5 added lines to
`types/events.ts`, `types/history.ts`, `services/mock/history.ts`,
`services/mock/fixtures/events.ts`, `services/datasource/MockDataSource.ts`, and
`specialists/specialistCycle.ts` with its test. Find each thing by its name with Grep, and read
the lines around it before you edit.

## What stays, although it sits beside what goes

Phase 5 added new names to the same files that this leg trims. None of them goes. Before you
remove a line, check that it isn't one of these:

- In `types/events.ts` and `types/history.ts`: `OUTLOOK`, `SPECIALIST_CYCLE`, `outlook_runs`, and
  every type of an outlook run or a cycle event.
- In `services/mock/history.ts` and `services/mock/fixtures/events.ts`: the builders and entries
  of `outlook_runs`, `specialist_findings`, `fusion_panels`, `OUTLOOK`, and `SPECIALIST_CYCLE`.
- In `services/datasource/MockDataSource.ts`: the four actions `get_specialist_cadence`,
  `set_specialist_cadence`, `generate_outlook`, and `get_outlook_run`, each with its case. They
  sit just under the three brief actions in `MOCK_ACTIONS` and in the `switch`.
- In `specialists/specialistCycle.ts`: `deltaCells` and `candleCells`, the four types of step
  5.10 with its two fields, and every name in the "what stays" row of the plan's table.
- In `specialists/specialistCycle.test.ts`: `describe('cells')` and every test that the plan's
  table lists under "everything else".

**A name that the plan doesn't list and that loses its last reader is a finding, not a removal.**
The one exception is in the plan: a helper or an import that step 6.8 orphans in
`services/mock/history.ts` goes in that commit. Anything else goes in the report.

## Notes on the steps

These add to the plan's text. They don't replace it.

### 6.6a: where a bookmark of the old tab lands

- One test, added inside `describe('router (D3)')` of `app/router.test.tsx`, after 'redirects
  unknown sections to /gc/chart'. It has the form of that test, on the path
  `/gc/intel/specialists`. No other test is edited.
- It fails because the route still draws the old page. A failure of any other kind is a stop.

### 6.6b: the removals, in one commit

Everything of this step is one commit, so that no commit imports a file that is gone. Work in
this order, and run the type check where the list says so:

1. `app/DetailRoute.tsx`: the import of `SpecialistsPage`, the `intel` branch, and the five words
   of the doc comment. The last `return` isn't edited.
2. The 21 whole files, with `git -C D:\bs-worktrees\bs-intel-part2 rm -- <path>` on each. The 19
   under `frontend/src/features/intel/` and the two under `frontend/scripts/` are named in the
   plan's lines 1080 to 1091. **`git rm` is allowed for these 21 paths and for nothing else.** If
   a path isn't there, stop and report: don't look for a file of a like name.
3. `specialists/specialistCycle.ts`: the names of the plan's table, one edit each, then the two
   fields of `SpecialistCycle`, then `buildCycles`, then the comments.
4. The two callers of `buildCycles` that phase 5 wrote: `specialists/useCycleWindow.ts`, and
   `cyclesOf` in `testFixtures.ts`. Each drops its third argument.
5. `specialists/specialistCycle.test.ts`, by the plan's table: thirteen tests go, one is renamed
   and loses its brief arrange and its one assertion on the brief, and two calls lose an
   argument. No other assertion is edited.
6. Run the type check. It must print `tsc_exit=0`.
7. `specialists/specialistCache.ts` (the header comment only), `features/flow/regimeTransition.ts`
   (one doc comment), and `app/sections.ts` (the `description` and the `chips` of the `intel`
   entry, copied by character from the plan's table).
8. `frontend/package.json` (three lines, by hand) and `frontend/knip.json`. After the edit,
   `knip.json` is exactly this, with one newline at its end:

   ```
   {
     "project": ["src/**/*.{ts,tsx}", "scripts/**/*.mjs"]
   }
   ```

9. The count check of the plan's verify 5. A match in a file that phase 5 or steps 6.1 to 6.5
   wrote is a comment that names a thing that is gone: reword the comment so that it names what
   the code does now. Never remove a line of code to bring the count down.

More facts:

- `FlowVote` stays. It loses `export` only when a Grep for `\bFlowVote\b` over `frontend/src`
  finds it in no file but `specialistCycle.ts`. Run that Grep after the 21 files are gone, and
  write its result in the report.
- For a call with no brief and no mech row, `buildCycles` returns what it returns today. So no
  test of `useCycleWindow`, of `intelView`, or of a component changes its result. If one does,
  stop and report.
- `specialistCycle.test.ts` holds 38 tests at your starting head, one more than the plan counts
  (an earlier step printed 38 where the plan says 37). This step takes 13, so the plan's verify 3
  prints `Tests  25 passed (25)`, where the plan says 24.
- The new header comment of `specialistCache.ts` is at most 15 lines. It says what the file is
  now, by the plan's row, and it names no file that is gone.

### 6.7: the brief's names leave the terminal, red

- Two test files are edited and no other file. In `services/ws/topics.test.ts`, one existing
  test changes its control, from `'MARKET_BRIEF'` to `'OUTLOOK'`. That is the only edit of an
  existing assertion in this leg, and the plan orders it.
- The new tests have the form of the tests beside them. Read `:56-64` of `contract.test.ts` and
  the `NEWS_STATE` test and the signal test of `topics.test.ts` first.
- Both files stay clean under the type check in this step: the tests fail when they run, and
  not when they are compiled.

### 6.8: the terminal stops declaring the brief

- `frontend/contract/ws_contract.json` only gains entries, in `terminal_unused.events` and
  `terminal_unused.history`. Nothing is removed from it. Keep its indentation and the order of
  its keys, and add each name at the end of its list.
- In `services/mock/history.ts` the three domains have entries in four tables (`CURSOR_FIELD`,
  `ISO_CURSOR_DOMAINS`, `STEP`, `ROW_BUILDERS`). Take one table at a time, and run the type
  check after the four. `Record<HistoryDomain, ...>` types make it name an entry that you left
  behind.
- A request for `list_briefs`, `get_brief`, or `generate_brief` then throws at the existing check
  of `MOCK_ACTIONS`, as any unknown action does. Don't add a case, a message, or a test for it.
- The count check of the plan's verify 5 leaves the test files out, because the tests of step
  6.7 name the brief on purpose.

## One commit per step

Each step is one commit, in the plan's order. A step marked **R** adds or edits tests and no
product code. A step marked **G** changes the product code that makes them pass.

For each step:

1. Read the step in the plan and the files it names.
2. Make the change.
3. Run the step's `-> verify:` commands, and read their `Test Files` and `Tests` lines. Then run
   the type check of "Commands". **In this leg it prints `tsc_exit=0` after every step, the R
   steps too.** For a G step, also run `npx eslint` over the `.ts` and `.tsx` files of the step,
   which must print nothing.
4. Commit only the files of that step, with repository paths, from any directory:
   `git -C D:\bs-worktrees\bs-intel-part2 add -- <path> ...` and then
   `git -C D:\bs-worktrees\bs-intel-part2 commit -m "<subject>" -m "<body line>" -m "<body line>"`.
   A file removed with `git rm` is already staged.
5. Before the commit of step 6.6b and of step 6.8, run
   `git -C D:\bs-worktrees\bs-intel-part2 status --porcelain` and check that every path it lists
   is one that the step names.
6. Add the step's row to the report file ("The report" below).

Never `git add -A`, `git add .`, or `git commit -a`. Never `--no-verify`. Never amend. When a hook
refuses a commit, read its message, fix the cause, and commit again.

**If a verify prints something the plan doesn't predict, don't bend the code or the test until it
matches.** A different count, a different failing test, or a different error is a finding. Write
it in the report with the output you saw. Then carry on if the step's intent is met (red is red
for the stated reason; green is green with no failure), or stop if it isn't.

**If a test that this leg doesn't name fails, stop and report.** Don't fix it and don't delete
it. A test goes only when the plan's table names it.

**If three attempts at one step don't give the predicted result, stop and report.** A report of
where you stopped is worth more than a commit that doesn't do what the plan says.

## Commit messages

The `commit-msg` hook refuses a message that breaks these:

- Subject: `type(scope): summary`, no full stop at the end, 72 characters at most, and the summary
  after the prefix 50 at most.
- Each `-m` after the subject is a body paragraph. Keep each one line, under 72 characters. The
  first says what the step does, and one of them carries `Plan step 6.N.`
- No em dash, no double hyphen, no emoji, no attribution footer of any kind.

Subjects that fit:

| step | subject |
|---|---|
| 6.6a | `test(app): pin where the old intel tab lands` |
| 6.6b | `refactor(intel): remove the old specialists page` |
| 6.7 | `test(services): pin that no brief is declared` |
| 6.8 | `refactor(services): stop declaring the brief` |

## Commands

The shell is Windows PowerShell 5.1: chain with `;`, not `&&`. Run every test command from
`D:\bs-worktrees\bs-intel-part2\frontend`, and the two count checks from
`D:\bs-worktrees\bs-intel-part2`. A command is cut off at 120 seconds unless you give it a longer
timeout. Give `npx vitest run src/features/intel src/app` a timeout of 300,000 ms; every other
command fits in the default.

**The type check.** One command, and only this one, from `frontend/`:

```
npx tsc -p tsconfig.app.json --noEmit --incremental false; "tsc_exit=$LASTEXITCODE"
```

It takes about 10 seconds and checks every file under `src`, the tests among them. A clean tree
prints `tsc_exit=0` alone. Each error is one line that starts with the file's path. Never run
`npx tsc -b`, and never leave out `--incremental false`: the build info is a file that another
tree shares.

Baselines, measured by the caller at `ec01c1da`. Don't measure them again; start from them.

| command | at `ec01c1da` |
|---|---|
| `npx vitest run src/app/router.test.tsx` | `Tests  6 passed (6)` |
| `npx vitest run src/features/intel/specialists/specialistCycle.test.ts` | `Tests  38 passed (38)` |
| `npx vitest run src/services/mock/fixtures/contract.test.ts` | `Tests  73 passed (73)` |
| `npx vitest run src/services/ws/topics.test.ts` | `Tests  10 passed (10)` |
| `npx vitest run src/services/datasource/MockDataSource.test.ts` | `Tests  18 passed (18)` |
| `npx vitest run src/features/intel src/app` | `Test Files  25 passed (25)`, `Tests  410 passed (410)` |
| `npx vitest run src/services` | `Test Files  15 passed (15)`, `Tests  234 passed (234)` |
| the type check | `tsc_exit=0` |

What each step's verify prints:

| step | command | it prints |
|---|---|---|
| 6.6a R | `npx vitest run src/app/router.test.tsx` | `1 failed` and `6 passed`; the new test fails at its one assertion, with `#chartbar` null |
| 6.6b G | the same | `Test Files  1 passed (1)` and `Tests  7 passed (7)` |
| 6.6b G | `npx vitest run src/features/intel/specialists/specialistCycle.test.ts` | `Tests  25 passed (25)` |
| 6.6b G | `npx vitest run src/features/intel src/app` | no failed file and no failed test; `Test Files  18 passed (18)` |
| 6.6b G | the count check of the plan's lines 3854 to 3857 | `0`; it prints 189 at your starting head |
| 6.6b G | the two `python -c` commands of the plan's lines 3864 to 3867 | `ok`, twice |
| 6.6b G | `git -C D:\bs-worktrees\bs-intel-part2 show --name-status --diff-filter=D --format= HEAD`, after the commit | 21 lines, each a `D` and a path of the two lists |
| 6.7 R | `npx vitest run src/services/mock/fixtures/contract.test.ts` | `2 failed` and `73` passed |
| 6.7 R | `npx vitest run src/services/ws/topics.test.ts` | `3 failed` and `9 passed` |
| 6.8 G | the first 6.7 command | `Tests  71 passed (71)`: passed and no failure |
| 6.8 G | the second 6.7 command | `Tests  12 passed (12)` |
| 6.8 G | `npx vitest run src/services/datasource/MockDataSource.test.ts` | `Tests  18 passed (18)`: passed, the count at your starting head |
| 6.8 G | `npx vitest run src/features/intel/specialists/specialistCycle.test.ts` | `Tests  25 passed (25)` |
| 6.8 G | the count check of the plan's lines 3929 to 3930 | `0`; it prints 88 at your starting head |

After step 6.8, run `npx vitest run src/services` once, with a timeout of 300,000 ms, and report
its `Test Files` and `Tests` lines.

A command that returns no output at all has not passed: run it again and read the `Tests` line.

**Never run** `npm install`, `npm ci`, `npm uninstall`, `npm run build`, `npx vite build`, `npm
run dev`, `npm run knip`, `npx tsc -b` or any `tsc` command but the one above, a whole `npx
vitest run` with no path, `git clean`, `git stash`, `git push`, `git rm` on a path that isn't one
of the 21, `git checkout` or `git restore` on a path, a branch switch, or any docker command.
`frontend/node_modules` is a link into another tree, and `frontend/dist` is served to the public.
The caller runs the whole suite, the lint, and `knip` after you finish.

## Code rules

- The type check is strict. `tsconfig.app.json` sets `strict`, `noUnusedLocals`,
  `noUnusedParameters`, `verbatimModuleSyntax`, and `erasableSyntaxOnly`. A removal often leaves
  an import or a local with no reader: the type check names it, and it goes in the same commit
  when it is in a file of the step. No `any`, no `@ts-ignore`, no `eslint-disable`.
- Add no export, file, prop, test, or abstraction that the plan doesn't name. This leg adds four
  tests and no product code besides the edits of the plan's tables.
- A comment that you reword says what the code does now, in one or two lines, never more than
  three comment lines together (the header of `specialistCache.ts` is a doc comment, at most 15
  lines). No plan step, no history, no emoji.
- The strings of `app/sections.ts` are given in the plan in quotes. Copy them by character, with
  the middle dot (U+00B7).
- You may create or edit files only under `frontend/src`, and these three besides:
  `frontend/package.json`, `frontend/knip.json`, and `frontend/contract/ws_contract.json`. The
  two scripts under `frontend/scripts/` are removed and not edited. Nothing else: not `tasks/`,
  `docs/`, `config/`, `skills/`, `src/`, `tests/`, `scripts/`, `frontend/package-lock.json`, or
  any dot file.
- End every file you write with one newline.

## The report

The report is `D:\bs-worktrees\intel-part2-leg5-report.md`, outside the worktree so that the
worktree stays clean. **Create it before step 6.6a and add to it after every commit**, so that a
stop at any point leaves a record. When you finish, or when you stop early, also print it as your
last message. It holds:

1. A table with one row for each step: the step, the commit (`git -C
   D:\bs-worktrees\bs-intel-part2 log --oneline -1` after the commit), each verify command's
   output lines as printed, and the type check's `tsc_exit` line.
2. For step 6.6b: the list of the plan's names, each ticked when it is gone, and the 21 lines of
   the first verify as printed.
3. The result of the Grep for `FlowVote`, and whether it lost its `export`.
4. Every name that lost its last reader and that the plan doesn't list, with the file. You
   didn't remove it.
5. Every place where the output differed from the plan's prediction, with the output.
6. Anything you claim but didn't run a command for, marked as not run.
7. Anything in the plan that you found ambiguous, and the reading you took.
8. At the end: the output of `git -C D:\bs-worktrees\bs-intel-part2 status --porcelain` and of
   `git -C D:\bs-worktrees\bs-intel-part2 log --oneline ec01c1da..HEAD`.
