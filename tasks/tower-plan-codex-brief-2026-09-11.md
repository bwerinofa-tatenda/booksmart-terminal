# Codex plan leg brief, 2026-09-11

> **Superseded, 2026-09-24. Kept as history only; don't dispatch it.** Codex left on 2026-09-12,
> and Muse, which this brief has building, was retired by the 2026-09-23 routing. Who writes the
> Tower plan is TO11 in `tasks/tower-design-2026-09-11.md`, and the contract that plan must meet is
> section 6 there. The brief was never dispatched.

This brief is self-contained. Read all of it before your first command.

## Who you are and what you produce

You are one leg of a two-leg planning council, running as `gpt-6-astra` with
`model_reasoning_effort=ultra`. You write an implementation plan and nothing else: no source, test,
config, or migration change, and no file changed except your report and the preflight token file.

Your report is `tasks/tower-plan-codex-2026-09-11.md` in the worktree you were started in. A second
leg writes its own plan without seeing yours. The orchestrating session adjudicates the two into one
plan, and Muse Spark 1.3 builds from that plan.

## What to plan

The design is `tasks/tower-design-2026-09-11.md`. Read it in full first. It is the authority for
this run.

- **Section 3, TD1 to TD14, is decided.** Plan those decisions; do not re-decide them. If you believe
  one is wrong, say so in the first section of your report with the evidence, then plan it as
  written and mark the steps it affects.
- **Section 5, TO1 to TO11, belongs to the operator.** Each one becomes a gated step,
  `STOP unless TOn is ruled`, with the design's recommendation written out as what the step does
  once the ruling matches it. Where the design has no recommendation, the step stops.
- **Section 4 is the phase order, Phase 0 to Phase 7.** Phases are always written out in full,
  because P1 to P10 name the locked performance definitions. Section 6 is the contract your plan
  meets, section 8 lists the risks it answers, and section 9 lists where the design departs from
  the 2026-09-01 brief.

In one line, the work is: extract a shared kit from the terminal, build Tower as a second app from a
copy of the terminal's Intel surface, host it at `/tower/`, remove Intel from the terminal, publish
the backend data Tower needs, and then redesign its pages.

Background, read as needed:

- `tasks/intel-app-design-2026-09-01.md`: its section 2 (what exists), section 3 (the nine
  rulings), section 3.1 (P1 to P10, locked), and appendices A and B (maps cited against
  `5f29deb4`, now history). Its section 3.2 routing is superseded.
- `tasks/operator-rulings.md`, read by line: `:3885` onward for the 2026-09-02 rulings; `:5114` and
  `:5183` for the shape of a plan Muse builds from; `:5219` for model routing; `:5700` for the
  resource review close; `:5736` for Muse as the implementer on this repo; the last entry for this
  redo.
- `tasks/resource-review-2026-09-10.md` and `frontend/DESIGN.md` for the design system.
- `docs/tower-mockup.html`, the visual contract, pending the operator's read (TO1).
- `.claude/agents/opus-planner.md:36-88`, the plan shape this repo uses.

## Who builds from your plan

Muse Spark 1.3 through opencode, one dispatch unit at a time, each in its own git worktree:

```
opencode run -m opencode/muse-spark-1.3-contributor-free --variant xhigh --agent build --auto "<brief>"
```

It is weaker than you at complex reasoning, and changes that span several files are its main risk.
Shape every step for that reader.

1. **No judgement reaches Muse.** Take every decision in the plan and give its reason in one line.
2. **Anchor every edit.** Name the file, the identifier, the exact text to find, and the exact
   replacement. Line numbers are hints; the find text is the anchor. Read each file before you write
   its step, and quote what is there.
3. **Red first.** A behaviour change gets its failing test written out in full in the plan,
   committed alone before the change, with the assertion that must fail and the failure it prints.
4. **One concern per step**, each ending in a verify command and its passing output. The passing
   output can never be empty: prefer a command that prints a count or a sha over one whose pass is
   silence.
