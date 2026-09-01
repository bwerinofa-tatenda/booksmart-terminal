# Episode instrumentation - the second half of P8 - plan of 2026-09-01

Parent: `tasks/signal-redesign-implementation-plan-2026-08-22.md`, P8 item 2, which this plan
closes the NEXT of. Companion evidence: `docs/emission-threshold-recommendation-2026-09-01.md`
and market-dynamics ledger entries 8.31, 8.32 and 8.33.

Reviewed 2026-09-01 by **Fable at `max`** (operator-requested, because the draft ran on Opus
before the model switch landed): **NEEDS-FIXES, 0 blockers, 6 majors, 7 minors, all folded into
this revision.** Report: `docs/episode-instrumentation-plan-review-2026-09-01.md`, whose line
citations resolve against `821489ca`, not this revision. The three mechanism-changing majors
(M1 amnesia, M3 capture path, M4 floor) were re-verified at the line by the dispatching session
before folding.

## Effort boundary

- **Drafted on Opus at `max`; reviewed by Fable at `max`.** No code was written at this tier;
  the probes behind 8.31 to 8.33 are scratchpad-only and this file is the deliverable.
- **EI-1a through EI-4 implemented at `high` (Opus), per the operator's instruction of
  2026-09-01.** The implementing session PAUSES before its first edit and confirms the switch
  happened; a model claim is checked against the model line in context, not assumed from a
  planned switch.
- **EI-5 executes at `xhigh`, and the checkpoint IS that switch** (review M5: the draft said
  EI-5 runs "at high throughout", contradicting its own checkpoint). Inherited from the parent
  plan's ruling: migration 0042 plus two writes on the live emission path. `xhigh` is an
  operator checkpoint, not self-service. The implementer stops at the EI-5 boundary, reports
  EI-1 to EI-4 closed, and asks for it.
- **Routing inside implementation** (operator instruction of 2026-09-01: Sonnet and Haiku take
  the simple mechanical legs, the complex work stays on the strong model, and quality is never
  compromised for tokens): each EI item below carries a routing line. When unsure whether a leg
  is simple enough for Sonnet, it is not.

## STATUS

STATUS: **DEPLOYED 2026-09-01T21:15:03Z at `5f29deb4`.** Implementation closed; the open work is
the post-deploy measurement list, which lives in its own file. What follows is the pre-deploy
record, kept as written.

STATUS (pre-deploy): IN PROGRESS at `xhigh`. **The EI-5 checkpoint is CLEARED** - the operator switched effort
on 2026-09-01 and said continue. EI-1 to EI-4 are closed: the replay is tracked, tested and
validated against the live gate log at 303/303, the four calibration analyses have run (one
settled, three held at the gate, ledger 8.34), and the unread-streams census is a clean negative
(ledger 8.35). **EI-5 next**: migration 0042 and the two writes on the live emission path.
⛔ **SCOPE CHANGED 2026-09-01 by operator ruling ("finish this work so we can deploy once").** The
sprint now finishes everything that has to be in the image or the schema, in one pass, and every
measurement that needs post-deploy tape moves to
**`tasks/post-deploy-measurements-2026-09-01.md`**. Three things this pulls IN that section 1 used
to disclaim: the four section 9 config values (set today at their best pre-deploy estimate, tuned by
a later session); the bare-instrument normalisation at the emission boundary; and the `signal_code`
collision if its blast radius is small. One thing it pushes OUT: EI-6, which is now work-order row
W1. The migration is no longer held back to protect the deploy batch's revert-safety, and the
config commit goes LAST because it activates on the live `config/` mount at the next process start.
⚠️ **Read every measurement in this plan as PRE-DEPLOY.** Operator ruling 2026-09-01: the
undeployed batch changes the micro and macro pipelines materially, so the stored episode and
emission record describes the shipped image, not the one about to ship. Consequences, in
`tasks/operator-rulings.md`: the deploy is a boundary in the data and pooling across it is
contamination; **the 300-hour gate holding EI-3a to EI-3c should restart at the deploy** rather
than accumulate through it; and the threshold fits are provisional. This raises EI-5's value
rather than lowering it, since the table it builds is what captures the post-deploy record from
its first minute.
LAST UPDATED: 2026-09-01T21:22Z.

✅ **DEPLOYED. Step 9 is DONE and this plan's implementation is CLOSED.** `5f29deb4`, clean rather
than `-dirty`, at **2026-09-01T21:15:03.035471451Z** - that timestamp is the DEPLOY STAMP and is
filled into `tasks/post-deploy-measurements-2026-09-01.md`. NEXT is that file, not this one.

| window step | result |
| --- | --- |
| Memory at 21:00:24Z | Available **1,474 MB**, committed **80.4%**, both inside their abort lines |
| Autoheal | `Disabled` before, `Ready` after, re-enabled in the `finally` |
| Template edits | `git cherry-pick 273ceda3` -> `61df6534` |
| 24-file config gate | **777 passed in 16.73s**, identical to the first window |
| Full suite | **7,304 passed, 27 skipped**, identical to the last green |
| Deploy attempt 1 | clean preflight abort, `CADDY_DOMAIN` unset, nothing touched |
| Deploy attempt 2 | end to end, exit 0 |
| Migration gate | DB found at `0041`, upgraded to head, so `0042` and `0043` both applied |
| Health gate | PASSED, 5 containers; caddy edge check PASSED |
| `RestartCount` after | **0 on every container**, so nothing crash-looped |
| `timescaledb` / `nats` | **NOT recreated**, both still at `2026-08-31T07:19:50Z`, no tape hole |
| SPA | built into `dist.next`, swapped, `dist.rollback` retained |
| W0 | **PASSED**, GC 0.36 / ES 0.40 / NQ 0.32, half-life 3600.0 in all three processes |

✅ **The defect this deploy existed to fix is measured live, not assumed.** `EPISODE_CODE_PREFIX`
now resolves inside the running image at `/app/src/booksmart/signals/repository.py:144`, where the
same grep returned exit 1 before the window. So `get_latest_signal` excludes `EP%` rows and the
D458 cooldown anchor can no longer latch onto an emission. Both migrations verified from the DB
rather than from the log: `to_regclass('public.ledger_gate_decisions')` resolves and
`pattern_episodes.observed` exists.

⚠️ **The one thing to carry into the next session: `CADDY_DOMAIN` must share a call with the
script.** It is deliberately absent from `.env.prod`, the caddy overlay's `:?` interpolation is
error-if-unset, and shell state does not persist between tool calls, so exporting it in an earlier
call sets it in a shell that is already gone. Read it back from the running edge:
`((docker inspect booksmart-caddy-1 | ConvertFrom-Json).Config.Env | Where-Object { $_ -like 'CADDY_DOMAIN=*' }) -replace '^CADDY_DOMAIN=',''`

✅ **THE BLOCKER BELOW IS CLEARED AND THE TREE IS CLEAN.** The other session compiled its bridge
work green in the SDK container (265 passed, 0 failed) and committed it at `342d568a`, with its own
STATUS at `58c33b85`. Nothing of theirs was committed, parked or stashed by me.
`git status --porcelain --untracked-files=no` returns empty at `1de33391`.

⏳ **HOLDING FOR THE 21:00Z CME BREAK, and it is my decision rather than a new blocker.** Two
reasons, recorded in full with their measurements at `tasks/deploy-batch-2026-09-01.md` §6a.
`\Memory\% Committed Bytes In Use` reads **85.8%** against the ~85% abort line that earlier windows
on this host used, while `\Memory\Available MBytes` is comfortable at **1,556** - so this is not the
2026-08-18 starvation shape, but one of three counters is over its line. The better reason is the
second: the bridge now rides this batch, and it reconnects to Rithmic in order to install code whose
only exercise so far is a unit suite. Inside the break there is no tape to lose. If both counters
still fail at the break, the reading goes to the operator rather than the window being pushed again.

✅ **Reason 1 discharged at 20:51:57Z: 79.1% and 2,331 MB, both passing.** The peer's SDK container
exited and took the transient charge with it. Reason 2 is what the remaining minutes are for, and
the counters get read a third time inside the window regardless, since they moved 6.7 points in
seventeen minutes on a host three sessions share. Table at §6a, committed `8a0597a2`.

⚠️ **The autoheal reasoning under §2.1 was WRONG and is corrected at `0660d9a5`, raised by the peer
session and verified at the line before applying.** The manifest said autoheal restarts containers
on a five-minute tick; `docker_autoheal.ps1:289` exits on any healthy probe without touching a
container, and the only unscheduled restart that is not the full `wsl --shutdown` recovery is caddy
alone. **The emission exposure is unchanged** - the trigger is a wedge rather than a schedule, so
what moves is the arithmetic of waiting and not the risk. The half that cuts the other way is
sharper and is now a ⛔ there: `Test-MarketClosed` is the WEEKEND window only
(`market_window.ps1:50-54`), so on a Tuesday the recovery's market gate is open through the break
and a wedge during the container recreate would attempt `wsl --shutdown` on top of `deploy.ps1`.
**Step 9's `Disable-ScheduledTask` is therefore load-bearing rather than hygiene, and the break
provides none of that protection by itself.**

📌 **Owed at window close, and written here because a promise made in a chat window dies with it:
tell `booksmart-terminal-92` whether the BRIDGE came up.** Steps 0(b) to 0(d) of
`tasks/options-strike-trim-2026-08-31.md` are wire measurements against `subscribe_options_symbols`
from inside the compose network, so they are blocked until `342d568a` is running and unblocked the
moment it is. The check is `docker inspect booksmart-rithmic-bridge-1 --format
'{{.State.StartedAt}}|{{.RestartCount}}'` plus `rithmic.status` showing `connected=true`, which is
step 5's re-record anyway - so this costs nothing beyond the message.

⚠️ **TWO THINGS THE WAIT TURNED UP THAT CHANGE THE BATCH, both found by recomputing rather than by
reading.** The Python commit count moved from 28 to **45** with nothing deployed and nothing
rebuilt, purely because three sessions kept committing. And **the batch is no longer zero-migration**:
`0042` and `0043` are both mine and both landed today. That file's own instruction was to re-read
the decision if a migration appeared, so it is re-read - both are additive, both `IF NOT EXISTS`,
both carry a working `downgrade()`, so a revert leaves an unused column and an unused table behind
rather than needing an unwind. What was false and is now corrected is the flat "no migration to
unwind" line in its rollback section.

⛔ **THE DEPLOY WINDOW WAS OPENED AT 20:21:19Z AND CLOSED AGAIN AT 20:26Z WITHOUT DEPLOYING. The
blocker is the OTHER SESSION'S UNCOMMITTED WORK, not anything in this plan.** `deploy.ps1:466-471`
refuses a tracked-dirty tree without `-Force`, because an image built from one does not correspond to
any commit, and the tree carries **85 uncommitted lines across
`services/rithmic-bridge/src/Nats/CommandListener.cs` and
`services/rithmic-bridge/src/Rithmic/SubscriptionManager.cs`**. That is the peer session's in-flight
green for its own red test at `98ac91af`. **`-Force` is NOT the answer and was not used**: it would
build the C# Rithmic bridge from another session's half-written source and ship it to the live
Rithmic connection, which is the single path this project has no second of.

**What the window did, in order, so a resume does not repeat it:** autoheal disabled and the before
state recorded at 20:21:19Z; the three template edits made and committed at `273ceda3`; the 24
test files that read a template run as the in-window gate at **777 passed in 15s**; the dirty gate
then found the peer's files. The commit was **reverted at `13f73e7e`** so the live `config/` mount
matches the shipped image again, and the autoheal task was re-enabled.

✅ **The window stayed shut, and that is measured rather than assumed.** `RestartCount` and
`StartedAt` were recorded before, and after the revert every container reports the same uptime:
`booksmart-1` and `booksmart-nq-1` up 37 hours, `booksmart-es-1` up 36 hours, the bridge up 6 hours.
Nothing restarted, so no process picked up ES at 0.40 on the shipped image and no pre-deploy row is
contaminated.

