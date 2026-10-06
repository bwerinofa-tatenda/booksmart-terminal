# Brief: Intel redesign part 2, frontend leg 1 (plan steps 5.1 to 5.18)

You are the implementer for one slice of a planned task. The plan is written; every design decision
is taken. You write the code and the tests the plan describes, one commit per step, and you report
what happened. You don't redesign anything.

## Where you work

- Worktree: `D:\bs-worktrees\bs-intel-part2`, branch `intel-part2`. It starts clean at `9a83a4ff`.
  Stay on this branch. Don't push, merge, rebase, stash, or switch branches.
- The plan: `tasks/intel-redesign-part2-plan-2026-10-05.md` in this worktree. It is 4,600 lines, so
  read it by line range and never whole.
- The mockup the plan cites: `docs/intel-redesign-mockup.html` in this worktree. Read only.
- Paths in the plan's phase 5 are under `frontend/src` unless a step says otherwise.

## What to read first, in this order

| lines of the plan | what it is |
|---|---|
| 2674 to 2728 | Phase 5's rules and the fixtures table. Binding for every step |
| 963 to 1010 | "Wording the mockup doesn't have", table W. Step 5.13 copies its text by character |
| 2730 to 3075 | Steps 5.1 to 5.18, your whole scope |

A step cites decisions (`K19`), notes (`N51`) and departures (`M5`). Find one with a search for its
identifier at the start of a table row or a heading (`| K19 |`, `### N51`) and read only that part.

**Read the existing code before you write beside it.** An earlier run of this route failed on
exactly this: it wrote a new pattern where the tree already had one. Before each step, open the
file the step names and one neighbouring test file, and match their imports, naming, and test style.
The plan's line numbers (`:57-58`) are hints; find the symbol by name.

## Scope

Steps 5.1 to 5.18, in order. Stop after step 5.18. Steps 5.19 onwards belong to another leg.

You may create or edit files only under `frontend/src` and the one file
`frontend/contract/ws_contract.json`. Nothing else: not `tasks/`, `docs/`, `config/`, `skills/`,
`src/`, `tests/`, `scripts/`, `package.json`, a lock file, or any dot file.

## One commit per step

Each step is one commit, in the plan's order. A step marked **P** moves code and touches no test
file. A step marked **R** adds failing tests and no product code. A step marked **G** adds the
product code that makes them pass and doesn't edit the test's assertions.

For each step:

1. Make the change.
2. Run the step's `-> verify:` command and read its last lines.
3. Commit only the files of that step:
   `git add -- <exact paths>` then `git commit -m "<subject>" -m "<body>"`.

Never `git add -A`, `git add .` or `git commit -a`. Never `--no-verify`. When a hook refuses the
commit, read its message. Then fix the cause.

**If a verify prints something the plan doesn't predict, don't bend the code or the test until it
matches.** A different count, a different failing test, or a different error is a finding. Write it
in your report with the output you saw, then carry on if the step's intent is met (red is red for
the stated reason, green is green with no failure), or stop if it isn't.

**If a test that existed before your change fails, stop and report.** Don't fix it and don't
delete it.

## Commit messages

The `commit-msg` hook refuses a message that breaks these:

- Subject: `type(scope): summary`, all lower case, no full stop at the end, 72 characters at most,
  and the summary after the prefix 50 at most. Examples: `refactor(intel): move pagerange to its
  own module`, `test(intel): pin the page's clock rules`, `feat(intel): add the clock rules`.
- A blank line, then a body of one to three lines, each under 72 characters, saying what the step
  does and its plan number (`Plan step 5.7.`).
- No em dash, no double hyphen, no emoji, no attribution footer of any kind.

## Commands

The shell is PowerShell on Windows. Run every test command from `frontend/`. A command is cut off
at 120 seconds, so run only the file-scoped commands below; each takes under 20 seconds.

| command | baseline at `9a83a4ff` |
|---|---|
| `npx vitest run src/features/intel src/app` | 12 files, 109 tests passed |
| `npx vitest run src/services/mock/fixtures/contract.test.ts` | 70 passed |
| `npx vitest run src/services/datasource/MockDataSource.test.ts` | 14 passed |
| `npx vitest run src/features/intel/specialists/specialistCycle.test.ts` | 28 passed |
| `npx eslint <the files you changed>` | no error |

Don't measure these baselines again; start from them. A command that returns no output at all has
not passed: run it again and read the `Tests` line.

**Never run** `npm install`, `npm ci`, `npm run build`, `npx vite build`, `npx tsc -b`, a whole
`npx vitest run` with no path, `git clean`, or any docker command. `frontend/node_modules` is a
link into another tree and `frontend/dist` is served to the public. The caller runs the type check
and the whole suite after you finish.

## Code rules

- TypeScript strict. No `any`, no `@ts-ignore`, no `eslint-disable`.
- Default to no comment. Where one is needed it is one or two lines saying why, never more than
  three comment lines together. No emoji in code.
- The strings a trader reads are given in the plan in quotes. Copy them by character: `…` is
  U+2026, `−` is U+2212, `·` is U+00B7, `×` is U+00D7, `—` is U+2014, and `▲`, `▼`, `○` are as
  written.
- Tests: no `setTimeout` waits, no sleeps, no mocks of modules. Assert on returned values.
- Add no export, file, option or abstraction the plan doesn't name.

## When you finish, or when you stop early

Write the report to `D:\bs-worktrees\intel-part2-leg1-report.md` (outside the worktree, so the
worktree stays clean) and also print it as your last message. It holds:

1. A table: step, commit sha (`git log --oneline -1` after each commit), the verify command's
   `Test Files` and `Tests` lines as printed.
2. Every place where the output differed from the plan's prediction, with the output.
3. Anything you claim but didn't run a command for, marked as not run.
4. Anything in the plan you found ambiguous and the reading you took.
5. The output of `git status --porcelain` and `git log --oneline 9a83a4ff..HEAD` at the end.