5. **Scoped commands only.** Muse's shell is reported to cut a command off at 120,000 ms and to
   return empty output when it does, which reads like a pass. The orchestrator re-measures that
   before the first dispatch, so do not treat the figure as measured. The full frontend suite takes
   about 130 s, so a Muse step runs `npx vitest run --project <name> <path>` and the full suite is
   an orchestrator step.
6. **Batched fixes.** Review findings go back to Muse as one fix brief, so each dispatch unit's
   gates must all be runnable inside that unit.
7. **Orchestrator-only work is marked as such.** Muse never runs `npm install`, `npm ci`, a build,
   a dev server, the headless browser scripts, docker, `scripts/deploy.ps1`, `git stash`, or
   `git push`, and never opens `.env` files or edits `config/` or `skills/`. Allocating a `Dnnn`
   number in `docs/work-inventory.md` is also an orchestrator step.

## Plan shape

The plan is a record of what is on disk, written as you go.

- **STATUS block first**, updated after each section lands: `STATUS` (`in progress` until your last
  edit), `LAST UPDATED` (a section that exists in the file now), `TOOLS` (which shell passed the
  preflight, and when), `DECIDED`, `OPEN`.
- **`## Working notes`**: what you established, with its `file:line`, and what you ruled out, with
  the reason.
- **`## Premises`**, a table with the columns claim, label, evidence, when. The label is exactly one
  of measured, mechanism, or observed. The evidence is a command with its output, or a `file:line`
  you read in this run; a citation of another document is not evidence. One row holds one claim, so
  an inference drawn from a measurement gets its own row. A reason not to do work is a claim and
  gets a row. A claim you can't evidence goes to OPEN as a blocker.
- **Then** goal and success criteria, decisions, steps written as `[change] -> verify: [check]`
  with exact files and symbols, and risks.

## What the plan must also carry

- **Mutation checks.** For each guard or behaviour a step adds, the mutant to apply and the test, by
  name, that must fail. Mutate at the seam the user observes, not at the line the test names.
- **Resilience for the Phase 0 prefactor.** Phase 0 moves code and edits no assert. The proof is the
  full list of test titles before and after, not only the count (design TD13). An import path that
  follows a moved file is not an assert edit.
- **Anti-goals**, per phase. The design names two for Intel removal: the "Intel Iris Xe" GPU strings
  in `frontend/src/features/heatmap/engine/uploadRange.ts` and its test, and
  `frontend/scripts/bench-heatmap-rederive.mjs`.
- **Commit rules.** Chris Beams style with this repo's lowercase conventional prefix: subject at most
  72 characters, summary after the prefix at most 50, body wrapped at 72, no em dash, no double
  hyphen, no AI attribution. Path-scoped commits, `git commit --only -F <msgfile> -- <paths>`. Never
  `git stash`.
- **Traps.** Ruff runs as `python -m ruff check --no-cache src scripts tests`, because without
  `--no-cache` it can report clean on a tree that is not. Python tests run with `PYTHONPATH=src`,
  because the editable install points at a sibling repo. `frontend/dist` is served live by caddy, so
  a bare `npm run build` is forbidden and only `scripts/deploy.ps1` builds; from Phase 2 on,
  `frontend/apps/tower/dist` is live the same way. PowerShell 5.1 has no `&&`. A shell tool here can
  accept a command and run nothing. Each dispatch worktree gets its own `npm ci`, run by the
  orchestrator, and never a junction to the main tree's `frontend/node_modules`, because
  `git worktree remove --force` empties a junction's target (design F13 and TD14).
- **Integration.** Muse commits inside its worktree. The orchestrator lands each commit on `main`
  with `git format-patch`, `git apply --check`, `git apply`, and `git commit --only` carrying the
  original message and paths, because `git cherry-pick` refuses while anything is staged and another
  session may have files staged on `main` (design F11). Red commits land alone.