🔑 **To resume: re-run the six steps exactly as written in step 9 below.** The only precondition that
changed is `git status --porcelain --untracked-files=no` having to come back EMPTY first. The
template edits are `git cherry-pick 273ceda3` or three one-line `Edit`s; the message and the
measurement behind them are in that commit either way.
⚠️ **The stamp this field carried until now, `2026-09-01T21:05Z`, was WRONG, and overwriting it
quietly would lose the tell: it sat three and a half hours in the FUTURE of the commit it
described** (`7f71514e`, authored `19:31:44+02:00`, so 17:31:44Z). The host clock is UTC+2, so a
local time labelled `Z` runs two hours fast, and 21:05 had not happened in either zone. A progress
log whose stamps run ahead of its own commits cannot order a resume, which is the one thing it
exists to do. Take the stamp from `[DateTime]::UtcNow`, never from `Get-Date`.
**Steps 1 to 7 are all closed and
committed.** EI-5 (0042 the column, 0043 the table, both writes on the live emission path, mutation
9/9 and 12/12), step 6 at `003c746f` (mutation 5/5), step 7 at `75a04787` and `adf4efaa` (mutation
5/5 and 4/5). Full suite green over the F4 green at **`7286 passed, 27 skipped` in 614s**, run
`bkkbs0wfd`, which collected before any mutant and so validates exactly the committed state.

⚠️ **A SUBAGENT IS RUNNING AND THIS IS THE ONLY RECORD OF IT.** Two `opus-reviewer` legs were
dispatched concurrently at 15:55Z, as the council step this plan's line 8 requires.

- **Report paths, three of them.** Each leg writes its own file so the two cannot overwrite each
  other: `docs/episode-instrumentation-ei5-council-a-2026-09-01.md` (leg A, defects) and
  `...-council-b-2026-09-01.md` (leg B, trace-to-request). This session writes the merged
  `docs/episode-instrumentation-ei5-council-2026-09-01.md`. All three need a `!docs/` line in
  `.gitignore`. Nothing else in this task proceeds until they are written.
- **Commit under review:** `adf4efaa`. Findings cite line numbers against THAT revision, so resolve
  a citation with `git show adf4efaa:<path>` rather than by opening the working copy.
- **Scope given:** the whole EI-5 range, `8daf94d9..adf4efaa`, twelve commits.
- **The one command that shows whether either leg left anything behind:**
  `ls docs/episode-instrumentation-ei5-council-*-2026-09-01.md`. An absent leg file means that leg
  died before writing, which is a LOSS to re-dispatch, not a nothing.

✅ **BOTH LEGS ARE IN and their reports are committed at `a18edb48`.** Leg A (defects): NEEDS-FIXES,
no blocker, 4 majors, 24 raw findings culled to 15, 36 mutants applied with 27 killed. Leg B
(trace-to-request and deploy): NEEDS-FIXES, 6 majors, 16 raw culled to 11, and **none of its majors
is a defect in the committed code**. Batch full suite green at `7266 passed, 27 skipped`.

⚠️ **Both legs independently report the `Bash` tool DEAD on this host** and both fell back to
PowerShell, which is D484 working. Without it every gate in both reports would have read false-clean,
because an empty return from a dead shell is what a passing gate also looks like.

**Step 8a, the fixes the council found. Each is red-first and committed on its own.**

| # | finding | what | mine? |
|---|---|---|---|
| F1 | A-V1 | `replay_signal_construction.py:660-667`, an UNSCOPED `signal_attempts` lookup three statements above the one `adf4efaa` fixed. 43 of 158 replayed signals (27%) take `decision_json` from another product | yes, and it is a miss in my own step 7 pass |
| F2 | A-V2 | `history_api.py:910-916`, `signal_events` is the one `bd` domain with `keying="optional"` and no `product_stamped`, so `_resolve_key` returns `None` and the instrument filter is SKIPPED. 304 rows, ~59% foreign to any one product, live frontend domain | yes, one keyword plus the arm every sibling has |
| F3 | A-V3 | the `conviction`/`raw_conviction` swap survives because the test helper defaults both to `0.42`. They differ only under saturation, which is the column's whole purpose | yes |
| F4 | B-M1 | `observed` reaches 2 of 5 detectors; 1160 of 1682 rows (69%) write `{}`. `LOADING_AGGRESSIVE` is 953 of them and ES is 77% that one detector, which is the product step 9 cuts | yes, `loading.py` already has `volume` in scope at the hook |
| F5 | A-V4 | `break_accept.py:149-152` sets `observed` only on the ACCEPTED branch, so the DE-7 sample is censored and the fit can only argue upward | yes |
| V5 | A-V5 | the shadow sweep's de-dup is keyed on a bare `signal_code`, so a sibling's emission swallows this product's shadow attempt. Latent: 0 of 116 collide today. **The F1 pass ruled this out wrongly** | yes |
| F6 | B-M2 | completion criterion 7's post-deploy config read-back is on no work-order row | yes, a W0 row |
| F7 | B-DR1 | "last and alone" is right about commit ORDER and silent about the WINDOW: `config/` is live at Edit time, so any restart between the step 9 edit and the recreate arms ES at 0.40 on the SHIPPED image | yes, a written procedure |

**Two findings are NOT mine and go to the operator, both image-resident so both must be settled in
this window rather than deferred**: B-M3, the emission-message framing, whose product is text a
trader reads; and B-DR3, that this deploy is 35 commits and turns trader-visible emission delivery
on for the first time, taking the platform from zero to about 59 signals a week.

**F1 and F2 are CLOSED**, each red-then-green on its own, and both numbers reproduced against
production before the red arm was written rather than taken from the report. F2's contamination is
worse than the row above says: the frontend already guards signal CARDS with `belongsToProduct` and
`useSignalEvents` has no equivalent guard, so a foreign lifecycle event could attach to a local
signal's timeline through the shared `signal_code`. F1 carried one bin-1 extra, named in its own
commit: the two scoped queries assert on SQL TEXT, which cannot see a predicate bound to the wrong
column, so `run_db` now has a recording-stub seam and all three per-signal bindings are pinned.

⚠️ **CORRECTION, and it is mine. That paragraph ended by ruling out the shadow-attempt sweep, on
the ground that "this study spans products by design". The premise is right and the conclusion does
not follow, because it answers a question about the POPULATION query and the defect is in the
DE-DUP built from it.** `SIGNALS_SQL` spanning products is correct and stays. `emitted_codes`,
assembled from its rows, held bare signal codes, and a code carries no product component (D491), so
a GC attempt that never emitted was dropped as a retry of an ES emission sharing its code. Fixed at
`9541896f` red and `cd8b4231` green: the set is keyed on `(product, code)` and the sweep selects the
`instrument` it needs. **Latent, not active** - of 116 shadow attempts in production on 2026-09-01,
none shares a code with any emitted signal in either direction, so the skip never fires today.

Two things the fix turned up that the report did not. The two tables spell the instrument
differently: over 30 days `signals` carries both `GCZ6` (3 rows) and `GCZ6:COMEX` (53) while
`signal_attempts` carries only the qualified form, so the comparison has to be on the product and a
raw string compare would silently stop de-duplicating 11 rows of 143. And the fourth mutant SURVIVED
both behavioural arms: dropping `instrument` from the `SELECT` is a crash on the first shadow row in
production and a pass in the suite, because the stub row is a `SimpleNamespace` and carries the
attribute whatever the query asked for. Killed by a text arm, which is why the query is now a module
constant.

**F3 and F5 are CLOSED.** F3 at `821fd7d4`, two mutants killed, and the second is the finding:
deleting `raw_conviction` from the row dict was invisible to the whole episodes suite, because the
existing arm tests for row keys the model LACKS and says nothing about a column the row is MISSING.
F5 at `1c3de6f1` red and `da6cc367` green, with a fourth mutant that survived and is pinned
separately at `2c362072`. The detector now records the pair on the REJECTED branch, which reverses
the contrary decision `on_excursion`'s own docstring carried; that docstring was right about a START
(one close and one minute of volume describe no run) and wrong about a rejection, which is precisely
the sub-threshold tail the fit needs. Three paths keep an empty `observed` and each has its own arm:
an expiry, a start, and a start arriving on top of a live candidate, where the pair on hand was
counted against the new anchor.

**The surviving mutant is worth carrying forward, because it is the same shape as F1's.** The runner
could bind `closes=event.min_closes` and every test in the tree stayed green, writing a row that says
each failed run reached exactly the bar it failed. Read off the table that is a perfectly calibrated
gate, and it is invisible to the detector's arms because those are handed the pair directly. The
acceptance leg already had that guard; the rejection leg did not.

**V6, F4, F6 and F7 are CLOSED.** V6 first, at `5af8c522`, because F4 is the change that makes it
matter: `EpisodeCandidate` copies `observed` at the open and `resolve` copies it again into the row,
both copies were already in `base.py`, and neither was reachable by a test, so either could have
been read as redundant and deleted. F4 fills the dict in place on a candidate the detector is still
holding, which is exactly what those two copies exist to survive. Three arms, three mutants, three
kills, and the third is the case no other arm sees: one shared empty dict across every candidate
opened with nothing measured, which is the defect the comment at the copy site names.

F4 at `628b5005` red and the green after it. The open records the print that started the first
burst; the arming or contradicting burst records its own on the way out. An EXPIRED campaign keeps
one key rather than a zero, so the absence is the reading. **Two of its four mutants needed arms
that did not exist**, and both are the same blindfold in different places. Recording
`large_print_min_contracts` in place of the print passed every replayed window, because those assert
the value is at or above the floor and the floor is; only a hand-built arm carrying a size that
differs from the floor can see it. And the fourth is F5's mutant again, at the same site: the runner
binds `volume=event.volume`, binding the floor there instead left every verdict, stamp, side and
price unchanged across the whole suite, and the row it writes says every campaign in production
opened on exactly twenty lots. The runner arm that claimed in its own docstring to prove the size
survives the trip asserted everything except the size; it now sends two different sizes and reads
them back off the row.

F6 is W0 in `tasks/post-deploy-measurements-2026-09-01.md`, placed above W1 so the existing numbers
stay citable. It asks `ledger_gate_decisions` for the min AND the max of `threshold` and
`decay_half_life_s` per product, because a min that differs from its max is the interesting failure:
two thresholds live under one product means one process picked the edit up and another did not, so
the boundary sits inside the sample. F7 is the deploy-window procedure written into step 9 below.

**A-V14 is folded into the same procedure**, at step 4, because it is about the same window. The
batch carries two migrations and `up -d` would recreate onto the new image against the old schema.
Measured rather than argued: a write to a table that is not there burns the full
`(0.05, 0.2, 0.5)` retry budget, so **0.75s of every flush**, then raises into `on_loss`, which
force-closes the coverage interval and fires `recorder.ingest_loss_rows` as a CRITICAL at
`delta_gt 0` with no sustain. `deploy.ps1` migrates from the freshly built image before it
recreates, which is why the step names it and not the shorter command.

**V9, V10, V7 and V8 are CLOSED, and the four remaining council minors are ruled in D492.**

V9 at `353511c4`. `_flush_ledger` records the gate row BEFORE it arms, and `_store_gate_decision`
carries its own handler, so a batch-writer fault cannot cost the emission or mislabel itself as
`episodes.ledger_failed`. The seam took a second attempt: a raising SUBSCRIBER proves nothing here,
because `EventBus.publish_sync` schedules a task and swallows its own `RuntimeError`, so the arm
would have been vacuous. `_ArmHostileBus` refuses `EpisodeArmed` at the bus, and refuses only that,
for the reason `_GateHostileWriter` is selective: the runner broadcasts every resolved episode
through the same method from OUTSIDE the handler, so a bus refusing everything raises on the
broadcast first. **Two mutants, two kills, one per assertion.** Swapping the two calls loses the row
and **405 other episode tests stayed green**, which is the finding: the ordering was unpinned.

V10 at `6f631831`. The honest mutant needed BOTH layers, a column added to `GateDecisionLogModel`
and to 0043's `CREATE TABLE` and left out of the row dict, because the migration-agreement arm
passes whenever the two layers agree with each other. 1 failed, 15 passed, and only the new arm saw
it.

