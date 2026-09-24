# BookSmart - AGENTS.md

Trading-intelligence platform for gold futures (GC on COMEX). Telegram-first delivery via an async Python pipeline. The default runtime (`python -m booksmart`) **does** start the WebSocket server; the React + Vite dashboard in `frontend/` runs from its own dev server and is not started for you. Production-grade.

---

## Agent operating rules (project-wide)

These apply to every session, not just one. They override any default that conflicts.

- **Autonomous bug fixes are ON. Operator ruling 2026-08-15, and it reverses what this bullet said.** It read *"No autonomous bug fixes - surface it and let the operator decide"* from the day the file was written, and that is what kept producing work delivered verified-but-unapplied. It now reads: **a bug you find while doing a task belongs to that task, so fix it, and go with your own recommendation.** No surfacing turn, no waiting for a decision that was already yours to make. What did **not** change is the standard the fix is held to, and that standard is the whole of the lift, so this list is binding rather than advisory:
  1. **Root cause, not symptom.** `diagnose` binds. Its Phase 1 is the gate: one command you have already run, its output pasted, before any theory is formed.
  2. **Red before green.** The failing test is committed on its own, first, so the red state is in git history. Then `pin-the-defect`: mutate the fix afterwards and confirm the new test is what fails.
  3. **Minimal blast radius.** Only the lines the fix needs. Orphans your change created are yours to remove; adjacent code is not.
  4. **Verified.** `python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests`, output shown. The `--no-cache` is load-bearing; the Commands section says why.
  5. **Recorded.** A `Dnnn` row in `docs/work-inventory.md` for the call you took on the operator's behalf, carrying the ruled-out causes as well as the found one.
  6. **The STOP conditions below still outrank this**, and so does the standing flag on anything that makes the system more active. A bug whose fix would delete substantial logic that is not yours, touch `BaseFeed`/`BaseOptionsFeed`, add a Rithmic path in Python, or write `.env` is still handed over - *finished but unapplied*, per bin 2 of the bullet below.
  7. **Live bind mounts still get the ordering check.** `config/` and `skills/` are inside the running containers the instant an `Edit` returns, so an autonomous fix there is a deploy. Measure from inside the container first.

  **The line that decides what is yours:** a **coding** decision pertains to the task and is yours to take. A decision that produces **text a human reads as the product** - doctrine, manual prose, chapter wording, a UI design - comes back to the operator.
- **Plan first.** Enter plan mode for any non-trivial task (3+ steps or architectural decisions). Write a spec to `tasks/todo.md` before implementation. If something goes sideways mid-task, STOP and re-plan. Do not push through. ⚠️ **A plan carries a `## Premises` table, operator instruction 2026-09-06.** Every load-bearing factual claim gets a row: the claim, its label (**measured** / **mechanism** / **observed**), the command or `file:line` that established it, and the date it was run. A claim that cannot be evidenced moves to OPEN as a blocker rather than being softened into prose, and evidence is never a citation to another document, because a diagnosis written in a register is a hypothesis somebody recorded. Both plan reviewers audit the table, and a load-bearing claim absent from it is a **blocker**. Shape in `.claude/agents/opus-planner.md`. **Why a table rather than another rule:** four separate rules already said "check before you assert" and the failure recurred anyway, so what was added is a hole a second reader can see. That second reader is what has actually caught this class here every time; more care from the first one never has. ⚠️ **One row, one claim, one label, added 2026-09-06 after the table passed a claim it should have caught.** An inference drawn from a measurement is a SEPARATE claim and cannot inherit that measurement's label. The row that got through was `| minute_bars has no source='live' row after 2026-08-19 | confirmed, and it is an incident | §4 |`: the claim column held an observation, the verdict column held that observation **plus** an untested conclusion, and the evidence column pointed at prose rather than a command. Two claims in one row means the label covers the weaker one, and here the observation was true while the conclusion was false. Split them, and note that the inference's label is almost never **measured**, because what was measured is the observation. ⚠️ **A reason for NOT doing work is a load-bearing claim too, operator instruction 2026-09-06.** *We will not need it*, *that case cannot happen* and *it costs about two of these* carry a decision as hard as any claim supporting work, and they evade the table by construction rather than by oversight, because an unbuilt thing leaves a reviewer nothing to read. **D480 is the worked example**: a plan rejected a batch pre-pass as YAGNI on the assertion that a monotone 3,000-tick trend costs about two rebuilds, the Codex council leg measured **five** on the live engine path, and the pre-pass shipped as C1c. Same labels, same evidence bar, same OPEN-as-a-blocker fallback, and an estimate nobody ran is not **measured**.
- **A written plan ENDS the work. Implementation starts only on an explicit go. Operator ruling 2026-09-22, standing and project-wide.** *"you do not continue to implementation after planning unless I explicitly say so."* The default after a plan is to stop and state what the next step would be. No worktree, no brief, no dispatch, no implementer, and no plan reviewer, because a review is work after the plan. **The test is not whether the operator forbade it; it is whether they asked for it in words.** An approved plan is not a start signal. An order of work is not a start signal. A recommendation the operator took is not a start signal either, and D298 cuts the same way: ratifying my ordering leaves the decision to begin mine, which is exactly the decision that was not mine to take. ⚠️ **This was already written down when it was broken, which is why it is a default rather than a better-worded rule.** `tasks/operator-rulings.md` ruling 3 of 2026-09-22 read *"The work stops when the plan is written"*, I recorded it that same day, and I then overrode it inside the same session by reading *"ok continue with the recommended order"* as authorising code, on the reasoning that the first item's measurement needs a script to take it. A plan being blocked without code is not a go. 🔑 **And the cost that day was bounded by luck, not by this rule: a worktree was cut, a contract frozen and two implementer legs dispatched, and nothing reached `main` only because both legs exited 1.** A `## CONTRACT` frozen under this mistake stays frozen, since `scripts/contract_freeze.py` refuses edits to the block and the hold belongs in STATUS below it. 🔀 **Narrowed by operator ruling 2026-09-23: the hold covers code that goes INTO the product, not code that measures it.** *"no code for testing and investigations is permitted not for implementation of code into our main projects"*, which I read as *"No: code for testing and investigations is permitted, just not for implementation."* So a read-only measurement script under `scripts/`, its tests, and a prefactor of an existing investigation script run once their plan is written, with no separate go. Anything under `src/`, `config/`, `skills/`, `frontend/`, `services/`, `alembic/`, the compose files or `deploy/`, and any script that writes to the database, the bridge or a running container, still waits for a go in words. Judge a borderline case by what the code does to the running system, not by its directory. The reading and the one I rejected are in `tasks/operator-rulings.md` under 2026-09-23.
- **Verify before done.** Never mark a task complete without proving it works. Run `python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests`. Show the output. Ask: "Would a staff engineer approve this?" ⚠️ **`--no-cache` is not tidiness and dropping it silently voids this gate**, measured 2026-08-25; see the Commands section.
- **Finish it, don't hand it back.** A task is not done while it carries residue: a trailing "one other thing", an open item, or work re-labelled out of scope once it got expensive. Before reporting done, sort everything you are about to write into three bins. **(1) You could have done it** (in scope, nothing forbids it, you just didn't): go and do it; it never reaches the message, and this bin is empty by construction. **(2) A rule here forbids acting alone** (a STOP condition, a blocked probe, an `.env` write, a decision whose product is prose a human reads): it survives, in the body of the report, as the second half of the deliverable and *finished but unapplied* - root cause, the exact change, the test that pins it - so the operator's decision is one word rather than a new sprint. **A bug is no longer in this bin** unless one of those rules catches it; the bullet above sends it to bin 1. **(3) Outside the request**: one line only if it changes what the operator does next, otherwise `docs/work-inventory.md`. State the completion criteria and the verification command *before* starting, so the close is a binary check against a committed list; a narrative close always grows a tail.

  **Sharpened by operator ruling 2026-08-15, and the sharpening is the sentence to remember: "I verified this and did nothing about it" is not a completed task, it is an incomplete task presented as complete.** The three phrasings the operator named as forbidden in a close - *I verified this but did nothing about it*, *I confirmed this and did nothing about it*, *I found something related to this task and verified it but did nothing about it* - all describe bin 1 work that was renamed into a report line. Note what they have in common: each one proves the work was **already done**. Verification is the expensive half; you paid it and then withheld the cheap half. If you got far enough to verify a thing, you were far enough to fix it, so fix it.
- **A plan's `## CONTRACT` block freezes, and review stops at two rounds. Operator ruling 2026-09-12, on a recommendation of mine the operator took (D564).** A plan opens with a `## CONTRACT` block written before implementation: the numbered deliverables, the checks that decide done, and the anti-goals. It freezes when it carries `**FROZEN:** YYYY-MM-DD` with a real date. From then on `scripts/contract_freeze.py`, run by `scripts/hooks/pre-commit`, refuses a commit that changes the block's words or removes it, so what is learned later goes below the block or into `docs/work-inventory.md` and cannot change what done means. The gate does not score a plan file that is deleted or re-created, and git runs no pre-commit hook when it commits a merge on its own or a cherry-pick, rebase or revert, so none of those is refused. **The only way to change a frozen block is a ruling:** the same commit adds `**AMENDED:** Dnnn <reason>` inside the block. The gate checks that the line is new and never looks the number up, so like `# budget:` the exception is visible rather than verified. **Review stops at two rounds.** From round three a non-blocking finding becomes a `docs/work-inventory.md` row with a trigger; a blocker still blocks. **This bounds the autonomous-fix bullet above rather than reversing it:** a bug inside the contract, including anything its checks need, is fixed in the task, and a finding outside it is a row with a trigger. Forward-only: no existing plan gets a block, and nothing already written is a work list. **Why:** a plan here was spec, progress log, findings register and correction record at once, three of those append-only by rule, with nothing bounding the deliverables; a task file that closed took a median of 3 commits while the open tail reached 62 to 180. Whether this worked is DE-63.
- **Multi-step work carries a progress log, written as it goes.** Operator ruling 2026-08-15. Any task past a couple of steps gets a `STATUS` block at the top of its spec file under `tasks/` (`tasks/todo.md` by default, which "Plan first" above already requires), and that block is updated **after every step that changes state on disk**, not at the end. Six fields, and the third and fourth are the load-bearing ones: `STATUS`, `LAST UPDATED`, `DONE` (what is committed, each line carrying its sha), `NEXT` (the single next command or edit, written so a cold reader can run it), `DECIDED` (calls already taken, so a resume does not re-litigate them), `OPEN` (what is genuinely unresolved). Commit the block path-scoped together with the step it describes; a progress log that is accurate only in the working tree dies with the same interruption it exists to survive. The precedent is `.claude/agents/opus-planner.md`'s STATUS block, ruled 2026-08-14 one level down for exactly this reason. The failure it closes: a compaction, a crash or a wedge destroys the context, and the resume then re-derives decisions that were already made, or repeats a step that is already committed. ⚠️ **Sharpened by operator ruling 2026-08-15, second message: the log tracks the WORKFLOW, not only the working tree, so DISPATCHING A SUBAGENT IS A STEP THAT CHANGES STATE AND GETS LOGGED THE SAME TURN.** The six fields as first written all describe things on disk, which quietly excluded the one kind of state a resume can never reconstruct: an agent that is *running*. A committed edit survives any interruption by definition, because it is in git; a gate dispatched into a background context survives nothing, and the cold reader cannot even tell whether it was launched. So `NEXT` records the dispatch itself, and it records four things a resume needs and cannot re-derive: **the report path**, **the commit the agent is reviewing** (its findings cite line numbers against that revision, not against the file as later edited, so a citation is resolved with `git show <sha>:<path>` and not by opening the working copy), **the scope it was given**, and **the one command that reveals whether it got far enough to leave anything behind**, which is an `ls` of the report path. This is the same failure as the gate-report rule three bullets up, one level earlier: that rule saves a report once it exists, and this one records that a report was *asked for* so its absence is legible as a loss rather than as nothing.
- **Minimal blast radius.** Each change touches only what's necessary. Find root causes. Senior-developer standards. Simplicity and the stopgap rule now live in **Design principles** below, stated precisely.
- **Subagents for breadth.** Offload research, exploration, and parallel analysis to subagents to keep the main context clean.
- **Implementation runs on DeepSeek V4.1 Flash through opencode's Go subscription, and reviews run on Opus 5.5 at `high`. Operator ruling 2026-09-23, for every project, corrected the same day.** Their words: *"I want to make this change: use deepseek 4.1 flash from opencode go for implementation and use fable 5.5 high for the reviews with deepseek for the review fixes"*, then *"this are the new settings for all the projects"*, then *"sorry i meant opus 5.5 not fable"*. Code written from a plan, and the fixes that come back from a review, go to `opencode run --dir <worktree> -m opencode-go/deepseek-v4.1-flash --variant max "<one-line prompt pointing at the brief file>"`, run from the task's own worktree. `max` is the ceiling and is real on this model: `opencode models opencode-go --verbose` lists its variants as `low|high|max`, measured 2026-09-23 on opencode 1.18.32, whereas Muse's catalog had no `max` and ignored it silently. The words name no effort, so `max` is my call. Reviews go to `opus-code-reviewer` for a commit range and to `opus-plan-reviewer` for a plan, both on `claude-opus-5-5` at `effort: high`, the final gate included. The Fable reading was live for part of one day and ran no review to completion; `fable-code-reviewer` and `fable-plan-reviewer` are back to being council legs, and the 2026-09-08 rule to ask before any Fable leg applies to them again. The older Opus 5 reviewers, `opus-phase-reviewer` and `opus-reviewer`, stay defined for an ask by name and are not routed to. **`~/.claude/CLAUDE.md` §5 carries the same routing, so change the two together.** 🔀 **When a review runs, ruled 2026-09-23: reserve it for impactful work at critical points.** Their words: *"I want you to reserve reviews for impactful work at critical points in the sprints(we can batch phases together here). if its not a sprint running and it was a quick implementation check first if a review is needed and if it is you must limit it to only the affected parts of the project."* Inside a sprint, a critical point is a merge of product code into `main`, the step before a deploy, or the sprint's close, and one review may cover several phases. Outside a sprint, a quick implementation gets a need check first, recorded as one line with its reason in the plan's DECIDED. A review is needed when the change reaches the running system, carries correctness a test cannot easily show, or would be expensive to undo; read-only investigation code with its guards mutation-pinned does not need one. When one is needed, its scope is the affected files and their direct callers and callees, never the whole project. This replaces reviewing at every work-package close. The plan still carries every decision taken, the exact text to find and its replacement, the red test and the assertion that must fail, each step's verification command, and the anti-goals. Review findings are batched into one fix brief and never handed over raw.
  ⛔ **The Go quota is shared by every `opencode-go` model, and a refused leg HANGS rather than failing.** Measured 2026-09-23: a one-word probe produced no output for over three minutes while `~/.local/share/opencode/log/opencode.log` recorded `AI_APICallError: Go usage limit exceeded` for `deepseek-v4.1-flash` at 05:15:14Z, and the refusal is written nowhere else. Go's limits are in dollars, not tokens: a 5-hour window at 20% of the monthly limit, a weekly one at 50%, and the monthly one, per opencode.ai/docs/go read 2026-09-23. So check that log before reading a silent leg as slow. **No fallback route is ruled.** The GLM and Muse fallbacks retired with the route below. While Go refuses there is no route: an implementation leg waits for the quota or goes back to the operator.
  ⚠️ **A brief past a couple of lines goes in as a FILE, never as the prompt argument.** Measured 2026-09-22 on cline 3.0.64, and the cause is PowerShell rather than the CLI, so it carries over: a multi-line brief passed as `$brief` is split across arguments with its inner quotes stripped, so `$env:PYTHONPATH="src"` arrives as `$env:PYTHONPATH=src` and every quoted `git commit -m` comes apart. Write the brief, copy it into the worktree as an untracked file, and make the prompt one line pointing at it. A leg reads a long brief by line range, so keep the load-bearing text (the exact before and after, and the verification commands) out of one long unbroken block. Data terms, read 2026-09-23 on opencode.ai/docs/go: DeepSeek models on Go carry zero-day retention under an agreement "renewed monthly" and "valid through September 30, 2026", and prompts are not used for training.
  ⚠️ **The leg's shell caps a command at 120,000 ms** (measured on opencode 2026-09-10). The full `PYTHONPATH=src python -m pytest tests -q`, `npx tsc -b`, a whole-suite `npx vitest run`, any docker build, and every deploy belong to the session that dispatched the leg. Give the implementer file-scoped commands and hand it the baseline counts rather than having it measure them.
  ⚠️ **The superseded routes, kept visible because a stale routing sentence has cost this repo time before.** From 2026-09-12 to 2026-09-23 implementation ran on GLM 5.3 Flash through Cline (`cline -c <worktree> -m z-ai/glm-5.3-flash --thinking xhigh --auto-approve true`), with Muse Spark 1.3 through opencode taking any leg that GLM's daily limit refused (rulings of 2026-09-14). Two Cline facts still bite anyone who runs it: it saves the last `-m` as the default for every session, and it kills any command at 30,000 ms. Before that, implementation ran on `opencode/muse-spark-1.3-contributor-free` alone, under the rulings of 2026-09-08 and 2026-09-10; the two 2026-09-08 entries in `tasks/operator-rulings.md` hold the brief shape for a weaker implementer.
