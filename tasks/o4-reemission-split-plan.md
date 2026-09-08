# Plan: O4 re-emission split (record and do not send)

**Revision 2**, 2026-09-08. Planner: `opus-planner` at `max`. Brief:
`tasks/o4-revision-brief.md`. Implementer: `opencode/muse-spark-1.3-contributor-free` at
`--variant xhigh`, in its own git worktree.

Rev 1 (`fable-planner` at `xhigh`) is **superseded, not deleted**: read it with
`git show fc68947d:tasks/o4-reemission-split-plan.md`. It was rejected by two blind review legs and
by the adjudication, and this revision answers all three:

| document | verdict |
|---|---|
| `docs/o4-plan-review-codex-2026-09-08.md` | REJECT, 5 blockers, 7 majors |
| `docs/o4-plan-review-fable-2026-09-08.md` | REJECT, 2 blockers, 5 majors |
| `docs/o4-plan-review-adjudication-2026-09-08.md` | section 6 is the ordered revision list |

⚠️ **Every line number in those three reports resolves against `fc68947d`, and against nothing
else.** To read one, run `git show fc68947d:<path>` rather than opening the working copy, which has
moved. ⚠️ **Every anchor in THIS file is an identifier first and a line number second.** Line
numbers here were re-checked on 2026-09-08, but this repo's line drift is non-uniform, so some are
exact and some are hundreds out, which is worse than uniform drift because a wrong one does not feel
wrong. **Locate every anchor with the `grep` command the step gives you. Never by the number.**

### What changed in rev 2

1. **All four open operator checkpoints are closed** (box below), so no step waits on a ruling and
   §4 carries no checkpoint step. Adjudication item 9 is dissolved by that.
2. **`SignalUpdated.delivery_suppressed` is deleted from the design.** O4-7 now reads the tracked
   signal dict at ping time through a new `AIOrchestrator.get_tracked_signal`. This closes the Codex
   leg's blocker **B2** (a real lifecycle race the adjudication carried only implicitly), removes
   three `orchestrator.py` edits, removes the `core/types.py` change, and **dissolves by construction
   the T5 contradiction that was adjudication item 2**.
3. **The first-loop bound is 660.0 s**, not 603.0 s. Adjudication item 4, decided. The same item's
   second half is in too: **step 13 now carries a cohort-share check with a band and a branch per
   outcome** (40.3% calibrated, 30.0% to 50.0% band, S11 outside it), so a silent collapse surfaces
   in days rather than at the next full review.
4. **The premises table is rebuilt**: one row, one claim, one label, one piece of evidence. Every
   inference is split off the measurement it came from. Adjudication item 8. ⚠️ **Rev 1's table is
   NOT deleted; it is quarantined under `## 2Z` with its wrong rows marked**, because its `Pnn`
   numbers collide with §2's and mean different things. Cite §2, never §2Z.
5. **§0 is new and is the implementer contract**: anchors, do-not-touch, STOP, the four pre-commit
   gates, and the ten rules the steps are written to. Read it before §1.
6. Code and tests in §4 are **written out in full**, ready to paste, because the implementer is
   weaker than Opus 5 at `high` and its one measured failure was on exactly this axis: reading the
   codebase rather than the brief.
7. **§4 is 14 steps, 0 to 13.** Step 0 is new: a no-commit STOP gate that re-runs O4-2's falsifier
   against the live table before any code is written, so a bound whose premise has expired stops the
   task instead of shipping.
8. **§5 states the escalation explicitly**: implementation runs at `xhigh`, because this is the live
   emission path. It also names, for the first time, that the rollback flag is **not** a live kill
   switch.

### The adjudication's ten items, and where each one landed

`docs/o4-plan-review-adjudication-2026-09-08.md` §6 is the revision list. Each row names the place in
this file that closes it, so a reviewer can check the claim rather than take it.

| # | what it asked for | where it landed here |
|---|---|---|
| 1 | rewrite P16 from the measured truth, re-derive P57, O4-6 and O4-11's WebSocket bullet | §2 P42 and P43 replace it; §2Z marks rev 1's P16 **FALSE** and rev 1's P57 **first reason refuted**; the surviving reason is §2 R16; O4-6b and O4-11 re-derived |
| 2 | narrow T5 so step 3 can pass its own gate | §3 O4-5 and T5. **Also dissolved at the root**: rev 2 deletes the `SignalUpdated` field, so the string T5 forbade is never written |
| 3 | add the `reemission_*` keys to `_PASSTHROUGH_KEYS`, with the key-dropped mutant | §3 O4-6, step 4f, mutant M11, test T8. ⚠️ **The item's own premise is corrected**: only the two *full* paths read the tuple (§2 P39, R6) |
| 4 | decide the bound | §3 O4-2: **660.0 s**, mine, with P67 to P69 and the falsifier run twice (steps 0c and 8). Second half: step 13's cohort-share band, S11 |
| 5 | replace the `agree.sql` citations with the probes; the SQL lives in `scripts/sql/` | §2 P70 carries the probe and its output with the leg that ran it; step 8a rewrites `scripts/sql/signal_directive_lag.sql` in place |
| 6 | step 12 gains the `unknown` criterion and the log grep; the weekly SQL moves to left joins | step 12 criteria 3 and 4; STOP S10; step 8a's SQL |
| 7 | T4 arranges `broadcast_low=True`; T1 and T3 build directive rows directly; sizes declared honestly | §3's test table: T4 arm 3, T0/T1/T3 build `StagingMechDirectiveModel` rows directly (P52, P53), and §0.3 plus the `size` column declare every size |
| 8 | rebuild the premises table, one claim to a row | §2, P1 to P87 and R1 to R16, with rev 1's table quarantined at §2Z rather than deleted |
| 9 | move or split the O4-7 checkpoint | **dissolved** by ruling 3. O4-7 is an ordinary red/green pair, red at step 5a; green at 6a and 6d |
| 10 | step 1's prefactor verify must be able to see the move | step 1's verify gains three checks the green suite cannot make: two `Select-String` counts with expected values, and an `ast` one-liner returning `defs 1 calls 1`, each with a table saying what a wrong answer means |

### The four rulings, closed 2026-09-08

**All four landed on this plan's own recommendation. Under D298 they are decisions I recommended and
they stay mine; they are not to be written up as the operator's choices.**

| # | ruling | where it lands |
|---|---|---|
| 1 | **O4-8: the trader is told nothing.** Option (a) as recommended. The `logger.info` line stays. | O4-8; the log line is written at step 6c |
| 2 | **O4-8b, NEW: withheld rows stay as input to the next signal-generation evaluation, as their own cohort.** Already true of the code. This plan pins it, it does not build it. | O4-8b; test T7 at step 2; §2 P34, P45, P46 |
| 3 | **O4-7: no lifecycle pings for a withheld signal.** As recommended. An ordinary build step now, with its own red/green pair. | O4-7; red at step 5a; green at step 6a and 6d |
| 4 | **The dashboard keeps showing withheld signals.** O4's scope is therefore "not delivered on **Telegram**". A deliberate, reasoned scope exemption, not a closed frame. | O4-6b and O4-11; reason row R16 |