V7 at `7882a87a`. `qualified_instrument` is applied at `to_signal` alone, on purpose:
`emission.instrument` labels three `episodes.emission_*` lines and every other line in the layer is
bare because the ledger's is. The pair is asserted together, since either half alone reads as a
preference about one string. Two mutants, two kills. **The comment budget refused the first attempt
at 60%**, and the fix was to cut the docstring and put the reasoning in the commit message, which is
D429 working as intended rather than a pragma.

V8 at `a8d3ee1d`. `ddl_reader` parsed `upgrade` alone, so a downgrade body replaced by `pass` left
every check in both persistence suites green: the files read as gated and were not. `reverses()`
reads the downgrade body; one arm per migration. 0042's is the one that matters more, because a
table left behind is obvious and a column is not. Two mutants, two kills.

D492 at `4f64d02d` rules the four minors that need no code. **A-V11 is refuted on the mechanism and
on the tape**: every `SignalUpdated` is built with the signal's own instrument, and the production
control returned 495 joined pairs with 191 contract mismatches and 191 root mismatches, identical,
so no same-product cross-contract pair exists. The one real residue was a WORD, and it is fixed:
`_product_of` called `split_part(instrument, ':', 1)` "the contract root" when it yields the
contract. **A-V12 is refuted by control and has NO honest seam** (`update_type` is `NOT NULL`, 0 of
304 rows are NULL, and the fixture builds SQLite from the same models), so the missing seam is
recorded as the finding. **A-V13's 11 bare rows are not backfilled**, because they are exactly what
ledger 8.31 to 8.35 was computed over; the removal trigger is in the row. **A-V15 goes to the
operator**, since desk-wide coverage scoping is text a user reads.

**The full-suite gate is GREEN at `7291 passed, 27 skipped` in 616s**, run `bgjnfqstu`, collected
over `43b1b618` and so validating exactly the state committed at that point.

**B-M1's REMAINING HALF IS CLOSED**, red at `c51a8c55` and green at `e116cf0c`, and it was bin-1
work rather than a new item: F4 shipped `observed` on the two LOADING detectors and F5 on
BREAK_ACCEPT, which left `FLOW_ABSORPTION` and `LEVEL_RESOLUTION` still writing `{}`. Sized against
production before the red arm rather than taken from the report: 124 plus 13 of 1759 rows, so **7.8%
uncovered, not leg B's pre-F4 69%.** Both values were already computed and thrown away, so the fix
is 11 lines.

`flow_absorption` keeps the directional move at each of its two sample points, and the SIGN is the
whole answer rather than a detail: PROMOTED is the move against the aggressor and INVALIDATED the
move with him, so an unsigned number reports the size of a result and not which result it was. That
is the same `abs()` that separates SVI from VPIN, one file over.

`level_resolution` keeps `contest.holds` in `_close`, the single exit all four verdicts pass, and it
is written on every exit **including zero, which is the opposite of BREAK_ACCEPT's rule and needs
its reason stated**: there an empty dict means the acceptance event never arrived, so nothing
measured the run, while here the detector counts defences itself and watched the whole window. A
zero is therefore a reading. Without it an EXPIRED contest defended once is indistinguishable from
one nothing ever touched, which is exactly the censoring F5 removed from `break_accept` and is the
split section 8(e) reads a level's outcome off.

**Seven mutants, seven killed**, the tree restored by `Edit` between each. The two that matter:
suppressing the write at zero, and writing the count at the DEFENCE rather than at the close. Those
are the same defect by two routes and both are caught only by the zero arms, which is what those
arms exist for.

✅ **The call is recorded at `4a91e25a` as D493**, carrying the three alternatives that were rejected
rather than only the one that was taken, because each is a call a later session could reasonably
reverse without the reasoning in front of it. The same commit widens W1 item 2 of the work order
from two detectors to five: left as it was, the post-deploy proof would have passed while three
detectors wrote nothing, which is the completion check reading clean on the thing this sprint
delivered. It also names the one empty dict that is CORRECT, since a `flow_absorption` candidate
whose contract rolls before either sample point never measured a move.

✅ **The closing full-suite gate over the final code state is GREEN: `7301 passed, 27 skipped` in
608.84s, exit 0**, run `b0e32is12`. It collected after `e116cf0c` and after every mutant was
reverted, so it validates exactly the committed state and not a tree with a mutation still in it.

**The merged council report is written and committed at `3cb47093`**,
`docs/episode-instrumentation-ei5-council-2026-09-01.md`, dispositioning leg A's V1 to V15 and R1 to
R9 and leg B's fifteen items. One correction it carries is mine and is worth reading before anyone
acts on the leg B report: **B-D1's mechanism is refuted.** `_resolve_instrument_label` strips the
exchange suffix whenever the field is present (`telegram/formatters.py:49-53`) and the signal header
goes through it at `:534`, so the trader's header reads `GCZ6` with or without step 6 and the
fallback that would have qualified it fires only when the field is missing. The *no action*
disposition stands, on better ground than it was given.

**NEXT: step 9 and the deploy, as ONE action. All three operator items are settled.** Everything that
had to be in the image or the schema is committed.

- **B-M3 is CLOSED.** The operator answered on 2026-09-01, against the rendered message rather than a
  description of it: relabel the field and drop the threshold pairing, keep the direction. Red at
  `ae6bab7f`, green at `0dc343d3`, mutation 7/7, ruled in **D494**. Per D298 the `Gate score` wording
  is mine and ratified, so the attribution does not move if it proves wrong.
- **B-DR3 is CONFIRMED, and by my own measurement rather than by the report.** `fan_out` is absent
  from the running image and present in the tree at `episode_emission.py:211`, so the deploy turns
  trader-visible emission delivery on for the first time. ⚠️ **The count is 42 and not 35**, measured
  against the Dockerfile-derived path set on the running image of `2026-08-27T22:24:48Z`; the
  council's figure was already stale when it was written. The operator's answer was *"I want to
  deploy"*.
- **A-V15 is NOT a deploy gate and is now row W9** in `tasks/post-deploy-measurements-2026-09-01.md`.
  ⚠️ **A correction of mine:** I reported all three items as image-resident and therefore unable to
  wait past this window. Image-resident is not the same as deploy-gated. The `coverage` spec is
  byte-identical in the running image and in the tree, so the deploy neither creates the scoping
  question nor cures it.

Step 9 is **prepared and unapplied**, written out exactly in the hand-off block inside step 9 below.
⚠️ **Measuring it corrected this plan twice: it is ONE value change plus THREE key additions, not
"four values" or "three template edits".** GC at 0.36 and NQ at 0.32 are already at target;
`decay_half_life_s` is absent from all three templates and is running on the 1800.0 dataclass
default, so it is an addition rather than an edit. The full suite is re-run after those edits and
before the deploy, since `tests/fixtures/golden_config_gc.json` pins `gc-default.yaml`.

**Relayed from leg B, out of its own scope and belonging to this session:** the other commits in the
35 include several touching the live signal and delivery path, and whether they have had equivalent
review is a question this council could not answer. ⚠️ **NOTHING IS PUSHED. Re-measured at 20:13Z: `origin/main` is `97d8142e`, local
`main` is 46 ahead and 0 behind** (43 at 18:17Z, 36 at 17:52Z; the figure moves with both sessions, so re-run
`git rev-list --left-right --count origin/main...main` rather than quoting it). The earlier field said "11 commits of MINE", which is a count
this working tree cannot produce - the peer session commits under the same author on the same
branch - so the honest figure is the branch distance, and it covers both sessions' work.

DONE:

| sha | what |
|---|---|
| - | scoping probes (`probe_scope_v1.py`, scratchpad): M1 normalisation, M2 per-verdict races. Read-only |
| `821489ca` | ledger 8.33, this plan's first revision, the parent-plan NEXT repoint |
| `a1789f76` | the review dispatch logged in `tasks/todo.md` |
| `d6e5c0ff` | the Fable-max review report landed tracked, with its `.gitignore` exception |
| `3f8436b1` | all 6 majors and 7 minors folded |
| `fe13e289` | the EI-1a result block and the STATUS repoint onto EI-2 |
| - | **EI-1a**: captures taken, machine-local under `docs/` (gitignored). Results below |
| `f85f4196` | **EI-2 red**: `tests/scripts/test_replay_ledger.py` committed failing, alone |
| `3c633067` | **EI-2 green**: `scripts/replay_ledger.py`, 19 tests, mutation 7/7 killed |
| - | **EI-1b**: join GREEN, 303/303 at 4 dp, 0 unmatched. Result block under EI-1 |
| `068c91fa` | the EI-1b verdict, ED-10, the BOM defect and the armed-gate premise correction |
| - | **EI-3**: four analyses run at 109 active hours. 3d settled, 3a/3b/3c held at the gate |
| `68907b8d` | the EI-3 result block and ledger 8.34 |
| - | **EI-4**: census run over all four streams. All null; `signals` flagged. Result block below |
| `b288e938` | the scope change: `tasks/post-deploy-measurements-2026-09-01.md` opened, 8 rows |
| `8daf94d9` | **EI-5a red**: 29 failing arms across the four episode test files, committed alone |
| `4cae1ba8` | **EI-5a green**: `observed` on the event, the candidate, both detectors, and 0042. Mutation 9/9 |
| `54f6092e` | **EI-5b red**: 13 arms in a new suite plus 4 in the runner's, and `tests/episodes/ddl_reader.py` |
| `c5b21979` | **EI-5b green**: `ledger_gate_decisions`, migration 0043, the runner's own guard. Mutation 12/12 |
| `1339e52f` | the EI-5 close in this progress log |
| `716546db` | **step 6 red**: 3 arms on the qualified instrument, one of them vacuous by design |
| `003c746f` | **step 6 green**: `qualified_instrument` at the `to_signal` boundary. Mutation 5/5 |
| `039d70b8` | **step 7 red**: 3 arms on `summarize_signal_events`, the last unscoped `signal_code` reader |
| `845f505a` | the step 6 close and the step 7 red logged here, with ED-14 |
| `dd7f04d5` | **step 7 red, second file set**: 2 arms on the replay scripts' joins, the same defect offline |
| `75a04787` | **step 7 green**: `instrument` and `product_scope` on both sides of the join. Mutation 5/5 |
| `adf4efaa` | **step 7 green, replay**: both laterals and `LIFECYCLE_EVENTS_SQL` scoped. Mutation 4/5 |
| `ce0abf4a` | the step 7 close and the step 8 council dispatch logged here |
| `8e134ed8` | the `.gitignore` exceptions for the three council report paths |
| `bfb70870` | step 9's `config/` ordering check, measured from inside the running container |
| `ef480d5c` | W7's `signal_code` question settled as a standing rule, not a conditional |
| `a1cd5163` | **D491**: the `signal_code` ruling, with its three rejected alternatives |
| `a18edb48` | both council leg reports landed tracked, 867 lines, before anything acted on them |
| `c51a8c55` | **B-M1 remainder red**: 10 arms on the two detectors that still wrote no `observed` |
| `e116cf0c` | **B-M1 remainder green**: the move at both horizons, the hold count at every exit. Mutation 7/7 |
| `07426789` | the B-M1 remainder close and the `7291 passed` gate logged here |
| `3cb47093` | **the merged council report**, all of both legs dispositioned, with B-D1's mechanism refuted |
| `8564cd18` | the F1 to F7 fix plan |
| `5d714bed` | **F2 red**: `tests/websocket/test_history_signal_events.py`, the domain had no test at all |
| `3f5103eb` | **F2 green**: `product_stamped=True` on the `signal_events` spec. Mutation 3/3 |
| `7ab145ff` | **F1 red**: the arm on `DECISION_JSON_SQL`, red on the missing constant |
| `f369bc8f` | **F1 green**: the lookup lifted and scoped, `instr` bound from the row. Mutation 1/1 |
| `ba232570` | the DB-mode binding seam: a recording stub for `create_engine`, 3 bindings pinned. Mutation 4/4 |
| `93bf5539` | the F1 and F2 close logged here, with the ruled-out note that this revision corrects |
| `821fd7d4` | **F3**: the two conviction columns separated at the cap. Mutation 2/2, one of them serious |
| `1c3de6f1` | **F5 red**: 2 arms on a rejected run's observed pair, one hand-built and one on real tape |
| `da6cc367` | **F5 green**: the REJECTED branch records the pair; the runner forwards it. Mutation 3/4 |
| `2c362072` | the 4th F5 mutant pinned: the runner's rejected-row binding, which no test could see |
| `9541896f` | **V5 red**: the shadow sweep's de-dup, which the F1 pass ruled out wrongly |
| `cd8b4231` | **V5 green**: the de-dup keyed on `(product, code)`. Mutation 3/4, the 4th needed a text arm |
| `07d08383` | the F1 ruling corrected in place, and F3, F5 and V5 logged here |
| `5af8c522` | **V6**: 3 arms on the two `observed` copies in `base.py`, neither reachable before. Mutation 3/3 |
| `628b5005` | **F4 red**: 4 arms on the burst sizes behind a loading campaign, one on tape and three built |
| `f0d0ddd2` | **F4 green**: both bursts recorded, the absence kept on an expiry. Mutation 4/4, 2 new arms |
| `0690b3e0` | **F6**: the post-deploy config read-back as work-order row W0, min and max per product |
| `7f71514e` | **F7 and A-V14**: the six-step deploy window written into step 9, with the 0.75s measurement |
| `353511c4` | **V9**: the gate row is queued before the arm, and a failed arm keeps it. Mutation 2/2 |
| `6f631831` | **V10**: no gate column goes unfilled. The honest mutant needed the model AND 0043 |
| `4f64d02d` | **D492**: A-V11 and A-V12 refuted by control, A-V13 declined, A-V15 to the operator |
| `7882a87a` | **V7**: the emission label stays bare while `to_signal` qualifies. Mutation 2/2 |
| `a8d3ee1d` | **V8**: `reverses()` reads the downgrade body; one arm per migration. Mutation 2/2 |
| `7456dbbd` | step 9 prepared and unapplied, held with the deploy, with the measured correction table |
| `4a91e25a` | **D493**, the B-M1 remainder call with its three alternatives, and W1 widened to five |
| `e5179197` | D493 and the closing `7301 passed` gate logged here |
| `ae6bab7f` | **B-M3 red**: 5 arms on what the emission message claims, 2 of them controls that pass |
| `0dc343d3` | **B-M3 green**: `Gate score`, and the threshold pairing deleted. Mutation 7/7 |