- **A gate or review report is written to a tracked file before the next action.** Operator ruling 2026-08-14. The reviewer agents here (`opus-planner`, `opus-reviewer`, `opus-phase-reviewer`) are defined to *return findings, not edits*, so their report lands in a context window and nowhere else, and a compaction destroys it silently. Measured that day: two full gates on `docs/heatmap-poc-plan.md`, one of them a **REJECT** with five blockers, had been read and acted on in conversation and existed on no disk anywhere; recovering them meant parsing the session `.jsonl`. So when a subagent returns a gate, review, council or audit, write it out **before** you answer the operator, or plan the next step, or start the fix it recommends. `docs/<subject>-<gate>.md` plus the `!docs/…` line that un-ignores it, because `docs/*` is ignored. Two things that are not the rule: a summary is not the artifact, and neither is a grep over it (I reported "20 findings" from a compacted summary, then "corrected" it to 12 off a pattern that matched only the blocker headings and silently dropped a major and all seven minors; the document says 20 and the first number was right), and a numbered task like "rev 3 unwritten" is not an alert. **The escalation that was missing is the second one: an artifact that exists only in context is an incident to raise, not a schedule item to carry.** Say so in the turn you notice it.
- **An operator ruling is written to a tracked file in the turn it is given.** Operator ruling 2026-08-14, and it is the bullet above extended to its missing half. Every other durability rule in this file covers something an *agent* produced - a gate report, a correction in `tasks/lessons.md`, a measurement in the ledger, a `Dnnn` decision - and not one covered what the **operator** said. That is the worst gap to have, because everything else here can be re-derived by reading the repo and a ruling cannot: nothing in the code explains why the dwell is 100 ms rather than 750 ms except the sentence that ruled it. Measured that day, two losses in one session with **two different shapes**. *Never written:* the 100 ms dwell was item 3 of a five-part message, acknowledged in a reply, written to no file, and survived only because an unrelated grep tripped over its absence hours later. *Written but orphaned:* the volume-profile direction is correct in `docs/vp-dp-sprint-plan.md:253`, but `docs/heatmap-poc-plan.md` referenced that plan nowhere in either direction, while both own the same 105 px of chart gutter. So the register at `tasks/operator-rulings.md` records the **destination** and not merely the ruling, an empty destination is the alarm, and the substance still goes in the document that owns the surface - the register is an index, not a home. **The tell, and it is counterintuitive:** both losses were short items inside long messages, because a long answer leaves an artifact behind and a one-word answer leaves nothing. The shorter your reply to an item, the more likely it needs a file. "ok", "noted", "yes", "we'll take 100" are the dangerous ones.
- **The subagent definitions live IN this repo, at `.claude/agents/*.md`, and they are tracked.** Operator ruling 2026-08-14. All nine (`opus-planner`, `opus-reviewer`, `opus-phase-reviewer` and the six `manual-*`) used to exist only in `~/.claude/agents/`, outside the repo, so every change to one was unversioned and invisible to review; the change that made the planner survive a compaction was itself sitting in an untracked file. **Project scope beats user scope and there is no merge**, so the copy here is the one the project loads and a home copy of the same name is inert. Two things that will bite: `.gitignore` needs the exclude-contents-then-negate shape (`.claude/*`, `!.claude/agents/`, `.claude/agents/*`, `!.claude/agents/*.md`), because a bare `.claude/` excludes the *directory* and git never descends into an excluded directory, so a later negation re-includes nothing and the files simply never appear; and the file watcher only scans directories that existed when the session started, so **the first session after this lands does not see `.claude/agents/` at all** and needs one restart. Edit the tracked copy, not the home one.
- **Read files with `Read`, search with `Grep`; never `cat`/`head`/`tail`/`sed -n` them into view.** Operator ruling 2026-08-13, and it is stated here as well as in the global instructions because subagents load this file and do not load memory. It is a correctness rule, not a style one. ⚠️ **RE-MEASURED 2026-08-26, and both halves of what this bullet used to claim have moved in the strict direction, so do not quote the old numbers at anyone.** It said an `Edit` after a `Read` merely *warns* on drift, and that an `Edit` with no prior `Read` gets "no warning and no gate". Both are now **hard refusals**: a file drifted between `Read` and `Edit` answers "File has been modified since read, either by the user or by a linter. Read it again before attempting to write it", and a file never read answers "File has not been read yet. Read it first before writing to it". **The conclusion is unchanged and the reason has shifted to a better one: `sed -i` is outside both refusals by construction, because it is not the `Edit` tool.** Two sessions share this working tree, so shell editing is the one write path with nothing at all in front of it. Three further `sed -i` behaviours, measured the same day: it rewrote the line endings of an entire CRLF file for a one-line substitution (`b'alpha\r\nbeta\r\ngamma\r\n'` came back `b'alpha\nBETA\ngamma\n'`), it **exits 0 when it matched nothing**, and it is unanchored, so `s/o/0/` on `one\ntwo` silently changed both lines. Second reason, Windows-specific, and stated more precisely than it used to be: a bare `cat` of a file carrying box-drawing characters renders fine, so `cat` is not the failure - what breaks is **cp1252 on any Python or PowerShell step in the pipe**, which is why a Python read of `docs/work-inventory.md` dies on `'charmap' codec can't decode byte 0x9d`. The shell keeps everything else: tests, `git`, `ruff`, `docker`, and any output that is a computation rather than a file. ⚠️ **`Read` on a huge file is bounded by TOKENS per call, not by whole-file-versus-partial, so "this file is too big to Read" is almost always wrong.** Measured 2026-08-14 on `docs/work-inventory.md`: `offset=200 limit=2` returns fine, `offset=200 limit=25` is refused at **29,535 tokens against a 25,000 limit**. The file's size never enters into it. Decision-log rows there average about **1,180 tokens**, so **10 to 15 rows per call** is the working batch and a single row can be much larger (D232 alone is 23,565 characters). This cost a session real accuracy: the belief that `offset`/`limit` "does not help at all" was passed into three subagent prompts, which pushed all three onto `Grep` for a file they needed to read, and one agent's truncated grep hid a product inversion in T5's row until the correction let it read the row whole. **Bisect the limit before concluding a file cannot be read.**
- **A recommendation is gated before it is offered, and it stays MINE after the operator takes it. Operator ruling 2026-08-20.** Two halves of one failure, and they hold each other up.

  **The diligence half.** Before handing over an order, or a set of options for what to do next, verify the property the recommendation turns on, and verify it for every item rather than for the first one. For an ORDER that property is what each item takes effect on and what gates it: a compose value takes effect on a container recreate, a live bind mount under `config/` or `skills/` takes effect the instant the `Edit` returns but is read once and cached, an `.env.prod` key needs a targeted `sed -i` or the operator. For OPTIONS it is that each one is actually available, and that they differ in the way the presentation claims they do. An order whose items cannot run in the order given is not a recommendation; it is a work list that whoever tries it has to re-derive. Measured 2026-08-20: I handed over four items as an order, the operator took it, and three of the four could not precede the first because of what they take effect on. None of that needed the tape live or a test run to notice. It needed the four items read against their own effect-timing before the message was sent, which costs one pass and was not done.

  **The attribution half, and this is the one the operator actually corrected.** A recommendation the operator ratifies is still MINE. Record it as *operator went with a decision I recommended*, never as *the operator decided*, and never describe it back to them as *your* choice. The tell is that attribution flips on contact with failure: while the order still looked right it was "the recommended order", and the moment working it proved it wrong I wrote "**your** recommended order was wrong". That sentence moved authorship of a mistake onto the person who had only agreed to it. Ratifying is not authoring, and it is not review either: the operator agreeing to an order is not a second pair of eyes that checked it, because they are agreeing to the reasoning I claimed to have already done. This binds the decision-log row, the task and plan files, and the reply.

  **Why both halves are one rule.** Correct attribution is what makes the diligence bar enforceable. If a ratified recommendation becomes the operator's decision, a bad recommendation costs its author nothing and nothing pushes back on skipping the check. Recorded as **D298**.
- **An absence is not a finding, and an incident claim carries the query that would refute it.
  Operator instruction 2026-09-06**, after I made the same error twice inside one diagnosis and
  reported the first of them as an incident. Both were correct SQL over a live table and both
  conclusions were false: *live bar persistence stopped 17 days ago*, where a heal had rewritten the
  `source` label of bars the live path had already delivered, and *zero bars in the last six hours*,
  where it was Sunday. 🔑 **In both, the healthy case produces EXACTLY the observation that was read
  as a fault.** That is what makes an absence unreadable on its own, and it is why this is not
  covered by "no claim without a command" - there was a command, it ran, and its output was true.

  ⚠️ **This repo already had the rule and had it scoped to one instrument, which is the whole
  lesson.** `CLAUDE.md` says *"a zero from the graph is never evidence of absence"*, and it is
  correct and it is about graphify. I was reading SQL, so nothing carried it across. **Read it as
  instrument-independent: a zero from anything is never evidence of absence.**

  Two things follow, and the second is nearly free.
  1. **Before reporting an absence as a fault, state what the healthy case returns for that same
     query.** For tape presence that is now one command rather than a judgement:
     `PYTHONPATH=src python scripts/tape_coverage.py --days 7` prints the minutes the exchange
     calendar says should be there beside the rows that are, and it reads the schedule off
     `products.MarketHoursSpec` rather than carrying a second copy. Measured coverage runs 99.9% to
     100.1% on a trading day, so a real gap is not confusable with a scheduled closure. Its second
     column counts rows written within three minutes of the minute they cover, which is a property
     of the row's TIMING and not of its `source` label; that column is what refuted the outage.
     ⚠️ **Tomorrow, 2026-09-07, is Labor Day and the tape will be near-empty by design.**
  2. **An incident claim carries its own refuting query and that query's result, in the same
     message.** Falsifiability as a formatting requirement, because the chat window is the one place
     in this workflow with no second reader, and a hole a second reader can see is the only thing
     that has ever caught this class here. Both errors die instantly under it: *were any post-08-19
     history rows written in real time?* and *was the market open in those six hours?*
