# Rules for every Tower unit

Read this file in full before the unit brief. The plan is `tasks/tower-plan.md`; you don't need to
read it. The unit brief tells you everything a step needs.

## Where you work

- You work in the worktree Cline was started in. Run every command from its root, the directory
  that holds `frontend/`, `src/` and `tasks/`.
- `frontend/node_modules` is already installed and warmed by the orchestrating session. Never run
  `npm`, `npx`, `pip` or any install.

## How a step runs

1. Apply the change: `node tasks/tower-plan/apply-edits.mjs <this brief> <step>`. Never edit a file
   by hand, and never use your own edit tool on a file the brief names, unless a step says so in
   words. The script checks every change before it writes anything, and it stages what it wrote.
2. Run each check the step lists, exactly as written.
3. Commit: `node tasks/tower-plan/commit-step.mjs <this brief> <step>`. Never run `git commit`
   yourself, and never add `--no-verify`.

Every command in a brief ends with one line that starts with `APPLY`, `COMMIT`, `CHECK`,
`KIT-MOVE` or `VERIFY`. **If that last line is missing, the command died.** Stop and report it;
an empty output is never a pass.

## When anything differs

Each command has an **Expect** line naming the lines that must appear. Two kinds of extra line are
normal and are not a difference: the per-file progress lines Vitest prints (`✓ |kit| <file> (N
tests)`), and Node's warning pair `Warning: \`--localstorage-file\` was provided without a valid
path` with `(Use \`node --trace-warnings ...\` ...)`. Anything else is a difference: a named line
missing or different, or a line the Expect doesn't name that reports a failure (`×`, `FAIL`,
`Error`, `error`, `problem`, `failed`).

If the output differs from the Expect line in any way, **STOP**:

- don't retry the command, and don't try another way to reach the same result;
- don't edit anything to make it pass;
- report the step, the command, and its whole output, then end the run.

A line `CHECK <kind> TIMEOUT after 25000 ms` is a stop as well. Every command was measured to finish
well inside Cline's 30-second limit; a timeout means something is wrong, not slow.

## Never

- `npx`, `npm`, `tsc`, `vite`, `docker`, `alembic`, `pip`, a whole-suite `pytest` or `vitest` run,
  or `eslint` without file arguments. The orchestrating session runs those.
- `git stash`, `git reset`, `git checkout -- <path>`, `git restore`, `git rebase`, `git push`,
  `git merge`, `git cherry-pick`, `git commit --amend`.
- Open, read, copy or list `.env`, `.env.prod` or `.env.staging`.
- Touch anything under `config/`, `skills/`, `deploy/`, `alembic/`, or `frontend/dist`, unless the
  brief names that exact path.
- Add a file, a dependency or a line the brief doesn't give you.

## The report

When the last step is done, or when you stop, report in this shape:

1. For each step you ran: its id and the last line of each command.
2. The output of `git log --oneline -12`.
3. The output of `git status --short --branch`.
4. If you stopped: the step, the command and its whole output.