```
STATUS: complete
LAST UPDATED: the whole file is rev 2 and on disk. In order: the rev 2 header, the ten-item
              adjudication map, the four-rulings box, `## 0. The implementer contract` (0.1 to
              0.7), `## 1. Goal and success criteria` (six criteria),
              `## 2. Premises` (2.1 to 2.8, P1-P87 and R1-R16),
              `## 2Z` (rev 1's premises table, quarantined and marked, nothing deleted),
              `## 3. Decisions` (O4-1 to O4-13, including the new O4-6b and O4-8b, the test table
              T0-T8 and the thirteen-mutant table), `## 4. Steps` (steps 0 to 13, every code block
              and every test written out in full), `## 5. Risks and escalation` (5.1 to 5.4,
              including STOP S1-S11), and `## Working notes` (W2.1 to W2.7 for this leg, then W1
              holding every earlier leg's material unchanged).
TOOLS: this planning leg has NO SHELL. Its tools are Glob, Grep, Read, Write, Edit, WebFetch,
       WebSearch. Every anchor here was located with Grep and opened with Read. No command in this
       file was run by the planner. Every command in this file is an instruction for the
       IMPLEMENTER.
DONE: nothing committed. Planning legs do not commit; the orchestrating session commits this file.
      Rev 1 is recoverable whole at `git show fc68947d:tasks/o4-reemission-split-plan.md`.
NEXT: the orchestrating session commits this file path-scoped
      (`git commit -- tasks/o4-reemission-split-plan.md`), then dispatches
      `opencode/muse-spark-1.3-contributor-free` at `--variant xhigh` in its own worktree, told to
      read §0 whole before touching anything and to begin at §4 step 0. **Step 0 is a no-commit
      STOP gate**: if its falsifier band is non-empty the task stops there and the bound comes back
      to the operator (S1), so nothing is committed before that check has passed.
DECIDED: the four rulings above; the first-loop bound is 660.0 s (O4-2); the step 13 cohort-share
         band is 30.0% to 50.0% around a 40.3% calibration share (P86, P87, S11); O4-7 is
         implemented as a tracked-dict read through a new `AIOrchestrator.get_tracked_signal` and
         NOT as a new `SignalUpdated` field; `_PASSTHROUGH_KEYS` in `websocket/serializers.py`
         gains the three `reemission_*` keys; `normalize_signal_summary` is deliberately left alone
         and gets a control arm that fails if somebody adds it; no frontend file is edited; §4 is
         14 steps, 0 to 13, with step 0 a no-commit STOP gate that re-runs O4-2's falsifier before
         any code is written.
OPEN: nothing in the plan. Three things are deferred INTO the plan by design and are not gaps in
      it: the `Dnnn` number is allocated in `docs/work-inventory.md` at step 10 and nowhere
      earlier; P67, P68 and P70 are measurements this leg could not re-run and are re-run by steps
      0c, 8 and 13; and whether `docs/golden-config-provenance.md` is un-ignored is settled by the
      `git check-ignore -v` at step 4e, which gives both branches.
```

## 0. The implementer contract

**Read this whole section before step 1, and re-read §0.6 before every step.** Everything in it is a
fact about this repo that is not derivable from the code you are editing.

### 0.1 Environment: six things that cost an hour each if you guess

1. **`PYTHONPATH=src` is mandatory on every pytest run.** The editable install on this host resolves
   `booksmart` to a *different repository*, so without it you are testing another tree and a red
   suite is not necessarily yours. PowerShell: `$env:PYTHONPATH="src"`.
2. **`--no-cache` is mandatory on every ruff run.** ruff's cache is keyed on mtime, so a file nobody
   has touched keeps returning whatever verdict was written for it, however old. Without the flag
   this gate reports clean on a tree that is not, and it does so silently.
3. ⚠️ **A clean ruff run prints NOTHING, and so does a shell that accepted your command and ran
   nothing.** This host has an intermittent fault where a shell accepts a command, executes nothing,
   and reports success. **Before you believe any empty result, run a command whose empty output is
   impossible**: `git log --oneline -1`. If *that* comes back empty, your shell is lying to you;
   switch shells and re-run everything since your last non-empty output.
4. **You are in your own git worktree, but the parent tree is shared by other sessions.** Commit only
   the paths a step names, path-scoped: `git commit -- <paths>`. **Never `git stash`.**
5. **There is no CI.** The pre-commit hook (§0.2) and the commands you run by hand are the only
   gates that exist.
6. **`python -m pytest tests -q` deselects the `large` tier by default**, from `addopts` in
   `pyproject.toml`. That is correct and expected. Do not add `-m ""` to "fix" it.

### 0.2 The four pre-commit gates, and what satisfies each

The hook is `scripts/hooks/pre-commit`, installed once per clone with
`git config core.hooksPath scripts/hooks`. Run that command in your worktree before step 1.
⚠️ **It is four gates, not three**, and they run in this order. `--no-verify` is never the answer.

| # | gate | what it refuses | what satisfies it |
|---|---|---|---|
| 1 | `scripts/check_encoding.py`, over **every** staged path | a tracked file read as cp1252 and written back as UTF-8, which turns each non-ASCII character into a multi-character run | write files as UTF-8. If it fires on a file you did not intend to change, you have mangled it; restore it with `git checkout -- <path>` and redo the edit |
| 2 | ruff over staged Python | any lint, `I001` unsorted imports most often | `python -m ruff check --fix <files>` then re-stage. Put new imports in the existing alphabetical block |
| 3 | `scripts/comment_budget.py`, **added lines only** | a comment block over **3 consecutive lines**; a docstring over **15**; and past **10 net added comment lines**, an added-comment share over **50%** | keep every comment to at most 3 lines. ⚠️ **Only a line of CODE ends a block; a blank line does not**, so two three-line comment paragraphs separated by a blank line are one six-line block and will be refused. Where an exception is real, write `# budget: <one-line reason>` at the site |
| 4 | `scripts/test_hygiene.py`, **added lines under `tests/` only** | a **nonzero literal** `sleep()`; an `assert` that reads another object's `_private` attribute | never sleep in a test. **Private state may ARRANGE, never ASSERT**: `orch._active_signals["s1"] = {...}` in the arrange is fine and is used by the existing suite, but assert through a public seam (`orch.get_active_signals()`, a return value, a recorder, a persisted row). Where an exception is real, write `# hygiene: <reason>` on the line |

### 0.3 Test sizes

Every test carries a size and the collection hook in `tests/conftest.py` applies the matching
timeout. **Unmarked means small, and small gets 30 s.** `tests/integration` defaults to medium,
`tests/e2e` to large, everything else to small. An explicit `@pytest.mark.{small,medium,large}`
beats the directory default; declaring two sizes raises.

- **small**: one process, memory, and the source tree. No socket, no subprocess, no sleep, no
  database, no wall clock.
- **medium**: localhost, and may use a database, a file, or a subprocess.
- **large**: needs a running stack.

🔑 **`bd_session` is a database, so any test using it is `medium` and must say so.** This plan marks
them for you; do not remove a marker. `--strict-markers` is on, so a typo in a size is a collection
error rather than a warning.

### 0.4 The ten rules these steps are written to

They are stated so you can check the plan as you go. **If a step breaks one of them, that is a
defect in the plan and it goes to §0.6 STOP, not to your judgement.**

1. Every step names the file, the anchor identifier, and a `grep` command that finds it.
2. Every new function, test or fixture names an existing sibling to mirror, by identifier.
3. New code is written out in full, ready to paste.
4. Tests are written out in full.
5. The expected red is stated: which assertion fails and what it prints.
6. Every verify is one pasteable command with its expected output. Where a pass is empty output the
   step says so explicitly.
7. **No step contains a decision.** Any "if X" carries the command that determines X and the action
   for both branches.
8. One commit per step, with the exact commit message written out.
9. §0.5 and §0.6 are explicit.
10. §0.2 names the gates.

### 0.5 Do not touch

Nothing in this list is part of O4. Touching one is a defect even if the suite stays green.

- `src/booksmart/feeds/base.py` and any `BaseFeed` / `BaseOptionsFeed` interface.
- `services/rithmic-bridge/` and anything that would open a Rithmic connection from Python.
- `.env.prod`, `.env.staging`, `.env.example`. **Never open, read, copy or back up `.env.prod`.**
- `alembic/` and `alembic.ini`. **This task adds no migration and needs none.**
- `config/` and `skills/`. Both are live bind mounts into the running production containers: an edit
  under either is inside production the instant it is saved; no build and no restart stand in front
  of it.
- `frontend/` and `frontend/dist`. **Never run a bare `npm run build`**; it writes straight into the
  live mount the public TLS edge serves. O4 changes nothing in the dashboard (ruling 4).
- `scripts/docker_autoheal.ps1`, `scripts/pg_backup.ps1`, `deploy/Caddyfile`.
- `src/booksmart/ai/orchestrator.py` **except** the one new accessor `get_tracked_signal`, added at
  step 6a. In particular do not edit `generate_signal`, the cooldown block, or any `SignalUpdated(`
  construction site. That single accessor is this file's only change in the whole plan.
- The regeneration path for `tests/fixtures/golden_config_gc.json`. That fixture is write-once: add
  the one key by hand.
- Any existing test's **assert**. Following a moved symbol is fine; changing what a test claims is a
  STOP.

### 0.6 Stop conditions

Stop, write what you found into this file's STATUS block under `OPEN`, and hand back. Do not work
around any of these.

1. **An anchor does not resolve.** A `grep` in a step returns no match, or returns a match whose
   surrounding code does not look like what the step quotes.
2. **A test was already failing before you started.** Run the full suite first, at step 0, and
   record the count.
3. **The prefactor in step 1 forces an edit to an existing test's ASSERT.** That is a change-detector
   finding under this repo's doctrine and it is reported, not fixed.
4. **A second `return signal` path exists in `generate_signal` that does not pass through the
   `self._active_signals[signal["id"]] = signal` line.** P1 and P2 say there is none. If you find
   one, O4-1's whole argument fails and no code gets written.
5. Anything that would need a change to `BaseFeed`, `BaseOptionsFeed`, `.env`, or a Rithmic path in
   Python.
6. **A peer commit has changed `save_signal`, `check_signal_levels`, `_signal_update_broadcast_suppressed`
   or `_low_tier_broadcast_suppressed`** between the state this plan was anchored on and your run.
   Re-read the function and check the plan's quoted text still matches before editing.
7. **You are about to delete implemented logic that is not yours.**

### 0.7 Commit discipline

`scripts/hooks/commit-msg` gates the mechanical half. Every message in §4 is written out and already
passes it. If you write your own: subject at most 72 characters, the summary after the
`type(scope):` prefix at most 50, lowercase after the prefix, a blank line before the body, body
wrapped at 72, no trailing period, **no em dash and no double hyphen**, no AI attribution footer and
no `Co-Authored-By`. **No emoji in code, in tests, or in a commit message.** Emoji in this plan
document are fine and this repo uses them.

## 1. Goal and success criteria

Implement D517: a mech signal emitted on the first signal-loop after its directive flips is
**recorded and not sent**.

- **"Recorded"** means everything that happens to a delivered signal except the Telegram send: it is
  tracked in `_active_signals`, persisted to `booksmart_data.signals` with the whole payload,
  published on the event bus, shown in the dashboard, and scored through `signal_events`.
- **"Not sent"** means the trader's Telegram signals thread receives neither the signal card nor its
  lifecycle pings.

⚠️ **Scope, ruling 4, and it is deliberate: O4 means "not delivered on Telegram", nothing wider.**
The dashboard keeps showing withheld signals, marked. This is a reasoned scope exemption rather than
an oversight or a closed frame: the dashboard's signal pool is a research and review surface, the
row has to be there for the withheld cohort to be reviewable at all (O4-8b), and how such a row
should *render* is product text that only the operator writes. The monitoring Telegram topic is also
out of scope in the same direction, because it reaches developers rather than the trader.

**Done and verified is the conjunction of all six:**

1. `$env:PYTHONPATH="src"; python -m pytest tests -q` green, and
   `python -m ruff check --no-cache src scripts tests` clean, on a tree where each red commit in §4
   sits **ahead of** its green commit in `git log`.
2. Every mutant in §3 O4-13 applied one at a time, killed by the test named against it, and
   reverted, with `git status` clean afterwards. **M1 must be killed through the
   `MECH_POSITION_OPEN` seam, not through a read of `_active_signals`.**
3. Against the live database, the modified `scripts/sql/signal_directive_lag.sql` returns the same
   `run_start` per signal id as the unmodified one on every row of the population (**step 8's
   verify**), and no row in the population has `seconds_since_flip` in the half-open interval
   `[603.0, 660.0)`. The second half is the falsifier for O4-2's bound move; a non-empty result means
   660 s and 603 s classify different rows and the bound goes back to the operator.
   ⚠️ **The falsifier runs twice, deliberately.** **Step 0c** runs it before any code, over the
   existing `mins_since_flip` column, as the band `(10.0, 11.0]` minutes; that covers `[603, 663)` s,
   slightly wider than needed, and over-covering is the safe direction. **Step 8** re-runs it exactly
   once the `seconds_since_flip` column exists. Step 0c is the one that can stop the task.
4. After deploy, the first `first`-class emission appears as a `booksmart_data.signals` row whose
   payload carries `reemission_class="first"` and `reemission_suppressed=true`, **no** message for
   it in the product's Telegram signals thread, and a `booksmart_data.signal_events` row when its
   first level is hit.
5. The dashboard's signal list still contains that row (ruling 4), and the `SIGNAL_CREATED`
   WebSocket frame for it carries `reemission_class`.
6. The first weekly signal review after deploy (D506) reports zero rows where the rule's stored
   class disagrees with the SQL's, plus the withheld count, the `unknown` count and the **share of
   the population that is `first`**. That share is the collapse detector, and step 13 gives it a
   number rather than a judgement: the calibration share is **40.3%** (P86) and the band is
   **30.0% to 50.0%**. Outside it, stop and hand over (S11). A falling share is the dangerous
   direction, because the rule then reads as running while withholding nothing.

## 2. Premises

**One row, one claim, one label, one piece of evidence.** Every inference is split off the
measurement it was drawn from, because an inference cannot inherit a measurement's label.

**The four labels, and the fourth is deliberate.**

- **mechanism** - the code forces the claim. Evidence is a `file:line` that the rev 2 planner opened
  with `Read` on 2026-09-08. Not remembered, not carried from rev 1.
- **measured** - a command whose output is exactly the quantity claimed. Evidence is the command and
  its output. ⚠️ **The rev 2 planner had no shell and ran no query.** Every `measured` row here is
  therefore attributed in its label to the leg that ran it, and **every one of them has a step in §4
  that re-runs it**. A `measured` row you cannot re-run is not evidence you may build on.
- **observed** - a pattern over N samples, worded as "held on the N measured". Not "always".
- **derived** - a deduction, and **it carries no evidence of its own**. It is exactly as strong as
  the rows named in its evidence cell. It exists as its own label because AGENTS.md forbids an
  inference from inheriting a measurement's label, and the honest way to satisfy that is to make
  every conclusion visible as a conclusion rather than to promote it.

⚠️ **Anchors are identifiers first.** Every `file:line` below was read on 2026-09-08 against the
working tree the Working notes describe. Locate by the identifier in the claim, then check the line.

### 2.1 The emission path: `src/booksmart/ai/orchestrator.py`

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P1 | `generate_signal` tracks the signal with `self._active_signals[signal["id"]] = signal` | mechanism | `orchestrator.py:1765` | 2026-09-08 |
| P2 | `generate_signal`'s `return signal` is after that line | mechanism | `orchestrator.py:1814` | 2026-09-08 |
| P3 | **Every signal a caller receives has already been tracked**, so the caller cannot skip the insert | derived | P1 and P2: `:1765` precedes `:1814` and no `return signal` sits between them | 2026-09-08 |
| P4 | `generate_signal` publishes `SignalGenerated` after the insert | mechanism | `orchestrator.py:1768-1776` | 2026-09-08 |
| P5 | `generate_signal` records the attempt as `OUTCOME_EMITTED` with `suppressed_duplicate=False` | mechanism | `orchestrator.py:1790-1808` | 2026-09-08 |
| P6 | The same-direction cooldown records `OUTCOME_EMITTED` with `suppressed_duplicate=True` and returns `None` **before** the insert | mechanism | `orchestrator.py:1716-1742`, `return None` at `:1742` | 2026-09-08 |
| P7 | `signal["timestamp"] = datetime.now(timezone.utc).isoformat()` is set before the cooldown | mechanism | `orchestrator.py:1705` | 2026-09-08 |
| P8 | `signal["ai_provider"] = micro_result.provider` is set before the cooldown | mechanism | `orchestrator.py:1694` | 2026-09-08 |
| P9 | `_active_signals` is written at exactly two places and is never deleted, popped, or cleared | measured (rev 2 planner) | `Grep "_active_signals" src/booksmart/ai/orchestrator.py` returns 20 lines: init `:509`, writes `:1765` and `:4194`, reads `:1148 :1199 :3437 :3934 :3963 :4144`, and no `del`, `.pop` or `.clear` | 2026-09-08 |
| P10 | It therefore **grows monotonically within a process**, so a tracked dict is still reachable by id after its status changes | derived | P9 | 2026-09-08 |
| P11 | `_select_active_position` filters on status, instrument, signal type and an unhit target, and reads nothing about delivery | mechanism | `orchestrator.py:1137-1156` | 2026-09-08 |
| P12 | `_build_mech_candidate` sets `failed_gate = _MECH_POSITION_OPEN_GATE` when `_select_active_position` returns a same-side position | mechanism | `orchestrator.py:3555-3559`; the constant is `"MECH_POSITION_OPEN"` at `:215` | 2026-09-08 |
| P13 | `get_active_signals` is the public accessor over `_active_signals`, one line | mechanism | `orchestrator.py:3933-3934` | 2026-09-08 |
| P14 | A private by-id lookup on `_active_signals` already exists inside the class | mechanism | `orchestrator.py:3437`, `signal = self._active_signals.get(signal_id)` | 2026-09-08 |
| P15 | `rehydrate_active_signals` writes each persisted ACTIVE payload into `_active_signals` **verbatim** | mechanism | `orchestrator.py:4194` | 2026-09-08 |
| P16 | A payload key therefore survives a restart, and a pre-deploy ACTIVE signal is rehydrated **without** any key this plan adds | derived | P15 | 2026-09-08 |
| P17 | `src` has exactly three `SignalUpdated(` construction sites, all in `orchestrator.py`: REVERSED, STOP_HIT, TARGET_HIT | measured (rev 2 planner) | `Grep "SignalUpdated\(" src` returns `orchestrator.py:1222`, `:3990`, `:4019` and nothing else | 2026-09-08 |
| P18 | STOP_HIT and TARGET_HIT are published with `publish_sync` from inside `check_signal_levels` | mechanism | `orchestrator.py:3989-3998` and `:4018-4028`, inside `check_signal_levels` at `:3936` | 2026-09-08 |
| P19 | `check_signal_levels` iterates `self._active_signals.values()` | mechanism | `orchestrator.py:3963` | 2026-09-08 |
| P20 | It is awaited from the tick handler, once per trade second | mechanism | `main.py:6482`, guarded by `if second != last_signal_level_second:` at `:6481` | 2026-09-08 |
| P21 | **A lifecycle ping can therefore fire for a signal between its insert at `:1765` and any later mutation of that dict by the live loop.** This is the residual window R8 names | derived | P18, P19, P20, and P3 | 2026-09-08 |

### 2.2 The live loop and the two Telegram gates: `src/booksmart/main.py`

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P22 | `main()` spans the file from its `async def` to the next module-level `def`, so every name defined between them is one closure scope | measured (rev 2 planner) | `Grep "^(async )?def " src/booksmart/main.py`: `async def main()` at `:2088`, next module-level def `run()` at `:6682` | 2026-09-08 |
| P23 | `orchestrator = AIOrchestrator(` is a local of `main()` and is bound before `on_signal_update` is defined | mechanism | `main.py:3161` against `:5041`, both inside the span at P22 | 2026-09-08 |
| P24 | The live loop calls `orchestrator.generate_signal(...)` with `macro_brief_override` and `brief_producer=snapshot.producer` | mechanism | `main.py:5764-5771` | 2026-09-08 |
| P25 | The delivery block after the None-check stamps five `specialist_*` keys, saves inside `try/except`, then branches on `_low_tier_broadcast_suppressed` with `await bot.broadcast_signal(signal)` in the `else` | mechanism | `main.py:5799-5827` | 2026-09-08 |
| P26 | `_save_signal` is `save_signal`, imported locally at the top of the loop coroutine | mechanism | `main.py:5670`, `from .signals.repository import save_signal as _save_signal` | 2026-09-08 |
| P27 | `bot.broadcast_signal(` has exactly one call site in `src` | measured (rev 2 planner) | `Grep "broadcast_signal\(" src` returns two lines: the def at `telegram/bot.py:583` and the call at `main.py:5827` | 2026-09-08 |
| P28 | `_low_tier_broadcast_suppressed(signal: dict, broadcast_low: bool) -> bool` is a module-level gate that exempts a reversal and returns True only for an explicit LOW | mechanism | `main.py:805-819` | 2026-09-08 |
| P29 | `_signal_update_broadcast_suppressed(event, broadcast_low: bool) -> bool` is its lifecycle sibling and exempts REVERSED | mechanism | `main.py:822-832` | 2026-09-08 |
| P30 | `on_signal_update` returns early on that gate and otherwise calls `bot.broadcast_signal_update(event)` | mechanism | `main.py:5041-5049`, gate at `:5047` | 2026-09-08 |
| P31 | `on_signal_update` is subscribed to `SignalUpdated` | mechanism | `main.py:5107` | 2026-09-08 |
| P32 | `_persist_signal_event` writes a `signal_events` row for every `SignalUpdated` and reads nothing about delivery | mechanism | `main.py:1597-1611` | 2026-09-08 |
| P33 | It is subscribed to `SignalUpdated` **separately**, from `register_indicator_output_handlers` | mechanism | `main.py:1660`, against `main.py:5107` for the other subscriber | 2026-09-08 |
| P34 | **Outcome scoring is therefore independent of the Telegram gate**, because the gate returns inside `on_signal_update` and `_persist_signal_event` is a different subscriber | derived | P30, P32, P33 | 2026-09-08 |
| P35 | The loop's cadence is `AIConfig.signal_interval_seconds`, default 600 | mechanism | `main.py:5672`, `interval_seconds = ai_config.signal_interval_seconds`; `config.py:223` | 2026-09-08 |

### 2.3 The wire: `src/booksmart/websocket/serializers.py` and `frontend/src`

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P36 | `_PASSTHROUGH_KEYS` is a nine-key tuple that is forwarded verbatim when present and omitted when absent | mechanism | `serializers.py:386-396` | 2026-09-08 |
| P37 | `serialize_signal_generated` emits `"eventType": "SIGNAL_CREATED"` and applies the tuple | mechanism | `serializers.py:415` and `:429-431` | 2026-09-08 |
| P38 | `normalize_signal_full` applies the same tuple | mechanism | `serializers.py:555-557` | 2026-09-08 |
| P39 | ⚠️ **`normalize_signal_summary` does NOT apply the tuple.** It builds six keys and special-cases `episode_emission` alone | mechanism | `serializers.py:561-577`, the only passthrough is `if "episode_emission" in payload:` at `:575-576` | 2026-09-08 |
| P40 | P39 **refutes** the Fable leg's B1 and the adjudication's A1, both of which state that both normalizers read the tuple. Adding keys to the tuple marks the live frame and the detail path and **not** the list | derived | P36, P38, P39 | 2026-09-08 |
| P41 | `serialize_signal_updated` emits four keys only, so nothing added to `SignalUpdated` would reach the wire | mechanism | `serializers.py:445-452` | 2026-09-08 |
| P42 | ⚠️ **The frontend DOES consume the `SIGNAL_CREATED` frame.** `useSignalFeed` subscribes to it and upserts into the signal store | measured (rev 2 planner) | `Grep "SIGNAL_CREATED" frontend/src`: `features/intel/useSignalFeed.ts:121` `ds.subscribe(product, 'SIGNAL_CREATED', ...)`, plus `useGatedAttempts.ts:94`, `types/events.ts:37,255,564`, `services/ws/topics.ts:27` | 2026-09-08 |
| P43 | P42 **refutes rev 1's P16**, which read "the frontend consumes no `SignalGenerated` frame; its only signal event is `SIGNAL_UPDATED`". Every decision rev 1 rested on that premise has to be re-derived | derived | P42 | 2026-09-08 |
| P44 | The signal card reads the `normalize_signal_full` shape from the detail reply and from the live frame | mechanism | `frontend/src/features/intel/signalCard.ts:3` | 2026-09-08 |

### 2.4 Persistence: `src/booksmart/signals/repository.py` and the models

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P45 | `save_signal` stores the **whole signal dict** in the JSON `payload` column | mechanism | `repository.py:60`, `payload=signal` | 2026-09-08 |
| P46 | **A payload key therefore needs no schema change and no migration to be queryable** as `payload->>'<key>'` | derived | P45 | 2026-09-08 |
| P47 | `save_signal` returns 0 without writing when `bd_ready()` is false | mechanism | `repository.py:50-52` | 2026-09-08 |
| P48 | `save_signal` mints `generated_at` itself at save time and returns only the row id | mechanism | `repository.py:61` and `:67` | 2026-09-08 |
| P49 | **The rule cannot read `signals.generated_at`**, because the class has to be stamped into the payload before `save_signal` runs | derived | P45, P48 | 2026-09-08 |
| P50 | `get_latest_signal` is the house read idiom: `bd_ready()` guard, `bd_degraded(name)`, `async with get_bd_session() as db`, `select(...).where(...).order_by(...desc())`, `.scalars().first()` | mechanism | `repository.py:118-155` | 2026-09-08 |
| P51 | `get_signal_by_code(code, instrument=None)` is the public read a test uses to check a persisted payload | mechanism | `repository.py:339` | 2026-09-08 |
| P52 | `save_staging_mech_directive` mints `now` in Python and takes no timestamp parameter | mechanism | `repository.py:963`, used for `created_at` at `:966` and `generated_at` at `:996` | 2026-09-08 |
| P53 | **A test cannot backdate a directive row through the producer**; it must construct `StagingMechDirectiveModel` rows directly | derived | P52 | 2026-09-08 |
| P54 | `StagingMechDirectiveModel.__tablename__` is `staging_mech_directives`; `created_at`, `brief_mode` and `generated_at` are NOT NULL; `instrument` and `bias` are nullable | mechanism | `core/booksmart_data_models.py:300`, `:303`, `:307`, `:335`, `:306`, `:309` | 2026-09-08 |
| P55 | `sqlalchemy[asyncio]>=2.0`, `asyncpg` and `aiosqlite` are declared dependencies | mechanism | `pyproject.toml:13-15` | 2026-09-08 |
| P56 | None of `reemission`, `directive_run_start`, `get_tracked_signal`, `suppress_first_loop` or `_persist_and_deliver_live_signal` exists anywhere in `src` | measured (rev 2 planner) | `Grep "reemission\|directive_run_start\|get_tracked_signal\|suppress_first_loop\|_persist_and_deliver_live_signal" src`: **no matches found** | 2026-09-08 |

### 2.5 The analysis scripts

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P57 | The SQL defines a flip as `bias IS DISTINCT FROM prev_bias` over `staging_mech_directives` partitioned by instrument and ordered by `generated_at`, and a run's start as the `MIN(generated_at)` of the run | mechanism | `scripts/sql/signal_directive_lag.sql:15`, `:21-22`, `:26` | 2026-09-08 |
| P58 | It attaches each signal to the latest directive at or before it, matching on `m.instrument = s.instrument` (exact equality) | mechanism | `signal_directive_lag.sql:46-48` | 2026-09-08 |
| P59 | The population is `payload->>'ai_provider' = 'mech' AND payload ? 'entry_price'` | mechanism | `signal_directive_lag.sql:33` | 2026-09-08 |
| P60 | ⚠️ Both joins are **INNER**, so a signal with no attachable directive is dropped from the output entirely rather than reported as unclassified | mechanism | `signal_directive_lag.sql:43-49` (`JOIN LATERAL ... ON TRUE`) and `:50` (`JOIN runs r`) | 2026-09-08 |
| P61 | The directive scan is bounded at a fixed date, `generated_at >= '2026-08-01'` | mechanism | `signal_directive_lag.sql:17` | 2026-09-08 |
| P62 | The lag is `ROUND((EXTRACT(EPOCH FROM (s.generated_at - r.run_start)) / 60)::numeric, 1)` and is emitted as `mins_since_flip` | mechanism | `signal_directive_lag.sql:40-41` | 2026-09-08 |
| P63 | The script's first-loop predicate is `lag <= FIRST_LOOP_MINUTES` with `FIRST_LOOP_MINUTES = 10.0` | mechanism | `scripts/reemission_split.py:462` and `:479` | 2026-09-08 |
| P64 | `ROUND(x/60, 1) <= 10.0` is exactly `x < 603.0` seconds, so the published split's bound is 603.0 s | derived | P62 and P63: the round-half-up boundary of `10.05` minutes | 2026-09-08 |
| P65 | The CSV loader skips any row whose `mins_since_flip` cell is empty | mechanism | `scripts/reemission_split.py:870`, `if row.get("mins_since_flip"):` | 2026-09-08 |
| P66 | **Changing the SQL's joins to LEFT is therefore behaviour-preserving for the Python consumer**: a NULL lag reaches the CSV as an empty cell and is skipped | derived | P60 and P65 | 2026-09-08 |

### 2.6 The statistics, and none of them was run by this planner

⚠️ **Read this preamble before using any row in this block.** The rev 2 planner has no shell. Every
row here was run by a different leg on 2026-09-08 and is carried with its query so the implementer
can re-run it. **Every row that carries a decision has a step in §4 that re-runs it**, named in its
own evidence cell. If a re-run disagrees, the step is a STOP and the bound goes back to the operator.

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P67 | On the measured population the largest `first` row sits at **602.403 s** after its flip and the smallest `repeat` row at **792.286 s**, so the interval `[602.403, 792.286)` contains no row | measured (Fable review leg, not re-run here) | the leg's per-row seconds query over `booksmart_data.signals` joined to `staging_mech_directives`. **Re-run by §4 step 0c**, which counts CSV rows with `mins_since_flip` in `(10.0, 11.0]` and requires 0 | 2026-09-08 |
| P68 | Band counts over the same population: `<300` 4, `300-590` 3, `590-603` 64, `603-620` **0**, `620-900` 2, `900-1190` 0, `1190-1230` 5, `>=1230` 101 | measured (Fable review leg, not re-run here) | same query, bucketed. **Re-run by §4 step 0c** for the one band the bound turns on | 2026-09-08 |
| P69 | **A bound anywhere in `[603.0, 792.286)` selects the identical rows that 603.0 selects**, so 660.0 reproduces the adopted classification on the measured population while carrying about 58 s of margin instead of 0.6 s | derived | P67 and P68 | 2026-09-08 |
| P70 | The in-process `run_start` definition in O4-4 agrees with the SQL's on every row of the population | measured (rev 1 leg 3, not re-run here) | the leg's `agree.sql` reported `rows_ 176, run_start_agree 176`. **Re-run in two halves: §4 step 8's verify diffs `run_start` between the old and new SQL (0 differences required), and §4 step 13 compares the deployed rule's own class against the SQL's** | 2026-09-08 |
| P71 | **The plan does not depend on P67, P68 or P70 being true**: each has a step in §4 that re-runs it, and a disagreement is a STOP rather than a silent divergence | derived | P67's re-run is step 0c (STOP S1), P70's are step 8 (STOP S6) and step 13 | 2026-09-08 |

### 2.7 Tests, gates, and deployment

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P72 | `asyncio_mode = "auto"`, `addopts = ["-p", "no:freezegun", "-m", "not large", "--strict-markers"]`, and the three size markers are registered | mechanism | `pyproject.toml:58`, `:75`, `:79-83` | 2026-09-08 |
| P73 | `tests/conftest.py` provides three fixtures: autouse `_isolate_environ`, `event_bus`, and `bd_session`, which builds every `booksmart_data` table on in-memory SQLite | mechanism | `tests/conftest.py:78-98` for `bd_session` | 2026-09-08 |
| P74 | A collection hook applies the size timeout: 30 s small, 300 s medium, 900 s large, with `tests/integration` medium and `tests/e2e` large by directory | mechanism | `tests/conftest.py`, `DIRECTORY_SIZE`, `TIMEOUT_SECONDS`, `size_of`, `pytest_collection_modifyitems` | 2026-09-08 |
| P75 | `tests/test_broadcast_gates.py` is 46 lines and tests both gate functions directly with `SimpleNamespace` events; **every `_signal_update_broadcast_suppressed` arm passes `broadcast_low=False`** | mechanism | `tests/test_broadcast_gates.py:27-34` | 2026-09-08 |
| P76 | `tests/ai/test_mech_candidate.py` supplies `_orchestrator()`, `_llm_call_recorder`, `_brief`, `_live_position`, `_ctx` and the `_init_bd` fixture wrapping `bd_session`, and drives a full cycle with `asyncio.run(o.generate_signal(..., brief_producer="mech"))` | mechanism | `tests/ai/test_mech_candidate.py:65-80`, `:83-108`, `:111-124`, `:127-139`, `:142-150`, `:156-158`, `:492-499` | 2026-09-08 |
| P77 | `test_a_live_same_side_position_declines_the_next_slot` arranges `o._active_signals["s1"]` privately and asserts `failed_gate == "MECH_POSITION_OPEN"` | mechanism | `tests/ai/test_mech_candidate.py:508-522` | 2026-09-08 |
| P78 | The two AST tests in `tests/test_specialist_live_runtime.py` assert on `generate_signal`'s kwargs and on the `_record_stale_feed_skip` call, and **neither reads the delivery block** | mechanism | `tests/test_specialist_live_runtime.py:355-410` and `:726-802` | 2026-09-08 |
| P79 | **The step 1 prefactor therefore forces no assert edit**: it moves only the block at `main.py:5799-5827`, which no existing test names | derived | P25 and P78 | 2026-09-08 |
| P80 | `tests/websocket/test_signal_bias_keys.py` is the existing passthrough-key test: `_live_frame` builds a `SignalGenerated` and calls `serialize`, `_history_frame` calls `normalize_signal_full`, and it carries both a presence arm and an omit-when-absent control | mechanism | `tests/websocket/test_signal_bias_keys.py:62-77`, `:88-95`, `:108-116` | 2026-09-08 |
| P81 | `tests/signals/test_emission_wiring.py` asserts tracking through `orch.get_active_signals()` and takes `bd_session` as a direct async-test argument | mechanism | `tests/signals/test_emission_wiring.py:232`, `:247` | 2026-09-08 |
| P82 | `AIConfig.broadcast_low_signals: bool = False` carries its env name in a trailing comment, and `signal_interval_seconds: int = 600` sits two lines below it | mechanism | `config.py:221` and `:223` | 2026-09-08 |
| P83 | `tests/fixtures/golden_config_gc.json` carries `"specialist_timeout_seconds": 110,` then `"value_reject_enabled": false,`, which is where a new alphabetically later `ai` key lands | mechanism | `tests/fixtures/golden_config_gc.json:52-53` | 2026-09-08 |
| P84 | ⚠️ `scripts/hooks/pre-commit` runs **four** gates, not three: `check_encoding.py` over every staged path, then ruff over staged Python, then `comment_budget.py`, then `test_hygiene.py` | mechanism | `scripts/hooks/pre-commit:54`, `:68`, `:78`, `:83` | 2026-09-08 |
| P85 | `Dockerfile:15` is `COPY src/ src/`, so nothing under `src/` reaches production without an image rebuild | mechanism | `Dockerfile:15` | 2026-09-08 |
| P86 | **The `first` cohort is 40.3% of the calibration population**, being 71 rows of 176. This is arithmetic over P30 and P40 and was not itself measured | derived | P30 (71 `first` rows) and P40 (176 rows in the population) | 2026-09-08 |
| P87 | **The +/- 10 pp band in step 13 is a chosen alerting threshold, not a measured control limit.** Nothing here says 29% or 51% is statistically unusual; the band exists to make a doubling or a halving visible | derived | P86, plus the absence: no row in §2.6 or anywhere in §2 carries a variance or a confidence interval for the share, so the band could not have been derived from one | 2026-09-08 |

### 2.8 Reasons for NOT doing work

**Each of these carries a decision as hard as any claim that supports work, so each gets a row at
the same evidence bar.** An unbuilt thing leaves a reviewer nothing to read, which is why they are
here rather than in prose.

| # | claim | label | evidence | when |
|---|---|---|---|---|
| R1 | **No migration and no new column.** The marker is three payload keys and the payload is already a JSON column that stores the whole dict | derived | P45, P46 | 2026-09-08 |
| R2 | **No index on `staging_mech_directives`.** The read is one query for one instrument on a path that runs once per 600 s loop, and an index is a migration | derived | P35, R1 | 2026-09-08 |
| R3 | **No in-memory flip state on the producer side.** The producer mints its own timestamp and returns none, so a second stamp would have to be threaded through it, and a restart would lose the state while the SQL's run continues across restarts | derived | P52, P57 | 2026-09-08 |
| R4 | **No date window on the directive read.** A window can only move `run_start` LATER, to the window's own edge, and any window much larger than 660 s leaves the class `repeat` either way, so a window buys nothing and adds a divergence to explain | derived | P57 and O4-2's bound | 2026-09-08 |
| R5 | ⚠️ **R4 supersedes rev 1's P56, which rejected a window for the wrong reason.** Rev 1 said a window would read a false flip at its edge; it would, and the false flip is `window` seconds before the signal, which is `repeat` under any bound near 660 s. The conclusion stands and the reason is replaced | derived | R4 | 2026-09-08 |
| R6 | **No change to `normalize_signal_summary`.** Adding a key there changes the list wire shape for every signal, and no frontend code reads it; the two surfaces that carry the full payload shape are marked instead | derived | P39, P42, P44 | 2026-09-08 |
| R7 | **No new field on `SignalUpdated`.** A field populated at publish time reads the tracked dict before the live loop has stamped it, which is the Codex leg's B2 race; reading the dict at ping time makes the later mutation authoritative and needs no field | derived | P21, P41 | 2026-09-08 |
| R8 | ⚠️ **The residual marking window is NOT closed**, and that is a decision rather than an oversight. Every available closure is worse: classifying inside `generate_signal` puts the rule one refactor from the `return None` shape D517's constraint forbids; inferring "pending" from a missing `reemission_class` misfires on every pre-deploy ACTIVE mech signal, which rehydrates without one; and a lock on the hot feed loop is a concurrency change on the highest-risk surface here | derived | P6, P16, P19, P20, P21 | 2026-09-08 |
| R9 | **The window's failure is one-directional and mild**: a ping is delivered for a signal that will be withheld. It is never the reverse, because the marker is only ever added to the dict and nothing removes it | derived | P9, R8 | 2026-09-08 |
| R10 | **No ordering test between the two lifecycle reasons.** Both are early returns inside one function and neither can un-suppress, so there is no order to get wrong; the arm that would have tested it instead pins that a withheld signal's ping stays withheld with `broadcast_low=True` | derived | P29, and O4-7's final function text | 2026-09-08 |
| R11 | **No change to the `signal_attempts` outcome.** The attempt row is written inside `generate_signal` before the loop can classify, and the cooldown already records `EMITTED` for a signal that is neither saved nor sent, so `EMITTED` never meant "delivered" | derived | P5, P6 | 2026-09-08 |
| R12 | **No backfill.** The SQL classifies every row from the directive table and never from the new payload keys, so pre-deploy rows stay scorable without them | derived | P57, P59 | 2026-09-08 |
| R13 | **No shadow arm.** Both cohorts keep persisting with their outcomes, so the persisted marker **is** the shadow record | derived | P34, P45 | 2026-09-08 |
| R14 | **No change to `FIRST_LOOP_MINUTES` in `reemission_split.py`.** That constant reproduces the published D517 analysis; moving it would silently restate an adopted effect size. The forward check gets its own constant and the plan prints the count of rows the two would classify differently | derived | P63, P64, O4-2 | 2026-09-08 |
| R15 | **No widening of the dedup window instead of this rule.** D517 is ratified and out of scope for this plan | mechanism | `tasks/o4-revision-brief.md:19-20` | 2026-09-08 |
| R16 | **No frontend change.** Ruling 4 keeps the dashboard showing withheld signals, and how such a row renders is product text that only the operator writes | mechanism | the ruling box at the top of this file | 2026-09-08 |

**§2 ends here. P1 to P87 and R1 to R16 above are the premises this plan rests on.**

---

## Appendix `2Z`: superseded rev 1 premises table, preserved

⛔ **This table is REV 1 and is not part of §2.** It is kept because deleting a finding to make room
is how a revision ends up worse than the version it superseded, and because several rows here are
still the only record of a probe that a rev 2 row cites as "leg 2" or "leg 3". **Do not audit it as
§2, do not implement from it, and do not cite it: its `Pnn` numbers collide with §2's and mean
different things.** `P34` here is a directive-timestamp measurement; `P34` in §2 is a claim about
outcome scoring. Where a §2 row needed one of these, it was re-established and re-numbered.

Three rows here are known wrong or superseded, marked inline below:

- **rev 1 P16 is FALSE.** The frontend does consume the live signal frame, under its wire name
  `SIGNAL_CREATED`. Replaced by §2's P42 and P43. See Working notes W2.4 item 1.
- **rev 1 P32's conclusion is superseded.** The measurement stands; the 603 s bound drawn from it
  does not. §2's O4-2 uses 660.0 s.
- **rev 1 P56's reason is superseded** by §2's R4 and R5. The conclusion (no window) stands; the
  reason given for it was wrong.

| # | claim (rev 1 numbering) | label | evidence | when |
|---|---|---|---|---|
| P1 | `generate_signal` writes `self._active_signals[signal["id"]] = signal` at `orchestrator.py:1765`, publishes `SignalGenerated` at `:1768-1776`, records the attempt `OUTCOME_EMITTED`, `suppressed_duplicate=False` at `:1790-1808`, and `return signal` is `:1814` | mechanism | `orchestrator.py:1765,1768-1776,1790-1808,1814` | 2026-09-08 |
| P2 | A caller that receives the returned signal cannot skip the `:1765` insert, because the insert precedes the return in the same function | mechanism | inference from P1: `:1765` executes before `:1814` on every path that returns a signal | 2026-09-08 |
| P3 | The same-direction cooldown at `orchestrator.py:1716-1742` records `OUTCOME_EMITTED` with `suppressed_duplicate=True` and `return None` at `:1742`, BEFORE `:1765` | mechanism | `orchestrator.py:1716-1742` | 2026-09-08 |
| P4 | `signal["timestamp"] = datetime.now(timezone.utc).isoformat()` is set at `orchestrator.py:1705`, before the cooldown check | mechanism | `orchestrator.py:1705` | 2026-09-08 |
| P5 | `signal["ai_provider"] = micro_result.provider` at `orchestrator.py:1694` | mechanism | `orchestrator.py:1694` | 2026-09-08 |
| P6 | The live loop calls `generate_signal` at `main.py:5763-5770`, stamps `specialist_*` keys at `:5798-5802`, saves at `:5804`, and branches on `_low_tier_broadcast_suppressed` at `:5818-5826` with `await bot.broadcast_signal(signal)` in the `else` | mechanism | `main.py:5763-5770,5798-5826` | 2026-09-08 |
| P7 | `_save_signal` is `save_signal` imported at `main.py:5669`; `save_signal` sets `generated_at=datetime.now(timezone.utc)` at save time (`repository.py:61`) and returns only the row id (`:67`) | mechanism | `main.py:5669`; `repository.py:41-67` | 2026-09-08 |
| P8 | `bot.broadcast_signal(` has exactly one call site in `src`, `main.py:5826`; the only other reference is the bound method passed to `fan_out` at `main.py:3461` | measured | `Grep broadcast_signal\(` over `src`: `main.py:5826`, `telegram/bot.py:583` (the def) | 2026-09-08 |
| P9 | The episode emission payload carries neither `ai_provider` nor `entry_price` | measured | `Grep ai_provider\|entry_price` over `signals/episode_emission.py`: zero hits (hits only for `save_signal :23,:296`, `deliver :230`, `signal_type :97`) | 2026-09-08 |
| P10 | The O4 population is `payload->>'ai_provider' = 'mech' AND payload ? 'entry_price'` | mechanism | `scripts/sql/signal_directive_lag.sql:33` | 2026-09-08 |
| P11 | Episode emissions are outside the measured population, so the rule does not apply to them | mechanism | inference from P9 and P10 | 2026-09-08 |
| P12 | The shadow orchestrator is constructed only under `if ai_config.signal_shadow_enabled:` (`main.py:3208`) and `AI_SIGNAL_SHADOW_ENABLED=false` is set in all three product containers | measured | `Grep` `main.py:3208`; `docker inspect` env filtered on `AI_SIGNAL_SHADOW*`: `AI_SIGNAL_SHADOW_ENABLED=false` on `booksmart-booksmart-1`, `-es-1`, `-nq-1` | 2026-09-08 |
| P13 | No profile whitelists a staging signals thread | measured | `Grep signals_staging\|signals:` over `config/profiles`: only `signals: 14/4/10` | 2026-09-08 |
| P14 | `broadcast_signal_staging` returns early when `signals_staging_thread_id` is unset | mechanism (leg 2) | `telegram/bot.py:595-597` | 2026-09-08 |
| P15 | `websocket/server.py:_on_event` serializes the event at publish time (`serialize(event)` `:1066`, `json.dumps` `:1067`) before buffering `:1071` | mechanism | `server.py:1059-1087` | 2026-09-08 |
| P16 | ⛔ **FALSE.** "The frontend consumes no `SignalGenerated` frame; its only signal event is `SIGNAL_UPDATED`" | measured, but of the WRONG STRING | the grep searched the Python name. The wire name is `SIGNAL_CREATED` (`serializers.py:415`), consumed at `frontend/src/features/intel/useSignalFeed.ts:121`. Replaced by §2 P42, P43 | refuted 2026-09-08 |
| P17 | The dashboard's signal pool is served by `list_signals` (`server.py:1473-1474` -> `repository.py:308-336`), which returns every `SignalModel` row for the session prefix and product with no status or payload filter | mechanism | `server.py:1473-1474`; `repository.py:308-336` | 2026-09-08 |
| P18 | `on_signal_update` (`main.py:5040-5048`) withholds the Telegram ping only via `_signal_update_broadcast_suppressed(event, ai_config.broadcast_low_signals)` and otherwise calls `bot.broadcast_signal_update(event)` | mechanism | `main.py:5040-5048` | 2026-09-08 |
| P19 | `_signal_update_broadcast_suppressed` (`main.py:822-832`) exempts `REVERSED` and returns True only for `confidence == LOW` when `broadcast_low` is False | mechanism | `main.py:822-832` | 2026-09-08 |
| P20 | `_persist_signal_event` (`main.py:1597-1609`) writes a `signal_events` row for every `SignalUpdated` unless seeding or no batch writer; it reads nothing about delivery | mechanism | `main.py:1597-1609` | 2026-09-08 |
| P21 | The three `SignalUpdated` publish sites build the event from the tracked dict: REVERSED `orchestrator.py:1221-1229` (from `prior`), STOP_HIT `:3989-3997`, TARGET_HIT `:4018-4027`, each passing `confidence=<dict>.get("confidence")` | mechanism | `orchestrator.py:1221-1229,3989-3997,4018-4027` | 2026-09-08 |
| P22 | `SignalUpdated` (`core/types.py:833-840`) carries `confidence: str \| None = None  # ... for LOW-broadcast gating`, the precedent for a delivery field on the event | mechanism | `core/types.py:833-840` | 2026-09-08 |
| P23 | `serialize_signal_updated` emits exactly `eventType`, `signal_id`, `update_type`, `target_index` (`serializers.py:445-452`), so a new dataclass field is invisible on the wire | mechanism | `serializers.py:445-452` | 2026-09-08 |
| P24 | `_select_active_position` (`orchestrator.py:1137-1156`) filters `_active_signals` on `status == "ACTIVE"`, instrument, `signal_type in (LONG, SHORT)`, `_has_unhit_target`, and reads nothing about delivery | mechanism | `orchestrator.py:1146-1153` | 2026-09-08 |
| P25 | `get_active_signals` (`orchestrator.py:3933-3934`) is a public accessor returning the ACTIVE tracked dicts | mechanism | `orchestrator.py:3933-3934` | 2026-09-08 |
| P26 | `rehydrate_active_signals` writes each persisted ACTIVE payload into `_active_signals` verbatim (`orchestrator.py:4194`), so a payload key survives a restart | mechanism | `orchestrator.py:4186-4196` | 2026-09-08 |
| P27 | `_build_mech_candidate` returns a dict with `failed_gate == "MECH_POSITION_OPEN"` when `_active_signals` holds a live same-side position, and the harness for that is `tests/ai/test_mech_candidate.py:508-522` with `_orchestrator()` at `:65-80` | mechanism | `tests/ai/test_mech_candidate.py:65-80,508-522` | 2026-09-08 |
| P28 | A full mech `generate_signal` call runs in that harness as `o.generate_signal("GCZ6:COMEX", macro_brief_override=(parsed.raw, parsed), ctx_override=_ctx(), brief_producer="mech")` under the `_init_bd` fixture with `_llm_call_recorder` | mechanism | `tests/ai/test_mech_candidate.py:471-502` | 2026-09-08 |
| P29 | The proposed in-process definition of `run_start` reproduces the script's on every row of the population: `run_start_agree` 176 of 176 | measured | scratchpad `agree.sql` via psql: `rows_ 176, run_start_agree 176` | 2026-09-08 |
| P30 | First-loop count under `seconds < 603` is 71 on `payload->>'timestamp'` with the script's `run_start`, 71 with the proposed `run_start`, and 71 on `signals.generated_at`; rows whose class differs between the two timestamps: 0 | measured | same query: `first_script_pts 71, first_proposed_pts 71, first_script_saved 71, straddle_pts_vs_saved 0` | 2026-09-08 |
| P31 | 64 of 176 rows sit within [590, 620] s of their flip | measured | same query: `near_bound 64` | 2026-09-08 |
| P32 | ⚠️ **MEASUREMENT STANDS, the 603 s bound drawn from it is SUPERSEDED by §2 O4-2 (660.0 s).** "The first-loop rows bunch at 598.1 to 600.7 s since flip, one at 602.7 s, none in [603, 620] (63 rows in [590, 620] on the 175-row population)" | measured (leg 2) | leg 2 probe, also recorded under Working notes W1 ("The first-loop distribution sits on the threshold") | measured 2026-09-08, conclusion superseded the same day |
| P33 | `signals.generated_at` minus `payload->>'timestamp'`: 171 of 175 under 1 s; the others 2.45, 2.45, 4.85, 25.45 s | measured (leg 2) | leg 2 probe `gaps_over_1s` under Working notes | 2026-09-08 |
| P34 | The directive row's `generated_at` runs 0.003 to 17.67 s EARLIER than the snapshot's `generated_at` on all 175 (min/med/max -17.67 / -0.012 / -0.003), and the snapshot's `generated_at` equals no directive row's | measured (leg 2) | leg 2 probes `directive_minus_sbga_seconds`, `sbga_matches_a_directive_row 0` | 2026-09-08 |
| P35 | The in-process snapshot therefore cannot supply `run_start`; the directive rows must be read | mechanism | inference from P34 and the script's definition (`signal_directive_lag.sql:26`, `run_start = MIN(generated_at)` of directive rows) | 2026-09-08 |
| P36 | `staging_mech_directives` rows since 2026-08-14: `GCZ6:COMEX` 417, `ESU6:CME` 414, `NQU6:CME` 416; earliest row in the table 2026-07-19 | measured | same `agree.sql`: `directive_instruments`, `earliest_directive` | 2026-09-08 |
| P37 | Of consecutive same-instrument directive pairs since 08-14, 61 are within 10 minutes, all same-bias; no two rows share instrument and timestamp; the only index is the primary key; `created_at == generated_at` on every row since 08-14 | measured (leg 2) | leg 2 probes `directive_pairs_within_10min_same_instr 61`, `directive_dup_instr_ts 0`, index list, `directive_created_minus_generated_max_s 0.0` | 2026-09-08 |
| P38 | The proposed read costs about 10 ms of execution plus 9 ms of planning as three sequential scans | measured | `EXPLAIN ANALYZE` of scratchpad `explain.sql`: three `Seq Scan on staging_mech_directives`, `Execution Time: 9.627 ms`, `Planning Time: 9.284 ms` | 2026-09-08 |
| P39 | The signal loop interval defaults to 600 s and no container overrides it | measured | `config.py:223` `signal_interval_seconds: int = 600`; `docker inspect` env filtered on `AI_SIGNAL_INTERVAL*`: no hit on any of the three containers | 2026-09-08 |
| P40 | The script's bound is `ROUND(seconds/60, 1) <= 10.0` (`signal_directive_lag.sql:40-41`, `reemission_split.py:462,479`), and on the population it selects the same rows as `seconds < 603` | measured | leg 2: `ROUND(...) <= 10.0` 70 and `seconds < 603` 70 on 175; this leg: 71 under `< 603` on 176 | 2026-09-08 |
| P41 | `save_staging_mech_directive` (`repository.py:924-979`) mints `now` at `:963` in Python before the INSERT and stores it as `created_at`; it takes no timestamp parameter | mechanism | `repository.py:924-979` | 2026-09-08 |
| P42 | `signal_attempts` rows persist `context_payload` (the gzipped input context), `suppressed_duplicate` and `decision_json`, not the signal payload | mechanism | `signals/attempts.py:143-218` (Grep with line content) | 2026-09-08 |
| P43 | `OUTCOME_EMITTED` is recorded by the cooldown site for a signal that is neither saved nor sent (P3), so `EMITTED` already means "the orchestrator produced a directional signal"; its consumers in `src` are the two orchestrator sites and `telegram/formatters.py:1599` | measured (leg 2) | leg 2 Grep recorded under Working notes | 2026-09-08 |
| P44 | `scripts/score_week_signals.py` reads `booksmart_data.signals` and `booksmart_data.signal_events` and not `signal_attempts` | mechanism (leg 2) | `score_week_signals.py:75,84` | 2026-09-08 |
| P45 | `AIConfig` flags are env-backed fields with no template key: `broadcast_low_signals: bool = False  # env: AI_BROADCAST_LOW_SIGNALS` at `config.py:221`; none of `broadcast_low_signals`, `signal_veto_enabled`, `signal_interval_seconds` appears under `config/templates` | measured | `config.py:216-231`; `Grep` over `config/templates`: zero hits | 2026-09-08 |
| P46 | `tests/test_config_golden_snapshot.py` renders `AIConfig()` into the snapshot (`:173`) and asserts the render byte-identical to `tests/fixtures/golden_config_gc.json` (`:238-249`); `docs/golden-config-provenance.md` carries "A new field" entries at `:53` and `:108` as the precedent for a field addition | mechanism | `test_config_golden_snapshot.py:173,238-249`; `docs/golden-config-provenance.md:53,108` (Grep content) | 2026-09-08 |
| P47 | `Dockerfile:15` is `COPY src/ src/`, so a change under `src/` reaches production only through an image rebuild | mechanism | `Dockerfile:11-27` (Grep `^COPY`) | 2026-09-08 |
| P48 | `bd_session` (`tests/conftest.py:79-98`) creates every `booksmart_data` table on in-memory SQLite, and `StagingMechDirectiveModel.__tablename__ = "staging_mech_directives"` is in that schema | mechanism | `tests/conftest.py:79-98`; `core/booksmart_data_models.py:286-300` | 2026-09-08 |
| P49 | `tests/` has no test naming `reemission_split` or `signal_directive_lag` | measured | `Grep` over `tests`: zero hits | 2026-09-08 |
| P50 | `tests/test_broadcast_gates.py` tests `_low_tier_broadcast_suppressed` and `_signal_update_broadcast_suppressed` directly with `SimpleNamespace` events | mechanism | `tests/test_broadcast_gates.py:1-35` | 2026-09-08 |
| P51 | `tests/test_specialist_live_runtime.py` pins the live loop's wiring by AST (`_live_loop_ast` `:726-741`, `_generate_signal_calls_in_main` `:360-369`) because "the live loop stands up a DB, NATS and a bot" (`:387`, `:750`) | mechanism | `tests/test_specialist_live_runtime.py:360-410,726-771` | 2026-09-08 |
| P52 | `tasks/placement-path-parse-plan.md` edits the `_init_placement_path` body at `orchestrator.py:4078-4081` plus two docstrings and does not touch `:1761-1765` | mechanism (leg 2) | leg 2 read of that plan, recorded under Working notes; the dispatcher instructed this leg to state the conclusion rather than re-check | 2026-09-08 |
| P53 | `tests/signals/test_emission_wiring.py:247` asserts through `orch.get_active_signals()`, the precedent for asserting tracking through the public accessor | mechanism | `tests/signals/test_emission_wiring.py:247` (Grep content) | 2026-09-08 |
| P54 | Reason for NOT adding an index or migration: a 10 ms sequential scan (P38) on a path that runs at most once per 600 s loop (P39) and produced 176 rows in seven weeks (P29) is not a cost that an index would change materially | mechanism | inference from P38, P39, P29 | 2026-09-08 |
| P55 | Reason for NOT carrying flip state in memory: the snapshot's timestamp is not the row's (P34), the state is lost on restart while the SQL's run continues across restarts (its definition reads only the table, `signal_directive_lag.sql:11-29`), and the producer writes no timestamp the consumer could read (P41) | mechanism | inference from P34, P41, `signal_directive_lag.sql:11-29` | 2026-09-08 |
| P56 | ⚠️ **CONCLUSION STANDS, REASON SUPERSEDED by §2 R4 and R5.** "Reason for NOT bounding the read's window: same-bias rows more than any bound apart (weekends: the CME break leaves no rows) would make the window's first row a false flip, whereas the script sees the earlier row; the script's own window is `>= '2026-08-01'`, before every current run" | mechanism | the false flip is real but lands `window` seconds before the signal, which is `repeat` under any bound near 660 s, so it costs nothing. R4 gives the correct reason: a window can only move `run_start` later, to its own edge | superseded 2026-09-08 |
| P57 | ⚠️ **CONCLUSION STANDS, FIRST REASON REFUTED. Re-derived as §2 R16, which is adjudication item 1's second clause.** "Reason for NOT changing the dashboard: the frontend does not consume the live event (P16), the pool shows every persisted row already (P17), and how a 'recorded, not sent' row should render is product text" | mechanism | **its first leg rests on rev 1's P16, which is false**: the frontend does consume the live frame, as `SIGNAL_CREATED`. The third leg survives untouched and is the whole of R16, and ruling 4 settles the question the other way round anyway, by keeping the dashboard showing withheld signals on purpose | superseded 2026-09-08 |
| P58 | Reason for NOT backfilling: the SQL classifies every row from the directive table (P10, `signal_directive_lag.sql:43-50`) and never from the new payload keys, so pre-deploy rows stay scorable without them | mechanism | `signal_directive_lag.sql:30-50` | 2026-09-08 |
| P59 | Reason for NOT running a shadow arm: both cohorts keep persisting with their outcomes (P20, P58), so the persisted marker is the shadow record; a second orchestrator would add a path P12 shows is dark by flag | mechanism | inference from P20, P58, P12 | 2026-09-08 |
| P60 | Reason for NOT adding a `signal_attempts` outcome: the attempt row is written inside `generate_signal` before the loop classifies (P1, P6), it does not carry the payload (P42), and the re-check reads `signals`/`signal_events` (P44) | mechanism | inference from P1, P6, P42, P44 | 2026-09-08 |

## 3. Decisions

Local identifiers `O4-n`. Premise references in this section are **rev 2 numbers** (P1 to P87, R1 to
R16 in §2); rev 1's numbering does not map onto them. The `Dnnn` number for the implementation is
allocated in `docs/work-inventory.md` at the close step and nowhere else.

**Every decision below is the planner's, and that includes the four in the rulings box.** Under D298
a recommendation the operator ratifies stays the recommender's. Nothing here is written up as the
operator's choice, and nothing here waits on a checkpoint: there are no open checkpoints left.

### O4-1. The rule is a second predicate in the live loop's delivery leg, after `generate_signal` has returned

**Decision.** The rule runs in `main.py`, in the block at `:5799-5827`, which §4 step 1 extracts
into a module-level `async def _persist_and_deliver_live_signal(...)`. It runs on the signal
`generate_signal` has already returned. **`generate_signal` is not edited for this rule at all.**

Locate the block:

```bash
grep -n '"specialist_live"\] = True' src/booksmart/main.py
```

**Why the delivery leg cannot skip the dict write.** The `_active_signals` insert is at
`orchestrator.py:1765` and `return signal` is at `:1814` (P1, P2), so any signal the loop is holding
has already been tracked, published and recorded as an attempt (P3, P4, P5). The loop can only
decide what to do with it, and the delivery leg is the only thing left to withhold (P27).

⚠️ **The existing same-direction cooldown at `orchestrator.py:1716-1742` is the wrong shape and must
not be copied** (P6). It runs *before* `:1765` and returns `None`, so a signal it suppresses is never
tracked, never persisted, and never published. That is correct for a duplicate that should not exist,
and it is exactly the failure D517's constraint names for this rule: a signal suppressed that way
disappears from `_select_active_position` (P11), so the `MECH_POSITION_OPEN` gate (P12) stops firing
for the cluster behind it and candidates with no geometry become reachable. **Anyone who reaches for
the cooldown as the template produces mutant M1.**

**Two guards catch a copy of it.**

- **T1** drives the seam a trader would observe: a real mech `generate_signal` under the harness at
  P76, then the delivery function, then `_build_mech_candidate` for the next slot, asserting
  `failed_gate == "MECH_POSITION_OPEN"` (P12, P77). A suppression implemented before `:1765` fails
  that assert.
- **T5** is a source-level tripwire on `AIOrchestrator.generate_signal`'s **own source**, asserting
  it names neither `reemission` nor `directive_run_start`.

⚠️ **T5 is narrowed from rev 1 and this closes adjudication item 2.** Rev 1's T5 asserted the string
was absent from the whole of `orchestrator.py`, while rev 1's own step 3 added `reemission_suppressed`
reads to three sites in that same file, so an implementer following rev 1 literally could not satisfy
its own gate and had no way to tell whether the plan or its own work was wrong. Rev 2 removes both
halves of the contradiction: those three sites are no longer edited (O4-7), and the tripwire reads
one function's source instead of one file's.

**Rejected: a predicate inside `generate_signal` between `:1765` and `:1768` that returns the signal
with a flag.** It would work today, and it puts the rule one refactor away from the `return None`
shape sitting fifty lines above it, in the producer rather than the delivery leg.

**Rejected: a new `SignalGenerated` field consumed by a Telegram subscriber.** The loop already
awaits `bot.broadcast_signal` directly and that call has exactly one site (P27), so routing through
the bus adds a second delivery topology for one predicate.

### O4-2. The first-loop bound is 660.0 seconds

**Decision, and it is mine.** `first` when `(signal_ts - run_start).total_seconds() <
FIRST_LOOP_SECONDS` with `FIRST_LOOP_SECONDS = 660.0`; `repeat` otherwise; `unknown` when
`run_start` is `None`. This closes adjudication item 4, which rev 1 left open.

**Why not 603.0, which is the exact translation of the published analysis.** The script's predicate
is `ROUND(seconds/60, 1) <= 10.0`, whose strict bound is 603.0 s (P63, P64). On the measured
population the largest `first` row sits at 602.403 s, so 603.0 carries **0.6 s of margin** (P67).
That is inside ordinary scheduler and DB-write jitter, which means a bound of 603.0 can silently
stop selecting rows the rule is supposed to select, and the failure would look like the cohort
disappearing rather than like a bug.

**Why 660.0 specifically.** The next `repeat` row is at 792.286 s, so `[602.403, 792.286)` is empty
(P67) and the band `[603, 620)` holds zero rows (P68). Any bound inside that gap selects the
**identical** rows 603.0 selects (P69), so 660.0 reproduces D517's adopted classification exactly
while carrying about 58 s of margin instead of 0.6 s. 660 s is also one whole minute past the 600 s
loop cadence (P35), which is the quantity the margin has to absorb.

**The cost, stated rather than waved past.** A genuine *second*-loop emission whose directive flip
landed 50 to 60 s after a slot boundary would classify `first` under 660.0 and `repeat` under 603.0.
The measured population contains no such row (P68), and the empty band runs to 792.286 s, so the
shape is not merely absent, it is absent by a wide margin. **The mitigation is a count, not an
argument**, and it runs twice: **§4 step 0c counts the band against the live table before any code
is written**, which is a hard STOP if it is non-zero (S1), and **§4 step 13's weekly block prints it
again** over post-deploy rows. A non-zero count goes back to the operator with the number.

**What does NOT change: `FIRST_LOOP_MINUTES = 10.0` in `scripts/reemission_split.py`** (R14). That
constant reproduces the published D517 split and must keep reproducing it. The forward check gets a
separate `FIRST_LOOP_SECONDS = 660.0` in the same script, and §4 step 13 prints the count of rows
the two would classify differently. Moving the published constant would silently restate an adopted
effect size, which is the one thing the brief forbids.

**Rejected: the 60-minute same-side `is_repeat` window** from the cooldown at
`orchestrator.py:1716-1742`. That predicate is true for a same-direction emission within an hour of
the last one on a directive that has *not* flipped, which is the repeat cohort, the better half.
Using it inverts the rule.

**Rejected: identity with the directive that fired the snapshot** ("suppress while the flip's own
directive row is still the latest"). Directive rows are sparser than the loop, so a run usually holds
one row across many loops; that predicate would suppress every loop until a new row landed, which is
a different rule and an unmeasured one.

**Rejected: reading the flip from `bias_status` or the bias tracker.** The flip this rule is
calibrated on is a property of the persisted directive table (P57). Anything derived from another
source is a different definition wearing the same name.

### O4-3. Both sides read the signal's own `timestamp`, and the SQL coalesces so no row is lost

**Which stamp the rule reads.** `signal["timestamp"]`, minted at `orchestrator.py:1705` before the
cooldown (P7). It is the only stamp the loop holds: `signals.generated_at` does not exist until
`save_signal` mints it at save time (P48), and the classification must precede the save so the
marker lands in the persisted payload (P49, O4-5).

**The SQL moves to the same field.** In `scripts/sql/signal_directive_lag.sql`, both the LATERAL
attach at `:46` and the lag expression at `:40-41` change from `s.generated_at` to:

```sql
COALESCE((s.payload->>'timestamp')::timestamptz, s.generated_at)
```

**Why `COALESCE` rather than the bare cast.** A payload with no `timestamp` key casts to NULL,
which would drop the row from the lag entirely. The coalesce reads the same field as the rule where
it exists and falls back to today's behaviour where it does not, so the change cannot lose a
historical row. **It must land together with the LEFT-join change in O4-10**, so that any row that
still fails to attach is reported as unclassified rather than silently dropped (P60, P66).

**Why the change is worth making at all, now that the bound is 660.0.** Under 603.0 the two sides
could straddle the bound on a slow save. Under 660.0 that margin is about 58 s (P69) and a save gap
is not that. **The reason the change stays is different and simpler: O4-10's agreement check
compares the rule's verdict with the SQL's, and an agreement check that reads two different
timestamps is not measuring agreement.** Rev 1 justified this change with a straddler-frequency
estimate; that estimate is dropped rather than restated, because this planner did not run it.

**The residual: named and accepted.** Both sides now read the same signal stamp and the same
directive rows with the same `<=` attach. What remains is a write race: a directive row whose
`generated_at` is earlier than the signal stamp but whose INSERT has not committed when the rule
reads it, since `save_staging_mech_directive` mints `now` in Python before the flush (P52). The
window is INSERT latency. **Verdict: accepted, not a blocker**, and O4-10's agreement count is what
would surface it if the estimate is wrong.

### O4-4. `run_start` comes from one bounded query plus a Python walk, failing open to `unknown`

**Decision.** A new `directive_run_start` in `src/booksmart/signals/repository.py`, placed
immediately after `get_latest_signal`, which is the read idiom it mirrors (P50). **Every name it
needs is already imported in that file** (P50's imports plus `StagingMechDirectiveModel`), so the
import block is not edited.

```python
_DIRECTIVE_RUN_SCAN_LIMIT = 500


def _as_utc(dt: datetime) -> datetime:
    """SQLite reads ``DateTime(timezone=True)`` back naive; Postgres does not."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


async def directive_run_start(instrument: str, at: datetime) -> datetime | None:
    """Return the first directive of the bias run that ``at`` falls inside.

    Mirrors ``scripts/sql/signal_directive_lag.sql``: a run is a maximal span of
    consecutive directives for one instrument whose ``bias`` does not change, and
    its start is the earliest ``generated_at`` in that span.

    Args:
        instrument: exact instrument string; NULL-instrument rows never match.
        at: tz-aware UTC instant to classify.

    Returns:
        The run start, or None when there is no directive at or before ``at``,
        when the store is not ready, or when the run is longer than the scan
        limit. All three mean "cannot classify" and read as ``unknown``.
    """
    if not bd_ready():
        bd_degraded("directive_run_start")
        return None
    async with get_bd_session() as db:
        rows = (
            await db.execute(
                select(
                    StagingMechDirectiveModel.generated_at,
                    StagingMechDirectiveModel.bias,
                )
                .where(
                    StagingMechDirectiveModel.instrument == instrument,
                    StagingMechDirectiveModel.generated_at <= at,
                )
                .order_by(StagingMechDirectiveModel.generated_at.desc())
                .limit(_DIRECTIVE_RUN_SCAN_LIMIT)
            )
        ).all()
    if not rows:
        return None
    current_bias = rows[0].bias
    run_start = rows[0].generated_at
    for row in rows[1:]:
        if row.bias != current_bias:
            return _as_utc(run_start)
        run_start = row.generated_at
    return None
```

**Why a walk rather than `IS DISTINCT FROM` in SQL.** Python's `!=` on two values that may be `None`
reproduces `IS DISTINCT FROM` **exactly**: `None != "LONG"` is `True` and `None != None` is `False`,
which is the SQL operator's whole definition. `sqlalchemy.ColumnOperators.is_distinct_from` exists
and would also work, but it appears nowhere in this repo, and prescribing an unfamiliar operator to
this implementer buys nothing over an idiom it cannot get wrong.

**Why the scan limit is safe in the only direction that matters.** Exhausting the limit without
seeing a bias change returns `None`, which classifies `unknown`, which **delivers**. It can never
manufacture a false `first`. The cost of the limit is that a run longer than 500 directive rows for
one instrument reads as `unknown` instead of `repeat`, and both are delivered, so the trader-visible
behaviour is identical. The limit also satisfies the file's own standing rule that a query over a
growing staging table is bounded (`repository.py:36-38`).

**Instrument matching is exact equality**, matching the SQL's `m.instrument = s.instrument` (P58).
Rows with a NULL `instrument` (P54 allows them) match nothing and are correctly invisible.

**UTC normalisation is not optional and this is the trap that would otherwise burn a day.** SQLite,
which is what `bd_session` runs on (P73), reads a `DateTime(timezone=True)` column back **naive**,
while Postgres returns it aware (P54). Subtracting a naive datetime from an aware one raises
`TypeError`, so the test would fail in a way that looks nothing like the production path. `_as_utc`
mirrors `_ensure_utc` at `src/booksmart/ai/specialists/history.py:102-108`, whose docstring records
the same reason; `src/booksmart/websocket/history_api.py:129-131` states the mechanism in a comment.
Find both with:

```bash
grep -rn "sqlite.*naive\|reads back naive\|round-trips" src/booksmart/ai/specialists/history.py src/booksmart/websocket/history_api.py
```

**Failure mode: fail open.** `bd_ready()` false, no rows, an exhausted scan, or any exception from
the read gives class `unknown`, and an `unknown` signal is delivered. A DB outage at emission time is
a state the rule was never measured in, and withholding everything under it would be the larger
deviation. O4-10 counts `unknown` rows so a silent slide into permanent `unknown` is visible.

**Rejected: producer-side in-memory flip state** (R3). A restart loses it while the SQL's run
continues across restarts, and `save_staging_mech_directive` mints its own time and returns no
timestamp (P52), so a second stamp would have to be threaded through it.

**Rejected: a date window on the read** (R4, R5). A window can only move the computed run start
*later*, to the window's own edge, and any window much larger than 660 s leaves the class `repeat`
either way. Rev 1 rejected a window for the wrong reason and R5 supersedes that reasoning.

**Rejected: an index on `(instrument, generated_at)`** (R2). It is a migration, for a query that
runs once per 600 s loop (P35).

### O4-5. Three payload keys, written in one place, mech signals only

**Decision.** A new module-level helper in `main.py`, called from the delivery function **before**
`save_signal`. It writes all three keys together, or none:

```python
async def _mark_reemission(signal: dict, suppress_first_loop: bool) -> None:
    """Stamp the D517 re-emission cohort onto a mech signal, in place."""
    if signal.get("ai_provider") != "mech":
        return
    try:
        signal_ts = datetime.fromisoformat(signal["timestamp"]).astimezone(timezone.utc)
        run_start = await directive_run_start(signal.get("instrument") or "", signal_ts)
        cls, seconds = classify_reemission(signal_ts, run_start)
    except Exception:
        logger.exception("reemission classify failed id=%s", signal.get("id"))
        cls, seconds = "unknown", None
    signal["reemission_class"] = cls
    signal["reemission_seconds_since_flip"] = seconds
    signal["reemission_suppressed"] = _first_loop_broadcast_suppressed(
        signal, suppress_first_loop
    )
```

- `reemission_class`: one of `"first"`, `"repeat"`, `"unknown"`.
- `reemission_seconds_since_flip`: `float`, or `None` when the class is `unknown`.
- `reemission_suppressed`: `bool`, always present on a mech signal.

**All three are always present on a mech signal and always absent otherwise.** Rev 1 made
`reemission_suppressed` present only when true, mirroring `reversal_against_position`. Rev 2 makes it
unconditional because three consumers read it and a tri-state (`true` / `false` / absent) is a third
case each of them would have to handle: `(payload->>'reemission_suppressed')::boolean` in the weekly
SQL, `.get("reemission_suppressed")` on the tracked dict in O4-7, and the wire key in O4-6. One write
site, one shape.

**Why the keys need no schema change.** `save_signal` stores the whole dict in the JSON `payload`
column (P45), so the marker is queryable as `payload->>'reemission_class'` with no migration (P46,
R1). It survives a restart because `rehydrate_active_signals` writes payloads back verbatim (P15).

⚠️ **A signal that predates this deploy is rehydrated with none of these keys** (P16), so every
consumer must treat "absent" as "not classified" and never as "not suppressed by decision". Both
consumers do: the SQL classifies from the directive table regardless (R12), and `.get(...)` on the
tracked dict returns `None`, which is falsy.

**Rejected: a column on `signals`** (R1).

### O4-6. A withheld signal is persisted, keeps `OUTCOME_EMITTED`, stays on the bus, and is marked on the wire

Four separate calls.

- **Persisted: yes, unconditionally, and the save is inside the same `try/except` it is in today.**
  The marker lives in the payload (O4-5), the weekly re-check scores the row, and rehydration needs
  it (P15). Not persisting would make the withheld cohort unscorable, which is the same failure as
  skipping the `_active_signals` insert one layer down.
- **`signal_attempts`: unchanged** (R11). The attempt row is written inside `generate_signal` before
  the loop can classify (P5), and `OUTCOME_EMITTED` never meant "delivered": the cooldown already
  records it for a signal that is neither saved nor sent (P6). **Rejected:** a new
  `OUTCOME_RECORDED_NOT_SENT` constant, which is a new contract for existing readers with no reader
  that needs it; and `suppressed_duplicate=True`, which would fold this cohort into the cooldown's,
  the one cohort it must stay distinct from.
- **Event bus: unchanged.** `SignalGenerated` is published at `orchestrator.py:1768-1776`, before the
  loop has classified anything (P4), so the live frame cannot carry the marker and is not asked to.
- **The wire gains the marker on the two full-payload surfaces.** `_PASSTHROUGH_KEYS` in
  `websocket/serializers.py:386-396` gains `"reemission_class"`, `"reemission_seconds_since_flip"`
  and `"reemission_suppressed"`. That marks `normalize_signal_full` (P38), which is the detail reply
  and the shape the signal card reads (P44). It does **not** mark the live `SIGNAL_CREATED` frame in
  practice, because that frame is serialized at publish time (P4) before the keys exist, and it does
  not mark `normalize_signal_summary`, which does not read the tuple at all (P39, R6).

  ⚠️ **P39 refutes what both the Fable leg's B1 and the adjudication's A1 assert**, which is that
  both normalizers read the tuple. The Codex leg was right and narrower. Adjudication item 3 is
  closed by this change plus that correction, not by the change alone.
- **`signal_events`: unchanged.** `_persist_signal_event` is its own subscriber (P32, P33), so a
  withheld signal's stop and target hits are scored exactly like a delivered one's. This is the
  outcome half of O4-8b.

### O4-6b. Scope: "not delivered on Telegram", and the dashboard is a deliberate exemption

**Decision, and it is mine.** O4 withholds Telegram delivery and nothing else. **The dashboard keeps
showing withheld signals**, marked where the payload reaches it, and no frontend file is edited
(R16).

**Why this is a reasoned exemption and not an oversight.** The dashboard's reader is the operator and
the developer, not the trader on the phone. D517 deletes a negative-edge cohort from what the trader
acts on; it says nothing about what the desk can see. Hiding the cohort from the dashboard would also
delete the only place a human can eyeball what the rule withheld, which is the opposite of what the
weekly re-check needs.

⚠️ **Rev 1 recorded the live frame as "closed" on the premise that the frontend consumes no
`SignalGenerated` frame. That premise is false** (P42, P43): `useSignalFeed.ts:121` subscribes to
`SIGNAL_CREATED`. The frame is not closed; it is out of scope, for the reason above, and it carries
no marker for a mechanical reason as well (P4). **How a withheld row should render is product text
and belongs to the operator**, so it is not designed here.

The same reasoning settles the monitoring topic: it reaches developers, not the trader, so a note
there would not violate the rule. O4-8 declines it anyway, on its own grounds.

### O4-7. The two Telegram gates, and the lifecycle one reads the tracked dict rather than the event

**The initial-broadcast gate.** A new module-level predicate in `main.py`, written directly below
`_low_tier_broadcast_suppressed`, whose shape it mirrors exactly (flag escape first, then the
predicate):

```python
def _first_loop_broadcast_suppressed(signal: dict, suppress_first_loop: bool) -> bool:
    """True when a first-loop mech re-emission's broadcast should be withheld (D517)."""
    if not suppress_first_loop:
        return False
    return signal.get("reemission_class") == "first"
```

Find the sibling with:

```bash
grep -n "def _low_tier_broadcast_suppressed" src/booksmart/main.py
```

**The lifecycle gate, and this is ruling 3.** A trader who never received the signal must not
receive "target 1 hit" for it. The rule is the LOW tier's, one case over, and the template is
`_signal_update_broadcast_suppressed` with its reasoning in the comment above `on_signal_update`.

```python
def _signal_update_broadcast_suppressed(
    event, broadcast_low: bool, *, tracked_signal: dict | None = None
) -> bool:
    """True when a SignalUpdated Telegram ping should be withheld.

    The first-loop gate reads the TRACKED dict at ping time rather than the event,
    because a lifecycle ping can fire before the live loop has stamped the marker
    (D517). REVERSED is exempt from the LOW gate and NOT from the first-loop one:
    a reversal notice for a signal nobody received is as confusing as its target
    ping.
    """
    if tracked_signal is not None and tracked_signal.get("reemission_suppressed"):
        return True
    if broadcast_low:
        return False
    if str(getattr(event, "update_type", "") or "").upper() == "REVERSED":
        return False
    return str(getattr(event, "confidence", "") or "").upper() == "LOW"
```

The new parameter is keyword-only with a default, so **the five existing arms in
`tests/test_broadcast_gates.py` (P75) keep passing untouched.**

**The accessor it reads through.** A new two-line method on `AIOrchestrator`, written directly after
`get_active_signals` (`orchestrator.py:3933-3934`), which is the accessor it mirrors:

```python
    def get_tracked_signal(self, signal_id: str) -> dict | None:
        """Return a tracked signal dict by id, whatever its status."""
        return self._active_signals.get(signal_id)
```

This is the same lookup the class already performs privately at `orchestrator.py:3437` (P14), given
a public name so `main.py` does not reach into `_active_signals`.

**The call site.** `on_signal_update` at `main.py:5041-5049` (P30) gains one keyword argument.
`orchestrator` is a local of `main()` already bound at `:3161` and in scope here (P22, P23), and
`SignalUpdated.signal_id` is a required field (`core/types.py:834`):

```python
        if _signal_update_broadcast_suppressed(
            event,
            ai_config.broadcast_low_signals,
            tracked_signal=orchestrator.get_tracked_signal(event.signal_id),
        ):
            return
```

⚠️ **Rejected, and this closes the Codex leg's blocker B2: a `delivery_suppressed` field on
`SignalUpdated` populated at the three publish sites.** That is what rev 1 specified, and it is a
real race rather than a stylistic difference. `check_signal_levels` iterates `_active_signals` from
the tick handler (P18, P19, P20) while the marker is only written by the live loop after
`generate_signal` returns (P3, O4-5), so a TARGET_HIT published in that gap would carry
`delivery_suppressed=False` **permanently**, on an event object that is never revisited. Reading the
dict at ping time makes the later mutation authoritative. It also deletes three `orchestrator.py`
edits, the `core/types.py` change, and one mutant.

⚠️ **The residual window is named and NOT closed** (R8, R9). Between the insert at
`orchestrator.py:1765` and `_mark_reemission` running in the delivery leg, a lifecycle ping for that
signal reads a dict with no marker and is delivered. Every available closure is worse: classifying
inside `generate_signal` is what O4-1 rejects and T5 forbids; inferring "pending" from a missing
`reemission_class` misfires on every pre-deploy ACTIVE signal, which rehydrates without one (P16);
and a lock on the hot feed loop is a concurrency change on the highest-risk surface in this plan.
**The failure is one-directional and mild:** a ping is delivered for a signal that will be withheld,
never the reverse, because nothing removes the marker once written (P9).

### O4-8. The trader is told nothing, and this is ruling 1

**Decision, and it is mine.** Option (a): nothing is sent. The rule deletes a negative-edge cohort;
a "we withheld one" notice invites the trader to act on exactly what was withheld, and it doubles
thread volume for no decision the trader can take. **The `logger.info` line stays**, naming the
signal id, instrument, class and seconds since flip, so the withheld event is greppable in the
container log. **It is written at §4 step 6c and grepped at §4 step 12's criterion 4.**

The two alternatives are recorded as rejected rather than open: a note in the shared monitoring
topic (which reaches developers, not the trader, so it would not violate the rule but adds a second
place to read the same thing the log already carries), and a note in the signals thread (which is
the case the decision rejects).

### O4-8b. Withheld rows stay as input to the next evaluation, as their own cohort. Ruling 2

**Decision, and it is mine. This is already true of the code, so the work is to PIN it, not to build
it.** A withheld signal must remain fully scoreable so the next signal-generation evaluation can
treat the withheld rows as a cohort in their own right.

Three mechanisms carry it, and each gets an assertion:

| what it needs | mechanism | pinned by |
|---|---|---|
| the row exists with its marker | `save_signal` stores the whole dict in a JSON column (P45), and the delivery function saves before it branches (O4-6) | T3's persisted-payload arm |
| the cohort is selectable | `payload->>'reemission_suppressed'` needs no schema change (P46) | T7 |
| outcomes keep accruing | `_persist_signal_event` is a separate `SignalUpdated` subscriber from `on_signal_update`, and the Telegram gate returns inside the latter (P32, P33, P34) | T7 |

⚠️ **T7 is the test that makes this a requirement rather than an accident.** Without it, a later
change that folded `_persist_signal_event` into `on_signal_update` would silently stop scoring the
withheld cohort, and nothing would fail.

### O4-9. `AIConfig.suppress_first_loop_delivery`, default `True`, env `AI_SUPPRESS_FIRST_LOOP_DELIVERY`

**Decision.** One new field immediately below `broadcast_low_signals` (P82):

```python
    suppress_first_loop_delivery: bool = True  # env: AI_SUPPRESS_FIRST_LOOP_DELIVERY
```

Locate it with:

```bash
grep -n "broadcast_low_signals" src/booksmart/config.py
```

It is threaded into the delivery function exactly the way `broadcast_low_signals` is: read off
`ai_config` at the call, never off `settings` inside the helper.

**Default `True`, so the deploy activates the rule with `.env.prod` untouched.** That matters
specifically here: an `.env.prod` write is a staged deploy that fires at the next container create
with an unbounded delay (D305, D340), and defaulting the flag off would put the activation behind
exactly that trap for no benefit.

**What it takes effect on.** The code ships only by image rebuild (P85) through `scripts/deploy.ps1`.
The flag is read at container create like every `env_file` value.

**Turning it off in a hurry.** Set `AI_SUPPRESS_FIRST_LOOP_DELIVERY=false` in `.env.prod` with a
targeted `sed -i` on that one key, or hand the edit to the operator; never through the file tools.
Then run the D340 discriminator so no other staged edit fires unnoticed, then recreate the three
product containers. **Off still classifies and still stamps `reemission_class`**, so the agreement
check keeps getting rows during a rollback; only `reemission_suppressed` goes false.

**Golden snapshot.** `tests/test_config_golden_snapshot.py` renders `AIConfig()` and compares against
`tests/fixtures/golden_config_gc.json` byte for byte, so the fixture gains one line. It sorts between
`specialist_timeout_seconds` and `value_reject_enabled` (P83). **The fixture is edited by hand and
never regenerated**, and `docs/golden-config-provenance.md` gains a "new field" entry in the shape
its existing entries use.

**Rejected: a template key under `config/templates/`.** `config/` is a live bind mount, so a rollback
would take effect at the next process start of whichever container restarts first, which is a
half-state with no discriminator. **Rejected: no flag at all**, which makes rollback a rebuild.
**Rejected: default `False`**, which puts activation behind an `.env.prod` write.

### O4-10. The weekly re-check reads the rule's verdict beside the SQL's

**Decision.** Four changes, all in `scripts/`, none of them altering the published split.

1. `scripts/sql/signal_directive_lag.sql` reads
   `COALESCE((s.payload->>'timestamp')::timestamptz, s.generated_at)` in place of `s.generated_at`
   at `:40-41` and `:46` (O4-3).
2. The same file's two `JOIN`s at `:43-49` and `:50` become `LEFT JOIN`, so a signal that cannot be
   attached is reported unclassified instead of dropped (P60). Behaviour-preserving for the Python
   consumer, which skips an empty `mins_since_flip` cell (P65, P66).
3. It emits three new columns: `EXTRACT(EPOCH FROM (... - r.run_start)) AS seconds_since_flip`,
   `s.payload->>'reemission_class' AS rule_class`, and
   `(s.payload->>'reemission_suppressed')::boolean AS rule_suppressed`.
4. `scripts/reemission_split.py` keeps `FIRST_LOOP_MINUTES = 10.0` and its split **exactly as they
   are** (R14), and gains a separate `FIRST_LOOP_SECONDS = 660.0` used only by a new "rule agreement"
   block that prints five numbers: rows carrying a `rule_class`; disagreements between `rule_class`
   and the 660 s bound; the `unknown` count; the withheld count; and **the count of rows in
   `[603.0, 660.0)`**, which is O4-2's falsifier.

Forward-only: pre-deploy rows carry no keys and are classified by the SQL as they are today (R12).

**Rejected: a shadow arm** (R13) and **a backfill** (R12).

### O4-11. The other delivery paths are outside the population or unchanged

- **Episode emission** (`signals/episode_emission.py`, `fan_out`): its payload carries neither
  `ai_provider` nor `entry_price`, so it is outside the population the SQL selects (P59) and the
  `ai_provider != "mech"` guard in `_mark_reemission` excludes it. Untouched.
- **Shadow loop**: the shadow orchestrator is constructed only under `signal_shadow_enabled` and its
  delivery target returns early without a staging thread. Untouched.
- **Telegram broadcast**: `bot.broadcast_signal` has exactly one call site (P27), the one this plan
  gates.
- **WebSocket**: covered by O4-6 and O4-6b, marked rather than withheld.

### O4-12. No collision with `tasks/placement-path-parse-plan.md`

That plan edits the body of `_init_placement_path` (`orchestrator.py:4060`). **This plan makes
exactly one edit to `orchestrator.py`: it inserts `get_tracked_signal` after `get_active_signals`,
which ends at `:3934`.** Rev 1 would have edited the three `SignalUpdated` sites as well; rev 2 does
not (O4-7). No ordering constraint between the two plans, and whichever lands second re-anchors on
the identifiers rather than on the numbers.

### O4-13. Test strategy: one prefactor, nine tests, thirteen mutants

**The prefactor, and it touches no test file.** §4 step 1 extracts `main.py:5799-5827` into a
module-level `async def _persist_and_deliver_live_signal(...) -> str` returning `"delivered"` or
`"withheld_low"`, with the loop calling it once. Same statements, same order, same log lines, so it
is behaviour-preserving by construction. **It is safe by measurement as well:** the two AST tests in
`tests/test_specialist_live_runtime.py` assert on `generate_signal`'s kwargs and on
`_record_stale_feed_skip`, and neither reads the delivery block (P78, P79), so no assert moves. This
closes adjudication item 10, which asked for a verify that can actually see the move.

⚠️ **A prefactor's test edit is evidence about the TEST only once the prefactor is shown to be
behaviour-preserving**, so step 1's verify is a full suite run with an unchanged pass count, not a
name census.

**Sizes are declared, and `bd_session` is not small.** Anything touching the store, a socket, a
subprocess, a sleep or the wall clock gets `@pytest.mark.medium` (300 s). ⚠️ **The directory default
for `tests/signals/`, `tests/ai/` and `tests/websocket/` is small** (P74), so a `bd_session` test in
those directories needs the marker written explicitly; unmarked it inherits a 30 s budget it has no
right to. Declaring two sizes raises, so put the marker on the function, never on the function *and*
the module.

**Assertions go through seams**: return values, the repository's public reads, a broadcast recorder,
the wire normalizers, and the `MECH_POSITION_OPEN` verdict. **Private state may arrange, never
assert** - `scripts/test_hygiene.py` refuses an added `assert` that reads another object's private
attribute (P84), and `tests/ai/test_mech_candidate.py:508-522` is the precedent for the legal
private *arrange* (P77).

| id | file | size | what it pins |
|---|---|---|---|
| T0 | `tests/signals/test_reemission_repository.py` (new; `bd_session`, `StagingMechDirectiveModel` rows constructed directly per P53) | medium | `directive_run_start`, seven arms: one row returns its own time; SHORT,SHORT,LONG,LONG returns the first LONG's time; an `at` earlier than the newest row picks the run in force at `at`; a NULL-to-LONG transition is a flip; another instrument's rows are ignored; no rows returns `None`; all-same-bias returns `None` |
| T2 | `tests/signals/test_reemission.py` (new) | small | `classify_reemission`: 659.999 s is `first`, 660.0 s is `repeat`, 0.0 s is `first`, `run_start=None` is `("unknown", None)`, and the seconds value is returned unrounded |
| T3 | `tests/test_live_delivery.py` (new; real `save_signal`, an async recorder in place of `bot`, and **directive rows built as `StagingMechDirectiveModel` and added to the session directly, never through `save_staging_mech_directive`**, which mints its own `generated_at` and takes no timestamp (P52, P53)) | medium | `_persist_and_deliver_live_signal`, six arms: flag on and `first` returns `"withheld_first_loop"` with an empty recorder and `reemission_suppressed is True` in the persisted payload; `repeat` returns `"delivered"` with `reemission_suppressed is False`; flag off and `first` returns `"delivered"` with `reemission_class == "first"`; a non-mech signal carries no `reemission_*` key at all; `directive_run_start` raising gives `"unknown"` and `"delivered"`; a LOW signal that is `repeat` returns `"withheld_low"` |
| T1 | `tests/ai/test_mech_candidate.py` (extend; the harness at P76; directive row built as `StagingMechDirectiveModel` directly, per P53) | medium | **the D517 constraint seam**: a directive row 300 s old, a real `generate_signal(..., brief_producer="mech")`, then the delivery function with a recorder, asserting nothing was broadcast, then `_build_mech_candidate` for the next slot asserting `failed_gate == "MECH_POSITION_OPEN"` |
| T4 | `tests/test_broadcast_gates.py` (extend; five existing arms untouched, P75) | small | `_signal_update_broadcast_suppressed`, five arms: a withheld tracked signal suppresses TARGET_HIT; it suppresses REVERSED too; it suppresses even with `broadcast_low=True`; `reemission_suppressed False` with a HIGH event does not suppress; `tracked_signal=None` does not suppress |
| T5 | `tests/test_specialist_live_runtime.py` (extend) | small | the tripwire: `inspect.getsource(AIOrchestrator.generate_signal)` contains neither `"reemission"` nor `"directive_run_start"`, and `main.py`'s AST holds exactly one call to `_persist_and_deliver_live_signal` |
| T6 | `tests/test_config_golden_snapshot.py` (extend; one function, `test_suppress_first_loop_delivery_defaults_on_and_binds_from_env`, written out at step 3c) | small | `AIConfig().suppress_first_loop_delivery is True` under a scrubbed env, and `AI_SUPPRESS_FIRST_LOOP_DELIVERY=false` binds it to `False` |
| T7 | `tests/test_specialist_live_runtime.py` (extend) | small | **O4-8b**: `main.py`'s AST holds exactly two `event_bus.subscribe(SignalUpdated, ...)` calls, with handlers `on_signal_update` and `_persist_signal_event`, and `_persist_signal_event`'s own source names neither the Telegram gate nor `reemission`. This is what makes "outcomes accrue for a withheld signal" a requirement rather than an accident |
| T8 | `tests/websocket/test_reemission_keys.py` (new; mirrors `tests/websocket/test_signal_bias_keys.py`, P80; three functions, written out at step 3d) | small | `test_both_full_paths_forward_every_reemission_value_verbatim`: both full paths forward all three keys verbatim. `test_an_unmarked_signal_gains_no_reemission_key_on_either_full_path`: they are omitted when absent. `test_the_summary_path_carries_no_reemission_key_by_design`: a deliberate control for R6, so `normalize_signal_summary` carries none of them |

⚠️ **T7's AST assertion is the only pin on ruling 2's outcome half, because `_persist_signal_event`
is a closure inside `register_indicator_output_handlers` (`main.py:1597`) and cannot be imported.**
That is a real limitation and it is stated rather than hidden: the test proves the two subscriptions
are distinct and that the persistence handler does not consult the gate, which is exactly the
property that would be lost if somebody folded them together. It does not execute the write.

**Mutants. Each is applied at the seam a user observes, run, confirmed to kill the named test, and
reverted.** Aiming at the line a test names lets the test choose its own mutant, which is circular.

| id | mutant, applied to the shipped code | killed by |
|---|---|---|
| M1 | insert `return None` before `orchestrator.py:1765` on the suppression path (the cooldown copy) | T1: `failed_gate` is not `MECH_POSITION_OPEN`, because the head was never tracked |
| M1b | `del self._active_signals[signal["id"]]` immediately after `:1765` | T1, same assert |
| M2 | `_persist_and_deliver_live_signal` returns before `save_signal` when the signal is withheld | T3 arm 1: the payload read comes back `None` |
| M3 | `FIRST_LOOP_SECONDS = 600.0` | T2's 659.999 s arm |
| M3b | `<=` in place of `<` in `classify_reemission` | T2's 660.0 s arm |
| M4 | `directive_run_start` filters `<= datetime.now(timezone.utc)` in place of `<= at` | T0 arm 3 |
| M5 | `_first_loop_broadcast_suppressed` drops the `suppress_first_loop` escape | T3 arm 3 |
| M6 | `_mark_reemission`'s `except` sets `cls = "first"` (fail closed) | T3 arm 5 |
| M7 | `_mark_reemission` drops the `ai_provider != "mech"` guard | T3 arm 4 |
| M8 | `get_tracked_signal` returns `None` unconditionally | T4 arm 1 |
| M9 | `_signal_update_broadcast_suppressed` ignores `tracked_signal` | T4 arm 1 |
| M10 | `_mark_reemission` is called after `save_signal` instead of before | T3 arm 1: the persisted payload has no `reemission_suppressed` |
| M11 | drop `"reemission_suppressed"` from `_PASSTHROUGH_KEYS` | T8's `test_both_full_paths_forward_every_reemission_value_verbatim` on both the live and the history assert |

## 4. Steps

Fourteen steps, numbered 0 to 13. **Each one is a single commit unless its heading says otherwise**,
and each carries the exact commit subject and body to use. Update this file's STATUS block (`DONE`
with the sha, and a fresh `NEXT`) in the same commit as the step it describes.

**Every shell command below runs in PowerShell** unless it is explicitly a `git` line. Two reasons,
both measured on this host: Git Bash rewrites container-side absolute paths such as `/tmp/lag.sql`
into host paths, which returns "can't open file" and reads like a failed copy; and the Bash tool
intermittently accepts a command and executes nothing, returning empty output. **Lead each batch
with `git log --oneline -1`, whose empty output is impossible**, so a dead shell announces itself
before you read an empty `ruff` as a pass.

---

### Step 0: baseline and the bound falsifier, no commit

⚠️ **This step can STOP the whole task, and it runs before any code is written**, because its result
decides whether `FIRST_LOOP_SECONDS = 660.0` is still the right constant.

**0a. Confirm the tree is green before you touch it.** A test already failing before your work
starts is a STOP condition.

```powershell
git log --oneline -1
$env:PYTHONPATH="src"; python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
```

Expected: a sha and a subject; then `NNNN passed` with no failures; then `All checks passed!`.
⚠️ **`--no-cache` is load-bearing.** Without it ruff can report clean on a tree that is not, because
its cache is keyed on mtime. ⚠️ **A clean ruff run and a dead shell look identical**, which is why
the `git log` line goes first.

**0b. Capture the current directive-lag CSV.** This is the existing instrument, unchanged, and step
9 diffs against it.

```powershell
docker compose --env-file .env.prod -p booksmart cp scripts/sql/signal_directive_lag.sql timescaledb:/tmp/lag.sql
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -f /tmp/lag.sql > "$env:TEMP\lag-before.csv"
(Import-Csv "$env:TEMP\lag-before.csv").Count
```

Expected: a count of at least 176 and growing. ⚠️ **Run this from PowerShell only.** Under Git Bash
the container path `/tmp/lag.sql` is rewritten and psql answers "No such file or directory", which
looks like the `cp` failed when it did not.

**0c. Run the falsifier for O4-2's bound.**

```powershell
$rows = Import-Csv "$env:TEMP\lag-before.csv"
($rows | Where-Object {
    $_.mins_since_flip -ne '' -and
    [double]$_.mins_since_flip -gt 10.0 -and
    [double]$_.mins_since_flip -le 11.0
}).Count
```

**Expected: `0`.** The CSV reports minutes rounded to one decimal, so this band is seconds
`[603, 663)`; it over-covers the `[603, 660)` the bound cares about by at most three seconds, and
over-covering is the safe direction for a falsifier.

⛔ **If the count is not 0, STOP.** Report the count, the offending ids and their `mins_since_flip`
values, and do not choose a different bound yourself. O4-2 rests on that band being empty (P67, P68,
P69), and a non-empty band means the measurement the decision was taken on no longer holds.

---

### Step 1. Prefactor: extract the delivery leg. Touches no test file.

**File:** `src/booksmart/main.py`. **Locate:**

```powershell
git log --oneline -1
Select-String -Path src\booksmart\main.py -Pattern '"specialist_live"\] = True'
Select-String -Path src\booksmart\main.py -Pattern "def _low_tier_broadcast_suppressed"
```

**1a. Add this function at module level, directly below `_signal_update_broadcast_suppressed`.** It
is the block that exists today, moved, with nothing added:

```python
async def _persist_and_deliver_live_signal(
    signal: dict,
    *,
    bot,
    ai_config,
    snapshot,
    slot_at,
) -> str:
    """Persist a live specialist signal and broadcast it unless a gate withholds it.

    Returns:
        "delivered" or "withheld_low".
    """
    from .signals.repository import save_signal as _save_signal

    signal["specialist_live"] = True
    signal["specialist_cycle_id"] = snapshot.cycle_id
    signal["specialist_panel_id"] = snapshot.panel_id
    signal["specialist_source_killzone"] = snapshot.source_killzone
    signal["specialist_bias_generated_at"] = snapshot.generated_at.isoformat()
    try:
        signal_id = await _save_signal(signal)
        logger.info(
            "Specialist live signal persisted: id=%d type=%s slot=%s cycle_id=%s",
            signal_id,
            signal.get("signal_type", ""),
            slot_at.isoformat(),
            snapshot.cycle_id,
        )
    except Exception:
        logger.exception(
            "Failed to persist specialist live signal for slot %s",
            slot_at.isoformat(),
        )

    if _low_tier_broadcast_suppressed(signal, ai_config.broadcast_low_signals):
        logger.info(
            "LOW-tier signal id=%s not broadcast (AI_BROADCAST_LOW_SIGNALS off)",
            signal.get("id"),
        )
        return "withheld_low"
    await bot.broadcast_signal(signal)
    return "delivered"
```

The local `from .signals.repository import save_signal` is deliberate and matches the file's own
convention: every `.signals.*` import in `main.py` is function-local, and `save_signal` today is
imported inside the loop coroutine for the same reason.

**1b. Replace the original block (the 29 lines from `signal["specialist_live"] = True` through
`await bot.broadcast_signal(signal)`) with the single call:**

```python
                await _persist_and_deliver_live_signal(
                    signal,
                    bot=bot,
                    ai_config=ai_config,
                    snapshot=snapshot,
                    slot_at=slot_at,
                )
```

**Verify:**

```powershell
git log --oneline -1
git diff --stat
@(Select-String -Path src\booksmart\main.py -Pattern '"specialist_live"\] = True').Count
@(Select-String -Path src\booksmart\main.py -Pattern "_persist_and_deliver_live_signal").Count
python -c 'import ast; t=ast.parse(open("src/booksmart/main.py",encoding="utf-8").read()); d=[n for n in t.body if isinstance(n,(ast.AsyncFunctionDef,ast.FunctionDef)) and n.name=="_persist_and_deliver_live_signal"]; c=[n for n in ast.walk(t) if isinstance(n,ast.Call) and getattr(n.func,"id","")=="_persist_and_deliver_live_signal"]; print("defs",len(d),"calls",len(c))'
$env:PYTHONPATH="src"; python -m pytest tests -q
```

Expected, in order: a sha; `git diff --stat` naming `src/booksmart/main.py` and nothing else; `1`;
`2`; `defs 1 calls 1`; and the **same pass count as step 0a**.

⚠️ **The three middle checks are the ones that can actually see the move, and they are here because
the green suite cannot.** The specialist live loop is instantiated by no test, so a suite that stays
green is equal evidence for a good prefactor and for one that left the original block behind. Read
them this way:

| check | expected | what a wrong answer means |
|---|---|---|
| count of `"specialist_live"] = True` | **1** | `2` means 1b was not done and the block is now in two places, which is the failure mode that ships a double send. `0` means the moved text was altered |
| count of `_persist_and_deliver_live_signal` | **2** | the `def` and the one call. `1` means the call site was not written; `3` or more means a second caller exists, which O4-1 forbids |
| `defs 1 calls 1` | exactly that | `defs 0` means the function landed nested inside another function rather than at module level, which is the `_persist_signal_event` mistake and makes the function untestable by import |

⛔ **If any existing test needs an edit to an ASSERT, STOP and report it (S3).** That is the
change-detector signal this prefactor exists to produce, and it must not be edited away. An edit to
an import or a name is not that signal and does not apply here, because nothing moves across module
boundaries.

**Commit:**

```
refactor(signals): extract the live delivery leg

Move the persist-and-broadcast block out of the specialist live loop into
_persist_and_deliver_live_signal so the D517 first-loop rule has a seam it
can be tested at. Same statements, same order, same log text; no test file
is touched.
```

---

### Step 2: tripwires T5 and T7, which pass immediately by design

⚠️ **These two are NOT red tests and their red state is not claimed.** They pin structure that is
already true, so that a later change cannot quietly undo it. Committing them here, before the rule
exists, is what makes them tripwires rather than descriptions.

**File:** `tests/test_specialist_live_runtime.py`, appended at the end. `_generate_signal_calls_in_main`
at the top of that file is the AST idiom being mirrored.

```python
def test_generate_signal_does_not_carry_the_reemission_rule():
    """D517's rule lives in the delivery leg, never in the producer.

    A suppression written inside generate_signal would sit fifty lines below a
    cooldown that returns None, and the first refactor towards that shape stops
    the signal being tracked at all, which is what MECH_POSITION_OPEN keys on.
    """
    import inspect

    from booksmart.ai.orchestrator import AIOrchestrator

    source = inspect.getsource(AIOrchestrator.generate_signal)
    assert "reemission" not in source, (
        "generate_signal names the re-emission rule; it belongs in "
        "main._persist_and_deliver_live_signal, see plan O4-1"
    )
    assert "directive_run_start" not in source, (
        "generate_signal reads the directive run; it belongs in "
        "main._persist_and_deliver_live_signal, see plan O4-1"
    )


def test_the_live_loop_delivers_through_exactly_one_seam():
    """One delivery call, so the rule has one place to sit."""
    import ast
    import inspect

    import booksmart.main as main_module

    tree = ast.parse(inspect.getsource(main_module))
    calls = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "_persist_and_deliver_live_signal"
    ]
    assert len(calls) == 1, (
        f"expected exactly one _persist_and_deliver_live_signal call, found {len(calls)}"
    )


def test_signal_updates_are_persisted_by_a_subscriber_of_their_own():
    """D517 ruling 2: a withheld signal keeps accruing outcomes.

    on_signal_update carries the Telegram gate and returns early. If the two
    handlers were ever folded together, a withheld signal would stop being
    scored and nothing else in the suite would fail.
    """
    import ast
    import inspect

    import booksmart.main as main_module

    source = inspect.getsource(main_module)
    tree = ast.parse(source)
    handlers = [
        node.args[1].id
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "subscribe"
        and len(node.args) == 2
        and isinstance(node.args[0], ast.Name)
        and node.args[0].id == "SignalUpdated"
        and isinstance(node.args[1], ast.Name)
    ]
    assert sorted(handlers) == ["_persist_signal_event", "on_signal_update"], (
        f"expected two distinct SignalUpdated subscribers, found {sorted(handlers)}"
    )
    persist = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.AsyncFunctionDef)
        and node.name == "_persist_signal_event"
    )
    body = ast.get_source_segment(source, persist) or ""
    assert "_signal_update_broadcast_suppressed" not in body, (
        "the persistence handler must not consult the Telegram gate"
    )
```

All three are **small** and need no size marker: `tests/` defaults to small and none of them touches
the store, a socket, or the clock.

**Verify:**

```powershell
git log --oneline -1
$env:PYTHONPATH="src"; python -m pytest tests/test_specialist_live_runtime.py -q
```

Expected: all pass, including the three new ones. ⚠️ **If
`test_the_live_loop_delivers_through_exactly_one_seam` fails with `found 0`, step 1 was not
committed.**

**Commit:**

```
test(signals): pin the rule out of generate_signal

Three structural tripwires: the producer never names the re-emission rule,
the live loop has exactly one delivery seam, and SignalUpdated keeps two
distinct subscribers so a withheld signal still accrues outcomes. All three
pass now by construction; they exist to fail later.
```

---

### Step 3. Red A: the tests that fail on a symbol that does not exist yet.

Four tests, one commit. **Write them exactly as given.** Deriving a test from an implementation that
does not exist yet is impossible, which is the point of ordering it this way.

**3a. `tests/signals/test_reemission.py`** (new file, small):

```python
"""D517 first-loop classification."""

from datetime import datetime, timedelta, timezone

from booksmart.signals.reemission import FIRST_LOOP_SECONDS, classify_reemission

_RUN_START = datetime(2026, 9, 8, 12, 0, 0, tzinfo=timezone.utc)


def test_a_signal_just_inside_the_bound_is_the_first_of_its_run():
    cls, seconds = classify_reemission(
        _RUN_START + timedelta(seconds=659.999), _RUN_START
    )
    assert cls == "first"
    assert seconds == 659.999


def test_a_signal_exactly_on_the_bound_is_a_repeat():
    cls, _ = classify_reemission(_RUN_START + timedelta(seconds=660.0), _RUN_START)
    assert cls == "repeat"


def test_the_flip_instant_itself_is_the_first_of_its_run():
    cls, seconds = classify_reemission(_RUN_START, _RUN_START)
    assert cls == "first"
    assert seconds == 0.0


def test_an_unattached_signal_is_unknown_and_carries_no_seconds():
    assert classify_reemission(_RUN_START, None) == ("unknown", None)


def test_the_bound_is_the_one_the_plan_decided():
    assert FIRST_LOOP_SECONDS == 660.0
```

**3b. `tests/signals/test_reemission_repository.py`** (new file, **medium**, seven arms):

```python
"""directive_run_start over booksmart_data.staging_mech_directives."""

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.booksmart_data_models import StagingMechDirectiveModel
from booksmart.signals.repository import directive_run_start

pytestmark = pytest.mark.medium

_T0 = datetime(2026, 9, 8, 8, 0, 0, tzinfo=timezone.utc)


async def _rows(session, *specs, instrument="GCZ6:COMEX"):
    """Insert (minutes_offset, bias) directive rows and flush."""
    for minutes, bias in specs:
        session.add(
            StagingMechDirectiveModel(
                created_at=_T0 + timedelta(minutes=minutes),
                generated_at=_T0 + timedelta(minutes=minutes),
                instrument=instrument,
                brief_mode="mech",
                bias=bias,
            )
        )
    await session.flush()


async def test_a_lone_directive_starts_its_own_run(bd_session):
    async with bd_session.get_bd_session() as db:
        await _rows(db, (0, "LONG"))
    assert await directive_run_start("GCZ6:COMEX", _T0 + timedelta(minutes=5)) == _T0


async def test_the_run_starts_at_the_first_row_of_the_current_bias(bd_session):
    async with bd_session.get_bd_session() as db:
        await _rows(db, (0, "SHORT"), (10, "SHORT"), (20, "LONG"), (30, "LONG"))
    assert await directive_run_start(
        "GCZ6:COMEX", _T0 + timedelta(minutes=35)
    ) == _T0 + timedelta(minutes=20)


async def test_an_earlier_at_reads_the_run_that_was_in_force_then(bd_session):
    async with bd_session.get_bd_session() as db:
        await _rows(db, (0, "SHORT"), (10, "LONG"), (20, "SHORT"))
    assert await directive_run_start(
        "GCZ6:COMEX", _T0 + timedelta(minutes=15)
    ) == _T0 + timedelta(minutes=10)


async def test_a_null_bias_transition_counts_as_a_flip(bd_session):
    async with bd_session.get_bd_session() as db:
        await _rows(db, (0, None), (10, "LONG"))
    assert await directive_run_start(
        "GCZ6:COMEX", _T0 + timedelta(minutes=15)
    ) == _T0 + timedelta(minutes=10)


async def test_another_instruments_directives_are_invisible(bd_session):
    async with bd_session.get_bd_session() as db:
        await _rows(db, (0, "SHORT"), (10, "LONG"), instrument="ESZ6:CME")
        await _rows(db, (20, "LONG"))
    assert await directive_run_start(
        "GCZ6:COMEX", _T0 + timedelta(minutes=25)
    ) == _T0 + timedelta(minutes=20)


async def test_no_directive_at_all_cannot_be_classified(bd_session):
    assert await directive_run_start("GCZ6:COMEX", _T0) is None


async def test_a_run_with_no_visible_flip_cannot_be_classified(bd_session):
    async with bd_session.get_bd_session() as db:
        await _rows(db, (0, "LONG"), (10, "LONG"), (20, "LONG"))
    assert await directive_run_start("GCZ6:COMEX", _T0 + timedelta(minutes=25)) is None
```

⚠️ **`bd_session` is the fixture from `tests/conftest.py`; it yields the module
`booksmart.core.booksmart_data`, not a session.** So `bd_session.get_bd_session()` is the session
context manager, and it is the same `get_bd_session` that `signals/repository.py:13` imports. Copy
the idiom from an existing user before guessing:

```powershell
Select-String -Path tests\signals\test_emission_wiring.py -Pattern "bd_session"
```

⚠️ **The `pytest.mark.medium` is required.** `tests/signals/` defaults to small (a 30 s budget), and
a store-backed test has no right to that budget.

**3c. `tests/test_config_golden_snapshot.py`** (extend, small). Copy the shape of the file's existing
env-override test, `test_golden_config_snapshot_env_overrides`:

```powershell
Select-String -Path tests\test_config_golden_snapshot.py -Pattern "def test_golden_config_snapshot_env_overrides|_scrub_env"
```

**Append this at the end of the file.** Do not edit any existing test in it, and in particular do not
touch `test_golden_config_snapshot_clean_defaults`; step 4d is what makes that one pass again.

```python
def test_suppress_first_loop_delivery_defaults_on_and_binds_from_env(
    monkeypatch, tmp_path
):
    """The kill switch defaults to ON and the env var can turn it off.

    Default True is the D517 rule shipping in the safe direction: a fresh
    deployment withholds without anybody setting anything. The env arm is what
    section 5.4's rollback line depends on.
    """
    monkeypatch.chdir(tmp_path)
    _scrub_env(monkeypatch)

    from booksmart.config import AIConfig

    assert AIConfig().suppress_first_loop_delivery is True

    monkeypatch.setenv("AI_SUPPRESS_FIRST_LOOP_DELIVERY", "false")
    assert AIConfig().suppress_first_loop_delivery is False
```

⚠️ **`_scrub_env(monkeypatch)` is the load-bearing line.** It deletes every `AI_`-prefixed variable
already in the process environment (`_SCRUB_PREFIXES` at `test_config_golden_snapshot.py:29-34`
includes `AI_`), which is what stops a real `AI_SUPPRESS_FIRST_LOOP_DELIVERY` in the operator's shell
from turning the default arm green for the wrong reason. `monkeypatch.chdir(tmp_path)` is copied from
the file's own two snapshot tests for consistency; it is belt and braces here, because `AIConfig`
declares `model_config = {"env_prefix": "AI_"}` with **no** `env_file` (`src/booksmart/config.py:333`)
and so reads no `.env` of its own. Keep it anyway rather than diverging from the file's shape.

⚠️ **Both `AIConfig()` calls are inside the test body, after the monkeypatching.** `AIConfig` reads
the environment at construction, so a module-scope import is fine but a module-scope *instance* would
be built before either fixture ran. The file already imports its config symbols inside the function
body for this reason; follow it rather than hoisting to the top.

**3d. `tests/websocket/test_reemission_keys.py`** (new file, small). Mirror
`tests/websocket/test_signal_bias_keys.py`, which is the same test for a different key set:

```powershell
Select-String -Path tests\websocket\test_signal_bias_keys.py -Pattern "def _live_frame|def _history_frame"
```

```python
"""The three re-emission keys on both full wire paths, and on neither summary.

The dashboard keeps showing a withheld signal (ruling 4), so the marker has to
reach the surfaces that carry the whole payload. The summary path is a fixed
shape the frontend already parses and is deliberately left alone; the last test
here is the control that keeps it that way.
"""

from datetime import datetime

from booksmart.core.types import SignalGenerated
from booksmart.websocket.serializers import (
    normalize_signal_full,
    normalize_signal_summary,
    serialize,
)

REEMISSION_KEYS = (
    "reemission_class",
    "reemission_seconds_since_flip",
    "reemission_suppressed",
)

_AT = datetime(2026, 9, 8, 14, 30, 0)


def _payload(*, marked: bool) -> dict:
    payload = {
        "id": "080926NY1",
        "instrument": "GCZ6",
        "signal_type": "LONG",
        "confidence": "HIGH",
        "timestamp": _AT.isoformat(),
        "entry_price": 4638.0,
        "targets": [{"label": "TP1", "price": 4646.0, "hit": False}],
        "stop_loss": 4634.0,
        "bias_reasoning": "absorption at the low",
    }
    if marked:
        payload["reemission_class"] = "first"
        payload["reemission_seconds_since_flip"] = 301.5
        payload["reemission_suppressed"] = True
    return payload


def _live_frame(payload: dict) -> dict:
    return serialize(
        SignalGenerated(
            signal_id=payload["id"],
            instrument=payload["instrument"],
            signal_type=payload["signal_type"],
            timestamp=_AT,
            full_signal=payload,
        )
    )


def _history_frame(payload: dict) -> dict:
    return normalize_signal_full(
        {"id": payload["id"], "payload": payload, "generated_at": _AT}
    )


def test_both_full_paths_forward_every_reemission_value_verbatim():
    payload = _payload(marked=True)
    expected = {k: payload[k] for k in REEMISSION_KEYS}
    live = _live_frame(payload)
    history = _history_frame(payload)
    assert {k: live.get(k) for k in REEMISSION_KEYS} == expected
    assert {k: history.get(k) for k in REEMISSION_KEYS} == expected


def test_an_unmarked_signal_gains_no_reemission_key_on_either_full_path():
    """The omit-when-absent control both serializer comments require."""
    payload = _payload(marked=False)
    live = _live_frame(payload)
    history = _history_frame(payload)
    assert [k for k in REEMISSION_KEYS if k in live] == []
    assert [k for k in REEMISSION_KEYS if k in history] == []


def test_the_summary_path_carries_no_reemission_key_by_design():
    """Control for R6. The list wire shape does not change.

    normalize_signal_summary builds a fixed object and does not read
    _PASSTHROUGH_KEYS. Adding the marker there would change the shape for every
    signal, and nothing on the frontend reads it.
    """
    summary = normalize_signal_summary(
        {"id": "080926NY1", "payload": _payload(marked=True), "generated_at": _AT}
    )
    assert [k for k in REEMISSION_KEYS if k in summary] == []
```

**Verify:**

```powershell
git log --oneline -1
$env:PYTHONPATH="src"; python -m pytest tests/signals/test_reemission.py tests/signals/test_reemission_repository.py tests/websocket/test_reemission_keys.py tests/test_config_golden_snapshot.py -q
```

**Expected red, and this is what a correct red looks like here:**

| test | fails with |
|---|---|
| every test in `tests/signals/test_reemission.py` | collection error, `ModuleNotFoundError: No module named 'booksmart.signals.reemission'` |
| every test in `tests/signals/test_reemission_repository.py` | collection error, `ImportError: cannot import name 'directive_run_start' from 'booksmart.signals.repository'` |
| `test_suppress_first_loop_delivery_defaults_on_and_binds_from_env` | `AttributeError: 'AIConfig' object has no attribute 'suppress_first_loop_delivery'`, on the first assert |
| `test_both_full_paths_forward_every_reemission_value_verbatim` | `AssertionError`, and the diff pytest prints has `None` on the left for all three keys against `'first'`, `301.5` and `True` on the right. **Not** a `KeyError`: the test reads `live.get(k)`, so a missing key arrives as `None` |
| `test_an_unmarked_signal_gains_no_reemission_key_on_either_full_path` | **passes already.** It is the omit-when-absent control and must stay green through step 4 |
| `test_the_summary_path_carries_no_reemission_key_by_design` | **passes already.** It is the R6 control and must stay green through step 4 |

⚠️ **Two of the four new arms are green at the red step, and that is correct rather than a mistake to
fix.** A control's job is to be green before and after; if either of them is red here, the mirror was
copied wrong and `tests/websocket/test_signal_bias_keys.py` is the file to re-read.

**The summary line to expect is `2 failed, <n> passed, 2 errors`.** The two errors are the two
collection failures, which pytest counts as errors and not as failures. `<n>` is more than two,
because `tests/test_config_golden_snapshot.py` carries four pre-existing tests that keep passing;
do not read the passing count as a total for the new file.

⛔ **If a test fails for any other reason, fix the test, not the plan, and do not proceed.** A red
that fails for the wrong reason proves nothing.

**Commit:**

```
test(signals): add the failing re-emission plumbing tests

Red for the D517 classifier, the directive-run read, the config flag and
the wire keys. Every arm fails on a symbol that does not exist yet; the
summary-path arm is a control that passes now and must keep passing.
```

---

### Step 4: green A, the plumbing

**4a. New file `src/booksmart/signals/reemission.py`:**

```python
"""First-loop re-emission classification for mech signals (D517)."""

from __future__ import annotations

from datetime import datetime

FIRST_LOOP_SECONDS = 660.0
"""Bound on the first loop after a directive flip. See plan O4-2 for the margin."""


def classify_reemission(
    signal_ts: datetime, run_start: datetime | None
) -> tuple[str, float | None]:
    """Classify a mech signal against the start of its directive run.

    Args:
        signal_ts: the signal's own timestamp, tz-aware UTC.
        run_start: the first directive of the run in force, or None.

    Returns:
        ("first" | "repeat" | "unknown", seconds since the flip or None).
    """
    if run_start is None:
        return ("unknown", None)
    seconds = (signal_ts - run_start).total_seconds()
    return ("first" if seconds < FIRST_LOOP_SECONDS else "repeat", seconds)
```

**4b. `src/booksmart/signals/repository.py`:** add `_DIRECTIVE_RUN_SCAN_LIMIT`, `_as_utc` and
`directive_run_start` **exactly as written in O4-4**, placed directly after `get_latest_signal`.
**The import block is not edited**: `datetime`, `timezone`, `select`, `bd_ready`, `bd_degraded`,
`get_bd_session` and `StagingMechDirectiveModel` are all already imported there.

```powershell
Select-String -Path src\booksmart\signals\repository.py -Pattern "async def get_latest_signal"
```

**4c. `src/booksmart/config.py`:** one line below `broadcast_low_signals`:

```python
    suppress_first_loop_delivery: bool = True  # env: AI_SUPPRESS_FIRST_LOOP_DELIVERY
```

**4d. `tests/fixtures/golden_config_gc.json`:** add `"suppress_first_loop_delivery": true,` in the
`ai` block, between `"specialist_timeout_seconds"` and `"value_reject_enabled"`. ⚠️ **Edit this file
by hand. Do not regenerate it.** It is a write-once fixture and regenerating it hides exactly the
drift it exists to catch.

**4e. `docs/golden-config-provenance.md`:** one entry for the new field, in the shape the existing
entries use. ⚠️ `docs/` is gitignored, so check whether this path is already un-ignored:

```powershell
git check-ignore -v docs/golden-config-provenance.md
```

If it prints a rule, the file is invisible to git and the entry needs a `!docs/golden-config-provenance.md`
line in `.gitignore` to be committed. If it prints nothing, the file is tracked and nothing else is
needed.

**4f. `src/booksmart/websocket/serializers.py`:** add three strings to `_PASSTHROUGH_KEYS`:

```python
    "reemission_class",
    "reemission_seconds_since_flip",
    "reemission_suppressed",
```

```powershell
Select-String -Path src\booksmart\websocket\serializers.py -Pattern "_PASSTHROUGH_KEYS"
```

**Verify:**

```powershell
git log --oneline -1
$env:PYTHONPATH="src"; python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
```

Expected: every step-3 test green, whole suite green with the step-0a pass count **plus the new
tests**, and `All checks passed!`.

**Commit:**

```
feat(signals): classify a mech re-emission cohort

Add classify_reemission and directive_run_start, the config flag that will
gate the rule, and the three wire keys. Nothing withholds a signal yet; the
classifier is not called from anywhere in this commit.
```

---

### Step 5. Red B: the tests that fail on behaviour.

**5a. `tests/test_broadcast_gates.py`** (extend, small). ⚠️ **Do not modify the five existing tests.**
The new parameter is keyword-only with a default, so they keep passing untouched.

```python
def test_a_withheld_signals_target_ping_is_withheld_too():
    event = SimpleNamespace(update_type="TARGET_HIT", confidence="HIGH")
    assert _signal_update_broadcast_suppressed(
        event, False, tracked_signal={"reemission_suppressed": True}
    ) is True


def test_a_withheld_signals_reversal_ping_is_withheld_too():
    event = SimpleNamespace(update_type="REVERSED", confidence="HIGH")
    assert _signal_update_broadcast_suppressed(
        event, False, tracked_signal={"reemission_suppressed": True}
    ) is True


def test_the_low_broadcast_flag_does_not_release_a_withheld_signal():
    event = SimpleNamespace(update_type="TARGET_HIT", confidence="HIGH")
    assert _signal_update_broadcast_suppressed(
        event, True, tracked_signal={"reemission_suppressed": True}
    ) is True


def test_a_delivered_signals_ping_is_not_withheld():
    event = SimpleNamespace(update_type="TARGET_HIT", confidence="HIGH")
    assert _signal_update_broadcast_suppressed(
        event, False, tracked_signal={"reemission_suppressed": False}
    ) is False


def test_a_signal_the_orchestrator_no_longer_tracks_is_not_withheld():
    event = SimpleNamespace(update_type="TARGET_HIT", confidence="HIGH")
    assert _signal_update_broadcast_suppressed(
        event, False, tracked_signal=None
    ) is False
```

**5b. `tests/test_live_delivery.py`** (new file, **medium**, six arms):

```python
"""_persist_and_deliver_live_signal: what is saved, and what is sent."""

from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from booksmart.core.booksmart_data_models import StagingMechDirectiveModel
from booksmart.main import _persist_and_deliver_live_signal
from booksmart.signals.repository import get_signal_by_code

pytestmark = pytest.mark.medium

_INSTRUMENT = "GCZ6:COMEX"
_FLIP = datetime(2026, 9, 8, 9, 0, 0, tzinfo=timezone.utc)


class _Recorder:
    """Stands in for the Telegram bot. Records, sends nothing."""

    def __init__(self):
        self.sent = []

    async def broadcast_signal(self, signal):
        self.sent.append(signal)


def _snapshot():
    return SimpleNamespace(
        cycle_id="cyc-1",
        panel_id="pan-1",
        source_killzone="NY",
        generated_at=_FLIP,
    )


def _config(*, suppress=True, broadcast_low=True):
    return SimpleNamespace(
        broadcast_low_signals=broadcast_low,
        suppress_first_loop_delivery=suppress,
    )


def _signal(code, *, offset_seconds, provider="mech", confidence="HIGH"):
    return {
        "id": code,
        "instrument": _INSTRUMENT,
        "signal_type": "LONG",
        "confidence": confidence,
        "ai_provider": provider,
        "entry_price": 3500.0,
        "timestamp": (_FLIP + timedelta(seconds=offset_seconds)).isoformat(),
    }


async def _seed_flip(bd_session):
    """One SHORT then one LONG, so the LONG row is the start of its run."""
    async with bd_session.get_bd_session() as db:
        for minutes, bias in ((-30, "SHORT"), (0, "LONG")):
            db.add(
                StagingMechDirectiveModel(
                    created_at=_FLIP + timedelta(minutes=minutes),
                    generated_at=_FLIP + timedelta(minutes=minutes),
                    instrument=_INSTRUMENT,
                    brief_mode="mech",
                    bias=bias,
                )
            )
        await db.flush()


async def _persisted(code):
    row = await get_signal_by_code(code, _INSTRUMENT)
    assert row is not None, f"signal {code} was not persisted"
    return row["payload"]


async def _deliver(signal, config):
    recorder = _Recorder()
    outcome = await _persist_and_deliver_live_signal(
        signal,
        bot=recorder,
        ai_config=config,
        snapshot=_snapshot(),
        slot_at=_FLIP,
    )
    return outcome, recorder


async def test_a_first_loop_signal_is_saved_and_not_sent(bd_session):
    await _seed_flip(bd_session)
    outcome, recorder = await _deliver(_signal("T3-1", offset_seconds=300), _config())
    assert outcome == "withheld_first_loop"
    assert recorder.sent == []
    payload = await _persisted("T3-1")
    assert payload["reemission_class"] == "first"
    assert payload["reemission_suppressed"] is True


async def test_a_later_loop_signal_is_saved_and_sent(bd_session):
    await _seed_flip(bd_session)
    outcome, recorder = await _deliver(_signal("T3-2", offset_seconds=1800), _config())
    assert outcome == "delivered"
    assert len(recorder.sent) == 1
    payload = await _persisted("T3-2")
    assert payload["reemission_class"] == "repeat"
    assert payload["reemission_suppressed"] is False


async def test_the_flag_off_delivers_a_first_loop_signal_but_still_marks_it(bd_session):
    await _seed_flip(bd_session)
    outcome, recorder = await _deliver(
        _signal("T3-3", offset_seconds=300), _config(suppress=False)
    )
    assert outcome == "delivered"
    assert len(recorder.sent) == 1
    payload = await _persisted("T3-3")
    assert payload["reemission_class"] == "first"
    assert payload["reemission_suppressed"] is False


async def test_a_non_mech_signal_is_never_marked(bd_session):
    await _seed_flip(bd_session)
    outcome, recorder = await _deliver(
        _signal("T3-4", offset_seconds=300, provider="deepseek"), _config()
    )
    assert outcome == "delivered"
    assert len(recorder.sent) == 1
    payload = await _persisted("T3-4")
    assert not [k for k in payload if k.startswith("reemission_")]


async def test_a_failed_directive_read_fails_open(bd_session, monkeypatch):
    await _seed_flip(bd_session)

    async def _boom(instrument, at):
        raise RuntimeError("directive read failed")

    monkeypatch.setattr(
        "booksmart.signals.repository.directive_run_start", _boom
    )
    outcome, recorder = await _deliver(_signal("T3-5", offset_seconds=300), _config())
    assert outcome == "delivered"
    assert len(recorder.sent) == 1
    payload = await _persisted("T3-5")
    assert payload["reemission_class"] == "unknown"
    assert payload["reemission_suppressed"] is False


async def test_a_low_tier_later_loop_signal_is_withheld_by_the_low_gate(bd_session):
    await _seed_flip(bd_session)
    outcome, recorder = await _deliver(
        _signal("T3-6", offset_seconds=1800, confidence="LOW"),
        _config(broadcast_low=False),
    )
    assert outcome == "withheld_low"
    assert recorder.sent == []
    payload = await _persisted("T3-6")
    assert payload["reemission_class"] == "repeat"
```

⚠️ **The monkeypatch target in arm 5 is `booksmart.signals.repository.directive_run_start`, not
`booksmart.main.directive_run_start`.** `_mark_reemission` imports the symbol **inside the
function**, so it is resolved from the repository module at call time and no attribute of that name
ever exists on `booksmart.main`. Patching `booksmart.main` raises `AttributeError` and reads like a
missing implementation.

⚠️ **Assert only through the return string, the recorder, and the persisted payload.**
`scripts/test_hygiene.py` refuses an added `assert` that reads another object's `_private`
attribute, and it runs on the pre-commit hook, so a private assert blocks the commit rather than
failing the test.

**5c. `tests/ai/test_mech_candidate.py`** (extend, **medium**) adds T1, the constraint seam. Locate
the harness and the private-arrange precedent first:

```powershell
Select-String -Path tests\ai\test_mech_candidate.py -Pattern "MECH_POSITION_OPEN|def _orchestrator|def _ctx|_init_bd"
```

⚠️ **Three shape rules this file already sets, and all three are easy to get wrong.** The tests here
are **sync `def`** and reach async code through `asyncio.run(...)`. `_build_mech_candidate` is
**synchronous** and its signature is `(brief, ctx, bias_status, *, instrument=...)`, not
`(instrument, brief, ctx)`, and it is **not awaited**. And `_init_bd` is requested for its side
effect of standing up the store; the neighbouring tests never read its value.

```python
def test_a_withheld_first_loop_signal_still_blocks_the_next_slot(_init_bd):
    """D517's constraint: the rule withholds delivery and nothing else.

    MECH_POSITION_OPEN keys on the tracked signal, so a signal that is recorded
    but not sent must still decline the next slot. If it did not, the rule would
    quietly re-open a position the desk believes is closed.
    """
    from datetime import datetime, timedelta, timezone
    from types import SimpleNamespace

    from booksmart.core.booksmart_data import get_bd_session
    from booksmart.core.booksmart_data_models import StagingMechDirectiveModel
    from booksmart.main import _persist_and_deliver_live_signal

    flip = datetime.now(timezone.utc) - timedelta(seconds=300)

    class _Recorder:
        def __init__(self):
            self.sent = []

        async def broadcast_signal(self, sig):
            self.sent.append(sig)

    recorder = _Recorder()
    o = _orchestrator()

    async def _run():
        async with get_bd_session() as db:
            for offset, bias in ((-1800, "SHORT"), (0, "LONG")):
                db.add(
                    StagingMechDirectiveModel(
                        created_at=flip + timedelta(seconds=offset),
                        generated_at=flip + timedelta(seconds=offset),
                        instrument="GCZ6:COMEX",
                        brief_mode="mech",
                        bias=bias,
                    )
                )
            await db.flush()
        parsed = _brief(bias="LONG", conviction="STRONG")
        signal = await o.generate_signal(
            "GCZ6:COMEX",
            macro_brief_override=(parsed.raw, parsed),
            ctx_override=_ctx(),
            brief_producer="mech",
        )
        assert signal is not None, "the producer made no signal, so there is no seam to test"
        return await _persist_and_deliver_live_signal(
            signal,
            bot=recorder,
            ai_config=SimpleNamespace(
                broadcast_low_signals=True, suppress_first_loop_delivery=True
            ),
            snapshot=SimpleNamespace(
                cycle_id="cyc-1",
                panel_id="pan-1",
                source_killzone="NY",
                generated_at=flip,
            ),
            slot_at=flip,
        )

    outcome = asyncio.run(_run())

    assert outcome == "withheld_first_loop"
    assert recorder.sent == []

    candidate = o._build_mech_candidate(
        _brief(bias="LONG"), _ctx(), None, instrument="GCZ6:COMEX"
    )
    assert candidate["failed_gate"] == "MECH_POSITION_OPEN", (
        "a withheld signal stopped blocking the next slot, so the rule broke "
        "the D517 constraint it was built under"
    )
```

⚠️ **If `_orchestrator()`, `_brief()` or `_ctx()` no longer take these arguments, copy the current
call shape from the neighbouring tests rather than adapting this text.** Those helpers belong to that
file and a peer commit can move them. The assertion is the part that does not change:
`failed_gate == "MECH_POSITION_OPEN"` after a withheld delivery.

**Verify:**

```powershell
git log --oneline -1
$env:PYTHONPATH="src"; python -m pytest tests/test_broadcast_gates.py tests/test_live_delivery.py tests/ai/test_mech_candidate.py -q
```

**Expected red:**

| test | fails with |
|---|---|
| the five new `test_broadcast_gates.py` arms | `TypeError: _signal_update_broadcast_suppressed() got an unexpected keyword argument 'tracked_signal'` |
| `test_live_delivery.py` withheld arms | the recorder is non-empty and the persisted payload has no `reemission_*` key |
| T1 in `test_mech_candidate.py` | the "recorder is empty" assert fails; its `MECH_POSITION_OPEN` assert already passes |

⚠️ **T1's second assert passing at red is correct and is the point**: it establishes that the seam
is intact *before* the rule exists, so when the rule lands, a regression there can only have been
caused by the rule.

**Commit:**

```
test(signals): add the failing first-loop delivery tests

Red for the lifecycle gate, the delivery function's three withheld paths
and the MECH_POSITION_OPEN seam the D517 constraint turns on. The five
existing broadcast-gate arms are untouched.
```

---

### Step 6: green B, the rule

**6a. `src/booksmart/ai/orchestrator.py`:** insert `get_tracked_signal` **exactly as written in
O4-7**, directly after `get_active_signals`. This is the file's only edit in this plan.

```powershell
Select-String -Path src\booksmart\ai\orchestrator.py -Pattern "def get_active_signals"
```

**6b. `src/booksmart/main.py`:** add `_first_loop_broadcast_suppressed` (O4-7) directly below
`_low_tier_broadcast_suppressed`, then `_mark_reemission` (O4-5) directly below that, then replace
`_signal_update_broadcast_suppressed` with the version in O4-7.

`_mark_reemission` needs `classify_reemission` and `directive_run_start`. Import them
function-locally inside `_mark_reemission`, matching the file's convention for `.signals.*`:

```python
    from .signals.reemission import classify_reemission
    from .signals.repository import directive_run_start
```

**6c. `src/booksmart/main.py`, inside `_persist_and_deliver_live_signal`:** add one call after the
five `specialist_*` stamps and **before** the `try:` that saves, and one branch before the LOW one:

```python
    await _mark_reemission(signal, ai_config.suppress_first_loop_delivery)
```

```python
    if signal.get("reemission_suppressed"):
        logger.info(
            "First-loop re-emission id=%s instrument=%s class=%s seconds=%s not broadcast",
            signal.get("id"),
            signal.get("instrument"),
            signal.get("reemission_class"),
            signal.get("reemission_seconds_since_flip"),
        )
        return "withheld_first_loop"
```

Update the docstring's `Returns:` line to name the third value. **The first-loop branch goes before
the LOW branch**, so a signal that is both is logged and reported as the D517 cohort; nothing else
depends on the order, because the persisted marker and not the return string is what the weekly
re-check counts.

**6d. `src/booksmart/main.py`, `on_signal_update`:** pass the tracked signal, exactly as O4-7 shows.

**Verify:**

```powershell
git log --oneline -1
$env:PYTHONPATH="src"; python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
```

Expected: whole suite green, `All checks passed!`.

**Commit:**

```
feat(signals): withhold a first-loop re-emission

Stamp the D517 cohort onto a mech signal before it is saved, withhold its
Telegram broadcast behind AI_SUPPRESS_FIRST_LOOP_DELIVERY, and withhold its
lifecycle pings by reading the tracked dict at ping time rather than a field
on the event, which the publish sites cannot populate in time.
```

---

### Step 7: mutation pass, no commit

Apply each mutant from O4-13's table to the **shipped code**, run only the test named as its killer,
confirm it fails, then revert with `git checkout -- <file>`.

⚠️ **The fix is committed at this point, so `git checkout --` restores the fix and not an empty
file.** Do not run this pass on an uncommitted change.

```powershell
git log --oneline -1
git status --porcelain
```

Expected before you start and after you finish: `git status --porcelain` prints nothing.

Record the outcome as a `## Mutation record` table appended to this file: mutant id, the file and
line mutated, the test that failed, and its assertion message. ⛔ **A surviving mutant is a STOP.**
Do not weaken the mutant; report it with the test output.

---

### Step 8. The analysis scripts.

**8a. `scripts/sql/signal_directive_lag.sql`.** ⚠️ **Replace the whole file with the text below
rather than patching four places.** The `s` CTE does not currently select `payload`, so every
described edit that reaches into the payload would fail to compile; the new `s` CTE lifts the three
payload expressions into named columns and the outer query reads those. Four things change and they
are all in O4-3 and O4-10: the measurement instant becomes the signal's own timestamp, both joins
become LEFT, and three columns are added.

```sql
-- Minutes from the directive flip a mech signal sits under to the signal itself.
--
-- A flip is the first directive of a run of one bias for one instrument, taken
-- over booksmart_data.staging_mech_directives. Each signal is attached to the
-- most recent directive at or before it, and reports that run's start.
--
-- Used by scripts/reemission_split.py to test whether the cluster head is in
-- fact the first loop after a flip, which is the predicate the proposed rule
-- names and is not the predicate the first/repeat split partitions on.
--
-- Both sides measure from the signal's own payload timestamp, coalescing to
-- generated_at, so this and the in-process rule read the same instant. The
-- joins are LEFT so a signal with no attachable directive is reported with a
-- null run_start rather than dropped. See plan O4-3 and O4-10.
COPY (
    WITH d AS (
        SELECT instrument,
               generated_at,
               bias,
               LAG(bias) OVER (PARTITION BY instrument ORDER BY generated_at) AS prev_bias
        FROM booksmart_data.staging_mech_directives
        WHERE generated_at >= '2026-08-01'
    ),
    marked AS (
        SELECT *,
               SUM(CASE WHEN bias IS DISTINCT FROM prev_bias THEN 1 ELSE 0 END)
                   OVER (PARTITION BY instrument ORDER BY generated_at) AS run_id
        FROM d
    ),
    runs AS (
        SELECT instrument, run_id, bias, MIN(generated_at) AS run_start
        FROM marked
        GROUP BY 1, 2, 3
    ),
    s AS (
        SELECT id,
               instrument,
               signal_type,
               generated_at,
               COALESCE((payload->>'timestamp')::timestamptz, generated_at) AS signal_at,
               payload->>'reemission_class' AS rule_class,
               (payload->>'reemission_suppressed')::boolean AS rule_suppressed
        FROM booksmart_data.signals
        WHERE payload->>'ai_provider' = 'mech' AND payload ? 'entry_price'
    )
    SELECT s.id,
           s.instrument,
           s.signal_type,
           m.bias AS directive_bias,
           r.run_start,
           ROUND((EXTRACT(EPOCH FROM (s.signal_at - r.run_start)) / 60)::numeric, 1)
               AS mins_since_flip,
           EXTRACT(EPOCH FROM (s.signal_at - r.run_start)) AS seconds_since_flip,
           s.rule_class,
           s.rule_suppressed
    FROM s
    LEFT JOIN LATERAL (
        SELECT bias, run_id
        FROM marked m
        WHERE m.instrument = s.instrument AND m.generated_at <= s.signal_at
        ORDER BY m.generated_at DESC
        LIMIT 1
    ) m ON TRUE
    LEFT JOIN runs r ON r.instrument = s.instrument AND r.run_id = m.run_id
    ORDER BY s.generated_at
) TO STDOUT WITH CSV HEADER
```

⚠️ **One thing to know about `(payload->>'timestamp')::timestamptz`.** The payload timestamp is
written by `datetime.now(timezone.utc).isoformat()`, so it carries a `+00:00` offset and the cast is
exact. If a row were ever stored without an offset, the cast would read it in the session time zone
instead. **The verify below catches that**, because a shifted `signal_at` can attach a signal to a
different directive row, which moves `run_start`, which the diff reports.

**8b. `scripts/reemission_split.py`**, two edits.

```powershell
Select-String -Path scripts\reemission_split.py -Pattern "FIRST_LOOP_MINUTES|def main"
```

**First**, add the second constant and the agreement function directly below
`FIRST_LOOP_MINUTES` and its docstring:

```python
FIRST_LOOP_SECONDS = 660.0
"""The deployed rule's bound (plan O4-2). Reported beside FIRST_LOOP_MINUTES,
never in place of it."""


def rule_agreement(rows: list[dict]) -> str:
    """Compare the deployed rule's stored class against this SQL's bound."""
    classified = [r for r in rows if r.get("rule_class")]
    disagree = []
    for row in classified:
        secs = row.get("seconds_since_flip") or ""
        derived = "unknown" if not secs else (
            "first" if float(secs) < FIRST_LOOP_SECONDS else "repeat"
        )
        if derived != row["rule_class"]:
            disagree.append((row["id"], row["rule_class"], derived, secs))
    unknown = [r for r in classified if r["rule_class"] == "unknown"]
    withheld = [r for r in classified if r.get("rule_suppressed") in ("t", "true", "True")]
    band = [
        r
        for r in rows
        if r.get("seconds_since_flip")
        and 603.0 <= float(r["seconds_since_flip"]) < FIRST_LOOP_SECONDS
    ]
    lines = [
        "### Rule agreement",
        "",
        f"- rows carrying a rule class: {len(classified)}",
        f"- disagreements with the {FIRST_LOOP_SECONDS:.0f} s bound: {len(disagree)}",
        f"- unknown: {len(unknown)}",
        f"- withheld: {len(withheld)}",
        f"- rows in [603.0, {FIRST_LOOP_SECONDS:.0f}): {len(band)}",
    ]
    for sid, stored, derived, secs in disagree:
        lines.append(f"  - id {sid}: rule says {stored}, sql says {derived} at {secs} s")
    return "\n".join(lines)
```

**Second**, collect the raw rows and print the block in `main()`. Replace the four-line loader and
the `print` that follows it with:

```python
    lag: dict[int, float] = {}
    verdicts: list[dict] = []
    if args.lag_path:
        with open(args.lag_path, encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                verdicts.append(row)
                if row.get("mins_since_flip"):
                    lag[int(row["id"])] = float(row["mins_since_flip"])
    print(report(pool, args.since, args.scores, lag))
    if verdicts:
        print()
        print(rule_agreement(verdicts))
```

Note that `psql` writes booleans as `t` and `f` in CSV, which is why `rule_suppressed` is compared
against strings rather than coerced with `bool()`. `bool("f")` is `True`, and that would report
every classified row as withheld.

⛔ **`FIRST_LOOP_MINUTES = 10.0` and the split it drives do not change** (R14). That constant
reproduces the published D517 analysis, and the `lag` dict it feeds is untouched above.

**Verify:**

```powershell
git log --oneline -1
docker compose --env-file .env.prod -p booksmart cp scripts/sql/signal_directive_lag.sql timescaledb:/tmp/lag2.sql
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -f /tmp/lag2.sql > "$env:TEMP\lag-after.csv"
$before = Import-Csv "$env:TEMP\lag-before.csv"
$after  = Import-Csv "$env:TEMP\lag-after.csv"
"$($before.Count) rows before, $($after.Count) rows after"
$map = @{}; $before | ForEach-Object { $map[$_.id] = $_.run_start }
($after | Where-Object { $map[$_.id] -ne $_.run_start }).Count
($after | Where-Object { $_.rule_class -ne '' }).Count
($after | Where-Object {
    $_.seconds_since_flip -ne '' -and
    [double]$_.seconds_since_flip -ge 603.0 -and
    [double]$_.seconds_since_flip -lt 660.0
}).Count
```

Expected, in order: the after count **greater than or equal to** the before count (LEFT joins can
only add rows, never drop them); `0` differing `run_start` values; `0` rows carrying a `rule_class`,
because nothing is deployed yet; and `0` rows in `[603.0, 660.0)`.

That last line is **success criterion 3's falsifier run exactly**, now that `seconds_since_flip`
exists. Step 0c ran the same check approximately, over minutes; this is the precise form and it must
agree.

⛔ **A non-zero `run_start` difference is a STOP** (S6). Print the differing ids with both values and
report them. It means the timestamp change moved a classification, which O4-3 says it should not.

⛔ **A non-zero `[603.0, 660.0)` count is the same STOP as S1**, arriving late. It means 660 s and
603 s classify different rows after all. Report the count and the ids; do not choose a bound.

**Commit:**

```
feat(scripts): read the rule verdict beside the sql

Both sides now measure from the signal's own timestamp, the joins are left
joins so an unattachable signal is reported rather than dropped, and the
weekly split prints the rule's own class against the sql's. The published
FIRST_LOOP_MINUTES split is unchanged.
```

---

### Step 9: full gates

```powershell
git log --oneline -1
$env:PYTHONPATH="src"; python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
python scripts/vale_changed.py
```

⚠️ **Paste all four outputs into this file's STATUS `DONE` line.** ⚠️ **`ruff` clean is empty
output and so is a dead shell**, which is why `git log --oneline -1` leads: an empty answer there is
impossible, so an empty answer proves the shell is not running anything.

⚠️ **`scripts/comment_budget.py` and `scripts/test_hygiene.py` run off the pre-commit hook**, so a
refusal appears when you commit, not here. If the hook refuses:

- **comment budget**: a comment block over 3 consecutive lines or a docstring over 15. Shorten it, or
  move the content to the `Dnnn` row in step 10, which is where a record belongs.
- **test hygiene**: an added test line with a nonzero literal `sleep()`, or an `assert` reading
  another object's `_private` attribute. Assert through the seam instead.

**No commit of its own**; this step's output goes into step 10's commit.

---

### Step 10. Record the decision.

Allocate the next `Dnnn` by grepping `docs/work-inventory.md` for the highest existing number,
**immediately before the edit and nowhere else**:

```powershell
Select-String -Path docs\work-inventory.md -Pattern '\*\*D\d+\*\*' | Select-Object -Last 5
```

The row carries: all **fifteen** decisions in a paragraph each (O4-1 through O4-13, plus O4-6b and
O4-8b), **including the rejected alternatives and all sixteen R-rows**, D517 named as the adoption
this implements, the four rulings recorded as decisions the planner recommended and the operator
ratified (D298: they are not the operator's choices), and the check named as the first weekly signal
review after deploy.

Commit path-scoped, together with this plan file.

```powershell
git log --oneline -1
git log -1 --stat
```

Expected: only `docs/work-inventory.md` and `tasks/o4-reemission-split-plan.md`.

```
docs(inventory): record the o4 re-emission split rule

Dnnn covers the fifteen O4 decisions, the sixteen reasons for not doing
work, and the four rulings the planner recommended. The check is the
first weekly signal review after the deploy.
```

---

### Step 11: deploy

**11a. Pre-deploy, three reads and none of them optional:**

```powershell
(Get-Item .env.prod).LastWriteTimeUtc
docker inspect booksmart-booksmart-1 --format '{{.Created}}|{{.State.StartedAt}}'
docker image inspect booksmart-booksmart --format '{{.Created}}'
```

The D340 discriminator: if `.env.prod`'s write time is **earlier** than every container's `Created`
for the services that declare `env_file`, nothing is staged and the recreate fires no unrelated
edit. ⚠️ **Run it only over services that declare `env_file`.** `timescaledb` and `nats` do not, so
they are guaranteed to look staged and are a false positive by construction.

Then derive the deploy manifest with the Dockerfile-derived path list from AGENTS.md, not a
transcribed one, and read it beside the mounted-payload clocks: this rule ships in `src/` and
therefore only by rebuild (P85), but the same recreate activates anything already sitting in
`config/`, `skills/`, `deploy/Caddyfile` or `.env.prod`.

**11b.** `.\scripts\deploy.ps1`

⚠️ **A refusal is a retryable event, not a fact about the command.** The same command has been
refused and then permitted with nothing changed in between. Retry, **count the attempts, and report
the count**. Do not build a theory of which commands get refused.

**Verify:**

```powershell
docker inspect booksmart-booksmart-1 --format '{{.Created}}'
(docker inspect booksmart-booksmart-1 | ConvertFrom-Json).Config.Env | Where-Object { $_ -like 'AI_SUPPRESS_FIRST_LOOP*' }
```

Expected: a fresh `Created` on all three product containers, and **no** `AI_SUPPRESS_FIRST_LOOP_*`
line, which means the default `True` is in force. A line appearing here means something set it in
`.env.prod` and the rule may be off.

---

### Step 12: post-deploy check

After the first directive flip on any product:

```powershell
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -A -F"|" -c "SELECT id, instrument, signal_code, generated_at, payload->>'reemission_class' AS class, payload->>'reemission_suppressed' AS withheld, payload->>'reemission_seconds_since_flip' AS secs FROM booksmart_data.signals WHERE payload ? 'reemission_class' ORDER BY generated_at DESC LIMIT 20;"
```

Four criteria, and the third is the one adjudication item 6 added:

1. A `first` row carries `withheld = t`, and the signals thread has **no** message for its
   `signal_code`.
2. A `repeat` row carries `withheld = f`, and the thread **does** have its message.
3. **The `class` column is not `unknown` on every row.** An all-`unknown` result means
   `directive_run_start` is returning `None` in production, which reads as "the rule is running" and
   is in fact the rule doing nothing at all. This is the failure that would otherwise be invisible.
4. The log carries the withheld line:

```powershell
docker compose -p booksmart logs --tail 400 booksmart | Select-String "First-loop re-emission"
```

⚠️ **Start at `--tail 400` and check the newest timestamp is near now before widening.** Asking for
more lines than the current log file holds silently returns only the rotated file.

⛔ **A `first` row with a thread message, a `repeat` row without one, or an all-`unknown` column is a
defect and `diagnose` binds**: Phase 0 is one grep over `tasks/` and `docs/` for the symptom's own
identifier before any theory is formed.

---

### Step 13: weekly re-check

In the next weekly signal review (D506), run `scripts/reemission_split.py` over the post-deploy rows
and report the rule-agreement block:

- disagreements between `rule_class` and the SQL (**expected 0**; this is the re-run of P70);
- the `unknown` count, and its share of classified rows;
- the withheld count, and the withheld cohort's share of all mech emissions;
- the count of rows in `[603.0, 660.0)` (**expected 0**; this is O4-2's falsifier, re-run against
  live rows);
- the delivered cohort's rate against D517's +18.0 pp out-of-sample expectation and its +8.4 pp
  bootstrap floor.

⚠️ **The cohort-share number is the collapse detector, and it has a number rather than a judgement.**
The share to compare against is **40.3%**, being the 71 `first` rows of the 176-row calibration
population (P86). The band is **30.0% to 50.0% inclusive**, which is +/- 10 pp.

| the withheld share is | do this |
|---|---|
| inside 30.0% to 50.0% | nothing. Report the number in the review and stop |
| above 50.0% | ⛔ **STOP.** The rule is withholding more than the cohort it was calibrated on. Report the share, the withheld count and the total, and hand it to the operator. **Do not re-tune the bound**: D517 is ratified and the bound is O4-2 |
| below 30.0% | ⛔ **STOP.** The rule is withholding less than the cohort, which is the silent-collapse direction: it reads as "running fine" while doing nothing. Check the `unknown` count first, because an all-`unknown` column is the same fault seen at step 12 criterion 3. Report and hand over |

⚠️ **That band is a chosen alerting threshold and not a measured control limit (P87).** Nothing here
establishes that 29% or 51% is statistically unusual, because no leg measured the week-to-week
variance of the share. It is set wide enough that ordinary variation in flip frequency does not fire
it and narrow enough that a doubling or a halving does. Do not cite it as a statistic, and do not
quietly widen it when it fires; that is the operator's call.

## 5. Risks and escalation

### 5.1 Escalation: this runs at `xhigh`

⛔ **Implementation must run at `xhigh`, not at `high`.** Steps 1, 6 and 11 edit the **live emission
path**: the specialist live loop in `main.py`, the Telegram delivery leg, and the lifecycle gate that
decides whether a trader's phone buzzes. That is the trading-adjacent surface this repo escalates on,
and the change is one whose failure mode is silent: a signal that is withheld when it should have
been sent produces no error, no alert and no failing test, only a message that never arrives.

What this plan does **not** touch, stated so the escalation is not read wider than it is:

| high-risk surface | touched? | why not |
|---|---|---|
| schema migration | no | the markers live in the existing `payload` JSON column (P45); `alembic/` is on the do-not-touch list |
| concurrency | no | one `await` added inside a coroutine that already awaits; no new task, lock, queue, or executor |
| irreversible data operation | no | every write is an additive key on a new row; nothing is purged, deleted, or rewritten |
| `BaseFeed` / `BaseOptionsFeed` | no | not reached by any step |
| a Rithmic path in Python | no | not reached by any step |
| `.env` written from code | no | step 11 reads `.env.prod` names only; the rollback line in 5.4 is emitted for the operator, never written |

### 5.2 Hard stops. Each one ends the step and reports; none is a judgement call.

| # | trigger | where it fires | what to do |
|---|---|---|---|
| S1 | the falsifier band is not empty: `(10.0, 11.0]` minutes at step 0c, or `[603.0, 660.0)` seconds at step 8 | steps 0c and 8 | report the count and the offending ids. **Do not pick a different bound.** O4-2 rests on that band being empty (P67, P68, P69) |
| S2 | any test fails before work starts | step 0a | repo STOP condition. Report the failures; a pre-existing red is not yours to fix inside this task |
| S3 | the prefactor forces an edit to an existing **assert** | step 1 | change-detector finding. Report it with the assert and the failure; do not edit the assert |
| S4 | a red test fails for a reason other than the one tabulated | steps 3, 5 | fix the test, not the plan. A red that fails for the wrong reason proves nothing |
| S5 | a mutant survives | step 7 | report the mutant and the test output. **Do not weaken the mutant** to make it die |
| S6 | `run_start` differs between the old and new SQL on any row | step 8 | report the ids with both values. O4-3 says the timestamp change moves no classification; a difference refutes that |
| S7 | any anchor in this plan does not resolve by its `grep` | any step | re-locate by identifier. If the identifier itself is gone, a peer has moved the code; stop and report the symbol |
| S8 | a change would need `BaseFeed`, `BaseOptionsFeed`, a `.env` write, or a Rithmic path in Python | any step | repo STOP condition, hand over |
| S9 | `generate_signal` has a second return path that returns a signal without the `_active_signals` insert | step 2 | O4-1's whole argument fails. P2 says there is exactly one such insert; if that is no longer true the design comes back here before any code is written |
| S10 | the post-deploy `class` column reads `unknown` on every row | step 12 | the rule is running and doing nothing. `diagnose` binds, Phase 0 first |
| S11 | the withheld cohort's share is outside 30.0% to 50.0% | step 13 | report the share, the withheld count and the total, and hand over. **Do not re-tune the bound and do not widen the band**: D517 is ratified and the band is P87 |

### 5.3 Risks that do not stop the work, named so nobody re-derives them

- **A peer moved the code under you.** Three sessions share this working tree with no branches. The
  three symbols this plan is most exposed to are `save_signal`, `_signal_update_broadcast_suppressed`
  and the `_active_signals` insert. Re-read all three before step 1, not before step 6, because step
  1's extraction is what everything after it rests on.
- **The residual marking window is real, bounded, and deliberately not closed.** `_mark_reemission`
  runs after `generate_signal` returns, so a `SignalUpdated` published between the `_active_signals`
  insert and the marker being stamped reads no `reemission_suppressed` key and is delivered. R8 and
  R9 give the reason each of the three available closures was rejected. The failure is
  one-directional (it can only over-deliver, never over-withhold) and needs a stop or target to be
  hit inside a sub-second window on a signal that was about to be withheld anyway.
- **Bound sensitivity is not divergence.** The `first` cluster sits around 598 to 601 s (P69), and
  660 s leaves about 58 s of margin rather than rev 1's 0.6 s. A systematic latency shift larger
  than that would move modal rows to `repeat` under the rule and the SQL **at the same time**, so
  disagreements stay 0 while the first-loop count collapses. That is a review finding at step 13,
  not a code fix, and the cohort-share number is what makes it visible.
- **`unknown` rows are delivered.** The rule fails open when the directive read raises or the store
  is degraded (O4-4). That is the correct direction: a database hiccup must not silence the product.
  Step 13 counts them.
- **The 660 s bound will classify one real second-loop shape as `first`.** A genuine second-loop
  emission whose flip landed 50 to 60 s after a slot boundary falls inside 660 s and is withheld.
  None exists in the 176 measured rows (P68). Step 13's disagreement count is the instrument, not an
  argument.
- **SQLite reads `DateTime(timezone=True)` back naive.** This is why `_as_utc` exists in O4-4. If it
  is dropped as "unnecessary", the medium tests raise `TypeError: can't subtract offset-naive and
  offset-aware datetimes` while production stays fine, which is the worst direction: the test path
  diverges from the live path. `_ensure_utc` in `ai/specialists/history.py` is the sibling.
- **The golden fixture is write-once.** Add the key by hand (step 4d). A regenerated fixture is a
  diff no reviewer can read, and it hides the drift the fixture exists to catch.
- **Line numbers drift non-uniformly here.** Some anchors are exact and some are hundreds of lines
  out, which is worse than uniform drift because a wrong one does not feel wrong. Every step gives a
  `grep`. Use it.
- **A deploy refusal is retryable and is not a fact about the command.** The same command, byte for
  byte, has been refused and then permitted with nothing changed. Retry, count attempts, report the
  count, and do not build a theory of which commands get refused.
- **The placement-path plan does not collide** (O4-12). If it lands first, the region around the
  `_active_signals` insert may shift; nothing in this plan edits that region.

### 5.4 Rollback, and the thing about it that surprises people

Two routes, and **neither is instant**, which is the part worth knowing before it is needed.

1. **Flag off.** `AI_SUPPRESS_FIRST_LOOP_DELIVERY=false`. ⚠️ **This is not a live kill switch.** A
   container reads `env_file` only at **create**, so the edit sits inert until the three product
   services are recreated (D305). It avoids a rebuild, which makes it the faster of the two, but it
   still needs a recreate.
   ⛔ **The implementer does not write `.env.prod`.** Emit the exact line for the operator and stop
   there; the repo STOP condition covers this, and the secrets rule forbids opening the file with any
   file tool.
2. **Revert and redeploy.** `git revert` the step 6 commit alone. That leaves the classifier, the
   markers and the wire keys in place and removes only the withholding, which keeps the cohort data
   accumulating while the delivery goes back to normal.

⚠️ **Either route recreates containers, so run the D340 discriminator first** (step 11a) or the
recreate fires whatever unrelated `.env.prod` edit happens to be staged. Limit the recreate to the
three product services.

**No blockers are open.** Every load-bearing claim in this plan has a row in §2, including the
reasons for not doing work (R1 to R16).

## Working notes

**How to read this section.** It is a running research record across four planning legs, not a set
of instructions, and **nothing in it has been deleted**. Findings that later turned out to be wrong
are marked wrong in place, with what replaced them, because a silently dropped note reads as never
having been investigated. Two things follow: the `Pnn` numbers in the rev 1 material below are
**rev 1 numbers** and do not map onto §2's, and a claim here only carries a decision if §2 has a row
for it.

---

### W2. Rev 2 leg, 2026-09-08 (`opus-planner` at `max`)

#### W2.1 What this leg could and could not do

⚠️ **This leg had NO SHELL.** Its tools were Glob, Grep, Read, Write, Edit, WebFetch, WebSearch. It
ran no command, no query, and no test. Every anchor below was located with `Grep` and opened with
`Read`; every figure attributed to a database was taken from an earlier leg's probe or from a review
report and is labelled as such in §2, never as freshly measured. The verify commands in §4 are
instructions for the implementer.

The practical consequence for a later run: **§2's rows labelled `measured` rest on probes run by
earlier legs on dates the rows carry.** Anything whose truth is a function of *now* (a row count, a
container's environment, a deploy lag) has expired and needs re-running. §2.6 is that block: five
rows, of which P67, P68 and P70 are the three measurements this leg could not re-run, each carrying
the §4 step that re-runs it.

#### W2.2 Anchors verified this leg, by identifier

Each one was opened with `Read` on 2026-09-08. Line numbers are the state of the working copy that
day and are hints; the identifier is the address.

| identifier | file | what it establishes |
|---|---|---|
| `_active_signals[signal["id"]] = signal` | `ai/orchestrator.py:1765` | the single insert D517's `MECH_POSITION_OPEN` constraint keys on. Written at exactly two places in the class, here and `rehydrate_active_signals:4194`; no `del`, `pop` or `clear` anywhere |
| `_select_active_position` | `ai/orchestrator.py:1137-1156` | the constraint reads `status`, instrument, `signal_type` and unhit targets. **Nothing about delivery.** This is why withholding delivery cannot weaken the gate |
| `get_active_signals` | `ai/orchestrator.py:3933-3934` | the public accessor `get_tracked_signal` is placed beside and shaped like. Two lines, no docstring |
| `check_signal_levels` | `ai/orchestrator.py:3936` | iterates `_active_signals` from the tick handler and `publish_sync`es `SignalUpdated`. **This is the mechanism behind Codex B2** |
| `_low_tier_broadcast_suppressed` | `main.py:805-819` | the delivery-gate sibling the new gate mirrors |
| `_signal_update_broadcast_suppressed` | `main.py:822-832` | the lifecycle-gate sibling O4-7 extends. Ruling 3 names it as the template |
| `_persist_signal_event` | `main.py:1597`, inside `register_indicator_output_handlers:1376` | **a closure, not a module-level function.** A test cannot import it, which is why T7 is an AST test |
| `event_bus.subscribe(SignalUpdated, ...)` | `main.py:1660` and `main.py:5107` | exactly two subscribers, `_persist_signal_event` and `on_signal_update`. This is the mechanism for ruling 2: outcomes accrue independently of delivery |
| `bot.broadcast_signal(` | `main.py:5827`, def at `telegram/bot.py:583` | **exactly one call site in `src`.** This is what makes a single extraction seam possible |
| `SignalUpdated` | `core/types.py:833-840` | seven fields, no delivery field. Confirms rev 2 needs no `core/types.py` edit |
| `StagingMechDirectiveModel` | `core/booksmart_data_models.py:286-337` | `generated_at` and `created_at` are both `DateTime(timezone=True)` NOT NULL; `bias` is nullable, which is why a NULL transition counts as a flip |
| `save_signal` | `signals/repository.py:41-67` | `payload=signal` writes the whole dict into the JSON column at `:60`. Ruling 2's mechanism: the marker filters as `payload->>'reemission_suppressed'` with no migration |
| `get_latest_signal` | `signals/repository.py:118-155` | the read idiom `directive_run_start` mirrors, including the `bd_ready()` guard |
| repository import block | `signals/repository.py:1-34` | already imports `datetime`, `timezone`, `select`, `bd_ready`, `bd_degraded`, `get_bd_session` and `StagingMechDirectiveModel`. **No import edit is needed**, and saying so removes the most likely place for a weak implementer to improvise |
| `_ensure_utc` | `ai/specialists/history.py:102-108` | the existing sibling for coercing a naive SQLite datetime. `websocket/history_api.py:127-131` states the same mechanism in a comment |
| `_PASSTHROUGH_KEYS` | `websocket/serializers.py:386-396` | the tuple, applied at `:429-431` and `:555-557` |
| `normalize_signal_summary` | `websocket/serializers.py:561-577` | **does NOT apply the tuple.** Fixed six-key dict plus an optional `episode_emission` |
| `_generate_signal_calls_in_main` | `tests/test_specialist_live_runtime.py:355-410` | the `ast.parse(inspect.getsource(...))` idiom the tripwires copy |
| four pre-commit gates | `scripts/hooks/pre-commit:46,58,78,83` | `check_encoding.py`, ruff, `comment_budget.py`, `test_hygiene.py`, in that order |
| `signal_directive_lag.sql` | `scripts/sql/signal_directive_lag.sql:1-53` | wrapped in `COPY (...) TO STDOUT WITH CSV HEADER`; two inner joins at `:43` and `:50`; `mins_since_flip` rounded to one decimal at `:40-41` |
| `FIRST_LOOP_MINUTES = 10.0` | `scripts/reemission_split.py:462` | the published split's constant, consumed at `:478-480` |

#### W2.3 Absences confirmed by grep, not inferred

`reemission`, `directive_run_start`, `get_tracked_signal`, `suppress_first_loop` and
`_persist_and_deliver_live_signal` return **no matches anywhere in `src/`**. Every symbol this plan
creates is genuinely new, so no step is at risk of colliding with an existing name. A zero from a
grep over source text is evidence in a way a zero from the knowledge graph is not.

#### W2.4 Corrections this leg made, and who was wrong

These are the findings that changed the design, listed so a later run does not re-derive them or
re-trust the source that was wrong.

1. ⛔ **Rev 1's P16 is false.** It said "the frontend consumes no `SignalGenerated` frame". The
   frontend consumes it under its wire name `SIGNAL_CREATED` in at least
   `frontend/src/features/intel/useSignalFeed.ts:121`, `useGatedAttempts.ts:94`,
   `services/ws/topics.ts:27` and `types/events.ts:37,255,564`. The earlier leg's grep searched for
   `signal_generated|SignalGenerated`, which is the **Python** name, and the wire name is set at
   `serializers.py:415`. Rev 2 replaces it with P42 and P43, and O4-6b records the live frame as
   **out of scope** rather than closed, which is what ruling 4 requires.
2. ⛔ **Fable B1 and adjudication A1 are wrong about the serializers.** Both state that
   `normalize_signal_full` and `normalize_signal_summary` read `_PASSTHROUGH_KEYS`. Only the first
   does (`:555-557`); the summary builds a fixed dict (`:561-577`). Rev 2 states this as P39 and P40,
   and R6 is the reason row for deliberately leaving the summary path alone. **A review report is a
   hypothesis somebody recorded**, which is why §2's evidence column never cites one.
3. ⛔ **The brief names three pre-commit gates; there are four.** `scripts/check_encoding.py` runs
   first and over **every staged path**, not only Python, because the Python-only early exit at
   `:59` would otherwise skip it for a markdown or YAML commit. Recorded as P84 and written into
   §0.2. Two further properties of that hook come from its own comments and are both worth knowing
   before a commit is refused: its ruff invocation reads the **working tree** content of a staged
   path rather than the staged bytes (`:20-24`), so a partially staged file can be judged on lines
   that are not in the commit; and it runs ruff **without** `--no-cache`, so the hook passing is not
   the same evidence as step 9's uncached run.
4. ⚠️ **`main.py` anchors drifted by one line** from rev 1's (`5798` to `5799`, `5826` to `5827`,
   `5669` to `5670`). Small, and that is the point: this is exactly the drift that does not feel
   wrong. It is the direct evidence for §0.1's rule that every anchor is an identifier first.
5. ⛔ **A per-product first/repeat figure that rev 1 carried ("ES 37/16, GC 71/29, NQ 71/26") cannot
   be reconciled with the 176-row population** it is stated over. It was dropped rather than
   restated. A later run should not go looking for it; it needs re-measuring from scratch if anyone
   wants it.
6. ⚠️ **`_persist_signal_event` is a closure**, so the "import it and call it" test shape rev 1
   implied is impossible. T7 is an AST test instead, and §4 step 2 says so rather than leaving the
   implementer to discover it.

#### W2.5 Options rejected this leg, with the reason each was rejected

**This is the most expensive part of the record to rebuild, because a rejected option leaves nothing
on disk to read.** Each of these has a reason row in §2.8 or a rejection paragraph in §3.

| rejected | reason |
|---|---|
| a `delivery_suppressed` field on `SignalUpdated` (rev 1's design) | **Codex B2, a real race.** `check_signal_levels` publishes `SignalUpdated` from the tick handler while the marker is stamped only after `generate_signal` returns, so the field would be permanently `False` for the exact signals it exists to catch. Replaced by reading the tracked dict at ping time |
| putting the rule inside `generate_signal` | D517's constraint keys on a **tracked** signal. The nearest existing suppression (`:1716-1742`) `return None`s before the `_active_signals` insert, so copying its shape would stop the signal being tracked and silently break `MECH_POSITION_OPEN` |
| a new column and an alembic migration | `save_signal` already writes the whole dict into a JSON payload column. A migration would be a high-risk surface bought for nothing |
| `sqlalchemy.is_distinct_from` | **no precedent in this repo.** Replaced by one descending query plus a Python walk where `row.bias != current_bias` reproduces `IS DISTINCT FROM` exactly, because `None != "LONG"` is `True` and `None != None` is `False` |
| `FIRST_LOOP_SECONDS = 603.0` (rev 1) | 0.6 s of margin against a measured maximum of 602.403 s. 660 s selects the identical rows with about 58 s of margin |
| widening the dedup window instead of withholding | out of scope by the brief; D517 is ratified and is not being re-decided |
| touching `normalize_signal_summary` | its fixed shape is what the frontend already parses. §4 step 3d adds a **control arm** so an implementer who adds it anyway gets a failure |
| closing the residual marking window | three closures were considered and all three rejected in R8 and R9. The window is one-directional, sub-second, and each closure costs more than the failure it prevents |
| a monitoring-topic message for a withheld signal | the monitoring topic reaches developers, not the trader. Ruling 1 is that the trader is told nothing, and a developer-facing page would not satisfy it either way |
| `signal_attempts` as the home for the verdict | it persists `context_payload`, `suppressed_duplicate` and `decision_json` and **not** the signal payload, so a verdict there needs a migration |
| changing `FIRST_LOOP_MINUTES = 10.0` | it reproduces the published D517 analysis. The new `FIRST_LOOP_SECONDS = 660.0` sits **beside** it as a second, separately reported number |
| declaring the store-backed tests `small` | `bd_session` is a database fixture. Unmarked means small and a 30 s budget, and a size marker is a claim by the author that nothing verifies, so the honest declaration is the whole of the protection |

#### W2.6 The step-0 falsifier, and why it is shaped the way it is

O4-2's bound rests on an empty band between the largest `first` row (602.403 s) and the smallest
`repeat` (792.286 s). The cheapest way to re-run that check needed **no new SQL**: the existing
`scripts/sql/signal_directive_lag.sql` already emits `mins_since_flip` rounded to one decimal, so
counting rows in `(10.0, 11.0]` minutes covers seconds `[603, 663)`. That over-covers the `[603, 660)`
the bound cares about by at most three seconds, and **over-counting is the safe direction for a
falsifier**: it can raise a false alarm, never miss a real one. Using the existing instrument also
means the check cannot disagree with the weekly split for a reason that is about the query rather
than about the data.

#### W2.7 What this leg did not establish

Named so a later run does not assume they were checked.

- Whether any peer session has moved `save_signal`, `_signal_update_broadcast_suppressed` or the
  `_active_signals` insert since 2026-09-08. §5.3 makes re-reading all three a step-1 precondition.
- Whether `docs/golden-config-provenance.md` is un-ignored in `.gitignore`. §4 step 4e gives the
  `git check-ignore -v` command and both branches rather than guessing.
- The current deploy lag. It rots from both ends and is guaranteed wrong by the time it is needed;
  step 11a derives it instead of quoting it.
- Anything about the live containers' environment. Step 11's verify reads it.

---

### W1. Earlier legs, preserved verbatim

⚠️ **Everything below is rev 1 or earlier.** Its `Pnn` numbers are not §2's. Where a note is now
known to be wrong it is marked inline; where it is merely superseded by a rev 2 decision, the
decision is named. Read it as history, not as the plan.

Established at `93154d03`, each with its anchor. Not decisions.

- **Emission block, `generate_signal`** (`src/booksmart/ai/orchestrator.py`): same-direction cooldown
  suppression at `:1716-1742` records `OUTCOME_EMITTED` with `suppressed_duplicate=True`, logs, and
  `return None` BEFORE the dict write, so that existing suppression is the WRONG shape for this rule
  (it skips `_active_signals`). Reversal label + `_invalidate_opposing_active_signals` `:1747-1756`.
  `_init_placement_path` call `:1761-1763` (placement plan's region). **`self._active_signals[signal["id"]] = signal` at `:1765`.** `SignalGenerated` publish `:1768-1776`. Attempt recorded
  `OUTCOME_EMITTED`, `suppressed_duplicate=False` at `:1790-1808`. `_last_directional_emission` set
  `:1809-1813`. `return signal` `:1814`.
- **Mech gates** `_build_mech_candidate` `:3478-3593`: `MECH_BIAS_INVALID` `:3536-3545` (reads
  `bias_status.status`, logs `fired_trigger`), `MECH_WAIT` `:3548-3550`, `MECH_POSITION_OPEN`
  `:3555-3568` via `_select_active_position(instrument)`. `_select_active_position` `:1137-1156`
  filters `status == "ACTIVE"`, instrument, `signal_type in (LONG, SHORT)`, `_has_unhit_target`;
  reads nothing about delivery. Confirmed as the brief says.
- **Live loop** `main.py`: `generate_signal` `:5763-5770` with `macro_brief_override=(snapshot.brief_text,
  snapshot.parsed_brief)`, `brief_producer=snapshot.producer`; `signal["specialist_bias_generated_at"] = snapshot.generated_at.isoformat()` `:5802`; `_save_signal(signal)` `:5804`;
  `_low_tier_broadcast_suppressed` branch `:5818-5826` with `await bot.broadcast_signal(signal)` in
  the `else` at `:5826`. `_low_tier_broadcast_suppressed` def `:805-819` (reversal exempt).
- **Second topology** `main.py:3459-3463`: `EpisodeEmissionService(deliver=fan_out(("telegram",
  bot.broadcast_signal), ("ws", _ws_deliver)))`, driven by `EpisodeArmed` (comment `:3435`). To
  verify it cannot carry a mech constructed signal.
- **Staging path** `main.py:942-961`: `orchestrator.generate_signal(instrument)` then
  `broadcast_signal_staging`. Caller and activation to verify.
- **SQL definition** (`scripts/sql/signal_directive_lag.sql`): over `booksmart_data.staging_mech_directives`
  with `generated_at >= '2026-08-01'`, per instrument ordered by `generated_at`, a run breaks where
  `bias IS DISTINCT FROM prev_bias` (so the instrument's first row and every NEUTRAL transition are
  flips); a signal attaches to the most recent directive row with `generated_at <= signal.generated_at`;
  `mins_since_flip = ROUND(EXTRACT(EPOCH FROM signal.generated_at - run_start)/60, 1)`. The rule's
  predicate in `scripts/reemission_split.py:462-464, 478-480` is `mins_since_flip <= 10.0`
  (`FIRST_LOOP_MINUTES`). The SPLIT's predicate (`is_repeat`, `:165-190`) is a same-side signal in the
  strictly previous 60 minutes and is NOT the rule's predicate; the report §7 shows they agree on 168
  of 175 (70 first-loop rows, all cluster heads; 7 heads at a later loop; 0 repeats at the first loop).
  The counterfactual row "suppress the first loop after a flip" (70 suppressed, 105 sent, +7) is the
  rule's predicate. So the deployed rule must implement `mins_since_flip <= 10.0`, not "cluster head".
- **Attempt outcomes** `signals/attempts.py:37-49`: `EMITTED`, `NO_SIGNAL`, `VETOED`, `PIPELINE_ERROR`,
  `GATED`, `SKIPPED`. The cooldown precedent keeps `EMITTED` and flags `suppressed_duplicate`.
- **`staging_mech_directives`** is read in `websocket/history_api.py:776`, `signals/repository.py:635`
  (writer?), `:1161` (diff aggregate), model `core/booksmart_data_models.py:300`.
- **Placement plan** (`tasks/placement-path-parse-plan.md`, complete, rev 1 at `55619e94`): edits
  `_init_placement_path` body at `:4078-4081` only, plus two docstrings; it does NOT touch
  `:1761-1765`. Its tests live in `tests/ai/test_mech_candidate.py` and
  `tests/signals/test_construction_wiring.py`, and it extends the `_orchestrator` helper in the first.
- **Phase 0 hits**: `tasks/signal-options-2026-09-06.md:72,199,236,255,356` (O4 item; mentions
  `rehydrate_active_signals` and migration `0045`, and a 24-hour `load_active_signals` bound);
  `tasks/signal-council-2026-09-05.md:15,94,106,165`; `tasks/brief-directive-diagnosis-2026-09-04.md:332`.
  No prior *predicted/expected* claim about the suppression mechanism found yet in those hits.

### Live-table probes, 2026-09-08 (PowerShell, `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -A`, counts only)

Population: `booksmart_data.signals` where `payload->>'ai_provider'='mech'` and `payload ? 'entry_price'`
(the O4 population, 175 rows).

- `mech_rows` 175; `mech_reversal` (rows carrying `reversal_against_position`) **0**; `mech_with_sbga`
  (rows carrying `specialist_bias_generated_at`) 175.
- `sbga_matches_a_directive_row` **0**: the snapshot's `generated_at` never equals any
  `staging_mech_directives.generated_at`. **But `cycle_id_matches_a_directive_row` 175 and
  `cycle_row_is_latest_at_or_before_signal` 175**: the row whose `cycle_id` equals the payload's
  `specialist_cycle_id` IS the row the SQL attaches the signal to, on all 175. The directive row's
  `generated_at` runs 0.003 s to 17.67 s EARLIER than the snapshot's (`directive_minus_sbga_seconds`
  min/med/max -17.67 / -0.012 / -0.003), so the in-process snapshot cannot supply the row timestamp
  the SQL's `run_start` is computed from; the rows themselves must be read.
- `signals.generated_at` (set by `save_signal` at save time, `repository.py:61`) minus
  `payload->>'timestamp'` (set inside `generate_signal`): 171 of 175 under 1 s; the four others are
  2.45, 2.45, 4.85 and **25.45 s** (`gaps_over_1s`).
- `directive_rows_total` 2,439; since 08-14: 1,241 with 0 null instruments, bias LONG 46 / NEUTRAL 1,131
  / SHORT 64; `directive_dup_instr_ts` 0 (no two rows share instrument and timestamp);
  `directive_pairs_within_10min_same_instr` 61, all 61 same-bias (`pairs_within_10min_same_bias` 61).
  Only index: the primary key. `directive_created_minus_generated_max_s` 0.0 (`created_at` equals
  `generated_at` on every row since 08-14).
- First-loop count under three readings of the signal timestamp, same flip definition:
  `ROUND(.../60,1) <= 10.0` on `signals.generated_at` **70**; `seconds < 603` on `signals.generated_at`
  **70**; `seconds < 603` on `payload->>'timestamp'` **70**. So the rounding is equivalent to a strict
  603-second bound and, on these rows, the save-time gap moved no classification.
- **The first-loop distribution sits on the threshold.** Seconds since flip for the rows in [590, 620]:
  63 rows, almost all 598.1 to 600.7, one at 602.7, none in [603, 620]. The mode is about 3 s under the
  SQL's bound. A first-loop row whose save gap exceeds roughly 3 s therefore crosses the bound between
  the in-process reading and the SQL's reading. This is the divergence to name (see Decisions).
  ⛔ **SUPERSEDED, and every `603` in the rev 1 material below is a rev 1 number.** The measurement
  stands; the conclusion drawn from it does not. Rev 2's bound is **660.0 s** (O4-2), decided
  because the Fable leg measured an empty band between the largest `first` row at 602.403 s and the
  smallest `repeat` at 792.286 s: any bound inside that band selects the identical rows, so 660
  reproduces D517 exactly while carrying about 58 s of margin instead of 0.6 s. **The divergence
  this bullet names is therefore closed rather than merely named**, which is why rev 2's §5.3
  demotes bound sensitivity from a design problem to a step-13 review number.
- Container env (names and boolean values only): all three product containers carry
  `AI_BROADCAST_LOW_SIGNALS=true`, `AI_MECH_CANDIDATE_ENABLED=true`, `AI_BRIEF_MODE=mech`; no
  `AI_REVERSAL_*`, `AI_SHADOW*` or `AI_SIGNAL_INTERVAL_SECONDS` name is set (pattern-matched; the
  shadow name is re-checked below with the exact name).
- `sqlite3.sqlite_version` 3.49.1 on the host (window functions available in the in-memory fixture).

### Code findings, batch 2

- `core/types.py:823-840`: `SignalGenerated(signal_id, instrument, signal_type, timestamp, full_signal)`;
  `SignalUpdated(signal_id, update_type, timestamp, target_index, instrument, signal_type, confidence)`
  with `confidence` added "for LOW-broadcast gating". A `delivery_suppressed: bool = False` field on
  each is the same shape.
  ⛔ **SUPERSEDED. That last sentence is the design Codex B2 refuted and rev 2 abandoned.** The
  shape is the same, but the field cannot be populated in time: `check_signal_levels`
  (`ai/orchestrator.py:3936`) publishes `SignalUpdated` from the tick handler while the marker is
  stamped only after `generate_signal` returns, so the field would read `False` for exactly the
  signals it exists to catch. Rev 2's O4-7 reads the tracked dict at ping time instead, through a
  new `AIOrchestrator.get_tracked_signal`, and `core/types.py` is not edited at all.
- `websocket/server.py:110-142` `EVENT_TYPES` includes both signal events; `:462` subscribes each to
  `self._on_event` (`:1059`).
- `SignalUpdated` publish sites: `orchestrator.py:1221-1229` (REVERSED, inside
  `_invalidate_opposing_active_signals`), `:3989-3997` (STOP_HIT), `:4018-4027` (TARGET_HIT); each
  reads the tracked dict. Subscribers: `main.py:1660` `_persist_signal_event` (writes
  `signal_events`, which `scripts/score_week_signals.py:84` reads) and `main.py:5106`
  `on_signal_update` (Telegram, gated by `_signal_update_broadcast_suppressed` `:822-832`).
- `rehydrate_active_signals` `:4153-4204`: reloads ACTIVE payloads from the last 24 h and writes them
  into `_active_signals` `:4194` verbatim, so a payload key survives a restart.
- `_record_attempt_safely` `:2007-2081`: takes `outcome`, `signal`, `suppressed_duplicate`,
  `decision_json`; the row's `signal_id` is the signal code (`:2034`).
- `OUTCOME_EMITTED` consumers in `src`: the two orchestrator sites (`:1719` cooldown, `:1792` emit) and
  `telegram/formatters.py:1599` `outcome_order` for `/signal_stats`. The cooldown site records
  `EMITTED` for a signal that is neither saved nor sent, so `EMITTED` already means "the orchestrator
  produced a directional signal".
- `scripts/score_week_signals.py:75,84` reads `booksmart_data.signals` and `booksmart_data.signal_events`;
  it does not read `signal_attempts`.
- `_maybe_build_active_position` `:1102-1120` returns `("", None)` unless `_reversal_surfacing_enabled`;
  constructor default `reversal_surfacing_enabled=False` (`:422`), threaded from
  `ai_config.reversal_surfacing_enabled` at the live site `main.py:3194`; env name absent from the
  containers (above), so REVERSED is unreachable in production today (0 of 175 rows labelled).
- Orchestrator construction sites in `main.py`: live `:3160-3199` (carries `mech_candidate_enabled`,
  `reversal_surfacing_enabled`), shadow staging `:3224-3250` (`repo_binding=staging_binding`),
  specialist `:3306-3349` (directive producer; never delivers).
- `AIConfig` (`config.py:216-231`): `broadcast_low_signals` at `:221`, `signal_shadow_enabled: bool =
  False  # env: AI_SIGNAL_SHADOW_ENABLED` at `:228`. Flags are `# env: AI_*` fields on the class.
- `telegram/bot.py:583-610`: `broadcast_signal` -> `_send_to_topic(self.signals_thread_id, ...)`;
  `broadcast_signal_staging` returns early when `signals_staging_thread_id` is unset (`:595-597`);
  `broadcast_signal_update` -> the signals thread.
- `save_staging_mech_directive` is `signals/repository.py:924`, row built at `:965`. Snapshot accessors:
  `get_live_specialist_bias` `orchestrator.py:662`, `install_live_specialist_bias` `:665`, installed
  from `main.py:3976`.
- Tests that touch the live loop or `broadcast_signal`: `tests/test_specialist_live_runtime.py`,
  `tests/test_signal_shadow_loop.py`, `tests/test_telegram_bot.py`, `tests/ai/test_llm_slot_budget.py`,
  `tests/ai/test_armed_setup.py`.

### Batch 3 was never written to disk (leg 3, 2026-09-08)

The STATUS block committed at `65ddaeca` claimed "code findings batch 3 appended: HEAD moved to
4d8aec9b with zero source-path diff, EXPLAIN 2.99 ms, the three lag bands, the shadow and episode
paths, the WS buffer, the test harnesses, the golden-fixture precedent". **None of that is in the
file.** Measured: `git show 65ddaeca:tasks/o4-reemission-split-plan.md` and the working copy are
both 136 lines and identical, and `Select-String` for `batch 3|EXPLAIN|2.99|lag band|golden` hits
only the STATUS block itself. The previous leg wrote the STATUS block describing content it had not
yet written, then died. The "2.99 ms" figure is therefore unevidenced and is superseded by the
re-measurement below; nothing else from that list is relied on unless re-established here.

### Leg 3 probes, 2026-09-08 (PowerShell, same psql route, SQL files in the scratchpad)

- **Population moved: 176 rows** (was 175 on the previous leg's probe; one mech signal landed
  since). Every count below is over 176.
- **The proposed in-process read reproduces the script's `run_start` on 176 of 176.** Definition
  tested: `run_start = MIN(generated_at)` over the instrument's directive rows at or before the
  signal timestamp that are strictly after the latest at-or-before row whose `bias IS DISTINCT
  FROM` the latest row's bias (no `>= '2026-08-01'` cutoff; the instrument's very first row is a
  run start because no different-bias row precedes it). `run_start_agree` 176.
- **Timestamp choice moves nothing on the sample.** First-loop count (`seconds < 603`) is **71** on
  `payload->>'timestamp'` under the script's definition, **71** under the proposed read, and **71**
  on `signals.generated_at`; `straddle_pts_vs_saved` **0**. Rows within [590, 620] s of the flip:
  **64**.
- Directive rows since 08-14 per instrument: `GCZ6:COMEX` 417, `ESU6:CME` 414, `NQU6:CME` 416
  (contract-form instrument strings, the same form `signals.instrument` carries, since the script's
  equality join matches all rows). Earliest directive row `2026-07-19`, so the script's
  `>= '2026-08-01'` cutoff drops about two weeks of rows that the proposed read would see; on the
  sample that changed no `run_start`.
- **EXPLAIN ANALYZE of the proposed read** (three scalar subqueries, one instrument, `<= now()`):
  three `Seq Scan` nodes on `staging_mech_directives`, **Execution Time 9.627 ms, Planning Time
  9.284 ms**. No index is used because none exists beyond the primary key (previous probe). The
  literal `'GC'` matched zero rows, which does not shorten a sequential scan, so the figure is the
  table-scan cost at 2,4xx rows.
- `save_signal` (`repository.py:41-67`) sets `generated_at=datetime.now(timezone.utc)` at `:61` and
  returns only the row id, so the persisted `signals.generated_at` is not available to the caller
  before or after the save without a second read. `signal["timestamp"]` is set at
  `orchestrator.py:1705` inside `generate_signal`, before the cooldown check at `:1716`.
- `main.py:5669` is `from .signals.repository import save_signal as _save_signal`; the one call is
  `:5804`. The live loop stamps `specialist_live`, `specialist_cycle_id`, `specialist_panel_id`,
  `specialist_source_killzone`, `specialist_bias_generated_at` at `:5798-5802`, then saves at
  `:5804`, then branches on `_low_tier_broadcast_suppressed` at `:5818-5826`.
- `websocket/server.py:1059-1087` `_on_event`: `serialize(event)` and `json.dumps` run at publish
  time (`:1066-1067`), then the message is buffered (`:1071`) and broadcast. A payload key added to
  the dict after `SignalGenerated` is published at `orchestrator.py:1768` is NOT in the frame.
- ⛔ **WRONG, refuted 2026-09-08. See W2.4 item 1.** The note read: "The frontend does not consume
  `SignalGenerated`. `Grep` for `signal_generated|SignalGenerated` over `frontend/src` returns
  nothing; the only signal event it types and handles is `SIGNAL_UPDATED`
  (`frontend/src/types/events.ts:263,565`, `frontend/src/features/intel/useSignalEvents.ts:80`)."
  The grep searched the **Python** name. The wire name is `SIGNAL_CREATED`
  (`websocket/serializers.py:415`) and the frontend subscribes to it at
  `frontend/src/features/intel/useSignalFeed.ts:121` among others. Replaced by §2's P42 and P43.
- `orchestrator.py:3933` `def get_active_signals(self) -> list[dict]` is a public accessor over
  the tracked dict (the seam a test can assert through instead of `_active_signals`).
- `signal_attempts` rows (`signals/attempts.py:143-218`) persist `context_payload` (the gzipped
  INPUT context), `suppressed_duplicate` and `decision_json`; they do not persist the signal
  payload, so a classification verdict cannot land there without a migration.
- `tests/` contains no test naming `reemission_split` or `signal_directive_lag` (Grep, zero hits);
  the SQL script is an offline instrument with no unit harness.
- `AIConfig` flag precedent (`config.py:216-231`): `broadcast_low_signals: bool = False  # env:
  AI_BROADCAST_LOW_SIGNALS` at `:221` with the comment "Gates ONLY the Telegram broadcast: LOW-tier
  signals are generated, saved and published to the event bus and websocket either way";
  `signal_interval_seconds: int = 600` at `:223`; `signal_shadow_enabled: bool = False` at `:228`.
