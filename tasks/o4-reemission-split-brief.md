# Brief: plan the O4 re-emission split (record and do not send)

## STATUS

- **STATUS**: DISPATCHED 2026-09-07, on `fable-planner`, reading `45926575`.
- **LAST UPDATED**: 2026-09-07
- **Dispatch**: `Agent(subagent_type="fable-planner", description="Plan the O4 re-emission split", prompt=<the whole of "The brief" below>)`
- **Deliverable**: `tasks/o4-reemission-split-plan.md`, written by the leg, uncommitted.
- **Commit the leg reads**: `45926575` at dispatch. Peers commit continuously on this tree, so the
  leg is told to record the sha it actually read. The previous leg was dispatched against `5dc1f3b0`
  and read `55619e94` for exactly this reason.
- **After it returns**: read the plan, verify its load-bearing claims at the line rather than taking
  them, commit it verbatim first so the leg's record survives, then commit any correction on top.
  No plan reviewer, by the same reasoning as the placement-path plan unless the blast radius reads
  larger once the plan is in hand. This one plausibly does read larger, because it changes what the
  trader receives; decide after reading, not now.
- **Routing**: `fable-planner` at `xhigh`, operator instruction 2026-09-07. I had recommended
  `opus-planner` at `max`. Recorded in `tasks/operator-rulings.md`.
- **Sequencing**: D517's GATE reads *"It enters the next plan after the current two items ship"*.
  The operator sequenced the plan earlier than that. Planning is not building, and D517's substance
  is that nothing gets built without a plan, so this does not cut across it. The implementation
  still waits.

---

## The brief

Plan the implementation of the O4 re-emission split for BookSmart. Write the plan to
`tasks/o4-reemission-split-plan.md`. Do not write, edit or commit any source, test, config or
migration file. Do not commit anything at all: three sessions share this working tree and the
orchestrating session handles all commits.

### What this is, and what is already settled

The weekly signal review measured a split in mech signal quality either side of a directive flip. A
signal emitted on the **first** loop after the directive flips reaches T1 before its stop **32.5%**
of the time (25 of 77) on a race that pays 50%. A **repeat** emission on a directive already in
force reaches it **55.2%** of the time (53 of 96). Gap **+22.7 pp**, two-proportion p=0.0028, and it
survives three tests that do not assume the rows are independent.

The adopted rule is: **the first emission after a directive flip is recorded and not sent.**

This is ratified as **D517** in `docs/work-inventory.md`. Read that row. **You are planning the
implementation, not re-deciding the adoption.** Do not re-run the statistics, do not re-argue
whether the effect is real, and do not propose widening the dedup window instead. That last one is
explicitly rejected in D517 with its reason: the repeats are the better half, so a wider window
deletes the wrong cohort.

Three things from D517 you must carry rather than re-derive:

- Size any expectation off the **out-of-sample +18.0 pp** and the bootstrap floor **+8.4 pp**. The
  discovery week's +37.7 pp is the bootstrap's upper bound and is rejected as a basis for forecast.
- The rule **deletes a negative-edge cohort**; it does not harvest an edge. Repeats are not
  significantly better than a coin (p=0.36). Firsts are significantly worse than one. If your plan's
  prose says the rule harvests a delayed-entry edge, it has the framing backwards.
- The check on the rule is the first weekly signal review after it deploys, re-running the same
  split on the rows the rule itself produced.

### The constraint, and it is load-bearing rather than a preference

`MECH_POSITION_OPEN` keys on a **tracked** signal row, not on a sent one. So "records and does not
send" must keep the insertion into `_active_signals` and suppress **only the delivery leg**.

If the suppression is implemented by skipping that insertion, the gate stops seeing the suppressed
head, **273 clustered `MECH_POSITION_OPEN` candidates** (89% of 308 since 2026-08-14) become
reachable, and the counterfactual the whole adoption rests on breaks in a direction nobody has
measured. Those candidates produced no signal row, so they have no geometry and no outcome: the
damage would be unmeasurable after the fact, not merely unmeasured.