NEXT: **the finish-and-deploy pass, in this order, each step committed path-scoped as it lands.**

1. ~~**EI-5a red**~~ - done at `8daf94d9`. Red for three stated causes: no `observed` column in any
   migration, no `observed` kwarg on `open_candidate`, no `consecutive_closes` kwarg on
   `on_acceptance`. The other 26 are those two `TypeError`s cascading through shared helpers.
2. ~~**EI-5a green**~~ - done at `4cae1ba8`. **Mutation 9/9 killed.** `observed` is optional where
   `priors` is required (ED-13), and the candidate copies it rather than aliasing a shared default.
   Not on the WebSocket wire: `serializers.py` excludes `priors` as a parameter dump the tape has
   nowhere to put, and `observed` follows the same rule.
3. ~~**EI-5b red**~~ - done at `54f6092e`. 13 arms in a new suite plus 4 in the runner's. The DDL
   parsing moved to `tests/episodes/ddl_reader.py` rather than being copied, because a second copy
   is a second thing to drift and a weakened gate is invisible while green.
4. ~~**EI-5b green**~~ - done at `c5b21979`. **Mutation 12/12 killed, 2 only after new arms.** Both
   survivors were the same shape, a value read from the wrong neighbour on the same config object:
   the row labelled with the runner's instrument instead of the ledger's, and `decay_half_life_s`
   filled from `freshness_window_s`. Invisible while the shipped pair happens to agree, and both
   destroy a re-fit. `tests/test_core_postgres_migration.py` needed the new table on its
   `PREEXISTING_MIGRATION_TABLES` list, which is the gate working: it fires on a new TABLE and did
   not fire for EI-5a's new column.
5. ~~**Migration 0042** - both objects in one revision~~ - **split, ED-12.** 0042 lands with EI-5a
   because EI-5a's own arm fails until the column ships. `ledger_gate_decisions` becomes 0043 and
   lands with EI-5b. Both are additive and safe to apply early; two revisions give the batch two
   independent downgrade paths instead of one. Both landed.
6. ~~**The bare-instrument normalisation**~~ - red at `716546db`, green at `003c746f`. **Mutation
   5/5 killed**, including the mutant the red commit named in advance: a normaliser that appends
   without splitting first, which is what turns the third arm from vacuous into load-bearing.
   **The blast radius I predicted was wrong, and structurally rather than by luck.** I expected
   around 25 service arms to break and none did, because `product_scope` builds a LIKE prefix, so a
   bare query matches a qualified row and every arm scopes on the root or the bare contract. The
   asymmetry survives in one direction only, which is the one EI-4 measured.
7. ~~**`signal_code`**~~ - **the framing is refuted; see ED-14.** The blast radius was measured
   first, as the step required, and the measurement moved the work rather than sizing it. Red at
   `039d70b8`. The real defect is `summarize_signal_events`, the one reader keyed on `signal_code`
   with no product scope, feeding `/signal_stats`. Measured on production: 304 events over four
   contracts reachable by an unscoped window, and 70 first-target events fanning out to 116 join
   rows of which 46 pair across products. Green at `75a04787`, **mutation 5/5** after M5 forced the
   explicit-instrument arm to assert on the join as well as the counts.
   **Two more instances of the same defect were found while measuring this one, so they belong to
   this task rather than to a report line.** Both are offline replay scripts joining on
   `signal_code` alone: `replay_emission_decision.py` (two laterals, 9 of 139 outcome rows and 6 of
   310 attempt rows taking their value from another product) and `replay_signal_construction.py`
   (the F2 terminal-evidence query, where a sibling's INVALIDATION reads as this observer
   terminalising). Red at `dd7f04d5`, green at `adf4efaa`, **mutation 4/5**. The survivor is
   recorded rather than papered over: dropping the `instr` binding at the call site is caught by
   nothing here, because no test executes the SQL, but SQLAlchemy refuses a missing bind parameter,
   so that residual failure is a crash rather than a wrong number. The arms pin the silent half.
8. **Council review** (`opus-reviewer`, two legs, concurrent) over the whole EI-5 range. Report to
   `docs/episode-instrumentation-ei5-council-2026-09-01.md` plus its `!docs/` exception, written
   before the next action.
9. **The four config values, LAST and alone**, then the hand-off.
   ✅ **The `config/` ordering check is DONE and it passes, measured from inside the running
   container rather than reasoned from the repo** (2026-09-01T16:00Z, while the council ran). This
   is the check AGENTS.md requires before any edit under a live bind mount, and the hazard it exists
   to catch is `templates.py`'s own docstring: `load_template` rejects an unknown key, so a YAML
   naming something the DEPLOYED image cannot parse crash-loops every process started afterwards,
   with a watchdog restarting them.
   - `dataclasses.fields(EpisodesTemplate)` inside `booksmart-booksmart-1` returns
     `decay_half_life_s` among its fourteen names, so the key is parseable by the image that is
     running now. It entered the code at `eb5f7b2b` on 2026-08-25T19:35Z and the image was built
     `2026-08-27T22:24:48Z`, two days later, which agrees with the measurement.
   - `LedgerConfig(decay_half_life_s=3600.0, conviction_threshold=x)` constructs without raising
     for all three of x = 0.40, 0.36, 0.32, against `freshness_window_s` 900.0 and `epsilon` 0.005.
     That exercises both constructor invariants, and the half-life one moves the RIGHT way:
     `survival_s = half_life * log2(smallest / epsilon)` must stay above `freshness_window_s`, so
     doubling the half-life doubles the margin rather than eating it.
   - What this does NOT settle is the behavioural half. ES at 0.40 sits below the 0.445/0.448 both
     S&P sides reach once the outlier session is out, so it is expected to start emitting where the
     shipped image emitted nothing. That is the intended effect, not a side effect, and it is why
     this step is last and alone.

   **The deploy window, and why it is a procedure rather than four commands.** The edit and the
   deploy are one action here and have to be run as one. `config/` is a live bind mount, so the
   three values are on disk inside all three containers the instant the last `Edit` returns, and
   they are read once per process and cached. So the window between the edit and the deploy is a
   window in which any process that restarts comes up on the NEW thresholds and the OLD image, and
   a restart is not hypothetical: `scripts/docker_autoheal.ps1` runs off a Windows Scheduled Task
   every five minutes, and a watchdog container restarts processes of its own accord.

   The ordering check above says that state does not crash, which is the expensive failure and it
   is ruled out. What is left is the cheap failure that is invisible afterwards: a product that
   restarted mid-window starts writing gate decisions at the new threshold BEFORE the deploy stamp,
   which puts the boundary inside the sample rather than at it, and every row in
   `tasks/post-deploy-measurements-2026-09-01.md` is cut on that stamp. The contamination is the
   same shape as the contract roll and the `sample_count` boundary already on record, and like both
   of those it is unrecoverable once pooled, because nothing in the row says which image wrote it.

   So, in order, and with nothing else run in between:

   1. `Disable-ScheduledTask -TaskName BookSmartDockerAutoHeal`, and re-enable it in a `finally`.
      This is the same rule the autoheal trap in AGENTS.md states for editing the script itself; it
      applies here because the task RESTARTS things, not because it is being edited.
   2. Record the before state for every container, which is the instrument that proves the window
      stayed shut:
      `docker inspect $(docker ps -q) --format '{{.Name}}|{{.RestartCount}}|{{.State.StartedAt}}'`
   3. The three template edits, and nothing else in the same pass.
   4. `.\scripts\deploy.ps1` immediately. ⚠️ **A refusal here is retryable and says nothing about
      the command**: the ruling of 2026-08-16 unblocked it, the safety classifier is a separate
      gate, and the same byte-identical call has been refused and then permitted with nothing
      changed. Retry, count the attempts, and report the count.
      ⚠️ **It is `deploy.ps1` and NOT `docker compose up -d`, and this batch is the case where
      that distinction has teeth** (council leg A, A-V14). The batch carries two migrations, 0042's
      `observed` column on `pattern_episodes` and 0043's `ledger_gate_decisions` table, and both are
      written by code the new image runs. `deploy.ps1` builds, then migrates FROM the freshly built
      image, then recreates, in that order (`:477-559`); `up -d` recreates onto the new image
      against the old schema and nothing tells you it did. The failure is measured rather than
      argued: a write to a table that is not there exhausts `_FLUSH_MAX_RETRIES` at
      `_FLUSH_RETRY_DELAYS_S` of `(0.05, 0.2, 0.5)`, so it costs **0.75s of every flush** before
      raising, and the raise reaches `on_loss`, which force-closes the coverage interval and fires
      `recorder.ingest_loss_rows` as a CRITICAL at `delta_gt 0` with no sustain. The gate-decision
      rows are the cheap half of that. The `observed` writes are on `pattern_episodes`, which is the
      durable artifact this whole sprint exists to fill.
   5. Record the same `RestartCount` and `StartedAt` line again. **A `RestartCount` that moved on
      any product between steps 2 and 5 means the window was not shut**, and that product's
      pre-deploy rows have to be cut at ITS restart rather than at the deploy stamp. Say so in the
      work order rather than carrying it in a head.
   6. Fill the `DEPLOY STAMP` line in `tasks/post-deploy-measurements-2026-09-01.md` from
      `booksmart-booksmart-1`'s `StartedAt`, then run W0 before anything else. W0 is what turns
      "the files were edited" into "the gate read them", and they are different claims.

   ---

   ⚠️ **THE OPERATOR HOLD IN THIS BLOCK IS DISCHARGED, 2026-09-01. Both items are answered and the
   sentence saying otherwise is corrected in place rather than deleted, because a resume reading a
   stale STOP is worse than a resume reading none.** B-M3 was put to the operator and answered
   ("fix the conviction line, keep direction"), and it shipped: red `ae6bab7f`, green `0dc343d3`,
   seven mutants and seven killed, with the wording ruled as **D494**. B-DR3 was settled by
   measurement rather than by a decision - Telegram delivery was already wired, so the deploy adds
   the board leg and not the trader-visible half. **What survives unchanged is the ORDERING rule
   below, which was never about the operator.**

   ⛔ **STEP 9 IS PREPARED AND UNAPPLIED, AND IT IS STILL HELD ON PURPOSE - now on the ordering
   alone.** The edits below are not made. **The edits are held WITH the deploy rather than made
   ahead of it,
   because F7 is the reason this step exists**: `config/` is a live bind mount, so editing now and
   then waiting opens exactly the window F7 closes, and any restart inside it arms ES at 0.40 on the
   SHIPPED image. The autoheal task runs every five minutes. So the two are one action or neither.

   ⚠️ **MEASURED 2026-09-01T18:08Z, and it CORRECTS this plan's own framing twice over. This step is
   not "three template edits" and it is not "four values to set": ONE value changes and three keys
   are added.** Read against the files rather than against section 9's list:

   | file | key | now | target | change |
   |---|---|---|---|---|
   | `config/templates/gc-default.yaml:152` | `conviction_threshold` | **0.36** | 0.36 | **none, already at target** |
   | `config/templates/nq-draft.yaml:194` | `conviction_threshold` | **0.32** | 0.32 | **none, already at target** |
   | `config/templates/es-draft.yaml:186` | `conviction_threshold` | 0.88 | **0.40** | the one value that moves |
   | all three, in the `episodes:` block | `decay_half_life_s` | **absent** | 3600.0 | three additions |

   Two consequences, and the second is the one that would have cost something. GC and NQ were set to
   their targets when D464 landed, so anyone working the section 9 list as four pending edits would
   have "changed" two values to what they already were and reported a four-value change that was
   really one. And `decay_half_life_s` is ABSENT from every template rather than set to the old
   value, so it is running on `ledger.py:60`'s dataclass default of **1800.0** and the change is an
   addition, not an edit. A `sed` written for an existing key would have matched nothing and exited
   0, which is the failure mode the AGENTS.md `sed -i` warning names.

   **The exact edits, so the decision is one word rather than a new pass.** Each is an addition of
   one line directly below the existing `conviction_threshold`, plus the one value change on ES:

   - `gc-default.yaml`, after `:152`: `  decay_half_life_s: 3600.0        # was the 1800.0 default`
   - `es-draft.yaml`, `:186`: `0.88` becomes `0.40`, then after it
     `  decay_half_life_s: 3600.0      # was the 1800.0 default`
   - `nq-draft.yaml`, after `:194`: `  decay_half_life_s: 3600.0      # was the 1800.0 default`

   🔑 **Cheapest route, and it is verified rather than assumed: `git cherry-pick 273ceda3`.** That
   commit is the first window's application of exactly these three edits, reverted at `13f73e7e`
   only to keep the live `config/` mount matching the shipped image while the tree was blocked.
   `git show --stat` confirms it is 4 insertions and 1 deletion across the three templates and
   nothing else, so it reapplies cleanly onto the revert. Reach for three `Edit` calls only if the
   pick conflicts.

   🔑 **And the in-window gate is DERIVED rather than transcribed, per the Dockerfile-list lesson.**
   It reproduces the recorded 24 files exactly, measured 2026-09-01T20:57Z:

   ```powershell
   $f = git grep -l -E "gc-default|es-draft|nq-draft|config/templates|load_template|resolve_template" -- tests | Sort-Object -Unique
   $env:PYTHONPATH="src"; python -m pytest $f -q
   ```

   The full suite still has to run before the deploy, since `golden_config_gc.json` pins
   `gc-default.yaml`; this subset is the fast in-window check that the edits parse and bind, not a
   substitute for it.

   **What is already verified, so none of it needs redoing at the window** (all at `bfb70870`,
   measured from inside `booksmart-booksmart-1` rather than reasoned from the repo):
   `dataclasses.fields(EpisodesTemplate)` carries `decay_half_life_s`, so the DEPLOYED image parses
   the new key and the crash-loop hazard is ruled out; and `LedgerConfig` constructs at all three
   thresholds against `freshness_window_s` 900.0, with the half-life invariant moving the right way,
   since `survival_s = half_life * log2(smallest / epsilon)` must exceed the freshness window and
   doubling the half-life doubles the margin. `tests/fixtures/golden_config_gc.json` pins
   `gc-default.yaml`, so the full suite must be re-run after the edits and before the deploy.

   **The behavioural half is NOT verified and is the point of the step.** ES at 0.40 sits below the
   0.445/0.448 both S&P sides reach once the outlier session is out, so ES is expected to start
   emitting where the shipped image emitted nothing. That is the intended effect.

