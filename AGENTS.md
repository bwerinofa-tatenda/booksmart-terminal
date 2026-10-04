# BookSmart - AGENTS.md

Trading-intelligence platform for gold futures (GC on COMEX). Telegram-first delivery via an async Python pipeline. The default runtime (`python -m booksmart`) **does** start the WebSocket server; the React + Vite dashboard in `frontend/` runs from its own dev server and is not started for you. Production-grade.

This file holds the rules. The history and measurements behind them are in `docs/archive/agents-md-2026-09-24.md`, the full text as it stood before the 2026-09-24 trim, under the same headings; read the matching section there when a rule's reason matters to your task. A rule's dated reversals and incidents live there and in `tasks/operator-rulings.md`, not here.

---

## Agent operating rules (project-wide)

These apply to every session. They override any default that conflicts.

- **Autonomous bug fixes are ON** (operator ruling 2026-08-15). A bug you find while doing a task belongs to that task, so fix it and go with your own recommendation. The standard the fix is held to is binding:
  1. **Root cause, not symptom.** `diagnose` binds. Its Phase 1 is the gate: one command you have already run, its output pasted, before any theory.
  2. **Red before green.** The failing test is committed on its own, first. Where the test guards the signal and emission path, risk and sizing, or data integrity, then run `pin-the-defect`'s mutation check on the fix.
  3. **Minimal blast radius.** Only the lines the fix needs. Orphans your change created are yours to remove; adjacent code is not.
  4. **Verified.** `PYTHONPATH=src python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests`, output shown.
  5. **Recorded.** A `Dnnn` row in `docs/work-inventory.md`, carrying the ruled-out causes as well as the found one.
  6. **The STOP conditions below still outrank this**, and so does the standing flag on anything that makes the system more active. A fix that would delete substantial logic that is not yours, touch `BaseFeed`/`BaseOptionsFeed`, add a Rithmic path in Python, or write `.env` is handed over *finished but unapplied*.
  7. **Live bind mounts still get the ordering check.** An autonomous fix under `config/` or `skills/` is a deploy. Measure from inside the container first.

  **What is yours:** a **coding** decision pertains to the task. A decision whose product is **text a human reads** (doctrine, manual prose, chapter wording, a UI design) comes back to the operator.