Your plan must state, in a decision with its evidence, **which line performs the suppression and why
that line cannot skip the dict write.**

### Anchors, re-measured 2026-09-07 at `45926575`

⚠️ **D517 and the O4 report both cite the pre-drift line numbers. They are stale — peers have been
committing all week. Use these, and re-verify before relying on any of them.** Anchor on the
identifier, never the number.

| what | D517 says | measured today |
| --- | --- | --- |
| `_active_signals` insert in `generate_signal` | `orchestrator.py:1757` | **`:1765`** |
| `SignalGenerated` publish | `:1760` | **`:1768`** |
| attempt recorded as emitted | `:1782` | **`:1790`** |
| `_select_active_position` | `:1123-1145` | **`:1137-1156`** |
| rehydration from persisted payloads | `:4157-4161` | **`:4194`** |
| the `MECH_POSITION_OPEN` assignment | not cited | **`:3559`**, gate constant at `:215` |

Confirmed at the line today: `_select_active_position` filters on `status == "ACTIVE"`, instrument,
`signal_type in ("LONG", "SHORT")` and `_has_unhit_target`, and reads nothing about delivery. The
ordering insert → publish → attempt-recorded holds as described.

### A lead worth checking first, offered as a hypothesis and not as a decision

There appears to be an existing record-and-do-not-send precedent of exactly this shape:

- `main.py:5763` calls `orchestrator.generate_signal(...)` in the live signal loop.
- `main.py:5804` persists it with `_save_signal`.
- `main.py:5818` calls `_low_tier_broadcast_suppressed(signal, ai_config.broadcast_low_signals)`
  (defined at `main.py:805`), and `main.py:5826` is `await bot.broadcast_signal(signal)` in the
  `else`.

If that is the live mech delivery leg, then the constraint above may be satisfied **by
construction**, because `_active_signals[...]` is written *inside* `generate_signal` at `:1765` and
has therefore already happened by the time control reaches `:5818`. That would make the suppression
a second predicate at an existing branch rather than new plumbing.

**Verify this before building on it.** I checked that `_low_tier_broadcast_suppressed` and
`_save_signal` each have exactly one call site in `main.py`, but I did not establish that this loop
is the only path a mech signal takes to a trader, and there is a second delivery topology nearby:
`main.py:3459-3463` wires an `EpisodeEmissionService` whose `deliver` is
`fan_out(("telegram", bot.broadcast_signal), ("ws", _ws_deliver))`, driven by `EpisodeArmed`. There
is also a staging path around `main.py:942-961`. Establish which paths a mech signal can reach a
trader through, and make the plan close **all** of them or say explicitly why the others cannot
carry one.

### The design question I think is the hard half, so do not treat this as a pure suppression task

The report classified rows as FIRST or REPEAT **after the fact**, in SQL, using
`scripts/sql/signal_directive_lag.sql`. The rule has to make that call **at emission time**, in
process, before the signal is sent.

So the plan must lock: **how does the orchestrator know, at the moment it is about to deliver, that
this signal is the first loop after a directive flip rather than a repeat?** Decide whether that is
derivable from state already in hand (the bias tracker and directive state are right there — the
`MECH_BIAS_INVALID` gate reads `bias_status.fired_trigger` around `:3538`), or whether it needs
something persisted, and prove the in-process definition **agrees with the SQL definition the
measurement used**. If the two definitions disagree, the deployed rule is not the rule that was
measured, and the weekly re-check will be scoring a different thing than the adoption did.

Treat any divergence between the two as a blocker to name, not a wrinkle to smooth.

### Other questions the plan must lock, each as a decision with rejected alternatives

1. **What still happens to a suppressed signal.** Is it persisted by `_save_signal`? What
   `signal_attempts` outcome is recorded, given `OUTCOME_EMITTED` would now be a lie and the attempt
   row is the measurement unit? Does it still reach the dashboard over WebSocket? Each of those is a
   separate call with its own consequence for the weekly re-check, which needs to be able to find
   these rows afterwards and score them.