The review is the two-model council rather than the per-phase reviewer because this is the live
emission path. **Carry two facts into it:** six emissions were delivered on 2026-08-28, so the armed
record is not empty (and is pre-deploy, so it says nothing about what follows); and
`tests/test_historical_levels.py:217` (`test_flags_short_history_month`) has a wall-clock dependency
now masking itself as green. Do not re-take the EI-1a captures: a later `docker logs` has lost the pre-restart
segment. Read the captures with `encoding="utf-8-sig"` (see the EI-1b result).

DECIDED: ED-1 to ED-9 below, plus the scope split in section 1 and the EI-1a/EI-1b split, plus
**ED-10** (EI-1b bounds the replay at each container's `StartedAt` instead of applying a decay
horizon; recorded in the EI-1b result block). A resume applies these rather than re-arguing
them. Three more taken during EI-5:

- **ED-11: the gate-decision write gets its OWN `try`/`except`**, not the one already wrapping
  `_flush_ledger`. A raise inside that handler would be logged as `episodes.ledger_failed`, which
  is the wrong label and breaks ED-5, and it would skip `self._arm(...)`, which is a live emission
  regression caused by a diagnostic write. Mirrors `_record`'s existing `episodes.record_failed`
  guard.
- **ED-12: 0042 carries the column and 0043 carries the table**, rather than one revision holding
  both. EI-5a cannot go green without the column, so folding it into a later revision would leave
  a red arm standing across two commits. Both are additive and apply early; the split also gives
  the deploy batch two independent downgrade paths.
- **ED-13: `observed` is OPTIONAL on `open_candidate` where `priors` is required.** A gate always
  has parameters, so a candidate with no prior is meaningless; the tape has not always spoken at
  open, and BREAK_ACCEPT's measurement genuinely arrives at a later hook. Its own EXPIRED arm
  asserts `observed == {}`, so empty is a real state rather than a hole. The candidate copies the
  argument, because a detector replaces the dict later and a literal default would be shared
  across every candidate in the process.
- **ED-14: `signal_code` gets NO uniqueness constraint. The step 7 framing is refuted and the work
  moved.** The absent product component is a recorded decision, not a defect:
  `count_signals_for_session` makes the sequence per-product on purpose, because each product has
  its own Telegram group, WS endpoint and bot, and the scope predicate is the mechanism that makes
  the collision safe. Nine readers already carry it and say so in their own docstrings. A unique
  constraint cannot coexist with a per-product sequence, so the plan's "the DB uniqueness half is
  mine either way and the rendered format is text a human reads" is wrong twice over: the halves
  are not separable, and no wording changes at all. `summarize_signal_events` was the one reader
  that had been missed. Design principles bind here, since a recorded decision deliberately put
  the collision there, so changing it would mean changing the decision first - and the measurement
  said not to.

OPEN:

- Whether `invalidated_fraction`, if it falls, lands as a template field or a `LedgerConfig`
  default (EI-3a's rule fires first). Wherever it lands, the constructor bounds it: values
  outside (0, 1] are refused (`ledger.py:119-126`), and the D457 coupling floor refuses
  anything below about 0.141 at the shipped 1800s half-life, about 0.119 at 3600s
  (`ledger.py:159-173`). See EI-3a.
- **The bare instrument label on stored episode emissions** (`GCZ6` where every other signal row
  carries `GCZ6:COMEX`). Found in EI-1b, deliberately not fixed there, an EI-4 input. It is on
  the live emission path, so the fix carries the council reviewer, not the per-phase one.
  🔑 **Diagnosed 2026-09-01 and it is not a corruption: `public.pattern_episodes.instrument` is
  bare for all three products** (`ESU6`, `GCZ6`, `NQU6`), so the episode subsystem is internally
  consistent and the emission path faithfully passes its convention into a table that uses the
  other one. The fix therefore belongs at the emission boundary, normalising to the canonical
  suffixed form on write, rather than upstream in the episode rows: rewriting those would move
  every row this sprint's replay and ledger entries 8.31 to 8.35 are computed from.
  ✅ **And the related thing that looks like a defect and is NOT one: those rows carry no
  `entry_price`, `stop_loss` or `targets`.** That is deliberate. `eedcd42c` (D460) states an
  emission payload carries no status on purpose, which is why it also had to stop the lab
  reporting emissions as permanently ACTIVE. Do not "fix" the missing geometry.
- **For the operator, at the EI-5 report:** six episode emissions were delivered on 2026-08-28,
  so the armed record is not empty.
  `docs/emission-threshold-recommendation-2026-09-01.md:177-191` reads as though nothing has
  ever delivered. That document is the operator's; flagged, not edited.
  ⚠️ **Qualified by the operator ruling of 2026-09-01: that record is PRE-DEPLOY and is a poor
  guide to emissions going forward**, because the undeployed batch changes the micro and macro
  pipelines materially. The correction reaches further than this item; see the STATUS note and
  `tasks/operator-rulings.md`.
- **Our own published signals reach a target before their stop 44.6% of the time**, 70 of 157
  resolved signal-instrument pairs since 2026-07-08, measured on the product's own ladder via
  `booksmart_data.signal_events`. The three products agree to within 3.5 points. T1 is 1R against
  a 1R stop, so the first leg is below break-even; the expectancy across the 2R and 3R rungs
  depends on an exit policy that is not recorded. Ledger 8.35E. **This supersedes the T3-proxy
  flag** at 0.352, which was measured because I wrongly believed no per-signal outcome data
  existed. Not an EI-5 item and not a ledger input, since feeding our own output back closes a
  loop. Pre-deploy like everything else here.
- ⚠️ **`signal_code` is not unique and collides across products: 37 codes over 83 of 407 rows.**
  The code carries a date, a killzone and a sequence and **no product component**, and each
  product process numbers independently, so `260826ASIA1` is three different signals. The six
  episode emissions are three codes; GC used each one and so did NQ. A lookup by code alone mixes
  products. **Not fixed here**: the code is rendered to the trader in Telegram, so its format is
  text a human reads and the fix comes back to the operator. Recommendation in the answer turn of
  2026-09-01.
- **Two smaller defects in the same record**, both measured: 13 signals log a `TARGET_HIT` after
  their `STOP_HIT`, and `target_index` reaches 4 against a three-rung ladder. Both inflate a naive
  target count from 44.6% to 59.9%.
- **`uoa_alerts` is the one unread stream worth re-reading at the 300-hour gate**, for its shape
  rather than its score: it already carries both a `directional_bias` and a `conviction_weight`,
  and its above-median bucket leans the right way at 0.589 on 141 rows (run p=0.143).
- ~~Whether the episode seeder rebuilds ledger state from the DB or from tape replay.~~
  ANSWERED by the review (M1) and re-verified: neither. `_record` is gated whole under
  `SEEDING_ACTIVE` (`runner.py:637-638`) and nothing rehydrates the ledger, so it starts empty
  at every process start. The consequence is EI-1b's restart-exclusion rule.

## 1. What this plan owns, and what it does not

Owned, in execution order:

1. **EI-1** - validate the replay against the live gate log. Split by review M2: the capture
   (EI-1a) is the perishable half and runs first; the join (EI-1b) follows EI-2.
2. **EI-2** - promote the replay to a tracked instrument. Named by the parent plan's close as
   the first item this plan should carry.
3. **EI-3** - the calibration questions ledger 8.33 opened. Folded in by the operator's
   instruction of 2026-09-01 that items 1 and 2 of the reply "deserve more attention" and fold
   into the instrumentation plan.
4. **EI-4** - the unread-streams census. The parent plan's headroom argument: the ledger reads
   1 of 5 stored event streams and not the largest.
5. **EI-5** - migration 0042 and the two write paths: `observed` on `pattern_episodes` (DE-2's
   penetration primitives, DE-7's acceptance margin - the original P8 item 2 scope) and the
   gate-decision table. The `xhigh` checkpoint sits on this item alone.

6. **EI-5c** - the bare-instrument normalisation at the emission boundary, and the `signal_code`
   collision. Pulled in by the ruling of 2026-09-01: both are live-path defects that would
   otherwise need a second deploy window.
7. **The four config recommendation items** (half-life 1800 to 3600, ES 0.88 to 0.40, the two
   holds). ⚠️ **Moved here from NOT owned on 2026-09-01.** The ruling that values are set today and
   tuned by a later session releases them, and per D298 they are my calls that the operator ratified
   the procedure for. They commit LAST, alone, because `config/` activates at the next process
   start and ES at 0.40 sits below the 0.448 the shipped image was measured reaching.

NOT owned:
- Detector re-tuning. 8.33 finding C localises the Nasdaq inversion to CONFIRMED verdicts,
  which makes it a detector question. It gets its own evidence file and its own high-effort
  session once EI-5's `observed` column has accumulated tape; folding it here would put
  detector logic changes under an instrumentation heading.
- The emission threshold itself, and any change to what a human-facing emission says.

## 2. The finding that reshaped the scope

**The code is not missing its instrument.** `runner.py:742-765` already logs the whole gate
decision per side per cycle: `conviction`, `raw_conviction`, `threshold`, `conviction_met`,
`emit`, `enabled`, `reason`, `fresh_type`, and the exchange stamp `at` it was computed at.
"Add gate logging" would duplicate shipped code. The real gaps are three, and none of them is
a logging gap:

- **G1 - the record is not durable.** The decision line goes to structlog on container stdout,
  which `docker logs` rotates. The AGENTS.md logs trap applies in full: past the current file's
  length the capture silently returns only the rotated file. Every gate decision older than the
  rotation window is gone, on an armed emission path whose audit trail that line is. A fired
  emission does persist its conviction (`signals/episode_emission.py:97-98`); the 1,400-plus
  evaluations that decided "no" persist nowhere, and those are what calibration needs.
- **G2 - the research instrument is unvalidated.** Every number in ledgers 8.31 to 8.33 comes
  from a scratchpad replay that reconstructs the ledger's arithmetic from stored
  `pattern_episodes` rows. Nobody has ever compared one replayed conviction against the value
  the live runner computed at the same instant. If the reconstruction drops or reorders
  anything - a cycle boundary, a seeding-window subtlety - every measured distribution is wrong
  in an unknown direction, and nothing can currently find that out.
- **G3 - the stored row records that a gate was met, not by how much.** DE-7's structural
  blocker, stated at parent plan lines 5333-5347: a BREAK_ACCEPT row's `priors` carries
  `acceptance_min_closes: 2, acceptance_min_volume: 150` and its `transitions` the stamps, so
  every row satisfies the gate by construction and nothing separates a marginal acceptance from
  a decisive one. This is the same defect class `flow_absorption.py`'s own docstring names.

The order below is G2 first (perishable evidence), then the instrument, then the analyses it
enables, then the schema work. The risky item is last, and everything before it is read-only
and reversible.

## 3. Work items

### EI-1 - validate the replay against the live gate log (split by review M2)

The draft ordered this whole item before EI-2, which is unsatisfiable: the join needs a replay,
and the only replay is scratchpad code that dies with the planning session. Only the CAPTURE is
perishable, so it splits.

**EI-1a - capture, first, before anything else.** Per the AGENTS.md rule:
`cmd /c "docker logs <c> > file 2>&1"` at `--tail 200` first, newest stamp confirmed near now,
then widen; all three product containers. Save to `docs/ei1-gate-log-<product>.jsonl`
(gitignored, machine-local, survives the session). Record the capture paths and line counts in
this STATUS block. Rotation is eating this evidence now; nothing precedes it.

**EI-1a RESULT, 2026-09-01T11:00Z. Closed.** Widened 200 to 2,000 to 10,000 to 50,000 with the
newest stamp checked at each step; it stayed current throughout, and at 50,000 the capture
returned 23,664 lines rather than 50,000 with its FIRST stamp at the container creation time.
Both halves together say the whole log is present and no rotated file was substituted, so the
AGENTS.md `docker logs` trap did not bite and **nothing was lost**.

| product | container | raw capture | raw lines | filtered capture | gate lines | `emit=true` |
|---|---|---|---|---|---|---|
| GC | `booksmart-booksmart-1` | `docs/ei1-raw-gc.jsonl` | 23,671 | `docs/ei1-gate-log-gc.jsonl` | 209 | 8 |
| ES | `booksmart-booksmart-es-1` | `docs/ei1-raw-es.jsonl` | 34,889 | `docs/ei1-gate-log-es.jsonl` | 387 | 0 |
| NQ | `booksmart-booksmart-nq-1` | `docs/ei1-raw-nq.jsonl` | 37,024 | `docs/ei1-gate-log-nq.jsonl` | 152 | 3 |

All three raw captures span `2026-08-27T22:25:19Z` to now, which is the container creation
minute. **748 gate decisions total**, ES's zero emissions being what a 0.88 threshold predicts.

**Process starts, for EI-1b's exclusion rule** (`docker inspect`, taken at capture time because
the value moves on any restart): GC `2026-08-31T07:20:54.847Z` (`RestartCount` 1), NQ
`2026-08-31T07:20:55.282Z` (1), ES `2026-08-31T08:36:40.173Z` (0, so a stop-start rather than a
policy restart). GC's and NQ's coincide with the D465 arming stamp. Applying one 7,780s horizon
leaves **301 joinable evaluations** (GC 84, ES 170, NQ 47), against the fifty-plus bar.

**A second joinable segment exists**, and EI-1b may draw on it if 301 proves thin: the capture
reaches back through the previous process, which ran from the `2026-08-27T22:25:02Z` container
creation to the restart above and holds 445 further gate lines before its own horizon
exclusion.

Two things the capture settled in passing. Review m4 holds and is now measured rather than
assumed: each file carries exactly one `instrument` (`GCZ6`, `ESU6`, `NQU6`), so no
container-to-product mapping is needed. And the `enabled` flag dates the arming per product -
GC reads `true` across the whole capture, while ES and NQ read `false` for their first 37 and
30 lines and `true` after their own process start. ES's arming therefore took effect an hour
after D465 wrote it, at ES's later start, which is the `config/` cached-until-restart mechanism
behaving exactly as AGENTS.md describes.

**EI-1b - the join, after EI-2 exists.** Parse the captured JSON lines, filter
`episodes.emission_check`, join to a run of `scripts/replay_ledger.py` over the same window on
(instrument, side, `at`). The line's own `instrument` field identifies the product, so no
container-to-product mapping is needed (review m4). Parse both sides to UTC before comparing;
where one stamp carries several lines across cycles, keep the last per key (review m3). Compare
`conviction` at the 4 decimal places the log rounds to. Fifty-plus joined evaluations is a
meaningful verdict; take whatever rotation left. **EI-2 is not done until this verdict is
green.**

**The known divergence mechanism, stated in advance** (review M1, re-verified at the line).
Nothing rebuilds the ledger at a process start: `_record` is gated whole under
`SEEDING_ACTIVE` (`runner.py:637-638`, whose docstring records the store-only split as a fixed
bug), and the ledger is constructed bare. So the live ledger starts EMPTY at every restart,
while a continuous replay carries history - the replay OVER-counts until the pre-restart
contributions it holds have decayed away. The join therefore excludes evaluations within one
decay horizon of a process start: `half_life * log2(max_weight / epsilon)`, about 7,780s
(2.2h) at the shipped 1800s half-life, doubling if section 9's 3600s lands. Process starts
come from `docker inspect --format '{{.State.StartedAt}}'` for the current containers and from
boot markers inside the captured logs for earlier ones. Note for the operator's section 9
decision: this amnesia also means the LIVE gate under-counts for the same window after every
restart, and a longer half-life lengthens it.

**Prediction, stated before running** (diagnose, measurement branch): on the restart-filtered
set, every joined evaluation agrees to 4 decimal places, because replay and runner execute the
same arithmetic over the same rows. Anything else refutes the replay as an instrument and
stops EI-3 until the divergence is explained - and it retroactively weakens ledgers 8.31 to
8.33, which is worth a ledger entry in its own right.

**Deliverable.** The verdict (counts joined, restart-excluded count, counts agreeing, max
divergence) written into this file's STATUS and, if it disagrees, a ledger entry.

**EI-1b RESULT, 2026-09-01T13:28Z. GREEN. The prediction held exactly.** Harness:
`ei1b_join.py` (scratchpad), which imports `scripts/replay_ledger.py` by path and drives it
against the captures. It states the prediction in its own docstring, above the code, so the
number could not be fitted to a belief after the fact.

| measure | result |
|---|---|
| joined evaluations | **303** |
| log keys absent from the replay | **0** |
| `conviction` agreeing at 4 dp | **303/303**, max delta 0.000000 |
| `raw_conviction` agreeing at 4 dp | **303/303**, max delta 0.000000 |
| `conviction_met` agreeing | **303/303** |
| `fresh_type` agreeing | **303/303** |
| replay anchors over the same window | 308, so 5 extra |

The 5 extra anchors are the predicted cycle-boundary superset: the runner evaluates a side once
per processing cycle at the latest `resolved_at` it saw, the replay evaluates at every distinct
`resolved_at`. Every live key is present in the replay, which is the direction that matters.
**The replay is validated as an instrument, so ledgers 8.31 to 8.33 stand and EI-3 is
unblocked.**

**The exclusion horizon was not needed, and the join is stronger without it. ED-10.** The plan
above filters evaluations within one 7,780s decay horizon of a process start, because a
continuous replay carries history the restarted ledger has lost. Bounding the replay's
`load_events(since=...)` at each container's own `StartedAt` removes the mismatch at its
source instead: `_record` returns under `SEEDING_ACTIVE` *before* `_ledger_cycle()` and
`_feed_ledger` (`runner.py:637-638`, verified at the line), so a fresh process's ledger is
genuinely empty at `StartedAt`, and a replay bounded there starts empty at the same instant.
The cold starts coincide rather than being discarded. That keeps **303** joined evaluations
where the horizon rule would have left 301, and it removes a tuned constant from the verdict.
Starts used: GC `2026-08-31T07:20:54.847Z`, ES `08:36:40.173Z`, NQ `07:20:55.282Z`.

**Why the threshold does not contaminate the join.** `emission_check` spends a confirmation and
the spend is gated on `conviction_met`, so it depends on the threshold; but `_raw_score` never
reads `_spent`, so `conviction` and `raw_conviction` are independent of both the threshold and
the breaker. Only `is_new` and `emit` can diverge from the replay's extra anchors, and neither
is compared. The per-product live thresholds were read off the log lines themselves rather than
assumed (GC 0.36, ES 0.88, NQ 0.32) and fed back into the replay's config, which is why
`conviction_met` also joins cleanly.

**Capture defect found and worked around: a UTF-8 BOM.** The PowerShell redirect that took the
captures wrote a BOM at the head of each file, so the first record of each was silently lost to
`json.JSONDecodeError` - exactly one per file, which is what made it visible. The records behind
it are intact. Read the captures with `encoding="utf-8-sig"`, never plain `utf-8`, which drops
them and reports no error. EI-1a's **748** stands (GC 209, ES 387, NQ 152); a plain-`utf-8` read
undercounts to 745. The joined verdict is 303 either way, because all three recovered records
fall before their product's process start, but the discrepancy is what surfaced the defect and a
capture read the wrong way would silently lose its first record every time.

**Incidental finding, and it corrects a premise rather than reporting a defect: the gate is
ARMED and has already DELIVERED.** The `enabled` field is `true` on essentially every captured
line, and `config/templates/{gc-default,es-draft,nq-draft}.yaml` all carry
`emission_enabled: true` with an `ARMED (D465)` comment. This is the intended state - D465 armed
it, and the operator's standing ruling is that these sprints make things live rather than shadow
or dark. It is recorded here because the implementing session had been carrying the opposite
premise, read off the `LedgerConfig` dataclass default (`ledger.py:91`, `emission_enabled: bool
= False`) rather than off the template that overrides it. **A dataclass default is not the live
value**; resolve it from the template or the running process.

Eleven decisions actually armed, all on 2026-08-28 (GC 8, NQ 3), and **six reached
`booksmart_data.signals`** as ids 381 and 383-387, `signal_code` `EP280826NY1..3`, all LOW
confidence, triggers `LOADING_AGGRESSIVE`, `BREAK_ACCEPT` and `FLOW_ABSORPTION`. Eleven becomes
six through `max_emissions_per_session = 3`: GC's 8 arms allocated 3 codes and NQ's 3 allocated
3, which is the budget doing exactly what it is for. So the live record is not empty.
`docs/emission-threshold-recommendation-2026-09-01.md:177-191` is literally correct that nothing
has delivered since the 08-31 arming, but a reader takes from it that nothing has ever
delivered, and six emissions on 08-28 is a real if small sample. That document is the operator's
to change, so this is flagged rather than edited.

**One genuine defect falls out of it, and it is carried to EI-4 rather than fixed here.** Those
six rows carry a BARE instrument - `GCZ6`, `NQU6` - where every other row in the table carries
`GCZ6:COMEX`, `NQU6:CME`, `ESU6:CME`. The episode path labels the row with the LEDGER's
instrument, which is the bare code by design for the log lines (`runner.py:722-724` gives the
reason: a line naming a retired contract is how a failed rebind becomes visible). On a stored
signal it means any group or join on `instrument` splits episode emissions into their own
bucket, silently, and a consumer filtering `GCZ6:COMEX` misses them entirely. **It is not fixed
in EI-1b on purpose**: EI-4 is the census of this exact table, the fix is on the live emission
path, and changing a stored label before the consumer set is measured is the premise error the
census exists to prevent. Recorded as an EI-4 input.

**Routing.** EI-1a is mechanical capture and may go to Sonnet with the exact commands above.
EI-1b's harness is Opus at high (timestamp identity, exclusion windows, rotation edges); the
RE-RUN later in EI-6 is mechanical and may go to Sonnet.

### EI-2 - promote the replay to `scripts/replay_ledger.py`

**What.** One tracked module consolidating the scratchpad machinery: event reconstruction from
`public.pattern_episodes` (via the documented `docker compose exec timescaledb psql` route),
the gate replay under an explicit `LedgerConfig`, the T3 first-touch race, the run-level
clustering and binomial test, and a `main()` that prints the standard report (conviction
distribution per product, session reach, per-verdict races). Read-only against the DB by
construction: it issues SELECTs and writes nothing.

**What it is not.** The parameter sweeps and (threshold, half-life) planes stay ad hoc
consumers that import this module; tracking every study would freeze exploration into API.

**Why.** Three ledger entries and a recommendation doc currently rest on files in a session
temp directory that will be deleted. The 300-hour re-measure (EI-6) must run this instrument,
not a re-derivation of it. The parent plan's close names this as the first item here.

**Red before green.** `tests/research/test_replay_ledger.py`, committed red first (precedent:
`0d30a5cf` for `research/episode_population.py`). The load-bearing test feeds one synthetic
episode sequence to a real `BiasLedger` and to the replay and asserts identical conviction at
every evaluation stamp - EI-1's validation in miniature, and the pin that keeps replay and
`ledger.py` from drifting apart when either changes. Then `pin-the-defect`: mutate the replay's
decay term, confirm this test is what fails, revert.

**Verification.** `PYTHONPATH=src python -m pytest tests -q` and
`python -m ruff check --no-cache src scripts tests`, output shown - and EI-1b's join run green
against the EI-1a captures. **The tracked instrument is not done while unvalidated** (review
M2).

**Routing.** Opus at high. The consolidation looks mechanical and is not: the probes carry
session-specific constants (ARMED_AT, window bounds) that must become arguments, and a wrong
default silently changes every future measurement.

### EI-3 - the calibration analyses

Read-only analysis off EI-2 plus stored rows. Run once now to pin the pipeline; verdicts wait
for the sample gate. **The gate: no change is recommended off fewer than 300 active tape hours
(current window 103), which is roughly three more trading weeks.** 8.33 is scoping evidence,
labelled suggestive on its own page; acting on it now would repeat the D464-to-8.31 cycle of
fitting on a sample the next fortnight refutes.

Each question carries its decision rule, so the re-measure session checks instead of
re-arguing:

- **EI-3a - `invalidated_fraction` (0.5, uncalibrated, on 83% to 91% of evaluations).** Re-race
  INVALIDATED episodes on the ledger's bet side at 300 hours. Rule, three branches (review m5
  closed the dead zone): null again (p > 0.2 at both anchor and run level, 800-plus episodes)
  recommends cutting to the D457 floor; predictive (run-level p < 0.05) recommends keeping or
  raising; anything between holds 0.5 and extends the sample. **"Toward 0" is not available as
  config** (review M4, re-verified at the line): the constructor refuses values outside (0, 1]
  (`ledger.py:119-126` - counting for nothing is EXPIRED's None semantics, a code change), and
  the D457 coupling floor refuses anything below about 0.141 at the shipped 1800s half-life,
  about 0.119 at 3600s (`ledger.py:159-173`). A below-floor value in a template refuses BOOT
  on the live `config/` mount and the watchdog then crash-loops all three products, so the
  recommendation is floor-or-code, never a bare number. Either way it goes to the operator - a
  config change on the live path, same lane as the section 9 items.
- **EI-3b - EXPIRED on gold (`_signed_weight` returns None by design; 8.33 measured 36%
  own-side, run-level p = 0.058).** Rule: run-level p < 0.05 at 300 hours earns a drafted
  `_signed_weight` branch behind the same evidence, handed to the operator with the draft;
  anything weaker closes the question and the doctrine stands. Nothing is coded before the
  gate fires.
- **EI-3c - normalisation (five of six product-sides inside a 1.29x band once divided by
  supply).** Rule: refit per-product p99s at 300 hours; if raw thresholds drift again by more
  than 15% while normalised values hold inside about 1.3x, a score normalised by supply earns a
  design round (an online supply estimator is real design work, and it is deliberately NOT
  designed here). If normalised values drift too, the idea dies cheaply.
- **EI-3d - why the S&P short side alone fails to stack** (largest supply, second-lowest p99).
  Three candidate mechanisms, each one query: sign alternation between consecutive
  contributions, a higher invalidated share, or one detector refiling on the same level.
  Whichever dominates names the owner (detector versus ledger) for a later session.

**Deliverable.** A ledger entry per settled question, and a decision list for the operator
where a rule fired. **Routing.** Queries and table extraction to Sonnet; verdict prose and
anything touching the decision rules stays on Opus.

**EI-3 RESULT, 2026-09-01T13:37Z. Pipeline pinned; one question settled, three held at the
gate.** Run off `scripts/replay_ledger.py` over 1,524 episodes, 1,520 anchors, **109 active
hours against the 300-hour gate**. Ledger entry **8.34** carries the market findings.

| item | rule | measured | verdict |
|---|---|---|---|
| EI-3a `invalidated_fraction` | null at both levels on 800+ episodes recommends cutting to the D457 floor | null on **587**, no run-level p below 0.31, but GC anchor p=0.1388 is not > 0.2 | **HOLD 0.5.** Neither the 800-episode nor the 300-hour gate is met, and one anchor-level p misses the rule's own bar |
| EI-3b EXPIRED on gold | run-level p < 0.05 earns a drafted `_signed_weight` branch | run p **0.1325**, up from 8.33's 0.058 | **CLOSED for now, nothing coded.** The effect moved AWAY from significance as the sample grew |
| EI-3c normalisation | raw drift > 15% while normalised holds inside about 1.3x earns a design round | raw drift GC **+16.4%**, ES -8.6%, NQ +8.6%; normalised five of six inside **1.41x**, not 1.3x | **No design round.** The rule's second condition fails |
| EI-3d the S&P short side | whichever mechanism dominates names the owner | all three refuted, plus burstiness; the cause is one session | **SETTLED, premise refuted.** See below |

**EI-3d is settled and it refutes its own question.** The S&P short side never failed to stack.
All three mechanisms the plan named die to the same control - the S&P LONG side matches it to
within two points on invalidation share, alternation, repeat-level filing and detector mix, and
is the *less* favourable side on two of the three. Burstiness, the obvious fourth candidate,
fails in the opposite direction: the short side has more supply and bigger bursts and still
peaks 1.75x lower. The actual cause is that the LONG side's p99 of 0.887 collapses **-50% to
0.445** when its single best day is removed, against -27% for the next-worst side, landing on
the short side's 0.448. **The owner is therefore neither the detector nor the ledger: it is the
calibration.** This is measured support for section 9's pending ES cut to 0.40, which sits just
under the 0.445/0.448 both sides reach once the outlier session is out.

**EI-3c carries a correction worth keeping.** The first pass normalised by episodes per hour and
reported a 2.04x band, which looked like 8.33's 1.29x had widened badly. `probe_scope_v1.py:65`
defines supply as the sum of **absolute signed weight** per hour, not the episode count, so the
two were not comparable. Refitting on the original definition replicates 8.33's structure (the
S&P short side is still the single low outlier) and gives 1.41x. **Read a prior entry's
definition before refitting it**; a plausible number under the wrong definition would have
retired the idea on a comparison that was never like-for-like.

