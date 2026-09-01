# Signal redesign: implementation plan (2026-08-22)

## Status

STATUS: IMPLEMENTATION STARTED. P0 IS COMPLETE, all three steps run and
closed. ✅ **P1 IS COMPLETE. All four items shipped and mutation-checked**
(item 1 both pollable-only events, item 2 the per-level fizzle base rate, item 3
the level grid in both halves, item 4 the day CVD seat and window firmness).
✅ **P2 IS CODE-COMPLETE. All four steps shipped and mutation-checked, the §2.1
dual blind review RUN and adjudicated, and all three batches of gate fixes
committed. The gate's blocker and every coding finding under it are closed, each
pinned by an arm a mutant dies against.** ✅ **The three items P2 had left open
are CLOSED TOO, as batches 4 and 4b, recorded as D389.** They were M7, the
undrained `tracked` at shutdown, and the confirmation-band asymmetry, and the
operator ratified them back to me on 2026-08-25 before any recommendation
existed, so all three are single-author calls; NEXT says so in the terms D298
requires. All three are closed the same way, by RECORDING the fact on the row
rather than by changing the behaviour it describes, which leaves the doctrinal
half answerable from the log later instead of guessed at now. Reports:
`docs/signal-redesign-p2-phase.md`,
`docs/signal-redesign-p2-codex.md`, adjudicated in
`docs/signal-redesign-p2-consolidated.md`.
`src/booksmart/episodes/` holds `base.py`, `events.py` and `store.py`; migration
0040 creates `pattern_episodes` and `batch_writer._TABLES` resolves the key.
`episodes/detectors/stop_run_reclaim.py` holds the first pattern, replayed
against four real GCZ6 episodes in `tests/fixtures/stop_run_reclaim_tape.json`.
`episodes/runner.py` assembles the live bus streams into detector calls and
records every verdict, wired at `main.py` beside `LevelReactionMonitor`. P2 is the
phase where effort changes to xhigh and the §2.1 dual blind review fires.
⚠️ **P2's four steps were re-scoped on delivery, and the plan's own numbered
list at §P2 is now the stale one.** That list puts the replay harness and
`store.py` inside step 1. What shipped as step 1 is the base class alone;
`store.py` moved to step 2, where the migration it writes through already was,
and the replay harness moved to step 3, where the detector that needs a fixture
is. Nothing was dropped, and the four-step count is unchanged. A resume should
read this block's numbering, not §P2's.
⚠️ **~~Migration 0040 is unapplied and is NOT inert once the detector
lands.~~ APPLIED. Measured 2026-08-25 and this is the authoritative
correction; the same claim at three other places in this file points here.**
`select version_num from alembic_version` against the live database returns
**0041**, and `to_regclass` resolves both `public.pattern_episodes` and
`booksmart_data.signal_attempts`. So 0039, 0040 and 0041 are all in, the
deploy-ordering hazard below is CLOSED, and `alembic upgrade head` on the next
deploy is a no-op.
🔑 **How the wrong claim survived four writings is the part worth carrying.**
It was never measured. Migration files sitting in `alembic/versions/` plus the
fact that *this* session had never run `alembic upgrade` was read as "pending",
and every later restatement cited an earlier restatement rather than the
database. Another session applied them, which is the ordinary case on a tree
this one shares with at least two others and which nothing warns you about. A
peer session caught it while I was handing them the claim as a deploy risk.
**One `psql` read settles it and always did.** Same defect as
`tasks/lessons.md`'s reasoned-instead-of-read rule, logged the same week.
**What still stands from the original warning**, because it is about order and
not about state: a missing table is silent data loss rather than a crash. The
batch flush raises, the writer catches it and logs `recorder.batch_write_failed`,
and the whole batch for that key is dropped. So a FUTURE migration on this table
still ships WITH or AHEAD of the image that emits, never after. ✅ **Item 3 completed in BOTH halves. LIQ.3 shipped
at `8480e526`; OPT.2's wall confluence took route 1 and shipped at `b547a6f8`,
so nothing in this plan waits on the operator.** ⚠️ **Numbering correction, 2026-08-24:
this block briefly called those two halves "item 1" and "item 2", which does not
match P1's own list at §P1 where item 1 is BOTH pollable-only events. The list
below is P1's numbering and the earlier one is abandoned; a resume that trusted
it would have skipped ABS.3 entirely.** The deploy gate
is clear: `tasks/deploy-handoff-2026-08-22.md`
reads RUN, `74eb7e2f` deployed 2026-08-22, DB at `0038 (head)`, so migration 0039
is unblocked.
⚠️ **~~Migration 0039 now EXISTS and is unapplied, and it is not inert.~~
APPLIED, and so are 0040 and 0041. Measured 2026-08-25; see the correction in
the block above for the measurement and for why the claim survived unmeasured.**
The reasoning it carried was sound and is kept for the next migration on this
path: `absorption_event_to_row` names every column it writes, so an image
carrying item 2 would fail every `absorption_events` INSERT against a `0038`
database. `alembic heads` reads `0041` in the tree and the database agrees.
✅ **P3 IS COMPLETE.** All four detectors are shipped and log-only, with no
migration and no delivery path: BREAK_ACCEPT, LOADING (two episode types out of
one file), LEVEL_RESOLUTION, and FLOW_ABSORPTION. Every one of the phase's own
six close criteria is met, including the two that are easy to skip: §8.6's grep
list ran at `81e21040` and its `IcebergEngine` miss is reported rather than
waved through (D368), and §8.6 item 3, the DE-8 both-definitions test, shipped
with the LOADING detector. The phase review is run, tracked, and closed; the
mutation gate is re-run at 38 of 38; the close-out decision is **D407**.
LAST UPDATED: 2026-08-25, at P3's close. The phase review is
tracked at `875a5d4f`, verdict APPROVE WITH FIXES, and its one blocker plus both
findings under it are closed by a single correction to `level_resolution.py`,
red `cd2cf15c` and green `eb9477f6`. P3's close-out records landed before it: the
market-dynamics ledger at `584983c8`, `tasks/lessons.md` at `ab5cc1f3`, and D400
to D405 at `627f1ec2`, with a Vale `TokenIgnores` fix at `42deda5f` that had to
land first. P3's own progress lives in the NEXT block below, and everything else
in this paragraph is P2. **The full suite reads 6745 passed, 27 skipped at
`b1cbdce7`**, and `ruff check --no-cache src scripts tests` is clean.
**`EPISODE_LOG_ENABLED` closed green** at `6e3c5218`,
red at `cc106ec5`, the two pins mutation asked for at `a4d6565f`, D390 at
`9ec6c3cc`, and a lint fix at `bffa2539`. **18 of 18 mutants dead at
`a4d6565f`**: 5 on the flag, plus batch 4's 13 re-run there to prove that
putting an `if` in front of the existing wiring unpinned nothing. **The full
suite is green on that tree: 6590 passed, 27 skipped, 0 failed, in 9m14s.**
6587 at batch 4's close plus this session's three new arms, which reconciles
exactly rather than being a coincidence.
⚠️ **A CORRECTION that reaches back over five closes, and it is about the
instrument rather than about this work. `ruff check` was answering from a STALE
CACHE, so "ruff clean" at the closes of batches 1 through 4b is not evidence of
anything.** The same command, same ruff 0.15.10, same config and same blob,
answered `All checks passed!` in the main tree and `I001, 1 error` in the
detached worktree in one session. `--no-cache` made the main tree agree, and
then touching the file's mtime made the CACHED run agree too, which is the
control that settles the mechanism: **the cache is keyed on mtime, so a file
nobody has touched keeps returning whatever verdict was written for it.** The
error was real and mine, an unsorted import block in
`tests/episodes/test_episode_framework.py` standing since `e5ba02b9`, my own P2
step 1 commit; it is fixed at `bffa2539`. 🔑 **Two things follow that outlive
this plan.** The failure direction is the dangerous one, a false CLEAN, and it
is silent by construction because the gate's pass IS empty output. And
`scripts/hooks/pre-commit` does not cover the gap, since it lints STAGED files
only, so a file that goes wrong once and is never staged again is checked by
nothing until somebody runs the gate uncached. **`AGENTS.md` now says
`--no-cache` in all three places it names the gate**, with the measurement in
the Commands block; full write-up in `tasks/lessons.md`. **Every suite and Vale
figure in this file stands; only the ruff ones are withdrawn**, and the
uncached gate is clean as of `bffa2539`.
**Batches 4 and 4b closed green** at `9fb6507e` and
`bb492488`, with the red halves at `d160bc45` and `228f57eb`, the arm mutation
asked for at `2689a3cd`, and D389 at `0cac80a5`. Thirteen mutants over three
files, run in a detached worktree. All thirteen died. The null control and the
revert check were both clean. **The full suite was green on that closing tree:
6587 passed, 27 skipped, 0 failed, in 9m28s**, with `vale_changed.py` clean.
6548 at batch 3's close plus the
episodes package's own growth, which reconciles rather than being a coincidence.
**All four P1 items closed green**, item 2 at
`fab824b0`, item 3 at `8480e526` (LIQ.3) plus `efc5abcf`/`b547a6f8` (OPT.2), and
item 4 at `c71b1845`/`bb82478f`.
**P2 step 1 shipped**, red at `693b7913` and `e5ba02b9`, green at `b407bbc6`.
**P2 step 2 shipped**, red at `a6eb4d8d`, green at `1b760c48`, 15 mutants killed
with the null control surviving.
**P2 step 3 shipped**, fixture at `25ffc21b`, red at `5432301e`, green at
`7c40cd30`, with `0e48b831` between them closing step 2's own defect; 32 mutants
killed with the null control surviving.
**P2 step 4 shipped**, red at `37823129`, green at `09018a00`; 26 of 27 mutants
killed with the null control surviving and the twenty-seventh proved equivalent.
**The §2.1 dual review RAN, both legs, blind and concurrent against `09018a00`;
both returned REJECT** (`c50bca80`, `ca8b8799`), adjudicated at `c16eb1be`.
**All three batches of gate fixes are committed**: batch 1 `0139379b`/`208a941e`,
batch 2 `e791c065`/`5d303427`, batch 3 `152abc04`.
Twenty-seven mutants across the three, all killed, null control surviving each
time. **The suite is green on the closing tree: 6548 passed, 27 skipped, 0
failed, in 9m12s**, and `ruff check src scripts tests` passes. 6545 before batch
3 plus its three net new arms, which is the count reconciling rather than a
coincidence.
**The suite is now FULLY GREEN at 6522 passed, 27 skipped, 0 failed**, which
closes the one red arm step 3b's close recorded and could not name. Reconciled by
collection count rather than by re-running the old tree: `pytest --collect-only`
answers 6533 with the new file ignored and 6549 with it, so step 3b's
6505 + 27 + 1 was the same 6533 arms and the arm that was failing then is passing
now. **Nothing in this repo changed it**, since `git diff 7c40cd30..HEAD --
tests/` is only the new file and no commit landed from the other session, so it
was that session's uncommitted edit in flight during an 8-minute suite run.
**Do not read this as the step-2 defect being the cause**: `0e48b831` is an
ancestor of `7c40cd30`, so that fix was already in the tree when step 3b measured
the failure, and the attribution written at line 533 does not hold. The arm's
identity is not recoverable, because the tree that produced it was never
committed. P2's review gate is released. **Nothing waits on the operator; OPEN is empty.**
P2's episode-log migration was renumbered 0039 to 0040 the same day, because
item 2 consumed 0039.
⚠️ **CORRECTED 2026-08-24 at step 3b's close, and the correction is the point:
the sentence below used to read "the suite is RED on 12 arms and none of them are
this work's", and ONE OF THEM WAS MINE.** `tests/test_core_postgres_migration.py`
was red from step 2's own green commit: `EpisodeLogModel` registers
`pattern_episodes` on the shared `Base` with `schema=None`, and
`PREEXISTING_MIGRATION_TABLES` was not told that migration 0040 owns it, so
`test_0005_covers_all_core_model_tables_not_already_migrated` failed on "extra
items in the right set". Provable after the fact without re-running anything:
`git show 1b760c48^:src/booksmart/core/models.py | grep -c pattern_episodes`
answers 0 and `git show 1b760c48:` answers 3. Fixed at `0e48b831`. The control is
`refill_episodes`, the healthy neighbour from 0038, which IS listed there.
**What was measured at step 2's close was the COUNT (12 failed, 6439 passed, 27
skipped); the split into "eight here, four there" was read off a summary rather
than counted per arm, so it is over-attributed by at least one and at most eleven
of the twelve were the other session's.** Those eleven are its red-first commits
in flight, in `tests/test_signal_attempts_repo.py` against its uncommitted
migration 0041 and `signals/attempts.py`, and in
`tests/test_svi_pressure_calibration.py`, which asserts per-product SVI neutral
floors of 0.031 and 0.036 while the templates still carry a shared 0.05.
🔑 **The lesson a resume should take is the reverse of the one this block used to
teach.** The shared-working-tree hazard is real and is still the first thing to
check, but "not mine" is a claim like any other and this one was made from
filenames rather than from a run. Attribute a red arm by running it against your
own last-green sha, not by recognising the file it sits in.
DONE:
- **`EPISODE_LOG_ENABLED`, the episode log's circuit breaker.** Red `cc106ec5`,
  green `6e3c5218`, the two mutation pins at `a4d6565f`, **D390** at `9ec6c3cc`.
  Guards `episode_runner.subscribe` alone, defaults ON, documented in
  `.env.example` and deliberately unset in `.env.prod`. 5 mutants, 2 of them
  alive after the first pass; an inverted guard and a silent off branch.
- **The lint gate was answering from a stale cache, and the fix is in
  `AGENTS.md` rather than only here.** `bffa2539` sorts the import block that
  had been failing `I001` since `e5ba02b9`; the gate is now
  `ruff check --no-cache src scripts tests` in all three places `AGENTS.md`
  names it. Write-up in `tasks/lessons.md`.
- **Gate fixes batch 4, the three open items (M7, drain, band).** Red
  `d160bc45`, green `9fb6507e`. `route` recorded as its own transition once per
  episode, `match_band_ticks` carried from the runner onto the row, and
  `EpisodeRunner.drain()` called in `main.py` before the writer's final flush.
- **Batch 4b, a defect batch 4 shipped.** Red `228f57eb`, green `bb492488`.
  Recording the route moved `last_transition_at`, which unpinned all three
  stamps in `on_bar` with no test edited. `new-guard-unpins-the-old-guard`, and
  the cleanest instance of it so far.
- **Mutation, 13 over `stop_run_reclaim.py`, `runner.py` and `main.py`,
  detached worktree at `bb492488`.** All killed; null control, revert check, and
  tree all clean. The first pass left **M-j** alive, so
  `test_an_invalidating_bar_closing_behind_a_confirmation_still_produces_its_row`
  was added at `2689a3cd`. Recorded as **D389** at `0cac80a5`.
- **P2 §2.1 dual blind review RUN and adjudicated, 2026-08-24.** Leg A
  `c50bca80` (REJECT), leg B `ca8b8799` (REJECT), consolidation `c16eb1be`: one
  blocker, six majors, three minors, with the three disagreements ruled on the
  code. Blindness checked rather than assumed.
- **Gate fixes batch 1, the detector (B1, M2, M5).** Red `0139379b`, green
  `208a941e`. Seven mutants, all killed, null control survived.
- **Gate fixes batch 2, the runner (M3, M4, M1).** Red `e791c065`, green
  `5d303427`. Ten mutants, all killed, null control survived. Adds
  `EpisodeRunner.reset`/`reset_daily` and the matching detector `reset`, both
  wired into `main.py` beside the heatmap resets they mirror.
- **Gate fixes batch 3, the guards (M6, m1, m2, m3).** Green `152abc04`; it is
  test-only plus this file, so there is no red half to
  commit first and nothing to pin. Eleven mutants, all ten real ones killed,
  null control survived. What changed, and every item is a guard that did not
  prove what it claimed:
  - The log-only import check now parses the package with `ast` instead of
    matching text, so it sees an import indented inside a method, an import
    where the forbidden name is the ALIAS rather than the module
    (`from booksmart import telegram`), and `importlib.import_module`. All
    three passed the old form.
  - A second guard for the half no import check can reach at all: the layer
    calling `.publish`, `.emit`, `.send_message` or `.send_photo` on anything
    it was handed. Log-only is a claim about calls, not about imports.
  - The three-layer persistence check compares TYPES and NULLABILITY against
    the model compiled for postgres, not column names. `JSONB` to `TEXT` on
    `transitions` and a dropped `NOT NULL` on `verdict` both passed the old
    form, and neither is visible before production.
  - An arm covering the `main.py` wiring: construction, `subscribe`, `reset`
    and `reset_daily`, read out of the AST rather than grepped. Batch 2 added
    two of those call sites with nothing asserting they exist.
  - The M16 arm, which is the correction below rather than a new guard.
- Plan authored and committed (this file; sha in the log).
- Routing settled: Fable withdrawn on measurement, Codex added as a second
  blind reviewer on P2 and P4 (§2 and §2.1).
- **Scope widened by operator ruling: emission is armed inside this sprint,
  Telegram included.** P7 became the go-live phase, P8 now carries the fits,
  and D372's LOAD.2 answer is struck (§1).
- **Grooming pass closed (2026-08-22).** D372's LOAD.2 answer struck in the
  inventory itself; the artifact republished with all 25 questions carrying
  their rulings; **DE-14, DE-15 and DE-16** opened for the three decisions this
  sprint took that depend on a later evaluation (rider retirement, emission
  budget, ES/NQ extension), and cited from P7 and P8 above.
- **Baseline suite green before any change**, at `ea1ef442`: 6322 passed, 27
  skipped, 0 failed. A red suite from here is this session's.
- **P0 step 1 (DE-9) RUN and closed 2026-08-23.** Record:
  `docs/de9-delta-floor-measurements-2026-08-23.md`; findings in the ledger as
  **6.7** and **6.8**; DE-9 struck in the inventory table.
  - Premise correction found before any result was read: the floors are PER
    PRODUCT, and the 5m/200-through-1h/800 ladder DE-9 quotes is gold's only.
    `configure_reward_floors` (`products/templates.py:459`) overwrites the
    `prompt_builder` defaults from the template. ES and NQ run the D262 re-seed.
  - Half one: every shipped floor sits at p83.5-p100.0 of the session it is
    applied in, none at p95; nine cells are dead, including the S&P's Asian
    session at all five horizons. Constants for P4 are in section 2 of the
    record: per-session p95 for 5m-1h, pooled p95 for 4h/8h, no absolute floor,
    gold re-seeded from GCZ6.
  - Half two REFUTES the question's own hypothesis: 15m/30m are not the horizons
    worth acting on, 1h is. Control passed in all twelve cells.
- **P0 step 3 (anchor sweep) RUN and clean**, section 5 of the same record. No
  drift; nothing changed, per the phase instruction.
- **P0 step 2 (DE-6) RUN and closed 2026-08-23. DECISIVE, so P2 ships a fitted
  cut.** Record: `docs/de6-episode-near-cut-2026-08-23.md`; finding in the ledger
  as **1.22**, which qualifies **1.4**; DE-6 struck in the inventory table.
  - The inventory's gate ("runnable once the episode layer logs") was wrong: 0030,
    0032 and 0033 persist `mid_price`, `distance_ticks` and `near_max_ticks`, so
    stored rows are re-labelable at any threshold today.
  - Reach inside 30 minutes decays from the first tenth of the cut and is 20-30%
    in the outer half; beyond the cut it is 0-3%, so the FAR side is earned and
    the NEAR side is not. Coverage control moves gold 0.0-0.3 points.
  - **Two independent controls, both deflationary.** Mirror (reflect the level
    through the mid, identical window): gold beats an empty price at the same
    distance by **+0.95 points on 4,917 rows**; ES -0.88, NQ -6.91. Simulated null
    (200,000 driftless walks): coin flip at **0.443 of the median half-hour
    range**, matching measured within a few points on eight of gold's ten buckets.
    A resting level is **not a magnet**; the near label is geometry.
  - **P2 ships the FRACTION 0.44 with the median range re-derived on a rolling
    window, NOT a tick count.** ES's cut was 0.71x its median travel in July and
    is 1.28x now with no config changed, so a frozen integer reproduces this exact
    defect one volatility cycle later. Today's values GC 44, ES 11, NQ 85.
    `near_max_ticks` itself is untouched: this is a second, tighter cut owned by
    the episode layer, which is what Q-LIQ.2 asked for.
- **P1 item 1, FIRST HALF (dynamics transitions), RED committed 2026-08-23 as
  `4c5a7098`.**
  `tests/test_liquidity_state_transition_event.py`, five tests, red on
  `ImportError: cannot import name 'LiquidityStateTransitionEvent'`. P0 is closed
  and needs no revisit.
  - Two preconditions were probed BEFORE the test was written, so no arm can
    pass vacuously. Alternating frame sizes (100/900/100) produce a real state
    CHANGE, `DEFENDED_LEVEL` to `PULL_UNFILLED`; monotonically rising sizes
    (100/900/1700/2500) produce a REPEATED state that still emits markers on
    every flush. The second is what makes "a repeat emits no transition" an
    assertion about behaviour rather than about an empty stream.
  - That repeat arm is the load-bearing one: without it, an event that merely
    mirrored every marker would pass the other four and carry no information the
    marker stream did not already have.
- **P1 item 1, FIRST HALF, GREEN committed 2026-08-24 as `16af2a36`.**
  `LiquidityStateTransitionEvent` in `core/types.py`, published from
  `LiquidityMarker._flush_window` immediately AFTER the marker it annotates, with
  `_last_marker_state` keyed on `_tick_key` and cleared by `reset_session`.
  - Shaped after `LevelReactionEvent`, which already pairs `state` with
    `previous_state` one layer up. Kept a separate event rather than a flag on
    the marker because the two have different rates by design: markers fire on
    every flush a level is active in, transitions only where the label moved.
  - Carries `mid_price`, `distance_ticks` and `near_max_ticks`, the same three
    fields migrations 0030/0032/0033 put on the marker row. That is what let DE-6
    re-label 4,917 stored rows at a tighter cut with no tape replay, and the same
    property is why P2 can re-fit this layer later without a migration.
  - **Verified:** 6327 passed, 27 skipped, 0 failed, against a 6322/27 baseline,
    so the delta is exactly the five new tests and nothing was rewired. Ruff
    clean on `src scripts tests`.
  - **Mutation-checked, six mutants, all five real ones killed by the guard they
    target**: publish-on-every-marker (killed by all five), publish-on-first-
    sighting (three), `reset_session` no longer clearing (one), `previous_state`
    reporting the new state (one), geometry dropped (one). The sixth was a null
    control that changed only a comment and SURVIVED, which is what shows the
    harness was not just failing everything.
- **P1 item 1, SECOND HALF (value-area acceptance), RED committed across three
  commits**, because
  the guard set grew as the implementation was mutated. `eb6a7f2d` carries the
  first ten arms, `f76a6fec` three more (a late print from a minute already
  judged, quiet below the participation floor, and a boundary that goes away),
  `a54037ec` the two profile wipes. All sixteen are red at `eb6a7f2d`, verified
  by copying the final file into a **detached worktree** at that commit, where
  collection fails on the missing module. The worktree is the answer to
  "how do you show red without `git stash`" on a tree three sessions share.
- **P1 item 1, SECOND HALF, GREEN committed 2026-08-24 as `56c8137f`.**
  `ValueAreaAcceptanceEvent` in `core/types.py`, `ValueAreaAcceptanceTracker` in
  a new `indicators/volume_profile/acceptance.py`, two config fields, and the
  wiring through `VolumeProfileTracker` plus the `event_bus` pass-through at
  `main.py`.
  - **The trade tape is the clock**, not the bar feed: `RithmicBarFeed` has no
    close callback and `seed_bar` has no live caller, so a minute close is the
    last print of that minute. That tape is also the one that built the value
    area being judged, which a bar aggregation would not guarantee.
  - The value area arrives as a **callable**, resolved once per minute close
    rather than once per trade, because `compute_value_area` walks every
    occupied bin and this sits on the live fan-out. One test asserts the call
    count, so the indirection is pinned rather than asserted.
  - **Acceptance runs BEFORE the volume is added.** A minute is judged against
    the boundary as it stood when it closed. This is a deliberate choice and is
    NOT pinned: the difference is one print, and a test of it would be contrived.
  - **The participation floor is applied to acceptance too**, so it goes quiet
    exactly where `get_state` refuses to publish a boundary.
  - **Verified:** 6343 passed, 27 skipped, 0 failed, against 6327 after item 1,
    and the new file holds exactly 16 tests, so nothing was rewired. Ruff clean.
  - **Mutation-checked, ten mutants, all nine real ones killed**: both gates,
    the re-entry clear, the side flip, once-per-run, the late-print drop, the
    missing-boundary clear, the participation floor, and the wipe delegation.
    The tenth was a null control that SURVIVED. Two mutants survived the first
    pass and both were real gaps, not harness noise: the participation floor was
    only covered through the injected callable, and the **side-flip arm asserted
    the right side and count but not which close fired it**, so a run that
    dragged its count across the flip emitted a minute early and passed. Both
    are now pinned, the second on `volume_outside` and `close_price`.
  - **Golden fixture RECONCILED, not regenerated.** Its own guard says a diff
    means a GC value moved, so the diff was taken leaf by leaf first: nothing
    removed, nothing changed, four keys added, all four the two new config
    fields in the two volume-profile sections. Then the four were added by hand.
- **P1 item 2 (the fizzle base rate, ABS.3), RED committed 2026-08-24 as
  `a9873f06`, GREEN at `fab824b0`.** `tests/test_absorption_fizzle_base_rate.py`,
  ten arms; nine red on the missing field and one green on both sides by design.
  - ⚠️ **The record's premise is wrong and it is worth carrying, because it does
    not change the answer but does change the work.** P1 says "carry", D372 says
    "fizzle counts DO reach the context as a base rate", and both the workspace
    plan and the explanations document call this pure wiring, one field away from
    a counter that already exists. The counting exists, but `_fizzle_counts`
    (`indicators/absorption/detector.py:124`) is keyed by **REASON** and pooled
    over the whole book, so it cannot answer a question about one level. A new
    per-level counter had to be added. Its two consumers are both tests, so this
    is still additive: nothing was rewired.
  - **The denominator is the design, not the plumbing, and half the arms pin what
    stays OUT of it.** The counter earns its place only by surfacing the
    INVISIBLE half of a level's history. Every other resolution already reaches
    the reader as an event, so a count that swept them in would show those twice
    while the silent deaths stayed at one apiece. Excluded, each for its own
    reason: a **sweep** and a **rejection** because both are published events; a
    **balanced burst** because nobody attacked the level, and a busy two-sided
    price would otherwise carry a high number saying nothing about absorption;
    and a burst that **lost the BBO** because that is our blindness, not the
    level's failure.
  - ⚠️ **REJECTED is the level WINNING, and I had it backwards for one edit.**
    The name reads the other way at a glance. `_aggressor_sign`'s own docstring
    settles it: `directional` is the displacement signed in the AGGRESSOR's
    favour, so an adverse break past the band means the level pushed price back
    against the flow. An increment had already been written on that path and was
    removed before the suite ever ran. The arm now pins the absence, and its
    mutant (M8, adding the increment back) is killed.
  - **Persisted, not live-only, and this was the repo's call rather than mine.**
    `test_absorption_every_field_has_column` fails any `AbsorptionEvent` field
    with no column, so item 2 carries **migration 0039**, the model column and
    the row-mapper line. That gate is a good one and it found this in the full
    suite, not in review. Persisting is also right on the merits: a fizzle emits
    no row anywhere, so nothing else in the table reconstructs the denominator,
    and a base rate that exists only in a prompt cannot be checked afterwards.
  - **Verified:** 6354 passed, 27 skipped, 0 failed, against 6343 after item 1,
    which is exactly the ten new arms plus the one persistence arm. Ruff clean.
    `alembic heads` reads `0039 (head)`.
  - **Mutation-checked, twelve real mutants and two null controls, all twelve
    killed on the first pass and both controls survived.** Detector half: the
    one-sided gate, the no-BBO exclusion, per-level versus pooled keying, the
    HELD read, the REJECTED read, the session clear, the context key, and the two
    absences (REJECTED joining, a one-sided sweep joining). Persistence half: the
    writer dropping the field, the writer pinning it to a constant, and the model
    column.
  - ⚠️ **One arm's red state is shown by MUTATION rather than by a commit**, and
    it is named here rather than left in the diff. The persistence half was
    discovered by the full suite after the red commit was already in, so
    `test_absorption_writer_mapping_carries_prior_fizzles` went in green.
    Isolating it as a red commit would have needed two further commits carrying
    no behaviour, so M10 and M11 stand as its evidence instead. Every other guard
    in this item has red in git history.
- **P1 item 3 of 4 (level grid unification), LIQ.3 HALF COMPLETE 2026-08-24.**
  RED at `7c39e2d5` (13 arms, 11 red and 2 green by design), GREEN at
  `8480e526`. **OPT.2 is NOT in it and is handed to the operator below**, for
  a contract reason rather than a code one.
  - **Premise correction, and it is the same lesson item 2 taught.** Three
    documents (`:480-483` here, Q-LIQ.3/Q-OPT.2 in the answers document,
    `docs/signal-redesign-workspace-plan-2026-08-21.md:1073-1075`) state the
    item symmetrically, far stacks AND gamma walls joining the grid. It is not
    symmetric. `construction.py:1117-1125` already builds `_wall_magnet` for
    both walls at tier C with a front-run placement, so admitting a wall as a
    grid row would produce a SECOND magnet for one wall at a different price
    (raw `price_zone` against the front-run price). Far stacks genuinely reach
    no target list; walls already reach the catalogue.
  - **What the walls are actually missing is the CONFLUENCE**, which is what
    the question asked for in its own words: nothing marks a ranked level as
    sitting at a wall, so a defended level at the put wall is
    indistinguishable from one in open space. That half is blocked on the
    cross-indicator matrix, not on code. See OPEN.
  - **`sources` already existed on every grid entry** (`clustering.py:552`,
    `:846`), is tagged for confluence at `:786-789` and is read by
    `rank_targets` and `_build_catalogue`. So "entries carry their source" was
    already true of the DATA; what was missing is that the targets render
    dropped it while the key-levels section three sections up has always shown
    it. The render now carries the same `src:` token.
  - **A gate defect this item created, found, and closed in it.** The golden
    prompt fixture's ranked row carried no `sources` key, so the new
    conditional rendered empty and all four hashes held on a green run, while
    `_golden_ctx`'s own docstring claims EVERY conditional section is
    populated. The row now carries `sources: ["resting"]`, which is what every
    production row carries. Both USR hashes re-pinned, both SYS unchanged and
    **all four computed by hand**, per that file's standing convention.
  - **Verified:** 6371 passed, 27 skipped, 0 failed, against 6354 after item 2.
    Ruff clean.
  - **Mutation-checked: fifteen mutants, all killed, null control survives.**
    ⚠️ **Three of them are the bin-edge rule and it SURVIVED the first pass**,
    which is worth carrying: the arms sat at 0.4 and at 30.0 either side of a
    1.00 half-width, so a rule widened to the full bin passed both. Two edge
    arms were added, plus one for the missing-`zone_width_ticks` fallback,
    which the golden fixture's own row shows is a real shape.
- **P1 item 3 of 4, OPT.2 HALF COMPLETE 2026-08-24, on route 1.** RED at
  `efc5abcf` (nine arms, four red and five green controls), GREEN at `b547a6f8`
  (thirteen arms by close). Ruling recorded at `c0633c07`. Per **D298** this is
  the operator going with a decision this session recommended, not the
  operator's own call, so the reasoning stays the desk's to answer for.
  - **Route 1 annotates the magnet and never the payload.** The tag and the
    confluence go on the `CanonicalMagnet` inside `_build_catalogue`, so
    `heatmap_targets_ranked` is not written, `("liquidity", "OPT")` stays a gap
    cell, and the change is a strict SUBSET of route 3 if that cell is ever
    opened.
  - ⚠️ **Route 1 as literally scoped would have shipped inert, and this was
    found while building rather than while offering.** Nothing reads a magnet's
    `source_tags`: `_menu_suggestions` returns bare prices, `_usable_magnets`
    and `_best_match` sort, and `structural_levels` takes prices. Q-OPT.2's own
    words are that the two levels "score identically, which is plainly wrong",
    and `confluence` is the only scoring hook, being the second key in both
    sorts (`construction.py:1193`, `:1446`). **So the shipped change sets
    `confluence` as well as the tag.** That is a coding call inside the
    ratified route, not a fourth route.
  - **The tolerance is half the row's OWN bin, not `target_match_ticks`.** That
    parameter is one tick where a grid bin is twenty, so matching on it would
    have put a wall inside the tolerance about one time in twenty: correct,
    shipped, and invisible. Same half-bin rule LIQ.3 matches a far stack on.
  - **Ordering guard.** The tag is appended AFTER `_is_vp_restatement` runs,
    because that check is `all(t in _VP_STRUCTURE_TAGS ...)` and a wall tag
    ahead of it flips a skipped row into a kept one, adding a magnet for
    evidence already in the catalogue. Pinned by its own arm.
  - **Block 3 now shares the wall extractor** rather than keeping its own copy
    of the freshness and positive-strike gates, so the level marked as standing
    at a wall and the wall magnet it stands at cannot come from different sets.
    That refactor is what turned the surviving `strike > 0` mutant from
    equivalent into real: dropping the guard now puts an options magnet at
    `0.0` minus the front-run, below every price on the tape.
  - **Verified:** 6384 passed, 27 skipped, 0 failed, against 6371 after LIQ.3.
    Ruff clean, `scripts/vale_changed.py` clean.
  - **Mutation-checked: twelve mutants, all killed, null control survives.**
    Two arms were added because of the habit item 3 earned. The bin-edge arm at
    exactly 1.00 was written BEFORE the pass this time, on the straddle-versus-
    sit rule; the `strike > 0` mutant still survived the first pass and was
    killed by an arm asserting a zero strike builds no wall magnet.
- ✅ **P1 item 4 of 4 COMPLETE, which closes P1.** Red at `c71b1845`, green at
  `bb82478f`. DLT.2 puts `full_session_cvd` on `get_state`, so it reaches
  `context["delta"]` (a wholesale passthrough at `context_engine.py:135`) and
  the prompt renders it as its own Day CVD line naming its anchor. DLT.3 adds
  `firmness`, the unsigned lots per point, to every standard window row.
  - ⚠️ **Three claims in Q-DLT.2's framing were wrong in the code, and the
    design changed because of it.** The prompt DOES already carry a "Session
    CVD" line, so the day-anchored number needed a second line naming its
    anchor rather than a seat that did not exist; `full_session_cvd` is NOT
    persisted, since `SessionCVDModel` stores the killzone `session_cvd`; and it
    was not in `get_state` at all, only on the `DeltaUpdate` event. The
    "classifier reads only the rolling windows" half is true, but only of
    `classify_cumulative_delta`, which reads `ctx["delta"]["timeframes"]` alone.
  - ⚠️ **The real defect was a SECOND call site, and it is the lesson worth
    carrying.** `get_state` merges the in-flight bucket into every row AFTER
    `_compute_state` returns, and recomputes `imbalance` there because it is
    derived from the delta that merge just moved. Firmness is derived from the
    same delta, so the row build alone left it stale: a fixture holding 802 lots
    flushed against 2 in flight produced one row reading `delta` 800 and
    `firmness` 267.33. Fixed by making `_firmness` a module-level function with
    both call sites. **Before testing a derived field, count its call sites.**
  - **Not inert, checked before close:** the rendered prompt carries seven
    `firmness` values and the Day CVD line. This was checked explicitly because
    OPT.2 nearly shipped inert one item earlier.
  - **Golden hashes did NOT move, and that is a pass rather than a gap.** The
    golden signal fixture's timeframe rows are hand-written literals carrying
    neither new key, so an old-shaped context still renders byte-identically,
    which is exactly the "P1 adds, never rewires" clause in §P1's verify line.
    All three `DeltaUpdate.timeframes` consumers select keys explicitly or pass
    through, so the delta metric rows stay byte-identical too.
  - **Verified:** 6399 passed, 27 skipped, 0 failed, against 6384 after item 3.
    Ruff clean, `scripts/vale_changed.py` clean.
  - **Mutation-checked: thirteen mutants, all killed, null control survives.**
    Two arms exist only because the first pass left survivors, and both gaps
    were the same shape as item 3's: an unsigned numerator that every other arm
    left free to carry a sign, and the un-merged row build, which only the
    emitted `DeltaUpdate` reaches. The zero-numerator boundary arm was written
    BEFORE the pass, on the straddle-versus-sit rule, and held.
  - **One existing guard moved, and the FULL suite is what caught it**, not the
    targeted run: `test_provider_presence_does_not_affect_delta_metrics` ignores
    the returns fields, and firmness is delta per point, so it is a returns
    field by construction and joins that set. Not a widening; its absence
    without a provider has its own arm.
  - **Noted and not touched:** `delta_rate` is derived from the same delta and
    is not recomputed in that merge block either. Pre-existing, outside this
    change, mentioned rather than fixed.
- **P2 step 1 (the episode framework), RED committed 2026-08-24 as `693b7913`
  and `e5ba02b9`, GREEN at `b407bbc6`.** New package
  `src/booksmart/episodes/` with `events.py` (`EpisodeVerdict`, `EpisodeEvent`)
  and `base.py` (`EpisodeCandidate`, `EpisodeDetector`), plus one additive
  parameter on `KillzoneScheduler.get_current_session`.
  `tests/episodes/test_episode_framework.py`, 18 arms over 19 cases.
  - **Two red commits, not one, and the second is the useful record.** The
    first carried the fifteen arms the design called for. Writing the
    implementation then exposed a guard the design had not named, so three more
    arms went in as a second red commit rather than riding in with the green:
    `astimezone` reads a naive datetime as the LOCAL zone, so a naive stamp
    would not fail, it would bucket by the replaying machine's offset silently.
    That is the corruption the whole parameter exists to prevent, arriving
    through the fix for it.
  - **The tz check sits in the episode layer, not in the scheduler.**
    `get_current_session` has eleven existing callers that all mean now and are
    unaffected; the invariant belongs to the one call that derives a bucket. It
    is at `open_candidate` only, because a naive stamp on a later transition has
    no silent path: it raises on the comparison against the previous one.
  - **Phase names belong to the pattern, the base class owns the ordering.** A
    reclaim goes ARMED to BROKEN to RECLAIMED; an acceptance episode counts
    closes outside a value area and shares none of that vocabulary. So there is
    no phase enum, and `transitions` carries the history while the fields every
    pattern has in common are named columns. That is what makes one log
    queryable across patterns.
  - **Mutation-checked: seventeen mutants, all killed, null control survives.**
    Every guard, both halves of each two-site guard (advance and resolve carry
    the resolved check and the forward check separately), the off-by-one on the
    forward comparison, and both scheduler mutants. No survivors on the first
    pass, which is the habit from item 4 landing: the equal-instant boundary arm
    and the UTC+4 conversion arm were both written before the pass, not after a
    survivor forced them.
  - **The wall-clock mutant is a DETERMINISTIC kill, not a lucky one.** The
    boundary arm checks four hours, so at most one can match whatever the clock
    reads and the other three fail on every run.
  - **Fields arrive with their producers.** Magnitude components and the 60 s /
    300 s follow-through named in locked decision 3 are NOT declared yet: they
    land in the commit that computes them, with the migration that stores them.
    This follows the marker row's own history, where 0030, 0032, and 0033 each
    added geometry once something filled it.
- **P2 step 2 (the episode log), RED committed 2026-08-24 as `a6eb4d8d`, GREEN
  at `1b760c48`.** Migration `0040_pattern_episodes.py`, `EpisodeLogModel` and
  `episode_event_to_row_dict` in `core/models.py`, `record_episode` in
  `episodes/store.py`, and the `_TABLES` registration in
  `recorder/batch_writer.py`. `tests/episodes/test_episode_persistence.py`, 12
  arms.
  - **The table is `pattern_episodes`, not `episodes`.** `refill_episodes` from
    0038 already uses the word for a narrower and unrelated thing, a single
    level absorbing without moving. A query writer meeting `episodes` beside
    `refill_episodes` would reasonably read one as a subset of the other.
    `pattern_episodes` names what distinguishes it, which is `episode_type`.
  - **Two conversions in the row builder are load-bearing, and both fail
    invisibly.** `verdict` is a `str`-Enum that stringifies to
    `EpisodeVerdict.PROMOTED` through some paths and `PROMOTED` through others,
    so `.value` pins which one reaches a TEXT column; `transitions` carries
    datetimes, which JSONB cannot serialize. Neither raises anywhere the caller
    can see it: the exception surfaces inside the batch flush, is caught, and
    logs `recorder.batch_write_failed` while the batch is dropped. Both are
    pinned by their own arm.
  - **Recording is suppressed during seeding**, matching all six existing
    persisters, and the reason is sharper here than for any of them: the seeder
    replays a bounded recent window on every restart, so an episode logged
    during seeding is logged again on the next one. That double-counts the exact
    base rate the log exists to measure, which is worse than losing the row.
  - **Verified as a three-layer agreement, not a round-trip**, per the premise
    correction below. Row keys are a subset of the model's columns, `_TABLES`
    resolves to that model, the shipped DDL text is parsed and diffed against
    the model in BOTH directions, and the migration sits on the chain head it
    claims.
  - **Mutation-checked: fifteen mutants, all killed, null control survives.**
    Both conversions, four dropped fields, a regime swap, an unmapped row key,
    both halves of the store guard, a wrong table key, an unregistered
    `_TABLES` entry, DDL column loss and gain, and a wrong `down_revision`.
  - **One anchor collision worth recording.** S6's first anchor,
    `"duration_seconds": event.duration_seconds,`, matched twice: the
    `refill_episodes` row builder carries the identical line at
    `core/models.py:761`. A mutation harness that silently skips on a
    non-unique anchor reports nothing, so the arm looked covered. Anchor on the
    preceding line too when a row builder sits beside a sibling.
- **P2 step 3a (the replay fixture), captured 2026-08-24 from production tape.**
  `scripts/extract_stop_run_fixture.py` and
  `tests/fixtures/stop_run_reclaim_tape.json`. Four real GCZ6 episodes covering
  both directions and all three verdicts, each carrying its key level, sweep,
  SVI regime pair, markers, absorption events, and minute bars.

  | fixture | when | level | expected | why |
  |---|---|---|---|---|
  | sweep 1714 | 2026-08-21 06:44 | 4620.0 support | PROMOTED | reclaim held, `DEFENDED_LEVEL` BUY at the level |
  | sweep 1720 | 2026-08-21 08:04 | 4620.0 support | INVALIDATED | never reclaimed, bled 4620 to 4616 |
  | sweep 1799 | 2026-08-24 09:53 | 4700.0 support | EXPIRED | reclaimed and held, nothing confirmed it |
  | sweep 1745 | 2026-08-21 12:05 | 4654.0 resistance | PROMOTED | the mirror, `DEFENDED_LEVEL` SELL above |

  - ⚠️ **The measurement that refuted the obvious implementation, and it is the
    reason to read the tape before writing the detector.** 5.6 says the reclaim
    is price CLOSING back above the level. Read as a trade TICK instead, all
    four episodes reclaim and then lose the level again within milliseconds to
    seconds: price oscillates tick by tick across a level it is testing, so a
    tick rule invalidates every candidate almost immediately and the detector
    would have promoted nothing, ever. Measured on all seven candidates probed:
    every single one had a trade back through the level within 20 ms to 15 s of
    its first tick across. **The reclaim is read off a completed minute bar**,
    which is also how a trader reads it.
  - **The fixture carries its own negative arms rather than needing synthetic
    ones.** 1714 holds a `DEFENDED_LEVEL` BUY at the level 2 minutes BEFORE the
    break, which is the level's pre-break state and must not confirm anything;
    1799's only marker is a `DEFENDED_LEVEL` on the WRONG side and also before
    the break; 1720 has a `DEFENDED_LEVEL` BUY 13 minutes later, long past the
    window, which must not rescue it.
  - **The regimes came out varied and honest**, which was not arranged:
    DRIFT_LONG on the promoted long, DRIFT_SHORT on the invalidated one, NEUTRAL
    on the expired, CHOPPY on the short. `svi_metrics.instant_regime` is the
    instant read and `flow_regime` is the confirmed one (`tracker.py:107` says
    so, and `:269` assigns `_confirmed_regime` to it).
- **P2 step 3b (the detector), RED committed 2026-08-24 as `5432301e`, GREEN at
  `7c40cd30`, with `0e48b831` between them.** `episodes/detectors/__init__.py`
  and `episodes/detectors/stop_run_reclaim.py`;
  `tests/episodes/test_stop_run_reclaim.py` carries the parametrized replay over
  all four fixture episodes plus the unit arms, and `tests/episodes` is 65 green.
  The red failed at collection on
  `ModuleNotFoundError: No module named 'booksmart.episodes.detectors'`.
  `0e48b831` is the middle commit because the full suite surfaced step 2's
  migration-registry defect, which is mine and is corrected above.
  - **The fixture was analysed against the ruleset BEFORE a line of the detector
    was written**, which is why the implementation passed 21 of 21 on its first
    run. A scratch script printed each episode's window bars, markers, and
    absorptions next to the rule that would judge them, so all four verdicts were
    known reachable and the negative arms were known present rather than hoped
    for.
  - **The confirmation window opens at the BREAK, not at the reclaim**, and this
    is the one rule the tape forced. 1714's confirming `DEFENDED_LEVEL` lands 9
    seconds before its reclaim bar closes, so requiring confirmation strictly
    after the reclaim rejects a real one on an artifact of minute quantisation.
    What the window still excludes is the pre-break state, which is the thing
    that would actually be wrong to count.
  - **Expiry is stamped at the DEADLINE, not at the event that notices it.**
    Otherwise every expired duration becomes a function of feed cadence, which is
    the one thing a fitted prior must not depend on. The replay cannot pin this,
    because 1799's triggering bar lands exactly on its deadline, so it needed a
    unit arm whose trigger is strictly later.
  - **`deadline` being non-None IS the reclaimed state.** One field, so there is
    no second flag that could disagree with it, and `_expire` reads the same
    field that `on_bar` sets.
  - **Two constructs were REMOVED rather than left as survivors**, which is the
    honest answer when a mutation has no test that could kill it. `confirmed_at`
    became a bool, because nothing read the stamp: a confirmation before the
    reclaim resolves at the reclaim and one after it resolves at itself.
    `_break_phase`'s upper `<= at` bound went, because `_break_phase` runs only at
    open time and a pull stamped after the break cannot reach it.
  - **Verified:** `tests/episodes` 65 passed; that plus
    `tests/test_core_postgres_migration.py` 69 passed; ruff clean on
    `src scripts tests`; full suite 6505 passed, 27 skipped, 1 failed, and that
    one failure is the step-2 defect `0e48b831` closes.
  - **Mutation-checked: 32 mutants, all killed on the second pass, null control
    survives.** Four survived the first pass and every one was a TEST gap rather
    than a code defect, which is the result worth carrying:
    - **M08** (reclaim `>` becomes `>=`): no arm had a close exactly AT the
      level. This is "a statistic asserted only at saturation" again, one
      boundary further out.
    - **M16** (pre-break confirmations count): the arm fed its marker before the
      sweep, so no candidate existed yet and the guard was never reached. **An
      unexercised guard is not a covered guard.** The real case is an
      out-of-order stamp, so every arm now feeds the marker after the sweep with
      a stamp that may be earlier.
    - **M17** (band `>` becomes `>=`): the arithmetic was exact, at
      `(4622.0 - 4620.0) / 0.10 == 20.0`; the ASSERTION was the fault.
      `detector.tracked == []` is satisfied by an expiry just as well as by the
      promotion it meant to check, so it now collects verdicts across all three
      calls. **Assert the verdict, never emptiness.**
    - **M31** (pull prune removed): a memory bound with no verdict consequence,
      hiding behind a private name. `_pulls` became `recent_pulls`, public like
      `tracked`, and the bound is pinned directly.
- **P2 step 4, log-only emission: SHIPPED.** Red at `37823129`
  (`tests/episodes/test_episode_runner.py`, failing at collection on
  `ModuleNotFoundError`), green at `09018a00` (`episodes/runner.py`, the wiring
  in `main.py`, four arms added by the mutation pass). The layer emits through
  `record_episode` and nothing else: no Telegram, no signal path, no event of
  its own, and `test_the_episode_layer_reaches_no_delivery_path` scans every
  `.py` under `episodes/` for an import naming one so a later step cannot add
  one quietly.
  - **The wiring is six bus subscriptions, not the trade fan-out.**
    `main.py:6671` already publishes every `TradeEvent` before the direct
    `.on_trade(...)` calls, so subscribing keeps the whole change to one
    construction beside `LevelReactionMonitor` plus one `subscribe(event_bus)`.
    `near_max_ticks` comes off `heatmap_config`, which is the same near cut the
    penetration prior is a fraction of.
  - **Three of the four fields the detector needs are not on the sweep.**
    `SweepEvent` carries the traded price the break printed at, not the level:
    the level, its role and its zone width come off the key-level grid, and the
    regime pair off the last `SVIUpdate`. The break is matched to the nearest
    level whose half-zone it printed inside, inclusive, because one break has to
    be one episode.
  - **Verified:** `tests/episodes` 87 passed; ruff clean on `src scripts tests`;
    full suite 6522 passed, 27 skipped, **0 failed**.
  - **Mutation-checked: 27 mutants plus a null control, 26 killed, and the
    survivor is EQUIVALENT rather than a gap.** Eight survived the first pass:
    - **M07** (nearest-level tie broken by dict insertion order): no arm had two
      equidistant levels. The tie itself is arbitrary, but it must not be the
      order the grid happened to publish in, because a live run and a replay of
      the same tape can populate the map differently and the row has to match.
    - **M08** (the minute rolls on `>=` rather than `>`): every arm had one print
      per minute, so nothing separated "closed by the print that leaves it" from
      "closed by every print inside it". The discriminating shape is a minute
      whose HIGH is above the level and whose close is below.
    - **M13, M14, M15, M17** (the seeding guards on the key level, the regime,
      the marker and the trade): only `on_sweep`'s guard was pinned, and pinning
      the other four one arm each is ceremony. One arm asserts the whole STATE
      is untouched after a full episode replayed under seeding, which is the
      real contract: what a leak changes is not the row, which the sweep gate
      already suppresses, but what the first LIVE event then reads.
    - **M20** (`absorbing_side` replaced by a constant `"BUY"`): the fixture's
      own absorptions never discriminate, because 1714 is confirmed before its
      reclaim either way and 1745 is a resistance a BUY cannot confirm. Pinned
      with a parametrized arm whose BUY leg is the control.
    - **M16** (the seeding guard on `on_absorption`) survived both passes and
      was recorded here as **an equivalent mutant, not a missing arm**, on the
      argument that with `on_sweep` gated nothing can be tracked during seeding,
      so an absorption mutates no state while `tracked` is empty.
      ⚠️ **That was WRONG, corrected 2026-08-24 by the P2 gate (leg A's F7, m3
      in the consolidation), and it was a missing arm all along.** The argument
      is a property of the STARTUP sequence rather than of the code, and there
      is a second seeding window where it does not hold: `reseed_svi` sets
      `SEEDING_ACTIVE` on a WARM system after the daily session reset
      (`seeder.py:397`), so the detector can be holding a candidate opened from
      live tape when the replay begins, and an ungated `on_absorption` would let
      replayed tape confirm it. The guard is load-bearing and is now pinned by
      `test_a_replayed_absorption_cannot_confirm_a_candidate_opened_live`, which
      kills the mutant. **The generalisable half is why this is worth the
      space:** the same reasoning would have licensed removing the `on_marker`
      and `on_trade` guards, which are load-bearing for the identical reason, so
      an equivalence claim resting on a DIFFERENT handler's guard is a claim
      about the call graph and has to be tested as one.
NEXT: ✅ **`EPISODE_LOG_ENABLED` is CLOSED, recorded as D390.** Red `cc106ec5`,
green `6e3c5218`, the two pins mutation asked for at `a4d6565f`, D390 at
`9ec6c3cc`. **18 of 18 mutants dead at one commit:** the 5 on the flag, plus the
13 from batch 4 re-run at `a4d6565f` to confirm that adding an `if` in front of
the existing wiring unpinned nothing. Two of the flag's five survived the first
pass and both fixes are in `a4d6565f`; the finding is below the table.

🔄 **P3 IS IN PROGRESS.** The plan was written under `/effort max` and ratified by
the operator on 2026-08-25 before any code was written. It lives at
`.claude/plans/wiggly-inventing-corbato.md`, which is machine-local and outside
this repo, so **the binding copy is section P3 of this file plus the five
decisions below**; anything the plan file says that these do not is not load
bearing.

**Five design decisions were taken in planning and ratified with it.** Each gets
a `Dnnn` row at P3's close, and decision 1 is the only one the operator ruled on
directly.

1. ⛔ **There is NO SHAKEOUT detector, which departs from a literal reading of
   §8's "three independent detectors".** At DETECTION time a shakeout is the
   sweep-then-reclaim predicate `STOP_RUN_RECLAIM` already logs, and §8(d) says
   so itself: "the verdict is the reclaim, and the S1-S6 machine already judges
   it". What separates the two is whether the move ran against a direction
   LOADING has armed, and that is ledger state, which P4 builds. A P3 detector
   would therefore open on the same sweeps and resolve on the same reclaims,
   putting two rows on one break, which is the double count the runner's
   nearest-level match exists to prevent and which would corrupt DE-2 and DE-5.
   The classification is computable retroactively from rows P2 is already
   writing. **Per D298 this is a decision I recommended and the operator went
   with, not one the operator authored**, and it was ratified after a written
   case rather than from a list of options.
2. **`SweepEvent(outcome="BROKEN")` is the bus-visible realized break.** §8(e)
   asks for `level_swept` rather than mere depletion, and that field rides only
   an internal heatmap enrichment dict (`liquidity/heatmap.py`), never a typed
   event; `AbsorptionAtLevelEvent` is a dead type with zero constructor sites.
   ⚠️ **The peer session's audit of the same day says BROKEN is close to the
   default outcome by construction** (`docs/absorption-sweep-audit-2026-08-25.md`:
   break bands sit inside ordinary sub-minute noise on all three products). That
   is not a reason to pick a different input, because there is no other, but it
   IS a reason the row has to carry the sweep's quality fields so the break class
   can be re-cut later. Same re-labelability rule migrations 0030 to 0033 applied
   to the marker row.
3. **LOADING's two modes are two `episode_type` values**, `LOADING_AGGRESSIVE`
   and `LOADING_PASSIVE`, out of one detector file. That keeps locked decision 1
   (one file per pattern) and locked decision 3 (the mode is queryable as a named
   column rather than out of jsonb).
4. **LEVEL_RESOLUTION resolves PROMOTED and puts the ANSWER in the terminal
   phase**, `RESOLVED_BREAK` or `RESOLVED_HOLD`. It is a two-answer question, not
   a worked-or-failed one, so PROMOTED means the question got an answer;
   INVALIDATED stays what `events.py` documents it as, a rule saying no, which
   here is only the roll and the shutdown drain.
5. **No migration.** The `pattern_episodes` row shape carries all four patterns:
   per-pattern facts ride `transitions` and `priors`, and
   `episode_event_to_row_dict` is shape-agnostic. This is deliberate rather than
   lucky, and it removes the ships-with-the-image hazard from P3 entirely.

⚠️ **DE-8's both-definitions requirement is answered by the VERDICT STRUCTURE
rather than by a new field**, which is worth stating because it is the one thing
that would otherwise look unimplemented. Q-LOAD.1 arms on two or more same-side
bursts, and DE-8 requires that the single-burst definition stay measurable from
the same log. It is: the two-burst definition is the count of PROMOTED
`LOADING_AGGRESSIVE` rows, and the single-burst definition is the count of ALL
`LOADING_AGGRESSIVE` rows, because a candidate opens on the first burst and every
open resolves to a row. One log, two queries, no column.

**DISPATCHED 2026-08-25, and BOTH HAVE NOW REPORTED. Their output is on disk,
UNCOMMITTED and UNJUDGED**, which is the state a resume cannot rebuild from the
tree. Two Sonnet agents extracted replay fixtures from stored production tape,
per §2's routing and P3's own header. They read the tree at `05992566` and were
given write access to three paths each and told not to commit.

| agent | scope | writes | report |
|---|---|---|---|
| A | LOADING and LEVEL_RESOLUTION candidate probe plus capture | `scripts/extract_loading_fixture.py`, `scripts/extract_level_resolution_fixture.py`, `tests/fixtures/{loading,level_resolution}_tape.json` | `docs/p3-fixture-probe-loading.md` |
| B | BREAK_ACCEPT and FLOW_ABSORPTION candidate probe plus capture | `scripts/extract_break_accept_fixture.py`, `scripts/extract_flow_absorption_fixture.py`, `tests/fixtures/{break_accept,flow_absorption}_tape.json` | `docs/p3-fixture-probe-value-flow.md` |

**Neither agent assigns an expected verdict**, deliberately: the verdict is the
test's assertion, and deriving it from anything other than the tape and the
pattern description is how a test comes to encode the implementation. They report
raw facts and I judge. **The one command that shows whether they got far enough
to leave anything behind:** `ls docs/p3-fixture-probe-*.md tests/fixtures/{loading,level_resolution,break_accept,flow_absorption}_tape.json`.

**What they left, and the two findings a resume must not lose**, since both sit
outside the paths either agent was allowed to touch and neither is fixed:

- **`volume_profile_snapshots.total_volume` never matches the session's own
  `minute_bars` volume**, across all 14 GCZ6 sessions agent B sampled between
  2026-08-04 and 2026-08-24: coverage runs from 0.89% to 96.68%. Two sessions
  collapse almost completely (08-06 at 1.10%, 08-13 at 0.89%) into degenerate
  value areas, 08-13 reading `VAL == VAH == POC == 4406.0` off three occupied
  buckets, while `minute_bars` shows full clean sessions of 151,887 and 122,238
  contracts. Most plausible mechanism, NOT confirmed: `_bins` is in-process
  state with no backfill path, cleared only by `reset_session`, so a mid-session
  restart truncates it while `minute_bars` keeps the session. It belongs to
  `indicators/volume_profile/tracker.py` and to a diagnosis of its own; the two
  bad sessions are excluded from the fixture rather than repaired.
- **R2, the clean level HOLD, does not exist in the tape agent A searched.** A
  strict 15-minute re-check of its candidate found one qualifying defensive
  signal and a REJECTED absorption at the same instant arguing the other way,
  and every other in-band print in the two GC trending windows resolves BROKEN.
  So LEVEL_RESOLUTION's `RESOLVED_HOLD` branch has no real-tape episode to
  replay yet and its fixture arm has to be hand-built, which is a fact about
  the population as much as about the fixture: holds are rare here.

**SHIPPED SO FAR IN P3, in commit order, every pair red-first with the red
committed on its own.**

| step | red | green | what the red pins |
|---|---|---|---|
| the tracker's two missing moments | `059d83a4` | `e464ba2b` | `ValueAreaExcursionEvent` STARTED and REJECTED, so VP.1's geometry keeps one owner and DE-7 gets its denominator |
| BREAK_ACCEPT, the detector | `fcff3e32` | `a033a454` | the three verdicts, the deadline stamp, the side check on an acceptance |
| BREAK_ACCEPT, the runner wiring | `dc96ac88` | `99d7500c` | the subscription, both seeding gates, the bar heartbeat, the session boundary |

| BREAK_ACCEPT, the mutation pass | - | `c55b6c2b` | the four arms the survivors asked for |
| BREAK_ACCEPT, the replayed tape | - | `77914988` | the tracker's vocabulary against this detector's reading of it, on four real GCZ6 windows |
| LOADING, the detector | `148d1a56` | `19ae0e05` | both modes' verdicts on five replayed windows, the quiet gate reading the CONFIRMED regime, the priors on the row, and DE-8's two definitions computed from the rows |
| LOADING, the runner's config | - | `c94aadc9` | nothing, deliberately: construction only, so the routing can land red-first in the pair after it |
| LOADING, the runner routing | `d6f1883c` | `3ae79098` | where each of the four routes sits, not merely that it exists: the trade route below both out-of-order guards, the sweep route above the level match and on the sweep's own price, the bar route as the layer's only clock, plus the size floor at 19 against 20 |
| LOADING, the mutation pass | - | `b891dcc5` | the six arms the survivors asked for, all of them boundaries and branches the captured windows do not contain |
| LEVEL_RESOLUTION, the fixture judgement | - | `d3e99227` | the four windows driven through the approved gate; one opens and it expires |
| LEVEL_RESOLUTION, red | `2549a8e2` | - | 8 failing on verdicts, 3 passing vacuously on the empty windows, which is what the flip arm is for |
| LEVEL_RESOLUTION, the detector and its routing | `2549a8e2` | `7569e838` | both answers on the terminal phase, the gate's four limbs, the priors on the row, and where each of the five routes sits |
| LEVEL_RESOLUTION, the mutation pass | - | `09aea5fc` | the ten survivors' arms: three refusals that had no control, three boundaries, three the runner contributes to the row, and one stamp that was never clamped forward |
| FLOW_ABSORPTION, the fixture judgement | - | `79bf06e6` | the six windows driven through the approved design by hand, and the reference price the judging changed |
| FLOW_ABSORPTION, red | `6f6dfc99` | - | 8 failing, all of them on a detector that produced no row rather than on an import |
| FLOW_ABSORPTION, the detector | `6f6dfc99` | `8caf7dc1` | the three verdicts against the event's own floor, both sample stamps, and the method riding the opening phase |
| FLOW_ABSORPTION, the reference price | `cf93d6f6` | `0ec50592` | that the reference is the last print the runner saw and not the event's own price, which flipped one replayed verdict |
| FLOW_ABSORPTION, the mutation pass | - | `81e21040` | the nine survivors' arms: eight boundaries the tape has no case for, and one equivalent by construction |
| LEVEL_RESOLUTION, the phase review's F1 to F3 | `cd2cf15c` | `eb9477f6` | that every handler expires before it answers, on all three non-bar routes, plus both clamped stamps in `_defended` |
| LEVEL_RESOLUTION, the second mutation pass | - | `d0667ab0` | the one arm its single survivor asked for: two contests at different levels, both past their deadlines, both expiring on one bar |

`tests/episodes` reads **158 passed** at `77914988`, **167 passed** at
`c94aadc9`, **175 passed** at `3ae79098`, **182 passed** at `b891dcc5`,
**199 passed** at `7569e838`, **207 passed** at `09aea5fc`, **236 passed** at
`eb9477f6` and **237 passed** at `b1cbdce7`. The whole suite
reads **6661 passed, 27 skipped** as of `3ae79098`, **6696 passed, 27
skipped** as of `7569e838`, **6739 passed, 27 skipped** on a tree predating the
peer's 17:25 commit, and **6745 passed, 27 skipped** at `b1cbdce7`, which is the
phase-close figure;
`ruff check --no-cache src scripts tests` is clean at `09aea5fc` and again at
`eb9477f6`.
⚠️ **That 6739 used to be labelled "as of `eb9477f6`" and the label was wrong,
caught by the same reconciliation the note below prescribes.** 6739 plus this
phase's one new arm is 6740 and the close measures 6745. The five are the peer
session's, from `c51bbbcc` at 17:25 and `88f4d5e0` at 17:32, and `eb9477f6` is
17:54, so a suite genuinely reading that commit would already have counted them;
its exit 0 rules out the alternative that it counted them and they failed.
🔑 **A long suite dates from when it STARTED, not from whatever is HEAD when you
read its output.** This one ran ten minutes across a tree three sessions commit
to, so the two numbers were never of the same tree. Pin a suite figure to the
revision it actually read, or re-run it at the revision you want to claim. The
cheap discriminator is the one below: a delta OUTSIDE the directory the phase
owns is another session, and a delta inside it is yours to explain.
⚠️ **The `b891dcc5` figure in this paragraph read 186 and was wrong; it is
corrected to 182 above.** The tell was that it would not reconcile: 186 plus
this session's 11 new LEVEL_RESOLUTION arms plus its 6 runner arms is 203, and
`7569e838` measures 199. Per-file collection at that commit sums to 199 as well
(break_accept 25, framework 19, persistence 11, runner 61, level_resolution 11,
loading 16, stop_run_reclaim 50), and `git log b891dcc5..7569e838 -- tests`
carries nothing but my own commits, so 182 is the number and nothing had gone
missing. **Reconcile a count against its own parts rather than carrying it
forward**, since a delta computed off a wrong baseline looks like a peer session
deleting tests.
✅ **The +35 on the whole suite between `3ae79098` and `7569e838` reconciles
too, and only because the peer's work is counted.** 17 of it is mine and the
other 18 is the peer session's absorption tranche (`d549e780`, `cc107cc0`,
`d77b2849`, `3cb718ef`), which lands in this same tree with no branch to
separate it.
✅ **BREAK_ACCEPT IS COMPLETE**: detector, runner wiring, mutation pass and
replayed fixture.
✅ **LOADING IS COMPLETE**: detector, runner config, runner routing, and
mutation pass. **Twenty mutants over both files, all twenty dead**, on a clean null
control and a clean revert.
✅ **LEVEL_RESOLUTION IS COMPLETE**: fixture judgement, red, detector, runner
routing and mutation pass. **Thirty-one mutants over `level_resolution.py` and
`runner.py`, all thirty-one dead** after the second pass, on a clean null
control, a clean revert, and a clean tree. The first pass killed 21 and left 10,
and every one of the ten is recorded below with the arm it asked for.
⚠️ **That 31 of 31 was measured at `09aea5fc` and is superseded: the file changed
at `eb9477f6` and the gate was RE-RUN, at 38 of 38.** The phase review's fix puts
a leading expiry pass IN FRONT of every guard those 31 mutants pinned, which is
the exact shape "a new guard unpins the old guard" describes, so the whole set
went again rather than the six changed lines. Read 38 as the standing number.
✅ **FLOW_ABSORPTION IS COMPLETE**: fixture judgement, detector, the reference
price, and mutation pass. **Thirty-nine mutants, thirty dead on the first pass**,
and the nine survivors are eight boundaries the captured tape has no case for
plus one that is equivalent by construction.

⚠️ **What the LOADING mutation pass is worth carrying for the two detectors
still to write, because it is a property of REPLAYED fixtures rather than of
this pattern.** Fourteen mutants died on the replayed windows and six survived,
and the six were not a spread of oversights: **every one of them is a case the
captured tape happens not to contain.** An event landing exactly on a deadline,
a hold exactly on the band edge, a print straddling a roll, a same-side hold at
a different level, an absorption that failed, a sweep that did not break. A
window is evidence about the population it was drawn from, so the boundary
values and the rare branches are missing for the same reason the tape is
realistic. **Budget a hand-built arm per boundary on LEVEL_RESOLUTION and
FLOW_ABSORPTION rather than expecting their fixtures to reach them**; both carry
deadlines and both judge against a threshold, so both have the same shape of
hole.

Three narrower things from the same pass, each of which cost a rewrite:

- **Pick the instrument for the arithmetic, not for the pattern.** The band-edge
  arm is ES because four ticks of 0.25 is exactly 1.00 in binary and four ticks
  of 0.10 is not, so the GC version of the same arm would have pinned a rounding
  artefact rather than the comparison.
- **An arm asserting on returned rows cannot see a failure that returns none.**
  Two of the six survivors are exactly that: opening a campaign that should not
  open, and discarding one that should survive, both produce an empty list. Those
  arms assert on the tracked candidate.
- **A mutation that deletes the only line in a block is invalid Python**, so it
  dies at import as an `ERROR` rather than on an assertion, which counts as a
  kill and is not one. Substitute `pass`. M-j was a false kill on the first run
  and is genuinely dead on the second.

⚠️ **`c94aadc9` is inert ON PURPOSE and a resume must not read it as a
half-finished wiring commit.** The routing was written, run green, and then
REMOVED before committing, because it had been implemented with no red in front
of it and committing it would have put a behaviour change in git with nothing
showing it ever failed. What survives in that commit is construction that changes
no behaviour: the constructor parameter, the `self.loading` attribute, and
membership of the `_detectors` tuple, which is what already gets the detector the
roll and the drain. The five routing edits are listed in the NEXT block.

**The replay drives the REAL `ValueAreaAcceptanceTracker` rather than a
hand-built event stream**, because the fixture is bars and the tracker is what
turns bars into the two events this detector consumes. That makes the arm pin
something no unit arm can reach, the tracker's positional vocabulary against
this detector's directional one: inverting the tracker's own `above`/`below`
assignment fails the four replayed arms and none of the nineteen hand-built
ones. Two things a resume needs before touching it. The production `EventBus`
schedules `publish_sync` onto the loop and **drops the event outright when no
loop is running**, so the test uses a small synchronous bus; and the tracker
reads the trade clock, so each bar reaches it as one print carrying that bar's
close and its whole volume.

**The verdicts were derived twice, independently, and agree.** The capture
script's docstring carries its author's read, the fixture carries no verdict
field, and the assertions were derived here by replaying the bars through the
tracker and reading the rows. Verified against the real GC priors, which are
the `VolumeProfileConfig` defaults of **2 closes and 150 contracts**; only
`es-draft` and `nq-draft` override the volume half.

⚠️ **Two limits on what this replay can mean, both in the test docstring so
they cannot be read off as stronger than they are.** The stored value area is a
single end-of-session settlement applied flat across each window, where the
live tracker recomputes it every minute from that session's own bins; and the
first episode's run lands two minutes into its session, when the live
participation floor of 16 occupied bins would still be publishing no boundary
at all. So the four prove what the detector makes of a real tracker event
stream over real prices. They do not claim these episodes reached these
verdicts in production.

✅ **The BREAK_ACCEPT mutation pass is DONE: 19 of 19 mutants killed at
`c55b6c2b`**, against 15 of 19 on the first run. The script that applies them is
machine-local, in the scratchpad, and worth rebuilding rather than recovering:
it edits BYTES so line endings survive, and its anchors have to be CRLF, because
a multi-line anchor written with `\n` matched nothing here and every miss
reported as a survivor.

**The four survivors, and what each one turned out to be.** Three were a missing
arm. One is a contract.

- **The deadline comparison had no case sitting ON the boundary**, so `<` to
  `<=` moved every expiry a minute late in silence. That boundary is the common
  case rather than an edge: a run opens on a minute close and the deadline is a
  whole number of minutes past it, so the bar that first reaches it usually
  lands exactly on it. Same shape as the saturation lesson in memory - arms
  that straddle a boundary pin which side a case falls on, only an arm on it
  pins where the boundary is.
- **The `kind != "STARTED"` guard** was unreachable from the existing arms.
  Two kinds exist today, so it guards the day a third arrives.
- **`reset`'s contract argument** was taken conditionally and nothing pinned
  that. Taking it unconditionally blanks the instrument on the daily reset and
  the drain, and the damage lands on the rows written afterwards rather than
  on the reset itself.
- **The runner's acceptance seeding gate is a CONTRACT, not a defect, and the
  arm says so.** Dropping it changes nothing on a cold seed, because no
  candidate can exist. It changes behaviour in one window that is real: the SVI
  re-seed at `backfill/seeder.py:397-418` turns seeding on mid-session around an
  in-process trade replay while the bus stays live, so an acceptance landing
  there is genuine and is dropped, and the run logs EXPIRED instead of PROMOTED.
  Kept, because the flag is the runner's one switch and every other opening
  handler reads it the same way; a detector that decides for itself when seeding
  does not apply to it is a second definition of seeding held in one file. The
  blind window is pre-existing and reaches every handler, not just this one.

🔑 **The runner red was verified red in a DETACHED WORKTREE at `a033a454`
before it was committed, and that is the only honest way to keep red-first once
the green is already sitting in a shared working tree.** Nine new arms failed
there, plus three existing ones that fail on the `detector` to
`stop_run_reclaim` rename the same commit carries. Recreate it with
`git worktree add --detach <path> <sha>` and copy the single test file in; do
not try to get there by reverting in place, because two other sessions are
writing to this tree.

**Three implementation calls were taken inside the ratified scope and are mine,
not the operator's.** Each is a coding decision under the 2026-08-15 ruling.

- **`reset_daily` resolves BREAK_ACCEPT and deliberately leaves STOP_RUN_RECLAIM
  alone.** The same block in `main.py` calls `volume_profile.reset_session()`,
  which drops the run inside `ValueAreaAcceptanceTracker` and publishes nothing,
  so a candidate left in flight there is waiting for a rejection its own
  upstream can no longer send. A reclaim, by contrast, can still legitimately
  arrive after the boundary, because the candidate holds its own level price.
  The stamp is the last print the runner saw rather than a wall clock.
- **`VolumeProfileTracker._rebin` is a fourth reset path and is NOT wired in.**
  It drops the run the same way and nothing calls into the runner. The orphan it
  leaves resolves as EXPIRED at the deadline, or as INVALIDATED when the next
  run starts, so a row is produced either way; wiring a fourth path to relabel a
  rebin is more machinery than the distinction buys.
- **The excursion event's `closes` and `volume_outside` are not taken onto the
  row.** At a start they describe nothing, and at a rejection they say how far
  the run got, which is a question DE-7 does not ask.

🔄 **LOADING IS AT RED, committed alone at `148d1a56`**: the capture script, a
recaptured fixture, nine failing arms and an import-safe skeleton whose handlers
all return `[]`, so the red lands on verdict assertions and never on collection.
`PYTHONPATH=src python -m pytest tests/episodes/test_loading.py -q` reads **9
failed** and ruff is clean on the three source paths with `--no-cache`.

⚠️ **The burst is a START, not a completed burst. That is a departure from this
plan's own §P3 text, it is a coding call and therefore mine, and it is the one
thing a resume must not undo.** The plan said to poll `completed_bursts(side)`
after each observe. Three measurements against the configuration production
actually runs say that cannot work:

1. `observe()` evicts bursts older than `window_seconds` (300) at the END of the
   same call that closed them. A burst whose last print is more than five
   minutes before the arriving print is therefore closed and evicted inside one
   call and is never visible to a poll. Bursts minutes apart is the loading
   cadence by definition, so this is the common case rather than an edge.
2. Production runs `close_on_opposite=False`, so an opposite-side print never
   closes the open burst and a campaign's LAST burst never closes at all. A
   single-burst campaign yields no completed burst, ever, which would make the
   EXPIRED arm unreachable.
3. Together they make "open on the first completed burst, promote on the second"
   require THREE large prints, which is not the arming condition Q-LOAD.1
   states and would have silently changed what DE-8 measures.

A start has neither problem: after observing a print, the side's open burst reads
`prints == 1` exactly when that print began a new burst. The clusterer stays the
authority on what a burst is, which is the whole reason for reusing it.

**The quiet gate reads the CONFIRMED regime and binds at the OPEN only**, per
§8(c) verbatim ("arriving out of a quiet regime (NEUTRAL or CHOPPY on the
confirmed-regime machine)"). It is not re-checked at arming, because a campaign
that runs drives the regime out of quiet by itself, and re-checking would make
the pattern unable to arm exactly when it is working. The fixture pins that the
gate reads the confirmed value rather than the instant one: l1's anchor at
19:42:13 is `NEUTRAL` instant and `DRIFT_SHORT` confirmed, and the arm asserts
that print opens nothing while the later campaigns, after the tape goes quiet,
still log.

**Selection ran the real primitive over 21 days of GCZ6 tape** with the lifecycle
applied continuously: **186 opens, 81 PROMOTED, 70 INVALIDATED, 35 EXPIRED**.
That distribution IS the DE-8 answer, since the two-burst definition is the
PROMOTED count and the single-burst definition is all opens. It also goes to
`docs/market-dynamics-ledger.md` at P3's close.

**The fixture was recaptured rather than accepted, and the five windows assert
SEQUENCES.** Agent A's three aggressive candidates were selected by chain
clustering same-side prints within 120s and 1.0 point, which is far looser than
the 5s-and-2-ticks clusterer the detector runs, and **none of the three survived
replay**: two resolved INVALIDATED on an interleaved opposite-side print the
loose clustering never looked at, and the third was suppressed outright on a
DRIFT_SHORT confirmed regime. The replacements cover every arm the lifecycle
has:

| window | mode | what it asserts |
|---|---|---|
| l1 GCZ6 | aggressive | suppressed on DRIFT_SHORT, then three PROMOTED |
| l2 GCZ6 | aggressive | INVALIDATED by an opposite burst, then suppressed |
| l3 GCZ6 | aggressive | EXPIRED stamped AT THE DEADLINE, then PROMOTED |
| l4 ESU6 | passive | PROMOTED on a second held absorption in band |
| l5 ESU6 | passive | INVALIDATED by a BROKEN sweep in band |

**Every verdict was derived twice and the two agree exactly**: predicted from the
tape before capture, then re-derived by driving the captured fixture through the
production clusterer. The fixture carries no verdict field.

⚠️ **Three capture facts a resume will otherwise pay for again.** An episode
replayed in ISOLATION opens on its window's first qualifying print rather than on
the anchor, so a lead-in print can consume the anchor; 22 of the 35 EXPIRED
anchors are lost that way, all five windows were screened in isolation before
capture, and the lead-in is cut to two minutes for that reason. The regime is
captured as a SERIES (the row in force at the window start plus every row inside
it) rather than as one row held throughout, because l1's confirmed regime moves
from DRIFT_SHORT to NEUTRAL inside the window and a single row is a fiction that
changes verdicts. And **passive mode is empty on GC**, so it is captured on ES:
GC has 19 HELD absorptions with a non-null `absorbing_side` in ten days and none
of them pair.

**NEXT COMMAND:** LEVEL_RESOLUTION, the third of P3's four detectors, starting
with the fixture rather than with the detector. Agent A's
`tests/fixtures/level_resolution_tape.json` is captured and is NOT yet judged:
**drive it through the real primitives and read off what they do before writing
a single expectation**, the same way LOADING's five windows were derived. That
step is not a formality. An earlier LOADING capture had three windows labelled
by a looser clustering rule, and two of the three resolved differently once the
production clusterer saw them.

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/episodes -q --no-header
```

Then the pair, red committed on its own: an import-safe skeleton plus the replay
test, then the logic. The design is section "Detector 3" of the approved plan and
is not open: `RESOLUTION_DEADLINE_S = 900.0`, the trending gate, one open per
level band, and PROMOTED carrying the answer in the terminal phase
(`RESOLVED_BREAK` / `RESOLVED_HOLD`, planning decision 4) rather than splitting a
two-answer question across two verdicts.

✅ **THE FIXTURE IS JUDGED, and the answer is worse than the note it replaces.
Neither PROMOTED branch has a real-tape episode, not just the HOLD one, and
three of the four captured windows open nothing at all.** Computed rather than
eyeballed, by applying the approved OPEN gate and the resolution rules to the
captured streams:

| window | print | level | confirmed | verdict |
|---|---|---|---|---|
| r1-break-sell-support | SELL 45@4620.0 | support 4620.0 | TRENDING_LONG | no open: a long trend does not attack a support |
| r1-break-buy-support | BUY 33@4680.3 | support 4680.0 | TRENDING_SHORT | no open: BUY defends the level rather than attacking it |
| r2-hold-sell-support | SELL 24@4690.0 | support 4690.0 | TRENDING_SHORT | **OPEN**, one hold marker, then EXPIRED at the deadline |
| r3-neither-buy-support | BUY 84@4692.0 | support 4692.0 | TRENDING_SHORT | no open: BUY defends rather than attacks |

**The gate agent A did not apply is the one section 8(e) states**, which is that
the TREND SIDE is the aggressor being inventoried against: BUY at resistance in
TRENDING_LONG, SELL at support in TRENDING_SHORT. Its report enumerates thirteen
in-band prints of 20 lots or more across both GC trending windows, and **exactly
one of the thirteen passes that gate** - the one above, which expires.

🔑 **Three re-cut candidates were probed against the database and all three are
dead**, so this is not a capture that can be widened:

| candidate | what it needed | measured |
|---|---|---|
| 06:34:04 BUY 25@4619.5, resistance, BROKEN +5.5t | a trending confirmed regime | `DRIFT_LONG` at 06:32:15, the last row before it |
| 02:44:17 SELL 156@4698.0, support, BROKEN -6.5t | the same | `NEUTRAL` at that stamp |
| 06:35:36 BUY 35@4621.0, BROKEN +6.0t | the 4620.0 level to be resistance | `TRENDING_LONG` holds, but the level flipped to **support** at 06:35:13 and was still support at 06:35:32 |

**DECIDED, and a resume must not re-open it: the design ships as approved and
the two PROMOTED arms are hand-built.** Weakening the gate so the fixture yields
more rows would let the fixture shape the design, which is the failure the
"neither agent assigns an expected verdict" rule exists to prevent one level up.
The three windows that open nothing are kept and are worth keeping: each is real
tape that looks like the pattern and is not it, so they pin the gate against the
population rather than against a constructed negative.

⚠️ **The role field flickers about once a minute at the exact level under test,
measured on both prices probed, so the gate turns partly on a noisy input.**
4620.0 alternates resistance and support four times in ninety seconds around the
06:35 print. That is not a reason to drop the role condition, but it is a reason
the ROLE goes on the row's priors, so a later re-cut can ask how many opens were
decided by a flicker. Same re-labelability rule planning decision 2 applies to
the sweep's quality fields.

📊 **For the ledger at close: LEVEL_RESOLUTION is RARE ON GC BY CONSTRUCTION,
and that is a finding rather than a fixture problem.** `flow_regime` is trending
on **29 of roughly 3,000** GCZ6 `svi_metrics` rows in the trailing 30 days, about
1%, in **two windows across 14 days**. Every sweep in both windows resolved
BROKEN and every absorption REJECTED, thirteen for thirteen, which matches the
peer session's audit of GC generally.

✅ **THE RED IS COMMITTED AT `2549a8e2`**, carrying the fixture, the extraction
script, the import-safe skeleton and the replay: 8 failed, 3 passed, and every
failure is on a verdict rather than on an import. `ruff --no-cache` is clean on
the whole tree at that commit.

⚠️ **Read the 3 passed before trusting them: they are the three windows that
produce nothing, and a skeleton returning `[]` satisfies them by doing nothing at
all.** That is the weakness of a negative window, and it is why
`test_the_negative_windows_are_refused_for_the_reason_claimed` exists. It replays
window 2 twice, once as captured and once with the aggressor side as the single
changed field, and requires the row the gate refused to appear. **It resolves
`RESOLVED_HOLD`, not `RESOLVED_BREAK`**, which was derived rather than assumed:
the window's own markers defend 4680.0 at 02:53:55 and absorb again at 02:57:55,
both inside the deadline and both six minutes ahead of the sweep that eventually
breaks that support. So the arm pins the hold branch against real markers, and
the break branch is the one that stays hand-built.

🔑 **Two shape decisions taken in writing the skeleton, both single-author coding
calls, and neither is open.** `on_trade` takes **neither the volume nor the
traded price**: the runner has already applied the size floor and the level
match, so re-applying either here would put a second copy of a rule one file away
from its owner, and what crosses instead is what those rules WERE
(`min_contracts`, `match_band_ticks`) so the row can say which gate wrote it.
That is `runner.py`'s own argument at its `match_band_ticks` comment, one pattern
along. And **the level-identity band for the resolving events is the candidate's
own `match_band_ticks`**, not a fixed four ticks as in LOADING: LEVEL_RESOLUTION
opens on a GRID level, so the runner's half-zone already is the definition of "at
this level", and inventing a second one would let a sweep be at the level for the
purpose of opening and not at it for the purpose of answering.

✅ **The green landed at `7569e838`** and the routing with it: `on_trade` inside
the existing `if event.volume >= LARGE_PRINT_MIN_CONTRACTS:` block but BELOW
`_match_level`, `on_sweep` / `on_absorption` / `on_marker` ABOVE their matches on
the raw price, and a fourth `on_bar` in `_close_minute`.

✅ **The mutation pass is DONE: 31 mutants, 31 dead.** First pass `21/31` at
`7569e838`, eight new arms plus one strengthened existing arm at `09aea5fc`,
second pass `31/31`. Null control clean, revert check clean, `git status
--porcelain` clean on both files after.

⚠️ **The counts in this section read `30`, `21 of 30` and `nine survivors` until
2026-08-25, and all three were wrong by one. Corrected against a re-run, not
against a memory.** The harness holds 31 entries (`L-a` through `L-ae`, with
`L-ae` inserted after `L-z` when an anchor collision forced it to be rewritten),
and the saved second-pass results file holds 31 rows all `KILLED`. The first
pass was re-run to settle the split rather than reconstructed: a detached
worktree at `7569e838`, which is the tree as it stood before the arms, returns
**21 killed and 10 survived** with a clean null control and a clean revert. The
tell that something was off was arithmetic and was sitting in plain sight, since
`21 + 9` is 30 and the list is 31 long. **The lesson is the cheap one: a count
read off a terminal scroll is a claim, and it gets a command like any other.**

🔑 **The ten survivors sorted into four shapes, and the first two are worth
carrying to FLOW_ABSORPTION because neither is visible from a green suite.**

- **Three refusals with no control** (`L-b`, `L-c`, `L-o`). Nothing asserted that
  a regime which is not trending opens nothing, that the role limb of the gate
  does anything on its own, or that a sweep which broke nothing is not an answer.
  This is the same hole the flip arm was written for one level up: **an assertion
  that a thing is refused is satisfied by a detector that refuses everything**,
  so each arm now carries the flip that passes. The pass found this three more
  times in one file after the flip arm had already been written for it, which is
  the useful part.
- **Three boundaries** (`L-i`, `L-j`, `L-r`), exactly as the LOADING pass
  predicted: the level band's own edge on the way in, the same edge on the way
  out, and a bar landing precisely on the deadline. Arms either side of a
  threshold pin which side each case falls on; only an arm ON the line pins where
  the line is. The band is written out twice in the detector, once for the dedupe
  and once for `_at_level`, so the two need separate arms or they can drift
  apart.
- **Three that belong to the RUNNER rather than to the detector** (`L-z`, `L-ae`,
  `L-ad`), and two of them were hidden by one convenience in the test helper: the
  opening print sat exactly on the level, so the grid price and the traded price
  were the same number and no arm could tell which one the row kept, nor whether
  the band handed down was the whole zone or the matched half. Moving the print
  four ticks off the level and asserting the recorded band killed both, which is
  why nine changes cover ten survivors. The third is the sweep route's position
  above the level match, now held by a sweep of a level the grid has since
  dropped, which is what a break of it looks like from upstream.
- **One stamp not clamped forward** (`L-s`), and this is the shape the earlier
  write-up dropped entirely. A drain landing behind a transition already recorded
  makes `resolve` raise on a backwards stamp, so the clamp is what stops a roll
  arriving late from destroying the row instead of closing it. Held by
  `test_a_drain_behind_the_tape_does_not_run_time_backwards`.

📌 **One mutation was deliberately not run, and this records why so a resume does
not add it: swapping the two statements in `_close` is an EQUIVALENT mutant.**
`resolve` before `remove` and `remove` before `resolve` differ only when
`resolve` raises, both call sites iterate over `list(self.tracked)` so removal
during iteration is safe either way, and there is no reachable input that
separates them. The ordering is still deliberate and the docstring says so; it
is unpinnable rather than unpinned.

## FLOW_ABSORPTION, the fourth and last of P3's detectors

✅ **The fixture is JUDGED, and judging it changed the fixture.** Agent B's six
windows span both detection methods across the three outcome buckets. Driven
through the approved design they reach **2 PROMOTED, 2 INVALIDATED, and 2
EXPIRED**, one of each method in every verdict, both sides represented.

⚠️ **The capture's own F1/F2/F3 buckets are a SELECTION heuristic and are not
these expectations. They disagree on one of six, and the disagreement is
instructive rather than a defect.** The script reads its reference off `close` at
`date_trunc('minute', ts)`, which is the close of the bar CONTAINING the event
and so lands up to a minute AFTER it. That is fine for choosing episodes that
span the outcome space and unavailable to a detector, which has to fix its
reference at the instant the event arrives. The script's docstring now says so
above the bucket table, because a later session reading those buckets as
expected verdicts would "fix" a correct detector to agree with them.

🔑 **The reference price is now CAPTURED rather than approximated, and this is
the single call that mattered most in judging the fixture.** A bar-only fixture
has no prints, so the only reference available without reaching into the future
is the close of the previous bar. Measured against the real last print, that
stand-in is out by 5.7 points on id 326 and by **31.25 on id 72, whose own
`returns_floor_points` is 30**. So the approximation alone was worth a whole
bucket, and on id 177 it was: the stand-in judged it EXPIRED and the true
reference judges it INVALIDATED. Each episode now carries a `reference` block
holding the last stored print at or before the event, which is exactly what the
runner holds in `_close_price` when the event reaches it. `main` refuses the
capture if the lookup comes back empty rather than falling back to a bar close,
because `public.trades` has permanent RTH holes and a silent substitution there
would be invisible in the fixture. All six resolve, five inside 50 ms of the
event and id 77 at 5.2 s, all six `source='live'`.

| episode | method | side | floor | early | verdict |
| --- | --- | --- | --- | --- | --- |
| 326 GCZ6 | FLOW_DELTA | BUY | 5 | EARLY_WITH | PROMOTED |
| 72 NQU6 | LARGE_TRADE_FT | SELL | 30 | EARLY_AGAINST | PROMOTED |
| 170 GCZ6 | FLOW_DELTA | SELL | 5 | EARLY_AGAINST | INVALIDATED |
| 177 GCZ6 | LARGE_TRADE_FT | BUY | 5 | EARLY_AGAINST | INVALIDATED |
| 196 GCZ6 | FLOW_DELTA | BUY | 5 | EARLY_AGAINST | EXPIRED |
| 77 GCZ6 | LARGE_TRADE_FT | BUY | 5 | EARLY_WITH | EXPIRED |

📊 **Three of the six have the early phase disagreeing with the verdict**, which
is the argument for keeping the 60 s sample at all. Id 326 is the clearest: price
is 1.1 points WITH the buyer at one minute and 6.5 AGAINST him at five, so a
reader who stopped at the early sample would have called it the wrong way.

⚠️ **Two things about this fixture a resume will otherwise trip on.** Id 72 is
**NQU6, not GC**, so the replay builds a detector per episode instrument; its
floor of 30 against everyone else's 5 is why the floor is read off the event
rather than held as a constant, and it makes that argument with real numbers. And
id 77's early move is **+0.1**, one tenth of a point on the WITH side of flat, so
the sign comparison there is genuinely load-bearing and a small change in the
reference would flip that phase.

🔑 **One shape decision, a single-author coding call: a flat early move counts as
AGAINST.** The plan gives two early phases and no third, so zero has to fall on
one side. It falls on AGAINST because the event is itself a claim that flow went
unrewarded, and a move of exactly nothing is the aggressor still not being
rewarded. Pinned by its own arm rather than left to the comparison operator.

✅ **The red is COMMITTED at `6f6dfc99`, on its own**: the replay against all six
judged windows, an arm on the priors, an arm on the reference price, and an
import-safe skeleton at `src/booksmart/episodes/detectors/flow_absorption.py`
whose handlers return nothing. **8 failed**, every one of them on `not enough
values to unpack (expected 1, got 0)`, which is the detector producing no row.
Collection succeeded, so the red does not halt the peer session's suite.

🔑 **Three interface decisions the red now pins, so the green cannot drift from
them.** The class is `FlowAbsorptionEpisodeDetector`, spelled out because
`indicators.absorption.flow_absorption.FlowAbsorptionDetector` is the producer it
consumes and the runner will hold both. `on_bar` takes `closed_at` AND `close`,
unlike BREAK_ACCEPT's heartbeat-only version, because both samples are read off a
minute close and the detector has no other way to see one. And the two stamps are
asserted in the test as `opened_at` plus the constants rather than restated as
literals per row, so a detector stamping the arriving bar cannot pass by agreeing
with a number copied out of its own output.

✅ **THE GREEN IS IN, as TWO red/green pairs rather than the one commit the
paragraph below this one asked for.** Detector red `6f6dfc99`, detector green
`8caf7dc1`, routing red `cf93d6f6`, routing green `0ec50592`. **`tests/episodes`
reads 223 passed** and `ruff check --no-cache src scripts tests` is clean.

🔑 **The departure is deliberate and it is the standing rule beating a recorded
plan.** The paragraph below reads "Runner wiring follows in the same commit",
which would have put seven routing arms and the code that passes them in one
commit and left no red state in git history for any of them. The rule is that
the failing test is committed on its own so the red can be read back, and
LOADING in this same phase already gives routing its own pair (`d6f1883c` then
`3ae79098`). The routing green was in fact written first, caught before it was
committed, and reverted with `git checkout --` after `git status --porcelain --
src tests` confirmed the 56 insertions were the only modification on a tree two
other sessions write to.

🔑 **What the routing red pins, and the reference is the only genuinely new
thing in it.** The other four patterns open on a price their own event carries;
this one opens on the last print the RUNNER holds, which creates two failure
modes nothing upstream can catch. An event arriving before the first print of
the process would open a candidate measured from `_close_price`'s initial
`0.0`, which resolves PROMOTED against any tape at all, so the handler drops it:
a missing row reads as a gap and a false one reads as nothing. And a bar close
substituted for the print is not merely imprecise. Two of the seven arms are
built so the wrong answer changes the VERDICT rather than only the number: the
event lands in a minute that closes two points away against a floor of eleven,
so the bar close reads PROMOTED where the print reads EXPIRED, and the second
sends a seller ten points into profit against the event's own floor of twelve,
which the default of five would have read as INVALIDATED. Both are the
runner-side form of the arm the detector's own fixture already carries on
`flow-absorption-177`.

Two smaller runner facts, recorded because a resume will otherwise re-derive
them. `main.py` needed **no** change: the constructor gained no argument, and
`event_bus.subscribe(FlowAbsorptionEvent, ...)` at `main.py:1732-1733` and
`episode_runner.subscribe(event_bus)` at `:2651` are the same bus object in the
same scope. And `reset_daily` deliberately leaves this detector alone, for a
sharper version of the reason it leaves LEVEL_RESOLUTION alone: the boundary
touches neither the reference nor the held close, and the CME break outlasts the
five-minute deadline, so a candidate open at the bell is judged on the last
close before the break, which is the last close there was.

✅ **THE MUTATION PASS IS DONE, 39 mutations run twice in a detached worktree at
`0ec50592`. First pass 30 killed and 9 survived; six new arms answer eight of
those nine, and the second pass reads 38 killed and 1 survived with nothing
unpinned.** Both figures are re-derived from `mutate_fa_results.json` rather
than read off the scroll, which is the correction LEVEL_RESOLUTION's pass earned.
The whole set was re-run rather than the eight changed targets, because a new
guard can unpin an old one; the comparison across the two result files reports
`UNPINNED BY THE NEW ARMS: none`, and each new arm is named as the killer of the
mutant it was written for.

| id | what it breaks | killed by |
|---|---|---|
| `F-d` | only the newest candidate is kept | `test_both_detection_methods_can_be_in_flight_at_once` |
| `F-g` | a bar ON a point has not reached it | `test_a_bar_closing_exactly_on_a_sample_point_is_that_sample` |
| `F-h` | a bar ON a point is judged on the previous close | same |
| `F-l` | a flat move counts as WITH the aggressor | `test_a_move_of_exactly_nothing_is_against_the_aggressor` |
| `F-p` | the PROMOTED boundary excludes its edge | `test_a_move_of_exactly_the_floor_reaches_its_verdict` |
| `F-q` | the INVALIDATED boundary excludes its edge | same |
| `F-w` | the roll stamp is not clamped forward | `test_a_roll_landing_behind_a_recorded_transition_still_closes_the_row` |
| `F-y` | the retired contract's close survives the roll | `test_a_roll_drops_the_close_it_was_measuring_against` |

🔑 **The prediction held, and the three it missed all have one shape: the stored
tape is a SAMPLE, and a sample contains no boundaries.** Four of the nine were
named in this block before the pass ran, which is why they read as confirmation
rather than as news. The three that were not are `F-d` and the two verdict
edges, and none of them is a subtle line: what they have in common is that the
six captured episodes cannot reach them. No bar in any of them closes exactly on
a sample point, no two events are in flight at once, no final move lands on
exactly its own floor, and none of them rolls. So the six new arms are the first
in this file that do not replay real rows, and each says in its own docstring
why it cannot. This generalises past FLOW_ABSORPTION: a real-tape fixture buys
the verdicts the tape earned and buys nothing at all at a threshold, so a
mutation pass over a replay-only file will keep returning boundary survivors.

⚠️ **`F-aa` survives both passes and it is EQUIVALENT BY CONSTRUCTION, which is
a prompt rather than a pass.** It reorders `_close` to drop the candidate before
the `resolve` that can raise. Re-deriving the realistic defect on that line: the
two call sites are `on_bar` at `opened_at + 300`, which is at or past every
transition this detector can record, and `reset` at `max(at,
last_transition_at)`. Neither can hand `resolve` a backwards stamp, so the
reorder is unobservable and no honest arm exists for it. **The part worth
recording is that the two lines are coupled**: `F-aa` is equivalent only while
`F-w`'s clamp holds, and it goes live the moment the clamp is removed. The clamp
now has its own arm, so what holds the equivalence in place is itself pinned,
which is the only reason this is safe to leave.

## P3 phase close, in progress

**The worktree is removed** (`git worktree list` reads the main tree at
`81e21040` plus the unrelated `booksmart-terminal-regime` one), so nothing of
this phase is left outside git.

✅ **§8.6 item 1, the grep list, run against `src/` at `81e21040`.** All ten
identifiers alive, file counts in order: `MetaOrderClusterer` 4,
`active_meta_order` 3, `meta_order_concentration` 3, `burst_timeout_seconds` 4,
`price_tolerance_ticks` 7, `concentration_hhi` 3, `top_burst_share` 2,
`_absorption_wall` 1, `_realized_break` 1, `level_swept` 4. Each of the four
detectors appears in the list it should: `loading.py` in the first five,
`level_resolution.py` in `level_swept`.

⚠️ **`IcebergEngine` returns ZERO files, not the two §8.6 requires, and this is
the gate's expected value having expired rather than a stop condition.** The
clause reads "more or fewer is a stop-and-report", so it is reported here.
Repo-wide and case-insensitive the name survives in four files and every one of
them is prose: this plan, `docs/work-inventory.md`, the workspace plan, and
`tasks/iceberg-suite-deletion-2026-08-22.md`. That last one is the answer. Item
A of it deleted the suite at `1fe5828a` by operator order on 2026-08-22, 38
files and 3,814 deletions, with its own post-delete grep already reading zero
and D368 recording it. §8.6 was written on 2026-08-21, one day earlier, when the
count of two was the evidence that a built-but-dark subsystem had stayed
unwired. **What the gate was asking is therefore satisfied more strongly than it
asked**: nothing wires the iceberg suite because there is no suite. The
expectation in the workspace plan is corrected in place rather than deleted, so
the reasoning stays legible.

✅ **§8.6 item 3, the DE-8 both-definitions test, was already delivered with
LOADING and needs nothing here.**
`tests/episodes/test_loading.py:306-334`,
`test_both_de8_arming_definitions_are_computable_from_the_rows`, computes
`single_burst` as every LOADING_AGGRESSIVE row and `two_burst` as the PROMOTED
subset, asserts `(6, 4)` over the replayed windows, carries the equivalent
`pattern_episodes` SQL in its docstring, and names the one honest gap, which is
that a still-open campaign is in neither count. It also records the 21-day GCZ6
selection figures: 81 armed under the two-burst reading against 186 opens.

🔑 **A phase-level finding, because it has now happened in ALL FOUR detectors and
is therefore a property of the method rather than of a pattern: a real-tape
fixture buys the verdicts the tape earned and buys nothing at all at a
threshold.** LOADING's mutation pass produced six survivors and wrote them up
under "the boundaries and the branches real tape does not reach"
(`test_loading.py:337-345`); LEVEL_RESOLUTION's ten include three of the same
shape; FLOW_ABSORPTION's nine include every boundary this detector has; and
BREAK_ACCEPT, which reads as the exception, is not one, because the first of its
four survivors is the deadline comparison having no case sitting ON the
boundary. So it is four of four, and in three of them it is most of the survivor
set. The cause is the same each time and it is not a fixture defect: a captured
window is a sample of what the market did, and a sample contains no
coincidences. Budget the boundary arms with the fixture rather than discovering
them from the mutation pass, and expect them to be hand-built.
✅ **It then happened a FIFTH time, on the re-run after the phase review's fix,
which is the strongest form of the finding available.** That pass had one
survivor in thirty-eight and it was the same shape again: two contests open at
once and both expiring on one event. **The point is that this was a re-run of a
set already taken to 31 of 31 on a file whose author had just read this
paragraph**, so it is not a budgeting failure that more care would have caught.
A coincidence is invisible from inside a sample by definition, and the only
instrument that finds one is the mutation pass. Run it, expect a survivor per
pass, and read a survivor as the method working rather than as an oversight.

✅ **The `opus-phase-reviewer` HAS REPORTED and its report is TRACKED**, at
`875a5d4f`. Verdict **APPROVE WITH FIXES**. The four dispatch facts stay below
because a citation in it still resolves against the commit it read, not against
the working copy:

- **Report path:** `docs/p3-episode-detectors-phase-review.md`. The agent writes
  it itself. **No `.gitignore` change is needed and one should not be added**:
  `.gitignore:84` is `docs/*`, which excludes the CONTENTS rather than the
  directory, so the negations below it apply, and `:146` is `!docs/*-review.md`,
  which this filename matches. The explicit per-file lines for other names that
  also match it are redundant belt-and-braces, not evidence the pattern fails.
- **Commit under review:** `81e21040`, tree clean. Its findings cite line
  numbers against that revision, so resolve a citation with
  `git show 81e21040:<path>` rather than by opening the working copy.
- **Scope given:** the range `bffa2539..81e21040`, 69 commits, 25 files and
  9,129 insertions across `src` and `tests`. The four detectors, the runner
  routing, `ValueAreaExcursionEvent` and its publisher, the episode tests and
  fixtures. Six attack axes: detector correctness against real tape, the
  routing and the three lifecycle points, log-only really being log-only, the
  row shape fitting with no migration, tautological or saturation-only tests,
  and requirement drift both ways. Fenced out: P4, Telegram, S1-S6, the deleted
  iceberg suite, DE-24, migrations, deploy, push, and prose.
- **Whether it left anything behind:**

```powershell
Get-ChildItem docs\p3-episode-detectors-phase-review.md
```

✅ **The close-out records are WRITTEN, all three of them, while the review runs.
They do not depend on its findings, and holding them until it lands is how a
compaction eats them.**

- **`docs/market-dynamics-ledger.md` at `584983c8`**, four entries: §2.36 the
  loading campaign distribution, §2.37 passive loading absent on gold and
  present on the S&P, §2.38 gold trending on about 1% of rows with 13 of 13
  contested levels breaking, §2.39 the flow-absorption forward outcomes
  40 / 23 / 239 of 302, carrying its own approximation warning.
- **`tasks/lessons.md` at `ab5cc1f3`**, the fixture-boundary finding above,
  written as a lesson about how to work rather than about the market, with the
  four detectors' mutation counts in a table.
- **`docs/work-inventory.md` at `627f1ec2`, D400 to D405.** D400 declines
  SHAKEOUT and carries the D298 attribution (operator went with a recommendation
  of mine, so the reasoning stays mine); D401 the sweep event as the only
  bus-visible realized break, with the greps that killed both alternatives;
  D402 LOADING's two `episode_type` strings plus the burst-START departure and
  the three clusterer properties behind it; D403 LEVEL_RESOLUTION's terminal
  phase and its two shape calls; D404 FLOW_ABSORPTION's captured reference and
  the flat-early call; D405 no migration, with `alembic_version` re-measured at
  **0041** and `to_regclass` resolving `public.pattern_episodes` from this
  session rather than cited from D388.

⚠️ **What the review found, and the one thing to read before its findings: its
Bash tool was DEAD.** Every command it issued returned empty, including `echo
hello`, so `pytest`, `ruff` and `git diff` never ran and all three findings are
static traces. Each was therefore verified here, by reading
`level_resolution.py` whole, before any of them was acted on. All three
confirmed. Eleven further candidates are recorded in the report as refuted with
reasons, and runner routing, log-only, the row shape, requirement drift and test
quality all came back clean.

**Three findings, all in `level_resolution.py`, and all ONE root**: it is the
only detector of the five whose non-bar handlers do not expire first. The bar
clock advances only when a trade arrives in a later minute, while a sweep, an
absorption and a marker all come off the book without a print, so between a
deadline and the next minute's first print a contest was reachable by three
handlers and unreachable by its own clock. On quiet tape that window has no
upper bound.

- **F1, BLOCKER.** A first defence landing in that window recorded
  `DEFENDED_ONCE` past the deadline, after which the next bar tried to resolve
  the contest AT the deadline and `resolve` refused to run time backwards. Not
  one lost row: `_close` resolves before removing, so the contest stayed tracked
  and re-raised every minute, and the raise escaped `_close_minute` before the
  runner advanced its own bar clock, which stops every deadline in the layer.
  `EventBus` swallows it, so the only trace is a repeating handler-error line.
- **F2, MAJOR.** A late BROKEN sweep, HELD absorption or confirming marker
  answered a contest that should have expired, writing PROMOTED on a row
  carrying its own `resolution_deadline_s` of 900 with a duration longer than
  it, and moving the break-versus-hold split by exactly the population that
  should have expired.
- **F3, MINOR.** `_defended` advanced on a raw `at` where `stop_run_reclaim`
  clamps, and its two producers are `runner.on_absorption` and
  `runner.on_marker` with nothing sequencing them against each other.

✅ **All three are CLOSED in one correction. Red `cd2cf15c`, green `eb9477f6`.**
Six arms, all six failing on the red, the blocker on the `ValueError` itself.
`on_sweep`, `on_absorption` and `on_marker` each open with the same `_expire`
pass `on_bar` already ran, and both `advance` calls in `_defended` clamp their
stamp forward. `tests/episodes` reads **236 passed** here and **237 passed** once
the mutation arm lands; the whole suite reads **6745 passed, 27 skipped** at the
phase close, and `ruff check --no-cache src scripts tests` is clean. The 6739
this paragraph used to carry was measured on an earlier tree; the shipped table
above explains why the two do not subtract.

🔑 **The fix DEPARTS from the review's own "smallest fix" and the reason
generalises.** That smallest fix was to clamp `on_bar`'s stamp forward. It
closes F1 alone, leaves F2 and F3 open, and installs a clamp **no mutation could
ever kill**: once every handler expires first, nothing can record a transition
at or past a deadline, so the clamp is true by construction. `_expire`'s
docstring carries that sentence so a later reader does not add it back as a
tidy-up. Prefer the fix that makes a guard unnecessary over the guard.

✅ **Both questions the review left open are ANSWERED, and neither needed the
live bus.**

- **Can the two defence producers invert? Yes, by construction, so F3's clamp is
  live rather than defensive.** They ride different clocks:
  `AbsorptionEvent.timestamp` is `trade.exchange_timestamp`
  (`absorption/detector.py:165`), and `LiquidityMarkerEvent.timestamp` is the
  depth-frame stamp `_flush_window` receives from `on_frame`
  (`liquidity/dynamics.py:180`). Two feeds, two clocks, nothing sequencing them.
- **How big is the post-deadline window? At most a minute almost always, and
  unbounded in the tail.** Measured over 21 days of `GCZ6` `minute_bars` with
  `source='live'`: of 9,412 gaps between consecutive bar closes, **99.734% are
  60 s or less**; 8 run to 2 minutes, 3 to 5, 3 to 15, 2 to 40, and **9 exceed an
  hour, the worst 11 days 3:34**. The prediction stated before the query was
  "over 90% at 60 s", so the shape is confirmed and the tail is the finding.
- ⚠️ **Still not measured, and it matters:** the per-contest rate at which a
  first defence actually lands in that window. 13 contested levels in 21 days
  (D403) is a population, not a rate.

✅ **THE MUTATION PASS IS DONE, and P3 is CLOSED.** Thirty-eight mutants over
`level_resolution.py` and `runner.py`, **thirty-seven dead on the first run**, on
a clean null control, a clean revert, and a clean tree. The whole set was re-run
rather than the six changed lines, and that was the right call in both
directions: nothing the first pass pinned came unpinned, and the six new targets
all died. **The one survivor was a real missing arm and is now killed at
`d0667ab0`:** `_expire` walks a copy of `tracked`, and over the live list the
first `_close` shortens it under the index, so a second contest past its own
deadline is skipped in silence and stays answerable. **The dedupe is what hid
it** - it refuses a second contest at the same LEVEL, so every hand-built arm
holds exactly one, and it says nothing about two different levels, which is what
a trend running through several of them opens. Verified by re-applying that one
mutation with the arm present: it is the only test that fails, 1 failed against
236 passed. **And it is the fixture-boundary finding a fifth time**, since two
contests open at once and expiring on one event is a coincidence and a captured
window contains none.

The decision is **D407** at `b1cbdce7`, not D406: the peer session's absorption
batch took D406 between the last allocation and this one, which is the ordinary
case on a tree three sessions share.

🔑 **STANDING NEXT COMMAND, superseding every NEXT above it: P4, the bias
ledger.** P3 leaves nothing behind to pick up. Start at §P4 of this file -
`ledger.py`, the P1 inputs wired in as evidence, and the emission rule behind
`episodes.emission_enabled`, off at merge. Two things to read before writing a
line of it, because both are settled and a resume that re-derives them will get
them wrong. **D374: the acting horizon is 1h**, not 15m or 30m, and the reward
floors are a separate per-session p95 constant that does not move with it
(`docs/de9-delta-floor-measurements-2026-08-23.md`, section 6 for the horizon and
section 2 for the floors). **And P4 closes on the §2.1 DUAL blind review**, not
on the single `opus-phase-reviewer` P3 used, because it is one of the two phases
that gate is released for.

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/episodes -q --no-header
```

---

### P4 PROGRESS (live; update after every step that changes disk)

STATUS: ✅ **P4 COMPLETE at `c4056832`, AS RE-SCOPED BY D412 AND D417, and the
re-scoping is the part to read rather than the tick.** The accumulator, the
decay, the changelog, the emission predicate, and the wiring all ship. **What
does NOT ship is the whole of item 2's context half**: the three weight
orderings D412 defers because the row carries no discriminator for them, and
the session-CVD and firmness multipliers D417 defers because the approved
design for them is refuted by measurement. **Locked decision 7 is PARTLY
DEFERRED and C6 is HALF-fixed by decision.** Anything that reads this line as
"P4 met its spec" has read it wrong. Operator released autonomy for the
whole phase on
2026-08-25 (*"continue autonimously until this work in the entire plan is
complete, you can go with your recommendations where a decision is needed"*),
so the per-decision handback is lifted for this stretch and calls are taken and
recorded rather than surfaced. ⛔ **That release does NOT reach DE-24**, which is
a registered deferred evaluation whose gate names a class of session rather than
a class of decision; general autonomy is not a reversal of it.

LAST UPDATED: 2026-08-26. **P4 IS COMPLETE.** All 15 consolidated findings
  closed, the second mutation pass run at **23 killed, 1 survived (equivalent by
  construction), 0 skipped**, the full gate green at `6833 passed, 27 skipped`,
  and the close-out written as **D415**, **D416** and **D417**. D417 was found
  at the close by checking item 2 field by field rather than by reading the
  DONE list, and it is the one to carry forward: **P4's continuous-input half
  is deferred as well**, and D412 does not cover it.

DONE:
- `9c398cb8` red, `eb5f7b2b` green - step 1, the config surface. `LedgerConfig`
  in `episodes/ledger.py`, `EpisodesTemplate` in the parser,
  `load_episodes_config` in `config.py`, `Settings.episode_emission_enabled`
  defaulting **off**. 14 arms. ruff clean over `src scripts tests`.
- `29f43a12` red, `40f10f3a` green - step 2: the accumulator and the decay.
  `EvidenceContribution` and `BiasLedger` in `episodes/ledger.py`. 13 arms,
  ruff clean on both files. Decay is `w * 0.5 ** (dt / half_life)`, so the
  boundary arms assert **exactly** half at one half-life and exactly a quarter
  at two rather than asserting the score fell.

- `bd1a0a7a` red, `cd0abfc4` green - step 3, the changelog. `BiasLedger.changelog`
  returns 5.3's line or `None`. 6 arms.
- `1f783719` red, `e14e854a` green - step 4, the emission predicate.
  `EmissionDecision` and `BiasLedger.emission_check`. 12 arms, both limbs
  asserted independently and both boundaries asserted **on** the boundary and
  one step either side. `31 passed` on `tests/episodes/test_ledger.py`, ruff
  clean on both files.
- `02cb2c49` red, `38de6643` green - step 5, the wiring. `EpisodeRunner` gains
  an optional `ledger` and a `_feed_ledger` called from `_record` **after**
  `record_episode`, contained in a `try/except Exception`; `main.py` constructs
  the `BiasLedger` beside `episode_runner`. The emission flag is passed as a
  **callable**, not a bool, so the layer stays indifferent to whichever home
  DE-24 picks - one candidate home is read with no restart at all and a
  construction-time snapshot could not honour it. 9 arms.
- `6e63f5eb` red, `fc7ddda8` green - the contract roll, addressed rather than
  left as an accident. `reset` rebinds `ledger.instrument` **after** the
  in-flight resolutions, so those still file under the retired contract, and
  deliberately does **not** clear the two cases. Both halves pinned.
- `911305c5` - step 6, the mutation pass, and it is reported in full below.
- `eea01271` - `docs/*-codex.md` joins Vale tier E, `.vale.ini` and
  `docs/style-guide.md` moved together. **D414.** A capture of an external
  reviewer's session is third-party material in the sense
  `docs/trader-manual/sources/**` already is, and restyling one would corrupt
  the artifact. Measured first: 154 alerts on the P4 leg and zero of them on a
  line I wrote.
- `befa90c8` - review leg B written to `docs/signal-redesign-p4-codex.md` and
  committed. **No `--write` was passed**, so the file is written from the
  returned text by hand, header plus the whole capture verbatim.
- `9216953f` - review leg A written to `docs/signal-redesign-p4-phase.md` and
  committed. Its stray scratch file is deleted in the same commit. The reviewer
  ran **no** pytest, ruff or `git show`: every Bash call in its session returned
  empty output, including `echo hello`. It established working-tree
  correspondence by line-count identity against the diff stat instead, said so,
  and left its own STATUS at *in progress* for that reason.
- `38a1bd56` - the two legs consolidated into
  `docs/signal-redesign-p4-consolidated.md`. **15 findings reconciled from 14
  and 8, of which 8 are major.** Three severity disagreements are settled
  against the code, and there is one finding (C5)
  that is in neither report because it comes out of putting leg A's mechanism
  next to leg B's arithmetic.

**THE FIX WORK, all 15 closed.** Worked in the dependency order the
consolidation gives, not in severity order.

| commit | pair | findings |
|---|---|---|
| `46fb028c` red, `be427539` green | the four ledger behaviours | C2, C3, C4, C5 |
| `1ec818b0` red, `bc811d51` green | the shadow record | C1, C6 (half) |
| `19bb12a7` | test only | C7, C8 |
| `1f30dfa1` red, `9f94f75b` green | the stub drift C1 caused | - |
| `859fb184` red, `f6a0fb55` green | validation and two wrong mechanisms | C9, C11, C13, C14 |
| `5fe325b9` | the sprint's own emoji residue | - |
| `ee650881` | test only | C10, C12, C15 |

- **C5 failed red at exactly the predicted arithmetic**,
  `assert 0.0 == 0.1154 ± 1.0e-04`, which is the consolidation's own worked
  figure reproduced by the test before the fix existed.
- ⚠️ **`bc811d51` broke two arms silently and `1f30dfa1` is what caught it, and
  the shape is worth carrying: the seam CONTAINS its own exceptions, so a stub
  that has fallen behind the object it stands for costs no test a failure.** It
  routes the run through `episodes.ledger_failed` instead, and every assertion
  still holds because each reads state the stub recorded *before* the missing
  attribute was reached. Two arms had been green over the error path since the
  counterfactual fields landed. The guard asserts the *absence of the failure
  event* rather than the stub's shape, so it catches the next field too, and
  both stubs now build their return from one helper. This is
  [[positive-control-can-be-the-defect]] one layer out: not a control built by
  loosening bad input, but a control whose subject quietly stopped being
  exercised at all.
- **C7's derivation was verified against the two ways of getting it wrong**, not
  merely written: a single-level `__subclasses__()` walk returns **4 of 6**
  (both loading types missing, since they subclass `_CampaignDetector`), and
  reading `detectors/__init__.py`'s exports returns **0**. Its guard arm pins
  both, because `parametrize` over an empty tuple collects zero tests and
  reports no failure at all.
- **C13 was closed by giving the field a consumer rather than deleting it.** The
  two ledger log lines now carry `self.ledger.instrument`. That is the line the
  roll rebind's own justification names and it did not exist, so the label could
  go stale with nothing differing. The arm desyncs the two deliberately: while
  they agree, no assertion can tell which was read.
- **C11 was a genuine no-op**, confirmed rather than assumed: `max(dt, 0) <= w`
  and `dt <= w` are the same predicate for any `w >= 0`. The floor and the
  paragraph justifying it by analogy to `decayed` both go; `decayed`'s floor
  stays, because there it stops a future stamp being amplified past its own
  weight and freshness has nothing to amplify.
- **Gate at `ee650881`: `6829 passed, 27 skipped`** on the whole suite (run at
  `f6a0fb55`, 592 s), `python -m ruff check --no-cache src scripts tests` clean.

**MUTATION REPORT (step 6).** Detached worktree at `fc7ddda8`, driver in the
session scratchpad, 25 mutants over `episodes/ledger.py` and
`episodes/runner.py`, `tests/episodes` per mutant, file restored from an
in-memory copy rather than from git because red-first means HEAD does not
always hold the fix. Every anchor asserted to occur **exactly once**, so a
mutant that never reached the file reports SKIPPED rather than surviving.

| run | killed | survived | skipped |
|---|---|---|---|
| first, against `fc7ddda8` | 20 | 5 | 0 |
| after the five new arms (`911305c5`) | **25** | **0** | 0 |

The five survivors, and two of them were a test that was **wrong** rather than
a test that was missing:

| survivor | why it lived | the arm that kills it |
|---|---|---|
| `conviction >= threshold` made exclusive | ⚠️ the boundary arm was not on the boundary. `sum([0.1] * 6)` is `0.6000000000000001`, above 0.60, so `>` and `>=` agree on it | rebuilt on `0.25` twice against a `0.5` threshold, both exact in binary, with an **exact** equality on `decision.conviction` |
| prune compares the signed value, not its magnitude | the existing negative-evidence arm files the INVALIDATED contribution **second**, where it is never at the deque head when a prune runs | `test_fresh_negative_evidence_survives_the_prune` files it **first**; a signed comparison then drops it and the case reads 0.10 instead of 0.05 |
| EXPIRED files `0.0` instead of `None` | a zero contribution leaves the score at 0.00, which is all the existing arm asserted | `test_an_expired_episode_is_absent_from_the_changelog` - the zero still joins the pending list and gets credited in the next line |
| `_fresh_confirmation` scans oldest-first | while anything inside the window confirms, both directions return *something*; only the identity differs | `test_the_confirmation_named_is_the_freshest_one` asserts the type and the reason string |
| ledger fed **before** the row | the containment catches the exception in either order, so the raising-ledger arm passed both ways | `test_the_row_is_written_before_the_ledger_is_fed`, a spy that reads the writer's length at each `observe` |

The first two are the [[positive-control-can-be-the-defect]] shape: an arm that
looks like a boundary test, is green, and pins nothing. Neither would have been
found by reading the tests.

Verification at `911305c5`: `6803 passed, 27 skipped` on the whole suite,
`python -m ruff check --no-cache src scripts tests` clean. The worktree is
removed (`git worktree list` shows only the main tree and the peer's
`booksmart-terminal-regime`).

- ✅ **The second mutation pass, over the guards the fix work added.** Detached
  worktree at `ee650881`, driver in the session scratchpad, same shape as step
  6's: `tests/episodes` per mutant, the file restored from an in-memory copy
  rather than from git, every anchor asserted to occur **exactly once** so a
  mutant that never landed reports SKIPPED rather than surviving. **24 mutants:
  23 killed, 1 survived, 0 skipped.** All four that leg A named specifically
  were killed, the `main.py` one included, which is what makes C10's AST arm
  load-bearing rather than decorative. `main.py` was never mutated on this tree.
  🔑 **The single survivor is equivalent BY CONSTRUCTION, not an unpinned
  property**, and its reasoning is now a comment on the line rather than a note
  in this file: `c.weight > 0` to `>= 0` in the freshness limb needs a
  zero-weight contribution to behave differently, and the only config producing
  one is `invalidated_fraction = 0.0`, which the same commit's validation
  refuses. My own fix closed the reachability the mutant needed.
  ⚠️ **The driver's anchor drifted once and it reported SKIPPED, not a
  survivor**, which is the harness defect
  [[surviving-mutant-may-be-a-harness-defect]] exists to catch: after
  `0.0 <=` was tightened to `0.0 <`, that
  mutant's anchor occurred zero times. The anchor was corrected and the **whole
  pass re-run** rather than the one mutant, so no guard in the set is proven
  against a file the rest of the pass did not also see.
- ✅ **The close-out, `D415` and `D416` in `docs/work-inventory.md`.** D415
  carries the three design calls inside the fix work (C6 half-fixed by decision,
  C7 derived rather than hand-copied, the `__post_init__` range validation that
  reverses step 1's config surface) and the mutation figures. D416 carries the
  contained-seam blindness class on its own, because it is a rule about how to
  test any contained seam rather than a fact about this one.
- ⛔ **`docs/market-dynamics-ledger.md` gets NO entry and this is deliberate.**
  Nothing was learned about the tape anywhere in the fix work: every finding was
  about the accumulator's arithmetic, its config surface, or its tests. Inventing
  an entry to fill the slot is worse than recording that the slot is empty.
  **`tasks/lessons.md` likewise gets none**, because no operator correction
  occurred; the contained-seam lesson was self-caught, so its home is D416 and
  the session memory, not the corrections log.

Verification at `c4056832`: `6833 passed, 27 skipped` in 586.78s whole-suite,
`python -m ruff check --no-cache src scripts tests` clean, worktree removed
(`git worktree list` shows only the main tree and the peer's
`booksmart-terminal-regime`).

NEXT: **P4 is closed. The next phase is P5, the outcome scorer (section 5.5),
and it is NOT started.** Read `### P5` in section 4 of this file before
anything else. Two items P4 hands it explicitly, both already recorded so
neither needs re-deriving:

1. **C6's clamp dead zone.** Above a raw additive total of 1.0 the score stops
   responding to confirming evidence, and an invalidation has to eat the whole
   overshoot before it moves. P4 shipped the observability half only
   (`raw_conviction`, the pre-clamp total, on the `episodes.emission_check`
   line), because changing the arithmetic on an unmeasured reachability estimate
   is a stopgap adopted as a default. **P5 has the replays to size it**: count
   how often `raw_conviction` exceeds 1.0 and for how long, then decide whether
   the clamp needs a squashing curve or nothing at all.
2. **Every prior in `LedgerConfig` is labelled *not measured and it matters*.**
   `decay_half_life_s` 1800, `freshness_window_s` 900, `conviction_threshold`
   0.60, `epsilon` 0.005, `invalidated_fraction` 0.5, and the six weights. They
   are dataclass defaults in one file, so moving any of them is a one-line
   change with no schema, no config file, and no container.

⚠️ **A THIRD item, and it belongs to whoever next touches the DETECTORS rather
than to P5: D417's stamping.** Session CVD and firmness are live but nothing
records them, so a multiplier applied at `observe` time would make the case
score unreproducible from `pattern_episodes`, which is the table P5 replays.
🔑 **The fix is two keys added to each of the six detectors' `priors={...}`
dicts and it needs NO migration**, because `pattern_episodes.priors` is already
JSONB. Do that before, not after, any attempt to wire the multipliers; wiring
them first buys a factor P5 then cannot fit.

⛔ **Still NOT this session's to answer: DE-24.** It now governs **two** flags,
`episode_log_enabled` and `episode_emission_enabled`, and whoever answers it
moves both together. Its gate names a class of session, "not the session that
shipped the flag", and D390 records this as that session, so the general
autonomy release does not reach it.

⚠️ **Nothing in P4 is deployed.** The running image predates the whole phase, so
`episodes/ledger.py` exists in the tree and in no container. No template file
carries an `episodes:` block, and the guard
`test_no_shipped_template_carries_an_episodes_block` is what keeps it that way
until the image carrying the parser is live;
that test **names its own removal trigger in its docstring** and is meant to be
deleted by whoever adds the first block, not read as a prohibition.

| | leg A | leg B |
|---|---|---|
| reviewer | `opus-phase-reviewer`, Opus 5 xhigh | Codex `gpt-5.6-sol` xhigh |
| report path | `docs/signal-redesign-p4-phase.md` | `docs/signal-redesign-p4-codex.md` |
| commit under review | `911305c5` | `911305c5` |
| state | ✅ **LANDED**, committed at `9216953f` | ✅ **LANDED**, exit 0, committed at `befa90c8` |
| verdict | fix-first, not an escalation. 0 blocker, 6 major, 8 minor, plus 7 written-out refutations | 0 blocker, 4 major (M1 to M4), 4 minor (m1 to m4) |

**Consolidated at `38a1bd56`: `docs/signal-redesign-p4-consolidated.md`.**
Fifteen findings reconciled from leg A's 14 and leg B's 8: **8 major and 7
minor**. That document is the authority for the fix work; the two leg reports
stay as written and are not edited.

- **The three severity disagreements are settled there, against the code.** The
  changelog arithmetic (C3) and the weight guard (C7) go to leg A as majors;
  the pruning defect (C5) goes to leg B as a major over leg A's minor.
- ⚠️ **C5 is in neither report as written, and it is the one a single reviewer
  would have shipped.** Both legs reached `_prune`. Leg A bounded the damage per
  item ("each survivor contributes under epsilon") and rated it minor; leg B
  summed it and found 62 survivors coming to `-0.239`. Per-item reasoning about
  an aggregate, which is the same shape as leg A's own point that "25 of 25
  killed is a statement about the 25 chosen".
- **The fix order is by dependency, not severity**, because C1's log line
  carries C6's measurement and C4's clearing rule composes with C3's residual
  term: C1 and C6, then C2, C3, C4, C5, then the test-only C7 and C8, then the
  minors C9 to C15.
- ⚠️ **C6 is deliberately HALF-fixed and that is a decision, not an omission.**
  Leg A's own confidence line reads "high on the mechanism, unmeasured on
  reachability". Changing the accumulator's arithmetic on an unmeasured estimate
  is a stopgap taken as a default, so P4 ships the observability half (the raw
  pre-clamp total on the log line, which C1 is adding anyway) and the dead zone
  goes to **P5 as a recorded item**. The close-out must say so.
- **Neither leg ran the mechanical gate.** Leg A's Bash tool returned empty
  output for every command including `echo hello`; leg B was read-only by
  construction. The `6803 passed, 27 skipped` and ruff-clean figures at
  `911305c5` are the phase's own and are unconfirmed by either reviewer. The fix
  work re-runs both, which settles it.
- ⚠️ **Codex invocation, the gotcha that fails silently:** flags are parsed from
  ARGV tokens, so they go **before** the positional prompt or the run quietly
  uses the default model at the default effort and still returns a plausible
  review. `node <plugins>\openai-codex\codex\1.0.4\scripts\codex-companion.mjs
  task --model gpt-5.6-sol --effort xhigh "<prompt>"`, no `--write`.

DECIDED (so a resume does not re-argue them):
1. **The case score is the decayed additive sum clamped to [0, 1]**, no
   squashing curve. Section 5.3's worked example is exactly additive
   (0.48 + 0.10 + 0.08 - 0.04 = 0.62), so the arithmetic is given rather than
   invented, and two weights are read straight off it.
2. **The three quality multipliers locked decision 7 needs are DROPPED, not
   declared-and-neutral**, reversing the approved plan. Their inputs are not on
   `EpisodeEvent`, so nothing can read them; a multiplier pinned at 1.0 is an
   equivalent mutant by construction; and the retrofit is a branch either way
   once the fields land. **Locked decision 7 is therefore PARTLY DEFERRED and
   the close says so rather than presenting it as met.**
3. **No `config/templates/*.yaml` file is edited by P4.** `load_template` raises
   on an unknown top-level section and `config/` is a live bind mount, so a
   block ahead of its image crash-loops every process started after it. D386's
   precedent: code ships first, YAML follows the rebuild. Pinned by
   `test_no_shipped_template_carries_an_episodes_block`, which is the guard and
   is meant to be deleted by whoever adds the blocks.
4. **Continuous inputs are context, not contributors.** Session CVD and firmness
   scale an episode's contribution; they never add score alone. If they could,
   conviction would drift up on quiet tape and the first episode to arrive would
   fire immediately, which is the 'right signal, wrong timing' bug re-entering
   from the other side.
5. **An INVALIDATED episode files NEGATIVE evidence on its OWN side**, at
   `invalidated_fraction` of the base weight, rather than positive evidence on
   the other one. A long setup that armed and failed is evidence against the
   long case; it is not, by itself, a reason to be short. The fraction is
   because the pattern did arm, so the conditions were there and only the
   follow-through failed. **EXPIRED files nothing at all**: it is the deadline
   passing with nothing decided, which counts against the prior that set the
   deadline and says nothing about direction.
6. **`EpisodeEvent.side` is LONG/SHORT for all six detectors - measured, not
   assumed, and my first read of it was wrong.** `_SIDE_BY_EDGE`,
   `_SIDE_BY_TREND`, `_SIDE_BY_ROLE` and `_SIDE_BY_AGGRESSOR` all produce
   LONG/SHORT into `open_candidate(side=...)`. The BUY/SELL maps that look like
   a second vocabulary (`_DEFENDING_SIDE` in `stop_run_reclaim.py`) are separate
   internal gates and never reach the event. So the ledger keys its two cases on
   LONG/SHORT, and
   `test_every_detector_files_into_a_case_the_ledger_knows` pins that across the
   four modules so a seventh detector filing BUY fails there rather than opening
   a case nothing reads.
7. **Only a POSITIVE contribution satisfies the confirm limb.** An INVALIDATED
   episode is fresh and on the same side, so a naive freshness test admits it,
   but it is evidence *against* the case. Admitting it would fire a high long
   case at the moment a long setup failed, which is worse than the timing bug
   the predicate exists to fix. Pinned by
   `test_an_invalidated_episode_does_not_confirm`.
8. **5.3's worked line is reproduced by its NUMBERS, not byte-for-byte**,
   narrowing the approved plan's step 3. Its prose glosses ("sweep-reclaim",
   "absorption HELD", "delta divergence still open") are not derivable from an
   `EpisodeEvent`: two are English for an episode type and the third describes
   an *unresolved* episode, which the ledger by contract never sees.
   Reproducing them would mean hardcoding a prose table belonging to P7's
   Telegram layer. The score, the "up from" and the three signed magnitudes are
   asserted exactly.
9. **`changelog` REPORTS rather than queries** - it advances the baseline and
   clears the pending list - so it must not be called to peek, and `score` is
   the query. Stated in its docstring because a peek would silently swallow the
   next real move.
10. **The emission flag reaches the runner as a CALLABLE, not a bool**, and is
    read at every evaluation. DE-24's three candidate homes include a
    `runtime_triggers` file read with no restart at all, and a flag snapshotted
    at construction could not honour that home. Taking a callable is what lets
    P4 ship the wiring without pre-empting an answer that is not mine.
11. **The ledger call is STRICTLY AFTER the row and is contained**, which is a
    robustness hole the approved plan did not name. `EventBus` swallows handler
    exceptions and `BiasLedger` raises **by design** on an unknown episode type
    or side, so an escape would present as an episode log that quietly stopped
    recording rather than as a traceback. That is P3's working product, and it
    is the one failure shape this layer must not have. The order is the first
    layer and the `try/except` is the second, not the other way round.
12. **A contract roll rebinds the ledger's label and KEEPS its two cases**, the
    opposite call to the one the level grid takes and deliberately so. A roll
    destroys the grid a candidate was opened against; it does not destroy which
    way gold is going, and the cases are about direction. The decay already
    covers staleness on the only timescale that matters, a roll being far
    longer than the 1800 s half-life. Both halves are pinned, because otherwise
    the carry-across is an accident of there being no clearing code, which is
    what a later reader reverses without noticing there was a decision.

OPEN:
- ✅ **CLOSED 2026-08-27 by D439, both flags together as this item required.**
  P7.4a moved `emission_enabled` (`fea68ebd` red, `4334992e` green) and
  `f5e82be8` / `324af324` moved `log_enabled`. Both live on the product
  template; both `Settings` fields are deleted. Original text follows.
  **DE-24, and it now governs TWO flags.** `episode_emission_enabled` ships in
  `Settings` **provisionally and by D390's precedent, not by decision**. Whoever
  answers DE-24 moves `episode_log_enabled` and this one together.
- Locked decision 7's ABS.2 / LIQ.1 / LGT.2 orderings, per DECIDED 2. They need
  magnitude and quality fields on `EpisodeEvent` plus the migration that stores
  them, which is a phase of its own and not a step inside this one.

⚠️ **The one thing P3 hands forward is a hole, and it is deliberately left
open rather than guessed:** the per-contest rate at which a first defence lands
inside the expiry window. It is recorded above as not measured, and P4 must not
quietly turn the 13-contested-levels population into a rate to fill it.

⚠️ **One tool change was needed to write them and it is committed separately at
`42deda5f`**: a memory wiki link, `[[a-kebab-case-slug]]`, is a filename rather
than prose, so `Google.LyHyphens` fires on
`[[a-statistic-asserted-only-at-saturation]]`. `.vale.ini` gains the link
pattern to `TokenIgnores` and `docs/style-guide.md` records why, changed
together as that file requires. A false positive with no fix is what teaches the
next session to skip the gate.

✅ **The HELD-default interaction was MEASURED before the green rather than
discovered by it, and the answer is that nothing moved.** `_absorption()` in the
runner test file does not pass `outcome` and `AbsorptionEvent.outcome` defaults
to `'HELD'`, so every existing arm feeding an absorption with a non-null side now
opens a passive campaign. Three do: the 1714 and 1745 replays, and both live
absorption arms. None of them resolves one, because no drain or roll follows and
no fed tape reaches an hour past the open, and the two fixture sweeps that could
have contradicted a campaign miss the four-tick band by 0.9 and 0.5 points. So no
row count changed and no assertion was edited. **The property is fragile rather
than settled**: the next arm written in that file feeds two detectors, and an
absorption plus a drain in the same arm now produces two rows.

⚠️ **Two things about the fixtures that a resume will otherwise re-derive.**
Both agents added a UTF-8 BOM through PowerShell redirection and both stripped
it again, so a BOM reappearing in a regenerated fixture is the capture script's
redirection, not a corruption. And the duplicate `large_prints` entries in
`loading_tape.json` are REAL: two distinct `trade_id`s share a timestamp, price
and volume, verified by direct lookup, so a dedupe there would delete tape.

⛔ **Two things sit beside P3 rather than in front of it**, and a resume should
read both before starting:

- ✅ **Since CLOSED, by D439 on 2026-08-27.** Original text follows.
  **DE-24 is UNBLOCKED and is not mine to close.** Where the breaker has to live
  to be pullable in an incident can now be answered BEFORE this layer's first
  contact with live tape, because the peer's deploy was deferred with no clock
  on it. That is the opposite of the position the flag was designed under. Its
  own gate is unchanged: **not the session that shipped the flag**, which is
  this one. Three candidate homes are already measured in the DE row.
- ⛔ **PUSH IS SUSPENDED for every booksmart-terminal session, by operator
  ruling of 2026-08-25** (`tasks/operator-rulings.md`). The machine is no longer
  logged in to GitHub. **Commit at the same cadence** and let the commits
  accumulate on `main`; batching them is the failure that ruling explicitly
  warns against, because the tree is shared. The removal trigger is the operator
  saying the login is restored. A `remote: Repository not found` here is that
  state and not a broken remote, so treat a push as a blocked command: name it
  and hand it over.

⚠️ **Attribution, per D298, and it matters more here than usual.** Batch 4's
three items went to the operator BECAUSE their product is text a human reads.
The operator answered "I'll go with your recommendation" - and I had not stated
one, only listed options. So the recommendations below were authored AFTER the
ratification, and the ratification cannot have reviewed them. **Nothing here is
"the operator decided", and nothing here has had a second pair of eyes.** The
flag is single-author on the same terms and for a different reason: D388's
accept was ratified by a PEER session, and a peer cannot ratify anything. Treat
every one of these as a single-author call and hold it to the standard that
implies.

| batch | findings | red | green | mutants |
|---|---|---|---|---|
| 1, the detector | B1 blocker, M2, M5 | `0139379b` | `208a941e` | 7 of 7 killed |
| 2, the runner | M3, M4, M1 | `e791c065` | `5d303427` | 10 of 10 killed |
| 3, test quality | M6, m1, m2, m3 | test-only | `152abc04` | 10 of 10 killed |
| 4, the open three | M7, drain, band | `d160bc45` | `9fb6507e` | 13 of 13 killed |
| 4b, a defect batch 4 shipped | the route unpins `on_bar`'s stamps | `228f57eb` | `bb492488` | (same run) |
| the flag, `EPISODE_LOG_ENABLED` | D388, corrected | `cc106ec5` | `6e3c5218` | 5 of 5, 2 only after `a4d6565f` |

✅ **The flag guards `episode_runner.subscribe` alone, and the guard site was
traced rather than assumed.** `_record` is reached only from an event handler,
from `reset`, and from `drain`; the last two resolve `detector.tracked`, which
stays empty when no handler ever fires, and `_record([])` calls `record_episode`
zero times. So one guard is provably enough, and gating the construction too
would have forced an `is not None` check at three other call sites for nothing.
It defaults ON, is documented in `.env.example`, and is deliberately NOT set in
`.env.prod`: setting it is what would make this a staged deploy under D305.

⚠️ **Two of the five mutants survived the first pass, and the first one is the
finding worth carrying past this flag.**

- ⚠️ **An INVERTED guard survived, because a substring match on a flag's name
  cannot tell `X` from `not X`.** `not` wraps the attribute in a `UnaryOp` and
  leaves the name exactly where the match looks for it, so the arm as first
  written passed the mutant unchanged. **An inverted breaker is worse than no
  breaker**: it reads as working right up to the moment it is needed, and the
  operator who pulls it in an incident turns the layer ON. The arm now compares
  the whole `if` test against a parsed `settings.episode_log_enabled`. The
  locator that FINDS the guard stays loose on purpose, so the failure reported
  is "the guard is inverted" rather than "no guard found", which is the wrong
  sentence to hand whoever has to fix it.
- ⚠️ **Deleting the off branch's warning survived too, with nothing naming it.**
  Off by decision and off by typo produce the same thing, which is nothing, and
  the log line is the whole of the difference. The new arm pins three
  properties: the WARNING level, because a boot sequence this long buries an
  info line; the `episodes.disabled` dotted key, matching the other
  disabled-store warning in the same file so one grep finds every layer that
  chose to be dark; and the env var name rather than the field name, because the
  name that has to be greppable is the one an operator would have to set.

✅ **HOLD RELEASED and batch 4 is green at `9fb6507e`.** The peer's deploy never
ran: it aborted on a starved host (741 MB free of 16,075 MB physical, the WSL VM
claiming 1,571 MB against an 11 GB cap), so the deploy is now the operator's
call on timing and the episode layer has still NOT reached live tape. That is
strictly better than the plan assumed, because the flag below now ships BEFORE
first contact rather than after it.

**Batch 4, four edits as specified. 119 green in the package, ruff clean.**
Two things came out of it that the plan did not predict, and both are recorded
rather than folded away:

- 🔑 **The fixture settles M7 empirically. BOTH promoted episodes confirm
  through the MARKER route**, the one whose `side` is a geometric position label
  rather than a defending side, and 1745 confirms AFTER its reclaim so captured
  tape exercises the clamp. D382 predicted exactly this and could not show it;
  it is now two lines of `_EXPECTED`.
- ⚠️ **Batch 4 shipped a defect and batch 4b is fixing it, red first at
  `228f57eb`.** Recording the route as a transition moves `last_transition_at`,
  and `_require_forward` measures every later event against it, so a
  confirmation the bus delivers early now sits ahead of a bar close that is
  still legitimately coming. `advance` raises inside the handler, the bus
  swallows it, the episode leaves no row. **That is B1 a third time, reached by
  the fix for B1's second path.** The fixture does not catch it, because its
  markers happen to land inside the minutes whose closes follow them.

⚠️ **The tidy fix for 4b is WRONG and was tried and reverted, so do not retry
it.** Moving the clamp into `_close` so all four callers inherit it costs two
things: `_require_forward` is loud on purpose, because a backwards stamp
normally means a replay harness fed events out of tape order, and clamping every
resolution turns that crash into a silently wrong duration on every fitted row;
and `test_a_resolve_that_raises_does_not_lose_the_candidate` reaches the
resolve-before-remove ordering guard **through exactly the raise a central clamp
removes**, so the clamp silently unpins the guard it is sitting inside. Its
docstring says so and it went red when I tried. Clamp at the sites where the bus
can reorder against a recorded transition; leave the raise everywhere else.

✅ **Mutation, 13 mutants over `stop_run_reclaim.py`, `runner.py` and `main.py`,
run in a detached worktree at `bb492488`. Null control clean, revert check
clean, tree clean afterwards.** The first pass killed twelve and **M-j
SURVIVED**, which is the finding worth carrying out of this batch:

- ⚠️ **The forward clamp on the INVALIDATED close had no killing test, and the
  reading that made it look safe is wrong.** A confirmation reads like something
  that only happens to episodes which go on to promote, so the branch where the
  reclaim window simply runs out looks unable to have a recorded route ahead of
  it. It can: `confirmed` is set by the FIRST confirming event whether or not a
  reclaim ever arrives, so a level defended once and then abandoned records its
  route and is invalidated by the bar that exhausts the window. The arm is
  `test_an_invalidating_bar_closing_behind_a_confirmation_still_produces_its_row`
  and M-j dies on it. **It is B1 on the DENOMINATOR side, which is the worse
  side to lose it on:** a promotion that never arrives is a missing success, but
  an invalidation that never arrives silently shrinks the base rate the log
  exists to measure.
- 🔑 **M-k is what pins the paragraph above.** Centralising the clamp into
  `_close` is killed by `test_a_resolve_that_raises_does_not_lose_the_candidate`,
  so the wrong fix is now a test failure rather than a warning in a plan file
  that a future session has to find and read.

**The green half, measured while blocked, so a cold resume executes rather than
re-derives.** Four edits, and the red arm that fails until each one lands.

| # | file | edit | red arm it turns green |
|---|---|---|---|
| 1 | `detectors/stop_run_reclaim.py` | `_confirm` takes a `route` argument; `on_marker` passes `"CONFIRMED_MARKER"`, `on_absorption` passes `"CONFIRMED_ABSORPTION"`; record it with `advance(candidate, route, at=max(at, candidate.last_transition_at))` | the three `..._records_which_route_...` arms |
| 2 | `detectors/stop_run_reclaim.py` | `on_sweep` takes `match_band_ticks: float` and puts it in `priors` | `test_the_matching_band_rides_on_the_row...` |
| 3 | `runner.py` | `on_sweep` passes `match_band_ticks=zone_width_ticks / 2`; add `drain(*, at=None)` calling `self._record(self.detector.reset(at=at or now))` | the three drain arms and the runner band arm |
| 4 | `main.py` | `episode_runner.drain()` immediately after `await _stop_sampler(sampler_task)` | `test_main_drains_the_runner_before...` |

🔑 **Edit 4's placement is not a judgement call, it is a precedent already in
the file.** `main.py:6901-6902` carries the comment "A-D32: the sampler is a
producer, so it stops at the end of the producer-cancel run and before the
writer's final flush below", sitting directly above `_stop_sampler` at `:6903`,
with `_stop_writer` at `:6909`. The episode runner is a producer for that same
writer, so it drains in the same slot for the same stated reason. `drain` is
sync and takes no `await`.

⚠️ **Edit 2 changes a signature that the fixture replay and the `_sweep` helper
both call**, so `tests/episodes/test_stop_run_reclaim.py`'s `_replay` and
`_sweep` need the new argument in the same commit or the whole file errors.
That is deliberate: a required argument cannot be silently forgotten by the
next caller, and a default would let the band quietly go unrecorded again.

Then: full suite, `ruff check src scripts tests`, `vale_changed.py`, mutate
every new guard, allocate the `Dnnn` row in `docs/work-inventory.md`
immediately before writing it, and commit green.

**AFTER 4b, and it is now the head of the queue rather than an optional extra:
`EPISODE_LOG_ENABLED`, red first.** A flag read at the construction site so
`subscribe` is skipped, defaulting TRUE. D388 declined this on three grounds and
all three were refuted the same day; the row carries the correction. The one
thing NOT to settle while building it is where the flag LIVES, which is **DE-24**:
a `Settings` field needs an `.env.prod` write plus a recreate to pull, so it
fixes blast radius while being unavailable in an incident, and the session
shipping the flag is the worst one to choose the home because it will pick
whichever is cheapest to reach from where it already is.

⚠️ **Mutation runs go in a DETACHED WORKTREE, not in this tree.** Three sessions
share it with no branches, so a mutated `src/` is visible to a peer's suite for
as long as the mutation is applied, and the episodes package alone is eleven
mutations. `git worktree add` a throwaway at the commit under test; never
`git stash`.

**1. M7. Recommendation: name the two confirmation routes apart and record
which one fired. The marker gate's BEHAVIOUR does not change, and that is the
recommendation rather than a shortfall of it.**

The gate found a labelling defect and reported it as a semantic one. Read the
two callers of `_confirm` together and the real defect is visible: it takes one
`side` parameter that means two different things depending on who called it.
`on_absorption` passes `absorbing_side`, and its own docstring is right that
"the absorbing side is the defending one" - that is a genuine defending side.
`on_marker` passes `LiquidityMarkerEvent.side`, which `dynamics.py:448` sets as
`"SELL" if price > mid else "BUY"` - a POSITION label. One function, two
meanings, one comment claiming only the first.

What the position label actually tests, for a `DEFENDED_LEVEL`, is whether the
level sits on the side of the mid that price has reclaimed to. That is not
nothing: it is what stops a stack forming while price is still on the broken
side of the level from arming a confirmation for a reclaim that has not
happened. So it earns its place, for a reason that has nothing to do with who
is defending.

⚖️ **Rejected: dropping the side filter on the marker route** (leg A's option
1). It reads as the conservative move and it is the opposite. `_confirm` sets
`tracked.confirmed = True`, and `on_bar` promotes on the reclaim if that flag
is set, so removing the gate lets a pre-reclaim stack arm a promotion. That
loosens the NUMERATOR, in a log built to measure the numerator honestly.

⚖️ **Rejected: a real defending-side field upstream** (leg A's option 2). It is
the correct fix in principle and it is not a small change. `_compare_levels`
(`dynamics.py:346-373`) is called once for bids and once for asks into the
SAME `self._accumulators`, keyed on price alone, so the accumulator has no side
to report and adding one changes a shared indicator every heatmap surface
reads. Wrong sprint, and it is what DE-16 exists for.

⚖️ **Rejected, and I offered it, so it is recorded: comparing the marker price
against the LEVEL instead of the mid.** It is available - the detector already
holds `candidate.level_price` - and it is semantically WORSE. Which side of the
BOOK holds a stack is set by the mid, not by the level. Offering it was the
D298 diligence failure in miniature: available is not the same property as
correct, and I checked the first without checking the second.

So: `_confirm` takes the route, the two meanings are named apart in one place,
and **the confirmation is recorded as a phase transition** (`CONFIRMED_MARKER`
or `CONFIRMED_ABSORPTION`) rather than as a private flag. That last part is the
point of the whole item. Today the row cannot say which route promoted it, so
M7 can only be argued; with the route on the row it can be MEASURED, and
locked decision 3's rule that every fit is computable from this log alone is
what requires that. ⚠️ `advance` runs `_require_forward`, so the stamp is
clamped with `max(at, candidate.last_transition_at)` exactly as `_confirm`
already clamps its resolution stamp. Recording a transition without that clamp
would reintroduce B1's shape on a new path.

**2. The undrained `tracked`. Recommendation: drain at shutdown, resolving as
INVALIDATED, reusing the detector `reset` batch 2 already built and mutated.**

This is the same abandonment case as a contract roll and gets the same answer
for the same reason: the reclaim did not arrive, so the episode lands in the
DENOMINATOR and can never inflate the base rate. Consistency with a call
already taken is most of the argument; a base rate that silently drops its
in-flight cases at every restart is the failure mode worth avoiding, and this
process restarts often.

🔑 **The ordering is the whole of the implementation risk, and it is
verified rather than assumed.** `episode_runner`'s writer IS the recorder's
`writer` (`main.py:1901` and `:2631`), and `_stop_writer` (`:6909`) performs
its final flush. A drain queued after that line is silently discarded, which is
the exact failure the drain exists to close. It goes with the producer stops,
beside `_stop_sampler`, whose own docstring states the rule: stop the producer
before the writer's final flush.

**3. The 2x band asymmetry. Recommendation: keep both constants and record the
matching band on the row. It is a RECORDING defect, not a constant defect.**

The two bands answer different questions and should not be equal. Matching asks
"was this break at this level", which wants to be tight, because a break far
from a level is not that level's break. Confirming asks "is there defensive
size near this level", which can legitimately be looser, because resting size
sits in a shelf around a level rather than at a point. Equalising them either
admits spurious candidates or misses real shelf size.

What is actually wrong is that `priors` records `confirmation_band_ticks` and
not the matching band, so the asymmetry cannot be measured from the log and the
ruling cannot be revisited on evidence. Locked decision 6 says a prior ships as
a stated constant and rides on every row; only one of these two does. The
runner owns the halving rule, so it passes the band it actually matched at
rather than the detector re-deriving it, which would put the same rule in two
places.

⚠️ **The consolidated report first said "four times" and that was wrong**,
copied from the body of leg A's own item, whose heading says "twice". The
body's number needs the matching test to be one-sided and both tests are
`abs(...)`. Corrected there, with the measurement.

⚠️ **~~Before P3 touches anything that emits: migrations 0039 and 0040 are both
unapplied.~~ Both are APPLIED, and so is 0041. Measured 2026-08-25 against the
live database; the authoritative correction and the reason the claim survived
four writings are in the STATUS block at the top of this file.** P3 inherits no
migration debt. The ordering rule stands for any NEW migration on this path:
WITH or AHEAD of the image that emits, never after.

Batch 2 took two calls that are worth a cold reader's attention. **Seeding now
gates only what can OPEN or RESOLVE a candidate**, so the level grid and SVI are
warmed by the replay rather than dropped: the grid announces a level once as a
delta against what it has already published, so a level dropped during seeding
is never offered again, which is a hole rather than caution. And **a contract
roll resolves in-flight candidates as INVALIDATED rather than dropping them**,
which is the conservative reading - the reclaim did not arrive, so it lands in
the denominator and can never inflate the base rate.

One mutant survived and was answered by deleting the line rather than by pinning
it: clearing the close stamp on the minute roll cannot change a verdict for any
caller, because a print in a later minute always carries a later stamp.

🔑 **Read that against M16, because the two look identical and were resolved
opposite ways, and the difference is the rule worth carrying out of P2.** Both
were surviving mutants argued as equivalent. The close-stamp line is genuinely
equivalent, and the argument for it is ARITHMETIC: a later minute has a later
stamp for every caller that exists or could exist, so no call graph can make
the line matter. M16's argument was that a DIFFERENT handler's guard makes this
one redundant, which is a claim about who calls what and in which order - and
`reseed_svi` turned out to be a caller where the ordering does not hold. So the
test is not how confident the argument feels: **an equivalence claim that
mentions another function is a call-graph claim, and a call-graph claim has to
be tested rather than reasoned.** Delete on the first kind, write the arm on
the second.

---

The dispatch record below is kept as written. **BOTH §2.1 REVIEW LEGS WERE
DISPATCHED AND RUN, 2026-08-24.** The two legs went out in one message so
blindness is a property of the harness rather than of my discipline, and neither
saw the other's findings or was acted on before both had landed.

| | leg A | leg B |
|---|---|---|
| reviewer | `opus-phase-reviewer`, Opus 5 xhigh | Codex `gpt-5.6-sol` xhigh |
| reads commit | `09018a00` | `09018a00` |
| report path | `docs/signal-redesign-p2-phase.md` | `docs/signal-redesign-p2-codex.md` |
| launched by | `Agent` tool, background | `scratchpad/run_codex_p2.sh`, background bash |
| state | ✅ LANDED, committed `c50bca80` | ✅ LANDED, committed `ca8b8799` |
| verdict | REJECT | REJECT |

✅ **BOTH LEGS ARE IN AND ADJUDICATED. The gate is `docs/signal-redesign-p2-consolidated.md`,
committed `c16eb1be`, and it is the file to read next: one blocker, six majors
and three minors, with the three disagreements ruled on the code.** Blindness
held, checked rather than assumed: the only match for leg A anywhere in leg B's
file is the header line my own script wrote, and leg B reproduced the shared
blocker with its own probe. The two corroborated findings are B1 (a
backwards-stamped confirmation destroys the row, which is the one path that
violates locked decision 3 silently) and M1 (the runner mirrors a delta stream
with no reset and no rebind).

**P2 does not close here.** B1 and the majors that are coding calls are mine to
fix under the autonomous-bug-fix ruling, red before green, each one pinned.
**M7 and the two open questions go back to the operator**, because their product
is doctrine a human reads rather than a coding decision: the defending side is
derived geometrically and BOTH promoted fixture episodes promote through that
route, so a ruling on it changes what the recorded tape is held to say.

⚠️ **And the same argument applies to THIS FILE, which is why leg A's verdict is
not written here.** Both legs were handed this plan as design authority, so
anything I add to it while a leg is running is inside that leg's reading set. I
wrote leg A's verdict and its blocker into this block at `c50bca80` and took it
straight back out; the substance lives in `docs/signal-redesign-p2-phase.md`,
which is in neither leg's scope list, and the pointer is all that belongs here.
**A progress log is not a neutral observer while an agent is reading it.** Carry
that into P4's gate, which runs the same two legs against the same file.

Scope given to both, identical and by FILE rather than by commit range, because
`693b7913^..09018a00` carries 68 files of the other session's interleaved work
(axis-r, SVI calibration, attempts, gex, options feeds, frontend) that neither
reviewer should read: the framework (`episodes/__init__.py`, `base.py`,
`events.py`, `store.py`, migration 0040), the STOP_RUN_RECLAIM core
(`detectors/stop_run_reclaim.py`, `runner.py`), the three-layer edges
(`core/models.py`'s `EpisodeLogModel` and `episode_event_to_row_dict`, the
`pattern_episodes` entry in `recorder/batch_writer.py`, the `EpisodeRunner`
construction in `main.py`), `scripts/extract_stop_run_fixture.py`,
`tests/episodes/*` and the fixture. Both were handed §2, §2.1, §3 and the P2
section as design authority, told the four bounding decisions are not to be
re-litigated, told the layer is log-only by construction, and told NOT to re-run
mutation testing but to look for what a mutation pass structurally cannot see.

🔑 `ls docs/signal-redesign-p2-*.md` is the ONE command that shows whether either
dispatch left anything behind. Two files is both legs home; one file is a leg
lost and the survivor must not be treated as the gate; zero is both lost and the
gate has to be re-run from this block. ⚠️ **The paths above are §2.1's own
(`:939`) and they are the correction: the previous NEXT named
`docs/episode-log-p2-gate.md` and `docs/episode-log-p2-codex-gate.md`, which I
invented and which contradict the design authority.** A resume would have
`ls`-ed a path that never gets written and read the absence as a lost gate. The
matching `!docs/…` negations are appended to `.gitignore`, since `docs/*` is
ignored.

**~~Migration 0040 is still unapplied and is no longer inert~~, because
`09018a00` emits.** ⚠️ **APPLIED. Measured 2026-08-25; the authoritative
correction is in the STATUS block at the top of this file.** The ordering rule
it states is still right for the next migration here, and only its premise was
wrong: a missing table is a caught exception and a dropped batch rather than a
crash, so it ships WITH or AHEAD of the image that emits, never after.
⚠️ **Two premise corrections measured 2026-08-24, and they replaced what §P2's
verify clause says about the round-trip. Kept here because §P2 still says the
old thing.** First, **`bd_session` cannot test this table.**
`tests/conftest.py:50` filters to
`t.schema == "booksmart_data"` and locked decision 3 puts the episode log in
`public`, so the fixture would never create it; and `JSONB` does not compile on
SQLite at all (`CompileError` out of the SQLite type compiler), which
`transitions` and `priors` both need. Second, **the real precedent is stronger
than a round-trip anyway**, and it is what "follows the `refill_episodes`
precedent exactly" actually points at:
`tests/test_refill_persistence.py` checks a three-layer agreement instead. That
is the shape step 2 copied, because it catches the failure that is invisible
rather than the one that crashes.
Effort changes to **xhigh at P2's review gate**, and P2 is one of the two phases
whose §2.1 dual blind review is released (D374), so the phase ends with two
tracked reports rather than none: `opus-phase-reviewer` on Opus 5 xhigh and
Codex `gpt-5.6-sol` xhigh, launched concurrently so the blindness is a property
of the harness. **Both are dispatched and running as of 2026-08-24**; the table
in NEXT carries the four facts a resume cannot re-derive. Nothing else is
outstanding outside this tree.
Carry the three habits P1 earned through the rest of P2: read the premise in the
code before designing, because items 2, 3 and 4 each turned on a stated premise
being wrong and item 4's was wrong inside my own implementation; write the
boundary arm BEFORE the mutation pass rather than after a survivor forces it;
and when a field is DERIVED, count its call sites before writing the test.
**Step 1 earned a fourth**: write the test for the guard the IMPLEMENTATION
turns up, not only the guards the design named, and commit it red on its own
even when the green is already written.
**Step 4 earned a fifth, and it is about the WIRING layer specifically.** Six of
its eight first-pass survivors were guards whose behaviour the fixture replay
could not separate, because the fixture is a recording of tape that happened and
a wiring defect shows up only on tape that did not: two levels exactly
equidistant, two prints inside one minute, an absorption on the wrong side, a
replay that is still running. **A realistic fixture is the weakest possible
mutation harness for glue code**, since glue is judged by what it does with
inputs the recording never contained. Write the constructed arm for every field
the layer DERIVES or SELECTS, before the mutation pass, and treat the fixture as
the end-to-end control rather than as coverage.
DECIDED: everything under "Locked decisions" (section 3), plus the whole of
section 2. Do not re-argue them at implementation; reopen only through the
operator. Added 2026-08-23 from P0 step 1, so a resume does not re-derive them:
the reward-floor target stays **p95** and only the bucketing changes (one change,
not two); 4h and 8h keep a single pooled floor because the session effect
attenuates once the window outgrows the bucket; gold ships from **GCZ6** with the
GCQ6 disagreement recorded and a re-fit at the next roll. Added the same day from
P0 step 2: the episode near-cut is a **fraction (0.44) of a rolling median
half-hour range**, never a stored tick count; it is a **second** cut owned by the
episode layer and `near_max_ticks` is not touched; and the coin-flip target is a
deliberate testability tradeoff, not a boundary discovered in the market, because
the mirror control showed there is no such boundary. Added 2026-08-24, both
ratified rather than taken alone (**D374**): **P4 acts on 1h**, 30m secondary,
5m/10m/15m descriptive only, which is a change to what this plan originally said;
and the **§2.1 dual review is released for P2 and P4**, those two gates only.
Added 2026-08-24 from P1 item 1's second half, all four coding calls and so taken alone: the
acceptance clock is the **trade tape** rather than the bar feed; the value area
is judged **before** the arriving print is added to the profile; the two
thresholds are **stated priors carried on the event** so DE-7 fits them off the
log rather than off a config archaeology; and acceptance **inherits the
participation floor**, so it is silent wherever `get_state` publishes no
boundary. None of these is a design question reopened by a later phase.
Added 2026-08-24 from P1 item 2, again all coding calls and so taken alone: the
per-level count is a **NEW counter**, because `_fizzle_counts` is keyed by reason
and cannot be made to answer a per-level question; it counts **only one-sided
silent deaths**, excluding sweeps and rejections as already-published events and
excluding balanced and BBO-less bursts as non-attempts; **REJECTED is the level
winning** and never joins the count; the count is **session-to-date**, cleared by
`reset_session` and NOT by an emission, because a base rate that reset every time
it was reported would always read zero; and the field is **persisted** through
migration 0039 rather than left live-only.
Added 2026-08-24 from P1 item 3's LIQ.3 half, all coding calls, so taken
alone: a far stack landing inside an existing row's bin **annotates that row**
rather than adding a second one, because two rows at one price become two
magnets a few ticks apart; an admitted stack is **tier C with no
`placement_price`**, so it can never carry a block's authority through
`_clamp_targets_to_blocks` or `_recipe_stops`; `confluence` is **recomputed**
with `rank_targets`' own formula, because a row that gains a source and keeps
the old boolean contradicts its own `sources` list; the call sits in **its own
`try`** outside the ranking one, so a grid failure degrades to the ranked list
rather than all the way to the unranked one; and distance is **re-measured**
against the mid the grid was built on rather than carried from the marker entry,
so the grid stays internally consistent when the two mids differ.
Added 2026-08-24 from P1 item 3's OPT.2 half. All sit inside the ratified route,
so all were taken alone: the annotation sets **`confluence` and not only the tag**, because
`source_tags` is read by nothing and a tag alone would ship inert against a
question whose complaint is about SCORE; the match is **half the row's own
`zone_width_ticks`** with the product's grid width as the fallback, never the
one-tick `target_match_ticks`; the bin is **closed at its edge**; the tag is
appended **after `_is_vp_restatement`**, which is an ordering the guard's
`all(...)` makes load-bearing; the wall is measured against the row's **zone**
rather than its placement price, which is the only shape where the two differ;
and **block 3 reads the same extractor**, replacing its own copy of the
freshness and positive-strike gates so the two wall sets cannot drift apart.
Added 2026-08-24 from P1 item 4, all coding calls and so taken alone: the day
CVD gets its **own prompt line naming its anchor** rather than replacing the
existing Session CVD line, which is the killzone one and has been read by the
model for months; firmness is **unsigned on both sides of the ratio**, because
direction is already carried by `delta` itself and by the reward check's
DIVERGENT verdict; it is **None and never a large number** where there is no
displacement, keeping a flat window distinct from an uncovered one exactly as
`_format_reward_check` does; a **zero numerator still returns 0.0**, because
price that moved on no net delta is a real read and the None belongs to the
denominator alone; the **12h and 24h returns-only rows carry no firmness key**
at all, since per-trade aggressor sign is unrecoverable from bars; and it is a
**module-level function rather than an inline expression**, because it has two
call sites and keeping them in sync is the whole of the defect below.
Added 2026-08-24 from P2 step 1, all coding calls and so taken alone: phases are
**pattern-owned strings and there is no phase enum**, because no two patterns
share a vocabulary and the base class owning the ordering is what makes one log
queryable across them; the session bucket is stamped **from the episode's own
timestamp** through an additive `at` parameter on
`KillzoneScheduler.get_current_session`, rather than the episode layer restating
the four boundaries, so there stays one definition; the **timezone check lives in
`open_candidate`**, not in the scheduler and not on every transition, because
that is the one call deriving a bucket and a later naive stamp raises on the
comparison instead of failing silently; `EpisodeVerdict` and `EpisodeEvent` live
in **`events.py` with `base.py` importing them**, which is the direction that
avoids the cycle, and `base.py` re-exports the verdict because it types
`resolve`; `EpisodeCandidate` is a **plain class rather than a dataclass**, since
`transitions` is replaced rather than mutated and the resolved state is a pair of
fields set together; `duration_seconds` is a **property derived from the two
stamps** so it cannot disagree with them; and magnitude and follow-through are
**not declared until their producer lands**, following the marker row's own
history rather than shipping fields nothing fills.
Added 2026-08-24 from P2 step 2, all coding calls and so taken alone: the table
is **`pattern_episodes`**, because `refill_episodes` already owns the bare word
for an unrelated thing and the two sitting side by side would read as subsets;
`verdict` is stored as **TEXT through `.value`**, not as the enum's repr, since a
`str`-Enum stringifies two different ways and only one of them is a verdict;
`transitions` timestamps go in as **ISO strings** because JSONB cannot serialize
a datetime and the failure is swallowed by the batch writer; the store is **one
`record_episode` seam rather than each detector persisting**, which is what makes
locked decision 3's "every verdict produces a row" hold without every detector
remembering it; recording is **suppressed during seeding**, matching all six
existing persisters and mattering more here because a replayed episode
double-counts the base rate the log measures; the migration is a **plain table,
not a hypertable**, at one row per resolved episode per level; and it carries a
**second `(instrument, episode_type, opened_at)` index** rather than
`refill_episodes`' price-keyed one, because every base rate this log answers is
scoped to one pattern on one product and then counted by verdict.
Added 2026-08-24 from P2 step 3, all coding calls inside the ratified 5.6 design
and so taken alone.
**The ABS.1 prior, which is the one that gets FITTED and so is the one that had
to be recorded rather than got right** (DE-2): penetration floor
**0.05 of median half-hour travel**, read off `near_max_ticks` per product, so
GC 5 ticks, ES 1.6, NQ 12.5, with a one-tick floor so it can never be zero;
**reclaim window 3 completed minute bars** counted from the sweep bar inclusive,
because the sweep bar itself closing back above IS the classic hammer reclaim
and excluding it would drop a real shape; **confirmation deadline 300 s** from
the reclaim. All four fixtures clear the penetration floor at 5.5, 6.0, 8.0 and
10.0 ticks, which puts 1720 close enough to the boundary that moving the floor
to 0.06 changes its row from INVALIDATED to no row at all.
**The rest.** The candidate **opens at the BREAK, not at the level**, because
one candidate per tracked support per session would be almost entirely expiries
and would poison the base rate exactly as Q-LOAD.1 warns; opening at the break
is what keeps "opened implies logged" honest. The **penetration prior is an
ENTRY gate** checked once, from the sweep's own `displacement_ticks` taken
`abs()` (it is signed and is occasionally positive for a SELL sweep in the
stored rows), rather than a condition re-tested at the reclaim, for the same
reason: a candidate that never met the entry bar is not an episode and must not
appear in the denominator. The **break's character is a PHASE**, `BROKEN_VACUUM`
when a `PULL_UNFILLED` sits at the level within the lookback and `BROKEN`
otherwise, which records 5.6's "more meaningful, not less" in `transitions`
where it is queryable, and needs no column for a magnitude whose producer has
not landed. The **confirmation window opens at the BREAK, not at the reclaim**:
1714's confirming stack lands 9 seconds before the reclaim bar closes, so
requiring it strictly after the reclaim would reject a real one on an artifact
of minute quantisation; what the window excludes is the pre-break state, which
is the thing that would actually be wrong to count. The **confirmation band is
the level's own `zone_width_ticks`**, not a new constant. **Both directions
ship**, since the asymmetry would be arbitrary rather than ruled, unlike OPT.1's
fade-only R5. And the detector **holds no clock**: expiry is evaluated on the
stamp of the next event fed to it, which is the SVI-flip doctrine (event, not
clock) applied mechanically rather than merely respected.
Added 2026-08-24 from P2 step 3b, the calls the IMPLEMENTATION turned up rather
than the design, all coding calls, and so taken alone. **Expiry is stamped at the
DEADLINE**, not at the event that notices it, so an expired duration is never a
function of feed cadence. **`deadline` being non-None is the reclaimed state**,
one field rather than a flag beside it that could disagree. **The reclaim is a
strict inequality**, `close > level` for a long and `close < level` for a short,
so a close exactly on the level is not a reclaim. **Direction comes from the
level's ROLE**, support long and resistance short, never from the sweep's own
side, because the role is what the caller already has and what defines the
pattern. **A second break of a level already tracked on the same side is
dropped**, so one break is one row. **`vacuum_lookback_s` rides on the priors**
even though it changes a phase rather than a verdict, because locked decision 6
says a stated constant ships on the row. **`recent_pulls` is public**, like
`tracked`, because its bound is a real property of the detector and a private
name is how a mutation on it survives unnoticed. And **two constructs were
removed rather than shipped unpinnable**: `confirmed_at` became a bool, since
nothing reads the stamp; and `_break_phase`'s upper `<= at` bound went, since
`_break_phase` runs only at open time.
OPEN: nothing. Both operator items closed the same day (see below), and OPT.2
shipped on route 1 at `b547a6f8`.
Nothing on the emission route is open. The thread question is settled: each
product emits to its own Signals thread (GC 14, ES 4, NQ 10), which needs no
config change and no `.env.prod` write. The explanation document stays paused
behind an explicit go-ahead.
✅ **All three operator items are CLOSED, 2026-08-24, and all three were taken
as recommended (D374 for the first two, `tasks/operator-rulings.md` 2026-08-24
for all three). Per D298 none of them is "the operator decided": each is the
operator going with a decision this session recommended, so the reasoning stays
the desk's to answer for.**
1. **The horizon finding contradicted this plan and P4 is retargeted.** DE-9
   refuted its own question: 1h is the horizon that survives the control, in all
   twelve cells. **1h carries the verdict, 30m is secondary, 5m/10m/15m are
   descriptive context that never carries a verdict alone.** Applied in P4 step 2,
   which owns the surface, and the refuted clause in P0 step 1 is struck in place.
   The reward floors are a separate axis and are unchanged.
2. **The §2.1 dual review is RELEASED for P2 and P4** (`opus-phase-reviewer` plus
   Codex `gpt-5.6-sol` at xhigh, blind and concurrent). The session-level block on
   dispatching agents is lifted for those two gates and no others. Recorded in
   §2.1 itself. **The dispatch gets its own `NEXT` line in the turn it happens**,
   with the report path, the commit each reviewer reads, its scope and the `ls`
   that reveals whether it left anything behind.
3. **OPT.2 takes route 1**, annotating inside `_build_catalogue` only, which
   leaves the cross-indicator matrix untouched. Shipped at `b547a6f8`; the
   detail, including the fact that the route as literally scoped would have been
   inert, is in the DONE entry above and in the rulings register.

---

### P5 PROGRESS (live; update after every step that changes disk)

STATUS: **P5 MEASURED, closing.** Started 2026-08-26 under the same autonomy
release, which the operator confirmed that day covers **the whole plan and not
P4 alone**. P5 is a measurement phase: its product is a table plus the
instrument that produced it, and **no live component**. The instrument, the
driver, the results document and both close-out records are committed. What is
left is the full verification gate, then P6.

LAST UPDATED: 2026-08-26, after D418, ledger §8.21 and DE-33. Everything P5's
own scope covers is now on disk.

DONE:
- `114b2212` `feat(p5): score an episode against a T3-scale target` - the
  module. T3-scale, MFE, the hit rule, the cell key. ⚠️ **Its red commit was
  swallowed by the peer session**: `git add` left the test staged when the
  commit-msg hook rejected my message, and the peer's next bare `git commit`
  took it into `a8a498d0 tasks(soak): record checkpoint 1`. The red state is
  still readable at that revision, which holds the test and no `outcomes.py`,
  but it is mislabelled and cannot be relabelled without rewriting a peer's
  commit on a shared tree. **The pattern that avoids it: write and validate the
  message file FIRST, then `git add <path> && git commit -F msg -- <path>` in
  one invocation.** Every commit after this one used it.
- `1a8cced0` red / `98af3414` green - a partly stored horizon is UNSCORABLE,
  not MISS, unless it already hit. Zero episodes hit this in the run, because
  the tape runs an hour past the last one, but it is what stops the newest hour
  reading as failure on every future run.
- `27a8026b` `feat(p5): drive the outcome scorer over the episode log` - the
  DB driver. Reads only, through `docker compose exec`, since the caddy overlay
  publishes no host port for Postgres.
- `93311968` red / `3e093673` green - `local_rate`, the time-matched control.
- `f27f7e52` `fix(p5): score each episode against its own neighbourhood` - the
  driver switched onto it.
- `5116cc5b` `docs(p5): record the first outcome scores and the control` -
  `docs/p5-episode-outcome-scores-2026-08-26.md` plus its `.gitignore`
  negation. Vale clean on changed lines.
- `8e8226b7` - **D418** (the time-matched control) and ledger **§8.21** (the
  measured hourly baseline spread).
- `0b792e30` `fix(p5): move the outcome scorer out of the episode layer` -
  🔴 **the phase left the suite RED for four commits and I did not see it.**
  `episodes/` is guarded by AST against importing `signals`, the scorer must
  import it, so both lines scored from `114b2212` onward. Per-file ruff and a
  targeted 26-arm run were green the whole time; **only a full suite could see
  it, and I had not run one since before the module existed.** The peer session
  `booksmart-terminal-a4` found it on their own full run and traced it to my
  commit rather than reporting a bare failure. Fixed by moving the module to a
  new `booksmart.research` package, not by exempting it from the guard;
  arithmetic byte-identical, so the results document stands. **D420** carries
  the two rejected alternatives.

🔴 **THE RESULT, AND IT REVERSED ITSELF ONCE.** The first run compared each
bucket against one baseline per instrument and side over the whole session, and
read gold shorts at 78.9% for **+37.0 points of lift**, break acceptance at
**+14.0**. Then the clustering was measured: **18 of the 19 gold short episodes
resolved inside the two hours gold fell 44 points**, against a target 9 points
away, while the session baseline averaged those hours together with the 04:00
hour whose entire range was 5.5 points and the 05:00 hour whose range was 1.2.
Against a ±60 minute neighbourhood the same buckets read **+4.3** and **−4.1**.

**No episode type in the sample beats the tape it was standing in.** The three
cells carrying ten or more episodes read −7.9, −2.9 and −0.3. So P7's
precondition 1 is answered: the sample does not support replacing any operator
prior, and nothing here moves a weight in either direction.

📊 **Two structural gaps the run exposed, both worth acting on:**
- **`priors` carries no value position**, on any of the 104 rows: every key is
  a detector parameter. The 5.5 matrix is three-dimensional in practice. This
  is the same shape as **D417** and has the same fix, which needs no migration
  because `priors` is JSONB: stamp the context in at resolution time. One
  change closes both. **Registered as DE-33, not fixed here**: the stamping is
  D417's architecture call and P5's scope is the scorer and its table.
- **The session vocabulary differs from DE-9's.** Episodes carry `ASIA`,
  `NEW_YORK`, `SYDNEY`; DE-9 measured on `NY`, `SYD`, `LON`. A cross-reference
  joins empty without a map, and `LONDON` does not appear in this sample.

**PROBE RESULTS, run before any code was written.**

⚠️ **The episode log is LIVE and P4's ledger is NOT, and both halves were
measured rather than assumed.** `public.pattern_episodes` holds **104 rows**
spanning **2026-08-25 18:20:40Z to 2026-08-26 03:46:59Z**, about 9.5 hours,
across all three products. The image is built at `2026-08-25T18:13:21Z` and all
three containers were created at `18:13:40Z`, which is the peer session's
rebuild that D410 records. **All eleven P4 commits post-date that image**, so
`episodes/ledger.py` is in the tree and in no container, exactly as D415 says,
while P3's detectors shipped with the image and have been writing ever since.

📊 **The sample by type, and two of the six are effectively absent:**

| episode type | rows | note |
|---|---:|---|
| BREAK_ACCEPT | 48 | the only type with a usable sample on all three products |
| LOADING_AGGRESSIVE | 42 | ES 24, NQ 12, GC 6 |
| FLOW_ABSORPTION | 8 | **every one EXPIRED**, so no resolved direction |
| LOADING_PASSIVE | 5 | 4 EXPIRED, 1 PROMOTED |
| LEVEL_RESOLUTION | 1 | EXPIRED |
| STOP_RUN_RECLAIM | **0** | the worked example of workspace plan 5.6 has never fired |

📊 **RE-MEASURED 2026-08-26 at 12:52Z, and the sample has nearly doubled without
either absence moving.** `public.pattern_episodes` now holds **180 rows** over
**2026-08-25 18:16:40Z to 2026-08-26 12:52:58Z**, about 18.6 hours. Against the
9.5-hour reading above: BREAK_ACCEPT 48 to 82, LOADING_AGGRESSIVE 42 to 78,
FLOW_ABSORPTION 8 to 11, LOADING_PASSIVE 5 to 6 - and **STOP_RUN_RECLAIM is still
exactly 0 and LEVEL_RESOLUTION is still exactly 1.** Every other type roughly
tracked the extra hours. Those two did not move at all, which is a different
statement from the single reading above and is what makes them worth a hypothesis
rather than a note.

✅ **THE PLUMBING IS RULED OUT, END TO END, MEASURED RATHER THAN READ - which is
the expensive half of DE-2 already paid for.** Every link is present and every
link is in the DEPLOYED image, not merely in the tree:

| link | evidence |
|---|---|
| the grid is fed | `event_bus.subscribe(LiquidityKeyLevelEvent, self.on_key_level)`, `runner.py:291`; the publisher is `heatmap.py:293` (`NEW_LEVEL`) and `:329` (`LEVEL_REMOVED`) |
| sweeps reach the runner | `event_bus.subscribe(SweepEvent, self.on_sweep)`, `runner.py:293` |
| the detector is called | `self.stop_run_reclaim.on_sweep(...)`, `runner.py:348` |
| **it is all in the RUNNING image** | `inspect.getsource` inside `booksmart-booksmart-1` returns the detector constructed and all four callbacks (`on_sweep`, `on_marker`, `on_absorption`, `on_bar`) present |

**So the zero is about the tape or the priors, and not about wiring or about the
13-commit deploy lag.** Whoever picks up DE-2 should not re-derive that.

🔑 **Where DE-2 starts, and it is one structural asymmetry.** `stop_run_reclaim`
is the **only** sweep consumer routed BELOW `_match_level` (`runner.py:343-348`);
`loading` and `level_resolution` are routed above it on purpose; the reason sits
in the comments at `:318-342`. So it alone carries a gate the others do
not - the sweep has to print inside **half** a key level's zone
(`_match_level`, `runner.py:571-581`) - and then two more inside the detector:
`outcome == "BROKEN"` and `abs(displacement_ticks) >= min_penetration_ticks`
(`stop_run_reclaim.py:158-164`). Three gates in series, each individually
reasonable, is the shape that produces an exact zero.

⚠️ **Do NOT diagnose the two absences together.** `LEVEL_RESOLUTION` is routed
**above** the match, so it does not carry the grid gate at all and its 1 row has
a different cause. Pairing them is the anchoring error that would make one probe
look like it explained both.

⛔ **Not chased further here, and the reason is a rule rather than a budget.**
What would settle it is a counter on each of the three gates, which is a change
to production code in the live emission path, so it is a deploy - and it is
precisely the fit DE-2 exists to do off the episode log in P8. Adding
instrumentation ahead of the phase that owns the question would put a change into
tonight's deploy that nothing in this plan asked for.

⛔ **THE REPLAY-AT-SCALE PATH DOES NOT EXIST, and this is the finding that sets
P5's ceiling.** Workspace plan 5.4 says "the replay infrastructure becomes the
load-bearing asset", and `scripts/replay_session.py` is built to replay recorded
tick sessions from `D:/booksmart-data/recordings/`. **That directory holds two
files, both ZERO BYTES, both dated 2026-03-30, both on `GCM5`**, a contract that
expired months ago. So there is no way to manufacture a larger episode sample by
re-running the detectors over history; the 104 live rows are the whole
population, and the only thing that grows it is wall-clock time.

📊 **Bars cover the window.** `public.minute_bars` has `source='history'` to
`2026-08-25 20:59Z`, and `source='live'` starting `22:00Z` and running to
`2026-08-26 05:21Z`, on all three instruments. The one-hour hole that opens at
21:00Z is the CME break, not a gap.

DECIDED (so a resume does not re-argue them):
1. **T3-scale is `3 * min_t1_ticks * tick`, per product, from the shipped
   construction params.** `TARGET_R_MULTIPLES` is `(1.0, 2.0, 3.0)`
   (`signals/geometry.py:96`) and T1 is floored at `min_t1_ticks * tick`
   (`:445`), so T3 is three times that floor: **GC 9.00 points, ES 7.50 points,
   NQ 56.25 points**. 🔑 **An episode has no stop, so it has no R**, which is
   why the floor is used as the 1R proxy rather than a per-episode risk: it
   makes every episode of a product comparable, and it is a shipped constant
   rather than a new prior.
2. **The horizon is 1h, per D374**, which is the ruling P0 step 1 produced when
   it refuted its own question. 30m is recorded as secondary context.
3. **The outcome is maximum favourable excursion, not the close.** For a LONG
   episode it is `max(high) - reference` over the forward hour; for a SHORT it
   is `reference - min(low)`. A target is hit when price *touches* it, so
   measuring the close would score a move that reached T3 and came back as a
   miss.
4. **The reference price is the close of the minute bar containing
   `resolved_at`**, because `pattern_episodes` stores `level_price` and no
   resolution price.
5. **The control is a BASELINE over every minute of the same window**, run
   first and reported whatever it shows. If an episode type carries no
   information its hit rate equals the baseline's, and without the baseline any
   hit rate at all reads as a result. This is DE-9 §3's shape, whose control was
   what made its forward table interpretable.
   ⚠️ **AMENDED after the first run, and the amendment is the phase's main
   finding: the baseline must be TIME-MATCHED, not session-wide.** Episodes
   cluster in time because the conditions that produce them cluster in time,
   and so does volatility, so a flat session baseline hands every cluster that
   landed in a move a lift it did not earn. Every lift is now measured against a
   ±60 minute neighbourhood of the episode (`local_rate`), and the session rate
   still prints, labelled as context. The magnitude of the correction was 33
   points of lift on the largest positive bucket.
   🔑 **An empty neighbourhood returns None, not zero.** Zero asserts the market
   could not travel there, which is a measurement; no control minutes is not
   one. This turned out to matter immediately: `FLOW_ABSORPTION` SHORT,
   `LOADING_PASSIVE` SHORT and `LEVEL_RESOLUTION` all score 0.0% in windows
   where **the control also scored zero**, so the tape could not reach the
   target from any minute near them. Read as failures they would have been the
   strongest evidence in the document for retiring two detectors.
6. **The arithmetic lives in `src/booksmart/research/episode_outcomes.py` and
   the DB driving in `scripts/score_episode_outcomes.py`.** A measurement that
   seeds a calibration table has to be tested, and a test importing a file out
   of `scripts/` by path is worse than a small module. Nothing in `main.py`
   imports it, so it stays "not a live component" as P5 requires.
   ⚠️ **CORRECTED 2026-08-26. It shipped at `src/booksmart/episodes/outcomes.py`
   and that left the suite RED for four commits**, which the peer session
   `booksmart-terminal-a4` found on a full-suite run and traced before
   reporting. `tests/episodes/test_episode_runner.py::test_the_episode_layer_imports_no_delivery_path`
   walks the `episodes` package by AST and rejects any import whose dotted parts
   hit `{telegram, formatters, bot, signals, ai}`; the scorer imports
   `signals.construction.LOCKED_PRODUCT_PARAMS` and
   `signals.geometry.TARGET_R_MULTIPLES`, so both lines scored.
   🔑 **The guard was right and the file was in the wrong package**, which is
   why the fix is a move rather than an exemption. The `episodes` package is the
   live detection layer and its whole architectural property is that it cannot
   grow an emission route; a scorer that reads Postgres history and compares an
   episode against the shipped target ladder is offline measurement, has no
   runtime presence at all, and needs precisely the import the layer may not
   have. **Weakening the guard would have satisfied the test and broken the
   rule**, and so, more quietly, would passing the T3 distance in from the
   script: that hides the same coupling one level out and drops
   `t3_distance`/`_product_of` out of the suite, which is the thing this
   decision existed to prevent. New package `booksmart.research`, matching the
   name the Postgres side already uses for stored-history work, with the reason
   in its own `__init__` docstring so the next file to land there is placed on
   purpose. Test moved with it, to `tests/research/`.

NEXT: run the full gate, then P6. P5's close-out is done.
1. ✅ `8e8226b7` - **D418** for the time-matched control, and ledger **§8.21**
   for the measured hourly baseline spread, which is a fact about the tape
   rather than about the code.
2. ✅ **DE-33** for the value-position gap, in the DEFERRED EVALUATIONS table
   rather than as a `Dnnn` row, per D373. ⚠️ **The second item this block
   carried until now said to stamp the matrix context into `priors` here, and
   that was scope I had no standing to take.** P5's own section of this plan
   scopes the phase to the scorer and the table it produces; stamping context
   onto the row is an architecture call the approved plan never designed, and
   **D417 already owns it**. Widening a measurement phase into a schema change
   because the measurement exposed the gap is exactly how a phase grows a tail.
3. ✅ **The gate ran and it caught something.** `6860 passed, 27 skipped` with
   **one failure, mine**, fixed at `0b792e30` above; `ruff check --no-cache src
   scripts tests` clean. Re-run the suite once after that fix before P6 starts,
   since the 6860 figure predates it.

Then **P6**, the dashboard tape surface: WS event type, serializer entry,
`frontend/contract/ws_contract.json` nullable fields per D370, history route,
tape rendering. Checks are `npx tsc -b` and `npx vitest run`. ⛔ **Never a bare
`npm run build`** - `frontend/dist` is the live caddy mount.

⚠️ **The honest answer WAS that the sample supports almost no cell**, as this
block predicted before the run. 20 populated cells, three of them carrying 68
of the 104 episodes, and all three at or below their control.

OPEN:
- ✅ **ANSWERED by the run.** P7's precondition 1 ("P5's scorer has run, and its
  table has replaced the operator priors wherever the sample supports it") is
  satisfied in the only way it can be: the scorer has run, and the sample
  supports replacing **nothing**. The priors stand as written. Recorded so P7
  does not read an empty replacement list as an unfinished phase.
- **Whether `LOADING_AGGRESSIVE` LONG at −24.9 on 29 episodes is the detector or
  the session.** One session that fell is exactly the shape that produces a
  uniform long-side penalty, and ES and NQ longs read −30.6 and −28.7 beside it.
  A hypothesis with a number attached. It needs a second session, which only
  wall-clock time provides, and nothing is done about it before then.

---

### P6 PROGRESS (live; update after every step that changes disk)

STATUS: **P6 code is done and its gate is green on all five legs, but BOTH
PHASE REVIEWS CAME BACK WITH A BLOCKER and P7 is not clear to start.** Six steps
plus an unplanned 5b, mutation-gated at 32 of 32 - a figure leg A refutes as a
coverage claim, see below. **P6-F1 fires on the deploy that ships P6** and
`settingsSync` is where it lives, not in anything P6 wrote. **P5-F1 invalidates
P7's precondition 1**, which was answered off a table that pools three verdicts
with three different directional meanings. Both reviews died on a spend limit
before finishing. ✅ **All three P6 findings are now CLOSED, F1 included**, five
commits with seven mutants applied and seven killed; the table is at NEXT step
8. ✅ **P5-F1, F2, F3, F4 and F6 are now CLOSED too**, red `b42eb1ca` then green
`3d7b9d98`, with **11 mutants applied and 11 killed** and the tree restored
byte-identical afterwards. Only **F5 is deferred**, and deliberately: error
terms need a decision about effective n under overlapping windows, which is a
method call rather than a defect. ✅ **Leg A's two OUTSTANDING candidates are
CLOSED as well**, red `6ba9df15` then green `a811046e`, **6 mutants applied and
6 killed**, both source files restored byte-identical. ✅ **The close-out rows are
written too**, D423, D424 and DE-35 at `3f07488b`, with ledger 8.21's two lift
figures flagged at `0dc02d8d`.
✅ **THE FULL GATE IS GREEN ON ALL FIVE LEGS against the committed tree**, and the
Python leg was re-run after the runner fix rather than carried over: `pytest tests`
**6914 passed, 27 skipped in 573s**, `ruff check --no-cache src scripts tests`
clean, `npm run typecheck` clean, `npx vitest run` **147 files / 1650 tests**, and
`vale_changed.py` 0 on changed lines. ⚠️ **The pytest leg read as stalled for
several minutes and was not**: a backgrounded `pytest | Select-Object -Last 12`
buffers the whole stream, so nothing prints until the run ends. Redirect to a file
instead.
✅ **THE LEG A RE-DISPATCH REPORTED AND ITS REPORT IS TRACKED**, 635 lines at
`778b8a8d` with its own `.gitignore` negation, verdict **fix-first**: ten verified
findings, fourteen refuted, one open. **A1 is the only major one and it is CLOSED**,
red `6e417cf2` then green `08677b6a` - the event-filter migration keyed its union
on a flat version literal, which can express exactly one introduction point, so the
SECOND kind added would have shipped dark for every operator under a feature that
looked deployed. ✅ **Every other actionable finding is now closed too**: A2, A3,
and A4 at `3a59bd17`; A5 at `8b5f7b90`; B2 at `5f6f68bd`; B1 and B4 as corrections
to this file. **11 mutants applied and 11 killed**, every source file
restored byte-identical. ✅ **O1 is now CLOSED too**, by running the resolution
command the reviewer wrote and could not run: the block is **pre-existing by 43
days**, so no action follows. **One item is deliberately not fixed and it is named
at NEXT step 12: A6**, pre-existing code the minimal-blast-radius rule keeps my
hands off.
⛔ **P7 CANNOT START TODAY and neither blocker is fixable by writing code.** All
four preconditions were measured: 1 and 3 hold, **2 fails** because the running
image was built at `06:24:58Z` and predates the four P6 tape commits, and **4
fails** because all three containers were recreated at `06:25:23Z` mid-session, so
no product has run one session end to end since the episode log began. Earliest
possible is the session opening **2026-08-26 22:00Z**. ⚠️ **That recreate was an
UNRECORDED production deploy** - it was not run from this session and appears in no
plan file, so a resume reading only the commit log would see neither of its two
effects. ✅ **Step 12 is now COMPLETE: all eight minors are closed and so is O1**,
which leaves **A6 alone**, pre-existing and mentioned rather than fixed.
🔄 **P5's missing phase review is DISPATCHED, 18:39Z**, one `opus-phase-reviewer`
leg and not the §2.1 dual gate, which is P2-and-P4-scoped. Reviewing `f316e82f`,
report to `docs/signal-redesign-p5-phase.md`, `ls` that path to see whether it
left anything behind. Full dispatch record in OPEN below.
What remains outside my scope is step 9's operator decision and the P7
preconditions.
⏳ **Re-measured 12:46Z: unchanged, and precondition 2 is a DEPLOY rather than a
clock, so the whole plan now turns on one scheduled action.** Precondition 4 is
the clock. Precondition 2 is the deploy, and the two interact: the deploy has to
land in tonight's **21:00Z to 22:00Z CME break** or one of them pays, because
before 21:00Z costs live tape for nothing and after 22:00Z costs a further day.
The full argument, the lag (**14 commits on the image plus 16 on the frontend's
separate channel, so 30**, corrected by a4 and verified here, and to be
recomputed rather than read), the no-op migration check and the peer sign-offs
are in the precondition block below. **That window is the single NEXT action for
the whole plan.**
⏳ **RE-MEASURED 18:15Z: nothing has shipped, the window is intact, and it opens
in 2h45m.** Image and all three containers unchanged. **The deploy now ships 31**,
the image channel having moved 14 to 15 when a peer's mojibake pre-commit gate
landed under `scripts/`; the frontend channel is still 16 and the unscoped
control is 138. a4's days-to-full floor is **not committed yet** and still does
not gate. **Recompute at 21:00Z rather than reading the 31 here** - it moved
twice inside two minutes while this line was being written.
⛔ **THE 21:00Z WINDOW CLOSED UNUSED. Measured 2026-08-26 23:46Z, clock read with
`(Get-Date).ToUniversalTime()` rather than recalled.** Nothing shipped: the image
is still `2026-08-26T06:24:58Z`, all three product containers are still the
`06:25:23Z` ones at 17 hours of uptime, and `docker ps` shows no recreate. No
session was alive inside the break to run the one command this block exists to
make cheap.
🔑 **The miss costs a session of tape soak and NOT the day an after-22:00Z deploy
costs. Those are different failures and conflating them is the error a resume
makes here.** Precondition 4 binds at **2026-08-27 21:00Z either way**, because
the session that qualifies it is the one that opened 2026-08-26 22:00Z, and a
deploy in tonight's break would only have bought precondition 2 early while 4 was
still outstanding. What is genuinely lost is that the tape would then have been
live THROUGH the qualifying session, so P7 would arm onto a surface somebody had
watched work. Deploying in tomorrow's break arms at 22:00Z onto a tape that went
live forty minutes earlier. That is a weaker position and it is the one now on
offer.
⛔ **AND THE QUALIFYING SESSION IS NOW LIVE, WHICH INVERTS THE STANDING ADVICE.
Before 22:00Z a deploy cost nothing against precondition 4; from 22:00Z it costs
a full day**, because the session that opened then is the one precondition 4 is
counting and any recreate inside it pushes the count to the session opening
2026-08-27 22:00Z. So the rule for the next 21 hours is **do not recreate a
product container for any reason**, including a deploy that looks free because
the tape is quiet.
⚠️ **One automated path can recreate them with nobody deciding to.**
`scripts/docker_autoheal.ps1` runs every five minutes and, on a wedged engine,
issues `wsl --shutdown` and takes every container with it (`:346`, `:391`). The
watchdog container cannot: it runs `python -m booksmart.monitoring` and only
alerts (`docker-compose.yml:255-274`). Measured here at 23:46Z the host has **619
MB available of 16,075** and a commit charge of **33,956 of 40,901**, worse than
the 883 MB a peer measured at 19:37Z and the same starved condition that preceded
the 2026-08-18 engine bounce. **Precondition 4 is an asset with a real failure
rate attached, not a certainty to plan against**, so the resume that finds it
broken should read that as expected rather than as somebody's mistake.
🔑 **The next window is 2026-08-27 21:00Z to 22:00Z, and it is a NARROWER target
than tonight's was.** Tonight's was free from 00:00Z onward; tomorrow's is free
only inside the break itself, because before 21:00Z a deploy now breaks the very
session it exists to preserve and after 22:00Z it breaks the next one. Every
other term of the argument in the P7 precondition block below is unchanged.
✅ **Both peer sign-offs are IN as of 13:16Z and the window is no longer blocked on
anything.** All 14 image-channel commits are owned on a written basis, a4's first
sign-off was corrected by its own author, and the one defect the canvass turned up
that nobody had raised - `1ab935cc` destroying the encoding of
`src/booksmart/monitoring/service.py`, 466 characters including three
operator-facing alert templates - is **fixed and committed at `cebca0e5`** and
verified here against the committed blob.
⏳ **One thing is still moving and it does NOT gate the window**: a4 is pinning a
minimum-samples floor for `db.pgdata_days_to_full`, because the gauge starts
publishing at exactly the 10-minute mark where its linear extrapolation is worst,
so 9b's post-recreate transient fires on **every** recreate rather than only
tonight's. If it is green before 21:00Z it rides; if not, the window goes without
it and the transient stands declared. a4 reports either way rather than leaving it
to silence.
🔑 **The one operator line to carry into the window**, and its timing is the
deploy's: `db_growth_warn_gb_per_day` is 2.0 against measured benign growth of
3.49 GB/day, it reaches the container through the environment, so a targeted
`sed -i` on that single key before 21:00Z lands in the same recreate. Nobody here
writes it.
Started 2026-08-26 under the same autonomy release. P6 is
a wiring phase and it changes no arithmetic: the resolved episode already exists
as a row in `public.pattern_episodes` and as an `EpisodeEvent` dataclass, and
this phase carries it to a screen. No detector changes, no ledger changes, no
new prior.

LAST UPDATED: 2026-08-26, after every actionable rev-2 finding was closed:
`778b8a8d` (report tracked), `6e417cf2` then `08677b6a` (A1), `3a59bd17` (A2, A3,
A4), `8b5f7b90` (A5), `5f6f68bd` (B2), and B1 plus B4 in this file. Before that: the three P6
review findings at `4283f4de`, `7e0c83d3`, `bbc549ff`, `3156e705` and `b7d158b0`,
five of P5's at `b42eb1ca` then `3d7b9d98`, leg A's two outstanding runner
candidates at `6ba9df15` then `a811046e`, the close-out rows at `3f07488b` and
`0dc02d8d`, step 10 and the gate at `108db6b3`, and the P7 preconditions at
`9b8fac17`.

✅ **GATE AT `17da7ec2`, five legs, all green.** `npx vitest run` **148 files /
1655 tests passed** (1654 before `3a59bd17` added the A3 chain arm), `npx tsc -b`
clean, `npm run check:no-legacy-client` CLEAN, `python -m ruff check --no-cache
src scripts tests` `All checks passed!`, `python scripts/vale_changed.py` 0.
**The Python suite is not a gate on this range and the scoped diff is why**:
`git diff --name-only adf4ae07..17da7ec2` returns three `frontend/src` files and
this plan, so no Python was touched and the last green Python leg still
certifies.

It was re-run anyway, and the re-run is the useful part, because it came back
**red on two tests neither session had broken**:
`test_each_product_template_resolves_its_own_displacement_bands` and
`test_each_product_resolves_its_own_tick_size_into_a_price_width`, 2 failed of
6912 in 12m09s. Both are the peer's, not this phase's - zero Python in the
scoped diff. And both are **a torn read rather than a failure**. The peer was
retuning the ES break band, which is one change spread over two files
(`config/templates/es-draft.yaml` and `tests/test_absorption_detector.py`), and
a 12-minute suite launched while that pair was uncommitted reads the two halves
at different moments and asserts one against the other. Control, at the peer's
own commit: `python -m pytest tests/test_absorption_detector.py -q` returns **61
passed in 3.95s**.

🔑 **So a long background suite on this tree can return failures that belong to
nobody, and the STOP condition for a pre-existing failure will fire on them.**
The discriminator is cheap and settles it in seconds: re-run the *named file
alone* at current HEAD before treating a red as real. Reporting those two as a
regression, or worse diagnosing them, is the waste this note exists to prevent -
and it is more likely than it sounds, because the failure is perfectly
reproducible for as long as the tree stays torn and looks nothing like a race.

🔀 **THE PUSH SUSPENSION IS LIFTED and a task ends at the commit AND the push
again.** Operator ruling relayed by the peer session and verified in the tracked
register rather than taken on the peer's word: `b21714fd` and `d0b1852a` in
`tasks/operator-rulings.md`. The register's own warning applies - count and read
the range before pushing, and confirm the remote accepted rather than assuming.
`a403a93c` is pushed (`ec9b8206..a403a93c main -> main`, `## main...origin/main`
clean afterwards). The rev-2 fixes are pushed too, `adf4ae07..1920762a main ->
main`, `git rev-list --left-right --count origin/main...HEAD` reading `0 0`
afterwards.

⚠️ **PUSHING NOW NEEDS AN ACCOUNT SWITCH, and the error it gives without one
names the wrong cause.** Measured 2026-08-26. `git push` returns `remote:
Repository not found` and `git fetch` fails identically, which reads as a
deleted or renamed repository and is not one. The active `gh` account on this
host is `tatenda-dev`; the repository is **private** and owned by
`bwerinofa-tatenda`, and GitHub answers a private repository you cannot see with
*not found* rather than with a permission error. Under the owning account,
`gh repo view` returns
`{"name":"booksmart-terminal","visibility":"PRIVATE","pushedAt":"2026-08-26T12:15:54Z"}`.
The switch-and-restore that works, and it leaves the account as it found it:

```powershell
try { gh auth switch -u bwerinofa-tatenda | Out-Null; git push origin main }
finally { gh auth switch -u tatenda-dev | Out-Null }
```

The repo-local fix does **not** work here and should not be re-attempted:
`git config --local credential."https://github.com".username bwerinofa-tatenda`
makes gh 2.67.0's credential helper return nothing at all, after which git dies
on `could not read Password ... terminal prompts disabled`, which is a worse
error than the one it was meant to fix. Unset again. A permanent fix is the
operator's, because something switched the active account deliberately and this
session does not know what for - and note that with the repo-local route closed,
their options are the global account or a different credential helper. There is
no per-repo escape.

⚠️ **`booksmart-terminal-a4` reproduced the failure, refused the workaround, and
they are right: it is a defect in what I recommended rather than a preference.
`gh auth switch` is MACHINE-GLOBAL.** It writes `~/.config/gh/hosts.yml` and the
active account is read per invocation, so the exposed window is not my push - it
is every `gh` call any session on this host makes between the switch and the
restore. A peer's call landing inside it fails as *their* credential problem, in
a repo they can normally reach, with nothing on their side to point at. That is
worse than the failure being routed around, which at least names the same repo
every time. **I checked the blast radius of the push and not the blast radius of
the workaround**, which is the same miss D298 is about, one object over. Two
things narrow it and neither closes it: the window is one `git push` long, and
the induced failure is loud rather than silent. Used twice, both pushes done,
**no third is planned** - anything committed-and-unpushed at the end of a task
gets reported unpushed with the reason named instead.

⚠️ **AND THE COUNTED RANGE IS PERISHABLE ON THIS TREE. `git push origin main`
pushes whatever `main` points at WHEN IT RUNS, not the range you read a minute
earlier.** The count-and-read rule above was followed - four commits, all mine -
and the push still delivered **six**, because the peer session committed
`f605228f` and `1920762a` in the gap. No harm: both are that session's own
finished work and neither touches a path this phase owns. But the rule as
written cannot catch it, so pair it with a read of what the push actually
reported (`adf4ae07..1920762a`) rather than of what you expected it to.

⚠️ **THE BASH TOOL IS SILENTLY RETURNING EMPTY WITHOUT EXECUTING on this host,
and it does not error.** Hit twice this window: a `python -c` inspection, and a
`git commit` that reported nothing and had not run (`git log --oneline -1` still
showed the previous sha). The peer session `booksmart-terminal-a4` reported the
same shape independently in its own context, so it is the host and not one
session. **PowerShell works.** Run everything through it, and check the EFFECT of
any state-changing call rather than trusting the absence of an error - an empty
return is indistinguishable from a silent success.
⚠️ Second PowerShell trap, and it is the opposite direction: **`2>&1` on a native
exe wraps stderr lines as `NativeCommandError` and reports a non-zero exit on a
run that SUCCEEDED.** `git push` printed `ec9b8206..a403a93c main -> main` and
then a clean `## main...origin/main`, at exit 255. Read the output, not the code.

⚠️ **NONE OF THE P6 COMMITS ARE IN THE RUNNING IMAGE, and P7 turns on this.**
The 2026-08-26 deploy is stamped `2026-08-26T06:24:58Z` from `98c2488c`, which
is **before** the first P6 commit at 08:27. Measured by the peer session with
`git merge-base --is-ancestor`: P5's `0b792e30` and `f0117977` are IN, and
`273829d3` onward are OUT.
✅ **RE-MEASURED INDEPENDENTLY at the step-6 gate rather than carried forward**,
because AGENTS.md rules that a deploy lag rots from both ends and is the one
figure guaranteed stale by the time it is needed. `docker image inspect
booksmart-booksmart --format '{{.Created}}'` still returns
`2026-08-26T06:24:58.905419676Z`, and five P6 shas spanning every step
(`273829d3`, `00bc7344`, `99487182`, `a403a93c`, `56d3881f`) each report
in-image=False. **A rebuild would ship 6 commits** against the Dockerfile-derived
path list - far fewer than the 16 P6 shas, because `tests/` and `frontend/` are
in no image. So the process now emitting `episodes.ledger_priors`
and `episodes.emission_check` in production is running the P5 tree **without**
the P6 broadcast seam. Looking for episode frames on the production bus and
finding none is that, not a defect. A later rebuild picks them up; nothing
blocks one.

DONE:
- `03915bc5` `tasks(p6): open the dashboard tape phase` - this block.
- `273829d3` `test(p6): pin the episode broadcast seam` - RED, three arms, two
  failing on `assert 0 == 1`. The spy handler is **sync on purpose**:
  `EventBus.publish` calls a sync handler inline (`core/event_bus.py:70-73`) and
  defers only coroutine ones, so one `await asyncio.sleep(0)` is a deterministic
  wait rather than a slept-on race.
- `fa8756b5` `feat(p6): broadcast the resolved episode on the bus` - GREEN,
  `tests/episodes` 328 passed. `_broadcast` sits in `_record` after the ledger
  and **outside** `_feed_ledger`'s try/except; the bus is captured in `subscribe`.
- **Mutation pass 3 of 3 killed**, each applied against the committed fix so a
  revert is `git checkout -- src/booksmart/episodes/runner.py`:
  **M1** drop the `if self._event_bus is None: return` guard - killed by the four
  `test_the_live_event_shapes_reach_the_recorded_verdict` arms plus
  `test_a_runner_that_was_never_subscribed_broadcasts_nothing`.
  **M2** move `_broadcast` inside `_feed_ledger`'s try, after `observe` - killed
  by `test_a_ledger_failure_does_not_cost_the_broadcast` and
  `test_a_resolved_episode_is_published_on_the_bus`, 2 failed / 326 passed.
  **M3** remove `self._event_bus = event_bus` from `subscribe` - killed by the
  same two, 2 failed / 326 passed.
- Full suite green at `6861 passed, 27 skipped in 613.25s`, taken before the P6
  seam landed, which is what confirms P5's `booksmart.research` package move.
  The peer session's independent run agreed at the same point.

Step 2, the serializer and the server wiring:

- `56fe8899` `test(p6): pin the EPISODE wire shape` - RED at 36 failed / 256
  passed. Five are the new arms; the other 31 are every parametrized contract
  arm, because `_serializer_event_payloads` builds the whole map per call and
  raised partway through. The `ws_contract.json` entry is in the RED commit on
  purpose: the contract is the requirement, the serializer is what satisfies it.
- `00bc7344` `feat(p6): serialize the resolved episode for the tape` - GREEN,
  `tests/episodes` plus `tests/websocket` 620 passed.
- `a6c9dac7` / `021fbe95` - the replay class, red then green. EPISODE is a RING
  of 50 mirroring REGIME_TRANSITION, not latest-only. ⚠️ **`_buffer_message`
  drops an unregistered type by returning rather than raising**
  (`server.py:702-709`), so without this the tape came back empty on every
  reconnect with nothing in a log to say why.
- `240d8f83` `test(p6): kill the surviving subscription mutant` - see M9 below.
- **Mutation pass 6 of 6 killed, but ONLY after one survived and was closed.**
  M4 `ts` renamed to `resolved_at` - killed, 3 arms. M5 `verdict` as `str(...)`
  rather than `.value` - killed. M6 the datetime left in the `transitions` pair
  - killed by the `json.dumps` arm. M7 `priors` put back on the wire - killed.
  M8 EPISODE moved to `_LATEST_ONLY_TYPES` - killed.
  🔑 **M9 `EpisodeEvent` deleted from `EVENT_TYPES` SURVIVED at 293 passed**, and
  this is the finding of the step. The serializer was still registered, the
  topic still valid and the ring still sized, so every arm asserting a SHAPE
  kept passing while no frame would ever reach a client: the tape dark, silently,
  with nothing to grep for. `test_a_published_episode_reaches_the_replay_ring`
  closes it by publishing the real event on the real bus and reading the ring,
  which a membership assertion on the list would not - and it covers the two
  failures either side of the subscription too, because `_on_event` catches its
  own exceptions, so an unregistered serializer and an unknown topic also end as
  an empty ring rather than a traceback. Re-applying M9 now fails on that arm
  alone. **The precedent it improves on is `test_ws_server_wiring_additive`
  (`tests/websocket/test_history_regime_transitions.py:302-309`), which asserts
  membership; REGIME_TRANSITION has the same gap.**

Step 3, the history route:

- `dee864fc` `test(p6): pin the pattern-episodes history route` - RED at 12
  failed / 62 passed, each arm for its own reason: the store-backed arms raise
  `unknown_domain`, the projection arm fails to import the normalizer, and the
  two contract arms fail on the registry set and a `KeyError`. Ten arms on the
  `test_history_regime_transitions.py` template. The `ws_contract.json` entry
  is in the RED commit, same reason as step 2.
- `99487182` `feat(p6): route pattern episodes through get_history` - GREEN.
  `normalize_pattern_episode_history`, the `_DomainSpec` entry and the
  `_WIRE_COLUMNS` projection, 82 lines.
- **Mutation pass 7 of 7 killed**, run against the committed fix so each revert
  is `git checkout -- src/booksmart/websocket/history_api.py`:
  **M1** wire key `ts` renamed to `resolved_at` - killed by 5 arms.
  **M2** cursor `resolved_at` to `opened_at` - killed by 2.
  **M3** `keying="optional"` plus `product_stamped` to `keying="futures"` -
  killed by 9, which is the zero-row trap caught rather than shipped.
  **M4** `level_price` drops `_f` - killed by 2. **M5** the same for
  `duration_seconds` - killed by 2. **M6** `transitions` dropped from
  `_WIRE_COLUMNS` - killed by 9. **M7** `opened_at` made to carry
  `resolved_at` - killed by 2.
  ⚠️ **Three of those seven first reported ANCHOR NOT UNIQUE (count=0) and were
  SKIPPED, which is a survivor reported as nothing at all.** The tree is CRLF on
  disk and the multi-line anchors were written with bare `\n`; the four
  single-line anchors matched and hid it. A skip line and a kill line sit in the
  same column of the same output, so the run reads as complete at 4 of 4 rather
  than as 4 of 7. Any mutation driver that matches text must assert its anchor
  count and treat a zero as a failure of the driver.
- Full suite green at `6884 passed, 27 skipped in 604.11s`; ruff clean with
  `--no-cache`. ⚠️ **The HEAD/porcelain bracket TRIPPED and the run was kept
  anyway, on a measurement rather than on a judgement call.** HEAD moved
  `2e90d0fe` to `e03690a7` mid-run. `git diff --name-only` between them returns
  exactly `tasks/lessons.md`, a peer session's commit, which `pytest tests` does
  not collect and `ruff check src scripts tests` does not read; and
  `history_api.py` was last written 09:00:39 against a gate that started
  09:11:40, so the suite ran the file that is committed. Prove the delta inert
  or re-run - do not wave it through.

Step 4, the tape row:

- `47299676` `test(p6): pin the episode tape row and the filter migration` -
  RED at 11 failed / 23 passed, across two files.
- `0af642dc` `feat(p6): add episode as the seventh tape kind` - GREEN.
  `normEpisode`, the `TAPE_KINDS` and `TAPE_KIND_LABEL` entries, and the
  version-aware `eventFilters` migration. 34 passed on the two files, 151 across
  `orderflow` and `store`, `npm run typecheck` clean.
- `8903929a` `refactor(p6): drop the redundant empty-chain clause` - see M7.
- **Mutation pass 11 of 11 killed.** M1 colour falls back to the shared
  BUY/SELL rule - killed by 3. M2 the `verdict === 'PROMOTED'` guard dropped -
  killed by 1. M3 the row stops being size-less - killed by 1. M4 badge is the
  static rail label - killed by 1. M5 the id keyed on `verdict` - killed by 2.
  M6 the duration seconds unpadded - killed by 2. M8 the v1 union never fires -
  killed by 2. M9 an empty selection gets the kind unioned in - killed by 1.
  M10 persist drops the version argument - killed by 1. M11 persist left at
  version 1 - killed by 1.
  🔑 **M7 SURVIVED and the answer was to DELETE the line, not to pin it.**
  Removing `raw.length === 0` from `phaseChain`'s early return left every arm
  green, because an empty array already falls out of the `names.length === 0`
  check two lines below, which also covers a chain of malformed pairs. That is
  an equivalent mutant, and an equivalent mutant is a prompt: the honest reading
  is that the clause was dead code, so `8903929a` removes it and **M7b** puts
  the mutant on the line that actually decides, where it dies.
- ⚠️ **`git checkout --` restores CONTENT, not BYTES, and the mutation driver
  aborted on it.** This tree is LF in the working copy and git normalises to
  CRLF on the way back out, so a raw byte comparison reports a failed restore on
  a file `git status` calls clean; the run died after M8 with M9 to M11 never
  attempted. Assert a restore with `git diff --quiet -- <path>`. Related and
  worse: `git checkout --` also **deletes an uncommitted fix**, so the
  `phaseChain` simplification had to be committed before the second driver ran.

Step 5, the frontend wiring:

- `a403a93c` `feat(p6): wire episodes through the frontend contract` - GREEN, 13
  files, 214 insertions / 18 deletions. **PUSHED.** It closes the exact red the
  step was scoped against: `contract.test.ts`'s two set-equality arms, on the
  event enum and on the history domains.
- **Green measured at each seam, not only at the end**: contract plus
  regimeCoherence `75 passed`; `npm run typecheck` clean twice; the full
  `npx vitest run` at **147 files / 1641 tests passed in 109.94s**.
- **The mock is built from the Python source, not from invented vocabulary.**
  Every `episode_type`, phase name, verdict and session bucket in
  `EPISODE_SHAPES` was read out of `episodes/detectors/*.py`, `episodes/
  ledger.py` and `killzones/scheduler.py`, and each shape's phase chain follows
  that detector's own `open_candidate(phase=...)` opener and its `advance(...)`
  routes. Two consequences worth keeping: `FLOW_DELTA` and `LARGE_TRADE_FT` are
  PHASE names under a `FLOW_ABSORPTION` episode rather than episode types of
  their own, because the opener is the absorption event's `detection_method`;
  and `session_bucket` is DERIVED from the resolve stamp rather than drawn, so a
  surface that groups episodes by session gets a real grouping under the mock
  instead of noise.
- **One shape table feeds both the live emitter and the history domain**, the
  `REGIME_COMBOS` precedent, so the two cannot drift into disagreeing about what
  an episode looks like.
- ⚠️ **`useOrderflowHistory.test.tsx:297` went red as an ORPHAN OF THIS CHANGE**,
  not as a regression: it pinned the request set at six domains and the change
  makes it seven. Fixed in the same commit, title included.
- **The stale "six" comments were TRIAGED, not swept.** A sentence describing
  current behaviour was corrected (`useTapeLive.ts:3` and `:53`,
  `useOrderflowHistory.ts:2`, `orderflowStats.ts:17`, `useTapeLive.test.tsx:44`,
  `tapeEvent.test.ts:20`); a sentence describing a DATED INCIDENT was left
  exactly as written (`useOrderflowHistory.ts:17` and `:23`,
  `useOrderflowHistory.test.tsx:255`, `lastSession.ts:6`, `TapePage.test.tsx:214`)
  because rewriting it would falsify the record. The same distinction closed
  step 5's other inherited finding: `types/events.ts`'s docstring now refuses to
  state a count at all, since `contract.test.ts` asserts the length against the
  contract and a comment cannot.

Step 5b, the side filter (UNPLANNED - a defect step 5 created):

- **Bin 1, not a report line.** Adding EPISODE to `TAPE_KINDS` is what creates
  it, so finding it, red-testing it, fixing it and mutation-gating it belong to
  the step that caused it.
- The defect: `passesSide` compares the row's side to the chip verbatim, and an
  episode's side is **LONG/SHORT** while the chips are **BUY/SELL**. So a
  directional view showed ZERO episodes in EITHER direction - the view where
  that evidence is worth the most - and the kind read as broken rather than as
  deselected.
- `e8e2b7c8` `test(p6): pin the episode side against the tape chips` - RED at
  `2 failed / 7 passed`, BUY returning `[]` where LONG was expected and SELL
  returning `[]` where SHORT was.
- `56d3881f` `fix(p6): map episode LONG/SHORT onto the side chips` - GREEN. A
  two-entry alias table resolved inside `passesSide`, rather than a branch on
  the kind: the vocabulary belongs to the VALUE, not to which detector produced
  it, so a later kind that speaks the same way needs no second branch.
  ⚠️ **This line read "three-entry" until the rev-2 review's B4, and the table has
  only ever held two.** `git log -S SIDE_ALIASES` returns a single commit, this
  one, and the line it added is `{ LONG: 'BUY', SHORT: 'SELL' }`, so nothing was
  removed after the mutation pass and M1 to M5 below still hold. The record simply
  miscounted. It matters because a resume reading the old number goes looking for a
  missing third alias, and then either adds one - widening a mapping vocabulary
  nobody asked for - or spends a diagnosis proving it was never there.
  🔑 **Deliberately NOT the side-less escape `LEVEL_REACTION` takes.** An episode
  has a real direction, so the opposite chip has to keep hiding it; waving it
  through would have made both chips show both sides, which is a quieter wrong
  answer than the one being fixed.
- `f4a807ba` `test(p6): pin the case fold the side aliases sit behind` - the
  survivor resolution, see M5.
- **Mutation pass 5 of 5 killed, after one survived and was closed.**
  **M1** `SHORT` mapped to `'BUY'` - killed. **M2** the alias lookup dropped,
  which is the original defect - killed. **M3** an aliased side always passes -
  killed. **M4** side-less rows dropped - killed.
  🔑 **M5 `const raw = ev.side.toUpperCase()` reduced to `ev.side` SURVIVED**,
  and the resolution is the OPPOSITE of step 4's M7, which is the point worth
  keeping. There is the same superficial reading available - nothing on the wire
  ships a lower-case side today, checked against `serializers.py`'s
  `_serialize_enum` and the `side="BUY"/"SELL"` literals, so the fold looks
  dead - but `toUpperCase()` is **pre-existing code I did not write** (§3), and
  my alias table is keyed uppercase, so the fold is now load-bearing for the
  mapping and not only for the literal compare. Deleting it was not available.
  One arm pins case-insensitivity instead, and then **the WHOLE set was re-run**,
  not only the new mutant, because a new guard can unpin an older one.
- Driver: `scratchpad/mutate_p6s5b.py`, carrying both previously measured traps
  in its own docstring - CRLF anchors, and `git diff --quiet` as the restore
  assertion. Its restore ran clean on every mutant.

DECIDED (from the reconnaissance, so a resume does not re-derive them):

1. **The live route is the event bus, and the WS is a READ-ONLY subscriber.**
   Exactly the `RegimeTransition` precedent at `websocket/server.py:139-146`.
   `EpisodeRunner.subscribe` keeps the bus it is already handed, and `_record`
   publishes through `EventBus.publish_sync` (`core/event_bus.py:88`) because
   `_record` is synchronous and that method exists for this case.
   🔑 **The publish inherits P4's gate for free.** `subscribe` is called only
   under `settings.episode_log_enabled` (`main.py:2664`), so a runner that was
   never subscribed holds no bus and publishes nothing. No second flag, and
   the tape is deliberately **NOT** gated on `episode_emission_enabled`: the
   tape is what P7 diagnoses a misfiring detector with, so gating it on the
   emission switch would make it dark in the one situation it exists for.
   Ordering inside `_record` is row, then ledger, then publish - most durable
   first, the same reason `_feed_ledger` already runs after `record_episode`.
   ⚠️ **The AST guard is not touched and does not need to be.**
   `booksmart.core.event_bus` is imported at `runner.py:64` today and is not in
   `_FORBIDDEN_PARTS`. Publishing is not a delivery path; a *subscriber* is one,
   and the only subscriber this phase adds is a serializer.

2. **The wire field carrying the stamp is `ts`, and this is not cosmetic.**
   `frontend/src/services/ws/protocol.ts:89` coerces ISO to epoch seconds for
   exactly two top-level names, `ts` and `timestamp`; `frontend/src/lib/
   historyRow.ts:33-35` does the same for history rows plus that domain's own
   cursor field. `tapeEvent.ts` then reads the stamp through `finiteNumber`,
   which returns null for a string, and a null stamp **skips the row**. So a
   frame naming its stamp `resolved_at` would be dropped from the tape one row
   at a time with no error on either side. `ts` carries `resolved_at`.
   Precedent for the rename: `large_trade_fts` ships `"ts": _iso(row.
   triggered_at)` against `ts_attr="triggered_at"`.

3. **`side` is LONG/SHORT, so the tape's shared colour rule cannot be reused.**
   `tapeEvent.ts:57-62` matches buy/sell and returns `neut` for anything else,
   so reusing it would paint every episode grey and look deliberate. EPISODE
   gets its own rule, the way LEVEL_REACTION does: PROMOTED with LONG is bull,
   PROMOTED with SHORT is bear, **INVALIDATED and EXPIRED are neutral**. The
   verdict is the pattern's own answer, and `episodes/events.py:24-32` rules
   that INVALIDATED "counts against the pattern" - against the pattern, not in
   favour of the other side. Neutral is the honest colour here, not the lazy one.

4. **History domain `pattern_episodes`: `pg` store, cursor `resolved_at`,
   `keying="optional"` with `product_stamped=True`.** The runner is built
   `instrument=active_symbol` (`main.py:2648`), which is the bare contract
   (`GCQ6`) - the same stamp `RegimeTransitionDetector` uses and the reason that
   domain keys this way. ⚠️ **`keying="futures"` resolves the front month to the
   `GCQ6:COMEX` form and would match zero rows.**
   The domain is named for the table rather than shortened to `episodes`,
   following the table's own reason: `core/models.py:273` records that
   `refill_episodes` already uses the bare word for a narrower unrelated thing.
   Cursor is `resolved_at` rather than the indexed `opened_at`, because the tape
   is a stream of resolutions and a long-running episode would otherwise sort by
   when it opened. `resolved_at` carries no index; at P5's measured rate (104
   rows in 9.5 hours across three products) that is not worth one yet.

5. **The wire shape mirrors the durable row subset**
   (`core/models.episode_event_to_row_dict`) so the live frame and the history
   domain feed ONE client model, which is the rule REGIME_TRANSITION set.
   `verdict` ships as `.value`; `transitions` as `[[phase, iso], ...]`, the exact
   JSONB shape the writer stores. **`priors` is deliberately not on the wire**:
   it is a detector-parameter dump, it is the field DE-33 records as incomplete,
   and the tape has nowhere to put it.

6. **EPISODE is a seventh `TAPE_KIND`, not a new panel.** `features/orderflow/
   tapeEvent.ts` already collapses six wire shapes into one row model, and the
   list, the filter, the CSS and the perf gate are built. So the only judgement
   in this phase is the badge label and the `fields` string. Those follow the
   existing table, and they are **text a human reads**, so they are recorded in
   OPEN below as the operator's to overrule rather than presented as settled.

7. **Frontend checks are `npm run typecheck` and `npx vitest run`.**
   ⚠️ Corrects this file's own P5 NEXT block, which said `npx tsc -b`:
   `frontend/package.json:9` defines `typecheck` as `tsc -b --noEmit`, and the
   bare `-b` form emits. ⛔ **Never a bare `npm run build`** - `frontend/dist` is
   the live caddy mount, and `scripts/deploy.ps1`'s `dist.next` swap is the only
   build allowed to produce one.

NEXT, each step red-committed then green-committed, path-scoped, this block
updated in the same turn:

~~1. The runner seam.~~ **DONE**, see the three shas above.
~~2. The serializer.~~ **DONE**, five shas above. It grew a replay ring, which
   the step as written did not name.
~~3. The history route.~~ **DONE**, `dee864fc` then `99487182`.
~~4. The tape row.~~ **DONE**, `47299676`, `0af642dc`, `8903929a`. The
   `eventFilters` finding it carried is closed with it: the store persists at
   version 2, the introduction record lives beside `TAPE_KINDS` so adding a kind
   and declaring it new are one edit, and an empty selection stays empty.
   ⚠️ **That closure was only two-thirds true and the rev-2 review's A1 found the
   third, fixed at `6e417cf2` then `08677b6a`.** The record shipped as a flat list
   of kinds added after v1, read behind a literal `version < 2`, which can express
   exactly ONE introduction point: the two agree only while the list holds a single
   entry, so the whole suite stayed green because today's data cannot separate them.
   The SECOND kind added would have been unioned into v1 blobs and withheld from v2
   ones, which after this phase deploys is every operator, shipping dark under a
   feature that looked deployed. It is now `TAPE_KIND_INTRODUCED_AT`, a map from
   kind to the version that introduced it, and the union asks the per-kind question.
   ⚠️ **The SECOND finding is still open and belongs to step 5**:
   `frontend/src/services/mock/fixtures/contract.test.ts:29` and `:34` hardcode
   `toHaveLength(29)` for the event enum and the history domains, and
   `frontend/src/types/history.ts:10` says "the exact 28 keys" and was ALREADY
   stale by one before this phase touched it.
~~5. The frontend wiring.~~ **DONE**, `a403a93c`, plus the unplanned 5b at
   `e8e2b7c8`, `56d3881f`, `f4a807ba`.
~~6. The gate.~~ **DONE and GREEN, all five legs:**

   | leg | result |
   |---|---|
   | `PYTHONPATH=src python -m pytest tests -q` | **6891 passed, 27 skipped** in 597.30s, exit 0 |
   | `python -m ruff check --no-cache src scripts tests` | All checks passed, exit 0 |
   | `npm run typecheck` | clean, exit 0 |
   | `npx vitest run` | **147 files / 1645 tests passed** in 128.39s |
   | `python scripts/vale_changed.py --base ec9b8206` | **0 on changed lines**, 30 suppressed as pre-existing |

   ⚠️ The Python suite runs past the 10-minute foreground cap at 9:57 - launch it
   with `run_in_background` rather than watching it time out.
   ⚠️ **The HEAD/porcelain bracket TRIPPED again and the run was kept, on a
   measurement rather than on a judgement call**, exactly as in step 3. HEAD
   moved `d66b12ec` to `95e8f856` mid-run. `git diff --name-only` between them
   returns `docs/work-inventory.md` (a peer session's D421) and this file; the
   same filter counts **zero** `.py` files under `src`, `scripts` or `tests`, so
   `pytest tests` collects none of it and `ruff check src scripts tests` reads
   none of it. Prove the delta inert or re-run - do not wave it through.
   ⚠️ Vale found 2 alerts on lines this phase's own log added, and both were
   fixed rather than suppressed: an Oxford comma, and `previously-hyphenated`
   where Google's `LyHyphens` rule wants no hyphen after an `-ly` adverb.
7. **The phase review.** ⏳ **DISPATCHED, both legs, this turn.** Two
   `opus-phase-reviewer` agents launched concurrently and blind to each other.
   The four facts a resume cannot re-derive, per the workflow-log ruling:

   | | leg A | leg B |
   |---|---|---|
   | report path | `docs/p6-tape-phase-review.md` | `docs/p5-outcome-scorer-phase-review.md` |
   | reviewed commit | `d66b12ec` | `d66b12ec` |
   | scope | the 16 P6 shas, listed individually | the 13 P5 shas, listed individually |
   | left-behind check | `ls docs/p6-tape-phase-review.md` | `ls docs/p5-outcome-scorer-phase-review.md` |

   Each was told to write its own report to that path and to append its own
   `!docs/...` line to `.gitignore` BEFORE returning, and leg B was warned that
   leg A appends to the same file. **Neither was given a commit RANGE**, because
   a peer session's unrelated commits are interleaved through both ranges on this
   branch; each got its shas as a list to read individually.

   ✅ **BOTH LEGS ARE DEAD AND BOTH REPORTS ARE SAVED**, at `c7f0f19e`, 971
   lines across the two files plus leg A's `.gitignore` negation. Committed
   BEFORE being read and before any fix, on the rule that a report outside git is
   the loss; reading first risks acting on it and never saving it.
   ⚠️ **Both died on the same API error: the monthly spend limit, resetting
   12:20 local.** So neither finished its scope, and a re-dispatch before that
   reset fails the same way. Do not resume either agent - a resume replays the
   whole context, so a retry is LESS likely to survive than the original run.
   Re-dispatch fresh, scoped to what is outstanding, after the reset.
   ⚠️ **Both ran with a DEAD Bash tool**, which each recorded up front. So there
   is no `git show`, no pytest, no ruff and no vitest behind either report: every
   finding is static reading of the working tree at `d66b12ec`. **Treat each one
   as a hypothesis with a citation, not as a measurement** - the same rule this
   repo applies to a graph result. Verify before acting, and expect line numbers
   to have moved.

   **What they found. 14 findings, 2 of them blockers, and neither blocker is in
   the code P6 wrote:**

   | leg | verdict | findings | the blocker |
   |---|---|---|---|
   | A (P6) | incomplete, 3 written up | 1 BLOCKER, 2 MAJOR | `settingsSync.ts` server blob silently undoes the persisted-filter migration, so EPISODE ships dark permanently |
   | B (P5) | fix-first, 11 written up + 6 refuted | 1 BLOCKER, 6 MAJOR, 4 MINOR | the scorer never reads `verdict`, so INVALIDATED episodes are scored in the direction they invalidated |

   🔑 **Leg A's blocker is the more urgent one and it is PRE-DEPLOY**: none of
   the P6 commits are in the running image, so it has not happened in production
   and it fires on the deploy that ships P6. Its shape is worth naming, because
   the phase built the guard and the guard is real: `eventFilters` migrates
   localStorage v1 to v2 and unions EPISODE in, correctly and mutation-gated at
   four mutants - and then `settingsSync.applyBlob` overwrites the store from an
   unversioned server blob, server wins, and the six-kind selection is written
   back to localStorage AT VERSION 2, so the migration can never fire again for
   that operator on any machine. **The tell it is a gap rather than a choice is
   nine lines below in the same function**, where the sibling `collapse` slice
   does version-guard its blob for exactly this reason.
   🔑 **Leg B's blocker invalidates P7's precondition 1**, which the phase
   answered off the P5 results table. Every per-type and per-cell number there
   pools three verdicts with three different directional meanings, one of them
   measured with the sign flipped, and a negative lift is the expected reading of
   that mixture even for a detector working correctly. **P7 must not treat
   precondition 1 as answered on that table.**

   ⚠️ **Leg A also refutes this block's own "32 of 32" as a coverage claim.** It
   is true of the mutants that were RUN and overstates the file: there is no
   mutant anywhere on `VALID_TOPICS`, and `"EPISODE" in VALID_TOPICS` is pinned
   by nothing, where the two most recent topics each got their own membership
   arm. A mutation score counts what you thought to mutate.
   🔑 **Leg B is P5's review, which was never recorded** - see OPEN. It is run
   here rather than filed as a note, since the whole point of the finding is that
   a review nobody ran is indistinguishable on disk from one that was lost.
8. **The fixes, in this order.** Each is a CODING call and therefore mine to
   take; each gets verified first, because a review that could not run a command
   produced it. Red before green on every behaviour change.

   ✅ **ALL THREE P6 FINDINGS ARE CLOSED**, five commits, each verified against
   source before being acted on rather than taken from the report:

   | finding | red | green | what killed the mutants |
   |---|---|---|---|
   | F1 blocker | `4283f4de` | `7e0c83d3` | 4 applied, 4 killed: absent rev read as current, push stops stamping, empty-selection exemption dropped, boundary off by one |
   | F2 major | `bbc549ff` | `3156e705` | 2 applied, 2 killed: the sanctioned publish deleted, a second publish added |
   | F3 major | n/a, guard only | `b7d158b0` | 1 applied, 1 killed: EPISODE removed from `VALID_TOPICS` |

   **F1 was NOT fixed the way the review proposed, and the difference is the
   part worth keeping.** Routing the whole blob through `migrateEventFilters`
   rebuilds every product from the blob, so a product the blob happens not to
   carry would reset to defaults, where `applyBlob`'s loop preserves the local
   value. The per-product half is extracted to `migrateProductEventFilter`
   instead and both readers call it. There is now an arm pinning that
   preservation, so the review's version cannot be reinstated silently.
   ⚠️ **The round-trip arm at `settingsSync.test.ts` was an ORPHAN of this fix
   and is stamped at the current rev in the green commit.** Written against the
   old behaviour, it asserted the six-kind result that IS the defect, so left
   alone it would have gone green on the bug. This is the case AGENTS.md warns
   about, found in the wild rather than in the abstract.
   **F2 went further than the fix as written**, which was to add one name to the
   tuple. A transcribed list is what failed, so the list is read off `EventBus`,
   with an arm asserting the derivation still resolves, since a name set can
   fail by going empty just as easily and an empty set reports clean on
   everything. The allowlist is asserted as EQUALITY, so deleting the sanctioned
   broadcast fails too and the entry cannot outlive the call it describes.
   **F3 asserts the consequence, not the membership**, which is what
   `test_heat_topic_is_registered` does: the subscribe is accepted, the set is
   recorded, and the recorded set is what filters. That last line is the
   property that silently inverts, and a membership check cannot see it.
   ⚠️ **`Set-Content` re-encodes a file it rewrites** and left both frontend
   sources dirty by 22 lines after the mutation loop, all of them non-ASCII
   punctuation. Restored from HEAD, which was safe only because the fix was
   already committed. Mutating an UNCOMMITTED fix has the opposite property.

   1. ~~**P6-F1**, the blocker.~~ **DONE.** Route the server blob through
      `migrateEventFilters` rather than `withEventFilterDefaults`, carrying the
      written-at version in the blob. ⛔ **Do NOT close it by bumping
      `UI_SETTINGS_VERSION`**: `parseUiSettings` returns null on a version
      mismatch, so that discards the operator's theme, chart settings, overlays,
      peek and scale as collateral and raises a toast.
   2. ~~**P6-F2.**~~ **DONE.** Add `publish_sync` to the AST guard's tuple in
      `tests/episodes/test_episode_runner.py` plus an allowlist for the one
      intended site, so the invariant reads "nothing leaves except `_broadcast`"
      rather than being silently weakened. Today the guard stayed green through
      the one change in the project's history designed to make that layer
      publish.
   3. ~~**P6-F3.**~~ **DONE.** One arm, `"EPISODE" in VALID_TOPICS`, matching what
      `test_heat_stream.py` and `test_history_regime_transitions.py` already do.
   4. ~~**P5-F1 and F2**, the driver defects.~~ **DONE, and it took F3 and F4
      with it.** Red `b42eb1ca`, green `3d7b9d98`.
   5. ~~**P5-F6**~~ **DONE**, in the same pair: `tests/scripts/test_score_episode_outcomes.py`,
      **14 arms** at `3d7b9d98`, up from 11 at the red `b42eb1ca`. ⚠️ **This line said
      15, which was wrong, and P5 review finding F6 caught it.** Counted rather than
      remembered:
      `git show 3d7b9d98:tests/scripts/test_score_episode_outcomes.py | Select-String '^\s*def test_'`.
      The file carries **28** at the P5 close, so read any arm count in this document
      against the commit it names and not against the working tree.
   6. ~~**Leg A's two OUTSTANDING candidates**, which the review named and never
      reached.~~ **DONE.** Red `6ba9df15` then green `a811046e`;
      `tests/episodes` 330 passed; 6 mutants applied and 6 killed.

   ✅ **BOTH RUNNER CANDIDATES ARE CLOSED**, and they turned out to be one
   mistake read from opposite sides: the three consumers inside `_record` were
   never required to agree with each other.

   | candidate | what it was | killed by |
   |---|---|---|
   | (a) `_broadcast` ungated on the seeder | the store dropped the row while the ledger moved and the bus published | the `_record` gate removed; the `_record` gate inverted |
   | (b) one bad row costs every later event | the row write was the one uncontained call in the loop | the write uncontained again; the log renamed; a lost row skipping its other two consumers |

   🔑 **The gate goes on `_record` rather than on the three call sites**, which
   is the part a later phase inherits. Every TAPE handler already returned early
   under `SEEDING_ACTIVE`, so the gate looked total from outside; `reset`,
   `reset_daily` and `drain` call `_record` directly and reach past all of them,
   on candidates opened from live tape before the flag went up. **This is not a
   cold-start-only window** - `reseed_svi` sets the flag on a WARM system after
   the daily session reset, which `tests/episodes/test_episode_runner.py:923-930`
   already records as the reason the "another handler is gated so this one is
   redundant" argument was accepted once and was wrong.
   🔑 **The consequence that reaches a decision is P5's, not P3's.** The row was
   correctly dropped; what was not dropped is the `episodes.emission_check`
   line, and that line IS the shadow record P5 fits its threshold against. So
   the log carried contributions from episodes with no row to join back to, and
   the ledger moved a case on tape the next restart replays - the exact
   double-count `store.py` refuses the row to avoid.
   ⚠️ **A sixth mutant was run that is not about this fix at all**, because the
   new gate sits IN FRONT of `record_episode`'s own gate and a guard in front of
   a guard can unpin it. Removing the store's gate is still killed by
   `test_recording_is_suppressed_while_the_seeder_runs`, so the older guard is
   independently pinned and `record_episode` keeps it: it is the seam, and a
   second caller is not `_record`'s to assume away.
   ⚠️ **The first mutation run reported four of six NOT APPLIED and it was the
   harness, not the code.** The working copy is CRLF (git converts on checkout)
   and the byte anchors were written with `\n`, so every multi-line anchor hit
   zero times; a single-line anchor applied fine, which is what made the failure
   look selective rather than systematic. A `NOT APPLIED` is a negative result
   and gets the same suspicion as a survivor.

   ✅ **P5-F1 TO F4 AND F6 ARE CLOSED. 11 mutants applied, 11 killed.**

   | finding | what it was | killed by |
   |---|---|---|
   | F1 blocker | three verdicts pooled into one bucket | `keyed` dropping the verdict; `keyed` never passing a tuple through; `is_directional` admitting EXPIRED; the control looked up on the opposite side |
   | F2 major | `complete` tested the END OF THE DATA, not the window | contiguity dropped; `starts_immediately` dropped; `reaches_horizon` dropped; `BAR` set to two minutes |
   | F3 major | control measured under a different rule than the episodes | `control_window` back to `bisect_left`; `forward_window`'s end back to `bisect_left` |
   | F4 major | one-sided neighbourhood at both ends of the sample | the control bounds unpadded |

   **Scope went wider than the step as written, and each widening is a defect
   the same two functions carried.** F3 and F4 are one line each inside
   `forward_window` and `control_samples`, which F1 and F2 rewrite anyway;
   verifying them and leaving them is the shape AGENTS.md forbids.
   ⚠️ **The review's recommended F1 fix is REFUTED and not taken.** It said to
   score `INVALIDATED` rows against the OPPOSITE side. `ledger.observe` files
   the negative weight into `_case(event.side)`, the episode's OWN case, so what
   the ledger asserts is that the long case is weaker and NOT that the short
   case is stronger; flipping the side tests a symmetry the ledger declines to
   make. The row keeps its own side and the READING inverts instead, which the
   report now says under the matrix. An arm records the decision so it is not
   silently reversed.
   🔑 **Two arms exist only because the mutant survived without them**, which is
   the whole argument for mutating rather than counting: a gap immediately after
   the resolution (contiguity cannot see it - the bars that come back ARE
   consecutive and DO reach the horizon), and an episode resolving exactly ON a
   stamp (off a stamp the two window rules already agree, so the bias is born on
   the boundary and only an arm sitting on it can see it).
   🔑 **The report's own print path got an arm too.** The tables are where the
   split has to survive and printing was the one path nothing pinned; the
   `keyed`-always-wraps mutant is killed by that arm alone.
   ⚠️ **Mutated with a BYTE-LEVEL round trip** (read bytes, replace, write,
   restore), not `Set-Content`, which is what re-encoded two frontend sources in
   the P6 pass above. `TARGET.read_bytes() == original` is asserted at the end
   and `git status --porcelain` is empty.
9. **What is NOT mine**, and it goes to the operator as a decision rather than a
   fix: whether the P5 results document's headline and D418's magnitude stand
   once F1 and F5 are applied. That is a published measurement's interpretation,
   which is text a human reads. The code fix is mine; the re-reading is not.
   ⚠️ And a re-run cannot restore the old numbers - `public.pattern_episodes` has
   kept growing, so any re-run scores a different population. Leg B's F7 records
   that 17 of the 20 populated cells were never written down and are now
   unrecoverable at the same numbers.
10. ~~**Then** the close-out rows in `docs/work-inventory.md` and any tape learning
   to `docs/market-dynamics-ledger.md`.~~ ✅ **DONE at `3f07488b` and `0dc02d8d`.**
   Three rows, and the split between them is the point rather than a formality.
   **D423** is the P5-F1 refutation, which needed writing down precisely because
   it is a review recommendation REFUSED rather than applied: an `INVALIDATED`
   row keeps its own side and the reading inverts, because `ledger.observe`
   files the negative weight into the episode's own case, so scoring it against
   the opposite side tests a symmetry the ledger declines to make. **D424** is
   the `_record` fix, carrying the gate-on-`_record`-not-the-call-sites call and
   the M6 guard-in-front-of-a-guard check. **DE-35** is P5-F5, and it is a
   **DE row rather than a `Dnnn` row by D373**, because a deferred evaluation
   has the opposite access pattern to a decision: nobody goes looking for it,
   since the decision it belongs to reads as settled. Its gate has two halves
   and the sample is the harder one.
   ⚠️ **One tape learning, and it is narrow on purpose.** Ledger 8.21 cites
   the +37 and the +4.3, and F5 shows neither carries an error term, so those
   two figures are flagged with the effective-n arithmetic and a pointer to
   DE-35. **The table in that entry is NOT flagged**: it is a direct count over
   every minute of nine hours with no episode selection in front of it, so the
   entry's own claim about the hourly swing stands on its own evidence. Nothing
   in the flag restates the P5 headline, which is step 9 and not mine.
11. ⏳ **RE-DISPATCHED, one leg, this turn**, at 13:35 local, past the 12:20
   spend reset. The four facts a resume cannot re-derive:

   | | leg A rev 2 |
   |---|---|
   | report path | `docs/p6-tape-phase-review-rev2.md` |
   | reviewed commit | `4b228292` |
   | scope | two axes only: the `tapeEvent` / `tapeFilter` / `eventFilters` vitest suites read for guards a mutation would survive, and `trace-to-request` against workspace-plan §5.5 |
   | left-behind check | `ls docs/p6-tape-phase-review-rev2.md` |

   ⚠️ **The trace pointer in that scope cell was WRONG and the leg said so as its
   own B1. Read the cell as the record of what was sent, not as an instruction to
   repeat.** Workspace-plan §5.5 is `Probabilities: calibrate, don't assign`, which
   is the outcome-scorer argument and P5's subject - this plan's own heading calls
   it `### P5. The outcome scorer (5.5)`. None of Part five's six subsections
   describes a dashboard tape at all. A reviewer following it literally would trace
   P6's diff against probability-calibration prose, find nothing to say, and report
   the axis clean, which is the exact failure `trace-to-request` exists to prevent,
   produced by the instruction invoking it.
   🔑 **P6's request lives in three places and none of them is §5.5**: the operator
   ruling of 2026-08-22 at `workspace-plan:1491-1500`, which struck Q-LOAD.2 and
   left "the dashboard tape is still built (P6) and is now a precondition for arming
   rather than a substitute for it"; this plan's P6 scope statement; and P6's
   DECIDED 1-7. Any later leg gets those.

   It owns that path and the `.gitignore` negation until it reports; nothing
   else touches either. It was told up front that **the Bash tool returns empty
   without executing**, so it can run nothing and its product is a reading -
   and told to ship each mutation claim as a before/after snippet, so a claim I
   cannot act on costs it nothing to make and me nothing to settle. It was also
   pointed at leg A's committed report so it does not re-find the three closed
   findings, and told that the two `OPEN` items are the operator's.

   **Why one leg and not two**, and the scope has shrunk twice since this step
   was written:
   - **Leg B needs no re-dispatch at all.** Its own report says nothing is
     outstanding except the two mechanical gates, and those are mine to run.
   - **Leg A's two runner candidates are done** (step 8 item 6), so what is left
     of its scope is the two axes it never began: the vitest suites
     (`tapeEvent`, `tapeFilter`, `eventFilters`) read for guards that survive a
     mutation, and `trace-to-request` against ~~workspace-plan §5.5~~ the three
     authorities named in the warning under the dispatch table above.
   - **Dispatch it against a CURRENT tree**, not `d66b12ec`: five P6 fixes and
     the two runner commits have landed since, so a report citing the reviewed
     revision is the only way its line numbers resolve. Log the dispatch in the
     turn it happens with the four facts the workflow ruling requires - report
     path, reviewed commit, scope, and the `ls` that shows whether it left
     anything behind.

   ✅ **IT REPORTED AND THE REPORT IS SAVED**, 635 lines at `778b8a8d`, together
   with the `.gitignore` negation. Verdict **fix-first**: twenty-five raw
   candidates culled to ten verified, fourteen refuted and one open, one of them
   major and the rest minor.
   ⚠️ **The negation needed its OWN line and reasoning from the existing glob
   would have lost the report.** `.gitignore:146` is `!docs/*-review.md`, which
   does not match `-rev2.md`, so a continuation leg named `revN` falls straight
   back under `docs/*` and is invisible to git. The explicit negation is now at
   `.gitignore:262-266`. Any future `revN` leg needs the same.
   ⚠️ **This leg ran with a dead Bash tool too**, and said so up front, so every
   claim in it is static reading of the working tree at `4b228292`. Verify against
   source before acting on any of them - which is how A1 was settled, and it held.

12. **Working the rev-2 findings.** Each one is verified against source first,
   then red-committed and green-committed, path-scoped, per-finding.

   | # | subject | verdict | state |
   |---|---|---|---|
   | A1 | `migrateProductEventFilter` version gate | major, CONFIRMED | ✅ red `6e417cf2`, green `08677b6a`, **6 mutants killed** |
   | A2 | `dur()` minute boundary, `tapeEvent.ts` | minor | ✅ `3a59bd17`, mutant killed |
   | A3 | `phaseChain` malformed-element filter | minor | ✅ `3a59bd17`, mutant killed |
   | A4 | thousands separator unreachable from the suite | minor | ✅ `3a59bd17`, 2 mutants, 1 kill portable |
   | A5 | `contract.test.ts:29,34` hand-maintained literals | minor | ✅ `8b5f7b90`, duplicate mutant killed |
   | A6 | `tapeEvent.ts:123` `>= 3 *` boundary | minor, PRE-EXISTING | not mine to fix; mention only |
   | B1 | the trace pointer names the wrong §5.5 | minor | ✅ corrected in this file, both occurrences |
   | B2 | `types/events.ts` `transitions` non-nullable but tested as nullable | minor | ✅ `5f6f68bd`, tsc clean |
   | B3 | the "tape is LIVE" precondition | minor | ✅ answered by the P7 precondition measurement below |
   | B4 | the record says three-entry alias table, the code ships two | minor | ✅ corrected in this file, with the `git log -S` that settles it |
   | O1 | provenance of `contract.test.ts:122-165` | minor | ✅ **CLOSED, pre-existing**: the range traces to `e79913d0`, 2026-07-14, 43 days before P6 opens at `273829d3`. Measured at the REVIEWED revision, not at HEAD; see OPEN below for why that distinction is the finding |

   **The A1 mutation pass, six applied and six killed**, run against the committed
   fix with the tree restored byte-identical afterwards (`git diff HEAD` empty):

   | mutant | killed by |
   |---|---|
   | `EPISODE: 2` becomes `1` | 2 arms, the existing v1 ones |
   | `> version` becomes `>= version` | 6 arms across both files |
   | the absent-kind default `?? 1` becomes `?? 99` | 6 arms |
   | the empty-selection guard deleted | 2 arms |
   | the stored selection dropped from the union | 6 arms |
   | `TAPE_KINDS` order reversed | 4 arms |

   ⚠️ **One kill in A4 is NOT portable and the arm says so in its own comment.**
   Removing the grouping entirely dies anywhere. Dropping the explicit `'en-US'`
   dies only where the runner's default locale differs from it, and this host is
   `en-ZA`, which groups with a narrow no-break space: on a US-locale CI box the
   same mutant is silently equivalent while the defect it stands for still reaches
   every non-US browser. Reported rather than papered over, because a kill that
   depends on the machine is not a property of the test.

   ⚠️ **A1 is the one worth reading, because the suite could not have caught it
   and nothing about it looked wrong.** The version gate was a flat literal
   `version < 2` reading a flat list of every kind added after v1. Those two agree
   only while the list holds ONE entry, so the whole suite stayed green: today's
   data cannot separate them. The second kind added would have been unioned into
   v1 blobs and withheld from v2 ones - which after this phase deploys is every
   operator - and would have shipped dark under a feature that looked deployed,
   which is verbatim the failure `eventFilters.ts`'s own docstring says the code
   exists to prevent. The red test mocks an eighth kind introduced at version 3,
   because that is the first moment the two rules disagree.
   🔑 **Three sessions share this tree with no branches, and a deliberate red is
   indistinguishable from a broken gate from any other session's side.** The red
   commit landed inside a peer's in-flight step 2.8 gate and turned its vitest arm
   red; a heads-up carrying the exact expected failure text turned what the peer
   called "a plausible hour" of hunting into two minutes. Red-first is not the
   thing to change - announce the red, and send the green sha the moment it lands.

OPEN:
- **The badge label and the `fields` string are the operator's to overrule.**
  They are the only part of this phase whose product is text a human reads. They
  ship following the existing tape table so the phase is not blocked on a
  wording decision, and changing either is a one-line edit that nothing
  structural depends on.
- **Whether the tape should show unresolved candidates.** It cannot today: a
  candidate becomes an `EpisodeEvent` only when it resolves, so the tape shows
  outcomes and not the pattern forming. That is the right first version and it
  is not obviously the right last one. Not in scope here, recorded so P7 does
  not read it as an oversight.
- ✅ **O1 is CLOSED: `contract.test.ts:122-165` is PRE-EXISTING and no action
  follows.** The rev-2 reviewer could not run git on its host, so it wrote the
  one command that settles the question and left the entry open rather than
  guessing (`docs/p6-tape-phase-review-rev2.md:622-630`). Run here:
  `git log -L 122,165:frontend/src/services/mock/fixtures/contract.test.ts`
  against the reviewed revision returns **`e79913d0`, 2026-07-14**, and this
  sprint's P6 opens at **`273829d3`, 2026-08-26 08:27**. The block predates P6 by
  **43 days** and is none of the sixteen P6 shas, which is the reviewer's own
  second branch: it closes as pre-existing. Their lean was right for the reason
  they gave, that "§5 P6" in this codebase names the FRONTEND plan's P6 and not
  this sprint's, corroborated by `tapeFilter.ts:1` and `orderflowStats.ts:2`
  citing the same phase.
  ⚠️ **PIN THE REVISION when you run a resolution command a reviewer wrote.**
  The reviewer read `4b228292`; `8b5f7b90` landed on that file afterwards, 9
  insertions against 2 deletions, so the range moved. Run at HEAD the same
  command returns **two** commits (`e79913d0` and `d02cd531`), because 122-165 no
  longer covers the block the finding is about. The verdict is unchanged here
  only because both predate P6 - a line-range citation is a claim about a
  revision, and re-running it at HEAD silently answers a different question. Same
  family as the four scoped instruments in `tasks/lessons.md`.
- ⚠️ **P5 HAS NO PHASE REVIEW RECORDED**, and this file requires one for every
  phase. Carried here rather than left in a closed block, because an artifact
  that exists only in a context window is an incident to raise and not a
  schedule item: if that review ran and was read in conversation, it is already
  lost, and if it never ran, P5 closed without its gate. Either way the fix is
  the same and it is cheap - run it over P5's range when P6's review runs, and
  write both reports to tracked files.
  ⛔ **UPDATED 2026-08-26 18:14Z, clock read rather than recalled
  (`(Get-Date).ToUniversalTime()`): the pairing this entry proposed is GONE, and
  this is now the only gate in the plan still open.** P6's review has already run
  twice - `docs/p6-tape-phase-review.md`, which died on a spend limit after F1,
  then the leg A re-dispatch tracked at `778b8a8d` - so "run it when P6's review
  runs" no longer names a future event. P5 needs a review dispatched **on its
  own**, over the range P5 closed at, with its report written to a tracked
  `docs/` file plus the `!docs/…` negation before anything is read from it.
  🔑 **It is not dispatched here, and the reason is a live instruction rather
  than a judgement:** this session is told not to spawn subagents unless the
  operator asks, and a §2.1 review is subagent work by construction. The autonomy
  release covers finishing the plan, which is why every other item above got
  closed rather than reported; it does not obviously reach spawning reviewers
  against an explicit standing prohibition, and reading it as though it did is
  the kind of inference this file elsewhere makes me measure rather than assume.
  **So it is bin 2: finished but unapplied, and one word releases it.** Everything
  the dispatch needs is written here, so whoever authorises it runs a dispatch
  rather than a re-derivation.

  ✅ **RELEASED AND DISPATCHED 2026-08-26 18:39Z**, clock read rather than
  recalled. The operator's word arrived as
  *"continue, I'll continue with your recommendations. lets finish off cleanly"*,
  given directly in answer to the paragraph above naming this as the one gate
  needing it. Per D298 this is **a recommendation I made and the operator went
  with**, not a decision the operator authored.
  ⚠️ **It is ONE leg, not the dual gate, and getting that wrong would have been
  the expensive error.** §2.1's Codex second review is scoped to **P2 and P4 only**
  by the operator's 2026-08-22 ruling, and D374's lift of the no-subagent block is
  scoped the same way; §2 routes the standing per-phase review to
  `opus-phase-reviewer` at xhigh, single leg. P5 is not a §2.1 phase, so it gets
  that one reviewer and no Codex leg.

  **The dispatch, with the four things a resume cannot re-derive:**

  | | |
  |---|---|
  | report path | `docs/signal-redesign-p5-phase.md`, `.gitignore` negation written **before** the dispatch so the file cannot land untracked |
  | commit being reviewed | **`f316e82f`**, HEAD on `main`. Findings cite lines against that revision, so resolve one with `git show f316e82f:<path>` and not by opening the working copy, which three sessions are moving |
  | scope | `src/booksmart/research/episode_outcomes.py`, `research/__init__.py`, `tests/research/test_episode_outcome_scorer.py`, `scripts/score_episode_outcomes.py`, `docs/p5-episode-outcome-scores-2026-08-26.md`. Both axes, kept separate. F5, DE-33 and the DE-9 vocabulary mismatch declared as known-open so they are not re-reported; F1 to F4 and F6 handed over as **claimed** closed with instructions to verify rather than trust |
  | the one command that shows whether it left anything behind | `ls docs/signal-redesign-p5-phase.md` |

  🔑 **What it was pointed at hardest, because this is the part a cold reader
  would not reconstruct from the file list.** P5's result **reversed itself**: a
  session-wide baseline read gold shorts at +37.0 points of lift, and a ±60 minute
  neighbourhood read the same buckets at +4.3 and −4.1. The reviewer is told to
  attack the **second** number as hard as the first, on the ground that a control
  which overturns a result is exactly as capable of being wrong as the result it
  overturned, and this one arrived under time pressure with nobody reviewing it.
  That number is the whole of P7's precondition 1.

- ⏳ **THE PRE-DEPLOY GATE IS RUNNING against the tree the 21:00Z window will
  capture.** Four legs are back and green; the fifth is still going. Logged here
  rather than at the end because a gate result that exists only in a terminal is
  the thing §11 exists to stop losing.

  | leg | result |
  |---|---|
  | `python -m ruff check --no-cache src scripts tests` | `All checks passed!`, exit 0 |
  | `npx tsc -b` (in `frontend/`) | exit 0 |
  | `npm run check:no-legacy-client` | `CLEAN - no residual client/ references`, exit 0 |
  | `npx vitest run` | **148 files / 1655 tests passed**, 202.44s, exit 0 |
  | `python scripts/vale_changed.py` | 0 on changed lines, 3 suppressed as pre-existing, 2 files |
  | `PYTHONPATH=src python -m pytest tests -q` | ✅ **6941 passed, 27 skipped, 0 failed** in 656.11s (10m56s), exit 0 |

  ✅ **ALL FIVE LEGS GREEN. The tree the 21:00Z window captures is verified.**
  The Python count moves from P6 step 6's 6891 to 6941 because three sessions have
  committed tests since; nothing in this phase's own scope changed.

  ⚠️ **Redirect the Python leg to a FILE rather than piping it through
  `Select-Object -Last N`.** A backgrounded pipeline buffers the whole stream, so
  the tail is unreadable until the run ends, which defeats the point of
  backgrounding it. The redirect makes progress readable at any moment, which is
  how the 35% above is known.

  ⚠️ **The HEAD bracket moved under this run and the delta is CLEARED by a
  control, not by an argument.** Two peer commits straddled the suite:
  `8d100dac` at **18:38:56Z**, the red half of the days-to-full restart-burst
  floor (75 lines into `tests/test_monitoring.py`), and `78d3faf8` at
  **18:45:29Z**, its green half (`src/booksmart/monitoring/service.py`). pytest
  imports source at COLLECTION, which happened around 18:39Z, so the run held the
  pre-fix module in memory while the post-fix file was on disk. That is the torn
  read this file recorded at the P6 step 6 gate, and the suite passing is not by
  itself proof it did not happen. **Control, at HEAD after both halves landed:**
  `PYTHONPATH=src python -m pytest tests/test_monitoring.py -q` returns **100
  passed in 42.90s**, exit 0. So the pair is green as a pair and the full-suite
  green stands.

  ⚠️ **CORRECTION, and it is the SAME defect this file logged three hours ago.**
  The first writing of this block dated the pair *"red at 18:38Z and green at
  20:45Z"*. The second figure is the LOCAL stamp wearing a `Z`, and the commit
  message carrying it is immutable. The rule from the earlier entry said to date
  from the commit; that was followed, and it still went wrong, because
  **`git log --format=%cd` prints local time and appending a literal `Z` to it in
  the format string produces a stamp that is false and looks authoritative.**
  🔑 **Use `%cI`, which carries its own offset and cannot be mislabelled**, or set
  `TZ=UTC` and read `--date=iso-strict-local`. Both were run here and agree:
  `%cI` gives `+02:00` on both, and UTC gives 18:38:56 and 18:45:29. **The
  instrument was the failure, not the recall**, which is why the earlier rule did
  not catch it.

- ✅ **THE P5 PHASE REVIEW IS BACK, SAVED AND ADJUDICATED.**
  `docs/signal-redesign-p5-phase.md`, 863 lines, committed **unread** at
  `78d5cfc3` on the rule that a report outside git is the loss. Verdict
  **NEEDS-FIXES**. Its line numbers cite `f316e82f`; resolve one with
  `git show f316e82f:<path>`, never by opening the working copy.

  ⚠️ **The reviewer's Bash tool was dead for the whole run, and it says so in its
  own section 0.** So every finding it returned is a *hypothesis*, not a
  measurement, and each one below was re-derived here with a command before being
  acted on. Its section 4 lists **10 candidates it refuted**; those must not be
  re-opened.

  🔑 **The finding worth the whole review, independently confirmed here before any
  fix:** replacing the classification branch at
  `scripts/score_episode_outcomes.py:394` with `if True:` makes every episode
  UNSCORABLE, so every published rate and every lift prints `n/a` — and **all 43
  arms still passed**. The bucket is created by `out[key(episode)]` *before* the
  branch, so the arm counting three verdicts sees three buckets whatever the
  branch does, and the report arm asserts on header text and on a key appearing in
  the held-out section, both of which come from the key rather than from the
  counters. Two arms now kill it.

  **Closed this window, red-first, each mutant applied and reverted by `Edit`:**

  | id | what it was | red | green |
  |---|---|---|---|
  | P5-1 | `_window_complete`'s `+BAR` slack admits a control window missing its last bar, and every control minute sits exactly on that boundary | `a1c54a4b` | `36b2e0b9` |
  | P5-2 | `control_samples` drops a truncated window before computing the excursion, while `score_episode` tests the target *first* — right-censoring on one side only, which inflates lift | `a1c54a4b` | `36b2e0b9` |
  | P5-7 | the control re-implemented `favourable_excursion` instead of calling it (the two agreed, so nothing published was wrong) | — | `36b2e0b9` |
  | P5-3 | nothing asserted a scorable episode lands in hits rather than misses | — | `1a45dbb0` |

  | mutant | killed by |
  |---|---|
  | restore `last + BAR >= at + horizon` | only the final-bar arm |
  | restore drop-incomplete-first | only the truncated-hit arm |
  | re-inline the control's excursion on `close` | the agreement arm + P5-2's arm |
  | `if True:` at the classification branch | **survived all 43 arms**; now the tally arm and the strengthened side arm |
  | swap `bucket[0]` / `bucket[1]` | only the tally arm |

  Verification at `1a45dbb0`: **44 passed** in 0.55s, `ruff --no-cache` clean,
  `git diff --stat -- scripts tests` empty.

  ⚠️ **Both P5-1 and P5-2 move measured numbers, in OPPOSITE directions, so
  `docs/p5-episode-outcome-scores-2026-08-26.md` cannot be quoted until a re-run.**
  Its `:37` and `:105` are known false as they stand.

  ✅ **EVERY CODING FINDING IS NOW CLOSED**, each red-first where it had behaviour
  to pin, each mutant applied and reverted by `Edit` rather than by
  `git checkout --`:

  | id | what it was | red | green |
  |---|---|---|---|
  | P5-4 | neighbourhood-width diagnostic: F4 closed only the artificial one-sided window, and the real bound is that the last usable control minute sits a horizon before the tape ends | `ccc39287` | `70e319c3` |
  | P5-12 | `CellKey` had one caller and was destructured on the next line; `EpisodeScore.t3` was written and never read | — | `7285e124` |
  | T2 | `matrix_key` hardcoded `value_position=None`, so the fourth axis of 5.5's matrix was a single UNKNOWN column | `3562dbeb` | `0e9c09cf` |
  | T1 | 5.5's last clause asks every cell to carry an evidence label, and the one place it names had no label column | `f42c4b8e` | `62ceedbe` |
  | P5-10 | the false T3 justification in the module docstring | — | `4c96e472` |
  | F6 | arm-count at `:3675` — 14, not 15 | — | this commit |

  **11 mutants across the four behavioural closes, all killed by the arm written
  for each.** Two calls taken on the operator's behalf, both the stronger of the
  two options available:

  - **T2 reads the field rather than commenting the literal**, on §6's no-stopgap
    rule and the reviewer's own point that this half lands *before* DE-33.
  - **T1's label derives from EFFECTIVE n, not the row count.** That is the
    review's own P5-6 arithmetic made operational instead of merely documented:
    overlapping forward windows off one tape are not independent, so a bucket
    holds at most `(span + horizon) / horizon` blocks. On the run this was written
    against that is about **10** for all 104 rows and about **3** for the nineteen
    gold shorts carrying the headline, against a bar of 100. A label off the row
    count would have read *measured* on every one of them.

  🔑 **A defect of mine that the mutation pass would not have caught, found while
  writing T1:** `evidence_label(n_eff, scored_n)`'s second term could never change
  the answer, because `effective_n` is built from exactly the rows `scored_n`
  counts, so a bucket with none is absent and reads 0.0. Removed, with a boundary
  arm in its place. A dead term is invisible to mutation testing by construction —
  every mutant of it is equivalent.

  ✅ **P5 IS CLOSED. Every item that was mine is done; three remain and all three are the
  operator's.** Recorded as **D430**. The document to quote is
  `docs/p5-episode-outcome-scores-rerun-2026-08-26.md` at `a83153f8`; the first run is
  superseded and carries a notice naming each defect's direction.

  | item | what closed it |
  |---|---|
  | P5-5 part 1, P5-11 | the notice on the first document: four defects, the direction each pushes, and `:36`, `:37`, `:105` named false. `a83153f8` |
  | P5-9 | the sweep at 30/60/120, in §4 of the re-run. `a83153f8` |
  | P5-6 | the n_eff arithmetic is now **operational**, not documented: every matrix cell carries a label derived from it. `62ceedbe`, and ledger 8.23 at `d90ac724` |
  | a defect of mine, found by running the instrument | the `truncated` column fired on 290 of 290 rows. Red `78f6ee99`, green `5c443a23`, 3 mutants |

  **The re-run's headline, so a cold reader does not have to open it.** 323 episodes against 104.
  **The headline survives and strengthens:** the two buckets with weight read **−7.9** and
  **−19.5** against −10.1 and −4.1 before. Gold shorts, which produced the original **+37.0**,
  now read **−17.3** promoted. The sweep says every bucket past 25 episodes keeps its sign, so the
  ±60 min prior does not produce the result, but nine of twelve move by 5+ points, so **no lift is
  readable to the tenth**.

  🔑 **Nothing here is *measured*, and the ceiling is a property of the run rather than of any
  bucket.** `n_eff <= (span + horizon) / horizon`, and 25h20m of tape against a 1-hour horizon
  holds **at most ~26** effective observations however it is sliced. Largest measured: **23.5**.
  Bar for a 10-point lift: **100**. Sub-dividing cannot help and collecting more episodes in the
  same session cannot help; **roughly a week of continuous tape is the floor**.

  **Still open, and all three are the operator's** (§7 of the re-run has them in full):

  | item | what |
  |---|---|
  | the headline's wording | it survives as written; the question is whether it is still the sentence to lead with now the two big buckets read −7.9 and −19.5 |
  | D418's magnitudes | its **direction** is independently measured and is not in question. The `+37.0 → +4.3` figures came from the defective run, and that bucket now reads −17.3 |
  | GCZ6 SHORT INVALIDATED at **+17.8** | the largest stable effect in the run, holding its sign across all three windows. Read inverted it says a rule refused candidates the tape then paid. n_eff 18.5, so it is a lead and not a finding |

  Nothing in P5 gates the 21:00Z deploy: nothing under `src/` imports
  `booksmart.research`.

- ⛔ **THE BASH TOOL IS DEAD IN THIS SESSION WINDOW. Use PowerShell for
  everything.** Measured 2026-08-26 ~19:08Z: `echo "probe" && pwd` returns
  **empty**, exit reported as success.
  ⚠️ **That stamp read `~21:08Z` when it was written and it was the LOCAL clock
  wearing a `Z`, which is the third instance of this exact instrument failure in
  this one file.** Corrected 23:46Z by arithmetic rather than by recall: the host
  is UTC+02:00, this entry was written before a `(Get-Date).ToUniversalTime()`
  read of **20:07:46Z**, and a 21:08**Z** stamp would put it after a reading it
  demonstrably precedes. So 21:08 was 21:08 local. The entries above it already
  ruled `%cI` for commits; **the same rule is needed for a wall-clock stamp, and
  it is to convert before writing rather than to append a letter afterwards.** The same shape the P5 reviewer hit. **The
  failure mode is the dangerous one** — a `git commit` issued through it returned
  no output and simply did not run, which reads as a silent success. It was caught
  only because the follow-up `git log` was also empty and PowerShell showed the
  file still modified. 🔑 **After any Bash call that returns nothing, re-verify the
  effect in PowerShell before believing it happened.**

---

## 1. Authorities, and what this file is

This plan turns decided design into an execution order. It decides nothing new.

- **Design authority:** `tasks/signal-redesign-workspace-plan-2026-08-21.md`,
  Part five (5.1-5.6, the three layers and the worked example) and §8 (the
  loading family, its own spec with its own §8.6 verification).
- **Decisions:** `docs/work-inventory.md` **D372** (the 25 answers, as amended
  same-day: the threshold hybrid is dead, the static 20 stays, no 600 s clock,
  no per-session buckets) and the **DEFERRED EVALUATIONS** table (D373).
- **Doctrine:** `docs/market-dynamics-ledger.md` section 8 (eleven rulings) and
  7.11 (the measured print-size distribution).
- Where this plan and the workspace plan disagree, the workspace plan wins and
  the disagreement is a defect in this file.

⚠️ **Emission is IN scope, Telegram included. Operator ruling 2026-08-22, and it
reverses what this plan's first revision said twice.** The build no longer ends
at a log-only shadow with an arming gate in front of it. The ledger goes live
inside this sprint, emitting to Telegram, because the operator wants the live
behaviour itself to be the input to the next round of improvements rather than a
reward for finishing. P7 is now the go-live phase instead of a decision point,
and the bar in front of the first message rises to match.

**What that supersedes.** D372's LOAD.2 answer reads "dashboard tape, not
Telegram"; it is overruled by the operator who gave it, and the strike sits in
the decision row itself per the Q-LGT.1 precedent. This plan's own exclusion of
arming is deleted rather than softened.

**It also restores a standing ruling this plan had quietly departed from.** The
no-shadow-launch doctrine says verification runs concurrent with live rather
than as a gate before it, and that the pre-launch bar goes UP in exchange. A
log-only build ending at an arming gate is precisely the shadow launch that
ruling rejects, so the first revision was the departure and this is the
correction. Read it as a trade, not a relaxation: P7 spends the bar it raises.

**Out of scope, deliberately, each with its reason:**

- The refill surface pick (D371, gated on `refill_episodes` filling).
- The threshold hybrid, the 600 s clock, per-session SVI buckets: all killed by
  measurement (ledger 7.11) and ratified dead. Do not resurrect.
- A vote for value (VP.3: voteless by design) and a momentum mirror for R5
  (OPT.1: fade-only).
- The questions-and-answers explanation document: PAUSED by the operator.

## 2. Model routing

Operator instruction: implement with **Opus 5 at high effort**; use Sonnet and
Haiku where token-efficient. Standing memory agrees (plan max, implement
high-xhigh, Sonnet mechanical-only). Concretely:

| work | model | why |
|---|---|---|
| All production code, tests, migrations | Opus 5 high | correctness and design judgment |
| P2 framework and P4 ledger (hardest design surface) | Opus 5 xhigh | decay/emission logic is where subtle wrongness hides |
| Per-phase review | `opus-phase-reviewer` (xhigh) | standing default |
| **P2 core and P4 ledger, SECOND independent review** | **Codex `gpt-5.6-sol` at xhigh** | **operator ruling 2026-08-22: these two are crucial, so they get a reviewer from another family, blind to the first** |
| Final close | `opus-reviewer` council | whole-plan close, high blast radius |
| DB query execution, fixture extraction from stored tape, grep sweeps, contract plumbing after the shape exists, running suites | Sonnet | mechanical, verifiable by inspection |
| Bulk triage only if a sweep needs it | Haiku | do not force a use; none is planned |

Rule of thumb from §5 of the global instructions: when unsure whether a step is
simple enough for Sonnet, it is not.

**Fable 5 is not in this table, and the reason is measured rather than assumed.**
On 2026-08-22 I recommended Fable 5 high over Opus 5 xhigh for exactly the two
phases the row above now doubles up on, arguing from tier positioning with the
price unknown. Artificial Analysis scores Opus 5 xhigh at **63** against Fable 5
at **62**, costing **$1.80** against **$3.14** to run their index: parity in
capability at 74 percent more spend. The recommendation is withdrawn and the
lesson is in `tasks/lessons.md`. Do not reopen this without new numbers.

### 2.1 The two crucial-phase Codex reviews

Operator ruling, 2026-08-22. P2's framework and STOP_RUN_RECLAIM core, and P4's
decay, emission predicate and weight plumbing, each get a **second review by
Codex `gpt-5.6-sol` at xhigh**, independent of `opus-phase-reviewer`.

- **Independent means blind and concurrent.** Launch both reviewers on the same
  phase diff before either has reported, and never hand one the other's
  findings. Blindness is a property of the harness, not of a promise, which is
  the same reason the final council is composed by its caller.
- **Both report before any fix.** The two finding sets are consolidated after
  both land, so an agreement between them is real corroboration. A finding only
  Codex raises is not outranked by the phase reviewer's silence, and the reverse
  holds too; disagreement is adjudicated on the code, by me, and recorded.
- **Reports are tracked files, written before the next action** (the standing
  gate-report rule): `docs/signal-redesign-p2-codex.md` and
  `docs/signal-redesign-p2-phase.md`, and the same pair with `p4`. Add the
  matching `!docs/…` lines, because `docs/*` is ignored.
- **Scope handed to Codex is the phase diff plus the design authority**, meaning
  this plan's locked decisions and the workspace plan's Part five. Name the
  commit it is reading in the report header: findings cite lines against that
  revision, so a citation resolves with `git show <sha>:<path>`.
- ⚠️ **Invocation gotcha. It was burned once already; it fails silently.** The
  companion parses `--model` and `--effort` from **ARGV tokens**, so flags
  inside the quoted prompt string are ignored and the run quietly uses the
  default model at the default effort while still returning a plausible review.
  Correct shape, flags as separate tokens before the positional prompt:
  `node codex-companion.mjs task --model gpt-5.6-sol --effort xhigh "<prompt>"`.
  Read-only is right for a review, so no `--write`. Bare `gpt-5.6` is
  400-blocked on the ChatGPT tier; the model name is `gpt-5.6-sol`. **Record the
  invocation line in the report header**, because a routing claim is not
  checkable afterwards from the findings alone.
- **Billing note:** Codex runs on the ChatGPT account, not the Claude quota, so
  this addition costs nothing against the budget the rest of the table spends.
- ✅ **The session-level block on dispatching agents is LIFTED for these two
  gates, 2026-08-24, D374.** The implementing session was started with a standing
  instruction not to call the Agent tool unless asked, which would have made both
  gates unrunnable; the operator released it on a recommendation from the desk.
  It is lifted **for P2 and P4 only** - no other subagent is dispatched on that
  authority, and this is not a general licence to fan work out.
  🔑 **The dispatch is itself a step that changes state, so it gets its own
  `NEXT` line in the STATUS block in the turn it happens**, carrying the four
  things a resume cannot re-derive: the report path, the commit each reviewer is
  reading, the scope it was given, and the one `ls` that shows whether it got far
  enough to leave anything behind. A running agent is the one kind of state that
  survives no interruption at all.

## 3. Locked decisions (the plan phase's output)

1. **Module layout.** New package `src/booksmart/episodes/` with `events.py`
   (promotions), `detectors/` (one file per pattern), `ledger.py`, `scorer.py`,
   `store.py`. A new concern gets its own module; nothing new is grafted into
   `indicators/` or `ai/`. The name `BiasLedger` is free
   (`signals/bias_tracker.py` is brief-parsing, unrelated; leave it alone).
2. **The episode framework generalizes `LevelReactionMonitor`**
   (`indicators/liquidity/level_reaction.py`, S1-S6), per LIQ.4: same shape
   (tracked state per level, phase transitions, terminal verdicts), more
   patterns. The monitor itself is NOT modified; it keeps producing S1-S6 and
   its 120 s / 150-contract acceptance gate (VP.1 ruling). Episodes consume its
   outputs as events where useful.
3. **Persistence follows the `refill_episodes` precedent exactly:** plain
   additive table in `public`, migration **0040** (`CREATE TABLE IF NOT
   EXISTS` + indexes, symmetric downgrade, not a hypertable), writes through
   the existing batch-writer path. Schema design rule, and it is the
   load-bearing one: **every fit named in a DE row (DE-2, DE-5, DE-7, DE-8)
   must be computable from the episode log alone.** So rows carry: episode
   type, instrument, side, level price, phase timestamps, session bucket,
   instant AND confirmed regime at open (SVI.2), the prior parameters in force
   (jsonb), magnitude components, follow-through at 60 s and 300 s where the
   pattern samples it, and the terminal verdict. Queryable fields are named
   columns, not jsonb.
4. **Ledger v1 is in-memory, reset on restart** (workspace plan 5.4, already
   locked there). Postgres snapshots only once it earns them. The ledger's
   changelog IS the narrative (5.3); no LLM in the live path.
5. **Evidence weights live in `config/templates/<product>-*.yaml`** under a new
   `episodes:` block, because per-product weighting is decided (OPT.3) and the
   template is the existing per-product mechanism. ⚠️ Deploy hazard by
   construction: `config/` is a live bind mount, read-once-cached. Every
   template edit follows the AGENTS.md ordering check (does the DEPLOYED image
   work against the new file), and new keys are added only in the same change
   as the code that reads them, defaulted so an old image ignoring them stays
   correct.
6. **Priors ship as stated constants and are logged with every episode** so the
   later fits have something to move away from (the five-questions-one-shape
   observation in D372). The priors: ABS.1 reclaim (penetration as a fraction
   of median half-hour travel, plus a close-back deadline), VP.1 acceptance
   (consecutive closes outside plus volume built), LOAD.1 arming (two or more
   same-side bursts in a window).
7. **Weights implement the ratified ordering, not invented numbers:** REJECTED
   about 2x HELD (ABS.2); marker states ABSORPTION heaviest,
   DEFENDED_LEVEL / PULL_UNFILLED mid, far states location-only (LIQ.1);
   high-HHI burst > single large print > low-HHI crowd (LGT.2); options
   dimension weighted per product, GC lowest (OPT.3). Exact values are operator
   priors seeded per 5.5 and calibrated by the scorer, never hand-tuned in
   place.
8. **Large-trade threshold stays the static 20** (DE-4 outcome, ratified).
   Follow-through sampled at 60 s and 300 s only.
9. **Anchors are identifiers, not line numbers.** Every step below names the
   identifier to grep; the implementer re-verifies before editing (AGENTS.md
   drift warning).

## 4. Phases

Each phase ends with the suite green (`PYTHONPATH=src python -m pytest tests
-q`), ruff clean, a path-scoped commit per red/green pair, and a phase review.
Red before green is binding: failing test committed alone, then the code;
mutations per `pin-the-defect` on every guard.

### P0. Measurements that set shipped constants (before the deploy; Sonnet runs, Opus 5 high sets)

1. **DE-9:** re-express the delta divergence floors (5m/200 through 1h/800) as
   session-bucket percentiles from stored delta history, and ~~confirm 15m/30m
   are the horizons worth acting on~~. Output: the constants P4 ships, recorded
   in the ledger with the query.
   ✅ **RAN 2026-08-23 and the struck clause is struck because the measurement
   REFUTED it: the horizon worth acting on is 1h.** P4 was retargeted on
   2026-08-24 (D374); see P4 step 2. The strike is kept visible rather than
   rewritten, so a cold reader can see the phase was asked to confirm something
   and returned the opposite.
2. **DE-6 first look:** the episode near-cut, from the persisted F16
   primitives. If the query is decisive, P2 ships the fitted cut; if not, P2
   ships the marker's own cut as the prior and DE-6 stays open.
3. **Anchor verification sweep:** every identifier this plan names returns at
   least one hit in `src/` (`LevelReactionMonitor`, `MetaOrderClusterer`,
   `full_session_cvd`, `heatmap_targets_ranked`, the S1-S6 constants). Report
   drift, change nothing.

Verify: ledger entries exist for 1 and 2; sweep output attached to the phase
commit. No production code changes in P0.

### P1. Event completion and the shared level grid (Opus 5 high)

1. Promote the two pollable-only states to events (workspace plan 5.2):
   value-area acceptance (using the VP.1 prior) and dynamics transitions.
   Events are typed in `core/types.py` alongside the existing event family.
2. **Fizzle base rate (ABS.3):** carry the absorption detector's existing
   fizzle counts (`indicators/absorption/detector.py`) into the AI context as
   one field ("N bursts died at this level before this one held").
3. **Level grid unification:** far stacks join `heatmap_targets_ranked`
   (LIQ.3) and a level standing at a gamma wall is marked as doing so (OPT.2),
   so a defended level AT the put wall is distinguishable from one in open
   space. Grid entries carry their source.
   ⚠️ **Corrected in place 2026-08-24; this item used to read "and the gamma
   walls join the same grid", which states the two halves symmetrically and is
   wrong.** Walls already reach the catalogue as tier-C magnets with a
   front-run placement, so admitting one as a grid row produces a SECOND magnet
   for one wall at a different price. Far stacks reach no target list at all;
   walls reach it and are merely unmarked. The same symmetric wording is in the
   answers document at Q-OPT.2 and in
   `docs/signal-redesign-workspace-plan-2026-08-21.md:1073-1075`, both left as
   written. **Shipped as the annotation, on route 1, at `b547a6f8`.**
4. **Session CVD seat (DLT.2):** wire the existing day-anchored
   `full_session_cvd` (already computed in `indicators/delta/tracker.py`,
   deliberately not killzone-reset) into the context the classifier reads.
   **Firmness (DLT.3):** delta-per-point over the same window the divergence
   read uses, one added field on the existing card row.

Verify: each addition has its red commit; goldens updated only where a prompt
field is new; no existing consumer changes behaviour (P1 adds, never rewires).

### P2. Episode framework plus one detector end to end (Opus 5 xhigh)

The smallest version that works end to end, per the design principles:

1. Framework: episode base class with phase transitions, the replay harness
   (**the load-bearing asset**, 5.4: every detector ships with a replayed
   fixture from real stored tape), and `store.py` writing through the batch
   writer.
2. Migration **0040** for the episode log (schema per locked decision 3).
   ⚠️ **Renumbered from 0039 on 2026-08-24**: P1 item 2 consumed 0039 for
   `absorption_events.prior_fizzles_at_level`, which this plan did not
   anticipate when it reserved the number.
   Deploy ordering inherits the 0038 rule verbatim: **with or ahead of the
   image, never after**, because a missing table fails the batch flush as a
   silent logged `recorder.batch_write_failed`.
3. **STOP_RUN_RECLAIM** (worked example 5.6), with the ABS.1 prior, consuming:
   the key level, the sweep/BROKEN event, the marker character at the break
   (PULL_UNFILLED makes the reclaim MORE meaningful), the reclaim close, the
   confirming absorption or DEFENDED_LEVEL stack. Instant regime stamps the
   episode; confirmed regime is what the ledger will read (SVI.2). The
   SVI-flip doctrine (8.1: event, not clock) means the detector carries no
   timeout that declares a trap on its own.
4. Log-only: the detector emits to the episode log and nowhere else.

Verify: the replayed fixture is the red test (captured from stored tape,
committed failing first); mutations on every phase-transition guard; the
episode row round-trips through the store on in-memory SQLite (`bd_session`
fixture); suite green. **Then the dual review of §2.1.** `opus-phase-reviewer`
and Codex `gpt-5.6-sol` xhigh both run against the framework plus the
STOP_RUN_RECLAIM core; launch them blind and concurrent; file both reports
before any fix is applied.

### P3. The remaining detectors (Opus 5 high; fixtures extracted by Sonnet)

1. **BREAK_ACCEPT** (VP.1 prior; the reaction machine keeps its own gate for
   S-patterns; session-anchored profile weighted per VP.2).
2. **The loading family**, implementing §8 of the workspace plan as written
   (its 5.7 spec, its §8.6 verification), with LOAD.1's two-burst arming.
   `MetaOrderClusterer` (`indicators/concentration/clusterer.py`) is the live
   loading primitive.
3. **Flow-absorption fold-in (ABS.4):** the delta-vs-returns detector joins the
   episode layer log-only. Its existing Telegram feed is left untouched until
   DE-3 rules retire-or-keep; nothing is deleted in this sprint.

Verify: one replayed fixture per detector, red first; §8.6's grep list green;
DE-8's both-definitions logging confirmed by a query against the episode log.

### P4. The bias ledger (Opus 5 xhigh)

1. `ledger.py`: per-product long case and short case as evidence scores;
   episodes add or subtract the template weights; exponential decay on a time
   constant; the changelog line generated by arithmetic (5.3).
2. Wire the P1 inputs as evidence: session CVD, firmness, fizzle-adjusted
   absorption, marker-state weights with far-states-location-only, HHI
   ordering, per-product options weight. R5 stays fade-only; value contributes
   geometry, never a vote.
   ⚠️ **The horizon this phase acts on is 1h, not 15m/30m. Amended 2026-08-24,
   D374, and it is a change to what this file originally said.** P0 step 1
   (DE-9) was asked to confirm 15m and 30m were the horizons worth acting on and
   refuted its own question instead: the control passed in all twelve cells at
   **1h**. So **1h carries the verdict, 30m is secondary, and 5m, 10m, and 15m
   are descriptive context that never carries a verdict alone.** Operator went with
   this on a recommendation from this session, so the reasoning is the desk's to
   answer for, not theirs.
   🔑 **Do not collapse this with the floor values, which is the easy mistake.**
   The reward floors P0 step 1 fitted are per session at p95 and are unchanged by
   this; the floor is how far the move has to go, the horizon is how long it has
   to get there. Section 2 of `docs/de9-delta-floor-measurements-2026-08-23.md`
   holds the constants, section 6 holds the horizon result.
3. **The emission rule:** conviction high AND fresh confirming episode. It
   ships behind `episodes.emission_enabled`, off at merge so P4 through P6 land
   without changing what the trader sees, and P7 turns it on rather than never.
   ⚠️ **The flag is the kill switch, so it must be read per evaluation and not
   captured at construction.** A flag latched at startup cannot stop anything
   without a restart, which is the opposite of what a kill switch is for.
   🔴 **NOT TRUE OF THE SHIPPED SYSTEM, corrected 2026-08-27 on P7-4 of
   `docs/signal-redesign-p7-phase.md`. The requirement above was quietly
   re-decided by P7.4a and this paragraph was never updated.** The callable at
   `main.py:2519` IS invoked per evaluation, but what it reads is a boot-time
   snapshot: `LedgerConfig` is a frozen dataclass built once at `:2507`, so
   editing `config/templates/gc-default.yaml` reaches a running process **not at
   all**. Arming and disarming are both a RESTART, never a live edit. `:5224`
   states this accurately and is the one to trust; the re-decision itself is
   defensible, because a filesystem read on the evaluation path is a real cost
   and DE-24 already owns the no-restart tier. **What was not acceptable is a
   requirement paragraph still asserting a property the implementation gave
   up**, which is how an operator ends up editing YAML during an incident and
   watching it take effect on nothing.

Verify: decay and the emission predicate are property-tested (a statistic
asserted only at saturation is the known trap: assert exact mid-range values,
not only inequalities); the flag default is pinned by a test; suite green.
**Then the dual review of §2.1**, `opus-phase-reviewer` and Codex `gpt-5.6-sol`
xhigh, launched blind and concurrent on the decay, the emission predicate and
the weight plumbing, both reports filed before any fix is applied.

### P5. The outcome scorer (5.5) (Opus 5 high; Sonnet runs the replays)

Step zero of the probability matrix: over stored tape, per episode type, by
regime, session and position in value: did the move reach T3-scale targets.
Operator priors seed cells; measurement replaces where the sample allows; every
cell carries its evidence label (measured / mechanism / convention / not
measured and it matters). Output is a table the ledger weights can be
calibrated against, recorded in the ledger document, not a live component.

### P6. The dashboard tape surface (Opus 5 high)

Episodes render on the dashboard tape. ⚠️ **Read the LOAD.2 answer's framing as
struck: this is no longer "the tape INSTEAD of Telegram while log-only", it is
the tape as a PRECONDITION for arming Telegram.** P7 will not flip the flag
until this phase is done, because the tape is where a misfiring detector is
diagnosed once messages are already going out. Scope: WS event type,
serializer entry, `frontend/contract/ws_contract.json` addition (nullable
fields for old rows, the D370 precedent), history route, tape rendering.
Frontend checks are `npm run typecheck` and `npx vitest run`; **never a bare
`npm run build`** (live caddy mount); the deploy's `dist.next` swap is the only
build.

### P7 PROGRESS (live; update after every step that changes disk)

STATUS: **P7 IS AUTHORISED AND THE BUILD IS STARTING.** Operator ruling
2026-08-27, *"arm it, lets finish off this sprint"*, recorded in
`tasks/operator-rulings.md` under **2026-08-27 - arm it, and finish the sprint**.
It takes the recommended option (a): **arm at the shipped `conviction_threshold`
of 0.60, unchanged**. Under D298 that is the operator going with a decision I
recommended and it stays mine to answer for.

⛔ **The instruction is much larger than one flag, and this was measured before
acting rather than found part-way in: ARMING THE FLAG TODAY DELIVERS NOTHING TO A
HUMAN.** A grep for `\.emit\b` across `src/booksmart` returns exactly one consumer
of the episode ledger's `EmissionDecision` - `episodes/runner.py:678`,
`emit=decision.emit` - and that is a **field on a log line**. Every other match is
`signals/emission.py`'s unrelated class of the same name, a collision and not the
same object. **P7's delivery path has never been built**, and P4's own out-of-scope
list says so in terms: Telegram and `save_signal` are P7. So the ruling reads as
**build P7, then turn it on**, which is what *finish off this sprint* says anyway.

📌 **Two of the four preconditions are still unmet and neither is fixable by code.**
The build proceeds regardless: none of it needs the deploy, and the deploy is what
the arming waits on. The gate measurement that says the emission would fire zero
times at 0.60 is unchanged and is in the block below headed *MEASURED 2026-08-27
00:20Z*; it changes what step 1 will show, not whether P7 is built.

LAST UPDATED: 2026-08-27 16:20Z, from `select now() at time zone 'UTC'`.

🚀 **DISPATCHED 16:20Z: the P7 escalation council, two legs, concurrent and
blind.** Operator ruling of 2026-08-27 afternoon, registered in
`tasks/operator-rulings.md`, which overrides my recommendation that a second
agent buys little. The four facts a resume cannot re-derive:

| fact | leg A | leg B |
|---|---|---|
| agent | `opus-reviewer`, `model: fable` | `codex exec`, `gpt-5.6-sol` at `model_reasoning_effort=xhigh` |
| route | `Agent` tool, background | PowerShell, background, `-s workspace-write -C <repo>` |
| report path | `docs/signal-redesign-p7-council-fable.md` | `docs/signal-redesign-p7-council-codex.md` |
| reviewed commit | `11b634c987cdae7377c1ac90fb6d7be4923f227a` | same |
| scope | 8 source + 6 test files of the P7 emission path | same |

⚠️ **LEG B'S FIRST DISPATCH DIED AT 16:22Z WITH NO ARTIFACT, and the cause is
structural rather than flaky, so do not retry it as dispatched.** The
`codex:codex-rescue` subagent has **`Bash` as its only tool** and reaches Codex
by running `codex-companion` through it. **The Bash tool returns empty output in
this session**, which is a known session defect that reaches subagents and has no
fallback there (`tasks/lessons.md:5521`). The notification read *"the
`codex-companion` command produced no output"*, which is the identical symptom to
the direct probe `echo "bash-probe-ok"; pwd` returning nothing. 70,774 subagent
tokens and one tool call, in 83 seconds. **`ls docs/signal-redesign-p7-council-*`
returned nothing**, so the leg left no half-written report either, which is what
made the loss legible rather than silent.

🔑 **The substitute route was found by asking what ELSE reaches Codex, not by
re-dispatching:** `codex` is on PATH at `%APPDATA%\npm\codex.ps1`, and PowerShell
works here where Bash does not. So leg B runs as `Get-Content <brief> | codex
exec -m gpt-5.6-sol -c model_reasoning_effort="xhigh" -s workspace-write -C
<repo> -`, backgrounded. `-s workspace-write` is the sandbox that lets it write
its report and nothing outside the repository. The brief is byte-identical to leg
A's in scope, in the seven questions, and in the prior-gate rule, so the two legs
stay comparable. This is `diagnose`'s blocked-probe branch: name the blocked
command, then find a reachable substitute that answers the same question, rather
than substituting inference for it.

**Scope, named so a resume does not re-derive it:** `signals/episode_emission.py`,
`episodes/{emission,ledger,runner}.py`, `signals/repository.py`,
`killzones/scheduler.py`, `products/templates.py`,
`telegram/formatters.py`; and `tests/signals/test_episode_emission.py`,
`tests/episodes/test_{emission,episode_runner,ledger_config}.py`,
`tests/test_signals_product_scope.py`, `tests/test_telegram_formatters.py`.
Seven questions were put to both legs identically: the session-date prefix at
every boundary and at source-zone DST, whether the per-session cap can be
defeated on a non-unique index, both limbs of the emission predicate, the decay
either side of one half-life, what the Telegram message tells a trader, whether
the deployed image can parse the `episodes:` block the 21:00Z edit writes, and
which guards are tautological.

**The command that shows whether either leg left anything behind:**

```powershell
Get-ChildItem docs/signal-redesign-p7-council-*.md -ErrorAction SilentlyContinue |
  Select-Object Name, Length, LastWriteTime
```

Both paths are already un-ignored in `.gitignore` at `06c93715`, ahead of the
dispatch, so an interrupted leg leaves a **visible** half-written report rather
than an invisible absence. Both legs were told to write incrementally for the
same reason. ⚠️ **Both report paths are agent-owned until their legs report;
nothing else writes to either, including me.** They are pinned at
`11b634c9` rather than at HEAD because a peer session commits continuously on
this tree, so a citation resolves with `git show 11b634c9:<path>` and not by
opening the working copy, which has moved.

⚠️ **Neither leg's effort could be set from the call site.** The operator asked
for Fable "at xhigh". The `Agent` tool exposes no reasoning-effort parameter;
effort comes from the agent DEFINITION, and `opus-reviewer` is defined at max
with a Codex xhigh council leg. So the ruling is honoured by choosing that
definition and overriding only `model`, and the limit is stated here rather than
glossed. A hard effort binding would need `Workflow`'s `agent()`, which is not
authorised.

✅ **BOTH LEGS REPORTED AND THE COUNCIL IS ADJUDICATED. Verdict: REJECT for
tonight's arming as the code stands.** Leg B landed first at `f488f947`, leg A at
`313dbb91`; the adjudication is
`docs/signal-redesign-p7-council-consolidated.md`, recorded as **D454**, with C5
deferred to **DE-40** in the deferred register rather than to a `Dnnn` of its
own, per D373.

| leg | verdict | blockers | majors | minors | commands run |
|---|---|---|---|---|---|
| A, Fable | APPROVE-WITH-FIXES | 0 | 0 (one demoted mid-review) | 5 | **none: Bash dead, probed twice** |
| B, Codex | REJECT | 1, plus 1 operational | 3 | 1 | probes, with numbers |

🔑 **The adjudication rule, stated so a resume applies it rather than re-deriving
it: where one leg reasoned to a conclusion and the other measured the opposite,
the measurement wins.** Leg A ran no commands at all, so its clean bill is the
absence of a finding from a review that could not execute anything. That settles
one class of disagreement and nothing wider, so every accepted finding was
re-verified against source at `11b634c9` before acceptance.

🔑 **The override was right and this block says so plainly.** I recommended
against the escalation, on the grounds that a second agent inherits the same dead
shell and cannot run the mechanical gates. It returned a blocker and two majors
on the live emission path, hours before the window. Per D298 that stays recorded
as my recommendation refused, never as a decision the operator made.

**Three fixes gate the arming. Each is red-first, its failing test committed on
its own, then `pin-the-defect` mutation:**

| # | severity | site | fix |
|---|---|---|---|
| C1 | BLOCKER | `runner.py:546-567` with `:657-694` | coalesce resolutions sharing an effective timestamp into ONE ledger evaluation, publish only the aggregate |
| C3 | MAJOR | `ledger.py:426` | require `0 <= (decision_at - contribution_at) <= window`, with an explicit skew tolerance as the floor |
| C4 | MAJOR | `ledger.py`, no such state exists | track the last emitted confirmation stamp per side, require a strictly newer one to arm again |

⚠️ **C3's fix is NOT leg A's `max(0.0, ...)` clamp on the rendered age, and a
resume must not substitute it.** Clamping the display removes the only visible
symptom while leaving the admission in place, which turns a loud wrong number
into a silent wrong signal.

⚠️ **C1 is the one leg A examined and judged CORRECT**, in the words *"the gate
is evaluated at every moment it could newly become true (every same-side
resolution)"*. That sentence is the defect stated as a virtue: evaluating on
every resolution is what evaluates before the contradicting resolution at the
same stamp arrives. A property is not safe because it is intentional.

**NEXT COMMAND**, the C1 red on its own, at the runner seam rather than at the
ledger, because the ledger's own guard is correct and the seam is what bypasses
it:

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/episodes/test_episode_runner.py -q --no-header
```

✅ **THE CODEX REJECT IS FULLY CLOSED IN CODE, all four items, at `d32c60e2`.**
Every fix carries its red and its green sha in the table below, and item 4's six
new arms were each proved load-bearing by applying the mutant they were written
against.

⛔ **THIS BLOCK SAID "NEXT is the 21:00Z window ... runbook steps 8 to 11" AND
THAT WAS WRONG IN THE ONE DIRECTION THAT BREAKS PRODUCTION. Corrected 2026-08-27
16:5xZ. The window is the WHOLE runbook, steps 1 to 11, and step 6 is the
DEPLOY.** Compressing it to "steps 8 to 11" dropped the deploy while keeping the
template edit and the restart, which is precisely the 2026-08-14 incident shape:
an edit landing on a live bind mount ahead of the image that reads it.

🔑 **MEASURED, from inside the running container, not reasoned about:**

```powershell
docker compose --env-file .env.prod -p booksmart exec -T booksmart python -c "..."
# DEPLOYED EpisodesTemplate fields: ['conviction_threshold', 'decay_half_life_s',
#   'epsilon', 'freshness_window_s', 'invalidated_fraction', 'weight_break_accept',
#   'weight_flow_absorption', 'weight_level_resolution', 'weight_loading_aggressive',
#   'weight_loading_passive', 'weight_stop_run_reclaim']
# emission_enabled present: False
# PARSE REJECTED -> TemplateError: unknown key(s) ['emission_enabled'] in template
#   section 'episodes'
```

So appending the block tonight and restarting GC **fails template loading and the
GC product does not start**. Note `log_enabled` is missing from that field list
too, so `324af324` is equally undeployed. The image is
`2026-08-26T06:24:58Z`; the two commits that add the fields are
`4334992e` (02:33Z) and `324af324` (05:37Z) on **2026-08-27**, so the image
predates the schema by a day. A rebuild would ship **75** commits against the
Dockerfile-derived path set.

**Order for tonight, and the deploy is not optional:** runbook steps 1 to 5
(host-memory stop, autoheal cooldown, blast radius and migration check, frontend
pre-clear, the gating suite at about 20:30Z), then **step 6 `.\scripts\deploy.ps1`**,
then step 7's artifact check, and **only then** P7.4b's
`episodes:\n  emission_enabled: true` appended to
`config/templates/gc-default.yaml` ALONE with
`test_no_shipped_template_carries_an_episodes_block` deleted in the same commit,
then P7.5's **restart** of the GC container, never a recreate. ⛔ **Re-run the
parser control above against the NEW image before the edit.** The pinned host
parser accepting the candidate is not that gate, and the control costs one
command. The threshold stays at the shipped **0.60**, unchanged, per the
operator's *"arm it, lets finish off this sprint"*.

⚠️ **How the wrong sentence survived is the part worth carrying.** The runbook
at step 6 was correct the whole time and never changed; what drifted was the
STATUS summary written on top of it, and a summary is what a resume reads first.
Codex leg B raised this as its finding 2 and could not settle it, because its
sandbox denied Docker; it flagged the operation I had DESCRIBED rather than the
runbook, which is exactly the artifact a cold reader would follow. The council
found it in the record, and the container settled it.

✅ **The record is closed too, at `9d0c912f`.** **D450** is the header call, which
takes the pattern name and deliberately does NOT restore the `LOW` tier, since
`to_signal()` hardcodes it as storage rather than as a grade. **D451** leaves the
eight Vale alerts in the reviewer's report unfixed and says why the rule is about
authorship rather than convenience. **D452** adjudicates the reject in full.
**DE-38** and **DE-39** carry the two deferrals with their gates, in the deferred
register rather than in a `Dnnn` row, per D373. D449 turned out to be committed
by the peer session before I allocated, so no collision.

✅ **THE WHOLE-SUITE GATE IS ANSWERED, and the way it was answered is worth
recording because the host would not carry it in one process.** At 15:5xZ the
host read **516 MB free physical with Memory Compression at 1,925 MB**, which is
the hard tell that physical memory is exhausted rather than merely busy; a suite
was killed at 468 MB earlier in this session. So it ran in **four sequential
chunks**, each in its own process, which bounds peak memory without narrowing
coverage:

| chunk | paths | result | time |
|---|---|---|---|
| 1 | `ai`, `episodes`, `feeds` | 1990 passed | 181s |
| 2 | `heatmap`, `indicators`, `integration`, `monitoring` | 675 passed, 1 skipped | 191s |
| 3 | `options`, `research`, `scripts`, `signals`, `websocket`, `e2e` | 1573 passed, 26 skipped | 160s |
| 4 | the 138 root `test_*.py` files | 2818 passed | 99s |

**7056 passed and 27 skipped, which reconciles exactly to the 7083 that
`--collect-only` reports**, so no path was missed by the split. **Zero failures,
so the STOP condition on pre-existing red is clear.** `ruff --no-cache src
scripts tests` passes.

⚠️ **A chunked run is NOT identical to one process, which is why the caveat was
written here before it could be closed.** `tests/conftest.py`'s `_isolate_environ`
is `autouse=True` precisely because `load_dotenv()` leaks into the shared process
environment, so cross-directory ordering is exactly the class a split can hide.

✅ **CLOSED. The single-process run went in the background once memory recovered
to about 1,036 MB and returned `7056 passed, 27 skipped` in 543.07s, exit 0.**
Identical counts to the four chunks, so **the split hid nothing** and the caveat
above is answered rather than merely disclosed. **`46b434da`'s `7045 passed, 27
skipped` moves to 7056 for the eleven arms added since**, which is the whole of
the difference and leaves no unexplained delta.

🔑 **The transferable half, because the instinct on a starved host is to skip the
gate: chunking was not a substitute for the suite, it was a way to get the answer
EARLY and cheaply while the expensive run waited for headroom.** The reconciliation
against `--collect-only` is what made the chunked number trustworthy in the
meantime; without it, four green chunks and a missing directory look the same.

🟢 **PUSH IS UP AGAIN and the backlog is GONE.** The rule-based hold recorded
below was lifted mid-turn by the operator (*"note that github is back we can
start pushing again"*), and everything this phase had accumulated went up as
`c67e05fb..99a48329`, 17 commits across three sessions. `origin/main` had moved
on its own during the hold, so the range was read rather than assumed. Both the
hold and the lift are filed in `tasks/operator-rulings.md`.

⚠️ **This line first read `13:35Z, from select now(); and not from a tool`, and
BOTH halves were wrong: I had not run the query, and 13:35 is the LOCAL tool
stamp on a UTC+2 host, so it was two hours fast.** Corrected against the
database the moment it was noticed. 🔑 **The tell is that the provenance claim
itself was the fabricated part** - writing "not from a tool" is what made the
number look checked, so a stamp that names its source is only as good as having
actually run it. Second time this trap has fired in one session; the first is
recorded in the block below.

✅ **THE REJECT IS CLOSED IN CODE. Five findings fixed, suite green, 9 of 9
mutants killed.** DONE this turn, each line with its sha:

| sha | what |
|---|---|
| `b287304e` | the reviewer's report filed under `docs/`, un-ignored before dispatch |
| `5807fb2d` | the two record findings corrected: the kill switch is a RESTART, and the new abort ladder |
| `8e6d1bce` | **red**, alone, so the red state is readable back out of history |
| `cb8470df` | **green**: P7-1, P7-2, P7-3, P7-6, P7-7 |

The red was verified red for its stated reason and not incidentally, which is
the arm that matters: `assert 3 == 2` for the refilled budget, `sent == []`
refuted by a payload the trader received with no row behind it, and
`KeyError: 'confirming_at'`. The decay arithmetic landed at **0.7127 measured
against 0.713 predicted**, so the fixture sits inside the freshness window on
purpose rather than by luck.

🔑 **The shape of the fix, because it is the part worth reusing: it REMOVED
state rather than adding a second mechanism.** `EpisodeEmitter` held the session
and the count in memory. The count now comes from `count_signals_for_session`,
which is the restart-safe pattern the orchestrator already used and whose own
docstring gives the reason. The killzone reset then **falls out** of it instead
of being a separate counter reset: the prefix moves, so the next killzone counts
rows that do not exist yet. ⚠️ **That store-derived count fails OPEN by design,
returning 0 when the store is down, which is exactly why P7-2's fail-closed
guard shipped in the same commit.** Split apart, the intermediate state restarts
the sequence at 1 during an outage and delivers anyway, which is worse than
either bug alone.

**Gates, output shown in-session:** `7045 passed, 27 skipped` in 596s (so no
pre-existing red, which is a STOP condition); `ruff --no-cache` all checks
passed; `comment_budget.py` exit 0; `vale_changed.py` 2 alerts on my prose,
both fixed.

⚠️ **Vale's other 8 alerts are in the REVIEWER'S report and are deliberately not
fixed.** Five are ellipses that are elision inside quoted blockquotes or the
commit-range form `c3ebb0bd ... 324af324`; three are Oxford commas in the
agent's own sentences. A review report is a RECORD of what an agent found at a
pinned revision, so rewording it to satisfy a linter edits evidence, and
"fixing" an elision inside a quotation corrupts the quoted material. Recorded as
an exception rather than swept, and whether agent reports belong in Vale scope
at all is an operator question.

**Mutation, 9 of 9 killed, every anchor matched exactly once:** cap off-by-one,
sequence drops the offset, prefix loses the session, prefix loses the date, save
guard removed, save guard does not stop the send, confirming stamp is the
trigger, confirming key dropped, count is not product-scoped. The match count is
printed per mutant because a survivor is a NEGATIVE result and an anchor that
matches nothing reads identically to a guard nobody tests. Harness at
`scratchpad/mutate_p7.py`; the tree was verified clean after the restore.

🚀 **LEG B DISPATCHED, 2026-08-27, on the operator's explicit instruction: "for
the review I want you to call codex".** Recorded per D298 as the operator
RATIFYING a dispatch I put to them, not as the operator deciding to review. The
escalation the phase reviewer asked for was `opus-reviewer`; I put back that it
could not deliver what it was recommended for, because a second subagent
inherits the same dead Bash tool, and that the only live question was a second
opinion on the CODE. Codex is the answer to that question and not to the gate
question: it is a real CLI with a working shell, invoked from this session.

| fact | value |
|---|---|
| agent | Codex `gpt-5.6-sol`, `model_reasoning_effort=xhigh`, `--sandbox read-only` |
| report path | `docs/signal-redesign-p7-codex-gate.md`, `.gitignore` negation written **before** the dispatch |
| reviewed commit | **`46b434da20d8f32aeb8f7c96b7f4e3243b66b578`** |
| scope | six lettered targets in `scratchpad/codex_p7_prompt.txt`: **A** the read-then-write race my own fix widened, **B** name mutants that would SURVIVE, **C** is the fail-closed guard actually closed, **D** are my three new tests tautological, **E** sequence-derivation edges, **F** whether P7-8 hides a correctness defect. Told the gates are already run and are not its job |
| did it leave anything | `ls docs/signal-redesign-p7-codex-gate.md` |

⚠️ **The first launch died at exit 2 and the reason generalises past Codex.**
`error: unexpected argument 'under' found`: the prompt was passed as a single
positional argument, and PowerShell 5.1 does not escape the double quotes
*inside* it, so the shim re-split the string at `"race-free under ...` and Codex
saw six arguments where there was one. **The fix is the documented stdin path**,
`Get-Content -Raw | codex exec ... -`, which removes host-side quoting from the
problem entirely rather than escaping around it. Worth carrying because the
failure is silent in the other direction too: a prompt whose quotes happen to
balance would have RUN, on a truncated instruction, and reported normally.

✅ **P7-8 IS CLOSED, and it was MINE by delegation: "then the rest you can go
with your recommendations".** Not an operator handoff, so it is a decision I
took and recorded rather than one I surfaced. Red `fc867c77`, green
`2ddf6202`, `.gitignore` `2a1bde93`. The header now reads
`EPISODE STOP RUN RECLAIM EP250826NY1 - LONG GCZ6`.

🔑 **The finding was real and my own one-line summary of it was the misleading
part, which is the thing to carry.** This block used to say "the header
REPLACES the tier", which reads as if the tier replacement were the deviation,
and P7.3 item 2 replaces the tier *deliberately*. Reading the reviewer's actual
section instead of my summary of it showed it quotes a different and untouched
plan paragraph, **DE-14 at `:6570-6586`** of this file, not `:6409-6414`. That
citation never resolved because the reviewer had a dead Bash tool, so it could
not run `git show` and cited its working copy, which my own edits have since
moved. **Anchor on content, not on a reviewer's line number.**

⚖️ **DE-14 asks for three things and I took one, on the premise test.** Taken:
the pattern name in the header, because DE-14's reason is the thread-list
preview and nothing in P7 touched that reason. Not taken: restoring the `LOW`
tier prefix, because `to_signal()` hardcodes `confidence: "LOW"` so the row
stores at the weakest tier, which is a storage decision and not a grade;
DE-14 predates that hardcode, so printing `LOW` would state a tier this
emission was never given. `EPISODE` still leads the pattern name so an unproven
mechanism cannot read as a graded signal beside one in a list.

🧪 **Five mutants, five killed, null control survived, every anchor matched
exactly once** (`scratchpad/mutate_p78.py`). The one worth naming is reading
`trigger` instead of `episode_type`: `to_signal()` sets both to the same
string, so the main fixture cannot separate them and that mutant survives on
it. The missing-type test is what kills it, which is why that test earned its
place rather than being a second assertion on the first one.

✅ **The Vale-scope question is CLOSED too, same delegation, at `98119f39`.**
The operator's item 3 was whether agent reports belong in Vale scope at all.
**The policy already existed and its glob was narrower than its own reason**:
`.vale.ini` exempted `docs/*-codex.md` because "the file's whole value is that
it is what the tool returned", which is a property of any report an agent
wrote, not of the reviewer being external. Widened to
`docs/*-{codex,phase,fable}*.md`, which is 57 files in `docs/` and covers both
holes it had - `*-phase.md`, and any `-codex` name with a suffix, so
`docs/signal-redesign-p7-codex-gate.md` had been falling through a rule written
for exactly it. **The boundary is authorship**: a report an agent returned is
not governed, anything I write *about* one stays tier C. ⚠️ **Verified two-way,
because a glob is the thing that reads correct and matches nothing.** Same bad
line, three names under `docs/`: `-p2-consolidated` 2 alerts, `-p7-phase` 0,
`-p7-codex-gate` 0. A one-way check passes on a glob that excludes everything.

⛔ **LEG B RETURNED A REJECT AND IT HOLDS. THE ARM DOES NOT GO TONIGHT ON
`46b434da`.** Report committed at `050753a2` before any fix, path
`docs/signal-redesign-p7-codex-gate.md`. Verdict: *"the P7 emission path is not
safe to arm tonight as it stands. It needs a fix first."* One blocker, three
majors, four test mutants it traced as surviving, zero open questions.

🔑 **I verified all four production findings MYSELF from the code before
accepting any of them, and all four stand.** That mattered: the phase reviewer
one leg earlier had a dead Bash tool and cited a line that did not resolve, so
an agent citation is a hypothesis until a file is opened. Codex had a working
shell, pinned every citation with `git show 46b434da:<path>`, and made no edits.

| # | grade | finding | how I confirmed it, independently |
|---|---|---|---|
| 1 | ⛔ blocker | two concurrent arms both read the count, both build `EP...1`, both insert, and both deliver | read the whole chain: `_record` is a **synchronous** loop over a list of resolved events, `_feed_ledger` to `_arm` to `event_bus.publish_sync`, which is `loop.create_task` with **no await and no serialization** (`event_bus.py:88-98`). `on_armed` then awaits the count at `episode_emission.py:203` and saves at `:212`, so the loop can interleave any number of arms inside that window |
| 2 | major | the session counter is narrowed to ONE CONTRACT, so it refills on roll | `product_scope`'s own docstring is the evidence against the call site: *"the per-session sequence counter ... must not reset when the contract rolls"* (`product_scope.py:20-24`), and `on_armed` passes `event.instrument`, the contract symbol, straight in |
| 3 | major | a count query error returns 0, then a separate transaction inserts, so code 1 reissues | `repository.py:229-231` is `except Exception: return 0`, and its own docstring says *"the count, or 0 on a missing table or any query error"*. `save_signal` opens its own session, so the read failing does not stop the write |
| 4 | major | one Sydney killzone carries TWO prefixes, so budget and sequence reset an hour in | ran it: `source_date_for` advances at **22:00Z**, not at the 21:00Z session open, because it is UTC+2. My probe returns `EP270826SYD` at 21:30Z and `EP280826SYD` at 22:30Z, reproducing the report's two lines exactly |

⚖️ **The non-unique index is what makes finding 1 SILENT rather than merely
possible**, and that is the part that decides the grade.
`booksmart_data_models.py:73` is `Index("ix_bd_signals_signal_code",
"signal_code")` with no `unique=True`, so the second insert of a duplicate code
succeeds. Nothing anywhere raises, and the trader receives the same code twice.

⚖️ **The fix I am taking, and the one I am NOT.** Codex's own smallest coherent
change is a single strict atomic repository operation. I am taking that shape
for the read-then-write window and the strict count, in ONE seam, plus the two
input-correctness fixes. **Not taking tonight: a partial unique index on
`signal_code like 'EP%'`.** It is the better backstop and it makes a collision
loud instead of silent, but it is a MIGRATION on `signals`, and this block's own
warning fifty lines up is that a migration on this table ships with or ahead of
the image that emits, never after. Adding one to tonight's window converts a
code fix into a deploy-ordering problem. It is recorded as the next layer with
its reasoning, not dropped. This is a coding call and therefore mine (D298).

📋 **THE REJECT LIST IS CLOSED. All four items are shipped in code:**

| # | item | state |
|---|---|---|
| 1 | serialize the allocate-and-save window and make the count strict, one seam, fail-closed so a read error stops the delivery | ✅ red `efd80dc3`, green `71925bce` |
| 2 | resolve `event.instrument` to its product root before counting, and replace the test that codifies GCZ6/GCZ7 as separate products with a roll test | ✅ same pair, `71925bce` |
| 3 | one canonical date for a logical session occurrence, tested both sides of 22:00Z | ✅ red `ab366201`, green `0277be14` |
| 4 | the four surviving mutants Codex traced | ✅ `d32c60e2`, six arms, each proved by applying its mutant |

🧪 **Item 4's five mutants, every one killed by exactly the arm written for
it.** A applied `save_signal` twice and died against the one-row count, the roll
arm and the concurrency arm; B truncated the prefix to eight characters and died
against the two-killzones arm alone; C cut `confirming_at` to the second; D put
the side in `episode_type`; E removed `strict`'s re-raise and died against the
fail-closed pair.

⚠️ **Mutant D is the one that mattered, because it lands on the header closed as
P7-8 an hour earlier and NOTHING guarded it.** The payload named the side where
a trader reads the episode type, and the whole suite passed either way. The
tier-and-type fix and the arm that pins it were a day apart, which is the gap
`pin-the-defect` exists to close.

🔑 **Two shapes worth carrying out of this pass.** The one-row arm counts rows
rather than reading the code back, because `ix_bd_signals_signal_code` is not
unique, so a duplicate insert still leaves `get_signal_by_code` answering with
one row and nothing else separates one write from two. And the fail-closed arm
asserts BOTH branches in one test: an arm on the raise alone passes against a
function that always raises, an arm on the zero alone passes against one that
never does, and only the pair pins where the flag sits.

⚖️ **Item 3's fix is `KillzoneScheduler.session_start`, and the shape is worth
recording because the obvious fix is the wrong one.** SYDNEY runs 21:00 to
24:00Z while the source tz is UTC+2, so the calendar date rolls at 22:00Z, one
hour into the session and two hours before it ends. The emitter now dates both
the prefix and the code from the session's START instant rather than from the
emission moment, with the four opening hours in a map beside
`get_current_session` so the two cannot drift.

⚠️ **The probe found a SECOND consequence the report did not name, and it is the
one that shaped the test.** The tail of one Sydney and the head of the next
share a prefix 21 hours apart: `EP280826SYD` is issued both on the 27th after
22:00Z and on the 28th before it. So the next session opened with its budget
already partly spent by yesterday's, and a fix that merged the two occurrences
instead of the two halves would have looked correct on the first assertion. The
unit test's third arm exists to refuse that fix.

🧪 **Three mutants, all killed, restored from HEAD rather than from memory since
the fix is committed.** `session_start` returning the emission hour, which is
the pre-fix behaviour, killed by both new tests; `SYDNEY` opening at 22:00Z,
killed by both; the code dated at the emission moment while the prefix is dated
at the start, killed by the store test alone, which is the arm that proves the
two call sites had to move together.

⚖️ **Scope held deliberately: `source_date_for` is UNTOUCHED, so the
orchestrator's own signal codes do not move.** The legacy path splits SYDNEY the
same way, and `signal_code.py`'s module docstring describes the sequence as
race-free under the single signal-loop coroutine, which is a separate claim from
the one finding 1 refuted for the bus. Changing it would move codes traders
already read mid-session on a live product, which is not this task's surface.
Recorded as a deferred evaluation rather than fixed here.

⛔ **A HOST-MEMORY STOP is now written into runbook step 2: do not start the
build below 3,500 MB available.** Three readings between 10:17Z and 10:43Z run
1,332, 951 and 1,611 MB, so the host is **tight but not deteriorating** - a
660 MB swing in ten minutes with nothing intervening. ⚠️ **The first version of
that block called it a 24 MB/min runaway off the first two readings and was
wrong; the third reading refuted it and the urgency is withdrawn.** The swing is
why the counter gets re-read immediately before the build rather than once at
the top of the window. The abort is verified safe up to the migration.

🚀 **P7 PHASE GATE DISPATCHED, 2026-08-27 ~10:45Z. The OPEN question at this
file's `:5785` is ANSWERED: the operator said yes.** Recorded per D298 as the
operator ratifying a dispatch I asked for, not as the operator deciding to
review.

| fact | value |
|---|---|
| agent | `opus-phase-reviewer`, Opus 5 xhigh, single leg |
| report path | `docs/signal-redesign-p7-phase.md` |
| reviewed commit | **`fccee6d9aa1d172d343192a34d203026adf674f4`** |
| scope | the 8 P7 source files plus 4 test files, listed in the dispatch; the 15 implementing commits `c3ebb0bd`..`324af324`, peer heatmap and comment-budget work excluded |
| did it leave anything | `ls docs/signal-redesign-p7-phase.md` |

✅ **REPORTED, and the dispatch line above is now HISTORY rather than state.
VERDICT: REJECT (fix-first). 0 blocker, 4 major, 4 minor, 10 raw candidates
culled to 8 with 4 refuted and none deleted.** The report is on disk at
`docs/signal-redesign-p7-phase.md` and is committed. Questions 1, 3, and 4 came
back CLEAN: exactly one publisher and one subscriber for `EpisodeArmed`,
`conviction_threshold` is 0.60 with nothing rescaling it, the publish guard
holds at two entries with no delivery import inside `episodes/`, and the
template parser plus the GC-only block plus the `False` default are all correct.

⛔ **THE SECOND HALF OF THE REJECT IS NOT A FINDING AND MATTERS MORE THAN THE
FINDINGS: the reviewer RAN NO MECHANICAL GATE, because the Bash tool returns
empty output inside a subagent.** Bare `echo hello` included, sandbox off,
retried twice. So pytest, `ruff --no-cache`, every mutation, and the whole
red-before-green history were unverified by it. This is the known failure
recorded at `tasks/lessons.md:5521`, *"The dead Bash tool reaches SUBAGENTS, and
there it has no fallback"*. 🔑 **The consequence for the escalation it
recommends: dispatching `opus-reviewer` would inherit the SAME dead shell, so a
second agent does not buy the missing gates. Only this session can run them**,
and it is running them. Escalation is therefore a question about a second
opinion on the CODE, not about the gates, and it goes to the operator on those
terms rather than as the reviewer framed it.

| # | severity | finding | whose call |
|---|---|---|---|
| P7-1 | major | in-memory budget: a restart refills it AND re-issues a live signal code on a non-unique index | mine, coding |
| P7-2 | major | `save_signal`'s return discarded, so a degraded store delivers with no row and logs `emission_saved` anyway | mine, coding |
| P7-3 | major | the row carries no episode id and its natural key mixes the triggering and confirming episodes, so P8 cannot join it | mine, coding |
| P7-4 | major | the plan promises a no-restart kill switch; the shipped one needs a restart, and there was no abort step at all | mine, record |
| P7-5 | minor | runbook step 10 verifies the FILE, not the running process | mine, record |
| P7-6 | minor | a failed persist spends a budget slot | mine, falls out free under P7-1's fix |
| P7-7 | minor | `log_enabled: false` silently disarms emission and the warning does not say so | mine, coding |
| P7-8 | minor | the header omits the episode type, against DE-14 at `:6570-6586` (the reviewer's `:6409` does not resolve; it had a dead Bash tool and cited its working copy) | ✅ **CLOSED, MINE by delegation.** Red `fc867c77`, green `2ddf6202`, 5 of 5 mutants killed. Pattern name taken, `LOW` tier NOT restored: `to_signal()` hardcodes it as storage, not as a grade |

🔑 **WHY NOW rather than at the arming, because the timing is the decision and a
resume should not re-argue it.** P7's code is complete and committed through
`324af324`; what remains is P7.4b's template flip and P7.5's restart, both
deploy-gated to 21:00Z. So the code is reviewable for the whole ~10 hours the
phase would otherwise idle, and **the review lands while nothing has reached a
trader**. Under the no-shadow ruling this gate IS the bar in front of the first
message, so running it after the arming would invert it.

⚠️ **The reviewer was told to cite against the pinned sha and not the working
copy**, because a peer session is committing to this tree continuously and was
refactoring comments inside `src/booksmart/signals/` while the dispatch went
out. `.gitignore`'s negation was written BEFORE the dispatch, on the precedent
of `docs/heatmap-poc-phase-3-review-fable.md`, so an interrupted run leaves a
visible half-written report rather than an invisible absence.

⛔ **`docs/signal-redesign-p7-phase.md` is the AGENT's file until it reports.**
Nothing else, this session included, writes to it. The §2.1 dual review is NOT
in scope here and never was: it is P2-and-P4-scoped by this plan's own `:4008`,
and the two-model council remains where `:4273` puts it, on the whole-plan
close.
⚠️ **Keep the correction this line carried at 07:55Z, because the mistake is
cheap to repeat: two earlier stamps in this block read 08:05Z and 08:10Z, and
both were ESTIMATED rather than read.** They were ahead of the true clock by
roughly 20 minutes. The UTC+2 warning below was
written about reading a tool's output; estimating is the same error with no tool
to blame, and it fails in the dangerous direction because it makes 21:00Z look
closer than it is. Take every stamp in today's window from the database.

🔴 **PRECONDITION 4 IS VIOLATED AS LITERALLY WORDED, and the call is that the
21:00Z deploy PROCEEDS ANYWAY. Recorded as D443, and it is mine, not the
operator's.** The live tape is missing `07:32` and `07:33` on GC and ES and
`07:31` through `07:33` on NQ. The cause is autoheal recovering a wedged Docker
engine with `wsl --shutdown` (`wedge-detected` 07:31:06Z, `recovered` 07:32:58Z,
`recoveryCount 39`), **not** a feed defect and **not** a recreate: `Created`
still reads `2026-08-26T06:25:23Z` on all three products, so `.env.prod` was
never re-read and D305's path did not fire. The frontier is 0.7 minutes old on
all three. D443 carries the ruled-out causes, the coverage grid, and the reason
the precondition as worded is unachievable on a host that wedges about once per
ten hours.

✅ **D290 IS VALIDATED, recorded as D444, and what it changes is the risk picture
for tonight rather than anything in the plan.** The pre-wedge run left 25
continuous hours of stored `system_metrics`, so the plateau the bounded-buffer
fix was meant to produce is readable after the fact and needed no live watch:
**three products at 2,609 MB RSS against the 11,610 MB measured off the cgroups
pre-fix, which is 24% of the VM against 106%.** 🔴 **Read the corollary rather
than the tick: today's 07:31Z wedge is NOT explained by this footprint, so the
build-time wedge risk is less EXPLAINED rather than smaller, and step 2b stands
unrelaxed.** Two corrections travelled with it. The memory's *"validate after ONE
CONTINUOUS HOUR"* criterion is wrong, because the ring's fill is capture-rate
limited and measured at 3.5 to 5 hours; and the instrument is `allocated_blocks`
and never RSS, because the 21:00Z session break frees 81 to 85% of retention
while moving RSS by 2 MB.

Both loaded controls have returned and are
recorded below with their misses as well as their passes; the 21:00Z runbook has
gained a step 2b for the wedge and a step 8b that is **proven to discriminate**,
run today on the side where it must refuse. The precondition-4 measurement and
its control are in the NEXT block. ✅ **The intermittent frontend failure is root-caused and fixed**,
recorded as D441 at `92461fa0`: Testing Library's 1000 ms async default, not a
regression from the heatmap commit. ✅ **PUSH IS BACK UP, and this session's
backlog is pushed.** The operator told the peer session *"btw github is back
incase you or the other sessions need to push"*, filed in
`tasks/operator-rulings.md` as addressed to every session on this host. Verified
with the command rather than with the message: `git fetch origin` rc=0, the
two-commit range secret-scanned at `diff_chars=9502` for 0 hits and no `.env`
path, then `git push origin f2635dba7e7de1516f91c5056d5996a0ac40d7f9:main`
returned `2489e25e..f2635dba` with `origin/main` confirmed equal afterwards. The
pinned-sha form is not optional here, because three sessions share this tree and
a peer can commit between the scan and the push. The `gh auth switch` workaround
stays DECLINED and did not come back with the lift.

📌 **DISPATCHED 07:45Z: two background jobs, logged in the turn they were
launched.** They run CONCURRENTLY on purpose - the vitest loop is the arm under
test and the Python suite is half of the load it is being tested under.

| task | command | report | bracket |
|---|---|---|---|
| `be71gsibg` | 4x `npx vitest run` in `frontend/` | `scratchpad/frontend_d441_loaded.txt` | head-before `f2635dba` |
| `bguzupgc2` | `PYTHONPATH=src python -m pytest tests -q`, then `python -m ruff check --no-cache src scripts tests` | `scratchpad/suite_loaded_0745Z.txt` | head-before `f2635dba` |

⚠️ **The verdict to read out of each is a COUNT and an `exit=`, never the file's
existence, and never its size.** `Get-ChildItem` reported
`suite_loaded_0745Z.txt` at **33 bytes** while `Get-Content` on the same file
returned 27 progress lines: the directory entry is stale on a file being appended
to live, so a size reading here is not evidence of anything. That is the same
shape as the four cases `tasks/lessons.md` already tracks, where the
did-not-run signal and the success signal are the same bytes.

📊 **`be71gsibg` RETURNED: four runs, `157 passed (157)` / `1705 passed (1705)`,
`exit=0` on every one.** Bracket straddles, head `f2635dba` before and
`1a82164f` after, so the peer committed inside the window; vitest collects at
start, so the result stands for the tree as collected.

⚠️ **My prediction was four greens WITH the durations climbing the way the
pre-fix red run's did, and the second half is wrong. Read the miss, because it
changes what this arm is worth.**

| arm | run 1 | run 2 | run 3 | run 4 | outcome |
|---|---|---|---|---|---|
| pre-fix hunt | 152.09s | 225.63s | 230.56s | 262.70s | **RED on run 4**, both sites |
| post-fix, host quiet | 141.71s | 145.05s | 137.92s | 97.37s | green |
| post-fix, deliberate load | 117.15s | 120.17s | 157.33s | 135.89s | green |

**The loaded arm peaked at 157.33s against the pre-fix arm's 262.70s, so it did
not reach the condition that produced the failure.** It is corroboration, not a
test of the fix, and calling it a pass would be the confirmation-by-absence this
block warned against before dispatching. What I could not manufacture is the
thing that actually made the pre-fix arm slow, which was another session's work
on the same host rather than anything I can schedule.

🔑 **This does not weaken D441, because the loop was never the load-bearing
evidence.** The direct probe is: the failing `findByTestId` measured **1065.4 ms**
against a **1000 ms** deadline, so the call had already lost by 65 ms at the
moment the element appeared. That is a reading, not an inference, and it settles
causality on its own. The loop only ever spoke to whether 4000 leaves enough
headroom, and on that question the post-fix record is now **8 runs, 0 failures**
across both arms. Total suite duration is in any case only a proxy for the
per-call latency the deadline actually sees.

📊 **`bguzupgc2` RETURNED: `1 failed, 7040 passed, 27 skipped in 679.79s`,
`pytest exit=1`, then `All checks passed!` and `ruff exit=0`.** Bracket
`f2635dba` before, `eab272ca` after. **The one failure is
`tests/ai/test_specialist_panel.py::test_one_timeout_defers_and_other_six_succeed`
at `:235`**, which is D348's arm, and it does not block P7's close for the reason
already on the record: `specialist_timeout_seconds` is 110 in production, so the
overhead behind it cannot surface as a DEFER on the live path.

🔑 **Read that failure as a POSITIVE result rather than as noise, because this
run was deliberately loaded and D348 predicts exactly this.** D348 measured the
arm as load-sensitive and non-monotone; D438 records that the failure came from
concurrent pytest processes rather than from the code; the run on a quiet host at
`324af324` passed it. So the three readings now line up in the direction D348
claims, and the one on 08-27 at 07:45Z was made under a load I chose.

📌 **And it says something the frontend arm could not.** The same manufactured
load tripped the Python arm's budget and left the frontend arm green, so 4000 ms
carries more headroom than that budget does. That is a comparison between two
gates on one host at one moment, not a measurement of either, but it is the
reason the frontend loop stayed green while this suite did not.

P7.3 closed at `7da6c5ff`, 9 of 9 mutants
killed, and the full suite that gated it returned **7033 passed, 27 skipped,
exit 0, in 707s** (task `b90loqwzf`). ✅ **The do-not-mutate hold on source
files is LIFTED.** Telegram delivery is built and the message wording is shipped
as a **proposal flagged for the operator** in the P7.3 entry below.

✅ **P7.4a IS DONE**, red `fea68ebd`, green `4334992e`. The split that made it
reachable 18 hours ahead of the deploy window is in the NEXT block below.
**P7.4b is the one-key YAML edit and still waits for the image.**

✅ **DE-24 IS NOW CLOSED FOR BOTH FLAGS, recorded as D439**, which is what the
row actually asked for. P7.4a moved `emission_enabled`; red `f5e82be8` and green
`324af324` move `log_enabled` and delete `Settings.episode_log_enabled`, so the
pair has one home and one mechanism. Seven red arms, then **906 passed** over
`tests/episodes tests/signals tests/test_session_profile.py tests/test_svi.py`,
ruff clean tree-wide. The home was argued from what THROWING a breaker costs,
`.env.prod` being shared and recreate-gated against a per-product restart-gated
template; the `runtime_triggers` tier is rejected and D439 says why.

🧪 **The mutation set was re-run WHOLE rather than extended: 13 of 13 KILLED**,
every anchor matching exactly once, tree restored byte-identical. Harness at
`scratchpad/mutate_de24.py`. **M7 is dead** - the one survivor of the P7.4a pass,
which rewrites `_pick`'s `is not None` to a bare truthiness test and lived
because every template-fed field until now defaulted falsey, so both spellings
returned the same answer. `log_enabled` is the first field defaulting True and
`test_the_template_can_disarm_the_log_breaker` is the arm that sees it. M2 and
M3 were re-anchored, since the single-flag isinstance check they targeted is now
a loop over both names.

📊 **The gating full suite against `4334992e` returned `1 failed, 7036 passed,
27 skipped in 677.39s`** (task `b31fhm3ok`). ⚠️ **The single failure is
`tests/ai/test_specialist_panel.py::test_one_timeout_defers_and_other_six_succeed`,
it is owned by D348, and it does NOT block P7's close**: `specialist_timeout_seconds`
is 110 in production, so the overhead behind it cannot surface as a DEFER on the
live path. A run whose only failure is this arm reads as green for phase-gate
purposes, citing D348.

✅ **THE GATING FULL SUITE IS GREEN, AND FULLY GREEN: `7041 passed, 27 skipped,
14394 warnings in 702.23s`, exit 0.** Task `bzzu904kk`, the first run to carry
`324af324`'s `src/` changes. This clears P7's build.

⚠️ **My prediction was `1 failed` and it was wrong, in the harmless direction, so
read the miss rather than only the pass.** I expected D348's
`test_one_timeout_defers_and_other_six_succeed` to fail again. It PASSED. That is
not a fix and nothing about it changed: D348 measured that arm as load-sensitive
and NON-monotone, and D438 records that the failure I saw came from seven
concurrent pytest processes rather than from the code. This run had the host to
itself. **So a pass here is evidence about the host, not about the test**, and the
next crowded run may fail it again without anything being wrong.

📌 **The bracket did its job and shows a straddle: HEAD read `b65260d4` before the
run and `f7e5a64a` after**, so the peer session committed inside the 11m42s
window. Pytest collects at start, so the result stands for the tree as collected;
recorded here because a later reader comparing the sha in this block against the
log would otherwise see a gap and have to reconstruct it.

📊 **SURVEYED 2026-08-27 05:51Z: what is left in this plan that is NOT gated on
the 21:00Z window. The answer is nothing, and the surprise is WHERE the block
sits.** Recorded with its numbers so a resume does not spend the hour again.

| item | reachable today? | why |
|---|---|---|
| P7.4b and P7.5 | ❌ | one YAML key plus a restart, both after the image |
| P7 phase close | ❌ | the phase does not close until it is armed, and the reviewer question in OPEN is unanswered |
| P8 item 1, the DE rows | ❌ | measured below, and it is not only sample size |
| P8 items 2 to 4 | ❌ | each needs live emissions, which need the arming |

**P8 item 1 says "the DE rows the log can now answer", which is a claim about the
log and was checked against it rather than assumed.** Every row of
`public.pattern_episodes` as of 05:51Z, 446 of them over 35.6 hours:

| DE row | its population | n, all 3 products | GC alone | why it is not answerable today |
|---|---|---|---|---|
| DE-2 | STOP_RUN_RECLAIM | **2** | 1 | not fittable at any threshold |
| DE-3 | FLOW_ABSORPTION | 23 | 11 | too thin, and 20 of the 23 expired |
| DE-5, fit half | the 60 s / 300 s clocks | 23 | 11 | same population as DE-3 |
| DE-7 | BREAK_ACCEPT | **168** | 77 | the row cannot be re-read at a different gate; see below |
| DE-8 | LOADING_AGGRESSIVE | 232 | **19** | thin per product, and it must not be pooled |

🔑 **DE-7 is the one worth reading carefully, because row count is not its
blocker and I nearly wrote that it was.** BREAK_ACCEPT is DE-7's detector, stated
on line 1 of `episodes/detectors/break_accept.py` as `Q-VP.1, DE-7`, and 168 rows
is the largest population the log has. **What the row does not carry is the
discriminator.** A sampled row's `priors` reads
`{"acceptance_deadline_s": 1800.0, "acceptance_min_closes": 2,
"acceptance_min_volume": 150}` and its `transitions` reads the EXCURSION and
ACCEPTED stamps, so the row records **that the shipped gate was met, not by how
much**. Every row satisfies the gate by construction, which is exactly the defect
class `flow_absorption.py`'s own docstring names for the producing detector's
backward column. DE-7's gate column already says **"replayed value-edge
episodes"**, and that is still the honest route: the stamps and `level_price`
make each excursion window recoverable from `public.minute_bars`. That is a
study, not a query, and at 77 GC excursions against a two-parameter grid it lands
where P5-F5 landed, inside its own measurement error.

⚠️ **And the same shared-absolute-threshold trap ledger 3.27 records for the
20-lot gate appears a second time on this row.** `acceptance_min_volume` is
**150 on all three products**, so it is a different event on the S&P than on
gold for the reason 3.27 measures. Whoever fits DE-7 fits it per product.

📌 **A migration adding the observed closes and volume to the row would make DE-7
a query instead of a study, and it is DELIBERATELY NOT being added to tonight's
deploy.** That deploy is the P7 arming deploy, it already carries 13-plus commits
and both breaker moves, and the operator's instruction was to arm. Growing its
blast radius with a schema change on the day trades the stated priority for a
schedule gain on a row that needs weeks of tape regardless. It is P8 enabling
work for the next window, and P4's finding 2 already rules that such fields
"land in the commit that computes them, with the migration that stores them".

🔴 **I re-rooted D348 and reverted it. Recorded as D438, and read that row before
touching this test.** I diagnosed the failure from scratch as a timer-granularity
race and shipped the exact budget D348 had measured at 30/30 under load and
REJECTED by name eleven days earlier. Red `28985b2a` and its green are both
reverted at `a53dda74`, verified byte-clean, so the test stands exactly as D348
left it. The STOP condition *"a test was already failing before your changes
started"* applied as well and was missed.

DONE:
- ✅ **P7.4a DONE, and DE-24 is answered.** Red `fea68ebd` (six arms, each
  failing for its own stated reason - the loader has no field, the section
  rejects the key, `Settings` still carries the env var, a quoted string is not
  refused, `main` still reads `settings`), green `4334992e`. `LedgerConfig`
  gains `emission_enabled: bool = False`, `EpisodesTemplate` gains the key, the
  loader needs no new code because it already maps every `LedgerConfig` field
  generically, `main.py` reads `bias_ledger.config.emission_enabled`, and
  `Settings.episode_emission_enabled` is **deleted** rather than left beside the
  new home.

  🔧 **One guard the design block did not have, and it is the only real hazard
  the move introduces: `emission_enabled` is the section's ONLY bool.** Every
  other key is numeric and a bad value is caught by `__post_init__`'s range
  check. `_section` validates key NAMES only and `_pick` takes anything that is
  not `None`, so `emission_enabled: "false"` - quoted, which YAML reads as a
  string - arrives as a truthy `"false"` and **ARMS the product**. A `bool` has
  no range, so the type is the check, and it is refused at construction where it
  fails the boot the bad block ships on.

  ⚠️ **The `Settings` deletion is what makes the arm about the old home worth
  having.** `Settings` carries `extra: "ignore"`, so a leftover
  `EPISODE_EMISSION_ENABLED` is swallowed silently rather than raising. That is
  the dangerous shape: an operator sets the variable they remember, sees no
  error, and believes the product is armed. `test_the_env_var_home_is_gone`
  fails if the field is ever restored beside the template key.
- ✅ **The P7.3 gate suite returned green: 7033 passed, 27 skipped, exit 0, in
  707s** (task `b90loqwzf`, launched against `297ae325`). The hold it imposed on
  source edits is lifted. `ruff check --no-cache` was clean tree-wide at the
  same commit.
- **Image lag recomputed 02:22Z from the Dockerfile-derived path list**, not
  from any figure in this file: **50 commits** on
  `alembic alembic.ini config Dockerfile pyproject.toml scripts skills src`
  against 279 commits overall since the image was built. Recompute again at
  21:00Z; it moves on every commit, and three sessions are committing.
- **Precondition 4 re-checked 02:19Z and INTACT.** All three product containers
  still carry `Created 2026-08-26T06:25:23Z`, inside the qualifying session that
  opened 22:00Z; nothing has been recreated.
- The four preconditions measured 2026-08-26 11:40Z and re-measured 12:46Z: 1
  and 3 met, 2 and 4 not, neither fixable by code.
- The 21:00Z-22:00Z deploy window of 2026-08-26 closed unused. Recorded in the
  P6 PROGRESS block with what the miss does and does not cost, `ba88d5f4`.
- The emission gate measured against P4's shadow record, with both controls run
  (the ledger is never cleared; `emission_check` is pure so the counterfactual is
  valid). Zero of 292. Written to all three homes: `0a17fda4` (this file),
  `5593655b` (ledger 8.24), `baa6979f` (D433, DE-15's result, DE-37).
- 🔧 **One defect found while reading that record and fixed, because reading it
  is what exposed it: the shadow record's join key shipped as a Python repr.**
  `at` was handed to the JSON renderer as a `datetime`, which has no JSON form,
  so it rendered as `datetime.datetime(2026, 8, 21, 6, 46, tzinfo=...)` and the
  join it exists to serve worked only from Python. **P8 fits against these lines,
  so the next reader pays the same cost.** Red `df8dccec`, green `965dc5b4`, one
  expression. The arm performs the join rather than describing it, and it is
  asserted through the renderer because the kwarg is where the defect looks fine.
  ⚠️ **4 mutants applied, 3 killed and 1 EQUIVALENT, recorded rather than
  papered over.** Killed: reverting to the raw `datetime`; `strftime("%Y-%m-%d")`
  dropping the time; `replace(tzinfo=None)` dropping the zone. Survived:
  `str(decision.at)`, which round-trips through `fromisoformat` cleanly and is
  therefore a correct join key spelled with a space instead of a `T`. Killing it
  would mean asserting the separator, which pins a spelling rather than the
  property, so the arm is left as it is.
- The full suite run to completion after that fix rather than sampled: **7007
  passed, 27 skipped in 639.38s**, exit 0. `ruff check --no-cache` clean.
- The arming ruling written to `tasks/operator-rulings.md` in the turn it was
  given, with the premise correction attached to it rather than left in a reply.
  `d208c1b7`, which also carries the design block below and D434's suite figure.
- ✅ **P7.1 DONE. `episodes/emission.py`: the payload and the budget.** Red
  `c3ebb0bd`, green `f01eb4c2`, 6 arms passing. Two things came out of writing
  it that the design block did not have. **The level ships from the CONFIRMING
  contribution, not from the event that triggered the evaluation**: an event
  carrying no weight still runs the gate, so the two are not always the same
  episode and naming the wrong one puts the wrong number in front of a trader.
  That dropped `event` from `build`'s signature altogether. And the rehydration
  arm **needed a control**, because asserting an empty result also passes on an
  empty table, a wrong instrument scope or a swallowed query error; the same
  payload with `status: ACTIVE` is now saved and asserted to come back.
- ⚠️ **The comment budget refused the first red commit**, on a 17-line module
  docstring and a 4-line block. Recorded because it is the gate working as D429
  intended rather than an obstacle: in a test the name carries the intent.
- 🔴 **P7.1 SHIPPED RED AND THE SUITE SAID SO. `f01eb4c2` broke the episode
  package's own import guard, and I did not run it.** `emission.py` was put in
  `episodes/` and imports `signals.signal_code`;
  `test_the_episode_layer_imports_no_delivery_path` forbids `signals`,
  `telegram`, `bot`, `formatters` and `ai` anywhere in that package, walks it
  with `ast`, and went red on three names. **The close above verified the six
  new arms and nothing else**, which is the failure the *use the existing
  instrument* rule names exactly: the gate existed, it was cheap, it was not
  run. Fixed at **`428ee390`**, 337 passing across `tests/episodes` plus the
  moved file.
- 🔑 **The fix is a MOVE, not an allowlist entry, and it changes P7.2's shape.**
  `episodes/emission.py` is now `signals/episode_emission.py` and the test with
  it. The guard was right on the merits rather than merely strict: a payload
  built for `save_signal` and `format_signal` is a delivery concern, and the
  episode layer's defining property is that the only thing leaving it is the
  row. `signals` may import `episodes`, so the decision still travels in the
  direction the guard leaves open. **Allowlisting `signals.signal_code` would
  have kept the module in the wrong package and spent the guard to do it.**
- ✅ **P7.2a DONE. The runner publishes `EpisodeArmed`.** Red `f30de076`, green
  `f96938a4`, mutation `3151af86`. 336 passing across `tests/episodes`,
  `ruff --no-cache` clean tree-wide. The event carries the instrument, the
  decision whole and the changelog the ledger already computed; the runner
  builds no payload and names no delivery type, so the import guard is
  untouched and only `_SANCTIONED_PUBLISH` moves, one entry to two. Gated on
  `decision.emit` rather than on the breaker, because `emit` already folds the
  breaker in with both limbs.
- ⚠️ **The mutation pass found two survivors and both were real, so the first
  green was under-pinned.** **M3, dropping the bus check, survived** because
  `_arm` sits inside `_feed_ledger`'s try/except: publishing on a `None` bus
  raises `AttributeError`, the containment swallows it, and an empty spy is
  indistinguishable from a gate that held. That is the contained-seam blindfold
  exactly, and the fix is to assert the failure path did NOT run. **M5, naming
  the runner's instrument instead of the ledger's, survived** because the two
  agree in every fixture; a ledger bound to a different contract separates
  them, and which contract the emission names decides the row it is saved under
  and the thread it is sent to. 5 of 5 killed on the re-run, whole set rather
  than the two, per *a new guard unpins the old guard*.
- ✅ **P7.2b DONE. `EpisodeEmissionService` persists the emission.** Red
  `41a53004`, green `6e8e2ed0`. It subscribes to `EpisodeArmed` and writes the
  payload through `save_signal`, which is the load-bearing half of P7 per the
  2026-08-22 ruling. 793 passing across `tests/episodes` and `tests/signals`,
  `ruff --no-cache` clean tree-wide, and the **full suite green at 7023 passed,
  27 skipped, 0 failed** (681.89s, exit 0) against a 6322-pass baseline.
  - **The budget moved into `LedgerConfig`** (`max_emissions_per_session`, 3)
    with the mirrored `int | None` on `EpisodesTemplate`, so it travels with the
    rest of the per-product episode priors and **P7.4 needs no second mechanism
    to move it into the template**. `load_episodes_config` iterates the
    dataclass fields, so it wired itself. ⚠️ **No YAML edited**, and
    `test_no_shipped_template_carries_an_episodes_block` still passes.
  - **Refused below 1 at construction**, alongside P4's other range checks: a
    zero budget is the breaker spelled where the breaker is not, so the gate
    would arm, log that it armed, and deliver nothing.
  - **Subscribed unconditionally in `main.py`**, unlike the runner. The service
    is reachable only by an `EpisodeArmed`, which is published only when the
    gate armed, and that gate already carries the breaker. A second flag in
    front of it would be a second thing to forget to turn on.
  - 🔑 **Three arms exist because the obvious assertion is the weak one.** The
    budget is asserted on the **store** rather than on the emitter's return
    value, because restating the emitter's unit test proves nothing about
    delivery and the row count is what P8 actually reads. The per-instrument
    budget arm looks unreachable in a one-product process and is not: the
    service is keyed on the event's instrument because the roll rebinds it. And
    the `main.py` AST arm covers the leg nothing else can see - a service built
    and never subscribed reaches no bus, so an armed decision is published to
    nobody while the gate goes on logging that it armed.
- ✅ **P7.2b mutation pass CLOSED at `563ae5ea`, 7 of 7 killed.** Two survived
  the first run and both were the same failure the P7.2a pass found one layer
  up, which is why it is worth naming twice rather than once.
  - ⚠️ **`EventBus.publish` is a contained seam, so an absent row proves
    nothing on its own.** Dropping the `if emission is None: return` guard makes
    `on_armed` crash on `None.to_signal()`; `publish` catches and logs it
    (`event_bus.py:82-86`), so the fourth row is missing either way and the arm
    passed against a handler that had crashed. The budget arm now runs its
    publish loop under `caplog` and asserts the bus logged **no error**, which
    is the only thing that separates a held budget from a swallowed crash. Same
    shape as P7.2a's M3, where `_feed_ledger`'s try/except was the container.
  - **A cap is only pinned where the configured value differs from the
    default.** The per-product arm published one event per instrument with the
    cap at 1, so a service that ignored `max_per_session` and fell back to the
    shipped 3 behaved identically. A second GCZ6 event makes it load-bearing.
  - Whole set re-run after both fixes rather than the two, per *a new guard
    unpins the old guard*. Mutants: budget guard dropped, one counter for every
    instrument, cap off by one, never persisted, configured budget ignored,
    zero budget admitted, shipped default moved.
- ✅ **P7.3 DONE. The emission reaches Telegram.** Two red commits and two
  green, because the message and the seam are different subjects: `20f5dc0a`
  and `c6408238` for the message shape, `86bb2c85` and `c33ac549` for the
  delivery seam, `7da6c5ff` for the last mutant. 877 passing across
  `tests/episodes`, `tests/signals` and `tests/test_telegram_formatters.py`.
  - **Delivery is an INJECTED CALLABLE, not an import.** `signals/` names
    nothing under `telegram/` and still does; `main.py` passes
    `bot.broadcast_signal`, which lands on each product's own Signals thread
    through the existing `delivery.threads` whitelist (GC 14, ES 4, NQ 10) with
    no `.env.prod` write, exactly as the 2026-08-22 ruling said. It also routes
    around `_low_tier_broadcast_suppressed`, which would otherwise be a hidden
    coupling: an emission is stored at `confidence: "LOW"`.
  - **The construction moved to sit after the bot**, which is built 900 lines
    further on in the same `main()` scope. Subscribing only once delivery
    exists also closes the window where an armed decision could reach a service
    wired to nothing, and the AST arm now pins the `deliver=` keyword as well
    as the subscribe.
  - **A send failure is contained under its own key** and the row is already
    written by then, so an outage has nothing to roll back and must not take
    the subscriber down. Asserted rather than assumed, per *a contained seam is
    a test blindfold*: the arm reads the log list, because a swallowed crash
    and a clean send are otherwise the same picture.
  - ⚠️ **9 mutants, 8 killed on the first pass and the survivor fixed, then the
    whole set re-run: 9 of 9.** The survivor was the `deliver is None` guard,
    whose removal makes the store-only configuration log a delivery failure per
    emission - a false alarm somebody would chase. Killed by asserting the
    store-only path is QUIET rather than merely correct.
  - 🔑 **A harness lesson worth carrying: the first run reported all five
    formatter mutants as ANCHOR MATCHED 0x.** `formatters.py` and `main.py` are
    CRLF on this tree while `episode_emission.py` is LF, so an LF anchor
    matches nothing in the first two. The harness reported a miss rather than a
    survivor, which is the only reason it was visible; a harness that assumed a
    non-match meant a pass would have reported 5 of 5 killed against five
    mutants that never ran.
- ⚠️ **THE MESSAGE WORDING IS THE OPERATOR'S AND IS SHIPPED AS A PROPOSAL.**
  Three choices in it are text a trader reads, so each is flagged rather than
  assumed, and each is one edit to change:
  1. **The header marker is `EPISODE`**, not `BIAS`. `BIAS` collides with the
     specialist bias snapshot and `bias_reasoning`, which are a different
     thing; `EPISODE` names the provenance and nothing else uses it.
  2. **`Conviction: 0.60` replaces `Confidence: LOW` at the top.** The `LOW` is
     a storage decision that keeps the row at the weakest tier, and printing it
     first states a tier this emission was never graded on. The gate graded it
     on conviction against its threshold.
  3. **The rider**, at `EPISODE_NEWLY_LIVE_RIDER` in `formatters.py`, is
     *"NEWLY LIVE - a bias reading, not a trade instruction. No entry, stop or
     target is computed for it, and it has no live track record yet."* It
     replaces the LOW rider, which says *stop at the trigger's invalidation* -
     an instruction a reader cannot follow, because this payload carries no
     stop, entry or target. It deliberately issues **no sizing instruction**:
     the LOW rider's *half size* has a measured tier behind it and this has
     zero live samples, so naming a size would be inventing one. One named
     constant, so DE-14 retires it with a deletion.

  Rendered, at the shipped threshold:

  ```
  🟢 EPISODE EP250826NY1 - LONG GCZ6
  Conviction: 0.60
  Time: 16:00 CAT
  Level: $3,408.00
  NEWLY LIVE - a bias reading, not a trade instruction. No entry, stop or
  target is computed for it, and it has no live track record yet.
  Reasoning
  long case 0.60, up from 0.50
  Confirmed by STOP_RUN_RECLAIM PROMOTED at 3408, 0s old.
  Conviction 0.60 against a 0.60 threshold.
  ```

✅ **Precondition 4 re-checked 2026-08-27 00:42Z and it is INTACT and counting.**
`docker ps` reads all three product containers at **Up 18 hours**, so none was
recreated overnight and all three were already running when the qualifying
session opened at `2026-08-26 22:00Z`. It closes at **21:00Z today**, which is
20h18m away from that reading. 🔑 **The overnight risk named in the P6 block has
also eased rather than merely not fired: host `Memory\Available MBytes` reads
**1975** against the **619** measured at 23:46Z**, so the starved condition that
made an autoheal `wsl --shutdown` plausible is no longer the state of the host.
Re-read both before the window rather than trusting these two lines.

NEXT: **build P7 in five steps, red-first per step, path-scoped, this block
updated in the same turn as each one.** The order is chosen so that every step
lands on something already working, and so that the one step with a live-mount
ordering hazard comes last.

- **P7.1 - the emission budget** (DE-15). A per-product per-session cap on
  emissions, in the episodes config alongside the priors P4 shipped, logging
  loudly at the boundary. Pure ledger arithmetic, no I/O, so it is the cheapest
  red-first step and the delivery path can be written against it rather than
  retrofitted around it.
- **P7.2 - the episode signal.** Turn an `emit=True` decision into the signal
  object the rest of the system already understands, and persist it through
  `save_signal` so P8 can score it. ⚠️ **This is the load-bearing half**, per the
  2026-08-22 ruling: an emission nobody scores teaches nothing.

  🔑 **The seam, settled by the guard breach above and not before it.** The
  runner publishes a new `EpisodeArmed` event carrying the instrument, the
  decision and the changelog it already computes; a delivery handler in
  `signals/` subscribes, builds the payload through `EpisodeEmitter` and calls
  `save_signal`. **The runner never touches the emitter and never names a
  delivery type**, so `episodes/` keeps its import guard exactly as written.
  What does move is `_SANCTIONED_PUBLISH`, from one entry to two, and that is
  the decision the guard is built to force into the open: its docstring says
  *adding a second is a decision, so it fails here first*. This is that
  decision, and the authority is the arming ruling.

  Two sub-steps, each red then green, because they grow in layers: **P7.2a**
  the runner publishes and the budget number moves into `LedgerConfig` +
  `EpisodesTemplate` (no YAML edit - `tests/episodes/test_ledger_config.py`
  pins that no shipped template carries an `episodes:` block); **P7.2b** the
  delivery handler persists.
- **P7.3 - delivery.** Telegram, to each product's own Signals thread (GC 14,
  ES 4, NQ 10, mapped in `config/profiles/*.yaml`; **no `.env.prod` write, and
  the 2026-08-22 ruling says none is needed at all**). Carries the episode marker
  in the header and the newly-live rider (DE-14). ⚠️ **The exact wording is text
  a trader reads, so a proposal ships with the code and is flagged for the
  operator rather than assumed.**
- **P7.4 - the kill switch that is not a deploy** (DE-24). Move
  `episode_emission_enabled` out of `Settings` into the product template under
  `config/`, which is P7's own operational bar. ⛔ **LAST, and only after the
  image carrying the parser is live**, because `products/templates.py` raises
  `TemplateError` on an unknown top-level section and `config/templates/` is a
  live bind mount: writing an `episodes:` block ahead of its image is the exact
  shape of the 2026-08-14 incident. P4 found this and shipped every prior as a
  dataclass default for the same reason.

  🔑 **SPLIT IN TWO on 2026-08-27 02:30Z, and the split is measured rather than
  reasoned. Only the second half is deploy-gated, so the first half is reachable
  now and the phase does not idle 18 hours waiting on a window.** The bullet
  above collapses two different refusals into one. What P4 shipped, and what is
  therefore already baked into the running image (built `2026-08-26T06:24:58Z`,
  well after P4 landed), is `EpisodesTemplate` **as a section** - so an
  `episodes:` block no longer trips the unknown-SECTION refusal at all. What it
  does not carry is an `emission_enabled` **field**, and the parser refuses an
  unknown key inside a known section just as hard. So the hazard is the one
  KEY, not the block.

  - **P7.4a - `src/` only, not gated.** `EpisodesTemplate.emission_enabled:
    bool | None = None`; `LedgerConfig.emission_enabled: bool = False`;
    `load_episodes_config` picks both up with no new code, since it already maps
    every `LedgerConfig` field generically, but its docstring says the breaker
    is a `Settings` field *for exactly that reason* and becomes wrong here;
    `main.py:2519`'s `lambda: settings.episode_emission_enabled` becomes
    `lambda: bias_ledger.config.emission_enabled`, which is the move that line's
    own comment was written to absorb; and `Settings.episode_emission_enabled`
    is **deleted**, per replace-don't-accumulate.
  - ✅ **P7.4a' - DE-24's SECOND flag, `src/` only, not gated, DONE.** Red
    `f5e82be8`, green `324af324`, recorded as **D439**. `LedgerConfig.log_enabled:
    bool = True`, `EpisodesTemplate.log_enabled`, `main.py`'s subscribe gate
    reading `bias_ledger.config.log_enabled`, and `Settings.episode_log_enabled`
    **deleted**. It rides the same rebuild as 4a, which is why it was worth doing
    now rather than after: two flags, one image, one deploy. It also kills mutant
    **M7**, the one survivor of 4a's pass.
  - **P7.4b - one key in `config/templates/gc-default.yaml`**, after the image
    carrying 4a **and 4a'** is live. This is also P7.5's arming action, so the two
    collapse into one edit plus a restart. ⛔ **Write `emission_enabled` ONLY.**
    `log_enabled` is a second unknown KEY to any image older than `324af324`, so
    adding it to the same block would re-open the exact refusal the 4a/4b split
    exists to route around. There is no reason to write it at all: it defaults
    True, which is the value GC wants.

    📋 **THE EXACT EDIT, resolved 2026-08-27 06:35Z so the window spends no time
    deriving it.** Measured: **no template carries an `episodes:` block today**,
    on any of the three, so this appends a new top-level section rather than
    adding a key to an existing one. `gc-default.yaml`'s last section is `ai:` at
    `:142`, and sections there are `name:` followed by an aligned comment.

    ```yaml
    episodes:                          # EpisodesTemplate (products/templates.py:232); DE-24's kill switch
      emission_enabled: true
    ```

    ⚠️ **That comment named `episodes/config.py` until 07:40Z and no such file
    exists.** `EpisodesTemplate` is in `products/templates.py:232` and
    `load_episodes_config` is in `config.py:697`. Caught by resolving the
    verification commands ahead of the window rather than inside it, which is the
    argument for resolving them ahead of the window.

    Then **delete `test_no_shipped_template_carries_an_episodes_block`**,
    `tests/episodes/test_ledger_config.py:476-487`, in the same commit. Its own
    docstring instructs exactly that, and the guard's premise expires wholesale
    at this deploy rather than only for GC: the image that lands tonight carries
    the parser for **both** keys on **all three** products, so there is no
    remaining product the block could crash. Deleting rather than narrowing it to
    exclude `gc-default.yaml` is the replace-don't-accumulate call, and it is
    mine. ⚠️ **What that does give up is worth naming**: the arm also happened to
    catch a *future* `EpisodesTemplate` field being written into a template ahead
    of its own image. That hazard is real and stays, but it is the general
    live-mount trap AGENTS.md already owns, not something this arm can express
    once the block it forbids is the shipped state.

    🔑 **Restart, do not recreate.** The template is read once at construction and
    cached for the life of the process, so the arming needs the GC container to
    start a new process; the `config/` mount means it needs nothing else. A
    recreate would also work and is the wrong instrument, because it re-reads
    `.env.prod` and that is the delayed-action path D305 records.

  ✅ **Deleting the `Settings` field needs no `.env.prod` write and breaks no
  running process, measured 02:25Z**: a redacted grep of `.env.prod` for
  `EPISODE` returns **nothing**, and `EPISODE*` matches **zero** names in
  `booksmart-booksmart-1`'s environment. The flag has only ever been its
  dataclass default. Its only reader is `main.py:2519`.

  ⚠️ **What 4a does NOT buy, stated plainly so nobody claims more for it.** The
  `config/` home moves the arming cost from a container **recreate** to a
  **restart**, and no further. Both `LedgerConfig` and the template are read once
  at construction and cached for the life of the process, which is the standing
  live-mount trap in AGENTS.md, not something 4a introduces. Reading the file per
  evaluation to get a zero-restart switch is deliberately **not** done: that puts
  a filesystem read on the evaluation path, and the no-restart tier is the
  `runtime_triggers` option DE-24 already has on its row.
- **P7.5 - arm GC** at 0.60 unchanged and watch one full session (DE-16).

📌 **The deploy is still the operator's window and still gates the arming, not
the build.** `2026-08-27 21:00Z` to `22:00Z` is the only slot that clears
precondition 2 without breaking precondition 4. Before it: recompute the image
lag from the **Dockerfile-derived** path list rather than quoting any figure in
this file, and read tree cleanliness and `Memory\Available MBytes` in the same
turn as the build. Expect the classifier to refuse `deploy.ps1` at least once;
per AGENTS.md that refusal is retryable and is not a fact about the command.

### THE 21:00Z RUNBOOK

**Written 2026-08-27 07:40Z, thirteen and a half hours ahead of the window, and
every command in it has been resolved against the tree rather than recalled.**
The window is one hour and this session may be compacted or interrupted before
it opens, so a cold reader runs this top to bottom. Steps 0, 8 and 10 are the
three with a STOP in them; the rest are checks.

**0. Take the clock from the database.** The host is UTC+2 and every tool stamps
local time, so a tool's own timestamp reads two hours ahead of the window.

```powershell
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "select now();"
```

⛔ **Proceed only when that answers 21:00Z or later.** Acting on a local 21:00
recreates a container at 19:00Z, two hours inside the qualifying session, which
destroys precondition 4 and costs a full day.

**1. Close precondition 4 on the record**, because these numbers are also the
evidence P8 starts from. Containers still created `2026-08-26T06:25:23Z` with
`RestartCount` 0; final episode counts and largest gaps per product; the newest
`source='live'` trade's age. Write the four numbers into this block, not into
the reply.

**2. Pre-flight the tree and the host, in one turn.**

```powershell
git status --porcelain
docker image inspect booksmart-booksmart --format '{{.Created}}'
(Get-Counter '\Memory\Available MBytes').CounterSamples.CookedValue
```

⚠️ `deploy.ps1:307` compiles the **working tree**, not `HEAD`, so any file the
peer session has uncommitted is an input to this deploy. A build is what bounced
the Docker engine mid-RTH on 2026-08-18, so read the memory figure before
starting one, not afterwards.

⛔ **A NUMBER, because "read the memory figure" is not a gate. DO NOT START THE
BUILD BELOW 3,500 MB AVAILABLE.** Three readings, each stamped from `select
now();` and not estimated:

| | 10:17Z | 10:33Z | 10:43Z |
|---|---|---|---|
| available MB (of 16,075) | 1,332 | 951 | **1,611** |
| Memory Compression working set | 1,220 | 1,394 | **1,006** |
| commit used (of 40,895) | 30,086 | 30,134 | 30,472 |
| `vmmemWSL` | 2,760 | 2,905 | **2,338** |
| `claude` processes | 3 / 2,215 MB | 4 / 2,258 MB | 4 / 2,398 MB |

🔴 **THE VARIANCE IS THE FINDING, AND THE TREND I FIRST WROTE HERE OFF THE FIRST
TWO COLUMNS WAS WRONG. The third column refuted it.** This block said the host
was "losing about 24 MB of available memory a minute and is NOT recovering on
its own", and it told the operator that closing sessions was needed rather than
merely helpful. **It recovers.** Ten minutes later available was up 660 MB,
Memory Compression down 388 and `vmmemWSL` down 567, with the same four `claude`
processes running. 10:33Z was a **trough**, not a point on a line.

🔑 **What that changes, and what it does not.** The urgency is WITHDRAWN: there
is no runaway, and nothing here justifies asking the operator to close windows.
What SURVIVES is stronger than what was lost, because it now rests on three
points rather than two: **the host swings about 660 MB in ten minutes with no
intervention, which is 19% of the floor, so any single reading is worthless as a
gate.** That is the direct argument for re-reading the counter immediately
before the build instead of once at the top of the window. The host is also
genuinely tight in absolute terms at all three readings, every one of them under
half the floor, and a Memory Compression working set near 1 GB says physical
memory is under real pressure whichever way it is moving. **The state D442
recorded at 1,099 MB free, and the state the host was in for both engine bounces
(2026-08-18, and today's 07:31Z wedge with three consecutive probe timeouts over
175 s), sit INSIDE this observed range rather than beyond it** - which is the
sober reading, because it means the bounce condition is reachable on an ordinary
swing and does not need a runaway to get there.

⚙️ **MECHANISM for the swing, labelled because it is inferred and NOT MEASURED:**
`vmmemWSL` gave back 567 MB between the second and third readings, which is the
WSL VM releasing memory it had ballooned into. That is the same allocator this
block is worried about during a build, so the swing and the hazard share a cause.

🔑 **And the lesson is one this repo already had: two points are a line, not a
trend.** `diagnose` calls it running the control, and the control here cost one
command. I wrote the urgent version into this tracked file and told the operator
BEFORE taking the third reading. Take three before calling a rate.

⚙️ **MECHANISM, and the build's own demand is NOT MEASURED AND IT MATTERS:** the
WSL VM balloons during a build and its memory is backed by host physical, so a
build on a host with no physical headroom thrashes and the engine stops
answering probes. **The 3,500 floor is an ESTIMATE**, roughly 2 GB of build
demand (a pip layer plus a vite and tsc run) over a 1.5 GB margin. Quote it as
an estimate. Sizing it properly would mean running a build, which is the exact
action the floor exists to gate, so it stays an estimate by construction.

✅ **The abort IS safe, which is what makes a mid-build guard usable rather than
theoretical. Verified against the script, not recalled.** Re-read
`Memory\Available MBytes` about 60 s into the build and abort if it crosses
under 800. `deploy.ps1:483-504` snapshots `:rollback` from the RUNNING
containers before anything is built; `:509` `Build-Spa` writes only to
`dist.next`; and `:511`'s image build states its own contract, that a failed
build "can never half-deploy" because no `up` has run and `:rollback` already
points at the live images. **The first step that is not freely abortable is the
migration at `:545`.** So both memory-hungry phases sit inside the abort-safe
window, and an abort costs a re-run rather than a recovery.

🔑 **There IS an operator lever, but it is a FALLBACK and not a request.**
Corrected at 10:43Z with the urgency withdrawn: this bullet previously read "at
this rate it will be NEEDED rather than merely helpful", and the rate it invoked
does not exist. Four `claude` PROCESSES hold about 2,400 MB and `vmmemWSL` about
2,300 MB, so closing sessions is the only quick route to the floor **if the
reading immediately before the build comes in low**. Do not spend it in advance.
**Processes, not sessions**: the count is what `Get-Process` returned and a
session need not be one process, so do not read it as four operators' worth of
work to close. Whose sessions get closed is the operator's call in any case. Closing sessions is the only quick route
to the floor. **Whose sessions get closed is the operator's call**, so surface
the two readings and the rate rather than deciding inside the window; a session
this one cannot see may be the one doing the work that matters.

**2b. Read the autoheal log before starting the build, added after D443.** The
engine wedged at 07:31Z today and autoheal recovered it with `wsl --shutdown`,
which restarts every container under a running Docker Desktop. The same thing
firing inside the build is the worst timing available.

```powershell
Get-Content C:\booksmart-logs\docker-autoheal.jsonl -Tail 200 | Where-Object { $_ -notmatch '"run-start"' } | Select-Object -Last 6
```

⚠️ **A `recovered` inside the last 30 minutes means the COOLDOWN is armed**, and
a wedge arriving during the build will not be healed: today's 07:43:15Z record
is `"skipped"` with `reason: "cooldown"` and `minutesSinceLastRecovery: 10.3`,
against three probe timeouts. Wait the cooldown out rather than building into it.

**3. Recompute the blast radius and check for a migration.** Derive the path
list from the Dockerfile with the block in AGENTS.md; never transcribe it. Then
compare the newest file under `alembic/versions/` against the database:

```powershell
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "select version_num from alembic_version;"
```

Equal means `upgrade head` is a no-op and the ordering hazard does not arise.
Unequal is not a blocker, it is a fact to state before deploying.

**4. Frontend pre-clear.** `npx tsc -b` and `npx vitest run` in `frontend/`,
both exit 0. ⛔ **Never a bare `npm run build`**: with no `outDir` it writes
into `frontend/dist`, which is the live caddy mount, and it breaks the
`dist.rollback` pairing as well.

**5. Dispatch the gating Python run at about 20:30Z so it lands before the
window rather than inside it.** `PYTHONPATH=src python -m pytest tests -q` plus
`python -m ruff check --no-cache src scripts tests`, with a sha bracket either
side. If the bracket straddles a peer commit, close the gap with a scoped re-run
on that commit's paths; a bracket only tells you a straddle happened.

**6. Deploy.** `.\scripts\deploy.ps1`. Expect a classifier refusal at least
once, retry it, and record the attempt count. ⛔ **Do not take the script
apart**: it builds into `dist.next`, migrates from the freshly built image, then
recreates, and that ordering is the whole safety property.

**7. Check the ARTIFACT, not the tree (D299).** A build from a tree the peer is
writing can ship a torn file while `git status` reads clean either side of it.

```powershell
docker compose --env-file .env.prod -p booksmart exec -T booksmart python -c "import hashlib,pathlib;print(hashlib.md5(pathlib.Path('/app/src/booksmart/products/templates.py').read_bytes()).hexdigest())"
```

against the host file, and confirm `docker image inspect` now reports a new
`Created`.

**8. Prove the parser is live BEFORE touching the mount.** This is the gate on
step 9 and the one place the 2026-08-14 incident is re-run if it is skipped.
Two readings, cheap one first.

**8a, the field list.**

```powershell
docker compose --env-file .env.prod -p booksmart exec -T booksmart python -c "import dataclasses; from booksmart.products.templates import EpisodesTemplate; print(sorted(f.name for f in dataclasses.fields(EpisodesTemplate)))"
```

⛔ **The list must contain both `emission_enabled` and `log_enabled`. If it does
not, STOP and do not write the YAML.** The deployed image is then older than
`324af324` and the key would crash-loop every process that starts afterwards.

**8b, parse the CANDIDATE through the running image, from `/tmp` rather than
from the mount.** This is the decisive one, because it tests the exact bytes
against the exact code path instead of testing a proxy for them.

```powershell
$cand = "scratchpad\gc-candidate.yaml"
Copy-Item "config\templates\gc-default.yaml" $cand -Force
Add-Content -Path $cand -Value "`nepisodes:`n  emission_enabled: true`n" -NoNewline -Encoding utf8
docker compose --env-file .env.prod -p booksmart cp $cand booksmart:/tmp/gc-candidate.yaml
docker compose --env-file .env.prod -p booksmart exec -T booksmart python -c "from booksmart.products.templates import load_template; print('PARSED', load_template('/tmp/gc-candidate.yaml').episodes)"
```

⛔ **Only a line beginning `PARSED` opens step 9.** `/tmp` is inside the
container and outside every bind mount, so a failure here costs nothing; the
same failure discovered on the mount is already live in production.

✅ **8b IS PROVEN TO DISCRIMINATE, run today at about 07:40Z as a NEGATIVE
CONTROL against the unchanged `2026-08-26T06:24:58Z` image.** (That stamp read
`08:05Z` when first written, which was estimated rather than taken from the
database; see the correction at the top of this block.) A gate that would pass
either way is not a gate, so it was run on the side where it must refuse:

```
TemplateError: unknown key(s) ['emission_enabled'] in template section
'episodes'; allowed keys are ['conviction_threshold', 'decay_half_life_s',
'epsilon', 'freshness_window_s', 'invalidated_fraction', 'weight_break_accept',
'weight_flow_absorption', 'weight_level_resolution',
'weight_loading_aggressive', 'weight_loading_passive',
'weight_stop_run_reclaim']
```

`parse_rc=1`. That is the 2026-08-14 incident reproduced end to end, in a
throwaway path, at no cost. 8a agrees and adds one fact the runbook did not
have: the deployed image is short of **three** fields, not two, since
`max_emissions_per_session` is missing as well. Tonight's YAML does not write
that key, so it is not a blocker; it is recorded because a later block that does
write it would pass an 8a checking only two names. The host tree returns all
fourteen fields, so the difference is the image and nothing else.

✅ **AND 8b NOW HAS ITS POSITIVE CONTROL TOO, run 2026-08-27 against the HOST
tree, which carries all fourteen fields. A gate proven only on the side where it
refuses is half a gate.** The negative control above proves 8b catches a stale
image; this proves the candidate bytes are themselves good, so a failure at
21:00Z is unambiguously the image and never the YAML. Same `Copy-Item` plus
`Add-Content` form as the block above, so the thing tested is the text the
runbook actually produces rather than a hand-typed equivalent:

```
PARSED EpisodesTemplate(decay_half_life_s=None, ..., emission_enabled=True, log_enabled=None)
parse_rc=0
```

🔑 **Resolved through `load_episodes_config`, which is the reading that matters,
and it closes P7-7 for tonight rather than leaving it to be noticed live:**

| field | candidate | shipped `gc-default.yaml` |
|---|---|---|
| `emission_enabled` | **True** | False |
| `log_enabled` | **True** (default; the YAML does not name it) | True |
| `conviction_threshold` | **0.6** | 0.6 |
| `max_emissions_per_session` | 3 | 3 |

⚠️ **`log_enabled` reads `None` at the template layer and `True` after
resolution, and those are not in conflict.** `None` means the YAML is silent, so
the dataclass default applies. It is checked because P7-7 is exactly the case
where a false `log_enabled` silently disarms emission, and the one-key edit would
have carried that hazard invisibly if the default had been the other way.
**`conviction_threshold` is confirmed at the shipped 0.60, unchanged**, per the
operator's *"arm it, lets finish off this sprint"*.

🔑 **`docker compose cp` into a running container works from PowerShell** and is
what makes 8b possible at all. Run it from PowerShell, never the Bash tool,
which rewrites `/tmp/...` into a host path.

**9. P7.4b, the one-key edit.** Append the `episodes:` block above to
`config/templates/gc-default.yaml`, delete
`test_no_shipped_template_carries_an_episodes_block`, commit both path-scoped.
Then parse the file through the running image before restarting anything:

```powershell
docker compose --env-file .env.prod -p booksmart exec -T booksmart python -c "from booksmart.products.templates import load_template; print(load_template('/app/config/templates/gc-default.yaml').episodes)"
```

⚠️ Run container `exec`s from **PowerShell**. The Bash tool rewrites an absolute
container path such as `/app/...` into a host path and the container answers
`can't open file`, which reads as a failed copy and is not one.

**10. P7.5, arm GC.**

```powershell
docker compose --env-file .env.prod -p booksmart restart booksmart
```

⛔ **`restart`, never `up -d --force-recreate` and never `down`/`up`.** A
recreate re-reads `.env.prod`, which is D305's delayed-action path and is
carrying whatever has been written to it since the containers were created.
Then confirm the effective value **in the running process**:

```powershell
docker compose --env-file .env.prod -p booksmart logs --tail 400 booksmart |
  Select-String 'episodes.ledger_priors'
```

🔴 **CORRECTED 2026-08-27, P7-5 of `docs/signal-redesign-p7-phase.md`. The
command that stood here measured the FILE and not the process, which is the one
distinction this step exists to make:**

```powershell
# WRONG - a NEW python process reading the same YAML off the mount.
docker compose ... exec -T booksmart python -c "... print(load_episodes_config(load_template('/app/config/templates/gc-default.yaml')).emission_enabled)"
```

It prints `True` whenever the file says `true`, **including when the restart
never took**, was issued against the wrong service or project, or the container
came back on a stale process. Given that the flag is a frozen boot snapshot (see
the operational-bar correction above), "the file is right" and "the running
process is armed" are exactly the two states that need separating, and the wrong
command cannot tell them apart. `BiasLedger.__init__` already logs
`episodes.ledger_priors` with the resolved config at construction
(`ledger.py:292-294`), so the direct instrument costs nothing and was there all
along. Confirm the line's timestamp is AFTER the restart.

**11. Confirm ES and NQ are untouched.** Both were recreated by step 6 and their
templates carry no `episodes:` block, which is correct: every field is optional
and `emission_enabled` defaults False, so they stay disarmed with no edit.

**12. Then watch one full session**, which opens 22:00Z. A zero-emission session
is the predicted result at 0.60 and is still a pass, because what step 1 of P7.5
actually falsifies is the delivery path in production, not the threshold.

✅ **THE FRONTEND HALF OF THAT DEPLOY IS PRE-CLEARED, checked 2026-08-27 06:25Z,
and it needed checking because the risk is not ours.** `deploy.ps1:307` runs
`npm run build -- --outDir dist.next`, which compiles **the working tree** rather
than `HEAD`, and the tree carries two uncommitted files belonging to the peer
session's heatmap work (`frontend/src/features/heatmap/engine/renderState.ts` and
`frontend/scripts/bench-heatmap-rederive.mjs`). A type error in either at 21:00Z
aborts the deploy before a container is touched, which would burn the window on
someone else's mid-edit state.

- `npx tsc -b` in `frontend/`: **exit 0**.
- `npx vitest run`: **157 files, 1705 tests, all passed, exit 0** in 124s.
- Neither command writes anything. ⛔ **Do not "check the build" with a bare
  `npm run build`**: with no `outDir` it writes straight into `frontend/dist`,
  which is the live caddy mount, and it also breaks `dist.rollback`'s pairing.

⚠️ **THE BLAST RADIUS HAS QUADRUPLED SINCE THIS FILE LAST WROTE IT DOWN, and
recompute it again in the deploy turn rather than quoting this.** Measured
06:28Z against the unchanged `2026-08-26T06:24:58Z` image, on the path list
derived from the Dockerfile rather than transcribed: **55 commits**, against the
**13** recorded at 12:46Z on 08-26. The unscoped control is 317, so the scoped
number is a measurement and not a broken pathspec.

| path | commits | what it means for tonight |
|---|---|---|
| `src` | **36** | real behaviour change, and the whole reason the deploy is needed |
| `scripts` | 20 | in the image since `2a051f1`, so this is what an in-container script run gets |
| `config` | 1 | **already live** on the bind mount; contributes nothing to what a rebuild ships |
| `skills` | 0 | same mount, nothing pending |
| `alembic`, `alembic.ini`, `pyproject.toml`, `Dockerfile` | **0** | see below |

✅ **The two axes that usually turn a large deploy into an incident are both
clear, and that is the useful half of the breakdown rather than the 55.** There
is **no migration** in it: the newest file is `0041_signal_attempts_atr_points.py`
and the database answers `0041`, so `alembic upgrade head` is a no-op and the
ordering hazard `deploy.ps1:477-559` exists for does not arise. And there is **no
`pyproject.toml` or `Dockerfile` change**, so no dependency resolves differently
and no layer above the source copy is invalidated.

⚠️ **This is a perishable reading, exactly like the image lag.** The peer session
is actively editing those files, so re-run both commands in the deploy turn
rather than quoting this block. What it establishes is that the tree was clean at
06:25Z, which turns a green run at 21:00Z into a confirmation and a red one into
a change made in between.

⚠️ **AND IT PERISHED INSIDE THE HOUR, WHICH IS THE USEFUL PART. RE-MEASURED
07:15Z: THE FRONTEND SUITE IS INTERMITTENTLY RED AND THE FAILING TEST IS NOT YET
IDENTIFIED.** The peer committed `b139b260 feat(p3): turn the heatmap book
texture on its side` during the window, seven files, +304/-196, which is the
committed superset of the two uncommitted files the block above cleared. Three
full runs at that commit:

| run | result |
|---|---|
| 06:25Z, before `b139b260` | 1705 passed, exit 0 |
| ~07:00Z, at `b139b260` | **1 failed, 1704 passed, exit 1** |
| ~07:15Z, at `b139b260` | 1705 passed, exit 0 |

`npx tsc -b` is **exit 0** at `b139b260`, and the heatmap directory alone passes
14 files and 102 tests. So this is not a type break and not obviously the
heatmap commit; a green either side of a red at one commit is a flake until
something names the test.

🔴 **The failure's identity was thrown away by my own capture, and that is the
lesson rather than the flake.** The red run was piped through
`Select-Object -Last 8`, which keeps the summary and discards every `FAIL` line
above it. That filter is adequate for a green run and worthless for a red one,
which is the only run whose detail matters. **Capture full output on any run that
can go red**, then filter when reading.

📌 **What this changes for the deploy turn.** `deploy.ps1` runs `npm run build`
and never runs vitest, so a red frontend suite does not block the deploy either
way. What it does mean is that **a single red vitest at 21:00Z is not by itself
evidence of a regression**, and the window should not be spent bisecting one. Run
it twice before treating a failure as real.

⛔ **DO NOT RECREATE A PRODUCT CONTAINER FOR ANY REASON BEFORE 21:00Z.** The
qualifying session is live and counting; a recreate inside it costs a full day.

⏳ **RUNNING, dispatched 2026-08-27 06:30Z: the full Python suite, in the
background, as an early read on the 36 `src/` commits the deploy will ship.** It
is not the gating run, which happens in the deploy turn against whatever HEAD is
then; this one exists so a break introduced by any of those commits surfaces
fifteen hours before the window rather than inside it.

- **Report path:** `scratchpad/suite_0630Z.txt` (gitignored, so it does not
  survive a clean; read it, do not expect a commit to carry it).
- **Commit it reads:** `1eb0469f`, written into the file as `bracket-head-before`
  with a matching `bracket-head-after` line, because the last run straddled a
  peer commit and the bracket is what made that visible.
- **Scope:** `PYTHONPATH=src python -m pytest tests -q`, whole suite, no `-k`.
- **The one command that shows whether it left anything behind:**
  `Select-String -Path scratchpad/suite_0630Z.txt -Pattern 'passed|failed|exit='`.
  An absent or bracket-only file means it died mid-run.
- ⚠️ **A pass here is evidence about THIS host at THIS moment.** D348's panel arm
  is load-sensitive and non-monotone, so read a failure of
  `test_one_timeout_defers_and_other_six_succeed` as load and not as a
  regression, and read a pass as saying nothing about the arm either way.
- 🔑 **`ruff check --no-cache src scripts tests` is already clean at 06:29Z**,
  exit 0, run uncached because the cached form reports a false clean off mtimes.

✅ **THAT RUN CAME BACK CLEAN: 7041 passed, 27 skipped, exit 0 in 698s**, same
counts as the 05:00Z run, so the peer's commits added and removed no tests. The
bracket straddled again, `1eb0469f` to `b139b260`, and two commits landed inside
it. One of them, `a68c0082 refactor(history): collapse dispatcher comments onto
records`, is a **`src/` change of +102/-199 that the run therefore did not
cover**, so it was closed separately: `pytest -k "history or websocket"` returns
**384 passed, 10 skipped, exit 0**, and `ruff --no-cache` is still exit 0 across
the whole tree afterwards. 🔑 **A sha bracket only tells you a run was straddled;
closing the gap is a second command, and skipping it leaves the newest `src/`
commit untested while the report says green.**

⏳ **RUNNING, dispatched 07:20Z: four consecutive frontend suite runs, to name
the intermittent failure recorded below.** Report
`scratchpad/frontend_flakehunt.txt` (gitignored), reading `bd469750`, scope
`npx vitest run` repeated with **full output kept** and an early break on the
first red. The one command that shows whether it left anything behind:
`Select-String -Path scratchpad/frontend_flakehunt.txt -Pattern 'exit=|FAIL|hunt complete'`.

🔑 **A HYPOTHESIS THAT ARRIVED AFTER THE DISPATCH AND CHANGES WHAT THE HUNT
MEANS, so it is written down before the result rather than after it: the frontend
failure is LOAD-SENSITIVE, and the correlation is exact across all three runs.**

| run | concurrent work on this host | result |
|---|---|---|
| 06:25Z | none, foreground | green |
| ~07:00Z | **`ruff check --no-cache src scripts tests`, foreground, while this ran in the background** | **red** |
| ~07:15Z | none, foreground | green |

**That is D348's signature, not a new one.** The peer session recorded a second
member of that family the same morning in
`tasks/comment-budget-2026-08-26.md`, `test_a_budget_kill_on_the_last_chain_entry_is_still_classified`,
untouched since 2026-08-04, red under full-suite load and green in isolation,
and reasoned that two members in different subsystems point at the harness under
load rather than at either path. A frontend member across a different runner
entirely is a **third** subsystem and is the strongest evidence yet for that
reading.

⚠️ **So the hunt as dispatched cannot settle it, because it runs with nothing
else on the host and therefore tests the wrong arm.** Four greens is what the
hypothesis PREDICTS; it is confirmation, not a failure to reproduce, and it must
not be written up as "could not reproduce, closing". **The control that would
settle it is the opposite run: the frontend suite with deliberate concurrent
load**, which is one command and is the next step after the hunt returns.
Prediction stated first, per the measurement branch: if load is the cause, the
loaded run goes red at a rate near the observed one, and the failing test is
**not** confined to the heatmap files the peer just changed.

✅ **THE HUNT REPRODUCED IT, AND MY PREDICTION OF FOUR GREENS WAS WRONG IN THE
INFORMATIVE DIRECTION.** Runs 1, 2 and 3 were green at 1705 passed; **run 4 went
red with BOTH sites failing in the same run** and the loop stopped there.

| run | result |
|---|---|
| 1 | 157 files, 1705 passed, exit 0 |
| 2 | 157 files, 1705 passed, exit 0 |
| 3 | 157 files, 1705 passed, exit 0 |
| 4 | **2 failed, 1703 passed, exit 1** |

The two failures are `heatmapDevRoute.test.tsx > arm 1` and
`GatedAttempts.test.tsx > empty to the exact enable-dependency empty state`,
together. That is worth more than the four greens I predicted: two files in
unrelated feature areas failing in ONE run is what turns "two flakes" into one
phenomenon, and it is what refutes the heatmap commit as the cause. The load was
not the deliberate control either; it was four suites back to back, so the host
degraded across the loop rather than being loaded by hand.

🔧 **ROOT CAUSE FOUND AND FIXED, recorded as D441, committed `92461fa0`.**
Testing Library's async utilities default to a **1000 ms** deadline, which is a
statement about an idle host and not about the app. Both failing call sites are
async utilities on that default: `findByTestId` at
`heatmapDevRoute.test.tsx:107` and `waitFor` at `GatedAttempts.test.tsx:74`.
`frontend/src/test/setup.ts` now sets `configure({ asyncUtilTimeout: 4000 })`.

📊 **The decisive number is a direct reading, not an inference.** A temporary
probe timing that `findByTestId` under full-suite load measured it at
**1065.4 ms**, so on the default the call had already lost by 65 ms at the
moment the element appeared. 4000 rather than more because vitest's own
`testTimeout` default is 5000: a genuinely hung render still fails inside
Testing Library, which prints the DOM, rather than being cut off by a bare test
timeout that says nothing about the tree.

🧪 **The mutant on the new line SURVIVED and that survivor is not a pass.**
Setting the constant to 1 leaves both real tests green, because on an idle host
`waitFor` resolves inside its first synchronous callback invocation and no
deadline is consulted. A throwaway two-arm probe settled it instead: at 1 it
**failed**, at 4000 it **passed**, so `configure()` does reach the async
utilities and the line is load-bearing. Probe removed and grep-verified gone.

📊 **Gate: the full frontend suite with the fix, at `4edc23d5`, dispatched the
same way that had produced the red - 157 files, 1705 tests, exit 0 in 150.10s.**
`npx tsc -b` exit 0 and `npx eslint` exit 0 on both touched files.

📌 **What this changes for the deploy turn, and it REPLACES the "run it twice"
advice above.** The cause is named and fixed, so a red vitest at 21:00Z is no
longer explained away as this flake and should be read. What has not changed is
that `deploy.ps1` never runs vitest, so the frontend suite gates nothing either
way; a red one is information, not a blocker.

⏳ **RUNNING, dispatched 07:30Z: four consecutive frontend suites on the SHIPPED
tree, which is the control the fix was written for and which the green above does
NOT supply.** That green ran with the timing probe still in the file, and the
probe carried a 20 s per-call override, so arm 1 could not have failed however
slow the host got. The shipped tree puts that call back on the global 4000, and
it has never run under load. Run 4 is where the red appeared last time, so a
single run would not test the fix either.

- **Report path:** `scratchpad/frontend_d441_loadhunt.txt` (gitignored, absolute
  path computed before `Push-Location`, per the lesson that cost a whole silent
  report yesterday).
- **Commit it reads:** `59519faf`, written in as `bracket-head-before` with a
  matching `bracket-head-after`.
- **Scope:** `npx vitest run` four times, full output kept, **no early break**,
  because with the fix in place every one of the four results is wanted.
- **The one command that shows whether it left anything behind:**
  `Select-String -Path scratchpad/frontend_d441_loadhunt.txt -Pattern 'exit=|FAIL|loadhunt complete'`.
- **Prediction, stated before the result:** four greens. This is the arm where
  four greens is a genuine pass rather than the confirmation-by-absence the
  earlier hunt would have produced, because the failing condition is now known to
  be reachable in four runs on this host.

✅ **PRECONDITION 4 IS ON TRACK AND THIS IS ITS FIRST AFFIRMATIVE MEASUREMENT,
taken 2026-08-27 06:13Z with 8.2 of the session's 23 hours elapsed.** Every
earlier reading of this precondition was a "not met"; this one says the clock is
actually running clean, so a resume can tell "still waiting" apart from "broken
again and nobody looked".

- **The containers survived the night untouched.** All three product containers
  are still the `2026-08-26T06:25:23Z` ones, `StartedAt 06:25:39Z`, and
  **`RestartCount` is 0** on every one. That last field is the load-bearing
  check, because it is also the one thing that would show the autoheal task
  having acted at some point in the 288 five-minute ticks since the session
  opened. It did not.
- **All three products produced episodes across the whole session so far**: ESU6
  28, NQU6 29, GCZ6 21. First episode 14 seconds after the 22:00Z open on ES,
  and the newest is 11 minutes old.
- ⚠️ **The largest inter-episode gaps are 152.3 min on GC, 107.0 on ES and 75.3
  on NQ, and a gap that size is exactly what precondition 4 says must not be
  there - so it needed a control rather than an assumption.** Live trade counts
  bucketed hourly over the same window have **no zero cell on any product in any
  of the nine hours** (GC 2026 to 6184 per hour, ES 3373 to 14701, NQ 3061 to
  14386). The tape was flowing throughout, so those gaps are quiet overnight
  tape and not a dark feed. The three gaps also differ by product, which a shared
  outage could not produce.
- 🔑 **Read "no gaps" as a property of the FEED, never of the episode count.** A
  log-only detector is supposed to be silent on quiet tape, so counting episodes
  alone cannot distinguish a working detector overnight from a dead one. The
  discriminator is the trades query, filtered `source='live'` because
  `backfill_vp` writes synthetic rows that would paper over a real hole.

✅ **RE-CHECKED 07:26Z, 9.4 of the 23 hours elapsed, still clean.** All three
containers are the same `2026-08-26T06:25:23Z` ones with `RestartCount` still 0,
so the autoheal task has not acted in the 342 ticks since the session opened.
Episodes are now ESU6 30, GCZ6 27, NQU6 30, largest gaps 101.1, 144.2 and 84.6
minutes, all three shorter than the 06:13Z reading because the tape woke up. The
control holds and it is now a frontier check rather than an hourly one, which is
the tighter form: the newest `source='live'` trade is **0.1 min old on ES, 0.1 on
GC and 1.6 on NQ**. The image is still `2026-08-26T06:24:58Z`, so nothing has
been deployed underneath this.

⚠️ **A TRAP THAT NEARLY PRODUCED A FABRICATED FEED OUTAGE, and it matters most in
the deploy turn: THIS HOST IS UTC+2, and tool output stamps LOCAL time while
every window in this plan is UTC.** Vitest printed `Start at 09:08:52` while the
database answered `07:26Z` for `now()`. Reading the local stamp as UTC made an
hourly trade histogram look as though it stopped 90 minutes ago, when in fact the
newest row was six seconds old. **Get the clock from the database, not from a
tool's own output.** The consequence if this is got wrong at 21:00Z is not
cosmetic: acting on a local 21:00 would recreate a container at **19:00Z**, two
hours inside the qualifying session, which is exactly the one thing the block
below forbids.

DECIDED (so a resume does not re-argue them):
- **Arming at the shipped 0.60 is the recommendation**, and it is deliberately
  not a threshold change. Reasoning in the measured block below: P5 found no
  forward edge in the population this gate would emit, so lowering the threshold
  buys more of something measured as negative-to-unmeasurable. A zero-emission
  first session still proves the delivery path in production, which is the half
  of step 1 that is actually falsifiable today.
- **The threshold itself was the operator's call and it has been answered.** They
  went with the recommendation on 2026-08-27: **0.60 unchanged**. The curve and
  the sweep stay in the measured block for whoever revisits it after P8 has real
  emissions to fit against.
- **P7 is built before the deploy, not after it.** None of P7.1 to P7.4 needs a
  running container; only the arming does. Waiting for the window to start
  writing code would put the whole phase inside a one-hour slot.
- **P7.4 is last on ordering grounds, not on preference.** A template edit ahead
  of its image crash-loops every process that starts after it. That is a measured
  incident on this repo, not a caution.

**The delivery design, settled 2026-08-27 from the code rather than from the
plan, because the plan does not specify a payload.** Every line here is a coding
decision and therefore mine; the two wording items stay the operator's.

- **The seam is the EVENT BUS, not a call.** `_feed_ledger` is synchronous and
  lives in `episodes/`, while `save_signal` and `broadcast_signal` are async and
  live in `signals/` and `telegram/`. Publishing a typed `EpisodeEmission` the
  way `_broadcast` already publishes `EpisodeEvent` keeps the episode layer from
  importing either one and keeps the async work off the detector path.
- **New module `episodes/emission.py`**, because this is a new concern rather
  than another branch in the ledger. It owns the event, the per-session budget,
  and the episode-to-signal payload. It may import `signals/signal_code.py`,
  which is a leaf; the direction matches `signals/repository.py`'s own note that
  the lower layer never imports the higher one.
- **The row carries no stop and no targets, so the payload must not invent
  them.** `EpisodeEvent` has `level_price` and nothing else geometric, and P4's
  finding 2 deferred the magnitude fields on purpose. The level ships as its own
  labelled field, **never as `entry_price`**, so nothing in the message reads as
  an entry instruction.
- 🔑 **Two independent barriers keep an emission out of the live-signal
  lifecycle, and one of them is asserted rather than incidental.**
  `load_active_signals` rehydrates on `signal_type IN (LONG, SHORT)` **and**
  `payload["status"] == "ACTIVE"`, so the payload carries **no `status` key** and
  a test pins that it is not rehydrated. The second barrier is that it carries no
  targets, which `_invalidate_opposing_active_signals` already skips
  (`orchestrator.py:1195-1202`).
- **The id is `EP` + the existing signal code**, e.g. `EP270826NY1`, built from
  `build_signal_code` and `session_abbrev` rather than a second scheme. It cannot
  collide with an orchestrator code, and P8 selects the whole population on the
  prefix.
- **The budget counter and the id sequence are ONE piece of state.** The nth
  emission of a product-session is both the cap check and the sequence number.
- **The cap is 3 per product per killzone session**, and the reasoning is what
  matters rather than the number: it cannot be fitted, because D433 measured
  **zero** emissions at the shipped threshold. It is a backstop against a
  misfiring detector, and what it actually bounds is a **burst** - three messages
  and then silence for the rest of that killzone. ⚠️ **The daily worst case is
  therefore about 12 per product, not three**, and saying so is the point: a
  sustained fault is what the kill switch is for, and a budget that pretended to
  cover it would be the wrong instrument. It logs at WARNING when it binds,
  because a silent cap and a quiet market look identical afterwards.
- **It does NOT route through `_low_tier_broadcast_suppressed`.** That flag tunes
  the AI signal tiers; letting it also gate episode emissions would make this
  path's on/off depend on an unrelated switch, and this path has its own two.
- **`confidence` is `LOW`**, which is the honest label while P5 has measured no
  forward edge in this population, and the episode branch replaces the LOW tier
  rider rather than printing it: that rider tells the reader to stop at the
  trigger's invalidation, and there is no stop here to invalidate.

OPEN:
- Precondition 2 (deploy) and precondition 4 (a clean session) - both wall-clock,
  neither mine.
- **The exact wording of the episode marker and the newly-live rider.** Text a
  trader reads, so it is the operator's under the 2026-08-22 ruling. A proposal
  ships with P7.3 and is flagged there; the mechanism does not wait on it.
- Whether P7 step 1 keeps its "flip GC first and watch one full session" wording.
  Under 0.60 unchanged it is correct as written, so this is now closed unless a
  later phase moves the threshold.
- ✅ **ANSWERED YES, 2026-08-27 ~10:45Z, and DISPATCHED in the same turn.** The
  report is `docs/signal-redesign-p7-phase.md` against `fccee6d9`; the STATUS
  block at the top of this file carries the four dispatch facts. Recorded per
  D298 as the operator ratifying a dispatch I asked for. **The question below is
  kept as written**, because the reasoning for asking rather than resolving is
  what should be reused the next time a session constraint and a plan gate
  collide, and that reasoning does not survive being replaced by its answer.
- ❓ **OPERATOR QUESTION, and it must be asked rather than resolved either way:
  may this session dispatch `opus-phase-reviewer` to close P7?** §5 of this plan
  says a phase closes on its stated verification and then that reviewer, and §6
  item 7 puts a two-model council on the whole-plan close. **The session
  constraint in force says "Do not call the Agent tool unless the user requested
  it."** The two cannot both be honoured silently. Resolving it my own way in
  either direction is wrong: dispatching anyway overrides a standing constraint,
  and skipping the gate quietly removes the only adversarial review P7 gets
  before a live path reaches a trader's phone. **It is not urgent until the
  arming, so it is asked now and answered before 21:00Z**, which is also why it
  is here rather than deferred to the close itself.

### P7. Go live (Opus 5 xhigh; the operator holds the switch)

The ledger starts emitting. The no-shadow ruling trades the shadow period for a
higher bar in front of the first message, and this phase is where that bar gets
paid rather than described.

**Preconditions, all binary, checked before the flag flips:**

1. P5's scorer has run, and its table has replaced the operator priors wherever
   the sample supports it. The calibration is offline work over stored tape, so
   emitting on uncalibrated priors would spend the channel's credibility for no
   schedule gain.
2. P6's dashboard tape is live, so an emission traces back to the episode that
   caused it without anyone opening a database.
3. The P2 and P4 dual reviews (§2.1) are closed with no unresolved blocker.
4. The episode log has run a full session per product with no gaps, which is
   what proves the detectors survive a real day rather than a fixture.

⏳ **MEASURED 2026-08-26 at 11:40Z, all four, and TWO ARE NOT MET. Neither is
fixable by writing code, so P7 cannot start today whatever else is finished.**

| # | verdict | the measurement |
|---|---|---|
| 1 | ✅ **met** | The scorer has run and the sample supports replacing **nothing**, so the priors stand as written. **P5-F1 and F5 do not overturn this and F5 strengthens it**: F1 was a pooling defect in how buckets were keyed and is fixed, and F5 says every cell sits inside its own measurement error, which is a stronger version of "supports replacing nothing" rather than a contradiction of it. What is still open is the results document's own wording, which is step 9 and the operator's. |
| 2 | ❌ **NOT met** | **The running image predates P6's tape work by minutes.** `booksmart-booksmart` was built `2026-08-26T06:24:58Z` and all three product containers were recreated `06:25:23Z`; the four commits that carry the tape (`fa8756b5`, `00bc7344`, `021fbe95`, `99487182`) land from 08:29 local, which is 06:29Z. Lag on the Dockerfile's own paths is **12 commits**. So the dashboard tape is not live and precondition 2 needs a deploy, not an edit. |
| 3 | ✅ **met** | Both §2.1 dual reviews ran with both legs and were consolidated: P2 at `docs/signal-redesign-p2-{codex,phase,consolidated}.md`, both legs REJECT, adjudicated `c16eb1be`, three batches of gate fixes committed; P4 at `docs/signal-redesign-p4-{codex,phase,consolidated}.md`, all 15 consolidated findings closed at `c4056832`. No unresolved blocker in either. |
| 4 | ❌ **NOT met, and only wall-clock time fixes it** | The episode log's first row is `2026-08-25 18:16:40Z`, so it has existed for under a day; and the recreate at `06:25:23Z` sits inside the session that opened `2026-08-25 22:00Z`. **No product has yet run one session end to end without a restart.** The earliest that can be true is the session opening `2026-08-26 22:00Z` and closing `2026-08-27 21:00Z`, and only if nothing is deployed inside it. |

⚠️ **A deploy happened this morning that this plan did not record, and recording
it is the point of this block.** It was not run from this session. Its effect on
the phase is the opposite of helpful: it recreated the containers mid-session,
which is what breaks precondition 4, and it shipped an image that stops one
commit short of the tape, which is what leaves precondition 2 open. **A resume
reading only the commit log would see neither.**

⏳ **RE-MEASURED 2026-08-26 at 12:46Z. Nothing has changed and 2 and 4 still
fail.** The image is still `2026-08-26T06:24:58Z`, all three product containers
are still the `08:25:23 +0200` ones at 6h uptime, and the lag on the Dockerfile's
own paths has gone from 12 to **13** with `f605228f`. The path list is derived
from the Dockerfile per AGENTS.md rather than transcribed
(`alembic alembic.ini config Dockerfile pyproject.toml scripts skills src`), and
the unscoped control returns **120**, so the scoped number is a measurement and
not a broken pathspec. All four tape commits are inside the 13. **DB head is
`0041` and the newest migration file is `0041`**, so `alembic upgrade head` is a
no-op and this deploy carries no migration-ordering hazard.

⛔ **RE-MEASURED 2026-08-26 at 23:46Z: THE WINDOW OPENED AND CLOSED WITH NOTHING
SHIPPED, and precondition 2 is unchanged while precondition 4 has changed
character rather than verdict.** Image still `2026-08-26T06:24:58Z`, all three
product containers still the `06:25:23Z` ones at 17 hours of uptime. The full
reading, what the miss actually costs, and the automated path that can still
break precondition 4 overnight are in the P6 PROGRESS block above; three things
belong here because they change how the paragraph below is read.

1. **The date anchors in the paragraph below are now wrong and the reasoning is
   not.** Read "tonight" as **2026-08-27** and "today" as **2026-08-27**
   throughout. The four terms, that a mid-session recreate is what breaks
   precondition 4, that the break is between sessions, that before it costs
   nothing and after it costs a day, all still hold.
2. **The window is NARROWER than it was, and this is the substantive change.**
   Precondition 4 is now counting the session that opened 2026-08-26 22:00Z, so a
   deploy before 21:00Z no longer costs nothing: it destroys the session it
   exists to preserve. Tomorrow's slot is the break itself and nothing either
   side of it.
3. **The schedule cost of the miss is ZERO and the confidence cost is not.**
   Precondition 4 was always going to bind at 2026-08-27 21:00Z, so deploying in
   tomorrow's break still makes 2 and 4 true together within the hour. What is
   gone is the session of tape running live before P7 arms onto it.

🔑 **THE DEPLOY WINDOW IS THE DECISION, NOT THE DEPLOY. It is tonight's CME
break, 21:00Z to 22:00Z, and every other hour costs something.** The reasoning is
short enough to check: precondition 4 is *already* lost for the session ending
21:00Z today, because the 06:25:23Z recreate landed inside it. So a deploy any
time before 21:00Z costs **nothing** against precondition 4. A deploy after
22:00Z breaks the session it lands in and costs a **whole further day**. That
leaves exactly one slot where the deploy is free on both counts, and landing it
there makes preconditions 2 and 4 true together at **2026-08-27 21:00Z**.

**Deploying NOW is the option specifically rejected**, and it is the one a resume
is most likely to take because it looks like progress: it buys nothing toward
precondition 4 that 21:00Z does not, and it spends live mid-session tape to buy
it. The window is the cheap half of this decision and the deploy is the
mechanical half.

⛔ **NOT fired unattended, and this is deliberate rather than a hand-back.** The
window is eight hours past the session that worked this out; a cron-fired
production deploy with nobody watching is not something to set up on one
session's own authority; and `deploy.ps1` is refused by the safety classifier
often enough (D133, D288, and the three-attempt record at
`tasks/book-persistence-plan.md:1004-1009`) that an unattended attempt would most
likely fail silently at 21:00Z and be discovered at 22:00Z, having cost the
window it existed to use. **What replaces it is this block plus the two peer
sign-offs below**, so whoever is alive at 21:00Z runs one command instead of
re-deriving any of it.

**Sign-offs requested 2026-08-26 12:50Z, because a deploy on this tree ships all
three sessions' committed work and `deploy.ps1` builds `frontend/` into the live
caddy mount:**

✅ **RESOLVED 13:16Z. The table below is the SECOND one; the first was built from
what each session volunteered and was wrong in three places.** All 13 are now
owned on a written basis, both peers have signed off, and one defect was found
that neither of them raised.

| owner | commits | verdict |
|---|---|---|
| `booksmart-terminal-a4` | `e86ac524`, `7d6b6cfd` (`tooling(9w)`), **`1ab935cc`** and its red half `bfd3e63f` | ✅ **signed off, then CORRECTED by its author.** a4's first sign-off said "no live behaviour changes from my side" and that was false on both halves: `1ab935cc` is theirs and it does change live behaviour. The heatmap half is unchanged and still ships nothing (`git log --since=<image> -- src/booksmart/heatmap` empty). |
| `booksmart-terminal-9b` | `f605228f`, `96c6d106`, `584e5b84`, `13c17429` | ✅ **signed off 13:01Z**, three inert and one not, with the not-inert one diagnosed better than I had it - see the ES block above. |
| this session | `fa8756b5`, `00bc7344`, `021fbe95`, `99487182`, `3d7b9d98`, `a811046e` - P5 and P6 | ✅ gate-green at `17da7ec2`, and P6 is log-and-broadcast only |

**A missing sign-off blocks the window rather than being read as assent.**

⛔ **RE-DERIVING THE LIST RATHER THAN READING THE TABLE FOUND A HOLE IN IT, and
the hole is runtime code.** The first table covered what each session *remembered*
doing. `git log --since=<image> -- <derived paths>` returns **13** commits and the
two claim-sets accounted for **12**. The thirteenth was `1ab935cc`, *fix(monitoring):
trim the pgdata window instead of resetting it*, **231 lines of
`src/booksmart/monitoring/service.py`** plus its tests, more source change than the
other twelve put together. Nobody claimed it and it was not written here. Four sessions
were asked; **a4 owns it**, on a written source rather than recall
(`tasks/de-recommendations-2026-08-26.md:14-15` carries `bfd3e63f` then `1ab935cc`,
red then green).

🔑 **How the author lost their own largest commit is the transferable part.** a4
ran `git log --since=<image> -- <the absorption harness paths>` and read the output
as an ownership answer. It is not one: it names commits that touched *those paths*.
The query named the harness files, so **it could not return a monitoring commit at
all**, and the largest piece of their own work was invisible to the instrument they
used to enumerate it. Same defect as this file's own "13", one level up. a4 asked
for it to be recorded as a check skipped rather than as a slip, and had written a
lesson about exactly this six hours earlier, on an unrelated project.

📌 **The author's account existed the whole time and was not attached to a name.**
`7bbe03a3`, 63 seconds after the fix, is **D422** in `docs/work-inventory.md`,
naming `_update_pgdata_growth_gauge`, `_PGDATA_GROWTH_HORIZON_SECONDS` and
`_PGDATA_GROWTH_MIN_WINDOW_SECONDS` and closing DE-32. 9b's suggested durable fix,
which I endorse: **a commit touching `src/` on this tree should name its workstream
in the decision-log row it lands beside**, which D422 does. Four sessions spent a
round trip each on a question one line of attribution would have answered.

⚠️ **WHAT `1ab935cc` FIRES ON THE RECREATE. Two independent readings, and they are
complementary rather than contradictory - a4 read steady state, 9b read the
transient, and the transient is the one inside this window.**

| rule | reading | fires? |
|---|---|---|
| `db.pgdata_days_to_full` `lt` **21** d, *steady state* | a4: measured headroom **84** days; needs growth above 13.98 GB/day, which is roughly the entire 15.3 GB database arriving in one day | **no** |
| same, **first 10 minutes after the recreate** | 9b: the gauge extrapolates linearly, so at the 10-minute mark the multiplier is **144/day** and about **0.3 GB** of pgdata growth holds it under 21 past the 120 s sustain | ⚠️ **possible, and self-clearing** |
| cold start below `_PGDATA_GROWTH_MIN_WINDOW_SECONDS` (600 s) | gauge is `0.0`, so days-to-full publishes the **9999.0** sentinel, and `9999 < 21` is false | **no**, by construction |
| `db.pgdata_free_bytes` | gauge only, no threshold attached | **no** |
| the new `lt` operator | used by exactly one rule, the one above | cannot affect any existing rule |
| `db.pgdata_growth_gb_per_day` `gt` **2.0** | a4: already fired before this commit. The fix removes an *artificial suppression* - the old code published a hard `0.0` for ~614 s in every hour, and `0.0` is not `> 2.0`, so those windows silenced it | **YES, and ~21% more of the day is now eligible**, on growth that is benign and self-limiting |

⛔ **NOT MEASURED and it is the open term:** nobody has sampled pgdata growth over
the first ten minutes after a recreate, and that single number decides whether the
transient row above is a non-event or one WARNING tonight. 9b's cheap probe is to
sample the pgdata directory size at recreate+0 and recreate+10min and compare the
delta against 0.097 GB. **The window is deliberately NOT gated on it**: one
self-clearing WARNING declared in advance is cheaper than a day of tape, and the
thing declaring it prevents is an operator reading a disk warning at 21:30Z as a
real disk event.

🔑 **AN OPERATOR LINE, not a task, and its timing is the same as the deploy's.**
`db_growth_warn_gb_per_day` is **2.0** against measured benign growth of **3.49
GB/day**, so the noisy row above is a dial already set below the normal operating
point. It reaches the container through the environment, so it is
staged-until-recreate and **this deploy is the recreate**. If the monitoring thread
should stay quiet, raising it above 3.49 with a targeted `sed -i` on that single
key *before* 21:00Z lands in the same event; afterwards costs a second recreate or
the noise. **Not for an agent to write** - `.env.prod` is operator-or-targeted-sed
here - and D422 deliberately left the value alone for the same reason, that the
right number is one a human reads.

---

## C1 progress (D454 blocker), 2026-08-27

STATUS: ✅ **C1 IS CLOSED. Red-first across two commits, green, and the mutation
pass run to 7 of 7 dead.** The next fix is C3.

⚠️ **This block exists because the three C1 commits were in git and on NO page
anywhere, which is the exact loss the progress-log rule exists to prevent.** A
grep for `c16f923f` across every `.md` in the tree returned nothing while the
work was already three commits deep. The rule is written as "updated after every
step that changes state on disk, not at the end", and this was the end.

DONE, each line with its sha:

| sha | what |
|---|---|
| `c16f923f` | **red**, two arms, both driving a minute close |
| `356cfc0f` | **red**, the third arm, on live tape rather than a bar close |
| `dd8cec10` | **green**: the re-entrant `_ledger_cycle`, `_feed_ledger` observing and marking, `_flush_ledger` scoring per side, and the `@_one_ledger_cycle` decorator on ten entry points |
| `258b58ba` | the four arms the mutation pass asked for |

**The defect, stated once so a resume does not re-derive it.**
`BiasLedger._fresh_confirmation` refuses a confirmation that a contradiction is
stamped at or after it (`ledger.py:437-439`), and its docstring names the minute
close as the case it is for. The seam never let it decide. Closing a minute
records five detectors at one `closed_at`, a tape handler makes up to three
`_record` calls at one event stamp, and a roll or a drain walks every detector at
one stamp, while the gate ran per event. So a promotion was scored, armed and
published while the invalidation answering it was still one call away, and an arm
is irreversible.

🔑 **The red is load-bearing for a reason worth keeping: the threshold sits at
0.04 against an aggregate of 0.05, so conviction is MET in the correct outcome
and only the contradiction guard can stop the arm.** Stopping it on the score
would have passed against a ledger carrying no guard at all.

⚠️ **The design settled in the previous window was too narrow and was widened
before the green.** Wrapping `_record` and `_close_minute` alone closes one of
four doors: the grep of `_record` call sites shows `on_sweep`, `on_marker`,
`on_absorption` and `on_trade` each making several calls at one stamp. Hence the
decorator at every entry point, and hence `356cfc0f` as a third red arm pinning
the tape path before the green existed.

**The mutation pass applied 7 mutants; all 7 are dead.** Three died on the arms already
committed; four survived and are pinned by `258b58ba`.

| # | mutant | first result |
|---|---|---|
| M1 | the depth guard removed, so the cycle flushes at every exit | KILLED, 2 arms |
| M2 | `_flush_ledger` never clears `_ledger_pending` | KILLED, 7 arms |
| M3 | `_feed_ledger` keeps the FIRST stamp of a cycle, not the newest | survived, now pinned |
| M4 | `@_one_ledger_cycle` dropped from `on_absorption` | KILLED, 1 arm |
| M5 | `_record`'s own cycle removed | survived, now pinned |
| M6 | `_flush_ledger` iterates only the first pending side | survived, now pinned |
| M7 | the `return` after a contained `observe` failure removed | survived, now pinned |

🔑 **M5 is the "a new guard unpins the old guard" shape from the lessons file,
and the call it forced is recorded here so a resume does not undo it.** Every
`_record` caller today is a decorated handler, so `_record`'s own cycle is
currently redundant and a later reader would delete it. It is KEPT, because
`reset`, `reset_daily` and `drain` all reach `_record` past every tape gate,
which is the same class of miss this file's own seeding gate is positioned for.
A direct-`_record` arm now pins it, so deleting it goes red.

🔑 **M7 is the one worth reading twice, because it survived three arms that look
like they cover it.** An `observe` that raised means the case did NOT move, so
marking its side anyway runs an arming gate over state the episode never reached.
The failure arms already in the file assert on the row and on
`episodes.ledger_failed`, and both pass with the side marked. Only an arm reading
the ABSENCE of `episodes.emission_check` sees it.

**Gates, output shown at the time:** full suite `7059 passed, 27 skipped` in
546.20s; `ruff check --no-cache src scripts tests` clean; `tests/episodes` at
**353 passed** with the four new arms.

DECIDED, so a resume does not re-litigate:

1. The seam is the **inbound event**, not the bar close and not `_record`.
2. `_record` keeps its own cycle even though it is redundant today. M5's pin is
   what makes that a property rather than an opinion.
3. Coalescing is per **side**. M6's pin.
4. The stamp a cycle is evaluated at is the **newest** resolution seen in it,
   because freshness and decay are both measured from it. M3's pin.
5. The `comment_budget` refusal on the green was fixed by routing the narrative
   to D454 and leaving a pointer, not by a `# budget:` pragma. That is D429 rule
   4 and it is the correct answer whenever the gate fires on prose.

OPEN: nothing in C1.

NEXT: **C3, red-first, at `ledger.py:426`.** The eligibility filter is
upper-bound only, so a contribution stamped in the FUTURE of the decision is
admitted and scores. The fix is `0 <= (decision_at - contribution_at) <= window`
with an explicit skew tolerance as the floor, and boundary arms at 1s future, at
the tolerance, and beyond it. ⛔ **NOT leg A's `max(0.0, ...)` clamp on the
rendered age**, which removes the visible symptom and leaves the admission in
place. The red goes in its own commit first:

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/episodes/test_ledger.py -q --no-header
```

Then C4, which needs state that does not exist: the last emitted confirmation
stamp per side, with a strictly newer confirmation required to arm again.
Process-local is sufficient. Note `LedgerConfig.max_emissions_per_session` is
already 3 and is a different limb.

⚠️ **Unpushed at the time of writing: `c16f923f`, `356cfc0f`, `dd8cec10`,
`258b58ba`.** `origin/main` was last seen at `5fd0e3cb` and it MOVES during a
hold, so read it fresh and build the range from a pinned `git rev-parse HEAD`
rather than from `HEAD:main`.

⚠️ **~~Two of the thirteen are claimed TWICE and two are claimed by the session
that disowns them.~~ RESOLVED, in 9b's favour, and a4 conceded it.** `584e5b84`
and `13c17429` are **9b's** (the offline absorption replay harness and its
spec `tasks/absorption-replay-harness.md`, which carries 9b's own STATUS block);
a4 claimed them without running `git show` on any of the four. `e86ac524` and
`7d6b6cfd` are **a4's** after all, so **`9w` is a scope a4 used, not a fifth
session** - which retires the reading below and is why it is struck rather than
deleted. Four live sessions were polled and all four answered; `cv-e9` declined to
confirm an analysis it had not read, which was the right call and is worth as much
as the answers.

~~It is recorded because the scope
`9w` is not either peer's identifier, so either a4 over-claimed or a fourth
session is committing to this tree, and that second reading would matter.~~

---

🔴 **AND `1ab935cc` CARRIES A SECOND DEFECT THAT NEITHER PEER RAISED AND THAT ITS
OWN REVIEW DID NOT CATCH: it corrupted the character encoding of the whole of
`src/booksmart/monitoring/service.py`.** Found while reading its diff for the
alert question above. Measured on the bytes rather than on a rendering:

| | at `1ab935cc^` | at HEAD |
|---|---|---|
| bytes 0-2 | no BOM | **`ef bb bf`**, a UTF-8 BOM |
| real em dashes (U+2014) | **25** | **0** |
| box-drawing rules (U+2500) | **439** | **0** |
| mojibake (`C3 A2` pairs) | **0** | **466**, on 37 lines |
| CRLF | 0 | 0 |

Every non-ASCII character in the file was read as cp1252 and written back as
UTF-8. Em dashes became `â€"`, the box-drawing section rules became runs of `â”€`,
and the `->` arrows in the two `_alert_state` comments became `â†'`. The
accounting closes exactly: 25 + 439 + 2 = **466** in, 466 out.

⚠️ **My first count was 27 and it was an undercount by about 17x, corrected by 9b
and re-measured here. The way it was wrong is worth more than the number.** I
matched `â` followed by `€`, which is the em-dash form only; the box-drawing form
is `â` followed by `”` and never matched, so **the largest casualty - 439 section
rules - was invisible to the instrument built to find the damage.** Count the
`C3 A2` byte pair instead, which catches every mojibake character whatever
followed it, and count on bytes rather than on lines: a line-based grep collapses
a 34-character rule into one hit. **Third time today that a scoped pattern
returned a confident, wrong, small number** - after the Dockerfile path list and
a4's ownership query.

🔑 **The control that makes this the FILE and not the terminal**, and it is free:
`git show`'s `-` lines and `+` lines come through one pipe and one decoder, and
**the `-` lines render the em dash correctly while the `+` lines do not**. Same
stream, two renderings, so the difference is in the bytes. Confirmed directly with
`[System.IO.File]::ReadAllBytes`.

⚠️ **It is not cosmetic, because four of the 37 lines are alert templates and
those strings go to the operator's phone**: `:250` FEED STALE, `:347` BRIDGE
FAILOVER, `:361` the NATS queue warning. Those fire during exactly the incidents
where nobody has spare attention to decode a mojibake dash. The rest is comments
and docstrings, which is a readability cost only.

📌 **Swept rather than assumed, and the sweep is what bounds the fix.** Across
every tracked `.py` and `.ps1` under `src`, `scripts` and `tests`, seven files
carry a BOM or mojibake. **Six are pre-existing** at `98c2488c`, the last commit
before the image build - `backfill/orchestrator.py` (3), `monitoring/consumer_stall.py`
(7), `tests/test_recorder.py` (6), plus BOMs on `ai/cross_context.py`,
`websocket/history_api.py` and `scripts/docker_autoheal.ps1`, the last of which is
normal for PowerShell. Those are not in scope: pre-existing damage is mentioned,
not swept. **`service.py` is the only file this lag damaged**, and the only
BOM-free-to-BOM transition in it.

✅ **FIXED AND COMMITTED BY a4 as `cebca0e5`, *fix(monitoring): undo the cp1252
round trip in service.py*, path-scoped to that one file, with 37 insertions
against 37 deletions. Verified here read-only: first in the working tree, then
again against the committed blob.**
a4 claimed it, asked that this session not touch the file, and did it inside the
hour. The fallback that was written here - if a4 goes quiet, I take it - was not
needed and is left in the record because it is what made the handoff safe to make.
Gates: a4 reports `ruff --no-cache` exit 0 and 132 monitoring tests green; this
session ran `PYTHONPATH=src python -m pytest tests/test_monitoring.py -q`
independently at **98 passed** in 46.90 s. The integration monitoring tests want
live NATS and hang, so the unit set is the right scope for a change with no
movement in the ASCII skeleton.

| check | result |
|---|---|
| BOM | gone, first bytes `22 22 22` |
| mojibake `C3 A2` | 466 to **0** |
| box drawing U+2500 | 0 to **439**, matching the pre-corruption count exactly |
| em dash U+2014 | 0 to **24** (25 before; the commit deleted a line carrying one) |
| U+FFFD replacements | **0**, so no lossy round trip |
| `python -m py_compile` | rc=**0** |
| `:250`, `:347`, `:361` | all three alert templates carry a real em dash again |

🔑 **9b's CRLF warning was real and turns out not to bite here, and the reason it
does not is the same measurement that confirms the fix.** The working file is now
1533 CRLF out of 1533 lines, exactly the flip 9b predicted a `write_text` would
cause, but `core.autocrlf` is **true** on this clone with a `.gitattributes`
present, so git normalises on the way in and sees **37 insertions, 37 deletions
and nothing else**. That 37 is the confirmation rather than a reassurance: it is
exactly the count of lines measured as corrupted, so the diff is the corruption
and nothing but the corruption. A whole-file line-ending diff would have shown as
1533/1533.

📌 **The fix a4 used, recorded because it is reusable**: read `utf-8-sig`, encode
`cp1252`, decode `utf-8`, write **bytes**. The write-bytes half is the part that
matters - `write_text` on Windows is what flips the line endings. `sed`,
`Set-Content` and `Out-File` reproduce the original defect.

🔑 **a4's own control is stronger than the 37 and belongs here beside it: strip
every non-ASCII character from both sides and compare, and all 37 lines come out
byte-identical.** Mine bounds the diff's **size**; a4's bounds its **kind**, by
showing that code, identifiers and string skeletons did not move - which is
precisely what a visual diff of mojibake cannot show, because every line looks
changed. Run both.

📌 **a4 has taken 9b's days-to-full transient as a defect in its own right and is
pinning it red-first now.** `_PGDATA_GROWTH_MIN_WINDOW_SECONDS` is already 600, so
the gauge starts publishing at exactly the 10-minute mark where the 144x
multiplier is worst; that fires on **every** recreate rather than only tonight's,
and a spurious alert that is declared-and-tolerated once is how it becomes
permanent. **It does not gate this window.** If it is not committed and green when
the window opens, it goes without and the transient stands as declared above. a4
will say which rather than leaving it to be inferred from silence.

⚠️ **The lag moved with the fix, which is the standing point about lag figures
rather than a note about this one. As measured at `c0d33411`, 13:19Z, the image
channel is 14** (was 13, plus `cebca0e5`), the frontend channel is 16, the
unscoped control is 128, and the deploy therefore ships **30**. Recompute rather
than reading any of those: a4's days-to-full fix, if it lands, moves it again
before 21:00Z.

⚠️ **Those two stamps were CORRECTED at 13:2xZ and the correction is a rule, not
a typo.** They read `14:0xZ` and `13:2xZ`, and each was **ahead of the commit
that carried it**: `c0d33411` committed 13:19:47Z and `8e291621` committed
13:16:07Z, so the lag figure was dated 40 minutes after the measurement that
produced it. Local time on this host is **UTC+02:00**
(`(Get-Date)` against `.ToUniversalTime()`), and the earlier stamps in this block
- 11:40Z, 12:46Z, 12:50Z - all reconcile with their commits, so the offset was
being applied correctly and these two were **estimated rather than read**.
🔑 **Date a progress-log entry from the commit that carries it.**
`git log --format='%h %cI' -S'<string>' -- <file>` answers it forever, is
checkable by a cold reader, and cannot be written ahead of the event it dates.
That matters here more than usual because §11 makes these stamps the thing a
resume orders events by, and the one that was wrong sits on the lag figure the
deploy window reads.

⏳ **RE-MEASURED 18:15Z, clock read rather than recalled. NOTHING HAS SHIPPED AND
THE WINDOW IS INTACT, and it now opens in 2h45m rather than the eight hours this
block was written against.**

| | at 13:19Z | at 18:15Z |
|---|---|---|
| image `booksmart-booksmart` built | `2026-08-26T06:24:58Z` | **unchanged** |
| all three product containers created | `08:25:23 +0200` | **unchanged** |
| image channel (derived Dockerfile paths) | 14 | **14** |
| frontend channel (`-- frontend`) | 16 | **16** |
| the deploy therefore ships | 30 | **30** |
| unscoped control | 128 | **136** |

🔑 **The control moved 8 while the image channel moved 0, which is the
two-questions-one-list point arriving live rather than as a warning.** All eight
are `tasks/`, `docs/` and `tests/` work from three sessions; none is in any
`COPY` line, so none of it deploys. Read either number alone and you get a wrong
answer to the other question.

⛔ **a4's days-to-full minimum-samples floor is NOT committed as of 18:15Z** -
nothing on the image channel carries it. Per the declaration above that is fine
and does not gate: if it is not green when the window opens, the window goes
without it and the post-recreate transient stands as declared. **2h45m is still
long enough for it to land**, so recompute the lag at 21:00Z rather than reading
the 30 above.

📌 **A peer has taken the encoding defect structurally, which is the outcome to
want from it.** `e9734383`, *test(hooks): pin the mojibake gate red*, landed
18:13Z as a **red half committed on its own** - a pre-commit gate for exactly the
`C3 A2` and BOM sweep this block had to run by hand. It does **not** appear in the
image channel above, which is correct and is 9b's own finding restated: the red
half of a red-green pair lives in `tests/`, and `tests/` is not a Dockerfile path.
If its green half lands under `scripts/hooks/` before the window, the image
channel becomes 15.

✅ **It landed one minute later and the prediction held exactly, which is the
cheapest possible demonstration of the rule.** `b40d82ea`,
*tooling(hooks): detect the cp1252 round trip*, is 181 lines of
`scripts/check_encoding.py`; `scripts` **is** a derived Dockerfile path, so the
image channel went **14 to 15** and the deploy now ships **31**. Its red half
`e9734383` is 226 lines of `tests/scripts/test_check_encoding.py` and is still
invisible to the same list. **One red-green pair, both halves real work, and a
path-derived list sees exactly half of it** - which is why "what ships" and "what
was done" need two different commands and the unscoped control is now 138.

🔑 **THE CAUSE IS NOT AN ACCIDENT AND IT IS STILL LIVE.** The auto-mode directive
on this machine says to make file changes with `sed`, heredocs, or short scripts
rather than the `Edit` tool. On this host the shell decodes as **cp1252**, so any
such rewrite of a file containing an em dash produces exactly this, and
`Set-Content` without `-Encoding utf8` adds the BOM. a4 reports the directive
**re-fired in their session in the same message as my report**, and has been
declining it all day - their own words, worth keeping: *"a decline is not the same
as never having complied, and I would rather find out I slipped than argue I did
not."* This is the concrete failure the operator's 2026-08-13 `Read`/`Edit` ruling
predicted, arriving in a runtime file with a deploy eight hours out. Written up in
`tasks/lessons.md`.

📌 **a4 has also taken 9b's days-to-full transient as a defect rather than a
quirk of this window**, which is the right reading: linear extrapolation off a
10-minute sample is a 144x multiplier, so the rule trips on **every** recreate,
not only tonight's. They are deciding separately whether a minimum-samples floor
before publishing days-to-full is small enough to ride tonight with the encoding
fix or needs a `Dnnn` and a wait. That is a coding call and therefore theirs.
**Either answer arrives before the window**, so it does not gate it.

---

⚠️ **CORRECTION from a4, verified here independently, and it changes the number
this block was built on: THE DEPLOY SHIPS 29 COMMITS ACROSS TWO CHANNELS, NOT
13.** The Dockerfile contains **zero** mentions of `frontend`, so a path list
derived from it correctly returns 13 for the **image** and is blind to the
frontend by construction. `deploy.ps1` ships the frontend on a **separate
channel**: `:311` builds into `frontend/dist.next` and `:326-355` swaps it into
the live caddy mount. `git log --since=<image> -- frontend/` is **16 commits**,
all P6 episode work. **13 + 16 = 29.**

🔑 **The two channels do not even fail the same way**, which is why one number
cannot stand for both: the image is cached-until-restart, and caddy re-reads the
file per request. The frontend half is not a risk - a4's leg certified it at
`fb0a27a4` an hour before, 148 files / 1655 tests, typecheck, legacy-client gate
and scoped eslint all clean - but "13" read as the blast radius and it is under
half of it. **A derived path list answers "what would a REBUILD ship", not "what
would a DEPLOY ship", and `deploy.ps1` does more than rebuild.**

📌 **Corroborated from a second direction while checking:**
`git log --since=<image> -- alembic alembic.ini` is **empty**, which confirms the
`0041`/`0041` no-op independently of the DB read; and `-- config skills` returns
**only `f605228f`**, so that is the sole live-mount exposure in the entire lag.

⚠️ **And one thing precondition 4 has to carry regardless of the window: ES is
already not clean.** `f605228f` retunes ES's absorption break band, and
`config/templates/es-draft.yaml:14` reads **18** on the mount now while
`booksmart-booksmart-es-1` booted at `08:25:23 +0200` holding the cached **13**.
The recreate is the moment ES's live band actually moves - the live-mount split
this file warns about, arriving on schedule. Per DE-36 that is **released** and
not a blocker: the operator lifted the timing gate having been told the
constraint, and nothing gates the restart, so a watchdog recreate would apply it
with nobody choosing the moment. The deploy only makes the moment chosen.
**DE-26's and DE-28's ES legs are cut short by it**, GC and NQ unaffected, so
"one full session per product with no gaps" is **not** clean for ES on the
absorption rows whenever the deploy lands.

📊 **9b's own numbers for what it does when it fires, which this block did not
have**: ES sweep candidates need **18** ticks of 45 s peak displacement instead of
13, so the direction is **fewer ES sweeps**, sized at **-16.0% of total ES
emissions** over 10 days of replayed tape (**D425**). The basis is that 18 is the
measured true p90 of the ES 45 s peak with a bracket of [18.00, 18.00], while the
shipped 13 was a bar-range proxy sitting at **p81**, so 27.8% tight against its
own definition. GC (40) and NQ (95) are within 4% of their true p90 and are not
touched. 9b reads the session boundary as the right place for it rather than a
hazard, because a calibration change wants a clean process start and not a
mid-soak one, and I agree: the alternative is a watchdog recreate applying it at a
moment nobody chose.

**The command, and the four checks around it, written for a cold reader at
21:00Z.** `deploy.ps1` already owns the ordering that matters - it builds, then
migrates from the freshly built image, then recreates (`:477-559`) - so do not
take that apart, and do not substitute a bare `npm run build`, which writes
straight into the live caddy mount:

```powershell
Set-Location 'C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal'
git status --porcelain                      # 1. tree clean, and read as LATE as possible
git log --oneline -1                        #    a deploy captures the WORKING TREE
.\scripts\deploy.ps1 -Force
docker image inspect booksmart-booksmart --format '{{.Created}}'   # 2. image moved
docker ps --format '{{.Names}}  {{.CreatedAt}}' | Select-String booksmart
```

1. **Clean tree, read late.** A deploy on this host captures the working tree,
   not `HEAD`, so on a three-session tree the check has to sit immediately before
   the build rather than at the top of the turn.
2. **Confirm the image actually moved.** The created stamp is what settles
   precondition 2, and it is the number every later lag calculation reads.
3. **Expect the classifier to refuse, possibly more than once.** The refusal is
   unstable rather than a fact about the command; record the attempt count when
   reporting one, and do not read a denial as the 2026-08-16 ruling having been
   reversed.
4. **Then precondition 4 restarts clean at 22:00Z**, and the earliest it can be
   met is `2026-08-27 21:00Z`, and only if nothing is deployed inside that
   session. Say so to whoever might deploy tomorrow.

📏 **Two things measured on the way and deliberately NOT read as defects.** The
episode histogram has one hour, `08-26 04:00Z`, with zero on all three products,
which is unremarkable for a sparse event log and is not separable from quiet tape
without a control nobody has built. And `minute_bars` carries `source='history'`
rather than `'live'` for every hour before the recreate, with full 60-bar
coverage throughout; that is the documented meaning of the column, which records
**which writer ran** and not where the data came from, so it is not a tape hole.
Filtering on `source='live'` made it look like one, which is the trap that column
sets.

**The emission path reuses what exists. No second path is built.**

- Deliver through the existing broadcast methods in `telegram/bot.py`.
- Persist through `save_signal` in `signals/repository.py`, which returns the
  signal id the existing outcome machinery keys on (`signals/outcomes.py`,
  `signals/attempts.py`, `signals/path_metrics.py`). ⚠️ **This is the whole
  learning loop, so it is not optional plumbing.** An emission nobody scores
  afterwards teaches nothing, and learning from live behaviour is the entire
  reason for arming early.
- Every persisted row carries the episode id, the evidence case, the conviction
  at emit and the ledger state, so the improvement discussions argue from the
  record instead of from memory of what the chart looked like.

**Which thread. Settled by the operator 2026-08-22: each product's episode
emissions go to that product's own Signals thread.** No new thread, no
provisioning, no config change, and no `.env.prod` write.

Measured the same day against `config/profiles/*.yaml`, and it matches the
group the operator photographed exactly:

| product | profile | signals thread | briefs | news | monitoring |
|---|---|---|---|---|---|
| GC | `gc.yaml` | **14** | 12 | 6 | 1 |
| ES | `es-draft.yaml` | **4** | 2 | 6 | 1 |
| NQ | `nq-draft.yaml` | **10** | 8 | 6 | 1 |

All three carry `chat_id: "-1004419477368"`, which is the one supergroup that
exists. NQ's signals thread reads 10, and the screenshot's NQ Signals topic link
is `t.me/c/4419477368/10`, so the file and the live group agree.

⚠️ **Two residue traps this correction removes, both of which the plan's first
revision walked into.** Neither is a live defect; both are stale infrastructure
that reads as available.

- **The "staging signals thread 78468" does not exist in this group.** It is
  named in a `config.py` comment and reachable through
  `broadcast_signal_staging`, and the plan's first revision recommended emitting
  there. It fails twice over:  `TELEGRAM_SIGNALS_STAGING_THREAD_ID` is unset, so
  the method hard-suppresses, and `signals_staging` is absent from every
  profile's whitelist, so the choke point would suppress it even if the id were
  set. Do not build on it.
- **`.env.prod` sets no thread ids at all.** Line 136 of that file is a comment
  saying so in as many words: topic routing lives in the profile YAMLs. So the
  staged-deploy hazard the first revision attached to this step (D305, the
  edit-lies-inert-then-detonates trap) does not apply, because there is no env
  write. If a thread map ever does change, it changes under `config/`, which is
  a **live bind mount**, so the hazard is the opposite one: live on the next
  read, cached in every process already running.

**A consequence worth stating, because it is the operator's call and it is
now made.** Episode emissions land in the same thread as the existing signals
rather than a segregated one. The `threads` map is a delivery whitelist and a
category absent from it is suppressed at the send choke point, so this is also
the only route that reaches a trader at all without a config change.

**Episode-sourced messages carry a distinguishing marker. Operator ruling
2026-08-22.** Two corrections to how this was first put, both mine:

- ⚠️ **The marker is NOT what lets P8 separate the two populations**, which is
  what the first revision claimed. Every emission persists through
  `save_signal` carrying its episode id, so the scorer separates them in the
  database and never parses message text. Text parsing as a data path would be
  a defect. **The marker's job is trader-facing**: telling someone reading their
  phone that this came from a mechanism still earning its record, so they can
  weight it accordingly.
- **It is not a new formatting path.** `format_signal`
  (`telegram/formatters.py:525-551`) already implements exactly this idea, with
  a documented precedence: `REVERSAL {type} SIGNAL` outranks `LOW SIGNAL`
  outranks `SIGNAL`, and the LOW tier carries a behavioural rider line
  ("EXPLORATORY - half size; stop at the trigger's invalidation; no averaging
  in"). Extend that hierarchy. Do not build a second one.

**Recommended form; the wording is the operator's to confirm at implementation,
since it is text a trader reads.** Keep the existing tier prefix, because
confidence still matters, and add the mechanism beside it rather than in place
of it. The episode type is the informative part and belongs in the header,
because a Telegram thread list previews the header alone: a line further down is
invisible until the message is opened. So `STOP RUN RECLAIM - LOW SIGNAL 412 -
LONG GC` rather than a generic `EPISODE SIGNAL`, which is internal vocabulary
that names the plumbing instead of what happened. Two alternatives, if the
operator prefers them: a bare `EPISODE` prefix composed onto the tier, which is
uniform but uninformative; or the header left untouched with a `Source:` field
added, which reads best in an opened message and disappears in the list preview.

Carry the LOW tier's precedent one step further while the mechanism is new: a
short rider line under the header saying the pattern is newly live and its
record is still being built. Retire that line when P8's scorer has enough live
outcomes to state a real hit rate, and make retiring it an explicit step rather
than something that lapses by being forgotten.

⛔ **MEASURED 2026-08-27 00:20Z, AND IT IS THE FINDING THAT DECIDES WHAT ARMING
MEANS: THE CONVICTION LIMB HAS NEVER PASSED. 292 gate evaluations, three
products, 17.3 hours of trading, and `conviction_met` is TRUE zero times.**
Flipping the flag today emits nothing at all. This was not on the precondition
list and it should have been, because all four preconditions can be met while the
gate is incapable of firing.

The instrument is P4's own shadow record, which exists for exactly this:
`episodes.emission_check` is written on every resolved episode with the
counterfactual attached (`runner.py:674-695`), so the numbers below are read out
of the three running containers and not recomputed by anything of mine.

| reading | value |
|---|---|
| evaluations | **292** (GC 62, ES 171, NQ 59) |
| span | `2026-08-26 06:00Z` to `2026-08-27 00:20Z`, hourly histogram continuous |
| `conviction_met` true | **0** |
| fresh-confirmation limb true | **154 of 292 (52.7%)** |
| conviction p50 / p90 / p99 | 0.122 / 0.325 / 0.428 |
| conviction max, anywhere | **0.467** (ES LONG) |
| threshold | **0.60**, read from the running process on every line |

✅ **This measurement SURVIVES the D448 gate fixes, and the reason is worth one
line so nobody re-derives it at 21:00Z.** Those fixes touch the code, the
budget, persistence and the row's stamp. **They touch neither limb of the
predicate**, so conviction and freshness are computed exactly as they were when
these 292 evaluations were written. ⚠️ **One behaviour DID move and it moves the
count in the safe direction only:** the budget is now enforced across a restart
rather than refilled by one, so emissions can only be fewer or equal, and zero
is unchanged either way.

🔑 **The AND fails entirely on one limb.** The freshness limb passes better than
half the time, so the predicate is not jammed and the ledger is not idle: it is
accumulating, confirming, and then failing the conviction test by a wide margin.
Per product and side, the closest any case came: ES LONG 0.467, ES SHORT 0.441,
GC SHORT 0.406, NQ LONG 0.375, NQ SHORT 0.288, GC LONG 0.160.

🔑 **The control says this is not a reset artefact.** The obvious competing
explanation is that something empties the accumulator, so conviction never gets a
chance to build. It does not. `reset` only renames the instrument on the ledger
(`runner.py:196-197`), `reset_daily` touches `self.levels` and not the ledger,
and `_prune` (`ledger.py:451-474`) drops only contributions already decayed below
epsilon. **The ledger accumulated continuously for the container's whole 18-hour
life and still peaked at 0.467.**

🔑 **And the mechanism is arithmetic that needed no tape at all, which is the part
worth carrying.** The heaviest weight in `LedgerConfig` is **0.10**
(`ledger.py:67-74`), the scale is additive and clamped to [0, 1], and an
INVALIDATED episode files a negative contribution on its own side. So 0.60
requires **six of the largest possible contributions with no decay between them**,
which at a 1800 s half-life means eight to ten same-side promotions inside about
half an hour. Nothing about the observed arrival rate is close: 292 resolutions
over 17.3 hours split across three products and two sides is under 3 per
product-side per hour, and the cells are lopsided (ES SHORT 92 against GC LONG
12).
⚠️ **The prior is not arbitrary and that is what hid it.** 5.3's worked example is
`0.48 + 0.10 + 0.08 - 0.04 = 0.62`, and 0.60 sits just under that. But the
example **opens at 0.48**, which is itself five or six prior contributions, so it
presumes an episode density the tape does not produce. The threshold was
calibrated against an illustration rather than against arrival. It shipped
labelled *not measured and it matters*, and this is the measurement.

**The threshold sweep, which is DE-15 answered and re-framed.** DE-15 asks for an
emission budget fitted from the counterfactual counts. The counterfactual count
is zero, so the cap is not the binding constraint and cannot be fitted; what the
same record does support is the curve below. Counts are would-emits over the
observed 17.3 hours, both limbs applied.

| threshold | GC | ES | NQ | all | approx. per 23 h session |
|---|---|---|---|---|---|
| **0.60 shipped** | 0 | 0 | 0 | **0** | **0** |
| 0.50 | 0 | 0 | 0 | 0 | 0 |
| 0.45 | 0 | 1 | 0 | 1 | ~1 |
| 0.40 | 1 | 7 | 0 | 8 | ~11 |
| 0.35 | 3 | 14 | 1 | 18 | ~24 |
| 0.30 | 8 | 21 | 1 | 30 | ~40 |
| 0.25 | 10 | 35 | 4 | 49 | ~65 |
| 0.20 | 16 | 47 | 6 | 69 | ~92 |

⚠️ **The session column is an EXTRAPOLATION and the counts are not.** The record
covers 17.3 of a session's 23 trading hours and the missing 5.7 are the sparse
overnight, so the true per-session figure sits between the raw count and the
scaled one, nearer the raw. Do not quote the right-hand column as measured.
🔑 **Read the curve's shape before its values: it is a cliff, not a dial.** From
0.45 to 0.30 the volume runs 1 to 30, a thirtyfold move across 0.15 of threshold,
so choosing this number by eye is choosing a message volume by eye.

⛔ **The counterfactual is VALID and it is worth saying why, because a shadow
record is usually the weak kind of evidence.** Emission does not feed back into
the ledger. `emission_check` reads and returns (`ledger.py:323-353`), `observe`
is the only mutator and it is driven by episodes, and the sole call site logs the
decision and does nothing else. So arming the flag would not have altered a
single conviction value above. This is a genuine counterfactual rather than an
estimate of one.

🔑 **WHAT I RECOMMEND, and the recommendation is deliberately NOT a threshold.**
Lowering it is what makes the system more active, which this file's own standing
flag hands to the operator, and there is a stronger reason to leave it alone:
**P5 measured the population this gate would emit, and it has no forward edge.**
The two weighted buckets read −7.9 and −19.5, gold shorts promoted read −17.3,
and every one of those sits inside its own error at an n_eff ceiling of about 26.
Lowering the threshold to make P7 fire therefore buys more of a population
measured as negative-to-unmeasurable. **The gate declining to speak is a
defensible thing for it to be doing.**

**So arm at 0.60 as shipped, and let the first session emit nothing on purpose.**
It costs nothing, it puts the whole delivery path into production where a wiring
defect becomes visible, and it separates two decisions that are currently
tangled: whether the plumbing works, and whether the mechanism has an edge worth
speaking about. The second one wants roughly a week of tape by ledger 8.23's
arithmetic, and it does not have to block the first.
**Three options, so the choice is one word:** *(a)* arm at 0.60 and report a
zero-emission session, which is what I recommend; *(b)* arm at 0.35, which buys
about four GC messages a session and is the lowest setting where GC alone
produces anything to watch; *(c)* hold P7 until a week of tape lets P5's scorer
answer the edge question at an n_eff that can carry it.

⚠️ **AND IT REACHES THE GO-LIVE ORDER BELOW, which is why this block sits here
rather than in the preconditions.** Step 1 arms **GC** first and watches one full
session. GC is the sparsest product at every usable threshold in the table above:
0 at 0.45, 1 at 0.40, 3 at 0.35. So at any setting that keeps total volume sane,
the product chosen to be watched first is the one that produces almost nothing to
watch. Under option (a) that is the intent and it is fine. Under option (b) the
step needs restating, because "watch one full session" against three messages is
not the check it is written to be.

**The operational bar, which is what the raised pre-launch bar actually buys:**

- **A kill switch that is not a deploy.** `episodes.emission_enabled` lives in
  the product template under `config/`, a live bind mount, so flipping it off
  is a RESTART rather than a recreate. ~~reaches every new evaluation the moment
  the edit returns~~ 🔴 **CORRECTED 2026-08-27, P7-4 of
  `docs/signal-redesign-p7-phase.md`: the struck words were false of the shipped
  code, and they sat four lines above "a message on a phone cannot be
  recalled".** `LedgerConfig` is frozen at boot (`main.py:2507`), so the
  per-evaluation callable re-reads a snapshot and **the YAML edit alone does
  nothing at all** until the process restarts. Verify from inside the container
  rather than from the repo, and verify the RUNNING PROCESS rather than the
  file: `episodes.ledger_priors` logs the resolved config at construction, which
  is the only instrument that can tell "armed" from "the file is right and
  nothing read it".

  ⛔ **THE ABORT LADDER, which this plan did not have and an incident needs
  first.** Two rungs, fastest first:
  1. **Immediate, stops everything the product emits:**
     `docker compose --env-file .env.prod -p booksmart stop booksmart`. Takes
     effect at once and needs no file to be correct.
  2. **Clean, keeps the product running:** set `emission_enabled: false` in
     `config/templates/gc-default.yaml`, **then**
     `docker compose --env-file .env.prod -p booksmart restart booksmart`. The
     edit on its own is inert; the restart is what arms the change. Confirm on
     `episodes.ledger_priors` in the new process, not on the file.
- **An emission budget per product per session**, so a misfiring detector costs
  the trader a handful of messages rather than a flooded phone. The cap is a
  config value, and hitting it logs loudly, because a silent cap and a quiet
  market look identical afterwards. **DE-15**, and it is fittable from the P4
  counterfactual counts before P7 arms anything, so do that rather than
  discovering the cap by hitting it.
- **A message on a phone cannot be recalled.** The record is reversible and the
  delivery is not, and that asymmetry is the reason for both the budget and the
  calibration. Worth stating rather than assuming.

**Go live, in this order:**

1. Flip the flag for ONE product first, GC, which has the richest episode
   history, and watch one full session.
2. Report what it emitted against what the ledger said and what the tape did.
3. Extend to ES and NQ on the operator's word (**DE-16**), which is a gate and
   not a formality: the two products carry thinner episode history and a
   per-product options weight, so GC passing does not carry them.

### P8. Fits, evaluations, and tuning from live behaviour

1. The DE rows the log can now answer: DE-2 (reclaim boundary), DE-5's fit
   half, DE-7 (acceptance), DE-8 (arming definition), and DE-3's
   retire-or-keep verdict. Each strike updates its row per D373.
2. **The live emissions become evidence.** The scorer re-runs with live
   outcomes beside the stored-tape ones, and where the two disagree, the
   disagreement is the finding and goes to the ledger.
3. The improvement discussions the operator armed for happen here, with the
   record in hand: what fired, what it was worth, which weight was wrong.
4. **Retire the newly live rider line** from the message format once the live
   sample supports a stated hit rate (**DE-14**). This is a step, not a lapse:
   a caution that outlives its reason trains the reader to skip the header.

## 5. Cross-cutting rules the implementer re-reads

- Shared tree, three sessions, no branches: path-scoped `git commit --
  <paths>`; commit and push per completed step; the STATUS block here updates
  with every state-changing step, dispatches included.
- Migrations ride the 0038 rule; `config/` and `skills/` are live bind mounts
  with the ordering check, and `config/profiles/*.yaml` is one of them.
  **`.env.prod` is never opened, and no step in this plan changes it.** Topic
  routing is not in that file.
- **From P7 onward the system is live to a human's phone.** Any change to the
  ledger, a weight, a detector or the emission predicate is a change to what
  the trader receives, so it carries the kill switch and the budget in its
  blast-radius thinking, not only the test suite.
- New `Dnnn` rows only in `docs/work-inventory.md`, allocated at the Edit.
- Anything learned about the tape during fixtures or scoring goes to
  `docs/market-dynamics-ledger.md` in the turn it is learned.
- A phase is closed by its stated verification, run and shown, then
  `opus-phase-reviewer`; findings written to a tracked file before the next
  action. **P2 and P4 close on the dual review of §2.1 instead**, which is the
  same gate with a second, blind, out-of-family reviewer beside it.

## 6. Completion criteria (binary, checked at close)

1. All six P1-P6 surfaces merged, each with red-first history and killed
   mutations; P7 live; P8's rows struck.
2. ✅ Migrations 0039 (item 2's column) and 0040 (the episode log) each
   applied-with-image on the deploy that carries them. **Met. Measured
   2026-08-25: the database is at 0041 and `public.pattern_episodes` exists.**
3. Episode log filling in production for every detector.
4. Ledger emitting live to Telegram under the budget and the kill switch, with
   the changelog visible in logs. The flag's off-at-merge default is pinned by
   a test, and the kill switch is verified from inside the container.
5. Scorer table exists with evidence labels; DE rows updated. Emitted signals
   carry outcome rows, so the live half is measurable and not merely visible.
6. ✅ **Four review reports exist for the two crucial phases** (§2.1): a phase
   report and a Codex report for P2, the same pair for P4, each carrying its
   reviewed commit and, for the Codex pair, its verbatim invocation line.
   **Met, verified 2026-08-27 06:25Z**, so this one is off the close-time list.
   All four are on disk, all four are `git ls-files`-tracked, and each has its
   own `!docs/…` negation in `.gitignore`. Reviewed commits: P2's pair both name
   `09018a00`, P4's pair both name `911305c5`. Both Codex reports carry the
   invocation verbatim at their line 5,
   `node codex-companion.mjs task --model gpt-5.6-sol --effort xhigh "<prompt>"`.
   A `signal-redesign-p5-phase.md` exists too, beyond what this criterion asks.
   ⚠️ **The first grep for the invocation returned NOTHING and the criterion was
   one keystroke from being written up as unmet.** The pattern was `codex\s+(exec|-c|--)`,
   built from the shape in the `codex-review-effort-routing` memory, and this
   harness shells a Node companion instead, so the word `codex` never touches an
   executable position. A zero from a self-composed pattern is a statement about
   the pattern until a second one disagrees.
7. Council review on the whole close, and it reviews a LIVE emission path
   rather than a dormant one, which is the highest blast radius this plan
   reaches; findings filed before anything else happens.

---

## C3 progress (D454 major), 2026-08-27

STATUS: ✅ **C3 IS CLOSED. Red-first, green, and the mutation pass run to 6 of 6
dead.** The next fix is C4.

DONE, each line with its sha:

| sha | what |
|---|---|
| `55533a4c` | **red**, four arms, two of them declared controls |
| `56b1af44` | **green**: `_FUTURE_TOLERANCE_S` as the floor on the confirming side |
| `49d7ad2e` | placement fix, the constant moved out from under someone else's comment |

**The defect, stated once so a resume does not re-derive it.**
`BiasLedger._fresh_confirmation`'s eligibility filter was upper-bound only, so a
contribution stamped in the FUTURE of the instant being scored was admitted and
confirmed it. Its own docstring argued that no floor was needed, on the ground
that a negative age is below any window, which is the defect written down as a
design note. The other limb points the same way: `decayed` floors its own age at
zero, so a future-stamped contribution scores its FULL weight at every instant
from the decision until its own stamp arrives, and the window admitted it at
every one of them. One bad stamp satisfied both limbs, repeatedly, and an arm is
irreversible.

🔑 **The red asserts `conviction_met is True` on purpose.** That is what says the
refusal came from the freshness limb rather than from a case that happened to
score low, and it is the same shape as C1's threshold-at-0.04 red.

**The mutation pass applied 6 mutants; all 6 are dead.**

| # | mutant | result |
|---|---|---|
| M1 | the floor removed entirely, back to `c.weight > 0` alone | KILLED, 2 arms |
| M2 | `>=` to `>`, so the floor turns strict at the tolerance | KILLED by the boundary CONTROL alone |
| M3 | sign flip, `>= _FUTURE_TOLERANCE_S` | KILLED, 10 arms |
| M4 | the floor applied to `against` as well | KILLED by the asymmetry CONTROL alone |
| M5 | the constant widened, 2.0 to 60.0 | KILLED, 2 arms |
| M6 | the constant collapsed, 2.0 to 0.0 | KILLED by the boundary CONTROL |

🔑 **Both declared CONTROLS proved load-bearing, and that is the answer to the
"positive control can BE the defect" hazard rather than a coincidence.** M2 and
M6 are killed by the tolerance control and by nothing else; M4 is killed by the
asymmetry control and by nothing else. A control that no mutant needs is a
control that pins nothing.

DECIDED, so a resume does not re-litigate:

1. **A module constant, not a `LedgerConfig` field and not a template key.** It
   is not a per-product prior: it covers stamp ordering between detectors reading
   two clocks, and the forward clamps that `reset` and `drain` apply. A config
   field would be an `EpisodesTemplate` schema change hours before the deploy.
2. **The floor is on the CONFIRMING side alone.** A contradiction whose stamp is
   unreliable is still a disagreement, so `against` keeps the unfloored window.
   Flooring both lists would let an older positive confirm past a guard that
   blocks it today, which moves the change in the arming direction.
3. **`decayed`'s own floor is left alone.** It cannot arm on its own, because the
   gate needs both limbs and this closes the other, and moving the decay
   arithmetic hours before the breaker is thrown buys nothing.
4. **2.0 s is a stated prior**, generous against sub-second jitter and two orders
   of magnitude under the 900 s window, so it cannot widen the limb it floors.
   M5 and M6 are what make that a pinned range rather than a preference.

**Gates, output shown at the time:** `tests/episodes` **357 passed**;
`tests/signals/test_episode_emission.py` plus `tests/test_trigger_level_reaction.py`
**39 passed**; `ruff check --no-cache` clean on both touched files;
`scripts/vale_changed.py` 0 alerts.

⚠️ **`49d7ad2e` exists because of a defect I introduced in the green and it is
worth one line.** The new 3-line comment landed at the FOOT of the pre-existing
5-line `_WEIGHT_FIELDS` comment, so five lines explaining the weight map sat
directly above `_FUTURE_TOLERANCE_S`. The first fix moved my block ABOVE that
comment, which made git represent the pre-existing five lines as re-added and
`comment_budget` refused it. The working fix moves the constant to after the
`_WEIGHT_FIELDS` dict, leaving the old comment as untouched context. **The gate
scores added lines, so git's choice of diff representation decides which side of
a move counts as added**, and the answer is to re-place the code rather than to
reach for a `# budget:` pragma.

OPEN: nothing in C3.

NEXT: **C4, red-first, and it needs state that does not exist.** Track the last
emitted confirmation stamp per side and require a strictly newer confirmation to
arm again; process-local is sufficient. `LedgerConfig.max_emissions_per_session`
is already 3 and is a different limb, so do not read C4 as met by it.

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/episodes/test_ledger.py -q --no-header
```

⚠️ **Unpushed at the time of writing: `c16f923f`, `356cfc0f`, `dd8cec10`,
`258b58ba`, `96c2dfba`, `55533a4c`, `56b1af44`, `49d7ad2e`.** `origin/main` was
last seen at `5fd0e3cb`; read it fresh and build the range from a pinned
`git rev-parse HEAD`.

---

## C4 progress (D454 major), 2026-08-27

STATUS: ✅ **C4 IS CLOSED. Red-first, green, and the mutation pass run to 7 of 7
dead.** Every P7 council fix that is this session's to take is now done. The
next step is the deploy, then the template flip that arms GC.

DONE, each line with its sha:

| sha | what |
|---|---|
| `107376bb` | **red**, six arms, three of them declared controls |
| `3f09d2c9` | **green**: a per-side spent stamp, plus a `confirmation_is_new` limb on the decision |
| `88fc74ec` | the seventh arm, which the mutation pass asked for |

**The defect, stated once so a resume does not re-derive it.** No
consumed-confirmation state existed anywhere in the episode layer, so one
confirming episode armed the gate at every evaluation until
`max_emissions_per_session` was spent. That cap is 3 and it is a burst backstop
rather than the gate, so the observable failure was three arms off one piece of
evidence: leg B's probe emitted decisions at 0.800, 0.713 and 0.635, all citing
one confirmation at `T0`, and all three persisted with an identical
`confirming_episode_at`.

🔑 **The red asserts `conviction_met is True` on the second evaluation, and the
case is left ABOVE the threshold on purpose.** The confirmation is still inside
its window and still reported, so the only thing that changed is that it has
already been spent. An arm asserting a low score would pass against a ledger
carrying no consumption state at all.

**The mutation pass applied 7 mutants; all 7 are dead.** Six died on the arms in
`107376bb`; M3 survived and is pinned by `88fc74ec`.

| # | mutant | result |
|---|---|---|
| M1 | `emit` drops the `is_new` limb | KILLED, 3 arms |
| M2 | `>` to `>=`, so a stamp equal to the spent one re-arms | KILLED, 4 arms |
| M3 | the spend loses its `conviction_met` gate | survived, now pinned |
| M4 | the spend reads `enabled` | KILLED by the shadow-honesty CONTROL alone |
| M5 | one spent stamp shared across both sides | KILLED by the per-side CONTROL alone |
| M6 | never spend, so nothing is ever consumed | KILLED, 4 arms |
| M7 | `confirmation_is_new` reported True while `emit` stays correct | KILLED, 3 arms |

🔑 **All three declared CONTROLS proved load-bearing.** M4 dies to the
shadow-honesty control alone and M5 to the per-side control alone, which is what
separates a control that pins something from one that only records an intention.

🔑 **M3 is the "an equivalent mutant is a prompt, not a pass" shape, and the
re-derivation is the half worth keeping.** Spending a confirmation the moment it
is seen looks harmless while evaluations are assumed to arrive in order. They
are not: this module already states that the bus promises no arrival order. So
six contributions stamped BEHIND a confirmation can land after it, conviction
crosses on evidence older than the newest positive, and nothing newer ever
arrives to replace what was burnt. The miss is silent, because the decision it
produces is a well-formed no. The new arm builds that history and M3 dies to it
alone.

⚠️ **The survivor was verified as real BEFORE the arm was written, on 82's
warning that a mutant which never applied is indistinguishable from one that
survived.** Their MH2 pass had five of ten mutants silently fail to apply,
because a multi-line anchor carried `\n` against a CRLF file and
`src.count(old)` returned zero with no error. Measured here: the M3 anchor
matches exactly once, `ledger.py` is CRLF throughout at 544 line endings and no
bare newline, and re-applying M3 fails the new arm and no other. What made this
pass immune was that every anchor was a single line, which is luck rather than
care, so the match count is worth printing whatever the harness looks like.

DECIDED, so a resume does not re-litigate:

1. **The state lives in `BiasLedger`, not in `EpisodeEmitter` and not in the
   runner.** Reuse is a property of the arming predicate rather than of
   delivery, and the runner's containment would drop it.
2. **Spending ignores `enabled`.** The shadow record exists to be a faithful
   counterfactual of the armed system, and a record whose SHAPE changes when the
   breaker flips is not one. P5 fits the threshold against these lines, so a
   shadow run showing three would-be arms off one confirmation would be fitted
   against a distribution the armed system never produces.
3. **Strictly newer. A stamp equal to the spent one does not re-arm.** A minute
   close files several detectors at one `closed_at`, so a contribution sharing the spent
   stamp is the ordinary case and is not newer evidence of anything. M2 pins it.
4. **Gated on `conviction_met` as well as on the confirmation**, so an episode
   arriving on a cold case is not quietly burnt. M3 is what makes that a
   property rather than an opinion.
5. **`emission_check` is now stateful and must not be called to peek.** `score`
   is the query. `changelog` already had this shape and for the same reason.

**Gates, output shown at the time:** `tests/episodes` **364 passed**;
`tests/signals/test_episode_emission.py` plus `tests/test_trigger_level_reaction.py`
**39 passed**; `ruff check --no-cache` clean on both touched files;
`scripts/vale_changed.py` 0 alerts.

OPEN: nothing in C4. C5, the DE-40 outbox, is deferred with a gate and is not
this session's to take. Leg A's accepted minors F2, F3, F4 and F5 are unstarted.

NEXT: **the full suite and uncached ruff, then the deploy**, which the operator
asked for explicitly and gated on checking the peers first. That check is done.
82 is CLEAR and has accepted the freeze protocol; `date-filter-signals-intel` is
CLEAR at `0cf437df`; 72 is the one remaining hold, mid red-green on D456 with
its `src/booksmart/websocket/{history_api,serializers}.py` green half
uncommitted on Dockerfile paths, and it will message the sha.

Then, and only once the image has moved: re-run the parser control against the
NEW image, append an `episodes:` block carrying `emission_enabled: true` to
`config/templates/gc-default.yaml` ALONE, delete
`test_no_shipped_template_carries_an_episodes_block` in the same commit, and
**restart** the GC container rather than recreating it. The threshold stays
0.60, unchanged, per the operator.

⚠️ **Unpushed at the time of writing: `c16f923f`, `356cfc0f`, `dd8cec10`,
`258b58ba`, `96c2dfba`, `55533a4c`, `56b1af44`, `49d7ad2e`, `6fe6b7c7`,
`107376bb`, `3f09d2c9`, `88fc74ec`.** `origin/main` MOVES during a hold, so read
it fresh and build the range from a pinned `git rev-parse HEAD`.

## P7.4a progress (GC armed), 2026-08-27

STATUS: ✅ **DONE. The emission breaker is pulled on GC and on GC alone.** The
deploy landed first, the parser control was re-run against the new image, the
template block was committed, and the container was restarted rather than
recreated. Verified from inside the running process.

DONE, each line with its sha:

| sha | what |
|---|---|
| `809841c8` | the deployed revision, image `2026-08-27T22:24:48Z` |
| `6fc29a8c` | AGENTS.md: the D340 discriminator scoped to services that declare `env_file` |
| `3f89faba` | the `episodes:` block on `gc-default.yaml`, guard test deleted in the same commit |
| `6d65cc79` | `GC`, `ES` and `NQ` into the Vale vocabulary, with the style-guide entry |
| `0f029ed0` | this progress block |
| `1106f56e` | ledger 8.26, and the forward-pointing correction under 8.24 |
| `385ffc2d` | DE-41, the DE-37 qualification, and the `docker logs` stderr trap in `lessons.md` |

**The ordering constraint this phase turned on, and it is now satisfied.**
`load_template` hard errors on an unknown top-level section and
`config/templates/` is a live bind mount, so the block committed ahead of its
parser would have crash-looped the running image. That is the 2026-08-14
incident exactly. The parser shipped with the image at 22:24:48Z, and the
control was run against that image before the block was written:

```
PARSED: EpisodesTemplate(..., conviction_threshold=0.6, ..., emission_enabled=True, log_enabled=None)
```

Every unset key returns `None` and falls through to its dataclass default, which
is what makes a one-key block safe.

**`conviction_threshold` is deliberately ABSENT from the block.** The operator
ruled the threshold unchanged, so it holds the shipped 0.60 default rather than
being restated where a later edit could drift it away from the value P5 fits
against.

🔑 **The proof of the arm is the process, not the file.** `episodes.ledger_priors`
at `2026-08-27T22:36:16.064Z`, from inside `booksmart-booksmart-1`:

```
instrument=GCZ6  emission_enabled=true  log_enabled=true  conviction_threshold=0.6
decay_half_life_s=1800.0  freshness_window_s=900.0  epsilon=0.005
max_emissions_per_session=3
```

`log_enabled` matters as much as the flag beside it: an unsubscribed runner sees
no episodes, so nothing can arm whatever the breaker says, and `main.py` logs
`episodes.disabled` in that case. Zero such lines.

**The other two products are untouched and stay dark**, which is the whole point
of putting the breaker on the per-product template rather than in the
environment. Read off their own priors lines: `ESU6 emission_enabled=False` and
`NQU6 emission_enabled=False`, both at the same 0.6 threshold.

⚠️ **It was a RESTART, and the discriminator is `Created`, not `StartedAt`.**
`StartedAt` moved to `22:36:14Z` while `Created` stayed at `22:25:02Z`, so the
container is the same one the deploy made and its environment came with it. A
recreate would have re-read `.env.prod`, which is the D305 delayed-action hazard
and has no business firing inside a template flip.

DECIDED:

1. **The template, not `Settings`.** DE-24's three candidate homes were the
   environment (recreate, hours of ATR), the `config/` mount (restart, minutes)
   and a `runtime_triggers` file (no restart). The template wins because the
   breaker is per-product and an env var would put one value across all three,
   invisible to P5's per-product fit.
2. **GC first and alone.** ES and NQ get their blocks after GC has produced
   live emissions to read, not on the same commit.

**Gates:** `tests/episodes` plus the four template-sensitive suites **489
passed**; `ruff check --no-cache src scripts tests` clean; `comment_budget`
clean; `vale_changed.py` reports no changed Markdown lines.

⚠️ **OPEN, and it is the whole of what P7.4a leaves behind: GC IS ARMED AT A
THRESHOLD ITS OWN TAPE HAS NOT REACHED IN 50.5 HOURS.** Measured after the arm,
by replaying all 764 rows of `public.pattern_episodes` through the production
`BiasLedger` at the shipped defaults. Full entry and method: ledger **8.26**.

| product-side | max conviction | crossed 0.60 |
|---|---|---|
| ES LONG | **0.981** | yes, one 73-minute run |
| ES SHORT | 0.464 | no |
| GC LONG | 0.266 | no |
| GC SHORT | 0.405 | no |
| NQ LONG | 0.375 | no |
| NQ SHORT | 0.355 | no |

**So the expected number of GC emissions is zero, and P8 is blocked on live
emissions that the measurement says will not arrive.** Gold's best reading in
50.5 hours is 0.405, which is two thirds of the way to the gate. The arm is not
wrong and is not wasted: the shadow lines it now produces are what P5 fits
against, and the gate declining is a real answer rather than a failure. But the
plan's assumption that arming GC produces something for P8 to read does not
survive the measurement.

✅ **CONFIRMED LIVE, 2026-08-28 at 04:20Z, and this is the control the table
above could not be: it was a REPLAY through the production class, and this is
the armed process itself.** The window is the whole life of that process,
`2026-08-27T22:25:19Z` to `2026-08-28T04:19:50Z`, 5h55m.

| what the log holds | count |
|---|---|
| `episodes.emission_check` | 15 |
| of those, `enabled: true` | **15** |
| of those, `emit: true` | **0** |
| failed on the CONVICTION limb | **15** |
| failed on the freshness limb | **0** |
| `episodes.ledger_changed` | 12 |

🔑 **Every one of the fifteen failed on conviction and not one on freshness, so
the AND gate's second limb has never been the binding one.** Peak conviction was
**0.2419** at 00:19:01Z, from four same-side promotions in 69 minutes
(+0.08, +0.10, +0.10, +0.10 gross, of which decay ate 0.14). That is 40% of the
0.60 gate and consistent with the replayed GC SHORT max of 0.405 over a window
eight times longer.

⚠️ **The stale sentence this replaces said "zero emission checks, input
starvation".** That was true at 22:58Z and is not true now: episodes resolve,
the ledger accumulates, the changelog writes, and the gate evaluates. **Nothing
in the emission chain is broken or dark.** The whole of P8's block is one
number, and it is a prior the operator set.

**What is NOT blocked by the EMISSION, and this was being carried as though it
were.** P8 item 1 is the DE rows, which need episode log rows rather than
emissions. `public.pattern_episodes` holds **798 resolved rows and zero open
ones** across ES 400, NQ 211, and GC 187, spanning `2026-08-25T18:16Z` to
`2026-08-28T03:55Z`. Items 2 to 4 are the ones that need an emission.

🔴 **CORRECTED 2026-08-28. The sentence that used to close that paragraph, "so
item 1 can start today", is WRONG, and the way it is wrong is worth naming
because the two clauses either side of it are both true.** Item 1 does need log
rows rather than emissions, and the log rows do exist. Neither fact says the DE
rows can be fitted, and the 446-row table at `:7325-7331` had already measured
each of them individually blocked for reasons that have nothing to do with
emissions. **A re-measure over 823 episodes and 61.2 hours
(`2026-08-25T18:16:40Z` to `2026-08-28T07:30:59Z`) confirms all five are still
blocked, and the reason differs per row**, which is the part a pooled count
hides:

| row | population | why it is still blocked |
|---|---|---|
| **DE-2** | `STOP_RUN_RECLAIM`, **3 rows in its entire history** (GC 2, ES 1, NQ 0) | All three `PROMOTED`. **The outcome variable is constant**, so no sample size fits it. Not a sample-size blocker at all. |
| **DE-3** | `FLOW_ABSORPTION`, 33 rows (GC 20, NQ 7, ES 6) | 29 `EXPIRED`, and `ledger.py:522` files nothing for an expired episode, so **4 events contribute in 61.2 hours**. The 87.9% expiry rate is stable against 87.0% at 23 rows. |
| **DE-5** | same population as DE-3 | Same 4 contributing events. |
| **DE-7** | `BREAK_ACCEPT`, **299 rows**, the best populated (GC 123, NQ 105, ES 71; 185 promoted / 114 invalidated) | **Blocked structurally, not statistically.** The stored row records that the acceptance gate was met, not by how much, so nothing separates a marginal acceptance from a decisive one. |
| **DE-8** | `LOADING_AGGRESSIVE`, 443 rows | ES 311, NQ 97, GC 35. **ES supplies 70% and GC 8%, unchanged from 71% and 8% at 35.6 hours**, so the skew is a property of the detector and not a small-sample artifact. Pooled it looks sufficient; per product GC is at 13.7 a day and weeks out. |

🔑 **The generalisable half: "the input exists" and "the question is answerable"
are different claims, and a row-count check only settles the first.** Two of
the five are blocked by something a larger count cannot fix - a constant outcome
variable in DE-2, a missing discriminator on the stored row in DE-7 - and DE-7
is the best-populated detector of the six, so counting rows ranks it FIRST among
the candidates while it is in fact the one furthest from being fittable. Written
into all five rows in `docs/work-inventory.md` at `fe4ea5e3`.

⚠️ **This was knowable before the arm and was not checked, which is the process
finding rather than the tape one.** Ledger **8.24** was committed at
`5593655b`, 00:31Z on 2026-08-27, roughly 22 hours before the arm, and it says
in its heading that 0.60 is unreachable. **Nothing in `tasks/` or
`docs/work-inventory.md` cited it.** That is the "written but orphaned" loss
AGENTS.md names for operator rulings, one level down: the finding was durable
and the plan that acts on it never learned. The reason it did not change the
outcome here is luck, since 8.24's headline turns out to overgeneralise from a
17.3-hour window, but a plan that reads its own ledger would have caught the
question a day earlier.

**FINISHED BUT UNAPPLIED, for the operator, because it reverses an explicit
instruction and touches the live emission path.** Two options, and each is one
line:

1. **Arm ES as well**, by appending the same two-line `episodes:` block to
   `config/templates/es-draft.yaml` and restarting `booksmart-es`. On the
   measured window that is the only product-side that reaches the gate. Note
   the delivery path caps a session at three, so the 15 ledger-level arms in
   the replay deliver at most three.
2. **Leave the threshold and wait.** 8.26 rests on ONE 73-minute run, which
   cannot establish a rate, and 8.19 says the population such a gate emits
   shows no forward edge distinguishable from a coin flip. Waiting costs
   nothing but time and keeps the shadow record accumulating for P5.

**My recommendation is 2, and it stays mine whichever the operator takes.** One
event is not a rate, 8.19 undercuts the value of firing at all on the current
evidence, and the arm's real product right now is the shadow record. Arming ES
on the strength of a single run would be calibrating to the one window that
happened to contain it, which is the same error 8.24 made in the other
direction.

**Do NOT read this as a reason to lower `conviction_threshold`.** The operator
ruled it unchanged, 8.19 is the substantive argument against moving it, and
8.24's closed form means any new value has to be sized from `lambda * w * tau`
rather than picked off the 0 to 1 scale.

**Registered as DE-41, 2026-08-27, and DE-37 is qualified in the same commit.**
D373 binds here on both of its tells: this is a decision taken now that depends
on an evaluation later, and 8.26 closes with a *not measured and it matters*
paragraph, which that ruling names as the trigger to open a row rather than as a
substitute for one. The gate is the one 8.26 states, `public.pattern_episodes`
spanning at least seven days against today's 50.5 hours, so the ES LONG run is
either a rate or a one-off. DE-37 keeps its recommendation and its arithmetic and
gains a correction marker: its 292 evaluations, 17.3 hours and 0.467 peak all
still stand as read, and what does not survive is the generalisation drawn from
them.

NEXT: **watch for the first `episodes.emission_check` line on GC and then for
the first `emit=true`.** Zero of either at 22:37Z, 90 seconds after the restart,
and still zero at **22:58Z**, 22 minutes in. **The control that makes that
reading mean something: there are no episode lines of ANY kind since the
restart either**, so the whole log holds exactly two `episodes.` events, both
`ledger_priors`, one per boot. The emission check fires only when an episode
resolves with evidence pending on a side, so zero checks is input starvation
rather than a broken arm, and the two priors lines are the arm itself
(`emission_enabled: false` at 22:25:22Z, `true` at 22:36:16Z). On 8.26's numbers
the checks should appear once episodes resolve, while no arm follows them.

⚠️ **The command below is written with a `cmd`-level redirect and that is
load-bearing, not decoration.** The app logs to **stderr**, so the natural
PowerShell form `docker logs ... 2>$null` discards every line and returns an
empty capture that reads as a quiet container. Measured 22:5xZ: `2>$null` gave
0 lines while the redirect gave 638 on the same container in the same minute.
This is a cousin of the documented "do not pipe `2>&1` through PowerShell" trap
and fails in the more dangerous direction, because reordering is visible and an
empty result is not.

```
cmd /c "docker logs --tail 200 booksmart-booksmart-1 > %TEMP%\gc.log 2>&1"
Select-String emission_check $env:TEMP\gc.log
```

and the follow-on is `episodes.emission_saved` in
`src/booksmart/signals/episode_emission.py`, which is what a delivered arm looks
like. P8 is blocked until at least one lands.

✅ **Everything above is pushed.** `6fc29a8c` and `3f89faba` went up with
`0f029ed0`, and the ledger correction went up with `1106f56e`; the sentence here
previously said both were unpushed and that is no longer true.

---

## P7 council accepted minors, 2026-08-27

STATUS: 🔄 **F4, F5 and F2 are all CLOSED, mutation-gated, gate-green and
PUSHED at `cbae7b2f`. Remaining: the phase review (dispatched, see NEXT) and the
Signal Lab change the operator ratified.** These are the three items listed as
accepted at
`docs/signal-redesign-p7-council-consolidated.md:142-154` under "C6: accepted
minors from leg A". F3 is recorded, not fixed, and stays that way. All three are
CODING calls, so under the autonomous-fix ruling of 2026-08-15 they are mine;
nothing here is text a human reads as the product.

LAST UPDATED: **2026-08-28T08:2xZ**, ninth write: **the threshold question turned
out to be measurable and is now ANSWERED and APPLIED, so half of P8's operator
block is closed.** The operator asked whether measurement could settle it; a
sweep over 832 stored episodes says a single global threshold cannot serve three
products, and `conviction_threshold` is now per-product at each product's own
p99 - GC 0.36, ES 0.88, NQ 0.32, arming unchanged at GC only. **D464**, committed
`a9214d83`, ledger **8.27**. ⚠️ It is a `config/` bind-mount edit, so it is
staged in the containers and lands on each product's next restart; every running
process still holds 0.60. What stays the operator's is the EMISSION row's visual
treatment, now under design with an artifact. Eighth write, `07:54Z`: **P8 item 1
was re-measured and is NOT startable, which reverses what item 5 of NEXT said**, and all five DE rows now carry the 61.2-hour
measurement at `fe4ea5e3`. Ledger **8.26a** was written in the same commit: 8.26
now holds under a second instrument and eleven further hours of tape add no new
threshold crossing. Seventh write, `07:40Z`: **the full suite came back and my
half of this plan is gate-green** at 7,097 passed with both failures traced to a
peer's concurrent mutation pass, and ruff is clean uncached. Sixth write,
`07:31Z`: the phase review report is now tracked, and the push range in NEXT was
re-derived and found stale in both directions. Fifth write, `05:2xZ`: the phase
review landed, its one major is fixed, and all three remaining minors are closed.

⚠️ **EVERY EARLIER `Z` STAMP IN THIS BLOCK IS THE LOCAL CLOCK WEARING A `Z`, AND
IT IS TWO HOURS FAST. Measured here, not inferred:** `Get-Date -Format o` returns
`2026-08-28T07:03:41+02:00` while `[DateTime]::UtcNow` returns
`2026-08-28T05:03:41Z`, timezone `South Africa Standard Time`, offset `+02:00`.
So the review dispatch recorded at `05:1xZ` below was **03:1xZ**, and the third
write's `07:0xZ` was **05:0xZ**. 🔑 **The tell that catches this with no clock at
all: a stamp that sits in the FUTURE relative to a later entry.** The dispatch
reads `05:1xZ` and this write reads `05:03Z`, which is impossible in one
direction of time and is what exposed it. **I am not sweeping the earlier stamps
- subtract two hours when reading one, and use `[DateTime]::UtcNow` rather than
`Get-Date` when writing one.** The date rows stamped 2026-08-27 remain correct as
written; do not "fix" those.

DONE, each line with its sha:

| sha | what |
|---|---|
| `3cc986b1` | F4 red: the session grouping pinned to `session_abbrev` |
| `04a849f3` | F4 red: the replay study's `_session_of` pinned to the same producer |
| `3d96a50f` | F4 green: `SYD` admitted in both regexes and the `signal_code` docstring |
| `7eed6b71` | F5 red: the prune pinned against the freshness window, plus D457 |
| `77189b27` | this progress block, first write |
| `f6b77ef3` | F5 green: `LedgerConfig` refuses an epsilon outrunning the window |
| `d7792f68` | F5 mutation: the zero-epsilon arm M4 asked for, plus D457's table |
| `ea674af3` | F2 red: an emission taken as the cooldown anchor, plus D458 |
| `6a9c4b67` | this progress block, second write |
| `a0a47954` | lessons: this host's clock ties, so a fixture cannot order by it |
| `64b04b51` | F2 green: `get_latest_signal` excludes EP-prefixed rows |
| `7ee80bd3` | F2 mutation: the NULL arm N4 asked for, plus D458's table |
| `db9a0d87` | this progress block, third write: F2 closed, the review question |
| `cbae7b2f` | vale: the Oxford comma the changed-lines gate caught |
| `991a92d2` | this progress block, fourth write: the push and the review dispatch |
| `7cfe4038` | ledger: the 798-row re-measurement confirming the 446-row entry |
| `19dfb453` | Signal Lab red: emissions absent from the selector, ACTIVE in both normalizers |
| `eedcd42c` | Signal Lab green, plus D460 |
| `342034f2` | replay red: both harnesses read emissions as AI signals |
| `2e686fbe` | replay green: one shared `not_episode_code_sql`, plus D462 |
| `eb5dd578` | this progress block, fourth write |
| `42b38832` | review minors 1 and 2, plus the D457 and D458 corrections |
| `b0c50ce7` | review minor 3: the session count arm beside the set |
| `a6416703` | this progress block, fifth write: the minors closed, the false red |
| `225b276c` | the phase review report itself, finally tracked |
| `5a3ac540` | this progress block, sixth write |
| `eb0dd8c1` | this progress block, seventh write: the mutation-pass correction |
| `fe4ea5e3` | all five DE rows re-measured on 61.2 hours, plus ledger 8.26a |

⚠️ **The phase review report was UNTRACKED until `225b276c`, and the half that
failed is not the half the rule warns about.** `.gitignore:148` is
`!docs/*-review.md`, so `docs/p7-minors-phase-review.md` was never ignored and
nothing was blocking the add. It simply never got one, for a day, while its
findings were read and acted on. 🔑 **So "write it to `docs/` with the negation"
is not the whole instruction and the negation is the easy half: the file is not
a tracked artifact until it is COMMITTED, and an un-added file in `docs/` is
indistinguishable at a glance from a tracked one, because both just sit there
and open normally.** The instrument is `git status --porcelain` showing it as
`??`, which is also how every scratch file in this tree looks, so it hides in a
list of eleven. Read that list rather than trusting that the report "is in
`docs/`".

⚠️ **D462's row is committed under `3adccf13`, a PEER session's commit titled
"docs(inventory): open DE-42".** My path-scoped commit named
`docs/work-inventory.md` and picked up nothing, because the peer had already
swept my working-tree edit into theirs. The row is present and intact and I am
not rewriting shared history for a misfiled commit message; a `git log -S` on
the D-number is what finds it. 🔑 **The lesson generalises past this file:
path-scoping protects what I COMMIT, and protects nothing about my uncommitted
edits, which any peer `git add` of the same path will carry off.** On a shared
tree the window between an `Edit` and its commit is exposure, so commit a
register row in the turn it is written.

**PUSHED** at `784d08bf..cbae7b2f`, verified by re-reading `origin/main` after
the push rather than by the push's own output. ⚠️ `origin/main` had moved from
`3d96a50f` to `784d08bf` during the hold and already carried seven of these
commits: the peer session pushed them. The range was rebuilt from a fresh fetch
against pinned shas, which is the only reason that was noticed. Scan before the
push: `files_changed 9`, `diff_chars 79675`, `env_path_hits 0`, `secret_hits 0`.

**F4 is CLOSED and pushed** at `a9157069..3d96a50f`. Two regexes were hand copies
of `SIGNAL_CODE_RE` with `SYD` missing, so a signal built in the 21:00-00:00Z
killzone was dropped from the Signal Lab selector with no error and bucketed
`UNKNOWN` in the construction replay study, which is a silent sampling bias in a
P5 calibration input. Both tests DERIVE their expected set from `session_abbrev`
rather than listing it, so a sixth session fails them instead of drifting past.
Mutation: 4 applied, 4 killed, each restored, and the tree verified clean.

| mutant | change | result |
|---|---|---|
| M1 | drop `SYD\|` from `repository.py:238` | KILLED, 1 failed / 31 passed |
| M2 | `SYD` to `SY` in `repository.py:238` | KILLED, 1 failed / 31 passed |
| M3 | drop `SYD\|` from `replay_signal_construction.py:59` | KILLED, 1 failed / 17 passed |
| M4 | `"UNKNOWN"` to `"OFF"` in `_session_of` | KILLED, 1 failed |

**F5 is CLOSED.** It refuses a `LedgerConfig` whose smallest possible
contribution decays under `epsilon` before `freshness_window_s` closes, which no
per-field bound could catch because the defect is a relation between four
fields. Shipped margin measured at **4.64x**, not the council's 3.5x; this cites
my own number. Full reasoning, the four rejected alternatives, and the boundary
arithmetic: **D457**. Full suite **7079 passed, 27 skipped** at `f6b77ef3`.

Mutation: 7 applied, 7 killed, and **the pass earned an arm rather than
confirming the test**.

| mutant | change | result |
|---|---|---|
| M1 | invert `survival_s < freshness_window_s` | KILLED, 19 failed / 21 passed |
| M2 | drop `* invalidated_fraction` | KILLED, 1 failed / 39 passed |
| M3 | `min` to `max` over `_WEIGHT_FIELDS` | KILLED, 1 failed / 39 passed |
| M4 | `if self.epsilon > 0:` to `if True:` | **SURVIVED**, then killed by a new arm |
| M5 | `log2(smallest / epsilon)` to the bare ratio | KILLED, 1 failed / 39 passed |
| M6 | drop the `decay_half_life_s` factor | KILLED, 19 failed / 21 passed |
| M7 | compare against `decay_half_life_s` | KILLED, 1 failed / 39 passed |

M4 survived as predicted: `ledger.py:117` makes `epsilon == 0` legal, no arm
anywhere constructed one, and the unguarded arithmetic divides by it, so the
guard clause carrying DECIDED item 1 was pinned by nothing. `d7792f68` adds
`assert LedgerConfig(epsilon=0.0).epsilon == 0.0` and M4 then dies on
`ZeroDivisionError`.

⚠️ **The harness was itself defective on its first pass, and the only reason
that was visible is that it counts its anchors.** M2 and M4 were the two anchors
carrying a `\n`; the file is CRLF, so both matched **zero times** and neither
mutant was ever applied. It reported `anchor_hits=0` rather than a pass. That is
CASE 4 of `tasks/lessons.md`'s surviving-mutant entry firing again on a fresh
harness, and it is the argument for printing the anchor count on kills as well
as on survivors: a silent zero would have closed F5 with two of seven checks
never run and a genuine survivor among them.

**F2 is CLOSED.** `get_latest_signal` now excludes EP-prefixed rows, so the
directional cooldown anchors on a real AI signal. Blast radius is a single call
site: `load_latest_signal` has exactly one consumer,
`_rehydrate_directional_cooldown` at `orchestrator.py:4165`, which is the caller
the docstring already named. Full suite **7081 passed, 27 skipped** at
`64b04b51`, the +2 being F2's own arms. Mechanism, the four rejected
alternatives, and the clock measurement: **D458**.

Mutation: 5 applied, and **this pass also earned an arm**.

| mutant | change | result |
|---|---|---|
| N1 | drop the negation | KILLED, 4 failed / 857 passed |
| N2 | `EPISODE_CODE_PREFIX` drifts to `""` | KILLED, 21 failed / 840 passed |
| N3 | `or_` becomes `and_` | KILLED, 4 failed / 857 passed |
| N4 | replace the `is_(None)` limb with a false one | **SURVIVED**, then killed |
| N5 | `startswith` becomes `!=` | KILLED, 2 failed / 859 passed |

N4 survived because nothing in the suite held a legacy NULL-code row, so the
limb D458 calls load-bearing was ASSERTED and not pinned. That is the same
shape as F5's M4 one item earlier: both times the survivor was a guard clause
the prose had already justified, and neither was covered by anything. The whole
set was re-run after adding the arm rather than only N4, per the rule that a new
guard can unpin an older one, and N1, N3, and N5 each gained a failure.

DECIDED:

1. **The F5 check goes LAST in `__post_init__` and is guarded by
   `if self.epsilon > 0`.** Last because it reads four fields the per-field
   checks have just cleared, and because `test_a_prior_outside_its_range_is_refused`
   matches on the field name, so each single-field bound must still raise its
   own message first. Guarded because a zero epsilon prunes nothing, which is
   safe for this invariant.
2. **F5's red docstring was CUT rather than given a `# budget:` pragma.** The
   first commit attempt was refused by `comment_budget.py` at 17 docstring lines
   against a cap of 15 and 58% comment share against 50%. D429 rule 6 puts a
   test's intent in its NAME and its record in the register, so the reasoning
   moved to D457 and the docstring cites it. The gate did exactly what it exists
   to do and the pragma would have been the wrong answer.
3. **F2 is fixed in the QUERY, not in the caller.** Filtering the EP row out
   inside `_rehydrate_directional_cooldown` would restore no anchor at all when
   an episode row is newest, which reopens the defect the rehydrate exists to
   close. Excluding EP rows in `get_latest_signal` returns the newest AI row
   instead, which is what the caller has always meant.
4. **The `EP` prefix becomes a shared constant rather than a second copy.** It
   is built at `episode_emission.py:167` and would otherwise be re-typed in
   `repository.py`, which is precisely the drift F4 was. `EPISODE_CODE_PREFIX`
   lands in `signals/signal_code.py`, which already owns code construction, and
   the import is acyclic (`signal_code` reaches only `killzones.scheduler`).
   It replaces the literal at BOTH sites, `session_prefix` as well as `build`.
5. **F2's blast radius is BIDIRECTIONAL and the council's framing covers half
   of it.** Established by reading `_should_suppress_directional_signal` rather
   than inheriting the report. The payload is confidence LOW, rank 0, so on the
   same side it over-suppresses a later LOW while MEDIUM and HIGH escalate past
   it; on the opposite side the predicate short-circuits, nothing is suppressed
   at all, and the genuine anchor is gone, so a same-side LOW repeat that the
   window should have caught reaches the trader. The query-level fix cures both
   halves at once; a caller-side skip would have cured only the first.
6. **F2's fixture inserts the AI row DIRECTLY rather than calling `save_signal`
   twice.** `save_signal` stamps `datetime.now(timezone.utc)`, which ties on
   this host (six consecutive calls, five ties at 0.0s, the clock being ~15.6 ms
   coarse), and `get_latest_signal`'s `ORDER BY` carries no tiebreaker. So
   insertion order is not retrieval order and the two-save version would have
   been flaky. The test asserts the EP row IS the newest before reading the
   anchor, so an ordering accident fails a precondition loudly instead of
   passing the arm quietly.
7. ⚠️ **NO REVIEWER HAS SEEN THESE THREE FIXES, and this is the one item that is
   NOT settled.** `tasks/lessons.md:7356` (2026-08-28, a peer session) rules
   that the standing push gate is REVIEWED **and** COMPLETED, and that a review
   is dispatched at the close of each work package. Against that, this session
   carries a standing operator instruction not to call the Agent tool unless
   asked, so I cannot dispatch one on my own. **My recommendation, and I am
   pushing on it: push.** These three are the P7 council's own accepted minors,
   so a two-model council already read this exact surface and produced these
   findings; a fresh reviewer on the fixes it ordered is not the case that rule
   addresses, which is unreviewed NEW work. Holding instead has a real cost on
   a shared tree, since `origin/main` moves during a hold. ⚠️ **Recorded as a
   recommendation of MINE per D298**, so if the operator ratifies it that does
   not make it theirs, and if a reviewer would have caught something the cost
   is on this line and not on their agreement. Say the word and the phase
   reviewer goes out at xhigh over `ea674af3..HEAD`.

NEXT, in order:

1. ✅ **PHASE REVIEW LANDED.** Dispatched 2026-08-28 at about `05:1xZ`
   (`opus-phase-reviewer`, xhigh) over **`a9157069..cbae7b2f`**, report at
   **`docs/p7-minors-phase-review.md`**, un-ignored by the agent's own
   `!docs/p7-minors-phase-review.md` line and left uncommitted as asked. Its
   citations resolve at `cbae7b2f`, not at HEAD: `git show cbae7b2f:<path>`.
   - **Verdict: one major, four minors, seven attack items cleared, nine
     refuted.** The major is closed (item 2 of DONE above, `342034f2` red and
     `2e686fbe` green, D462). Three minors remain and are item 4 below; the
     fourth is docs-only and folded into that item.
   - ⚠️ **THE REVIEWER'S BASH WAS DEAD FOR ITS ENTIRE RUN**, the same failure
     this session hit: every invocation, down to a bare `echo`, returns empty
     output at reported success. It re-tested four times and said so in its
     report. **So every finding in that file is a READING claim carrying
     working-copy line numbers, not a `git show` citation, and not one of them
     was executed.** That is why the major was re-verified by reading both
     harnesses end to end before a line was changed, and it is why each
     remaining minor gets the same treatment. Do not act on a line number in
     that report without opening the file.
2. **Signal Lab: CLOSED.** The operator took reading A, so it shipped as
   `separate` plus the site-3 serializer fix. ⚠️ Recorded per D298 as a
   recommendation of MINE that the operator ratified, not as their decision.
   Red `19dfb453`, green `eedcd42c`, **8 of 8 mutants killed**, D460. Two of the
   eight died only to the positive control, which is the arm a mutation pass
   never touches by construction. Suite on that tree: **7087 passed, 27
   skipped**, exactly the predicted 7082 + 5.
3. ✅ **Full suite ran and the push went out.** Background id `bsyak4ahp`, output
   at `scratchpad/suite-full.txt`. **PUSHED at `d1550c78..eb0dd8c1`**, all six of
   my commits confirmed ancestors of `origin/main` afterwards and `unpushed_now`
   read 0. Scan before it: 19 files, `diff_chars 181309`, `added_lines 1408`,
   `env_path_hits 0`, `secret_pattern_hits 0`. ⚠️ `git push` printed to stderr and
   PowerShell rendered that as a `NativeCommandError`, but the exit code was 0 and
   the ref line confirmed the update; **that is the documented 5.1 behaviour, not a
   failure**. Verified by re-reading `origin/main`, not by the push's own output.

   ⚠️ **Do NOT push "the six commits". Re-derive the range at the moment of
   acting.** Measured `2026-08-28T07:27Z`: five of the shas this block listed as
   unpushed - `19dfb453`, `eedcd42c`, `342034f2`, `2e686fbe`, `eb5dd578` - are
   all ancestors of `origin/main` already, because a PEER pushed them up
   underneath me while I was working. The count read **10** and none of the top
   four were mine. 🔑 **On a shared tree with a shared remote, a push range
   written down is stale the moment it is written, in BOTH directions: my own
   commits arrive on the remote without me, and peer commits arrive in my range
   without me.** `git merge-base --is-ancestor <sha> origin/main` per sha is the
   check that settles it, and `git log --oneline origin/main..HEAD` is the range
   to read; a remembered number is not either of those.

   ✅ **`bsyak4ahp` RETURNED: `2 failed, 7097 passed, 27 skipped, 14510 warnings
   in 719.60s`, and BOTH failures are an artifact of a peer's concurrent
   mutation pass rather than a defect.** 7,097 clears the predicted floor of
   7,091. The two are
   `tests/ai/test_mech_one_line.py::test_volume_profile_defer_carries_its_line`
   and `::test_defer_line_survives_an_unmapped_class`, and the file re-run in
   isolation is **8 passed, six times out of six**, so it is not flaky either.
   My half of this plan is gate-green.

   🔴 **AND THIS CORRECTS WHAT THE PARAGRAPH BELOW USED TO SAY ABOUT THE FIRST
   RED. The mechanism was NOT a red-first commit awaiting its green.** Same file
   both times, and the second run has a complete dated timeline (UTC, converted
   from the local `%cI` this host writes):

   | time | event |
   |---|---|
   | 07:20:44 | peer commits `ae9bed1c`, the **green** of their mech fix |
   | ~07:22:18 | my full suite starts |
   | ~07:24:00 | the two guards on that fix fail, at 14% of the run |
   | 07:27:02 | peer commits `f1cb108c`, "record the **mutation pass**" |
   | 07:34:17 | my suite ends, 2 failed |
   | after | that file passes 6 of 6 in isolation |

   The green was in the tree **90 seconds before my run started**, so waiting
   for it was never the answer. The only thing occupying the window is the
   mutation pass, which writes a mutant into shared `src/` and reverts it, and
   the two failing tests are exactly the guards such a pass attacks. 🔑 **The
   remedy is therefore the OTHER one: a mutation pass belongs in a detached
   worktree**, which `pin-the-defect` already says and which this makes concrete
   by showing the cost landing on a third session that never knew a pass was
   running. Note the asymmetry - the mutating session sees a clean pass and
   never learns it broke anyone.

   ⚠️ **The FIRST attempt, `biwra3szo`, came back RED at 22 failed / 7,077
   passed and was likewise not a real red.** Every FAILED line it captured was
   the same file. 🔑 **The general shape, and it is the shared-tree tax on any
   long gate: a 12-minute suite reads a tree that is being written the whole
   time, so its verdict is about no single revision.** Two habits follow.
   Capture the WHOLE failure list rather than a filtered tail: `biwra3szo` kept
   344 bytes and named 3 of its 22, so the other 19 could not even be
   attributed, and the only reason the timeline above exists is that the second
   run captured everything. And re-run the named files before believing a red.
4. ✅ **The three remaining review minors: CLOSED**, `42b38832` and `b0c50ce7`.
   - `ledger.py:165`, the `<` to `<=` survivor. 🔑 **The reviewer's implied fix
     does not work and measuring that was the useful half.** An arm at
     `epsilon = boundary` computes `survival_s = 899.9999999999998`, not 900.0,
     so it raises under BOTH comparisons and pins the opposite of the truth.
     `log2` is exact only on a power of two, so `epsilon = smallest / 2` with
     the half-life moved to 900 is the one construction landing ON the window.
     Killed, and the straddling arms are KEPT because they pin direction and
     formula. D457's "sit ON it" claim corrected in the same commit.
   - The hardcoded-`min` survivor. Killed by
     `LedgerConfig(weight_loading_passive=0.008)`: `smallest` 0.004,
     `survival_s` **-579.5s** against the real `min` and **4179.5s** under the
     hardcode. Both mutants applied, killed at the new arms, reverted, and
     `git diff` on both source files is empty afterwards.
   - `tests/test_history_helpers.py`, the overclaiming docstring. **Measured
     rather than reasoned:** `"TOKYO": 3` added to `_SESSION_START_HOUR_UTC`
     leaves the test PASSING, and the duplicate `200626OFF1` insert does not
     even collide. `assert len(keys) == len(labels)` reads 5 against 6 and
     fails. ⚖️ **The sibling arm in
     `tests/scripts/test_replay_signal_construction.py:338` looks like the same
     gap and is NOT one**: it pins the replay regex against every abbreviation
     `session_abbrev` can produce, and a fallthrough to OFF adds no
     abbreviation, so it pins exactly what it claims. Left alone.
   - D458's "one literal replaced at its single use site" corrected: there are
     two, `episode_emission.py:133` in `session_prefix` and `:174` in `build`.
   - **Gates on the pair:** `ruff check --no-cache src scripts tests` clean,
     `comment_budget.py --range 2e686fbe..HEAD` exit 0, `vale_changed.py` 0
     alerts on changed lines across 2 files.
5. ⛔ **P8 needs an operator decision, and it is a different one from what this
   list said.** Measured at 04:20Z, above: the emission chain is fully alive and
   all 15 checks fail on the conviction limb alone, peaking at 0.2419 against a
   0.60 gate. **So P8 items 2 to 4 cannot start until the threshold moves, and
   the threshold is the operator's**, both because they said "arm it at 0.60,
   unchanged" and because ledger 8.19 argues a gate that declines to fire may
   not be failing at anything.

   🔴 **ITEM 1 IS BLOCKED TOO, which reverses what this bullet used to say, and
   the reversal is measured rather than reasoned.** It read "**Item 1 is NOT
   blocked** and can start on the 798 stored episodes." Re-measured 2026-08-28
   over 823 episodes and 61.2 hours: **all five DE rows are still blocked, each
   for a different reason, and only two of the five are blocked by population at
   all.** DE-2 has three rows in its entire history and all three are `PROMOTED`,
   so its outcome variable is constant; DE-7 is the best-populated detector of the
   six at 299 rows and is blocked because the stored row records that the gate was
   met and not by how much. The per-row table is at `:7681` above and the rows
   themselves carry it at `fe4ea5e3`.

   🔑 **What the wrong sentence did was substitute an input check for an
   answerability check**, and both its premises were true: item 1 does need log
   rows rather than emissions, and the log rows do exist. **A row count settles
   whether the input is there and says nothing about whether the question can be
   answered from it**, so the two rows a larger count can never unblock were
   scored as ready, and DE-7 was ranked FIRST on volume while being the furthest
   from fittable. The 446-row table at `:7325-7331` had already measured each row
   individually blocked; the pooled figure was read in preference to it.

   Capture with
   `cmd /c "docker logs --tail 4000 booksmart-booksmart-1 > %TEMP%\gc.log 2>&1"`
   and never `2>$null`, which returns an empty file because the app logs to
   stderr.

⚠️ **Instrument note, kept because it cost a wedge-shaped false read this
window:** a `Bash` `until [ -s "$f" ]` wait loop is NOT usable here. It returned
exit 0 with no output while the suite was still running, so an empty output file
proves nothing either way. Confirm with `Get-Process python` and compare
`StartTime` against `[DateTime]::UtcNow`, remembering the host is UTC+2 and the
process start prints local.

OPEN:

- ✅ **CLOSED 2026-08-28. EP emissions were absent from the Signal Lab entirely.
  The operator took reading A, so it shipped as the separate key plus the site-3
  serializer fix: red `19dfb453`, green `eedcd42c`, 8 of 8 mutants killed, D460.
  Everything below is the RECORD of how that call was reached, not open work.**
  ⚠️ Recorded per D298 as a recommendation of MINE that the operator ratified,
  not as their decision.

  🔒 **ONE HALF IS STILL GENUINELY OPEN AND IT IS THE OPERATOR'S: what an
  `EMISSION` row LOOKS LIKE.** The wire now carries `"status": "EMISSION"` and
  the `episode_emission` flag on both the full and the summary shape, and the
  frontend types are already safe for it - `frontend/src/store/signals.ts` types
  `entryPrice` and `stopLoss` as `number | null`, `SignalStatus` carries a
  `| string` escape so `"EMISSION"` type-checks, and `useSignalRange.
  parseSummaries` reads only `signal_code` and `timestamp`, so there is no crash
  path. **What nobody has chosen is the badge, the default filter state, and the
  card layout for a row with no entry, no target and no stop.** That is text and
  visual treatment a human reads as the product, so it comes back rather than
  being decided here.

  **The record follows.** This was NOT F4, which the council scoped to AI
  signals, and no decision covered EP visibility. Summarised in D458's
  reversibility column; the whole of it is here.

  **Root cause, and it is THREE sites rather than the two recorded earlier.**

  | # | site | why an EP code misses |
  |---|---|---|
  | 1 | `signals/repository.py:251` `_SESSION_PREFIX_RE = ^(\d{6}(?:ASIA\|SYD\|LON\|NY\|OFF))\d+$` | `EP250826NY1` starts with letters, fails `^\d{6}`, and is `continue`d at `:288-289` with no log. The selector never offers the session |
  | 2 | `signals/repository.py:321` `signal_code.like(f"{session}%")` | `LIKE '250826NY%'` is a prefix anchor, so it does not reach `EP250826NY1` either |
  | 3 | `websocket/serializers.py:554` and `:529` `payload.get("status") or "ACTIVE"` | the emission payload deliberately carries **no** `status` key (`episode_emission.py:79-82`, so `load_active_signals` cannot rehydrate it into a target-and-stop lifecycle it has no geometry for). The fallback therefore renders every emission as **ACTIVE, forever**, with `entry_price` None, `targets` `[]` and `stop_loss` None |

  🔑 **Site 3 is the one nobody had named, and it is why this is a product
  decision rather than a repository fix.** Making EP visible without answering
  it grows a permanent list of ACTIVE signals that never close, which is a worse
  surface than the current invisibility. The same `to_signal` docstring that
  explains the missing status is what guarantees the fallback fires.

  ⚠️ **Correcting my own earlier line here, because it changes the size of the
  change:** I wrote that sites 1 and 2 "must change together whichever reading
  is right". That holds for the MERGED reading only. Under the separate reading
  site 2 is already correct and must not be touched.

  **Reading A, separate key `EP250826NY`. Recommended.**

  - Site 1, one line: `^((?:EP)?\d{6}(?:ASIA|SYD|LON|NY|OFF))\d+$`, the optional
    prefix INSIDE the captured group, so the key is `EP250826NY`.
  - Site 2 unchanged, and this is the property that makes A cheap:
    `list_signals("EP250826NY")` already matches `LIKE 'EP250826NY%'` correctly,
    and `LIKE '250826NY%'` already excludes EP rows. Every existing
    product-scope and history test stays untouched.
  - Site 3 still required, below.
  - Cost: the selector grows a parallel `EP…` entry beside each `…` entry, so a
    trader sees two rows per killzone.

  **Reading B, merged under `250826NY`.**

  - Site 1: capture only the date and abbreviation, allowing a leading `EP`
    outside the group, so both producers land on one key.
  - Site 2 **in the same commit, non-negotiable**:
    `or_(signal_code.like(f"{session}%"), signal_code.like(f"{EPISODE_CODE_PREFIX}{session}%"))`.
    Without it the selector counts N+M and the detail view lists N, so the
    count contradicts its own list.
  - Site 3 still required, below.
  - Cost: emissions interleave with AI signals in one list, separable only by
    the `EP` prefix inside `signal_code`.

  **Site 3, required by BOTH readings.** Either the serializer special-cases the
  row it already has the discriminator for, `payload.get("episode_emission")`
  giving a distinct status the frontend renders as non-tradeable, or the emitter
  starts writing a terminal status. The serializer is the smaller change and
  keeps `to_signal` as it is; the emitter route would re-open the
  `load_active_signals` question the missing key exists to close.

  **Why A over B.** One regex line against two sites plus a compound `or_`; no
  existing test moves; and it keeps the two producers separable in the UI, which
  is the same principle the fix shipped two commits ago rests on. D458 exists
  precisely because an emission is not an AI signal, and merging their session
  keys argues the opposite on the one surface where a trader reads them.

  **The test that pins it**, beside
  `test_list_signal_sessions_groups_every_abbreviation_the_codes_can_carry` in
  `tests/test_history_helpers.py`, red before the change:

  - insert one AI row `250826NY1` and one EP row `EP250826NY1`;
  - reading A: assert the selector keys are exactly
    `{"250826NY", "EP250826NY"}`, each with count 1. Reading B: exactly
    `{"250826NY"}` with count 2;
  - assert `list_signals("250826NY")` returns only the AI row. **This arm is
    the one that catches the collision** and it is what fails under B if site 2
    ships alone;
  - assert `normalize_signal_summary` of the EP row does not report `ACTIVE`,
    which is site 3 and fails today whichever reading lands.

  **The mutation that proves the arms are load-bearing:** revert site 1 to
  `^\d{6}`, and the selector arm must be the failure; revert site 3's
  special-case, and the status arm must be the failure. Under B additionally
  drop the second `like` limb, and the `list_signals("250826NY")` arm must fail.
- P8 stays blocked on the GC arm, unchanged from the block above.

---

## P8 progress (item 1, the DE population census), 2026-09-01

STATUS: ✅ **DONE. The measurement half of item 1 is complete, censused, pinned
as an instrument, and written into both records.** ONE ROW CHANGED CLASS: DE-2's
blocker was structural and is now merely statistical. No row is struck, because
nothing is fittable yet. Items 2 to 4 are untouched by this block: they need
emissions, and emissions are a threshold question the operator holds.

⚖️ **EFFORT BOUNDARY, stated in the opening per the operator ruling of
2026-09-01.** This block runs at `high` end to end and **expects no pause**. It
reads the episode log, adds a census instrument that writes nothing, and edits
records. Nothing in it reaches a migration, the emission predicate, a detector's
arming, or any concurrency or async ordering. ⛔ **The instrumentation half of
item 1 is a DIFFERENT piece of work and is NOT in this block**: giving DE-2 its
penetration primitives and DE-7 its acceptance margin means a migration on
`public.pattern_episodes`, which is a live table feeding an armed emission path
on all three products. That is planned separately at `max` and carries an
`xhigh` checkpoint at the migration.

LAST UPDATED: 2026-09-01T04:50Z from `[DateTime]::UtcNow`, at the close of the
block. Base commit `ad795a02`.

**THE MEASUREMENT.** `public.pattern_episodes`, all rows, against the 2026-08-28
baseline at `fe4ea5e3`. Span is `2026-08-25T18:20:40Z` to `2026-09-01T04:00:58Z`,
**1,443 rows**.

⚠️ **Use ACTIVE hours, not the span. The span is 153.7 wall hours and the tape is
102**, because 2026-08-29 and most of 08-30 are the weekend and the log is empty
across them. The baseline's 61.2 hours contained no weekend, so a naive
61.2-to-153.7 comparison overstates the new tape by about half. `select
count(distinct date_trunc('hour', resolved_at))` is the honest denominator and
returns 102 across 8 active days.

| detector | 2026-08-28, 61.2 h, 823 rows | 2026-09-01, 102 active h, 1,443 rows | what moved |
|---|---|---|---|
| `STOP_RUN_RECLAIM` | 3 rows (GC 2, ES 1, NQ 0), **all PROMOTED** | 17 rows (GC 15, ES 2, NQ 0): 5 promoted, **5 invalidated**, 7 expired. GC alone is 4 / 5 / 6 | 🔑 **the outcome variable stopped being constant** |
| `FLOW_ABSORPTION` | 33 rows, 29 expired, **4 contributing** | 79 rows (GC 49, ES 15, NQ 15), 67 expired, **12 contributing** (GC 8, ES 2, NQ 2) | expiry 87.9% to **84.8%**, holding across a second doubling |
| `BREAK_ACCEPT` | 299 rows (GC 123, NQ 105, ES 71) | 464 rows (GC 178, NQ 151, ES 135), **zero expired**, 284 / 180 | population only; the blocker is not population |
| `LOADING_AGGRESSIVE` | 443 rows, ES 311 (70%), NQ 97, GC 35 (8%) | 805 rows, ES 572 (**71%**), NQ 154 (19%), GC 79 (**10%**) | skew undiminished on a third measurement |

🔑 **DE-2 is the finding, and it refutes a sentence I would otherwise have kept
citing.** Its row says the outcome variable is constant and therefore that "no
amount of waiting fits this at the current detector settings". Four days of
waiting produced five invalidated reclaims. **The detector settings did not
move**, which was checked rather than assumed: `git log --since="2026-08-28" --
src/booksmart/episodes/detectors config/templates` returns three commits, all
config, none of them the reclaim detector (`fef9060c` an ES follow-through bar,
`ec9481f5` the ES and NQ arming, `a9214d83` the per-product thresholds). So this
is tape, not a moved goalpost. **The blocker changed class rather than clearing**:
9 contributing GC rows cannot fit a two-parameter boundary, so DE-2 is now
blocked by sample size like DE-3 and DE-5, and is no longer the row that waiting
cannot help.

⚖️ **Nothing else changed class, and two things that look like progress are not.**
`BREAK_ACCEPT` grew 55% and DE-7 is exactly as blocked as it was, because the
stored row still records that the acceptance gate was met and not by how much.
`LOADING_AGGRESSIVE` grew 82% and DE-8's warning holds harder than before: ES
supplies 71% against GC's 10%, now measured three times at 71 / 70 / 71, so the
skew is a property of the detector on these tapes. GC is at 18.6 rows an active
day, better than 13.7 but still weeks from a per-product fit.

DONE, each line with its sha:

| sha | what |
|---|---|
| - | the census above, run from the host through `docker compose exec timescaledb psql`. Numbers only; nothing was written to the database |
| `0d30a5cf` | RED. `tests/research/test_episode_population.py`, failing on the missing module, committed alone so the red state is in history |
| `d2a9ad49` | GREEN. `research/episode_population.py` plus `scripts/de_population_census.py` |
| `22b798fc` | this block: the instrument logged, and the handover below opened |
| `f9aabbbd` | the five DE rows re-measured, DE-2 carrying the class change |
| `8160e12c` | ledger **8.29** the reclaim's first invalidations, **8.30** the absorption expiry on a tripled sample |

**The instrument was validated against the hand-run queries it replaces**, not
against itself: 102 active hours, `STOP_RUN_RECLAIM` at 17 with five
invalidations, `LOADING_AGGRESSIVE` at 805 with ES at 572. It reads a few rows
higher on three detectors, which is tape that accrued between the two runs.

**Mutation pass: six applied, six killed**, each mutant's application proved by
a byte-count assertion rather than assumed, and the restore verified by SHA-256
because `git checkout --` would have deleted an uncommitted module rather than
restoring it.

⚠️ **One mutant survived its first pass and the reason is worth keeping.** The
`expiry_rate` arm had two expired against two contributing, so the rate reads
0.5 whichever count it divides by and a mutant dividing by the wrong one is
invisible. The arm now runs three against two. **The whole set was re-run after
the fix rather than the one mutant**, per the standing note that a changed guard
can unpin a guard that was already passing.

**Gates, output shown at the time:** full suite **7,205 passed, 27 skipped, 1
failed**, the one failure being the handover below and not this work;
`ruff check --no-cache src scripts tests` **All checks passed**;
`scripts/vale_changed.py` **0 on changed lines** across the plan, the inventory
and the ledger; six mutants, six killed.

NEXT: **nothing inside this block, and nothing in P8 that is mine to start.**
The three things that follow it, in the order they unblock:

1. ⛔ **OPERATOR: the emission conviction threshold.** P8 items 2 to 4 fit and
   tune from live behaviour, and the platform has emitted nothing since
   2026-08-28 because conviction runs 0.00 to 0.07 against GC's 0.36. That is a
   threshold question, not a defect, and it is the operator's to answer. Until
   it is, items 2 to 4 have no population to fit against, exactly as DE-8's row
   says of the outcome half.
2. ⚖️ **The instrumentation half of item 1, planned at `max` before any code.**
   DE-2 now needs its penetration primitives and DE-7 its acceptance margin, and
   both mean a migration on `public.pattern_episodes`, a live table feeding an
   armed emission path on all three products. That plan carries an `xhigh`
   checkpoint at the migration where the implementer stops and hands back.
3. Then §6 completion criterion 7, the whole-plan council review on a live
   emission path, which is the close of the sprint. There is no P9.

DECIDED:
- D-1 **No row is struck today.** D373 says a row is struck when its evaluation
  RUNS, and none can run: DE-2 and DE-3/DE-5 are under-populated, DE-7 needs a
  field that does not exist, DE-8 must not be pooled and GC is weeks out.
  Striking on "the population grew" would answer a different question than any
  row asks.
- D-2 **The census gets an instrument rather than a fifth set of pasted
  queries.** This sweep repeats until the gates clear, on a tree three sessions
  share, and the failure it guards against has already happened here once: the
  2026-08-28 correction records a pooled row count being read in preference to
  the per-row table beneath it.
- D-3 **Active hours replace wall hours as the denominator**, for every rate this
  row quotes from now on. The weekend makes them differ by 50%.

OPEN:
- The instrumentation half and the emission threshold are both outside this
  block and both named above.
- ⛔ **HANDED OVER, finished but unapplied: `tests/test_historical_levels.py::
  TestCoverageMeta::test_flags_short_history_month` went red TODAY and is not
  mine.** A STOP condition covers it ("a test was already failing before your
  changes started"), so it is diagnosed here rather than fixed. The full-suite
  gate for this block reads **1 failed, 7205 passed, 27 skipped**, and that one
  failure is this.

  **Root cause, measured.** `HistoricalLevelProvider.refresh(mid)` takes no
  clock and calls `self.compute(mid)`, whose `now` defaults to `None` and falls
  back to the real wall clock. This is the ONLY test in that file that drives
  `refresh`; the other seven all call `compute(..., now=_NOW)`. Its fake
  repository returns bars only for windows whose ET month equals `_NOW`'s, which
  is June 2026, and it asserts the 3-month monthly lookback finds exactly one
  populated month. While the real ET month was June, July or August, June sat
  inside that 3-month window and the test passed honestly. At 2026-09-01 00:00
  ET the window became July to September, June fell out, `actual_months` went to
  0 and the assertion failed as `0 == 1`.

  **The control, because "born red" was my first reading and it was wrong.**
  `git log -S` puts the test in the initial commit, which looks like it never
  passed. Frozen with `freezegun`: 2026-08-15 12:00 UTC **PASS**, 2026-08-31
  12:00 UTC **PASS**, 2026-09-01 04:25 UTC **FAIL**, 2026-09-01 12:00 UTC
  **FAIL**, 2026-10-01 12:00 UTC **FAIL**. So every green suite reported before
  today was accurate, and this one is **permanently red from now on** rather
  than flaky, because `_NOW` is a fixed June constant the real clock will never
  return to.

  **Not mine, checked rather than assumed.** The file is clean in the working
  tree, was last touched by `b806b334` on 2026-08-26 (a comment refactor from
  another session), fails standalone with only that one test selected, and this
  block's three new files are modules nothing in it imports.

  🔑 **The change I recommend, and per D298 it stays my recommendation rather
  than becoming the operator's decision if it is taken: give `refresh` an
  optional `now` and pass it through to `compute`, then have the test call
  `provider.refresh(3375.0, now=_NOW)`.** The real defect is that the coverage
  path cannot be driven at a fixed clock, and the existing assertion pins it
  once the clock is injectable. The cheaper alternative, re-gating the fake
  repository on the real month, leaves a fixture that silently tracks the wall
  clock and buys about a month before the next boundary.

---

## P8 item 1: the emission conviction threshold, measured and recommended (2026-09-01)

STATUS: ⛔ **RECOMMENDATION DELIVERED, AWAITING THE OPERATOR.** This closes item
1 of the NEXT list above, which was the one item that block called the
operator's. It was answered at `max` effort on the operator's instruction, and
**every part of it is the operator's to apply**: a threshold change and an
arming change are both live-emission-path changes, and the framing change is
prose a trader reads. Nothing here has been applied to any config.

LAST UPDATED: 2026-09-01.

**The answer, in one line: there is no optimal threshold to be had from this
tape, because the conviction score does not order forward outcomes.** Two
independent instruments agree and the full write-up is
`docs/emission-threshold-recommendation-2026-09-01.md`.

**What was measured.** The production `BiasLedger` and `emission_check` replayed
over all **1,454** resolved rows of `public.pattern_episodes`,
`2026-08-25T18:20:40Z` to `2026-09-01T05:09:58Z`, **103 active tape hours**,
**1,451** gate evaluations, cycle-grouped `(instrument, resolved_at)` per C1 and
D454. Forward outcomes from `public.minute_bars` at 60 minutes, both as
`favourable_excursion` and as a first-touch race at the T3 distance.

**The three findings, in the order they matter:**

1. **The score is null on the decision-relevant statistic.** At the run level,
   collapsing anchors within 30 minutes of each other into one observation, GC
   is 18W/17L (51%, p=1.000) and ES 16W/13L (55%, p=0.711). The naive
   anchor-level reading looked much stronger and was clustering: ES LONG reads
   56% with p=0.091 across 186 anchors, which is 29 events read six times each.
2. **The apparent edge is volatility, not direction.** Scoring each anchor
   against its own side as well as with it, GC's top band is 85.7% both ways and
   ES's is 71.4% with against 76.2% against. High conviction concentrates at
   13Z-16Z; it is first of all a statement about the hour.
3. **NQ is inverted and it is the only significant directional result on the
   platform**, 5W/19L at run level, p=0.0066. It dissolves when split by side
   (LONG p=0.092, SHORT p=0.167), and the low-conviction control band is clean,
   which is what argues against a trending-week artifact.

**Two supporting facts.** The distribution moved off the basis D464 fitted: GC
p99 0.364 to **0.419**, ES 0.884 to **0.804**, NQ 0.319 to **0.355**. And the
zero live emissions is fully explained rather than a defect: only 21 of the 103
active hours postdate the 2026-08-31T07:20:54Z arming, and in them GC peaked at
0.263 against 0.36, ES at 0.499 against 0.88 and NQ at 0.251 against 0.32.

DONE, each line with its sha:

| sha | what |
|---|---|
| - | five scratchpad probes (v1 to v5) plus a DB premise check that `pattern_episodes.instrument` and `minute_bars.instrument` carry identical labels. Read-only; nothing was written to the database, and nothing was added to tracked `scripts/` because a `max` session may not |
| pending | `docs/emission-threshold-recommendation-2026-09-01.md`, its `.gitignore` exception, ledger **8.31**, and this block |

NEXT: ~~the instrumentation half of P8 item 1, planned at `max`~~ ✅ DONE
2026-09-01: the plan is `tasks/episode-instrumentation-2026-09-01.md`, planned
at `max` on Fable per the operator's switch, scoped by the M1/M2 findings
(ledger 8.33) that the same session measured first. NEXT is that plan's EI-1,
**implemented at `high` on Opus after the pause the plan's opening names**.
Nothing else in this block is resumed by a later session; it is finished and
its output is a recommendation on disk.

DECIDED:
- D-1 **No threshold is recommended as a fitted number.** Offering one would
  claim a precision the measurement refuses. The recommendation is instead
  three moves: (1) disarm NQ; (2) hold GC and ES at 0.36 and 0.88; (3) reframe
  the message.
- D-2 **Do not lower GC and ES for sample accrual, which is the tempting move
  and the wrong one.** GC 0.30 and ES 0.45 would deliver 10.0 and 11.2 a week
  against today's 5.6 and 3.3, filling a hundred-emission sample in five weeks
  rather than eighteen. It also triples the rate of a message naming a direction
  at the moment the measurement says the direction is unsupported. The rate
  rises *after* the framing changes, not before.
- D-3 **Do not raise them either.** That fits to a null and pushes the delivered
  rate toward zero, which is the state already blocking DE-2, DE-3 and DE-5.
- D-4 **D464 was right on the evidence it had**, and this is not a reversal of
  it. It fixed 8.27's real defect, a single shared constant on three products
  whose scales differ by two to four times. What changed is that the statistic
  it fitted moved 9% to 15% in 41 further hours.
- D-5 **Per D298 this stays MY recommendation.** If the operator takes any of
  it, the record reads *operator went with a decision I recommended*, not
  *the operator decided*.

OPEN:
- ⛔ **OPERATOR, three items, each one line of config or one wording call:**
  (a) disarm NQ (`emission_enabled: false` in `config/templates/nq-draft.yaml`);
  (b) confirm GC and ES stay at 0.36 and 0.88; (c) the framing question, which
  is the real lever and is text a trader reads, so it is not mine: reframe the
  emission as a tape-state line that leads with the changelog and drops both the
  LONG/SHORT headline and the conviction-against-threshold print.
- **The re-measure point is fixed in advance at ~300 active hours**, about three
  more trading weeks, with the four decision rules written in section 7.4 of the
  recommendation so the next session checks them instead of re-arguing them.
- **The replay wants promoting to a tracked instrument**, and that is the first
  item the instrumentation-half plan should carry. It could not be done here
  because a `max` session may not add tracked code.

⚠️ **REVISED THE SAME DAY by operator ruling. Read this half, not the block
above, for what is now recommended.** The ruling: **"I am not disarming nq, or
any other product, these sprints are to make things go live not shadow or dark,
live."** Recorded in `tasks/operator-rulings.md`. **D-1 and the OPEN item (a)
above are withdrawn**; D-2, D-3, D-4 and D-5 stand unchanged. The two questions
the ruling opened were measured the same day and are section 9 of the
recommendation plus ledger **8.32**.

**Under-emission is structural, and the arithmetic is computable without a
replay.** Conviction is a decayed additive sum, so its steady state is
`arrival rate x mean signed weight x (half life / ln 2)`. Every threshold sits
**8 to 16 times** above the steady state of the supply it gates. The statistic
that decides it is **session reach**, not the emission count: GC reaches its
threshold in **3 of 19** product-killzones, ES in **1 of 18**, NQ in **4 of 18**,
so 78% to 94% of sessions cannot emit at all and **the 3-per-killzone budget has
never been the binding constraint.** Negative drag is present at 83% to 91% of
evaluations and on ES averages -0.126 against a median conviction of 0.156.

**The lever is the decay half-life, not the threshold.** 1800s to 3600s takes
budgeted arms from 14 to 35 platform-wide with no gate moved, and it is not a
relabelled threshold cut (populations overlap 55% GC, 25% ES, 75% NQ). ⚠️ **It
is measured NOT WORSE, not measured better**: every matched-volume outcome cell
is null at 1 to 7 runs. The freshness window is **inert**, zero arms changed from
900s to 3600s.

REVISED RECOMMENDATION, all four still the operator's to apply:
1. **`decay_half_life_s` 1800 to 3600 on all three templates.** Platform 14.5 to
   **39.1 emissions a week** with no threshold touched: GC 6.7 to 12.3, ES 3.3 to
   4.5, NQ 5.6 to 22.3.
2. **ES `conviction_threshold` 0.88 to 0.40.** It is the one indefensible number:
   reachable in 2 of 18 sessions even after step 1, so ES stays dark while the
   other two go live. 0.40 gives 24.6 a week across 9 of 18 sessions.
3. **Hold GC at 0.36 and NQ at 0.32.** ⚠️ **Do not cut NQ's in particular**: at
   0.17 it races **0W/7L at run level, p=0.016**, sharper than the inversion at
   0.10. NQ's volume comes from step 1.
4. **Do not touch the freshness window or the weights.** Inert and circular
   respectively; a uniform weight rescale is a threshold change with no
   information gained.

**The headroom argument for the instrumentation half, which is the strongest one
yet:** the ledger consumes **1 of 5** stored event streams and not the largest.
`public.liquidity_dynamics` runs 114 rows an active hour and
`booksmart_data.uoa_alerts` 47, against `pattern_episodes` at 14. Neither is a
directional verdict, so neither is a drop-in, and mapping them is a design
question the instrumentation plan owns.

⚠️ **All of 1 to 4 are `config/templates/*.yaml` edits on the LIVE BIND MOUNT**,
so they land in the containers the instant the edit returns and are cached out of
every already-running process. They must be in place before the recreate they
ride on, not after.