- **Priority if you run short.** Phase 0 to Phase 3 complete first, then the backend phases, Phase 4
  and Phase 5, then Phase 6, then outline steps for Phase 7. STATUS says what you did not reach.

## Rules for this run

- **Read-only except for your report.** Change nothing in the worktree except
  `tasks/tower-plan-codex-2026-09-11.md` and the preflight token file, which you delete after
  reading it back. Run no install, build, test, docker command, or git write. Read-only git
  (`git log`, `git show`, `git grep`, `git ls-files`, `git rev-parse`) is fine. Any subagent you
  start writes nothing.
- **Off-limits files.** Do not read or write `tasks/tower-plan-opus-2026-09-11.md`,
  `tasks/tower-plan-fable-2026-09-11.md`, or `tasks/tower-plan.md`, in this worktree or under
  `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\tasks\`. They belong to the other leg and
  to the adjudication.
- **Long paths only.** The sandbox denies writes through the 8.3 form (`C:\Users\TATEND~1\...`) and
  allows the long form (`C:\Users\Tatenda Bwerinofa\...`).
- **Library types.** This worktree has no `frontend/node_modules`. Read type definitions and library
  source from the main tree, read-only, under
  `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\frontend\node_modules\`. The design cites
  Vitest's `projects` option in `vitest/dist/chunks/reporters.d.BuRON0I0.d.ts` near line 1780, and
  Vite's default `cacheDir` in `vite/dist/node/chunks/node.js` near lines 35681 to 35684. Read
  nothing else from the main tree: other sessions edit it, so it does not match your pin.
- **`AGENTS.md` may reach you only in part**, because it is long. This brief carries what the run
  needs. Where a step turns on a rule there, read that section of the file directly.
- **Secrets.** This rule is the repo's own, quoted as written:

  ```text
  **NEVER open these with the file tools, and never copy them.** No `Read`, no `Edit`, no
  `Write`, no `cat`, no `.bak`, no copying into a worktree or scratchpad.

  **Inspect** (variable NAMES only): `grep -n "PATTERN" .env.prod | sed 's/=.*/=<redacted>/'`

  Applies to subagents too. If a task seems to need the file's contents, it doesn't - ask.
  ```

  "These" are `.env.prod` and `.env.staging`. `docker compose config` prints `.env.prod` in full, so
  it's forbidden too. A question you can't answer without a secret goes to OPEN.

## Preflight, before anything else

A shell here has accepted commands and run nothing, and a probe file left by an earlier run once made
a dead shell look alive. The preflight has three parts. Record the outcome in the report's `TOOLS`
line.

1. Run `git rev-parse HEAD`. It prints a 40-character sha, and that sha must equal the output of
   `git log -1 --format=%H -- tasks/tower-plan-codex-brief-2026-09-11.md`, because the pin is the
   commit that added this brief. Empty output from either is a failed probe.
2. Choose a token now, 8 random characters. Write it with the shell to
   `tasks/tower-plan-codex-preflight-<token>.txt`, read the file back, and compare its content with
   the token. Then delete the file.
3. For the rest of the run, when a command whose pass is silence returns nothing, run one whose
   output can't be empty, such as `git log --oneline -1`, before believing it.

If the preflight fails, write what failed into the report and stop.

## Report discipline

- Your first write creates `tasks/tower-plan-codex-2026-09-11.md` holding only the STATUS block,
  with `STATUS: in progress`.
- Rewrite the file after each decision or section lands, never once at the end. STATUS describes
  what is in the file now, never what you intend to write. Flip it to `complete` as your very last
  edit.
- Disagreements with the design go in the first section after STATUS, each with its evidence.
- Your final message is captured to a file. Keep it short: the report path, whether STATUS reads
  complete, and your three most important disagreements or risks.

## Where you are

The worktree is `C:\Users\Tatenda Bwerinofa\Projects\booksmart-tower-plan`, detached at the pinned
commit. The main tree is `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal`.