### EI-4 - the unread-streams census

**What.** The ledger consumes `pattern_episodes` (14 rows per active hour, 78% contributing)
and nothing else. Four stored streams sit unread: `public.liquidity_dynamics` (114/hr),
`booksmart_data.uoa_alerts` (47/hr), `public.absorption_events` (2.7/hr),
`booksmart_data.signals` (0.84/hr). Question per stream: does it carry, or imply, a
direction-bearing verdict, and does its occurrence predict the same T3 first-touch race the
episodes were raced on? Method: EI-2's race harness, which is why this follows EI-2. Schema
first via `information_schema.columns` - the schema split is not derivable from a table's
subject (AGENTS.md), so ask the catalog every time.

**What it is not.** No mapping is designed and no weight is proposed. The parent plan says
mapping is a design question this plan owns; the plan's answer is that the design is earned by
evidence, so the census produces the evidence and stops. A stream that predicts becomes a
design item for the operator; a stream that does not is closed with its numbers.

**Deliverable.** One census table plus a race verdict per stream, in a ledger entry.
**Routing.** Schema census and row counts to Sonnet or Haiku; race interpretation on Opus.

**EI-4 RESULT, 2026-09-01T14:35Z. Closed, and the answer is a clean negative.** Full numbers in
ledger **8.35**. Prediction, stated before the run per the `diagnose` measurement branch: these are
book-state streams rather than forecasts, so all four land within a few points of 0.500 at run level
with p above 0.2, and `signals` is underpowered either way. That held for the two large streams and
was wrong in one place, section D below.

| stream | direction field | decided | hit | runs W-L | run p | verdict |
|---|---|---|---|---|---|---|
| `liquidity_dynamics` | `implication` | 5,545 | 0.503 | 54-40 | 0.180 | null, and well powered |
| `uoa_alerts` | `directional_bias` | 1,659 | 0.495 | 55-58 | 0.851 | null, and well powered |
| `absorption_events` | `absorbing_side` | 207 | 0.512 | 42-28 | 0.120 | null |
| `signals` | `signal_type` | 71 | 0.352 | 14-23 | 0.188 | see D |

A second pass on one pre-specified gate per stream, taken from the producer's own strength field
(`at_key_level`, `conviction_weight` above median, `outcome=REJECTED`, `confidence`), revives
nothing: sixteen tests in total and no run-level p below 0.13.

**Four things worth carrying forward.**

1. **Two mappings were read off the producer and one would have been backwards.**
   `absorption_events.outcome=REJECTED` reads like a failed absorption; `detector.py:296-298`
   defines it as the level pushing price back *against* the aggressor, so it points the same way as
   `HELD`. Racing it flipped would have manufactured a result out of a definition error.
2. **`public.absorption_events` is genuinely unread, and that was tested rather than assumed.** The
   `FLOW_ABSORPTION` episodes consume `booksmart_data.flow_absorption_events`
   (`batch_writer.py:109`), a different producer from the order-book model at `core/models.py:43`.
   The plan's premise holds.