2. **Rollback.** Whether this ships behind a flag, what the flag defaults to, and what turns it off
   in a hurry. Note that adding an env var means `.env.prod` is a staged deploy that fires on the
   next container recreate, and a `config/` template edit is live on the next process start; both
   traps are in AGENTS.md. Say which one you are choosing and what it takes effect on.
3. **Whether the trader is told anything.** If your answer is that the trader sees nothing at all,
   say so and say why. **Do not design any user-facing copy**: anything a human reads as the product
   comes back to the operator, so surface it as a decision for them rather than writing the words.
4. **Test strategy**, to this repo's standard: red before green, the failing test committed on its
   own first, and a mutation pass at the seam the user observes rather than at the line the test
   names. Name the mutants and what kills each. The constraint above is the thing most worth a
   mutant: a test that fails when the `_active_signals` insert is skipped is the guard that matters
   most, because that failure is silent and unmeasurable in production.
5. **A reason for NOT doing something is a load-bearing claim.** If you reject a backfill, a shadow
   arm, a migration or a second delivery path on the grounds that it is unnecessary, that reason
   goes in the premises table with a label and evidence, held to the same bar as a claim supporting
   work. D480 is the worked example of that rule catching a wrong estimate.

### Collision warning

A second plan is already delivered against this same file and is awaiting implementation:
`tasks/placement-path-parse-plan.md`. It changes `_init_placement_path`, whose call site is
`orchestrator.py:1761-1763` — **the four lines immediately above the `:1765` insert this task must
not disturb.** Read that plan. Say in your own plan whether the two conflict, and if they touch the
same region, say which should land first and why.

### Process requirements

- **Phase 0 first.** Before forming any hypothesis, grep `tasks/` and `docs/` for the identifiers
  this task turns on — `MECH_POSITION_OPEN`, `_active_signals`, `broadcast_signal`,
  `_low_tier_broadcast_suppressed`, `signal_directive_lag`. Grep the symptom's own vocabulary, not
  your theory's. A prior claim marked *predicted* or *expected* is a competing hypothesis with a
  head start, not something to wave off.
- **`## Premises` table, and it is audited.** Every load-bearing factual claim gets a row: the
  claim, its label (**measured** / **mechanism** / **observed**), the command or `file:line` that
  established it, and the date. **One row, one claim, one label** — an inference drawn from a
  measurement is a separate claim and cannot inherit that measurement's label. Evidence is never a
  citation to another document: a diagnosis written in a register is a hypothesis somebody recorded.
  A claim you cannot evidence moves to OPEN as a blocker rather than being softened into prose.
- **STATUS block** at the top of the plan: `STATUS`, `LAST UPDATED`, `DONE`, `NEXT`, `DECIDED`,
  `OPEN`.
- **Record the sha you actually read** in the plan header.
- **Never open `.env.prod` or `.env.staging`** — no `Read`, no `cat`, no copy. Names only, via a
  redacted grep. Never run bare `docker compose config`; it prints every value in that file. If the
  task seems to need those contents, it does not.
- **The Bash tool on this host intermittently accepts a call, runs nothing, and reports success.**
  It recurred twice on 2026-09-07. Run gates through `PowerShell`. If a command whose pass is empty
  output returns empty, re-run it in the other shell before believing it. Prefer a check whose empty
  output is impossible: a `wc -l` on an existing file returning nothing refutes itself.
- Gates, if you run any: `$env:PYTHONPATH="src"; python -m pytest tests -q` and
  `python -m ruff check --no-cache src scripts tests`. The `PYTHONPATH` and the `--no-cache` are both
  load-bearing; without them you are testing the sibling repo and reading a cached lint verdict.
- **STOP and say so rather than planning through it** if the work would require deleting substantial
  logic that is not yours, a Rithmic path in Python, a change to `BaseFeed` / `BaseOptionsFeed`, or
  writing `.env` from code.

Return the plan. Findings, not edits.