- **Plan first.** Enter plan mode for any non-trivial task (3+ steps or architectural decisions). Write a spec under `tasks/` (`tasks/todo.md` by default) before implementation. If something goes sideways, STOP and re-plan. **A plan carries a `## Premises` table** (2026-09-06): every load-bearing factual claim gets a row with the claim, its label (**measured** / **mechanism** / **observed**), the command or `file:line` that established it, and the date. A claim that can't be evidenced moves to OPEN as a blocker; evidence is never a citation to another document. **One row, one claim, one label**: an inference from a measurement is a separate claim and doesn't inherit its label. **A reason for NOT doing work is a claim too** (*we won't need it*, *it costs about two*), on the same bar, and an estimate nobody ran is not **measured**; D480 is the worked example. Both plan reviewers audit the table, and a load-bearing claim missing from it is a blocker. The shape is in `.claude/agents/opus-planner.md`.
- **A written plan ENDS the work** (operator ruling 2026-09-22). Implementation starts only on an explicit go **in words**. No worktree, brief, dispatch, implementer or plan reviewer after a plan without one. An approved plan, an order of work, or a recommendation the operator took is not a start signal (D298). A plan that can't proceed without product code is not a go either; stop and state what the next step would be. A `## CONTRACT` frozen by mistake stays frozen; the hold goes in STATUS. **Narrowed 2026-09-23: the hold covers code that goes INTO the product, not code that measures it.** A read-only measurement script under `scripts/`, its tests, and a prefactor of an investigation script run once their plan is written. Anything under `src/`, `config/`, `skills/`, `frontend/`, `services/`, `alembic/`, the compose files or `deploy/`, and any script that writes to the database, the bridge or a running container, waits for a go. Judge a borderline case by what the code does to the running system, not by its directory.
- **Verify before done.** Run `PYTHONPATH=src python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests` and show the output. Ask: "Would a staff engineer approve this?" `--no-cache` is load-bearing; see Commands.
- **Finish it, don't hand it back.** Before reporting done, sort everything you'd write into three bins. **(1) You could have done it**: do it; this bin is empty by construction. **(2) A rule forbids acting alone** (a STOP condition, a blocked probe, an `.env` write, a decision whose product is prose): report it *finished but unapplied*, with root cause, the exact change, and the test that pins it. **(3) Outside the request**: one line only if it changes what the operator does next, otherwise `docs/work-inventory.md`. State the completion criteria and verification command before starting. **"I verified this and did nothing about it" is an incomplete task presented as complete** (2026-08-15): if you got far enough to verify it, fix it.
- **A plan's `## CONTRACT` block freezes, and review stops at two rounds** (D564, 2026-09-12). A plan opens with a CONTRACT written before implementation: numbered deliverables, the checks that decide done, the anti-goals. It freezes when it carries `**FROZEN:** YYYY-MM-DD` with a real date; then `scripts/contract_freeze.py`, run by `scripts/hooks/pre-commit`, refuses a commit that changes the block's words or removes it. Later learning goes below the block or into `docs/work-inventory.md`. The only way to change a frozen block is `**AMENDED:** Dnnn <reason>` inside it, in the same commit. The gate doesn't score a deleted or re-created plan file, and git runs no pre-commit hook on a merge commit it makes itself or on a cherry-pick, rebase, or revert. **From review round three, a non-blocking finding becomes a work-inventory row with a trigger; a blocker still blocks.** A bug inside the contract is fixed in the task; a finding outside it is a row. Forward-only. Whether this worked is DE-63.
- **Multi-step work carries a progress log** (2026-08-15). A `STATUS` block at the top of the task's spec under `tasks/`, with six fields: `STATUS`, `LAST UPDATED`, `DONE` (committed work, each with its sha), `NEXT` (the single next command or edit, for a cold reader), `DECIDED`, `OPEN`. `DONE` and `NEXT` are the load-bearing ones. **Update it at each commit and each dispatch** (2026-09-24), and commit it path-scoped with the step it describes. **Dispatching a subagent is a step, logged in the turn it happens**, with the four facts a resume can't re-derive: the report path, the commit the agent is reading (its line citations resolve with `git show <sha>:<path>`), the scope it was given, and the one command that shows whether it left anything (an `ls` of the report path). The same holds for anything else running outside the tree: a background job, a long suite, a deploy.
- **Minimal blast radius.** Each change touches only what's necessary. Find root causes. Simplicity and the stopgap rule are in **Design principles** below.
- **Subagents for breadth.** Offload research, exploration and parallel analysis to subagents to keep the main context clean.
- **Model routing** (operator rulings 2026-09-23, 2026-09-24, 2026-09-25 and 2026-10-04; `~/.claude/CLAUDE.md` §5 carries the same routing, so change the two together).
  - **Implementation**, and the fixes that come back from a review: DeepSeek V4.1 Flash through the Cline CLI (2026-09-25, after opencode Go refused for funds), `cline -c <worktree> -m cline-free/deepseek-v4.1-flash --thinking xhigh --auto-approve true "<one-line prompt pointing at the brief file>"`, with the task's own worktree as `-c`. `xhigh` is the top of `--thinking`.
  - **Planning**, in two tiers on Opus 5.5: `opus-planner` at high for one to three phases, `opus-planner-xhigh` at xhigh for four or more or when the count isn't known. A high run that finds four or more phases stops with OPEN "needs the xhigh tier", and the xhigh run continues from its file.
  - **Reviews**: `opus-code-reviewer` for a commit range and `opus-plan-reviewer` for a plan, both Opus 5.5 at high, the final gate included.
  - **Signal-evaluation council**: one `opus-designer` leg on Opus 5.5 at xhigh. Its report says it had one leg.
  - **Investigation**, read-only, in two tiers (2026-10-04): `sonnet-investigator` on Sonnet 5.5 at high for exploration and fact-finding, where the answer is a fact (where a thing lives, what a query or a log returns, how a path runs through the code); `opus-diagnoser` on Opus 5.5 at high for a root cause chosen among competing explanations, following `diagnose`. A `sonnet-investigator` run that turns into a diagnosis stops with OPEN "needs `opus-diagnoser`", and the Opus run continues from its file.
  - **A built-in agent type inherits the session's model and effort** (2026-10-04): the Agent tool takes no effort argument, so `general-purpose`, `Explore`, `Plan`, `claude` and a fork run at whatever the session has, and 40 `general-purpose` runs went out on Opus 5.5 at high, xhigh and max that way (`python tasks/agent-cost.py`). Dispatch a defined agent. Where none fits, pass `model` and say in the dispatch turn which effort the leg inherits.
  - **Not routed to**: `fable-planner`, `fable-code-reviewer`, `fable-plan-reviewer`, `fable-designer`, `opus-phase-reviewer`, `opus-reviewer`. Use one only when the operator asks by name, and ask before any Fable leg (2026-09-08).
  - **When a review runs** (2026-09-23): reserve it for impactful work at critical points. Inside a sprint, a critical point is a merge of product code into `main`, the step before a deploy, or the sprint's close, and one review may cover several phases. Outside a sprint, a quick implementation gets a need check first, recorded as one line with its reason in the plan's DECIDED. A review is needed when the change reaches the running system, carries correctness a test can't easily show, or would be expensive to undo; read-only investigation code with its guards pinned doesn't need one. Its scope is the affected files and their direct callers and callees, never the whole project. Findings are batched into one fix brief, never handed over raw.
  - **The plan still carries** every decision taken, the exact text to find and its replacement, the red test and the assertion that must fail, each step's verification command, and the anti-goals.
  - **Cline saves the last `-m` as the default for every session**, so name `-m` on every run. Running `cline` also updates the CLI in place, and its shim is missing for about 40 seconds while that runs; `cline is not recognized` in that window is the update, not a broken install. The Claude Code auto-mode classifier can refuse a dispatch as an unsafe agent launch (2026-09-25); don't work around it, hand the command to the operator. **No fallback route is ruled**: a refused leg waits or goes back to the operator.
  - **A brief past a couple of lines goes in as a FILE**, never as the prompt argument: PowerShell splits a multi-line argument and strips its inner quotes. Copy the brief into the worktree as an untracked file and make the prompt one line pointing at it. Keep the exact before-and-after text and the verification commands out of one long unbroken block, because a leg reads by line range.
  - **Cline kills any command its leg starts at 30,000 ms, and no CLI flag raises it** (measured 2026-09-12). The full pytest run, `npx tsc -b`, a whole `npx vitest run`, any docker build and every deploy belong to the dispatching session. Give the implementer file-scoped commands and the baseline counts, and check a plan written for opencode's 120,000 ms cap against 30,000 ms before dispatch.
  - No retention or training terms were found for the `cline-free` tier (checked 2026-09-25): its model page says nothing, and the CLI's notice defers to the upstream provider. Go's zero-day retention covered opencode Go only.
  - Superseded routes, with their mechanics, are in the archive: GLM 5.3 Flash through Cline, Muse Spark through opencode, and DeepSeek V4.1 Flash through opencode Go (2026-09-23 to 2026-09-25, ended when Go refused for funds).
- **A gate or review report is written to a tracked file before the next action** (2026-08-14). When a subagent returns a gate, review, council or audit, write it out before you answer, plan the next step or start the fix: `docs/<subject>-<gate>.md` plus the `!docs/...` line that un-ignores it. A summary is not the artifact, and neither is a grep over it. **An artifact that exists only in context is an incident to raise in the turn you notice it**, not a schedule item.
- **An operator ruling is written to a tracked file in the turn it is given** (2026-08-14). The register is `tasks/operator-rulings.md`, and it records the **destination**, not just the ruling, and an empty destination is the alarm; the substance goes in the document that owns the surface. The short replies are the dangerous ones: "ok", "noted", "yes", "we'll take 100" leave no artifact behind unless you write one.
- **The subagent definitions live in this repo, at `.claude/agents/*.md`, tracked** (2026-08-14). Project scope beats user scope with no merge, so the copy here is the one that loads; edit it, not a home copy. `.gitignore` needs the shape `.claude/*`, `!.claude/agents/`, `.claude/agents/*`, `!.claude/agents/*.md`. **A new or edited agent file may not reach the running session straight away** (2026-09-24): a leg dispatched after its definition was edited ran the old body, and the new definitions reached the same session only later, after a context compaction. Before dispatching an agent whose definition changed in this session, check that the Agent tool lists its new description; if it doesn't, restart.
- **Read files with `Read`, search with `Grep`; never `cat`/`head`/`tail`/`sed -n` them into view** (2026-08-13; stated here because subagents and implementers load this file). An `Edit` after the file drifted, or with no prior `Read`, is a hard refusal; `sed -i` is outside both refusals, and two sessions share this tree. `sed -i` also rewrites a CRLF file's line endings, exits 0 when it matched nothing, and is unanchored. On Windows, cp1252 in any Python or PowerShell step of a pipe breaks on box-drawing characters. The shell keeps tests, `git`, `ruff`, `docker`, and output that is a computation. **`Read` on a huge file is bounded by tokens per call (25,000), not by file size**: `docs/work-inventory.md` rows average about 1,180 tokens, so read 10 to 15 rows per call, and bisect the limit before concluding a file can't be read.
- **A recommendation is gated before it is offered, and it stays MINE after the operator takes it** (D298, 2026-08-20). Before handing over an order, verify for every item what it takes effect on and what gates it (a compose value on a recreate, a `config/` or `skills/` edit the instant it lands but cached per process, an `.env.prod` key through a targeted `sed -i` or the operator). Before offering options, verify each is available and that they differ the way you claim. A ratified recommendation is recorded as *operator went with a decision I recommended*, never as the operator's decision, and never described back to them as their choice. This binds the decision-log row, the task and plan files, and the reply, and attribution doesn't flip when it turns out wrong.
- **An absence is not a finding, and an incident claim carries the query that would refute it** (2026-09-06). A zero from any instrument is never evidence of absence. Before reporting an absence as a fault, state what the healthy case returns for the same query; for tape presence that's `PYTHONPATH=src python scripts/tape_coverage.py --days 7` (scheduled minutes beside stored rows, read off `products.MarketHoursSpec`). An incident claim carries its refuting query and that query's result in the same message.
- **Self-improvement log.** After any correction from the operator, record the pattern as a concrete rule in `tasks/lessons.md`. Before work on a subject, grep `tasks/lessons.md` for it; don't read the whole file.
- **Market dynamics ledger** (2026-08-13). When a session learns how the market behaves (a measured distribution, a mechanism the tape has, a doctrine ruling about what an event means), record it in `docs/market-dynamics-ledger.md` before the context closes. Entries are raw and carry the four evidence labels the manuals use. It is separate from `tasks/lessons.md`, which is about how to work; neither substitutes for the other.
- **Edge measurements carry a timing component. Operator ruling 2026-09-24.** *"when you measure edges add a timing component, im sure there are times where wins are clustered and where losses are clustered."* An edge investigation planned on or after 2026-09-24 reports its result by time as well as pooled, on two axes: when in the trading day the trade was taken, at two levels (the general buckets, meaning overnight, cash open, midday, close and day of week, and then 30-minute slots on the exchange clock in `MarketHoursSpec.tz`, never UTC, so the daylight time change doesn't shift them), and how wins and losses run across sessions, so a regime that pays for a week and then stops shows as a run instead of averaging away. **Three guards, because a random win and loss sequence clusters too**, and round two already showed selection on noise here (15 discovery passes, 0 in the holdout, `tasks/state-expectancy-results.md`): the buckets are named in the plan before any number exists, with the cash session read from `MarketHoursSpec.cash_session`; every bucket counts in the comparisons the chance expectation and the edge bar are computed from; and a timing cell that passes is a candidate needing its own holdout. **The 46 slots of a Globex day are tested as one question first**, by permuting outcomes across slots within each session date, and a single slot is read only if that passes; the plan names a minimum rows per slot, below which a slot is reported and not tested. Samples are thin at that grain: the 237 signals of 2026-09-01 to 2026-09-23 are about 5 per slot. Standard errors stay clustered by session date. A frozen confirmation round is not re-sliced, because slicing a confirmation afterwards is the post-hoc selection it exists to rule out; a timing candidate goes to the next discovery round. For flag tasks, timing is an integration parameter and never a verdict on the concept. Full entry and readings: `tasks/operator-rulings.md`, 2026-09-24.
- **Record-keeping is proportionate** (2026-09-24). A `Dnnn` row is for a decision that changes system behaviour, bug fixes included; a working choice inside a task goes in that task's DECIDED. A fact is written once, in the document that owns it, and cited everywhere else.
- **Features ship live, never in shadow mode** (operator ruling 2026-09-28). A feature we implement has already been thought about, planned and decided on, so a plan doesn't carry a shadow stage and a deploy doesn't ship one, unless the operator says otherwise for that feature. Verification runs beside the live path instead of gating it, so the pre-launch bar (mutation-checked guards, the more-active flag) goes up, not down. The one shadow setting left is `archetype_construction`, queued as its own item (D615).
- **Respect the STOP conditions** below. They take precedence over autonomous progress.

### Skills that bind

Three procedures live in `~/.claude/skills/` and apply to every project. The facts each needs here are below it.

- **`diagnose`** binds the moment something is reported broken, dark, stuck, slow or wrong, **including a symptom you discover yourself**, before any theory. **Phase 0**: one grep over `tasks/` and `docs/` for the symptom's OWN identifier (the column name, the error string, the metric key), not your theory's vocabulary; a prior claim marked *predicted* or *expected* goes into the Phase 3 ranking. **Phase 1** is the gate: one command already run, its output pasted. Then 3 to 5 ranked falsifiable hypotheses before testing any, and **run the control**: does the healthy product also have the cause you allege? Worked example: the null `atr_points` population of 2026-09-06, which `tasks/step2-d377-d378-2026-08-24.md` had already predicted.
- **`pin-the-defect`** binds whenever a test is written or judged. A green test is only evidence that the test and the code agree; the bar is that changing the behaviour makes *this* test fail. A test is judged on two axes (D497): **sensitive**, break the behaviour and it fails, and **resilient**, restructure the code without changing behaviour and it doesn't move.
  - **The full mutation routine** (each guard mutated, killed, reverted and reported) **applies to tests that guard the signal and emission path, risk and position sizing, and data integrity** (persistence, migrations, purges, heals) (2026-09-24). Elsewhere, the committed red-then-green test is the bar. **Mutate at the seam the user observes, not at the line the test names**, or the test chooses its own mutant.
  - **The resilience instrument is the prefactor**: when code has to move before new behaviour fits, do that move first, alone, touching no test file. Three commits in order: prefactor, red, green. **Only an edit to an ASSERT is evidence** of a change detector. Following a moved symbol (an import, a name, a constructor call) isn't, and neither is an ARRANGE edit, except an arrange that can't be rewritten because the state it forced no longer exists. And show the prefactor was behaviour-preserving before reading any edit as evidence; `1da83e46` is the counterexample. Consolidating test support (`tests/fakes/`) is a third legal shape and measures no resilience.
  - **Private state may ARRANGE, never ASSERT.** Assert through the seam: a return value, an emitted event, a persisted row, a rendered frame.
- **`trace-to-request`** binds before declaring a body of work done: what is missing, what nobody asked for, what implements a different reading of the request. Run it separately from the defect review.

**Writing.** There is no writing skill; ASD-STE100 was retired on 2026-08-09 and nothing is swept for it. Write ordinary careful technical English for a reader whose English is a third language. **The prose standard is the Google developer documentation style guide, enforced by a linter** (2026-08-18). `docs/style-guide.md` is the authority and `.vale.ini` its mechanical half; change the two together. Google is the base layer under the manual writing contract, which wins any conflict.

- **Adoption is forward-only, and the gate is `python scripts/vale_changed.py`, not bare `vale`**, because Vale lints whole files and bare `vale` hands back every legacy alert in a file you touch. Install: `npm i -g @vvago/vale`, then `vale sync`; the npm package creates no shim here, so copy `%APPDATA%\npm\node_modules\@vvago\vale\bin\vale.exe` into `%APPDATA%\npm\` and run it from PowerShell.
- **The scope is five tiers in four `.vale.ini` sections**, by design: tier D (`src/**/*.py` docstrings) has no Vale section, and its volume is enforced by `scripts/comment_budget.py`. `docs/style-guide.md` holds the table. At tier C (plans, decision logs, task specs, `AGENTS.md`, `.claude/agents/`) the timeless-documentation, first-person and "avoid *will*" rules are off. `skills/` isn't governed. An agent definition whose unquoted `description:` holds a colon and a space returns `E201:yaml:` instead of alerts; that's expected and recorded in `docs/style-guide.md`.
- **Em dashes are allowed, conservatively and unspaced** (`like—this`); prefer a full stop, comma, colon, brackets, or semicolon first. **The en dash and the prose double hyphen stay banned.** Two gates stay closed and aren't bugs: `scripts/hooks/commit_msg_check.py` rejects an em dash in a commit message, and `scripts/manual_check.py` flags one in a trader or risk manual chapter. Semicolons are allowed.
- **The manual writing contract** (`docs/trader-manual/PLAN-v2-restructure.md`, `docs/risk-manual/PLAN-v2.md`): never refer to anything findable only in the code, keep the four evidence labels (*measured*, *convention*, *mechanism*, *not measured and it matters*) as fixed vocabulary, and never shorten a sentence by dropping a hedge that reports real uncertainty.
- **Nothing already written is a work list.** Don't open a chapter to bring it into line with anything.

### Premise traps on this repo

`diagnose` Phase 2 sends you here. The incident behind each is in the archive under the same heading.

- **`config/` and `skills/` are production, mounted live from this working tree** into all three product services (`./config:/app/config`, `./skills:/app/skills`). An `Edit` under either is inside the running containers the instant it returns, with no build and no restart. Both payloads are read once and cached, so a live process keeps the old text and the next process start gets the new one, which is when a bad edit crash-loops (a watchdog restarts processes). **Before editing or deleting under either, run `docker inspect <container> --format '{{range .Mounts}}{{.Source}} -> {{.Destination}}{{println}}{{end}}'` and ask whether the CURRENTLY DEPLOYED image works against the new file**, not whether the tests pass. Record: `docs/session-2026-08-14-open-items.md` §24.
- **`scripts/docker_autoheal.ps1` is read by a Windows Scheduled Task every five minutes**, so an edit to it is a deploy. Disable the task around any edit (`Disable-ScheduledTask -TaskName BookSmartDockerAutoHeal`) and re-enable it in a `finally`; a run that reads the file mid-edit dies. `scripts/pg_backup.ps1` is the same shape on a daily trigger. **`-WindowStyle Hidden` does nothing on this host** (Windows Terminal ignores it), so the task launches through `wscript.exe //B //Nologo scripts/run_hidden.vbs`; don't remove that indirection (D248).
- **`frontend/dist` is bind-mounted into the caddy container and served to the public TLS edge per request.** `npm run build` in `frontend/` writes straight into it. **Never run a bare `npm run build` on this tree**; check the frontend with `npx tsc -b` and `npx vitest run`. `scripts/deploy.ps1` builds into `frontend/dist.next`, swaps atomically, keeps `frontend/dist.rollback`, and force-recreates caddy; that indirection is the safety property, so don't simplify it.
- **`.env.prod` is read only at container CREATE**, so an edit sits inert until the next recreate and then fires in full, possibly in another session (it cost 35.1 hours of tape, D305). Treat any `.env.prod` write as a staged deploy: say so in the task file with what it does when it fires, and compare the running environment with the file before any recreate, names only. Collapse `$$` to `$` before comparing, clear every key the service's compose `environment:` block pins, and compare by SHA-256 rather than printing values. The names side: `(docker inspect <container> | ConvertFrom-Json).Config.Env | ForEach-Object { ($_ -split '=', 2)[0] } | Where-Object { $_ -like 'PREFIX*' }` against `grep -n "PREFIX" .env.prod | sed 's/=.*/=<redacted>/'`. **The cheap discriminator first**: if `(Get-Item .env.prod).LastWriteTimeUtc` is earlier than `docker inspect <c> --format '{{.Created}}'`, nothing is staged on that container. Run it only over the five services that declare `env_file: .env.prod`: the three products, `watchdog` and `rithmic-bridge`. A `--no-deps` recreate of the three products leaves the other two on the old environment (D340, D587).
- **Templates**: `config/templates/` holds exactly `gc-default.yaml`, `es-draft.yaml` and `nq-draft.yaml`, pinned at three by `tests/test_svi.py`; every reader resolves the profile's template (D246). Before deleting or renaming a file on either mount, measure from inside the containers which file each product actually opens, as D246 did; deleting a file ahead of its image caused the 2026-08-14 incident.
- **A chain reports the first leg's error as the last leg's cause.** Specialist DEFERs blame DeepSeek for what is an OpenRouter rate limit. Confirm the named component is the one that failed.
- **`docker logs` silently returns a stale capture when you ask for more lines than the current log file holds.** Start at `--tail 200`, print the newest timestamp, and confirm it's near now before widening; a PID change means you straddle a restart. `--since` with a naked timestamp is LOCAL time, so bucket on the log line's own UTC stamp rather than filtering with docker. Don't pipe `docker logs ... 2>&1` through PowerShell; use `cmd /c "docker logs ... > file 2>&1"` and read the file.
- **`docker compose config` prints `.env.prod` in full.** The test isn't "am I opening `.env.prod`" but "does this command read it on my behalf and print what it found"; anything that renders, templates, diffs or dumps a config is in that class. Always filter at the point of use, and prefer a check that needs no render (`Settings()` under an explicit env var).
- **Never date a file from its creation stamp**: an `Edit` rewrites the file, and `ctime == mtime` to the second means the stamp was minted by a rewrite. `docs/` is gitignored, so date from `git log --diff-filter=A --format=%cI -- <path>` when tracked, from the sibling repo `Projects/booksmart`, or from the `ls -l` captures in `docs/archive/fable_sessions_export.jsonl`. The graphify snapshots index no `docs/` path, so they can't date one.
- **Probes that look blocked and aren't, and one that looks healthy and isn't.** Re-test a "blocked" probe before repeating that it is blocked; a wrong database name, a path rewrite, an unpublished port, a silently dead tool and a real refusal read the same from the error text. Name a truly blocked command and hand it to the operator; never substitute inference for it.
  - **Database reads work**: `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "..."`. The database is `booksmart`. There are three populated schemas: `research`, `public` and `booksmart_data`. `signals`, `signal_attempts` and `uoa_alerts` are in `booksmart_data`; `absorption_events` and `pattern_episodes` are in `public`. Ownership isn't derivable from the subject, so ask the catalog every time: `select table_schema, table_name from information_schema.tables where table_name = '<name>';`
  - **Git Bash rewrites paths**: `schtasks /TN` and absolute container paths (`/tmp`, `/app`, `/usr`) get mangled. Run `schtasks /Query` and container execs from PowerShell. `schtasks /Create` is presumed blocked.
  - **`scripts/deploy.ps1` is not blocked by rule** (2026-08-16), and its build, migrate, recreate order is its own and must not be taken apart. The Claude Code safety classifier is a separate gate, and its refusals are unstable: the same command can be refused and then permitted with nothing changed. Retry, count the attempts, report the count, and don't build a theory of which commands it refuses. A refusal after an operator grant doesn't mean the grant failed.
  - **NATS is not reachable at `localhost:4222`**, by design: `deploy/docker-compose.caddy.yml` clears the port with `ports: !reset []` (P10 security review §6.6). A host probe hangs retrying. Run inside the compose network with `NATS_URL=nats://nats:4222`: `docker compose cp` the script to `/tmp`, then `exec` it from PowerShell. Don't recreate nats and don't edit the base compose file's `ports:` (D279, D323).
  - **The `Bash` tool can accept a command and run nothing, or run it and lose its stdout, intermittently, even within one session.** Its empty return then reads as a passing gate. Prefer a check whose empty output is impossible over one whose empty output is a pass: lead with `git rev-parse HEAD`, `wc -l` on a known file, or `git log --oneline -1`. After any empty return from a check whose pass is also empty, re-run it in the other shell before believing it. A side-effect probe needs a unique filename and a content check, because the scratchpad is shared by every agent a session dispatches. `PowerShell` is in every Bash-carrying agent's tools (D484).

**Where requests live** (`trace-to-request` step 1, most authoritative first): the operator's own words in the conversation, then the task and any `#nnn` in the commits, then the `docs/work-inventory.md` line item, its `## ▶ EXECUTION ORDER` entry and the decision row that ruled it, then the sprint document under `docs/` that owns the surface.

**Red before green is binding for behaviour changes.** Write the failing test, show it failing for the stated reason, then write only enough code to pass it. **The evidence is the commit**: the failing test is committed on its own first, so the red state is in git history. Exempt: investigation whose answer is a measurement rather than a crash, and changes with no behaviour to pin (copy, colour, pure layout).

---

## Design principles

Adopted 2026-08-05. These are the BookSmart-bound form of the global design principles; where the two differ, this file wins. The STOP conditions outrank both.

- **Replace, do not accumulate.** When you supersede a path, delete the superseded one in the same change. Three things are not obsolete paths, and removing them is a defect: pre-existing dead code you didn't touch (mention it, don't delete it), the `alembic/versions/` chain (it rebuilds the live Timescale volume), and any `_enabled` flag or provider fallback that a decision-log entry put there deliberately. To remove one of those, change the decision first.
- **Simplest implementation that fully meets the current requirement.** No speculative abstraction, configuration, or indirection. When the operator asks for design input, give the options and the tradeoffs.
- **Grow in layers.** Start from the smallest version that works end to end, then add each capability on top of something that works. A half-migrated state that emits nothing is worse than the path it replaced.
- **Keep components modular and concerns separated.** A new concern gets its own module.
- **Prefer established, well-maintained libraries** when they reduce complexity or improve reliability. The no-second-Rithmic-path rule outranks this. Adding a package means a Docker image rebuild, so put it in the plan.
- **Lean on the dependencies already here** before writing your own or adding a package. Check a library's documentation and types before assuming it lacks a capability.
- **Decide architecture for the long term.** A stopgap is a decision-log entry with an owner and a removal trigger, never a default. The interim `GCQ6` front-month pin is the worked example.

---

## Architecture realities an agent will miss

**Line numbers in any document are hints, not addresses**: some stay exact and others drift by hundreds of lines, so a wrong one doesn't feel wrong. Anchor on the identifier (`grep` for `def is_poll_window_open`); cite `file.py:NNN` only in a report against a fixed revision.

**The C# `rithmic-bridge` sidecar is the only path to Rithmic.** Python never opens a Rithmic connection. It subscribes to NATS subjects (`rithmic.{trade,bbo,mbp,mbo}.{symbol}.{exchange}`, `rithmic.options.bbo.{symbol}.{exchange}`, `rithmic.front_month.{symbol}.{exchange}`). The bridge handles WSS/Protobuf and takes commands on `rithmic.command` (`subscribe`, `unsubscribe`, `roll`, `subscribe_options`, `unsubscribe_options`, `list_options`, `get_front_month`). **Do not add a Python Rithmic client.**

**The bridge healthcheck doesn't mean the bridge is ready.** It catches a wedged status loop (a file touched every 5 s) and doesn't test the Rithmic connection, and the product services depend on the bridge with `condition: service_started` anyway. To verify a connection, subscribe to `rithmic.status` and wait for `connected=true`.

**Two options paths**, selected by `OptionsProvider` in `config.py`:
- `OPTIONS_PROVIDER=rithmic`: real-time through the bridge, greeks computed client-side. **This is GC.** It streams many expiration roots (monthly and weekly), about 2,400 strikes and roughly three quarters of all feed messages as measured on 2026-08-31 (`tasks/feed-latency-2026-08-31.md`). Config is split across `OptionsConfig` and `RithmicOptionsConfig`.
- `OPTIONS_PROVIDER=cboe`: CBOE index chains basis-translated into futures points, `_SPX` to ES and `_NDX` to NQ, delayed, greeks provided. **This is ES and NQ**, and they aren't symmetric: `es.py` sets `rth_only=False` and `nq.py` sets `rth_only=True`, which gates `is_poll_window_open` (09:15 to 16:30 ET) and keeps NQ's options dimension dark overnight and all weekend after a restart (T20).
- `oic` is gone (D217) and fails at the enum. The iVolatility credential still needs rotating vendor-side, which is the operator's (D-E in `docs/implementation-order-2026-08-15.md`).

**Eight indicator subdirectories** under `src/booksmart/indicators/`: `absorption`, `candles` (D617), `concentration`, `delta`, `large_trades`, `liquidity`, `svi`, `volume_profile`. Don't trust a directory listing for this: an ignored `__pycache__`-only directory can outlive its source. Iceberg detection moved to `indicators/liquidity/refill.py` (D358); don't re-create an `iceberg` package. No config carries a `for_gold()` classmethod; gold values are the dataclass field defaults, pinned equal to `gc-default.yaml` by `tests/fixtures/golden_config_gc.json`. `indicators/liquidity/heatmap.py` raises without a config rather than falling back to gold.

**SVI is NOT VPIN and not "flow toxicity".** `indicators/svi/tracker.py` computes `(buy - sell) / total`, **signed**, averaged over a window; VPIN is the **unsigned** `|buy - sell| / total`. They disagree most where SVI is most confident: alternating buckets give VPIN 1.0 and SVI 0.0, which `_classify_regime` labels CHOPPY. `TELEGRAM_VPIN_THREAD_ID` is a dead backward-compatibility alias behind `TELEGRAM_SVI_THREAD_ID`, set nowhere. `docs/documentation/` describes a `VPINCalculator` that doesn't exist; by operator ruling of 2026-08-21 that tree stays as written, so don't cite it for the shipped metric and don't sweep it.

**`skills/` drives the AI prompts, forked per product.** The prompt skills are `skills/{es,gc,nq}/{market_macro,options_flow,trader_expert}.md`, resolved by `src/booksmart/ai/prompt_builder.py` from the template's `ai.skills` block. Editing `skills/gc/trader_expert.md` changes GC only. `skills/specialists/` holds shared files with `{{token}}` placeholders substituted per product; an unresolved token raises. `_load_skill` **raises** `FileNotFoundError` on a missing or empty file, so "the prompt silently degraded" isn't an available explanation.

**`docs/` is gitignored.** A file written there is invisible to git without a matching `!docs/<file>.md` line in `.gitignore`.

**What a deploy ships, and what is already live.** `scripts/` is in the image (`Dockerfile` `COPY scripts/ scripts/`), so `docker compose exec booksmart python /app/scripts/<script>.py` works. Measure which side of a rebuild you are on rather than trusting a sentence: `docker image inspect booksmart-booksmart --format '{{.Created}}'`. What a rebuild would ship is the commits since then on the paths the Dockerfile copies, and the list must be derived, never transcribed, because a pathspec that matches nothing returns a confident zero:

```powershell
$img = docker image inspect booksmart-booksmart --format '{{.Created}}'
# Derive the path list from the Dockerfile. Never transcribe it.
$paths = @(Get-Content Dockerfile |
  Where-Object { $_ -match '^(COPY|ADD) ' -and $_ -notmatch '--from=' } |
  ForEach-Object { $f = $_ -split '\s+'; $f[1..($f.Count-2)] } |
  Where-Object { $_ -notlike '--*' } |
  ForEach-Object { $_.TrimEnd('/') }) + 'Dockerfile' | Sort-Object -Unique
git log --oneline --since="$img" -- $paths
```

**That set bounds the code and nothing that is mounted.** Six paths go live without a rebuild, each on its own clock: `config/` and `skills/` at the next process start, `frontend/dist` per request, `scripts/docker_autoheal.ps1` at the next five-minute tick, `deploy/Caddyfile` at a reload or caddy recreate, and `.env.prod` at a container create. So a deploy question takes a second command: `docker inspect <c> --format '{{.Created}}|{{.State.StartedAt}}'` on every container, read against each mounted payload's mtime. A mount that a process started after is already in force. Worked example: `tasks/deploy-batch-2026-09-01.md`.

**Data lives outside the repo**, under `D:/booksmart-data`, mounted as `/app/data`: `options.db` (retired SQLite archive), `pgdata` (the Postgres/Timescale volume), and `runtime_triggers/brief_now.txt` (the manual brief trigger, polled every 2 s and deleted after firing).

**C: is a 204 GB partition and it fills** (4.0 GB free on 2026-10-04). Put anything heavy or long-lived on D:, a separate SSD: archives go under `D:\archive-c-drive\`, and the Ubuntu WSL disk is at `D:\wsl\Ubuntu-22.04`. A Docker prune returns nothing to C:, because `docker_data.vhdx` isn't sparse. What was moved, the operator steps still open, and the script that measures folder sizes are in `tasks/c-drive-space-2026-10-04.md`.

**DB schema limitation to leave alone.** `HedgingPressureModel` in `core/models.py` uses `symbol` instead of `instrument`. Known and intentionally unfixed.

**`.env.example` is not exhaustive**, so grep before adding an env var. Test a claim, not its age: a sentence can be false on the day it was written.

**The knowledge graph describes this repo, and a zero from it proves nothing.** Read `built_at_commit` in `graphify-out/graph.json` to know its revision (`python -c "import json;print(json.load(open('graphify-out/graph.json'))['built_at_commit'])"`). Which strings the graph carries is partial and not stable across rebuilds, and the identifier a defect turns on is often exactly what is missing, so on a diagnosis grep first, and use the graph for what reaches what and grep for any identifier you'll act on. The semantic layer deliberately excludes log-like documents (`work-inventory.md`, `tasks/`, lessons, registers, session logs) and the manual chapters. `graphify update .` keeps the AST layer current for free; doc re-extraction (`/graphify --update`) costs real budget, so ask first. `graphify-out/<date>/` holds a snapshot per day; the ones older than a week are moved to `D:\archive-c-drive\graphify-out\` (2026-10-04), so look there before reading a missing date as an absence. The code-only artifacts (`graph-code.json`, `code-sections.json`, `booksmart-code-architecture.html`) are rebuilt by `tasks/make-code-graph.py`, `tasks/make-code-sections.py` and `tasks/run-code-graph.cmd`, and are gitignored.

**The WebSocket server is live, and `client/` is gone.** `main.py` constructs `WebSocketServer` unconditionally and serves on `WS_PORT` (default `8765`), which compose doesn't publish to the host. The frontend is `frontend/`. `cd frontend && npm run check:no-legacy-client` fails the build on a surviving `client/` reference; don't reintroduce it. Read `frontend/DESIGN.md` before changing the UI.

---

## Commands an agent will guess wrong

```bash
# Setup
pip install -e ".[dev]"
alembic upgrade head
git config core.hooksPath scripts/hooks   # once per clone; see "No active CI" below

# Run - entry point is `python -m booksmart`, NOT `python main.py`
python -m booksmart
FEED_MODE=synthetic python -m booksmart    # full pipeline without Rithmic

# Test. PYTHONPATH=src IS MANDATORY: the editable install resolves `booksmart`
# to the SIBLING repo, so without it you test another tree.
# In PowerShell: $env:PYTHONPATH="src".
# pytest-asyncio mode is `auto`. The default run is `-m "not large"`; the large
# tests need a WebSocket port compose doesn't publish. A later -m overrides it.
PYTHONPATH=src python -m pytest tests -q
PYTHONPATH=src python -m pytest tests -q -m large   # e2e, needs the stack up

# PASS --no-cache. Without it this gate reports clean on a tree that is not:
# the cache is keyed on mtime, so an untouched file keeps its old verdict. The
# pre-commit hook lints staged files only and doesn't cover the gap.
python -m ruff check --no-cache src scripts tests

# Docker - always `docker compose exec <service>`, never `docker exec <container_name>`
docker compose up -d timescaledb nats rithmic-bridge   # dev infra only
docker compose up -d                                   # full stack
docker compose exec booksmart python /app/scripts/<script>.py
docker compose logs --tail 200 booksmart rithmic-bridge

# Rithmic bridge (.NET 8 + xUnit). NO .NET SDK ON THIS HOST, only the runtime
# ("No .NET SDKs were found" is not a PATH problem). Use the SDK image:
#   docker run --rm -v <repo>:/src -w /src/services/rithmic-bridge \
#       mcr.microsoft.com/dotnet/sdk:8.0 dotnet test
# It costs host memory like a deploy build, so check available memory and the
# commit limit first; don't start it on a starved host.
# The image build compiles the bridge and never runs its xUnit suite.
dotnet build services/rithmic-bridge
dotnet test services/rithmic-bridge

# Frontend - the directory is `frontend/`, NOT `client/`. Never a bare `npm run build`.
cd frontend && npm install && npm run dev   # Vite :5173
cd frontend && npm run check:no-legacy-client
```

Manual brief trigger (host PowerShell):

```powershell
Set-Content -Path "D:\booksmart-data\runtime_triggers\brief_now.txt" -Value "smoke $(Get-Date -Format o)" -NoNewline
```

`FEED_MODE` valid values: `synthetic | replay | nats` (the `FeedMode` enum in `src/booksmart/config.py`). There is no `rithmic` mode; Rithmic data arrives via `nats` through the bridge.

---

## Conventions

- **Telegram-first delivery.** One supergroup, `-1004419477368`, the only Telegram group.
  - **Thread ids are NOT in the environment.** They live in `config/profiles/{gc,es-draft,nq-draft}.yaml` under `delivery.threads`, on the `config/` live bind mount.
  - **`delivery.threads` is a WHITELIST.** `products/profiles.py` defines 16 delivery categories, and a category absent from a profile's map is suppressed at the bot's send choke point. Every profile whitelists `briefs`, `signals`, `news` and `monitoring`. Measured map: GC signals 14, briefs 12; ES signals 4, briefs 2; NQ signals 10, briefs 8; news 6 and monitoring 1 shared.
  - **`monitoring_critical` is the exception and must stay one**: it routes CRITICALs to topic 24088 and FALLS BACK to the monitoring topic when unset, rather than suppressing.
  - **Adding a category is a deploy-ordering hazard**: `_parse_delivery` raises on an unknown category, so a profile naming one the deployed image doesn't know crash-loops all three products on their next process start.
  - The other categories (including `signals_staging`) and the inbound-input handlers in `telegram/bot.py` are residue of an older topology with no topic behind them. Pre-existing dead code: mention it, don't delete it.
- **No emoji in code files** (2026-08-16): not in a comment, docstring, log message, `print`, test name, or commit message. Docs and `tasks/` keep theirs. **The exception is Telegram output**: the glyphs in `src/booksmart/telegram/formatters.py` are the message the trader reads, and `tests/test_telegram_formatters.py` asserts on them. An emoji that renders to a user is product output.
- **A comment carries the non-obvious why, not the record of how the code came to be** (D429, 2026-08-26).
  1. Default to no comment. Prefer a better name, a named constant, an extracted function. A comment that restates the code is deleted.
  2. Comment the why that isn't derivable locally, in one or two lines: a constraint not visible here, an ordering that looks wrong and isn't, a workaround for someone else's bug.
  3. A calibrated number gets one line and a pointer: `# 180s: 2.15x the worst self-recovering spike (D351).`
  4. **The record goes to the record** (`docs/work-inventory.md` for a `Dnnn`, `docs/market-dynamics-ledger.md` for a market fact, `tasks/lessons.md` for how to work), and the comment cites the identifier. **If the record doesn't exist yet, write it in the same commit**; deleting the knowledge is the opposite failure.
  5. A docstring is a one-line summary, then `Args` / `Returns` / `Raises` only where not obvious from the signature. No history, no review log.
  6. In tests the NAME carries the intent.
  7. **Budgets**: a comment block caps at 3 consecutive lines, a docstring at 15, and past 10 comment lines added net, a diff's comment share caps at 50% of the added side. Over any of the three, the site carries `# budget: <one-line reason>`. Only a line of code ends a block; blank lines don't.

  Not governed: `# type: ignore`, `# noqa`, pragmas, licence headers, and everything under `docs/` and `tasks/`. **The gate is `scripts/comment_budget.py`, run by `scripts/hooks/pre-commit`, scoring ADDED lines only.** Thresholds and measurements: `tasks/comment-budget-2026-08-26.md`.
- **`structlog` JSON logging** when `LOG_FORMAT=json`. Use stable event keys (`logger.info("bridge.heartbeat", rtt_ms=...)`), not f-string concatenation.
- **`asyncio_mode = "auto"`**: async test functions don't need `@pytest.mark.asyncio`.
- **No active CI.** Lint and test locally before committing. `scripts/hooks/pre-commit` (installed with `git config core.hooksPath scripts/hooks`) refuses a commit whose STAGED Python fails ruff, and runs the contract, comment-budget and test-hygiene gates; it is staged-scoped because two sessions share this tree. **The tests are still yours to run**: the hook doesn't run pytest, and `--no-verify` is not an answer to a hook that fires.
- **Commit messages are written, not pasted**: Chris Beams' seven rules (<https://cbea.ms/git-commit/>). `scripts/hooks/commit-msg` gates the mechanical half: subject at 72, summary after the prefix at 50, blank line before the body, no trailing period, body wrapped at 72, no em dash or prose double hyphen, no AI attribution footer. **This repo keeps its conventional-commit prefix** (`docs(t1):`, `fix(chart):`) with a lowercase summary; the prefix `type` isn't whitelisted. A comma or an `and` in a subject usually means two commits.
- **`Dnnn` numbers are allocated in `docs/work-inventory.md` and nowhere else** (D241). Grep that file for the highest `**Dnnn**`, take the next immediately before the `Edit`, and commit the append path-scoped straight away; two sessions append to the same table. A sprint or plan document carries its own local identifiers (`VD1`, `U1`, `D-U1`) or cites the number; `Snn` belongs to `docs/bug-register-2026-07-24.md`. `docs/tape-svi-sprint-2026-08-06.md` is closed to new numbers, and D195 to D218 have rows only there, so a citation to one of those resolves in that file (D431). One exception: D217 as cited for the OIC removal has no row in either file, and the sprint file's D217 is an unrelated decision; the OIC record is the work-inventory text tagged `2026-08-13, D217`. Duplicate numbers stay, since renumbering a shipped decision breaks every reference.
- **Async-first.** Wrap sync I/O with `asyncio.to_thread()`. Never block the event loop.
- **No second Rithmic path.** All live Rithmic discovery and subscription goes through `rithmic.command` to the C# bridge.

---

## Test layout quirks

- **Every test carries a SIZE and the timeout that goes with it**, applied by a collection hook in `tests/conftest.py` (D497). Size says what a test may **touch**: **small** is one process, memory and the source tree, with no socket, subprocess, sleep, database or wall clock; **medium** is localhost; **large** needs a running stack. Budgets are 30 s, 300 s, and 900 s.
  - That definition of small is a rule for tests written on or after 2026-09-02, not a description of the existing suite, which has dozens of real sleeps in small tests. Don't reason from "this test is small" to "this test opens no socket".
  - The directory sets the default and unmarked means small: `tests/integration` is medium, `tests/e2e` is large. An explicit `@pytest.mark.{small,medium,large}` beats the directory, and two sizes raise. `--strict-markers` is on, so a typo in a size is a collection error.
  - A hand-written `@pytest.mark.timeout` survives the hook only at CLASS level or above.
- **`scripts/test_hygiene.py` refuses added test lines that sleep or assert on private state**, from the pre-commit hook, over ADDED lines under `tests/` only: a nonzero literal `sleep()` (a zero-argument scheduler yield passes), and an `assert` reading another object's `_private` attribute. Exempt: `self` and `cls`, namedtuple's `_asdict`/`_replace`/`_fields`/`_make`/`_field_defaults`, dunders, the assert message, and a computed duration. Where the exception is real, write `# hygiene: <reason>` on the line or above the statement.
- **`tests/conftest.py` provides three fixtures**: `_isolate_environ` (**autouse**: it restores `os.environ` around every test, so an env var you set doesn't survive into the next test), `bd_session` (the whole `booksmart_data` store on in-memory SQLite), and `event_bus`. `tests/integration/conftest.py` carries five more.
- `tests/integration/` may require a running NATS; read the test header before assuming pure-unit.
- `tests/fixtures/gc_options_chain.json` is the canonical GC options chain fixture. There are no non-GC equivalents yet.
- `tests/e2e/` runs against the full stack via `scripts/e2e_*` helpers; expect it to skip locally.

---

## STOP conditions

Pause and ask if any of these fire:

- A Rithmic protobuf shape has changed and the bridge is misaligned with it. The shapes live in
  `services/rithmic-bridge/src/Proto/` and are dispatched by
  `services/rithmic-bridge/src/Rithmic/MessageRouter.cs`. Python parses no Rithmic protobuf.
- A test was already failing before your changes started.
- You are about to delete substantial implemented logic that was not yours.
- You are about to add a Rithmic connection path in Python (always use the bridge).
- You are about to modify the `BaseFeed` or `BaseOptionsFeed` interfaces (cross-cutting, so discuss first).
- You are about to write `.env` from code (instead emit an `--output` snippet for the operator).