3. **`run_level` clusters on the stamp alone**, so calling it across three products merges runs that
   never shared a tape. The census clusters within an instrument and pools the counts. `R.binom_p`
   also overflows past a few thousand trials (`comb(n, k) * p**k` converting a big integer to
   float), so the tick-level figures use a log-space equivalent. Neither is a defect in
   `replay_ledger.py` - both functions are used inside their design range there - but a future
   caller at this volume needs to know.
4. **The bare instrument label is confirmed from a second direction.** The census counts
   `GCZ6` 3 rows against `GCZ6:COMEX` 35, and `NQU6` 3 against `NQU6:CME` 29, which is exactly the
   six episode emissions of 2026-08-28 plus the three later ones. A consumer filtering on the
   suffixed form drops them silently. Still an EI-5 item, unchanged.

⚠️ **The one off-prediction result, and it is a flag rather than a finding: our own published
signals race BELOW chance.** 25-46, 0.352, tick p=0.017, run p=0.188 on 71 decided rows over one
week; the Nasdaq alone is 4-16. `signals` is not a candidate ledger input in any case - feeding our
own output back closes a loop - so this changes nothing in EI-5. It is recorded because it carries
the same sign as 8.34F's Nasdaq inversion, measured off a different table by different code. Two
caveats bind anyone quoting it: a signal has its own ladder geometry and horizon, and the T3
60-minute barrier used here is not that geometry; and one week is one week. Ledger 8.35D.

**What EI-4 changes for the sprint:** nothing is wired in, which is the useful answer. The ledger is
not leaving a directional edge unread in the stored streams, so the next round of work belongs on
the episodes it already consumes. The one stream worth a second look at the 300-hour gate is
`uoa_alerts`, for its shape rather than its score: it is the only unread stream that already carries
both a `directional_bias` and a `conviction_weight`.

### EI-5 - migration 0042 and the two write paths  ⛔ `xhigh` CHECKPOINT

**Stop here.** Report EI-1 to EI-4 closed, then ask the operator for the `xhigh` switch. This
is the parent plan's own ruling for this migration and it is the only item that touches the
live path.

**EI-5a - `observed` on `pattern_episodes`, and the detectors that fill it.**

- Migration 0042 adds `observed JSONB` (nullable; legacy rows stay NULL, which is honest -
  nothing was observed for them). One column, mirroring `priors`: 0040's locked decision makes
  common fields columns but rules that per-pattern vocabulary has nothing to make a column out
  of, and observations are per-pattern vocabulary exactly as phase names are.
- `EpisodeEvent` gains `observed: dict[str, object] = field(default_factory=dict)` next to
  `priors` (`events.py:66`); `episode_event_to_row_dict` (`core/models.py:768`) and
  `EpisodeLogModel` carry it through.
- **Capture rule:** for each gate the detector's verdict rests on, record the observed quantity
  the gate compared, named after its prior (`acceptance_min_volume` prior, `acceptance_volume`
  observed).
- **The carry design, which the draft omitted and review M3 showed is load-bearing.**
  `observed` rides `EpisodeCandidate` as a dict mirroring `priors` (`base.py` gains the
  field), filled by the detector at the moment it learns the value, and copied onto the event
  at close. The acceptance values are NOT in scope at the resolve site today: `on_acceptance`
  takes only `(at, side)` (`break_accept.py:124`) while the observed closes and volume live on
  `ValueAreaAcceptanceEvent`, so that hook widens to carry the two values its own triggering
  event already holds, and the runner forwards them. That is the whole of the permitted
  rethreading, and the criterion is restated to match: widening a detector hook to carry
  values already on the event that fires it is in scope; adding new inputs to a detector is
  not.
- **Committed scope, in order:** `break_accept.py` records the observed closes and volume at
  acceptance - the exact fields parent plan line 5354 says turn DE-7 from a study into a
  query - and `stop_run_reclaim.py` records the sweep's `abs(displacement_ticks)` at entry
  (DE-2's penetration primitive, in scope at candidate open), recorded now so the fit is
  possible when its still-thin sample (17 rows) matures. The other three detectors only where
  the restated criterion is satisfiable; where it is not, note it in this file and leave the
  detector alone.
- **Touch set, named in full** (review M3): `base.py` (candidate field), `events.py` (event
  field), `break_accept.py` (hook, capture, and its `:82-88` docstring updated in the same
  commit - it governs excursion-time fields and must not read as forbidding acceptance-time
  capture, review m7), `stop_run_reclaim.py`, `runner.py` (forwarding), `core/models.py`
  (row-dict builder and `EpisodeLogModel` column), migration 0042.

**EI-5b - `public.ledger_gate_decisions`, the durable form of the line the runner already
emits.**

**Provenance, for the `xhigh` reviewer** (review m6): EI-5b is planner-added scope, not part
of the parent plan's item 2. Its case is G1 and G2 in section 2 - the "no" decisions of an
armed emission path have no durable record, and re-validating the replay is only repeatable
against a table. The checkpoint is where the operator accepts or strikes it.

- Migration 0042 also creates it, 0040's shape verbatim: `id BIGSERIAL PRIMARY KEY`, then
  `at TIMESTAMPTZ NOT NULL`, `instrument TEXT NOT NULL`, `side TEXT NOT NULL`,
  `conviction DOUBLE PRECISION NOT NULL`, `raw_conviction DOUBLE PRECISION NOT NULL`,
  `threshold DOUBLE PRECISION NOT NULL`, `half_life_s DOUBLE PRECISION NOT NULL`,
  `conviction_met BOOLEAN NOT NULL`, `emit BOOLEAN NOT NULL`, `enabled BOOLEAN NOT NULL`,
  `reason TEXT`, `fresh_type TEXT`, `created_at TIMESTAMPTZ`; index on `at`, lookup index on
  (instrument, side, at). Plain table, not a hypertable, for 0040's stated reason - the rate
  (about 14 rows per active hour) is nothing like `trades`. `half_life_s` is review M6, read
  off `ledger.config` at write time: a conviction is uninterpretable without the decay
  constant that produced it, section 9's 1800-to-3600 change is pending, and per-container
  cached config makes dating a row's config from outside unreliable - the exact failure the
  "why persist" argument below names.
- Write path mirrors `store.py`: a `record_gate_decision(decision, instrument, half_life_s, *,
  batch_writer)` seam guarded by `runtime_flags.SEEDING_ACTIVE`, called from `_flush_ledger`
  right after the existing log line, through the `self._batch_writer` the runner already holds
  (`runner.py:132`). **The guard is defence-in-depth, not the active defence** (review m1):
  today no seeded evaluation reaches this seam at all, because `_record` is gated whole
  (`runner.py:637-638`); the seam keeps its own guard for `record_episode`'s own stated
  reason, that a second caller is not this function's to assume away.
- **Touch set, named in full** (review m2): `store.py` (the seam), `core/models.py` (model and
  row-dict builder), `recorder/batch_writer.py` (`_TABLES` entry), `runner.py` (the call
  site), migration 0042.
- The call is a queue append. Blocking, retry and failure isolation already belong to the
  recorder: a failed flush surfaces as `recorder.batch_write_failed`, never as
  `episodes.ledger_failed`, and the ledger path is not slowed or widened.

**Why persist at all, when EI-1 validates the replay.** Two reasons the replay cannot cover.
The replay computes what the current config would decide, so the moment any threshold or
half-life moves - and section 9's items are pending - it stops being able to say what the live
system decided before the change; the table is the only durable audit trail for an armed
emission path's "no" decisions. And EI-1 itself is only repeatable while the log survives,
which it does not; after 0042, re-validation joins replay against the table instead of against
rotation-bounded logs.

**Red before green.** Failing test first, committed alone: gate decision in, row dict out,
seeding guard suppresses, `ledger_failed` untouched on a raising writer stub. Then the code;
then mutations per `pin-the-defect` (drop the guard, swap a column, misroute the failure path),
each applied, killed, reverted.

**Deploy ordering, inherited verbatim from 0040/0038:** the migration is safe to apply EARLY,
alone, ahead of the image - it creates things nothing yet writes. The code lands with the
image; `deploy.ps1` builds, migrates from the fresh image, then recreates, and that ordering is
the script's own and is not taken apart. Until the table exists, a writer-first deploy would
drop batches invisibly (`recorder.batch_write_failed`), which is why writer-first is forbidden.

**Routing.** `xhigh` past the checkpoint - the checkpoint IS the effort switch (review M5;
the draft's "at high throughout" contradicted it). Sonnet may draft migration boilerplate
only under `xhigh` review, line against 0040, before commit.

### EI-6 - close the loop after the next deploy

Once 0042 and the writers are live: confirm rows are landing (one SELECT per product), re-run
EI-1b's join against the table instead of the logs (mechanical now - Sonnet), and record the
result here. The restart-exclusion rule applies unchanged - the table inherits the live
ledger's amnesia, not the replay's continuity - and the comparison tightens: the table holds
full-precision floats where the log rounded to 4 decimals, so the re-join compares at 1e-9
(review m3). This is the completion proof for the whole plan, and it is also the first entry
of the standing audit trail.

## 4. Decisions locked (DECIDED)

- **ED-1** `observed` is one JSONB column mirroring `priors`, not per-detector columns.
  Per-pattern vocabulary, 0040's own carve-out; one migration covers every detector.
- **ED-2** Gate decisions are a new table, not columns on `pattern_episodes`. Different grain:
  per (instrument, side, cycle) versus per episode; forcing one onto the other fabricates a
  join that does not exist.
- **ED-3** Plain table in `public`, 0040's shape and its stated hypertable reasoning.
- **ED-4** The write goes through the recorder batch path via a `store.py`-style seam, guarded
  by `SEEDING_ACTIVE`. Never an inline DB call in `_flush_ledger`.
- **ED-5** Failure isolation stays where it is: recorder failures surface as
  `recorder.batch_write_failed` and must not be swallowed into `episodes.ledger_failed`.
- **ED-6** Migration applies early and alone; writers ship with the image; writer-first is
  forbidden. 0040's inherited rule, unchanged.
- **ED-7** The replay instrument is read-only against the DB, and the tracked surface is the
  instrument, not the studies.
- **ED-8** No calibration change is recommended under 300 active tape hours, and every
  recommendation that moves live config goes to the operator. The structlog line at
  `runner.py:746` stays as-is - the table duplicates it on purpose (the line is the
  no-DB-dependency record; the table is the durable one).
- **ED-9** Every gate-decision row carries the `half_life_s` that produced its conviction,
  read off the live `ledger.config` at write time. Review M6: without it, rows written either
  side of a half-life change are indistinguishable, and section 9's 1800-to-3600 move is
  pending.

## 5. Completion criteria, stated before starting

1. EI-1a capture paths and line counts recorded, then EI-1b's verdict (joined count,
   restart-excluded count, agreement count, max divergence), in this file.
2. `scripts/replay_ledger.py` tracked, its red test committed first, mutation pass reported.
3. EI-3 pipeline run once end to end; decision rules and re-measure date recorded; no config
   change proposed before the 300-hour gate.
4. EI-4 census table and per-stream race verdicts in a ledger entry.
5. After the checkpoint: migration 0042 plus both writers, red-first, suite green
   (`PYTHONPATH=src python -m pytest tests -q`) and
   `python -m ruff check --no-cache src scripts tests` clean, output shown.
6. ~~EI-6 loop closed post-deploy.~~ **MOVED 2026-09-01** to
   `tasks/post-deploy-measurements-2026-09-01.md` row W1. It cannot be a completion criterion for a
   sprint that has to finish before the deploy it is measured after; keeping it here is what would
   hold the window open. The criteria it carried are unchanged, just relocated.
7. **Added 2026-09-01:** the emission boundary emits the canonical suffixed instrument, pinned by a
   test that fails on the bare form; the `signal_code` decision taken and recorded either way; the
   four section 9 values applied in their own commit, with the running containers' resolved values
   read back after the deploy rather than assumed from the file.
8. **Added 2026-09-01:** the work order exists and is complete BEFORE the hand-off, so the next
   session inherits a list rather than a memory.
9. Progress logged in this STATUS block as it goes; each item committed path-scoped and pushed.