- **Self-improvement log.** After any correction from the operator, record the pattern as a concrete rule in `tasks/lessons.md`. Review `tasks/lessons.md` at session start.
- **Market dynamics ledger.** Operator instruction 2026-08-13. When a session learns something about how the market behaves - a measured distribution, a mechanism the tape has, a doctrine ruling about what an event means - record it in `docs/market-dynamics-ledger.md` before the context closes. It is a source for the trader and risk manuals, not a chapter, so entries are raw and carry the four evidence labels the manuals use. This is separate from `tasks/lessons.md`, which is about how to work; this is about the market. Both fire on the same session and neither substitutes for the other. The trap it exists to close: the commit records what changed in the code and nothing records what was learned about the market, so the measurement dies with the window.
- **Edge measurements carry a timing component. Operator ruling 2026-09-24.** *"when you measure edges add a timing component, im sure there are times where wins are clustered and where losses are clustered."* An edge investigation planned on or after 2026-09-24 reports its result by time as well as pooled, on two axes: when in the trading day the trade was taken, at two levels (the general buckets, meaning overnight, cash open, midday, close and day of week, and then 30-minute slots on the exchange clock in `MarketHoursSpec.tz`, never UTC, so the daylight time change doesn't shift them), and how wins and losses run across sessions, so a regime that pays for a week and then stops shows as a run instead of averaging away. **Three guards, because a random win and loss sequence clusters too**, and round two already showed selection on noise here (15 discovery passes, 0 in the holdout, `tasks/state-expectancy-results.md`): the buckets are named in the plan before any number exists, with the cash session read from `MarketHoursSpec.cash_session`; every bucket counts in the comparisons the chance expectation and the edge bar are computed from; and a timing cell that passes is a candidate needing its own holdout. **The 46 slots of a Globex day are tested as one question first**, by permuting outcomes across slots within each session date, and a single slot is read only if that passes; the plan names a minimum rows per slot, below which a slot is reported and not tested. Samples are thin at that grain: the 237 signals of 2026-09-01 to 2026-09-23 are about 5 per slot. Standard errors stay clustered by session date. A frozen confirmation round is not re-sliced, because slicing a confirmation afterwards is the post-hoc selection it exists to rule out; a timing candidate goes to the next discovery round. For flag tasks, timing is an integration parameter and never a verdict on the concept. Full entry and readings: `tasks/operator-rulings.md`, 2026-09-24.
- **Respect the STOP conditions** below - they take precedence over autonomous progress.

### Skills that bind

Three procedures are written down as skills rather than left as habits, because each exists to stop a
mistake this project has actually made more than once. They live in `~/.claude/skills/` and apply to
every project - the procedure is not BookSmart-specific. The facts each one needs *here* are below it.

- **`diagnose`** - binds the moment something is reported broken, dark, stuck, slow, or wrong,
  *before* any theory is formed. ⚠️ **Phase 0, added 2026-09-06, runs before everything else: one
  grep over `tasks/` and `docs/` for the symptom's OWN identifier** - the column name, the error
  string, the metric key. Grep the symptom, not your theory, since a theory's vocabulary returns
  your own reasoning. A prior claim marked *predicted* or *expected* is a competing hypothesis with
  a head start, so it goes into the Phase 3 ranking rather than being adopted or waved off. Then
  Phase 1 is the gate: name one command you have already run and
  paste its output. No probe, no hypothesis. Then 3 to 5 ranked falsifiable hypotheses before testing
  any, and **run the control** - does the healthy product also have the cause you are alleging?
  **The worked example is this repo's own.** On 2026-09-05 a review attributed 8 rows of null
  `atr_points` to feed lag, while `tasks/step2-d377-d378-2026-08-24.md:376-382` already held an
  unchecked prediction of a structural nightly cause for that same column. Measured 2026-09-06: the
  population is 1,203 nulls of 3,659, in two groups, the larger being exactly what that file
  predicted. One grep would have found it, and 64 of the window's 151 emitted signals turn on it.
  ⚠️ **The trigger includes a symptom YOU discover, added 2026-09-06 because that is exactly how it
  was missed.** Every trigger in the skill's own `description` is reactive - *the user reports
  something failing*, *asks why a number looks off*, *says diagnose*. Both of that day's false
  alarms were found by me while running verification queries during an adjudication, so nothing
  description-matched and the skill never loaded. **Phase 0 matters MORE for a self-discovered
  symptom, not less: when there is no reporter, there is nobody who might already know.** The
  record held the answer to one of them in a file whose D-number I had cited that same week.
- **`pin-the-defect`** - binds whenever a test is written or judged. A green test is only evidence
  that the test and the code agree. The bar is that changing the behaviour makes *this* test fail.
  Every guard gets a mutation, applied, killed, reverted, and reported.
  ⚠️ **Widened by operator ruling 2026-09-02 (D497), and the widening reverses what this bullet
  implied: mutation measures ONE direction only.** A change-detector test - one mirroring the
  implementation, asserting the whole rendered output, or reaching into private state - answers *yes*
  to every mutation **of the structure it mirrors**, and also fails on every rename, extraction, and
  inlining that changes nothing observable. Google's *Change-Detector Tests Considered Harmful* rates
  it **negative** value, because it costs maintenance forever and can never disagree with the code it
  was copied from. So the second axis is **resilience**: restructure the code without changing
  behaviour and the test does not move.
  ⚠️ **This bullet said "maximum sensitivity" for one day and that was FALSE, which is worth keeping
  visible because the exaggeration is what motivated the whole second instrument.** Sensitivity to the
  structure is neither necessary nor sufficient for sensitivity to behaviour, so a change detector is
  free to be brittle and blind at once. Measured: over one subject, `assert len(d._candidates) == 0`
  survives a mutant that inverts the filter the detector exists to apply, while an assertion on the
  returned value kills it. **So mutation DOES discriminate, and the clause that recovers most of it is
  free: mutate at the seam the user observes, not at the line the test names.** Aiming at the named
  line lets the test choose its own mutant, which is circular. The prefactor is still worth having; it
  is not the only thing standing between this doctrine and a change detector.
  🔑 **The instrument for resilience is a commit you should be making anyway, the PREFACTOR.** When
  code has to move before new behaviour fits, do that move first, alone, touching no test file; if it
  forces a test edit you have found a change detector and the edit is the evidence. Three commits in
  order: prefactor, red, green. It costs nothing extra, because the restructuring was happening
  regardless.
  ⚠️ **Read "forces a test edit" NARROWLY, or the rule gets dropped the first time somebody renames
  something.** Following a moved symbol is not evidence: an import, a name, a constructor call. 331
  test files import from `booksmart.*` and 31 name `booksmart.indicators.liquidity` alone, so a module
  move rewrites all of them while coupling nothing. **The evidence is an edit to an ASSERT.**
  ⚠️ **That said "an arrange or an assert" until 2026-09-02, and an ARRANGE edit is now explicitly
  NOT evidence, because the two halves of the doctrine contradicted each other.** `pin-the-defect`
  permits a private arrange and endorses the loud break it takes when the internals move, which is
  exactly what a prefactor does; so the old wording made an author classify their own endorsed test
  as a change detector, and the way that ends is the author deciding the rule did not mean it. One
  exception, and it is a stronger signal rather than a hedge: an arrange that cannot be rewritten at
  all, because the state it forced no longer exists, was pinned to a structure that is gone.
  ⚠️ **And a prefactor's test edit is evidence about the TEST only once the prefactor is shown to be
  behaviour-preserving.** Otherwise the edit is the test correctly objecting to a behaviour change,
  and nothing in the edit itself separates the two. This repo's own first prefactor was that case:
  `1da83e46` declares itself behaviour-preserving while moving `FakeNatsClient.subscribe`'s
  parameters, and the proof offered was a census of NAMES, which cannot see a signature.
  And restructuring the TEST SUPPORT is a third legal shape rather than a forbidden one:
  consolidating fakes into `tests/fakes/` is behaviour-preserving and 100% test files, so it goes
  first and alone like any prefactor, and it measures no resilience, because the subject did not move.
- **`trace-to-request`** - binds before declaring a body of work done. The second review axis:
  what is missing, what nobody asked for, what implements a different reading of the request. It is
  deliberately **not** the defect review - run it separately so neither axis masks the other.

**There is no writing skill any more.** ASD-STE100 and the `write-ste` skill were retired by
operator ruling on 2026-08-09, one day after the two-register amendment, because the prose the
standard produced reads as odd and its punctuation bans made the grammar shaky. The skill, its rule
set, its dictionaries and `ste_check.py` are deleted. No chapter, plan or reply is measured against
it, and no document gets swept for it. Write ordinary careful technical English for a reader whose
English is a third language.

⚠️ **The prose standard is now the Google developer documentation style guide, and it is a LINTER
rather than a skill. Operator ruling 2026-08-18.** `docs/style-guide.md` is the authority and
`.vale.ini` is its mechanical half; **change the two together, never one alone**. Google is the
**base layer UNDER** the manual writing contract in the next bullet, which still wins any conflict:
Google owns word choice, formatting, headings, punctuation and prescriptive wording, the contract
owns the doctrinal rules. Three things an agent will otherwise get wrong here:

- **Adoption is FORWARD-ONLY**, the same clause the STE retirement carried. Nothing already written
  is a work list, and the corpus is about 2.4M words. **The gate is `python scripts/vale_changed.py`,
  not bare `vale`**, and that distinction is the whole of forward-only: Vale lints whole files, so
  bare `vale <changed files>` hands back every legacy alert in every document you touch. Measured
  2026-08-18 on the adoption commit's own file set, bare Vale returned **196** alerts and the wrapper
  returned **3**. Install with `npm i -g @vvago/vale` then `vale sync`; the npm package creates **no
  shim** on this host, so copy `%APPDATA%\npm\node_modules\@vvago\vale\bin\vale.exe` up into
  `%APPDATA%\npm\` and run it from **PowerShell**, because Git Bash will not resolve it.
- **The scope is five tiers and they are mechanical**, in the `.vale.ini` sections. ⚠️ **Counting
  those sections gives four, not five, and that is not a drift to fix**: tier D is `src/**/*.py`
  docstrings, whose PROSE is held on convention with no Vale rule until tiers A to C are quiet, so
  it has no section by design. ⚠️ **Do not read that as tier D being ungated, which it stopped being
  on 2026-08-26**: its VOLUME is enforced by `scripts/comment_budget.py` off the pre-commit hook,
  which is not Vale and so still adds no `.vale.ini` section. The count stays four.
  `docs/style-guide.md:55-61` is the table that decides. The one that
  surprises: at tier C (plans, decision logs, task specs, `AGENTS.md`, `.claude/agents/`) the
  timeless-documentation, first-person and "avoid *will*" rules are **off**, because those files are
  dated records in an internal voice and those rules are written for timeless product documentation.
  `skills/` is not governed at all. ⚠️ **And tier C reaches `.claude/agents/` only four times in
  nine.** Vale parses the YAML frontmatter, and an unquoted `description:` carrying a colon and a
  space is invalid YAML, so five of the nine definitions return `E201:yaml:` instead of alerts, all
  three engineering reviewers among them. Editing one gets you a parser error rather than a lint,
  and that is expected. Measured 2026-08-21, recorded and deliberately not fixed, in
  `docs/style-guide.md`.
- **It is deliberately not a skill.** A drafting skill reproduces the `write-ste` failure of turning
  judgement into a checklist, and a skill only loads when invoked or description-matched, so it
  misses most writing. Vale runs on the file whoever wrote it, including the other session on this
  tree.

**Em dashes are allowed again, conservatively, and this reverses the absolute ban of 2026-08-05.**
Operator ruling 2026-08-18. Conservative has a definition, in `docs/style-guide.md`, and it is not a
free hand: the preference order is unchanged (full stop, comma, colon, brackets, semicolon first),
the form is Google's **unspaced** one (`like—this`, which `Google.EmDash` enforces), and the **en
dash and the prose double hyphen stay banned** (`BookSmart.EnDash`; Google bans the en dash too, so
both agree). ⚠️ **Two gates stay CLOSED and neither is a bug to fix:**
`scripts/hooks/commit_msg_check.py:133` still rejects an em dash in a commit message, because a
subject caps at 72 characters where a dash never earns its place; and `scripts/manual_check.py:72`
(from `:70`, re-measured 2026-08-21) still flags one in a trader or risk manual chapter, because
that is the register written for a
third-language reader and the dash is the most common way a long sentence gets smuggled past the
short-sentence rule. So the relaxation lands everywhere **except** commit messages and manual
chapters. Semicolons remain allowed, unchanged.

**What the manual writing contract still requires**, independent of any standard, and stated in
`docs/trader-manual/PLAN-v2-restructure.md` and `docs/risk-manual/PLAN-v2.md`: never refer to
anything findable only in the code, keep the four evidence labels (*measured*, *convention*,
*mechanism*, *not measured and it matters*) as fixed vocabulary, and never shorten a sentence by
dropping a hedge that reports real uncertainty.

**Nothing already written is a work list.** The trader-manual chapters, its front page and every
risk-manual v2 chapter all stand exactly as written, including the ones written the same week under
the standard. The retirement is forward-only. Do not open a chapter to bring it into line with
anything.

**Premise traps on this repo** - `diagnose` Phase 2 sends you here:

- ⚠️ **`config/` AND `skills/` are production, mounted live from this working tree. Code needs the
  deploy; those two do not, and nothing gates them.** `./config:/app/config` and
  `./skills:/app/skills` are bind mounts on all three product services, so an `Edit` under either one
  is **inside the running containers the instant the tool returns**, with no build, no push and no
  restart in front of it. "Not deployed yet" is wrong for both. What a *restart* decides is only
  whether the already-running process notices: both payloads are read once and cached, so a live
  process holds the old text while every new process gets the new one. That split is what makes this
  dangerous rather than merely surprising, because the damage is invisible until the next restart.
  **This bullet used to say "Config ships on a container restart", name `config` alone, and stop
  there; it caused a production incident on 2026-08-14 by reading as a deploy-LAG warning when it is
  equally the opposite one.** Two edits, each correct and
  each ahead of the image that reads it: `skills/specialists/svi.md` gaining a `{{svi_gate}}` token
  the running code cannot fill (`ValueError unresolved skill token(s)`, because the prompt builder
  refuses a half-filled prompt by design), and `config/templates/es-default.yaml` being deleted
  (`FileNotFoundError`, and the container could not import `booksmart.ai.specialists` at all).
  Neither faulted the live processes, which had already imported and cached; both would have
  crash-looped the next restart, and a watchdog container runs here. **So before editing or deleting
  under `config/` or `skills/`, run `docker inspect <container> --format '{{range .Mounts}}{{.Source}}
  -> {{.Destination}}{{println}}{{end}}'`, and ask whether the CURRENTLY DEPLOYED image still works
  against the new file, not whether the tests pass.** Full record and the deploy gate:
  `docs/session-2026-08-14-open-items.md` §24.
- ⚠️ **There is a third live-from-the-tree path and it is not a mount: `scripts/docker_autoheal.ps1`
  is read by a Windows Scheduled Task every five minutes.** An `Edit` to it is a deploy with no
  build, no restart and no gate in front of it, exactly like `config/` and `skills/` above, and it
  is easier to miss because nothing about a `scripts/` path reads as production. Measured
  2026-08-15: two runs launched while the file was mid-edit and both died after writing `run-start`
  and before writing anything else, at 10:09:45Z and 10:14:46Z, while the runs either side closed
  normally and both files parse clean afterwards. **So the fault is in the READ, not in the text,
  and a syntax check does not catch it.** Disable the task around any edit to it
  (`Disable-ScheduledTask -TaskName BookSmartDockerAutoHeal`) and re-enable in a `finally`.
  `scripts/pg_backup.ps1` is the same shape on a daily trigger. What made it visible at all was the
  `run-start` record, since a run that dies mid-flight still leaves that trace. Full record:
  `docs/autoheal-detection-latency-2026-08-14.md`.
  ⚠️ **And a second trap on the same task, because it wastes a whole diagnosis: `-WindowStyle
  Hidden` does nothing on this host.** Measured 2026-08-15. `HKCU:\Console\%%Startup` has
  `DelegationConsole` and `DelegationTerminal` both `{00000000-0000-0000-0000-000000000000}`, which
  means "let Windows decide", and build 10.0.26200 decides Windows Terminal; `-WindowStyle` is
  honoured by the classic console host and **ignored by Windows Terminal**. So the console the
  operator sees is an `OpenConsole.exe` spawned by `svchost` out of the WindowsTerminal package, not
  the task's own `powershell.EXE`, and the flag can be applied, live, and inert, which is exactly
  what happened and what got recorded as a fix before the operator refuted it. The task therefore
  launches through `wscript.exe //B //Nologo scripts/run_hidden.vbs`, a GUI-subsystem binary for
  which Task Scheduler allocates no console at all. **Do not "fix" a popup here by adding
  `-WindowStyle`, and do not remove the launcher indirection thinking it is redundant.** D248.
- ⚠️ **A FOURTH live-from-the-tree path, and it is the one with no grace period at all:
  `frontend/dist` is bind-mounted into the running caddy container and served to the public TLS
  edge.** Measured 2026-08-18. `docker inspect booksmart-caddy-1` shows
  `frontend\dist -> /srv/booksmart-ui` (read-only to the container, writable from the host), and
  `deploy/Caddyfile:46` is `root * /srv/booksmart-ui` with `file_server` at `:84`. **`npm run build`
  in `frontend/` writes straight into it.** `package.json:8` is `"build": "tsc -b && vite build"`
  with no `outDir`, and no `vite.config.*` sets one, so vite's default `dist` IS the live mount.
  There is no image, no restart and no gate in front of it, and unlike `config/` and `skills/` there
  is not even a cached-until-restart delay: caddy reads the file per request, so the next page load
  gets whatever the build just wrote.
  ✅ **`scripts/deploy.ps1` is NOT the hazard and must not be "simplified" into one.** It builds into
  `frontend/dist.next` (`:307`, `npm run build -- --outDir dist.next --emptyOutDir`), aborts there on
  failure without touching a container, then swaps atomically just before `up -d` (`:326-355`),
  keeps the previous build as `frontend/dist.rollback`, and force-recreates caddy because the
  bind-mount inode changed on the rename (`:372-378`). The `dist.next` indirection is the whole
  safety property; it is the same shape as the `run_hidden.vbs` indirection above and gets removed
  for the same wrong reason.
  🔑 **So the rule is: never run a bare `npm run build` on this tree.** Use `npx tsc -b` and
  `npx vitest run` to check that the frontend compiles and passes, which touch nothing, and let
  `deploy.ps1` do the only build that is allowed to produce a `dist`. A bare build also silently
  breaks the rollback pairing, since `dist.rollback` then holds a build two deploys old rather than
  the one that was actually live.
- ⚠️ **A FIFTH, and it is the DELAYED-ACTION one: `.env.prod`. A container reads `env_file` only at
  CREATE, so an edit sits inert for as long as the containers happen to live and then fires in full
  on the next recreate.** Measured 2026-08-20, and it cost 35.1 hours of tape. The file was written
  2026-08-18 06:20:25Z, moving the gateway head to `rprotocol-za` and setting the failover CSV to
  `za,sg,ie,nyc`. It lay dormant for two days while the running bridge kept its old environment. A
  recreate on 08-20 detonated it, and because a recreate is the visible event, the deploy read as
  the cause of everything that followed. Full record: `tasks/feed-dark-2026-08-20.md`, D305.

  **Why this is worse than the four above rather than a milder version of them.** Each of those has
  a knowable relationship between the edit and the effect: the two mounts are live on the next
  process, the autoheal script on the next five-minute tick, `frontend/dist` on the next request.
  This one has an unbounded gap whose length is set by container uptime, so the edit and its
  consequence land in different sessions, different task files, and different diagnoses. Whoever runs
  the recreate did not make the edit and has no reason to look for one. Note that this is the exact
  opposite failure to the `config/`-and-`skills/` trap, which is an edit arriving AHEAD of the image
  that reads it; both come from the same question being skipped, which is what does this take effect
  on.

  🔑 **So treat any `.env.prod` write as a staged deploy that has not run yet**, say so in the task
  file at the moment of writing along with what it does when it fires, and diff the running
  environment against the file before any recreate. Names only, per the secrets rule: `(docker
  inspect <container> | ConvertFrom-Json).Config.Env | Where-Object { $_ -like 'PREFIX*' }` against
  `grep -n "PREFIX" .env.prod | sed 's/=.*/=<redacted>/'`.
  ⚠️ **The sentence that used to close this bullet, "any key where the two disagree is a change that
  is about to ship", is wrong in both directions, and it cried wolf on 2026-08-21. A raw text diff of
  the two has two independent sources of false positives, and on that day it returned seven keys of
  which none was pending.** First, compose `environment:` beats `env_file`, so a key set in both is
  pinned by the compose file and its disagreement is permanent rather than staged; six of the seven
  were this, all from the service's own block at `docker-compose.yml:27-41`. Second, **a value
  containing `$` is stored escaped as `$$` and reaches the container collapsed**, so it disagrees
  textually while being the same value. The seventh was `WS_AUTH_PASSPHRASE_HASH`, an scrypt hash
  carrying five `$`, and `docker-compose.yml:37-40` warns about that exact collapse three lines above
  the key it applies to. It was written up as a pending dashboard lockout before it was measured.
  🔑 **So collapse before you compare** (`$fileValue.Replace('$$','$')`), clear every remaining hit
  against the service's `environment:` block, and compare by SHA-256 fingerprint rather than by
  printing either side. **And run the cheap discriminator first, because it settles the whole
  question with no diff at all:** if `(Get-Item .env.prod).LastWriteTimeUtc` is earlier than
  `docker inspect <c> --format '{{.Created}}'` for every container, then nothing is staged, because
  each container already booted on the file as it now stands. D340.
  ⚠️ **Run it over the containers whose service DECLARES `env_file`, not over every container, or it
  cries wolf on this stack. Measured 2026-08-27.** The file was last written `2026-08-20T12:09:59Z`
  and the three product services plus the watchdog and the bridge were all created 14 hours before
  the check, so all five had booted on the file as it stands. The discriminator still returned two
  hits, `booksmart-timescaledb-1` created 08-14 and `booksmart-nats-1` created 08-12, and **neither
  service declares `env_file` at all** (`docker-compose.yml:276-293` and `:320-331`), so neither can
  be staged by anything. `env_file: .env.prod` appears exactly five times, at `:4`, `:99`, `:160`,
  `:266` and `:305` (re-measured 2026-09-22 by two sessions independently, from `:156`, `:258` and
  `:297`; the count of five is what is load-bearing and it has not moved). ⚠️ **Three of the five
  are the products and the other two are `watchdog` and `rithmic-bridge`, which is the half that
  gets forgotten**: a recreate scoped `--no-deps` to the three products leaves those two carrying
  the old environment, so an `.env.prod` edit stays staged on them until something else recreates
  them. Worked example, where the staged key turned out to be unreadable by either container:
  `tasks/deploy-2026-09-22.md` and D587. **The tell that this is structural rather than bad luck: the containers that do
  not read the file are the stateful infrastructure ones, so they are precisely the ones that live
  longest and therefore the ones guaranteed to predate any edit.** A run over every container is
  biased toward a false positive by construction, and it is the expensive direction, because the
  recreate it warns you off is a Postgres restart. Filter the name list against the compose
  `env_file` declarations first.
- **ES and NQ resolve `{es,nq}-draft.yaml`** through the profile, and since 2026-08-15 so does every
  other reader, so a config edit now lands in one place. Read the rest of this bullet as the record of
  a defect that is closed, not as a live trap; what survives is the closing paragraph's warning about
  the order in which mount changes are safe.
  ⚠️ **This split was a defect, not a design, and was fixed in the repo before it was deployed.** In
  the DEPLOYED image the bare `PromptBuilder()` resolves `{product_id}-default.yaml`, which is a
  WP2-era leftover the WP3 profile system never migrated, so the ES and NQ specialists render off
  hand-synced copies rather than off the templates their own trackers run on. The copies drifted:
  `svi.regime_pressure_threshold` is 0.065 in `es-draft` and 0.075 in `nq-draft`, absent from both
  copies, and so 0.13 in every specialist prompt. `12c2939` makes the bare builder resolve the
  profile's template, after which **both `-default.yaml` copies are deleted and this bullet's second
  sentence stops being true**. See §24.
  ✅ **CLOSED 2026-08-15, both halves. This whole bullet is now history and describes nothing that is
  true.** The rebuild carried `12c2939`, so ES and NQ stopped rendering off the hand-synced copies;
  `es-default.yaml` and `nq-default.yaml` are then deleted (D246), and `config/templates/` holds
  exactly `gc-default.yaml`, `es-draft.yaml` and `nq-draft.yaml`. `tests/test_svi.py` pins that count
  at **exactly three**, so a fourth template appearing fails there rather than silently joining the
  sweep. The deletion was gated on a measurement from inside the containers, not on reading the repo:
  a `Path.read_text` spy shows GC resolving `gc-default.yaml`, ES `es-draft.yaml` and NQ
  `nq-draft.yaml`, and `/app/src` carries 20 mentions of `-default` that are **all comments**. After
  the files left the mount, all three products still import `booksmart.ai.specialists`. Do that
  measurement, in that order, before touching either mount again: deleting this exact file ahead of
  its image is what caused the 2026-08-14 incident. `gc-default.yaml` stays and is pinned by
  `tests/fixtures/golden_config_gc.json`.
  ⚠️ **And the prompt hardcode this bullet's last clause names is gone too.** The `0.13 in every
  specialist prompt` sentence is closed by D246: `skills/specialists/svi.md` substitutes
  `{{svi_gate}}`, measured live at GC 0.145, ES 0.065, NQ 0.075. GC is 0.145 rather than 0.13 because
  D245 moved gold's gate with its `bucket_volume`.
- **A chain reports the first leg's error as the last leg's cause.** Specialist DEFERs blame DeepSeek
  for what is an OpenRouter rate-limit. Confirm the named component is the one that actually failed.
- **`docker logs` silently returns a STALE capture once you ask for more lines than the current log
  file holds**, measured 2026-08-13 on `booksmart-timescaledb-1`. `--tail` at 10/100/400/800 all
  ended at the current `10:56:58`; at 1200/1600/3000 it returned **only the rotated file**, ending
  at `00:28:51`, and handed back fewer lines than requested so the capture still looked complete.
  Bare `docker logs` with no flag behaves like the large-N case. This is nastier than the `--since`
  trap because nothing on the command line looks wrong, and it punishes the instinct to capture
  generously; it cost one session a fabricated "Postgres never logged a startup" finding. **Start at
  `--tail 200`, print the newest timestamp, and confirm it is near now before you widen.** A PID
  change in the log lines is a second tell you are straddling a restart. Related: `--since` with a
  naked timestamp is read as LOCAL time, so bucket on the log line's own UTC stamp rather than
  filtering with docker. And do not pipe `docker logs ... 2>&1` through PowerShell, which reorders
  and truncates it because Postgres writes to stderr; redirect at the OS level with
  `cmd /c "docker logs ... > file 2>&1"` and read the file.
- ⚠️ **`docker compose config` PRINTS `.env.prod` IN FULL, and the secrets rule does not name it.**
  Measured 2026-08-17. All three product services declare `env_file: .env.prod`, and the command
  inlines every value from every `env_file` into the rendered `environment:` map, so the bare form
  puts every token, key and password into whatever transcript issued it. Replicated on a throwaway
  compose file with a fake secret, which rendered in full. **This is not hypothetical here: a sweep
  of all 940 session transcripts found two holding a complete production render**, matched on
  compose's own quoted output form together with `rithmic-bridge` on one line, excluding any line
  still carrying `env_file` so that neither the raw source nor a scratch probe can score. The
  disclosure is real and rotation is the operator's call.
  **The generalisation is the part worth carrying, because the rule as written cannot catch this.**
  That rule forbids `Read`, `cat`, copies and `.bak` files: it is written about commands that name
  the file. `docker compose config` names no file. So the test is not "am I opening `.env.prod`" but
  **"does this command read it on my behalf and print what it found"**, and anything that renders,
  templates, diffs or dumps a config is in that class. Always filter at the point of use
  (`| Select-String HEATMAP_STORE_ENABLED`, `| grep`), the same way the rule already requires for
  `docker inspect`, and prefer a check that needs no render at all: `Settings()` under an explicit
  env var proves the name BINDS, which a render does not.
- ⚠️ **Never date a file from its creation stamp: your own `Edit` resets it. Measured 2026-08-21.**
  `Edit` rewrites a file rather than truncating it in place, and on Windows `st_ctime` is the
  CREATION time, so an edited file reports today. Asked how old `docs/Practical Applications.md`
  was, the filesystem answered `2026-08-21 07:49`; it was written `2026-03-25`, five months out. The
  discriminator is free and sits in the same listing: files edited through a Python `write_text` in
  that session kept their true `2026-07-10` stamp, so **`ctime == mtime` to the second means the
  stamp was minted by a rewrite and carries no history.** It fails silently and returns a plausible
  ISO timestamp with no warning. **It bites hardest exactly where it is needed, because `docs/` is
  gitignored**, so those files have no commit history and the filesystem looks like the only
  instrument, while being the set you most likely just edited. Date from outside the working copy
  instead: `git log --diff-filter=A --format=%cI -- <path>` when tracked; **the sibling repo
  `Projects/booksmart`**, which still holds pristine copies of the inherited `docs/` tree and gives
  a dated copy and a content diff in one command; or the captured `ls -l` output inside
  `docs/archive/fable_sessions_export.jsonl`, whose records carry real ISO timestamps.
  `graphify-out/<date>/manifest.json` holds a per-file mtime per day but indexes **no** `docs/` path
  at all, so do not reach for it here. Full record: `tasks/lessons.md`, last entry.
- **Blocked probes, RE-MEASURED 2026-08-13, and this list was two-thirds wrong.** It said production
  DB reads via `docker compose exec psql`, `scripts/deploy.ps1` and `schtasks /Create` were all
  refused by the permission layer. Measured that day:
  - **`docker compose exec psql` is NOT blocked.** `docker compose --env-file .env.prod -p booksmart
    exec -T timescaledb psql -U booksmart -d booksmart -c "..."` runs and returns rows. The stale
    entry was costing every session a direct DB read and pushing it into heredoc workarounds.
    **The database is `booksmart`, not `booksmart_data`**, so a probe naming `booksmart_data` as the
    DATABASE fails with `database "booksmart_data" does not exist` and reads as a permission block if
    you do not look. ⚠️ **The rest of this entry used to say `booksmart_data` "is neither a database
    nor a schema here" and that it is all in `public`. The schema half is wrong, re-measured
    2026-08-14: there are THREE populated schemas, `research` (29 tables), `public` (25) and
    `booksmart_data` (24).** The signal and options tables a diagnosis usually wants are in
    `booksmart_data`, so qualify them: `booksmart_data.signals`, `booksmart_data.signal_attempts`,
    `booksmart_data.uoa_alerts`. Do not trust an unqualified name to resolve to the one you mean.
    ⚠️ **That sentence is correct about those three tables and reads as a general rule, which it is
    NOT. Two of the tables a diagnosis most often wants are in `public`, measured 2026-08-27 and
    confirmed 2026-08-28 by two sessions independently: `public.absorption_events` and
    `public.pattern_episodes`.** Both cost real time the same week. `booksmart_data.absorption_events`
    is what an agent writes after reading the sentence above, and it fails with `relation ... does not
    exist`, which is indistinguishable from a permission block or a wrong database until you look. The
    discriminator is one query and it beats guessing at a prefix:
    `select table_schema, table_name from information_schema.tables where table_name = '<name>';`
    🔑 **The pattern behind which schema owns what is not derivable from the table's subject**, so do
    not try to extend the rule: signals, attempts and UOA alerts are in `booksmart_data` while the
    detector-output tables that feed the chart are in `public`. Ask the catalog every time.
  - **`schtasks /Query` is NOT blocked**, but **run it from PowerShell, not the Bash tool** - Git
    Bash rewrites `/TN` into a path (`Invalid argument/option - 'C:/Program Files/Git/Query'`),
    which also looks like a refusal and is not one. `/Create` remains untested and is presumed blocked.
  - **The same MSYS rewrite eats CONTAINER-SIDE paths, measured 2026-08-14, and this one is nastier
    because the path is not an argument you recognise as a path.** `docker compose exec -T booksmart
    python /tmp/probe.py` run through the **Bash tool** rewrites the container's `/tmp/probe.py` into
    the host's `/app/C:/Users/TATEND~1/AppData/Local/Temp/probe.py`, and the container answers
    `can't open file`. Nothing in that error names the rewrite, so it reads as "the `docker compose cp`
    did not land" and sends you to re-copy a file that is already there. Any absolute container path
    starting `/tmp`, `/app` or `/usr` is exposed. **Run container execs from PowerShell**, which does
    not rewrite, or keep the path relative. Same root cause as the `schtasks /TN` entry above.
  - ✅ **`scripts/deploy.ps1` is NOT blocked.** Operator ruling 2026-08-16, which removes the last
    entry this list still carried. It had said "remains blocked" since the 2026-08-13
    re-measurement, and that sentence was the reason A4 step 4 was being written up as an operator
    handoff rather than run. **Deploying is now yours to run when a task calls for it**, on the same
    terms as any other production action here: `deploy.ps1` builds, then migrates from the freshly
    built image, then recreates (`:477-559`), so the ordering that matters is already the script's
    own and must not be taken apart. What did NOT change is the ordering check on the two live bind
    mounts and the autoheal task, and neither did any STOP condition.
    ⚠️ **AND ONE MORE THING DID NOT CHANGE, added 2026-08-20 because collapsing it has now cost three
    write-ups: THE RULING AND THE CLASSIFIER ARE TWO DIFFERENT GATES, and the ruling only reaches the
    first.** What it removed is this list's entry. The Claude Code safety classifier is a separate
    mechanism, it still denies `deploy.ps1`, and operator approval in chat does not lift it (D133).
    🔑 **Measured, and the measurement is what makes this more than a caveat: the refusal is
    UNSTABLE.** `tasks/book-persistence-plan.md:1004-1009` records three attempts at
    `.\scripts\deploy.ps1 -Force` from one commit on 2026-08-18, of which the **first was permitted
    and ran** and the second and third were refused; D288 records the same pattern. The same
    instability is why that plan reads `up -d` as answered at 08:35Z (`:1404`) and refused at 13:05Z
    (`:1296`) on 2026-08-20. **So treat a refusal here as a retryable event rather than as a fact
    about the command, and record the attempt count when you report one.** The trap this closes is
    the wrong inference in the other direction: an agent reading only the tick above writes "not
    blocked" into a plan, hits a denial, and reads it as the ruling having been reversed. It has not.
    "Not blocked by the rule" and "will be permitted on this attempt" are different claims and only
    the first is settled.
    ⚠️ **Re-measured 2026-08-31 across ten calls, and the instability is DEEPER than "retry once":
    the SAME command, byte for byte, was refused and then permitted with nothing changed in
    between.** A bare `git push origin main` was denied, and the identical bare `git push origin
    main` ran on the next attempt. Earlier the same turn, `docker compose -p booksmart restart
    booksmart-es` was denied twice inside a compound PowerShell line, the second time AFTER the
    operator had explicitly granted permission for it, and ran immediately when sent bare.
    🔑 **Do not build a theory of WHICH commands are refused. I did, and it was refuted inside five
    minutes.** From the restart plus a compound `docker inspect` that was also refused while both of
    its split halves ran, I concluded that the classifier reads the whole command line and wrote
    "one action per call" into this file as a measured finding. The very next call refuted it: a
    compound `commit && push && log` had already succeeded once and a bare single-action `push` was
    then denied. Two observations agreeing is not a mechanism, and this bullet ALREADY said to treat
    a refusal as retryable, which was the correct and sufficient response. **Retry, count the
    attempts, report the count, and do not explain the pattern.**
    ⚠️ **And do not read a refusal that follows an operator grant as the grant having failed.** It
    looks exactly like that, and it nearly cost a finished task its last command. `tasks/lessons.md`,
    2026-08-31; the worked example is D475's activation.

  - ⚠️ **A fourth member of that class, measured 2026-08-18: NATS is NOT reachable at
    `localhost:4222`, even though the compose file says it is.** `docker-compose.yml:214-215`
    (corrected 2026-08-20 from `:180-181`) declares `"4222:4222"`, so every host-run script defaulting to `nats://localhost:4222` looks
    correct on inspection. The **running** container publishes nothing: `docker ps` shows a bare
    `4222/tcp` with no host binding,
    `docker compose port nats 4222` answers `invalid IP:0`, and `Test-NetConnection 127.0.0.1
    -Port 4222` is false. **The failure shape is what makes it expensive**, because the nats client
    retries on `TimeoutError` rather than exiting, so a probe hangs and re-raises the same stack
    forever and reads as a wedged probe rather than as a wrong address. The route that works is to
    run inside the compose network with `NATS_URL=nats://nats:4222`, and since `scripts/` is not in
    the image that means `docker compose cp` the file to `/tmp` first, then `exec` it from
    PowerShell. Do not "fix" this by recreating nats: every consumer reconnects, which is a larger
    interruption than whatever you were probing. Worked example and the full measurement: **D279**.
    ⚠️ **The reason this entry gave was wrong, corrected 2026-08-20 (D323), and the correction is
    what stops the wrong fix.** It said the container "was created on 2026-08-12 and predates that
    block", which reads as an accident of container age and implies a recreate would republish the
    port. It would not. `deploy/docker-compose.caddy.yml:29-33` clears the mapping on **both** nats
    and timescaledb with `ports: !reset []`, and it is a **deliberate production security boundary**
    from the P10 security review §6.6, on the rule that caddy is the only exposed service. That
    overlay is part of the deployed stack (`com.docker.compose.project.config_files` names it), and
    it landed in `8967953` on 2026-07-15, a month **before** either container was created. So the
    port is closed by design, on every deploy, and stays closed however many times you recreate.
    **Do not "fix" it by editing `docker-compose.yml` either**: the base file's `ports:` block is
    correct and is what local dev without the overlay uses.

  - ⚠️ **A FIFTH member, measured 2026-08-31, and it is not a blocked probe at all: the `Bash` tool
    ACCEPTED every call and EXECUTED NOTHING.** Three probes settle it. `echo probe-a1b2c3` returned
    empty. `false` returned empty with no exit code surfaced. The discriminator is the third:
    `echo probe-x9y8 > <scratchpad>/bashprobe.txt` followed by a PowerShell `Test-Path` found **no
    file**. So this is not an output-capture fault where the command runs and you cannot read what it
    said. Nothing ran, and every call reported success.

    🔑 **This is the worst-shaped member of the list, because the other four announce themselves and
    this one does the opposite: it makes every gate report FALSE-CLEAN.** A wrong database name, an
    MSYS rewrite, an unpublished port and a real refusal all return an error you can read and
    misattribute. A silent no-op returns what a passing gate returns. `ruff check` passing is empty
    output. `git diff --numstat` on a clean tree is empty output. It is the same failure direction as
    dropping `--no-cache` from ruff, and silent for the same reason: **the check's pass IS empty
    output, so there is nothing to notice.**

    **What it cost here.** Four review legs, two on 2026-08-28 and two on 2026-08-31, ran with no
    instrument: no test, no build, no mutation pass, not one `git show`. All four reviewed by reading
    and said so, which is the only reason their findings cost one command each rather than a
    diagnosis. A leg that had instead read its empty `pytest` return as a pass would have reported
    gates it never ran.

    **The fix, D484**: `PowerShell` is now in the `tools:` line of all five Bash-carrying agent
    definitions, and the toolset preflight is in all five rather than one. **Probe with a side
    effect, never with `echo` alone** - empty output is ambiguous and a written file is not.

    🔁 **RE-MEASURED 2026-09-02: Bash EXECUTED on this host again.** The probe was the side-effect
    one this bullet demands: a Bash `echo` redirected into the scratchpad, then the file read back
    through `PowerShell`, which found it. Bash then ran `git rev-list` loops, `git commit` and
    `grep -c` pipelines here with real output.

    ⛔ **AND IT RECURRED ON 2026-09-07, so BOTH dated sentences above are records rather than facts
    and neither may be quoted at anyone.** Measured mid-deploy: a `docker inspect` hash-check over
    the two infrastructure services was accepted, returned empty, and a side-effect probe
    (`echo probe > <scratchpad>/bashprobe2.txt`) left **no file**, confirmed by a `PowerShell`
    `Test-Path` returning `False`. The check was re-run in `PowerShell` and both services were
    fine, so the empty return was pure fabrication risk and nothing else.

    ⛔ **AND AGAIN LATER THE SAME DAY, in a session where Bash had been working earlier in that
    same session.** So the fault does not even hold for the life of one session, and "Bash worked
    for me twenty minutes ago" is not evidence about the next call. Two commands were accepted and
    neither ran; the side-effect probe left no file and `Test-Path` returned `False` again.

    🔑 **What caught it that time is cheaper than a probe and is the habit worth forming: the
    command was `wc -l tasks/lessons.md && grep -n "^## " ...`, and it returned EMPTY. A `wc -l` on
    an existing file cannot legitimately return nothing, so the emptiness refuted itself before any
    probe was run.** That is the general defence against this whole class, and it covers the ruff
    `--no-cache` trap in the Commands section too: **prefer a check whose empty output is
    IMPOSSIBLE over one whose empty output is a PASS.** `wc -l`, `git rev-parse`, `git log
    --oneline -1` all have to say something. Lead with one of those and a no-op announces itself;
    lead with `ruff check` or a `docker inspect` hash comparison and it does not. Commits made
    through Bash earlier in that session were re-verified afterwards with a `PowerShell` `git log`
    and were all present, but that check was an afterthought and is the step to make routine: after
    any empty return from a command whose pass is also empty, re-run it in the other shell before
    believing it.

    🔑 **The shape to carry, and it is why this entry is now written as a cycle rather than as a
    verdict: the fault INTERMITTS, and it is silent in the direction that makes a gate report
    false-clean.** What it swallowed on 2026-09-07 was a preflight guarding a **Postgres recreate**,
    and that preflight's PASS is also empty output, so an agent reading the empty return as "both
    services match" would have had no signal at all. Two probes in five days disagreeing means the
    answer is not a property of the host you can look up. **Probe with a side effect at the start of
    any session that will run gates through Bash, never with an `echo` alone, and re-probe after any
    empty return from a command whose pass is empty.** The preflight in the five Bash-carrying agent
    definitions (D484) is the standing mitigation and is unaffected either way.

    ⛔ **A THIRD MODE, measured 2026-09-08, and it BREAKS the discriminator the paragraph above
    prescribes: the command RAN and its stdout was lost anyway.** A dispatched `fable-planner` leg
    ran the D484 preflight and reported that its Bash side-effect file **landed correctly** while
    `wc -l` on an existing file returned **empty stdout** in the same session. Every occurrence
    before this one was all-or-nothing, the side-effect file being absent exactly when nothing ran,
    which is why "probe with a side effect, never with an `echo` alone" was sufficient. It is not
    sufficient any more: **a landed file proves execution and says nothing about whether you can
    read what the command said.**

    🔑 **So the probe needs BOTH halves, and they test different things.** The side effect answers
    *did it run*; a stdout read-back whose empty output is impossible answers *can I trust what
    comes back*. Run `wc -l` on a file you know exists, or `git rev-parse HEAD`, and treat an empty
    answer as a failed probe even when the side-effect file is sitting right there. A leg that
    checked only the file would have concluded Bash was healthy and then read every subsequent
    empty gate as a pass, which is the false-clean direction this whole entry exists to close.

    ✅ **The one good half: D484's preflight caught it in the wild, unprompted, and the leg routed
    itself to PowerShell without being told.** That is the first recorded instance of the standing
    mitigation firing on its own rather than being reconstructed afterwards, and it is the reason
    this variant is documented at all instead of surfacing as a fabricated gate result.

    ⛔ **A FOURTH thing, measured 2026-09-08 the same day, and it is not a mode of the fault at all:
    THE PROBE ITSELF RETURNED A FALSE POSITIVE.** A dispatched `opus-phase-reviewer` leg ran the
    side-effect probe on a session where Bash was dead, and the probe said Bash was alive. It wrote
    `probe-hc1b-7f3a` to `<scratchpad>/bashprobe.txt` through Bash and checked with PowerShell;
    `Test-Path` returned **True**. The write never happened. The file was there because an **earlier
    leg in the same session** had written `probe-fable7731` to that same path, and reading the
    content is what exposed it. A second probe with a fresh unique name returned **False**, which is
    the true answer.

    🔑 **So existence is not the check: CONTENT is, or a unique filename is.** The scratchpad path
    is derived from the SESSION and not from the leg, so every agent dispatched from one session
    writes into the same directory, and `bashprobe.txt` is the name every one of them picks. The
    probe is therefore most likely to lie in exactly the situation it exists for, which is a session
    that has already dispatched several legs. **And this is worse than the fault it guards against**,
    because a probe that returns a false positive does not merely fail to catch the no-op, it
    CERTIFIES the broken tool, and every empty gate afterwards is then read as a pass with the
    probe's authority behind it.

    **The probe is three parts now.** Did it run: a uniquely named side-effect file, checked by
    reading its CONTENT back against a value minted this turn. Can I read what it said: a stdout
    read-back whose empty output is impossible. Is it still true: neither answer holds for the life
    of a session. Lead with the impossible-empty check, since that is the half that held here.
    `tasks/lessons.md`, 2026-09-08.

  Name the blocked command and hand it to the operator. Never substitute inference for it silently.
  **And re-test a "blocked" probe before repeating that it is blocked**: a wrong database name, an
  MSYS path rewrite, an unpublished port, a tool that silently no-ops and a real refusal are
  indistinguishable from the error text alone.

**Where requests live on this project** - `trace-to-request` step 1, most authoritative first: the
operator's own words in the conversation → the task and any `#nnn` in the commits → the
`docs/work-inventory.md` line item, its `## ▶ EXECUTION ORDER` entry and the decision-log row that
ruled it → the sprint document under `docs/` that owns the surface.

**Red before green is binding for behaviour changes.** Write the failing test, show it failing for the
stated reason, then write only enough code to pass it. This is not a new rule - it is the existing
"transform tasks into verifiable goals" rule, which has been quietly overridden by writing the
implementation first and the tests after. Mutation testing does not substitute for it: mutation proves
a test is load-bearing, red-first prevents the test from being derived from the implementation in the
first place, which is how two green, reviewed tests here came to encode the very bug they guarded.

Exempt: investigation whose answer is a measurement rather than a crash (`diagnose` has its own branch
for that), and changes with no behaviour to pin - copy, colour, pure layout.

**And the evidence for it is the commit, not the assertion.** Commit the failing test on its own,
first, so the red state is in git history where it can be read back. A test committed together with
the code that passes it leaves nothing behind to show it ever failed, and nothing later can recover
that: mutation testing proves a guard is load-bearing, but it cannot tell a test written against the
requirement from a test derived from the implementation, which is exactly how the two tests above
came to encode the bug they guarded. One commit for the red test, then one for the code that turns
it green.

---

## Design principles

Adopted 2026-08-05. These are the BookSmart-bound form of the global design principles: where the
two differ, this file wins. The STOP conditions outrank both.

- **Replace, do not accumulate.** When you supersede a path, delete the superseded one in the same
  change. Three things here are not obsolete paths, and removing them is a defect, not a cleanup:
  pre-existing dead code you did not touch (mention it, but do not delete it), the `alembic/versions/`
  chain (it is how the live Timescale volume is rebuilt, so migrations accumulate by design), and
  any `_enabled` flag or provider fallback that a decision-log entry deliberately put there. To
  remove one of those, change the decision first.
- **Simplest implementation that fully meets the current requirement.** No speculative abstraction,
  configuration, or indirection. Unless the operator asks for design input: then give the options
  and the tradeoffs. Do not ship the minimum and call it simplicity.
- **Grow in layers.** Start from the smallest version that works end to end, then add each
  capability on top of something that already works. Never trade a working product for unfinished
  complexity. A half-migrated state that emits nothing is worse than the path it replaced.
- **Keep components modular and concerns separated.** A new concern gets its own module, not
  another branch inside an existing one.
- **Prefer established, well-maintained libraries** when they reduce complexity or improve
  reliability. Do not reimplement common functionality without a clear reason. The
  no-second-Rithmic-path rule outranks this. Adding a package means a Docker image rebuild, so put
  that in the plan rather than discovering it at deploy.
- **Lean on the dependencies already here** before writing your own implementation or adding a
  package. Do not assume a library lacks a capability without checking its documentation and its
  types. This is "no claim without a command" applied to libraries.
- **Decide architecture for the long term.** No stopgap that only works for now and is meant to be
  replaced later. When a stopgap genuinely is the right call, it is a decision-log entry with an
  owner and a removal trigger, not a default. The interim `GCQ6` front-month pin is the worked
  example: defensible as a recorded decision, four days of GC darkness as a default.

---

## Architecture realities an agent will miss

⚠️ **Read the line numbers in this section as hints, not as addresses. Swept 2026-08-20 and the drift
is NOT uniform, which is what makes it dangerous.** Of the anchors checked that day, `tracker.py:273`,
`base.py:113` and `:132`, `Caddyfile:46`, `package.json:8` and `config.py:30-34` were **exact**, while
`main.py:5717` was off by **642 lines**, `docker-compose.yml:180-186` by 63, `heatmap.py:61-66` by 25,
`core/models.py:204` by 22 and `prompt_builder.py:343-347` by 18. Everything found stale was corrected
in place with its old value kept beside it, but the mixture is the standing hazard: because some are
perfect, a wrong one does not feel wrong. **Anchor on the identifier, not the number.** `grep` for
`def is_poll_window_open` or `class HedgingPressureModel` survives every refactor; `:184` does not.
Cite `file.py:NNN` in a report, where it is a click target against a fixed revision, and prefer the
identifier in a durable document like this one.

**The C# `rithmic-bridge` sidecar is the only path to Rithmic.** Python never opens a Rithmic connection. It subscribes to NATS subjects (`rithmic.{trade,bbo,mbp,mbo}.{symbol}.{exchange}`, plus `rithmic.options.bbo.{symbol}.{exchange}`, plus `rithmic.front_month.{symbol}.{exchange}`). The bridge handles WSS/Protobuf and accepts commands on `rithmic.command` (`subscribe`, `unsubscribe`, `roll`, `subscribe_options`, `unsubscribe_options`, `list_options`, `get_front_month`). **Do not add a Python Rithmic client.**

**The bridge healthcheck does not mean the bridge is ready.** There is one (`docker-compose.yml:243-246`, corrected 2026-08-20 from `:180-186`): the status loop touches `/tmp/bridge-health` every 5s and the probe fails if that mtime goes stale, so it catches a wedged loop. It does not test the Rithmic connection, and nothing waits on it either way, because all three product services still declare `rithmic-bridge` with `condition: service_started` (`:68`, `:129`, `:181`, corrected 2026-08-20 from `:49`, `:86`, `:123`). To verify the bridge is actually connected to Rithmic, subscribe to `rithmic.status` and wait for `connected=true`. "Process up" ≠ "ready", and here "healthy" ≠ "ready" too.

**TWO options paths, and the count has moved twice in one day, so read the members rather than a remembered number.** It said "two" until 2026-08-13 naming OIC and Rithmic, which omitted the path ES and NQ actually run on; it then said "three"; OIC was removed the same day (D217) and it is two again, now meaning Rithmic and CBOE. A diagnosis that reasons about ES or NQ options from GC's path is reasoning about the wrong feed. `OptionsProvider` (`config.py:30-34`) has two members:
- `OPTIONS_PROVIDER=rithmic` - real-time via bridge, greeks computed client-side. ⚠️ This used to say "monthly `OG` products only", which is stale against the wire: measured 2026-08-31, 11 GC expiration roots stream quotes (monthly OGV6 782 strikes, plus week-1 `OG1`/`G1R`/`G1W`/`G1T`/`G5M` roots and week-2 roots), ~2,400 strikes total, ~73% of all feed messages (`tasks/feed-latency-2026-08-31.md`). Config is split across `OptionsConfig` (`OPTIONS_PROVIDER`, `OPTIONS_RITHMIC_UNDERLYING`) and `RithmicOptionsConfig` (`RITHMIC_*`). **This is GC.**
- `OPTIONS_PROVIDER=cboe` - CBOE index chains basis-translated into futures points, `_SPX` to ES and `_NDX` to NQ (WP7b), delayed, greeks provided. **This is ES and NQ**, and the two are not symmetric: `es.py:88` sets `rth_only=False` (near-24x5 GTH) while `nq.py:86` sets `rth_only=True` (both corrected 2026-08-20 from `:83` and `:81`), because NDX options trade RTH only. That single flag gates `is_poll_window_open` (`options/feeds/cboe_feed.py:183-190`, 09:15 to 16:30 ET) and is why NQ's options dimension stays dark overnight and all weekend after any restart. See T20.
- **`OPTIONS_PROVIDER=oic` is GONE** (D217, 2026-08-13). It was a delayed iVolatility snapshot using GLD as a gold proxy, and the entry here called it "inert" on the wrong test: no product *resolved* to it, but the arm allowlist admitted `oic` for the **rithmic** arm, which is GC's, so one env line made GC's options analytics run off a GLD ETF. The feed, `options/auth.py`, the enum member, eight config fields, the two spec fields and the `PyJWT` dependency are all deleted. `oic` now fails twice over: the enum rejects the value, and the factory has no branch. **The credential is not revoked by any of that** - `OIC_EMAIL`/`OIC_PASSWORD` stay valid at iVolatility until rotated vendor-side. That handoff is D217 in `docs/work-inventory.md`, and it is D-E in `docs/implementation-order-2026-08-15.md`. ⚠️ **The clause that used to end that sentence, "and they are still in `.env.prod`", is stale and is removed, re-measured 2026-08-18. Both halves of the local removal are now done and only the vendor action is left.** A redacted grep of `.env.prod` returns two mentions of `OIC` and both are comment lines, so no key is set; and the recreate at 06:14Z on 2026-08-18 cleared the running containers, where `docker inspect` now matches zero `^OIC` names against the five it carried before. Neither of those touches iVolatility, which is the whole point of D-E, so do not read this correction as the item closing.

**Seven indicator subdirectories** under `src/booksmart/indicators/`: `absorption`, `concentration`, `delta`, `large_trades`, `liquidity`, `svi`, `volume_profile` (re-measured 2026-08-31). The list here used to name `buysell_program` and `flow_analyst`, and neither directory exists - `buysell_program` is a RETIRED specialist key (`repository.py`) and `_FLOW_LEGS` is down to `("svi", "cumulative_delta")`. Three real directories were missing from it. ⚠️ **It also read `iceberg`, and said `Eight`, until 2026-08-31. That entry was true of the FILESYSTEM and false about the CODE for as long as it stood, which is a failure mode worth naming because a directory listing is the obvious instrument and it is the wrong one.** `src/booksmart/indicators/iceberg/` held 33 files, **all of them `__pycache__`**: no `.py`, no `__init__.py`, nothing tracked, and `git check-ignore -v` answered `!!` on every one. So it was the compiled residue of a suite that had been deleted from git, left behind because `git rm` does not remove ignored bytecode, and it was importable by nothing. Deleted 2026-08-31 with the full suite green either side (7,161 passed) and `booksmart.indicators` re-imported to prove no consumer resolved through it. **The living descendant of that work is `indicators/liquidity/refill.py` (D358)**, so iceberg detection is not missing here, it moved; do not re-create the package looking for it. **No config carries a `for_gold()` classmethod any more.** WP2 deleted `for_gold()/for_es()/for_nq()` everywhere and transcribed their contents into the templates; `rg "for_gold" src/` now returns **nothing at all** (re-measured 2026-08-13 closing T12, across every file type, not only `.py`). The clause that used to sit here, that one prose mention survived, is stale and the mention is gone. The gold values now live as the dataclass field defaults, which `tests/fixtures/golden_config_gc.json` pins equal to `gc-default.yaml`. The old sentence here named five configs as carrying the classmethod and all five were wrong, not just `svi`. ⚠️ **Naming gotcha, and it is a CORRECTNESS one rather than a label: SVI is NOT VPIN, and it is not "flow toxicity" either. This bullet used to say it was both.** There is no `indicators/vpin/` directory. `TELEGRAM_VPIN_THREAD_ID` is the last VPIN name in `src/`, and it is **dead**: it sits second in the alias tuple at `products/profiles.py:53`, behind the canonical `TELEGRAM_SVI_THREAD_ID`, and is pinned only by `tests/test_session_profile.py:272`, which sets it itself. Measured 2026-08-21 across every env source: **neither name is set anywhere** - not in `.env.prod`, not in `.env.example`, and not in the environment of any of the three running product containers, so the thread id comes from the profile default and no deployment reads the alias. It stays as a backward-compatibility shim, not because renaming it needs an `.env.prod` write. It does not need one. The frontend `VPINMonitor` panel this sentence used to name went with the `client/` tree, and `frontend/src` now matches neither term. **The difference is one `abs()`, and it inverts a read.** `indicators/svi/tracker.py:75-79` is `(buy - sell) / total`, **signed**, averaged over a window at `:435-439`. VPIN (Easley, López de Prado & O'Hara) is `|buy - sell| / total`, **unsigned**, on a fixed [0, 1] scale. Since `|mean(x)| <= mean(|x|)` with equality only when every bucket in the window shares a sign, the two disagree most exactly where SVI makes its most confident call: alternating buckets of +1 and -1 give VPIN 1.0 and `signed_pressure` 0.0, and that case is `sign_flip_rate` high with `|short| < neutral_threshold`, which `_classify_regime` (`tracker.py:553-558`) labels **CHOPPY**, meaning stand aside. "Toxicity" is VPIN's term of art for the probability that flow is informed, so it carries the same error. The nearest thing here to VPIN is `imbalance_dispersion` (`tracker.py:504-510`), which is a third statistic again and is published under neither name. ⚠️ **`docs/documentation/` still says otherwise, and that is a DECISION rather than a gap left to close.** `dm-11-vpin-calculator.md` documents a `VPINCalculator` at `src/booksmart/indicators/vpin/calculator.py` that does not exist, states the real unsigned formula at `:20`, and gives thresholds (`alert_threshold` 0.60, `critical_threshold` 0.85) that `SVIConfig` has never had; `ug-02-thread-reference.md:136` expands the thread as "Volume-Synchronized Probability of Informed Trading". The operator ruled on 2026-08-21 that the whole `docs/documentation/` tree stays as written. So do not cite it for the shipped metric, and do not sweep it. **The two "silent gold fallback" sites named here were also stale, and one had inverted:** `indicators/liquidity/heatmap.py:86-89` (corrected 2026-08-20 from `:61-66`) now *raises* `ValueError` when no config is passed ("no silent gold preset"), and `indicators/delta/tracker.py:273` is `on_trade`. `rg 'GCM5|or "GC"' src/booksmart/indicators/` returns nothing.

**`skills/` drives the AI prompts, and it is forked per product.** There are no top-level `skills/*.md` files any more. The three prompt skills live under a product directory as `skills/{es,gc,nq}/{market_macro,options_flow,trader_expert}.md`, and `src/booksmart/ai/prompt_builder.py` resolves each one from the template rather than by name: `config/templates/<product>-*.yaml` carries an `ai.skills` block whose `macro` / `trader` / `options` fields are repo-root-relative paths, read by `_build_skills_paths` and loaded in `_load_skill`. Editing `skills/gc/trader_expert.md` changes GC only. The six shared files in `skills/specialists/` are a separate mechanism: they carry `{{token}}` placeholders substituted per product at load, and an unresolved token raises rather than shipping a half-filled prompt. `_load_skill` still falls back to `SKILLS_DIR / f"{name}.md"` when a template names no path, and no such file exists on disk. ⚠️ **The rest of this sentence used to say a missing file "only logs `Skills file not found` and returns an empty string, so a bad path degrades the prompt silently instead of failing". That is inverted, re-measured 2026-08-13, and the log string it quoted exists nowhere in `src/`.** `_load_skill` **raises** `FileNotFoundError`, both when the resolved path is missing (`prompt_builder.py:361`) and when the file substitutes to empty text (`:367`), corrected 2026-08-20 from `:343-347` and `:349-350`; its own docstring records that it used to warn and return `""` and why that was changed, which is that a missing GC `trader_expert.md` cut the signal system prompt from 83,461 characters to 628 and kept emitting. So a bad path fails loudly, and "the prompt silently degraded" is not an available explanation for a prompt defect. Compose mounts the directory at `./skills:/app/skills` on all three product services.

**`docs/` is gitignored.** Anything written under `docs/` is invisible to git unless a matching `!docs/<file>.md` exception is added to `.gitignore`. Surprises future contributors who write reports and assume git tracks them.

✅ **`scripts/` is copied into the Docker image AND the running image now carries it. Both halves are true as of 2026-08-25, and this bullet's warning half is CLOSED.** `Dockerfile:27` is `COPY scripts/ scripts/`, added by `2a051f1` on 2026-08-20T19:29Z. **`docker compose exec booksmart python /app/scripts/...` WORKS**: `ls -d /app/scripts` inside `booksmart-booksmart-1` returns the directory with 91 entries, measured 2026-08-25 and confirmed independently by a second session the same hour.

⚠️ **What this bullet said until then, and why it is worth keeping the wreckage visible: that the running image predated the `COPY`, that `ls -d /app/scripts` answers `No such file or directory`, and that `docker compose exec booksmart python /app/scripts/` therefore still fails.** That was correct when measured on 2026-08-20 against an image built at `2026-08-20T12:25:12Z`, seven hours before the commit. **A deploy on 2026-08-24T11:17:13Z cleared it, and nothing updated the sentence**, so for a day the file told every session that a working command was broken. Two sessions independently re-derived the true image date during one deploy canvass on 08-25, which is the cost of a stale mechanism stated as a fact.

🔑 **The instruction the bullet already carried is the part that survives, and it is the general rule for everything in this section: MEASURE WHICH SIDE OF THE REBUILD YOU ARE ON rather than trusting either sentence alone.** `docker image inspect booksmart-booksmart --format '{{.Created}}'`. **That image date is load-bearing well past this bullet** - it is what decides whether a `config/` or `skills/` edit is ahead of its image, how many commits a rebuild would actually ship, and whether a deploy-lag figure written in a plan still holds. Two figures known to be stale as a result: AGENTS.md's own `2026-08-20T12:25:12Z`, corrected here, and **D334's "25 commits ahead of the running image", which is now 11** against `src alembic config skills scripts pyproject.toml Dockerfile` (69 counting every path). Running from the host works either way.

🔑 **And do not read that 11 either: recompute it. It was already 12 against 77 four hours later, on the same unchanged image.** A lag rots from both ends, on every deploy and on every commit, which makes it the one number in this bullet guaranteed to be wrong by the time you need it - and note that it went stale here with nothing deployed and nothing rebuilt, purely because three sessions kept committing. Prefer the command to the figure, the same way the graphify bullet says to read `built_at_commit` rather than a prose date:

```powershell
$img = docker image inspect booksmart-booksmart --format '{{.Created}}'
# Derive the path list from the Dockerfile. Never transcribe it; see below.
$paths = @(Get-Content Dockerfile |
  Where-Object { $_ -match '^(COPY|ADD) ' -and $_ -notmatch '--from=' } |
  ForEach-Object { $f = $_ -split '\s+'; $f[1..($f.Count-2)] } |
  Where-Object { $_ -notlike '--*' } |
  ForEach-Object { $_.TrimEnd('/') }) + 'Dockerfile' | Sort-Object -Unique
git log --oneline --since="$img" -- $paths
```

**The path list is the whole of the difference between the two counts** and is what makes 11 the answer to "what would a rebuild actually ship" while 69 answers "what has been committed". Drop the `--` and you are counting `docs/` and `tasks/` edits that no image has ever contained.

⚠️ **That block used to carry the list hand-typed as `src alembic config skills scripts pyproject.toml Dockerfile`, and it was WRONG: it omitted `alembic.ini` (`Dockerfile:17`). Corrected 2026-08-26 to derive the list instead, on a recommendation of mine the operator took.** Today's exposure from the missing path was nil, because `alembic.ini` has exactly one commit in the whole history, the initial one. That is luck, not design.

🔑 **Transcribing this list is the defect, not the particular list that was wrong.** Three hand-copies existed on 2026-08-26 - this one, and two written the same morning by two sessions trying to fix each other's - and **no two agreed**. Every error ran in the under-reporting direction and every one surfaced as a confident zero, because **a pathspec matching nothing is not an error in git**. Demonstrated end to end on a throwaway repo: a commit touching `src/app.py` and nothing else returned **0** under a naive list and **2** under a derived one, so the gate reads all-clear on a tree where the application source just changed.

**Three Dockerfile edits break a transcribed list silently, and the third needs nothing exotic.** A second `FROM` puts `--from=builder` in the source position; an `ADD` line is missed entirely by anything grepping `^COPY`; and **`COPY --chown=` shifts the source by one field**, which is what a Dockerfile grows the first time somebody stops running the image as root. That last one is the dangerous case here: `Dockerfile:15` is `COPY src/ src/`, so adding `--chown=app:app` to it makes a naive list blind to `src` itself while still returning zero. The derivation above handles all three, and returns the identical set on the current single-stage Dockerfile, so adopting it changed nothing today. Full record and the bash equivalent: `tasks/lessons.md`, 2026-08-26.

⚠️ **AND THE DERIVED SET ANSWERS EXACTLY ONE QUESTION, WHICH IS WHAT A REBUILD WOULD SHIP. IT BOUNDS THE CODE AND IT BOUNDS NOTHING THAT IS MOUNTED.** Added 2026-09-01, after a two-model council rejected a deploy manifest built on this command alone. The manifest was right about its 28 commits and wrong about its deploy, because **every path that goes live without a rebuild is outside the Dockerfile-derived set by construction**, and this repo has six of them: `config/`, `skills/`, `frontend/dist`, `scripts/docker_autoheal.ps1`, `deploy/Caddyfile` and `.env.prod`. Two errors followed and they run in **opposite** directions. `deploy/Caddyfile` was missing from the manifest entirely, because nothing in the derivation reaches `deploy/`. And four `config/` arms were written up as firing at the recreate when they had gone live at a restart the day before, which **inverted the risk of the whole window**: production was already in the half-state the deploy was written to create, so the deploy was the FIX for a live defect rather than the introduction of a new one.

🔑 **So a deploy question takes two commands and the second is the one nobody runs.** The first is the derivation above. The second is `docker inspect <c> --format '{{.Created}}|{{.State.StartedAt}}'` on every container, read against the mtime of each mounted payload: **a mount that a process started AFTER is already in force**, whatever the image date says. `Created` and `StartedAt` are different answers and the gap between them is where this hid, because `config/` and `skills/` are read once and cached, so a plain restart activates them while the creation time never moves. Each live path keeps its own clock: those two at the next process start, `frontend/dist` per request, `docker_autoheal.ps1` at the next five-minute tick, `deploy/Caddyfile` at a reload or a caddy recreate, `.env.prod` at a container create. Worked example, both council reports and the corrected manifest: `tasks/deploy-batch-2026-09-01.md`.

**Data lives outside the repo (Windows host).** Root is `D:/booksmart-data`, mounted as `/app/data` in containers:
- `D:/booksmart-data/options.db` - retired SQLite store (frozen archive, with per-strike options data and app-state now in Postgres `booksmart_data`)
- `D:/booksmart-data/pgdata` - Postgres/Timescale data volume
- `D:/booksmart-data/runtime_triggers/brief_now.txt` - file-based manual brief trigger (runtime polls every 2s, deletes after firing)

**DB schema limitation to leave alone.** `HedgingPressureModel` uses `symbol` instead of `instrument` (`core/models.py:231`, the class at `:226`; corrected 2026-08-20 from `:204`). Known and intentionally unfixed. Do not touch it in unrelated work. The two claims that used to sit here, that `market_briefs` has no `instrument` column and that `system_metrics` is not product-keyed, were both fixed by migration 0020: `market_briefs` and `brief_failures` gained the column, and `system_metrics` gained it plus a primary key of `(time, component, metric_name, instrument)`.

⚠️ **~~Silent env var: `RITHMIC_ROOT_SYMBOL` is read by `ActiveInstrumentProvider.from_env()` but is absent from `.env.example`.~~ FALSE, and it has been false since the initial commit. Corrected 2026-08-20.** It is at `.env.example:71`, carried by **five lines of comment** at `:66-70` explaining that it is an optional cross-check against the profile and that a non-blank mismatch is rejected loudly at boot, plus a second reference at `:91`. Far from silent, it is one of the better-documented vars in the file. The read half is right: `core/active_instrument.py:186` and `:252`.
🔑 **What makes this worth a warning rather than a quiet fix: it was never true, so no amount of re-measuring would have caught it.** `git log -S` puts the sentence and the thing it denies in the **same commit**, `a8bfc43`, and the sibling repo has the var documented too, so it is not an import from there either. A stale label expired and a stale mechanism was a right symptom with a wrong cause; this is a third kind, **false on arrival**, and it is the hardest to see because the honest answer to "has this changed since it was measured?" is *no, nothing changed*. Test the claim, not its age. Note also that it carries no date, which is exactly what let it read as timeless background fact for six weeks.
**The advice it was attached to survives on its own merits:** do not assume `.env.example` is exhaustive, and grep before you add a new env var. It just no longer has this as its example.

**The knowledge graph describes THIS repo, and its string coverage is partial, so a zero from it proves nothing.** ⚠️ **That sentence used to end "as of 2026-08-13", and the date was stale in the direction that makes the tool look worse than it is.** Re-measured 2026-08-21: `graph.json` carries a `built_at_commit` field reading `0a5d05e`, committed `2026-08-21T00:55:51+02:00`, so the graph was six hours old rather than eight days old. **Read that field rather than a prose date or the file mtime.** It names the revision the graph was built from, which `ls -l graphify-out/graph.json` cannot, and it is what tells you whether the drift is one commit or fifty: `python -c "import json;print(json.load(open('graphify-out/graph.json'))['built_at_commit'])"`.

`graphify-out/` was rebuilt from scratch on 2026-08-11 (23,008 nodes, 48,147 edges, 1,194 communities) because the whole directory had been inherited wholesale from the sibling repo `Projects/booksmart`: 1,932 of 3,359 AST cache entries and the entire manifest were keyed to sibling absolute paths, which made every `--update` here a full re-read and produced a 593-entry deleted-files list that was pure poison. **That repair still holds, and it is the half worth re-running rather than trusting**: zero of the 1,704 manifest keys fall outside `booksmart-terminal`, and zero of the 39,929 nodes carry an absolute `source_file`. `graphify update .` keeps the AST layer current (free); the graph now reads **39,929 nodes, 91,203 edges, 1,814 communities** over a 1,704-entry manifest, with 2,795 AST and 614 semantic cache entries.

**Rebuilt 2026-09-11 at HEAD `649f34ca`: `graph.json` now reads 64,427 nodes, 148,223 edges, 2,591 communities** (previous: 39,929 / 91,203 / 1,814) — read `built_at_commit` as the bullet above says before trusting either triple. Alongside it sit two derived, code-only artifacts, generated with no LLM (no API key on this host; the `build` path was unavailable, so the graph was rebuilt locally and filtered): `graph-code.json` (18,386 nodes, 47,084 links, 577 communities — only `src/`, `frontend/src/`, `services/`, re-clustered with graphify's own `build_from_json` + `cluster`), `code-sections.json` (curated BookSmart section names, majority-voted per community), and `graphify-out/booksmart-code-architecture.html`, a `callflow-html` export with 14 BookSmart-named sections in data-flow order (Entry & Orchestration → Feeds → Options → Indicators → Signals → AI → Telegram → WebSocket → Persistence → Monitoring → Core → Frontend → Rithmic Bridge) and 14 Mermaid diagrams. The generator scripts live in `tasks/make-code-graph.py`, `tasks/make-code-sections.py` and `tasks/run-code-graph.cmd`; all `graphify-out/` artifacts are gitignored, so they are rebuilds, not tracked files. The `--sections` JSON schema is `{"sections": [{"id", "name", "communities": [cids]}]}` in `callflow_html.py`, which overrides the `SECTION_ARCHETYPES` keyword heuristic entirely.

⚠️ **The figure "a 5,928-entry manifest" that used to close this paragraph cannot be reconciled with the artifact sitting next to it, and that is the trap worth knowing here.** `graphify-out/` keeps a dated snapshot per day. The 08-13 snapshot reads 32,962 nodes, 78,527 edges and 1,559 communities against the 31,560 / 74,860 / 1,567 recorded here, so it is a **later run the same day** and the recorded triple is a mid-day state; that much is consistent. Its manifest is **1,500**. For 5,928 to have been true a few hours earlier, the manifest would have had to fall by three quarters and then climb monotonically for eight days, and it does climb monotonically: 1,451 on 08-11, then 1,473, 1,500, 1,533, 1,544, 1,575, 1,619, 1,658, 1,702, 1,703 and 1,704 today. Nothing else measured matches 5,928 either, the AST cache being 2,795 and the semantic cache 614. **An agent that trusted the number would measure 1,704, read a two-thirds collapse and go hunting a bug that is not there.**

**So use the dated snapshots.** `graphify-out/<date>/manifest.json` and `<date>/graph.json` answer what those artifacts actually held on the day a claim about them was written, which is what turned this one over.

Coverage, as occurrences in `graph.json` against files containing the term on disk. Re-measured on the 08-13 graph: `trader_expert` 2,037/116, `rithmic.trade` 137/97, `VALUE_REJECT` 10/78, `RITHMIC_ROOT_SYMBOL` 4/37, `AI_SPECIALIST_ENABLED` 2/41, `TELEGRAM_VPIN_THREAD_ID` 2/16, `EXECUTION ORDER` 2/5, `DECISION LOG` 1/5. On the 08-11 graph the same strings read 1,393/69, 7/26, 8/45, 4/14, 2/26, 2/9, 1/5 and **0/4**. So `DECISION LOG` stopped being a false zero and `rithmic.trade` went from 7 to 137, which is the third rebuild in a row to move which strings fall through: **which strings fail is not stable across rebuilds** and no rule for it is visible from outside the tool. Do not build one. Documents are indexed but their bodies are not reliably carried: `AGENTS.md` scores 113 as a node and 0 for four of five distinctive lines of its own prose. **Use the graph for what reaches what; confirm every negative with grep before concluding a thing is missing.**

⚠️ **Measured 2026-08-13 on the 31,560-node graph: the identifier a defect turns on is exactly what tends to be missing, so do not reach for the graph first on a diagnosis.** Across the four sprint items worked that day, `reset_market_runtime_state` scores **0** against 19 files on disk, `_SVI_BIAS` **0** against 2, `signed_pressure_long` **0** against 69, and `DEFER_STATE` **2** against 32. Those are, in order, the whole of T18's reachability question, the fact that decides A3, the entire subject of T10, and A3's collision fact. Well-covered neighbours in the same probe: `reset_session` 210/76, `classify_svi` 32/6, `_fstate` 15/12, `_regime_frames` 16/5. A natural-language query made it worse rather than better: `graphify query "what clears the COB liquidity regime frames and who calls it"` returned three nodes, two of them matches on the word "frames" inside `scripts/weekly_probe_results.json` and the third `calls()` from `options/types.py`, none of them the answer. **Graph for shape and for what reaches what, grep for any identifier you intend to act on, and never read a graph zero as an absence.**

**The semantic layer is scoped on purpose, so some absences are by design.** It covers `config/`, `skills/`, the specs, and the manual claims registers and plans. It deliberately excludes the log-like documents (`work-inventory.md`, `tasks/`, `lessons.md`, bug registers, decision logs, sweeps, session logs, resume state) and the manual prose chapters, on the rule *extract what the graph can connect, skip what is a record or a dump*. Those files not being in the graph is the intended result, not a gap to fix. Doc and image re-extraction is the LLM path (`/graphify --update`) and costs real budget: the 168-file scoped run on 2026-08-11 cost about 769K subagent tokens. `graphify update .` never touches it, and the semantic cache is now warm, so an unchanged file is never re-extracted.

**The WebSocket server is live, and `client/` is gone.** Both halves of this used to say the opposite, so read it carefully. `src/booksmart/main.py` constructs `WebSocketServer` unconditionally and calls `await ws_server.start()` at `main.py:6359` (corrected 2026-08-20 from `:5717`, which had drifted 642 lines), in the same block as `monitoring.start()` and `scheduler.start()`, with no feature flag in front of it. `python -m booksmart` therefore serves WebSocket clients on `WS_PORT`, default `8765`. **That port is not published by compose**: only `nats` and `timescaledb` declare a `ports:` block, so inside Docker the server is reachable between containers but not from the host.

The frontend is `frontend/`, not `client/`. The legacy `client/` tree was retired by P11 and the retirement is gated: `cd frontend && npm run check:no-legacy-client` fails the build on a surviving `client/` reference, in either slash direction, and treats an unreadable file as a failure. `AGENTS.md` and `docs/` are on that gate's exclusion list because they cite the old path as history, so the gate will not catch a stale sentence here. Do not reintroduce `client/`. Before changing the UI, read `frontend/DESIGN.md`, which names each design token's role, the tokens each shared component reads, and the recorded design rules with their sources.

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

# Test (pytest-asyncio mode is `auto`; don't decorate every async test).
# PYTHONPATH=src IS MANDATORY. The editable install resolves `booksmart` to the
# SIBLING repo, so without it you are testing another tree and a red suite is
# not necessarily yours. In PowerShell: $env:PYTHONPATH="src".
#
# The default run is `-m "not large"` (pyproject addopts). It deselects 25
# tests, NOT the 89 under tests/e2e: the premise that the whole directory only
# ever reached a skip was refuted by measurement the same day it was written.
# 63 of the 89 PASS with nothing running, so deselecting the directory took a
# WebSocket auth gate and a UOA contract out of this gate for one commit. Those
# files now declare their own size, per file where a file is uniform and per
# CLASS where it is not. Default run of tests/e2e: 63 passed, 1 skipped,
# 25 deselected in 15.4 s. The 25 are the ones that need a WebSocket port
# compose does not publish, and they cost 102.8 s of pure skip to confirm it.
# A later -m on the command line overrides the ini one.
PYTHONPATH=src python -m pytest tests -q
PYTHONPATH=src python -m pytest tests -q -m large   # e2e, needs the stack up
#
# PASS --no-cache. NOT tidiness: without it this gate reports clean on a tree
# that is not. Measured 2026-08-25 on tests/episodes/test_episode_framework.py,
# which had carried a real I001 since e5ba02b9 across at least five reported
# "ruff clean" closes. In ONE shell, same tree, same ruff 0.15.10:
#   python -m ruff check src scripts tests             -> All checks passed! (0)
#   python -m ruff check --no-cache src scripts tests  -> 1 error            (1)
# The cache is keyed on MTIME, so a file nobody has touched keeps returning
# whatever verdict was written for it, however old. Touching the mtime made the
# cached run agree with the uncached one, which is the control that settles it.
# Two things follow. The failure direction is the dangerous one, a false CLEAN,
# and it is silent by construction: the check's pass IS empty output, so there
# is nothing to notice. And the pre-commit hook does not cover the gap either,
# because it lints STAGED files only, so a file that goes wrong and is then
# never staged again is checked by nothing until someone runs this uncached.
python -m ruff check --no-cache src scripts tests

# Docker - always `docker compose exec <service>`, never `docker exec <container_name>`
docker compose up -d timescaledb nats rithmic-bridge   # dev infra only
docker compose up -d                                   # full stack
docker compose exec booksmart python /app/scripts/<script>.py
docker compose logs --tail 200 booksmart rithmic-bridge

# Rithmic bridge (.NET 8 + xUnit)
# NEITHER OF THESE TWO RUNS ON THIS HOST. Measured 2026-08-20: `dotnet --list-sdks`
# returns EMPTY at exit 0, and only the RUNTIME is installed (Microsoft.NETCore.App
# 8.0.19 and 8.0.21). The error is "No .NET SDKs were found", which reads like a PATH
# problem and is not one. Use the SDK image the bridge Dockerfile already names:
#   docker run --rm -v <repo>:/src -w /src/services/rithmic-bridge \
#       mcr.microsoft.com/dotnet/sdk:8.0 dotnet test
# That costs the same order of host memory as a deploy build, so read `Memory\Available
# MBytes` and the commit limit first and do not start it on a starved host: a build is
# what bounced the Docker engine mid-RTH on 2026-08-18.
# Note the test project is NOT in the image build - the Dockerfile copies `src/` alone -
# so the deploy compiles the bridge and never runs its xUnit suite.
dotnet build services/rithmic-bridge
dotnet test services/rithmic-bridge

# Frontend (only if working on the dashboard) - the directory is `frontend/`, NOT `client/`
cd frontend && npm install && npm run dev   # Vite :5173
cd frontend && npm run check:no-legacy-client   # gate: fails on any surviving `client/` reference
```

Manual brief trigger (host PowerShell):

```powershell
Set-Content -Path "D:\booksmart-data\runtime_triggers\brief_now.txt" -Value "smoke $(Get-Date -Format o)" -NoNewline
```

`FEED_MODE` valid values: `synthetic | replay | nats` (defined as `FeedMode` enum in `src/booksmart/config.py`). There is no `rithmic` mode - Rithmic data arrives via `nats` mode through the bridge.

---

## Conventions

- **Telegram-first delivery.** Single supergroup, `-1004419477368`, and it is the only Telegram group that exists.
  ⚠️ **The rest of this bullet used to read "Thread IDs configured via `TELEGRAM_*_THREAD_ID` env vars. Three threads accept inbound input (Large Trades, Liquidity, Key Levels)". Both halves are wrong, corrected 2026-08-22 against the profiles and a screenshot of the live group.**
  - **Thread ids are NOT in the environment.** `.env.prod` sets no `TELEGRAM_*_THREAD_ID` at all, and its own line 136 says so: topic routing lives in the SessionProfile YAMLs. The map is `config/profiles/{gc,es-draft,nq-draft}.yaml` under `delivery.threads`, which puts it on the **`config/` live bind mount** rather than behind a container recreate. A routing change is therefore live-on-next-read and cached in every already-running process, the opposite hazard to the `.env.prod` one.
  - **`delivery.threads` is a WHITELIST, not a lookup.** `products/profiles.py` defines 16 delivery categories (15 until `monitoring_critical` landed on 2026-09-01), and a category absent from a profile's map is suppressed at the bot's send choke point. Every profile whitelists exactly four: `briefs`, `signals`, `news`, `monitoring`. The live group carries the eight topics that implies and no others: a Briefs and a Signals topic for each of GC, ES and NQ, then a shared News topic and a shared Monitoring topic. ⚠️ **`monitoring_critical` is the exception to that suppression rule and must stay one**: it routes CRITICALs to topic 24088, and the bot FALLS BACK to the monitoring topic when it is unset rather than suppressing, because a page nobody receives is the one failure this whole path exists to prevent. ⚠️ **Adding a category is a DEPLOY-ORDERING hazard, not a code change**: `_parse_delivery` raises on an unknown thread category, `config/` is a live bind mount and a watchdog restarts processes, so a profile YAML naming a category the deployed image does not know crash-loops all three products on their next process start.
  - **Measured map:** GC signals 14, briefs 12; ES signals 4, briefs 2; NQ signals 10, briefs 8; news 6 and monitoring 1 shared. NQ's 10 matches the live topic link `t.me/c/4419477368/10`.
  - **The other eleven categories are residue from the older GC-parity topology**, `signals_staging` among them, and that one is why the "staging signals thread 78468" named in a `config.py` comment must not be built on: its env id is unset **and** it is absent from every whitelist, so it fails twice. The inbound-input handlers are residue of the same vintage. They still exist at `telegram/bot.py:420-474` on constructor defaults (`large_trades_thread_id` 1039, `key_levels_thread_id` 2350, `liquidity_thread_id` 1037), but no such topic exists, so `_is_matching_thread` never matches and the path is unreachable. Pre-existing dead code: mention it, do not delete it.
- **No emoji in code files. Operator ruling 2026-08-16, with one exception the operator stated
  twice.** No warning glyph, no check mark, no stop sign, in a comment, a docstring, a log message,
  a `print`, a test name or a commit message. The habit came from this file and from the plans under
  `docs/` and `tasks/`, where emoji **are** allowed and stay: the ruling is "you can put them in
  docs but not in code". So `⚠️` in a docstring becomes plain emphasis, and the sentence carries the
  warning on its own, which it has to anyway for anyone reading in a terminal or a diff.
  **The exception is Telegram, and it is content rather than decoration**: the glyphs in
  `src/booksmart/telegram/formatters.py` are the message the trader reads on their phone, one of
  them fixed by the operator ruling of 2026-07-26, and `tests/test_telegram_formatters.py` asserts
  on them. Both files keep every glyph. The same test applies anywhere else it comes up: an emoji
  that RENDERS TO A USER is product output; an emoji an agent wrote to make a comment louder is what
  this rule removes. Swept once on 2026-08-16 across `.py`, `.ts`, `.tsx`, `.ps1`, `.yaml`, `.sql`
  and the rest: fourteen files carried one, and the only two left standing are the Telegram pair.
- **A comment carries the non-obvious why. It is NOT the record of how the code came to be.
  Operator ruling 2026-08-26, on a recommendation of mine that the operator took.** Measured that
  day across `src`, `scripts` and `tests`: comments and docstrings are 53,787 of 252,665 Python
  lines (21.3%), and **16,210 of those sit in comment blocks of 4+ lines or docstrings of 20+
  lines**. Every one was authored inside the two months this repo has existed, and 52% of it in the
  three weeks to 2026-08-26, so it is a trend and not a baseline. **The diagnostic half: 49% of it
  is not a comment at all.** 7,928 lines carry a `Dnnn`, a date or a measurement word, which makes
  them a decision log, an incident narrative or a calibration derivation transcribed inline instead
  of cited. `monitoring/service.py` carried 26 comment lines against a five-line dict while citing
  the D-number that already held the same content.

  **The rule:**
  1. Default to no comment. Prefer a better name, a named constant, an extracted function. A
     comment that restates the code is deleted.
  2. Comment the why that is not derivable locally, in one or two lines: a constraint not visible
     here, an ordering that looks wrong and is not, a workaround for someone else's bug.
  3. A calibrated number gets one line and a pointer:
     `# 180s: 2.15x the worst self-recovering spike (D351).`
  4. **The record goes to the record**, meaning `docs/work-inventory.md` for a `Dnnn`,
     `docs/market-dynamics-ledger.md` for a market fact, `tasks/lessons.md` for how to work. The
     comment cites the identifier and stops. ⚠️ **If the record does not exist yet, WRITE IT in the
     same commit.** That clause is load-bearing and went in before the rule shipped: without it the
     cheapest way to satisfy this bullet is to delete the knowledge, which is the opposite failure
     and the one every other durability rule in this file exists to prevent.
  5. A docstring is a one-line summary, then `Args` / `Returns` / `Raises` only where they are not
     obvious from the signature. No history, no review log.
  6. In tests the NAME carries the intent. A test needing a paragraph to say what it pins needs a
     better name, or the paragraph belongs in the plan that asked for it.
  7. **Budgets, because a rule with no number is not enforceable: a comment block caps at 3
     consecutive lines, a docstring at 15**, and past 10 comment lines added NET of what it deletes,
     a diff's comment share caps at 50%. Over any of the three, the site carries
     `# budget: <one-line reason>`, so the
     exception is visible in review rather than silent. **Only a line of CODE ends a block**; blank
     lines do not, so two comment paragraphs with nothing between them are one block of both.

  **Why those numbers.** Three lines is about 45 usable words, which is two full sentences of why.
  Fifteen rather than ten for docstrings because a Google-style `Args:` block for a five-argument
  function is legitimately 10 to 12 lines, and a cap that fights correct docstrings only teaches you
  to reach for the pragma. The share is a BACKSTOP rather than an instrument: the only thing it sees
  that the other two cannot is many individually legal regions adding up, such as ten functions each
  carrying a lawful 15-line docstring. 50% sits in the widest gap in the measured distribution of
  the last 23 commits with Python changes, which runs 59.0% then 45.8%.

  ⚠️ **The floor reads the NET and the ratio reads the ADDED side, and that split is load-bearing.**
  It was added 2026-08-26, after the gate refused the cleanup it exists to drive: a change that
  deletes 110 comment lines and adds 14 as a pointer is 100% comment by the added side alone, which
  is the exact shape of every wave-2 commit. The net gates whether the change adds commentary at
  all; the ratio still reads the added side, because a deletion somewhere else does not make the
  added prose less prose. Red first at `d566f9af`, and six mutants applied with all six killed. The one
  that survived its first pass needed a diff whose EARLIER hunk shifted the numbering, since a
  single-hunk diff starts at the same line on both sides and hides a header read off the wrong half.

  ⚠️ **Two things this bullet said before the gate was built were WRONG, and both are worth keeping
  visible because they are the same error twice.** First, the share was 30%, calibrated as
  "`cebca0e5` at 70.3% caught, `c822e7c2` at 9.3% passes, 60-commit baseline 3.9%". Those figures
  counted comment TOKENS and not docstrings, which is not what the gate scores; measured with the
  gate itself the same corpus has a **34.5% median**, and 30% would have refused **16 of the last 23
  commits**. Second, the share was justified as covering an evasion, on the claim that a blank line
  resets a comment block. That was true only of the first implementation, and the direct fix was to
  stop blank lines ending a block at all. **Both were premises asserted from a side measurement
  rather than from the instrument that would enforce them**, which is the failure `diagnose` Phase 1
  and "no claim without a command" both exist to stop.

  **Not governed:** `# type: ignore`, `# noqa`, pragmas, licence headers, and everything under
  `docs/` and `tasks/`, which keep their prose exactly as it is. That is the same split the no-emoji
  ruling above draws, and for the same reason.

  🔑 **The gate is `scripts/comment_budget.py`, wired into `scripts/hooks/pre-commit`, and it scores
  ADDED lines only**, so touching one line of a legacy block passes while writing a new essay fails.
  Forward-only by construction, which is the property that makes `vale_changed.py` return 3 alerts
  where bare Vale returns 196 on the same file set. Thresholds, cleanup waves, and the full
  measurement: **D429** and `tasks/comment-budget-2026-08-26.md`.
- **`structlog` JSON logging** when `LOG_FORMAT=json`. Use stable event keys (for example, `logger.info("bridge.heartbeat", rtt_ms=...)`), not f-string concatenation.
- **`asyncio_mode = "auto"`** in `pyproject.toml` - async test functions do not need `@pytest.mark.asyncio`.
- **No active CI.** `.github/workflows/` does not exist. Lint and test locally before committing.
  One half of that is now a gate rather than a habit: `scripts/hooks/pre-commit` refuses a commit
  whose STAGED Python fails ruff, installed with `git config core.hooksPath scripts/hooks` (tracked
  directory, one config line per clone, no dependency). It exists because two files were committed
  with unsorted imports on 2026-08-05 while this very rule was in the file. It is staged-scoped on
  purpose, because two sessions share this working tree and a whole-tree check would block clean
  commits on the other session's in-progress edits. **The tests are still yours to run**: the hook
  does not run pytest, and `--no-verify` is not an answer to a hook that fires.
- **Commit messages are written, not pasted.** The standard is Chris Beams' seven rules,
  <https://cbea.ms/git-commit/>, adopted 2026-08-12 after the operator read the history as terminal
  summary lines moved into git unchanged. The count agreed: 91 of the last 100 subjects ran past 50
  characters and 26 past 72. `scripts/hooks/commit-msg` gates the mechanical half, in the same
  tracked hook directory as `pre-commit`, so it needs no install step of its own. Subject at 72,
  summary after the prefix at 50, blank line before the body, no trailing period, body wrapped at
  72, no em dash or prose double hyphen, no AI attribution footer. **Rule 3 is deviated from on
  purpose**: this repo's conventional-commit prefix (`docs(t1):`, `fix(chart):`) stays and the
  summary after it stays lowercase, so do not start capitalizing subjects. The prefix `type` is not
  whitelisted, because the history's own set includes `tasks`, `tooling`, `frontend` and `hooks`.
  Mood and the what-and-why of the body are NOT checked, deliberately: a heuristic that fires on a
  good message teaches you to reach for `--no-verify`. A comma or an `and` in a subject usually
  means two commits. Reasoning in `scripts/hooks/commit_msg_check.py` and `tasks/lessons.md`.
- **`Dnnn` numbers are allocated in `docs/work-inventory.md` and nowhere else.** D241, 2026-08-14.
  Grep that one file for the highest `**Dnnn**`, take the next, and commit the append path-scoped
  straight away, which shrinks the race to seconds. A sprint or plan document that needs a decision
  visible in context cites the number, or carries its own local identifiers until close, the way
  `docs/vp-dp-sprint-plan.md` uses `VD1` to `VD14` and `docs/work-inventory-ui-2026-07-26.md` uses
  `U1` to `U18` plus `D-U1` to `D-U23`. Allocate immediately before the `Edit`, not at the start of
  the task. ⚠️ **This example used to name `Snn` as that document's local namespace, corrected
  2026-08-15, and getting it wrong here was the more dangerous direction.** `Snn` is
  `docs/bug-register-2026-07-24.md`'s namespace and runs to at least S51 there; the UI inventory
  only *cites* it (S43, S46, S47, S49, S52). An agent reading the old sentence would have allocated
  a fresh `Snn` in the UI inventory, which is a second allocator on a shared counter, which is
  exactly the failure the next paragraph exists to prevent.
  ⚠️ **This replaces the old "grep all three files" rule; do not restore it.** That rule failed:
  `docs/tape-svi-sprint-2026-08-06.md` was a second allocator drawing from the same counter, which
  produced **D170, D193, and D194 in both files with different content**, and it was still allocating
  on 2026-08-13 (D217, D218). It is now closed to new numbers by a notice above its own table.
  `docs/ui-polish-sprint-2026-08-06.md` never owned a row; its single `**D173**` is a citation.
  ⚠️ **That count read "D193 and D194" until 2026-08-26 and was an undercount; re-measured as a set
  intersection, the overlap is D169, D170, D171, D193, and D194.** D169 and D171 are the same
  decision restated, so they are duplicated text; **D170 is a third genuine collision** and was
  missed because the sprint file split into its own D170 and D171 what this file recorded as one
  D171. 🔑 **And the bigger half is not the overlap at all: 24 numbers, D195 to D218, have a row
  ONLY in the sprint file**, so a citation to any of them returns nothing from the allocator this
  bullet sends you to, with no hint that a second table still holds the row. **D217 is the worked
  example**: `docs/work-inventory.md` and this file both cite it for the OIC removal, while the
  sprint file's `**D217**` row is about live-trades skip log strings and that file mentions OIC
  nowhere. The OIC removal has no `Dnnn` row at all; its record is the bullet at
  `docs/work-inventory.md:2206`. Measured and ruled in **D431**.
  **The duplicates stay**, because renumbering a shipped decision breaks every reference to it;
  they are a known defect in the record, not a cleanup task. The reason any of this bites rather
  than being a tidiness point is that two sessions share this working tree with no branches, so
  both append to the same table and neither is warned; on 2026-08-13 a nine-number block was
  claimed by the other session inside a single turn.
- **Async-first.** Wrap sync I/O with `asyncio.to_thread()`. Never block the event loop.
- **No second Rithmic path.** All live Rithmic discovery/subscription goes through `rithmic.command` to the C# bridge. No direct WSS/Protobuf from Python.

---

## Test layout quirks

- ⚠️ **Every test carries a SIZE and the timeout that goes with it, applied by a collection hook in `tests/conftest.py`. D497, 2026-09-02.** Size says what a test may **touch**, not how much it covers, and it is Google's taxonomy from *Test Sizes* (2010-12-13). **small** is one process, memory and the source tree, with **no socket, no subprocess, no sleep, no database and no wall clock**; **medium** is localhost; **large** needs a running stack. Budgets are 30 s, 300 s, and 900 s.
  - ⚠️ **That definition of `small` is a rule for tests written from 2026-09-02, NOT a description of the existing suite, and nothing verifies any of the four prohibitions.** `pytest-socket` was deferred, the hygiene gate is forward-only over added lines, and a 30 s budget cannot see a 0.1 s sleep. Measured on the tree the taxonomy landed on: **72 nonzero `asyncio.sleep()` calls sit in tests classified small**, plus a `time.sleep(0.1)` at `tests/test_monitoring.py:979`, and the slowest small test in the suite is `TestMonitoringService::test_options_cold_reopen_never_alerts` at **7.93 s**, which is not a test that touches only memory. So a size marker is a **claim by the author**, enforced only for the sleep half and only on lines a commit adds. Do not reason from "this test is small" to "this test opens no socket".
  - **The directory sets the default and unmarked means small.** `tests/integration` is medium, `tests/e2e` is large, everything else is small. An explicit `@pytest.mark.{small,medium,large}` beats the directory, because the default is a default and not a ceiling. Declaring two sizes **raises**, rather than silently picking one and making the budget a coin flip.
  - **`--strict-markers` is on and the three markers are registered in `pyproject.toml`.** A typo in a size is now a collection error. Without it, `@pytest.mark.smal` was a warning and the test quietly fell through to the directory default.
  - 🔑 **The point of the timeout is that the taxonomy is otherwise a wish.** It paid for itself on its first run: `test_on_instrument_change_flushes_clears_resubscribes_reseeds` had been taking **122.43 s** as a "unit" test, because its 2023-dated fixture bars read as a three-year gap against a live clock, so the reseed took the heal branch and waited out a real `HistoricalBarFetcher` request timeout over the fake NATS. It was green the whole time and nothing else would ever have reported it. `ac48fc24`, now 0.01 s.
  - **A hand-written `@pytest.mark.timeout` survives the hook**, but only at CLASS level or above. A function-level one sits ahead of the hook's appended marker in `own_markers` and wins whatever the hook does, so an arm written that way passes even when the guard is deleted. That mutant survived its first pass; the test is written at class level for exactly this reason.
- **`scripts/test_hygiene.py` refuses added test lines that sleep or assert on private state**, off `scripts/hooks/pre-commit`, forward-only over ADDED lines under `tests/` only. Two rules: a **nonzero literal** `sleep()` is refused while a zero-argument scheduler yield passes, and an `assert` that reads another object's `_private` attribute is refused. **Private state may ARRANGE, never ASSERT** - the arrange breaks loudly at the point of the change, the assert breaks on a refactor that changed no behaviour. Exempt, each on a reason rather than a fudge: `self` and `cls` (a test's own helper couples the test to nothing), namedtuple's `_asdict`/`_replace`/`_fields`/`_make`/`_field_defaults` (documented public API), dunders, the assert **message** (diagnostics, not a claim), and a **computed** duration (firing on `sleep(interval)` would teach everyone to reach for the pragma). Where the exception is real, write `# hygiene: <reason>` on the line or above the statement. Calibrated over the 30 commits to `2234ba3a`: one trips, both findings true positives. D497.
- ⚠️ **~~`tests/conftest.py` provides only an `event_bus` fixture.~~ FALSE since the initial commit, corrected 2026-08-20. It provides THREE, and the two it omits are the two you would actually go looking for.** Same shape as the `RITHMIC_ROOT_SYMBOL` correction above and the same commit, `a8bfc43`: the sentence and all three fixtures shipped together.
  - **`_isolate_environ`, and it is `autouse=True`,** so it runs around every test in the suite whether you ask for it or not. It snapshots and restores `os.environ`, because anything calling `load_dotenv()` leaks into the shared process environment and a leaked `RITHMIC_INSTRUMENTS` or `NATS_INSTRUMENTS` steers `ActiveInstrumentProvider` onto its env-fallback tier, which used to poison the instrument-routing tests when they ran later in the full suite. **A test that sets an env var and expects it to survive into the next test will not**, and nothing at the call site says so.
  - **`bd_session`** initialises the whole `booksmart_data` store on in-memory SQLite, creates every table in that schema, yields the module, and disposes the engine. This is precisely the fixture a `booksmart_data` test needs, and the old sentence sent whoever needed it to `tests/integration/conftest.py` or to writing their own.
  - **`event_bus`**, as the old sentence said.

  Most indicator/feed fixtures do still live in `tests/integration/conftest.py`, which carries five.
- `tests/integration/` may require a running NATS - read the test header before assuming pure-unit.
- `tests/fixtures/gc_options_chain.json` is the canonical GC options chain fixture. There are no non-GC equivalents yet.
- `tests/e2e/` runs against the full stack via `scripts/e2e_*` helpers - typically live-only, expect to skip locally.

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

---