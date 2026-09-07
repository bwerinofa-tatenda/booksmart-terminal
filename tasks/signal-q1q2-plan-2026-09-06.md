# Signal sprint Q1/Q2 implementation plan (2026-09-06)

```
STATUS: COMPLETE AND DEPLOYED. All nine commits landed on main in the planned
        order: W0, P1, R1, G1, R2, G2, R3, G3, W1, ending at 7f3908ca. A
        two-model blind council then reviewed that range and its fix leg
        landed on top; that record is docs/signal-review/2026-09-06/, and the
        fix leg's own report is build-fix-report.md in the same directory.
        The PLAN itself was complete and locked before the build started;
        every section below is on disk: Goal & success criteria, Premises,
        Working notes (N1-N9 plus the ruled-out list), Decisions (C1-C32),
        Steps (S0-S10, nine commits) and Risks / escalation. Nothing below
        this block is a placeholder.
        S10, the deploy, RAN and was not this session's to run. A peer session
        shipped a9698f44-dirty at 2026-09-07T06:28:59Z on operator instruction,
        recorded as D527, overruling a recommendation of mine to hold until
        Tuesday. It carried the fix leg's be696087 as well as this build, and
        alembic moved 0044 to 0045, so atr_reason now exists on both
        booksmart_data.signal_attempts and staging_signal_attempts.
LAST UPDATED: 2026-09-07T18:38Z (host clock is UTC+2; this is [DateTime]::UtcNow).
        This line and the STATUS above were stale for twelve hours: STATUS read
        "COMPLETE, NOT DEPLOYED" and warned that the stale STOP_HIT was live and
        atr_reason was written nowhere, and both had been closed by the 06:28:59Z
        deploy. The correction is dated rather than silent, because a progress
        log that outlives its own accuracy is the exact failure the log rule
        exists to prevent, and it went stale here in the direction that reads as
        work outstanding when the work had shipped.
        ⚠️ A stamp this line carried earlier, 18:20Z, was AHEAD of the clock,
        as was the 18:05Z before it: [DateTime]::UtcNow read 17:50:23Z while
        writing S5, with local time 19:50:23+02:00. Do not order the steps by
        these stamps; order them by the shas.
DONE:
  S0 preflight, no commit.
    - Bash EXECUTES on this host. Side-effect probe per S0 step 1: Bash wrote
      bashprobe.txt into the scratchpad, PowerShell Test-Path found it. So a
      green gate from Bash is not a false clean.
    - Baseline suite GREEN: "7732 passed, 1 skipped, 26 deselected, 242
      warnings in 202.83s (0:03:22)", exit 0, run as
      $env:PYTHONPATH="src"; python -m pytest tests -q -p no:cacheprovider.
      ZERO baseline failures, so no failure id is inherited and every failure
      from here is mine. The STOP condition on a red baseline does not fire.
    - Baseline ruff GREEN: python -m ruff check --no-cache src scripts tests
      returned "All checks passed!", exit 0.
    - git status --short: the other sessions hold frontend heatmap TypeScript
      files, several staged docs and archives, and two untracked files under
      docs/ai-prompt-refresh/2026-09-06/. No commit here goes near any of them.
  S1 W0  36b1da77  docs(inventory): allocate D519 and D520 for the Q1/Q2 build
    - D519 is item 1 (Q2/O2, terminal status), D520 is item 2 (Q1/O1, ATR
      reason). D518 was the highest at the grep, taken seconds before the edit.
    - git show --stat names exactly docs/work-inventory.md, 2 insertions.
    - python scripts/vale_changed.py: two Google.OxfordComma alerts on the new
      rows, both fixed before the commit. The remaining 72 alerts are in
      another session's untracked docs/ai-prompt-refresh/ files and are not
      mine to touch.
  S2 P1  aed11688  refactor(signals): extract the unhit-target predicate
    - All FOUR required verifies pass. Full suite 7732 passed, 1 skipped,
      26 deselected, identical to the S0 baseline. git show --stat names
      exactly one file (src/booksmart/ai/orchestrator.py, 10 insertions,
      8 deletions). git diff HEAD^ HEAD -- tests/ is EMPTY, 0 lines.
      Uncached ruff clean.
    - Behaviour-preservation was established BEFORE the empty-diff was read as
      evidence, per D497: the two expressions at the old :1138-1141 and
      :1195-1198 were read side by side and are character-identical, and the
      helper is that expression verbatim with the isinstance guard intact.
    - RESULT: no change detector found in this neighbourhood.
  S3 R1  b81655a6  test(signals): pin the terminal status on a full ladder
    - Four failing tests in tests/ai/test_orchestrator_lifecycle.py, committed
      alone so the red state is in git history. Red run:
      "4 failed, 20 passed in 11.28s", exactly the four new ones.
      * test_a_fully_hit_ladder_closes_in_the_same_pass
        AssertionError: assert 'ACTIVE' == 'CLOSED'
      * test_a_closed_signal_does_not_publish_a_later_stop_hit
        AssertionError: assert [SignalUpdate...fidence=None)] == []
        (the stale STOP_HIT, which is the defect itself)
      * test_a_closed_signal_is_not_rehydrated
        AssertionError: assert 1 == 0
      * test_a_rehydrated_complete_ladder_is_closed_and_persisted
        AssertionError: assert 1 == 0
    - No new assert reads a private attribute (C30). The two controls,
      test_long_target_hit_publishes_with_index_and_sets_hit and
      test_signal_without_targets_or_stop_skipped_silently, were NOT edited.
  S4 G1  4af71ce2  fix(signals): close a signal whose ladder has no unhit target
    - Three lines in check_signal_levels plus the one-line comment correction
      at core/types.py:854. Nothing else: no SignalUpdated, no
      observe_terminal, no new UpdateType.
    - Full suite 7737 passed, 1 skipped, 26 deselected. Uncached ruff clean.
      ⚠️ The baseline denominator MOVED under this run and it is not mine:
      another session landed 228d43cb "fix(heatmap): take no denominator from
      a bookless column" between the G1 suite run and the mutation pass, which
      adds one heatmap test. So 7732 baseline plus my 4 plus their 1 is 7737,
      and the earlier 7736 reading was taken before their commit. Re-derive
      the denominator rather than quoting either number.
    - MUTATION PASS, six mutants, each applied, run, and reverted by Edit
      rather than by git checkout, because the fix was uncommitted and a
      checkout would have deleted it:
      | mutant | result |
      | drop "targets and " | KILLED by exactly
        test_signal_without_targets_or_stop_skipped_silently, 1 failed |
      | drop the "not" | KILLED, 7 failed, including the named control
        test_long_target_hit_publishes_with_index_and_sets_hit |
      | drop "mutated = True" | KILLED by exactly
        test_a_rehydrated_complete_ladder_is_closed_and_persisted, 1 failed,
        which confirms the plan's claim that it is the ONLY arm that can see
        this one, since no target flips in the closing pass |
      | "CLOSED" to "ACTIVE" | KILLED, 4 failed, including the named
        test_a_fully_hit_ladder_closes_in_the_same_pass |
      | move the branch below the "if mutated:" persist | KILLED, 2 failed,
        including the named test_a_closed_signal_is_not_rehydrated |
      | drop "isinstance(t, dict)" from _has_unhit_target | SURVIVED the
        WHOLE suite, 7737 passed. Expected and not a defect in this change,
        per S4's own note: a non-dict target aborts the per-signal body one
        line earlier at target.get("hit"), so the guard is unreachable from
        check_signal_levels. It survives from the other two call sites too,
        so it is a PRE-EXISTING UNTESTED GUARD, recorded in D519, and NO arm
        is added for it: that would be new coverage for old behaviour on a
        path this change did not alter. |
  S5 R2  588ccaf7  test(geometry): pin the reason an ATR read is absent
    - One helper and nine tests appended to
      tests/signals/test_minute_bar_atr_sources.py, no source file touched.
      Every reason is asserted as a STRING LITERAL, per that file's own
      docstring rule at :25-27, so renaming a constant to the wrong word
      still fails.
    - Red run, the whole file down at collection, which is the expected shape
      for a new API:
      "ImportError: cannot import name 'ATR_REASONS' from
       booksmart.signals.geometry", 1 error in 0.62s, exit 2.
    - Uncached ruff clean over src, scripts and tests.
    - The three arms that have to sit on a boundary do:
      * GAP holds EXACTLY ATR_PERIOD + 1 buckets, built from 16 slots with
        slot 5 missing, so the ">=" to ">" mutant flips it to THIN.
      * STALE carries the tolerant control, so a None from insufficiency
        cannot satisfy it.
      * The delegate test asserts "is not None" on the healthy arm before
        comparing, so an all-None pair cannot pass it vacuously.
  S6 G2  1c266c20  feat(geometry): record why the ATR is absent
    - src/booksmart/signals/geometry.py only, 78 insertions, 12 deletions.
      Nine constants plus ATR_REASONS beside STOP_SOURCE_*, the frozen slotted
      ATRReading, atr_reading_from_minute_bars, and MinuteBarATR.atr_reading
      holding what atr_points held. Both old entry points are now one-line
      delegates returning .points, and atr_points keeps its docstring verbatim.
    - RESILIENCE: NO pre-existing test needed an edit. All 28 tests in
      tests/signals/test_minute_bar_atr_sources.py and
      tests/signals/test_geometry_atr.py pass untouched, which is the check S6
      names as the proof that the delegation is behaviour-preserving.
    - Full suite 7746 passed, 1 skipped, 26 deselected, in 188.80s. The delta
      from the last measured state, the 7737 at the S4 mutation pass, is
      exactly the nine tests added at S5. Uncached ruff clean.
    - MUTATION PASS, seven mutants, each applied, run, and reverted by Edit
      rather than by git checkout, because the fix was uncommitted:
      | mutant | result |
      | swap ATR_GAP and ATR_THIN in the classifier | KILLED by exactly the
        two named tests, test_too_few_buckets_report_thin and
        test_a_hole_in_a_sufficient_window_reports_gap, 2 failed |
      | len(buckets) >= period + 1 weakened to > | KILLED by exactly
        test_a_hole_in_a_sufficient_window_reports_gap, 1 failed, reason read
        THIN. This is what the boundary construction buys |
      | staleness branch deleted | KILLED, 3 failed, the named
        test_a_stale_live_tape_reports_stale_and_not_thin plus the two
        pre-existing staleness tests |
      | ATR_NO_BARS returned where ATR_NO_SERIES is | KILLED by exactly
        test_an_empty_series_reports_no_series, 1 failed |
      | invert "if atr is not None" | KILLED, 9 failed, including the named
        test_a_flat_series_reports_degenerate |
      | atr_points delegating to .reason | KILLED, 6 failed: the delegate
        test, the wedged-series test, and four pre-existing atr_points tests |
      | except Exception returning ATRReading(None, None) | KILLED by exactly
        test_a_wedged_series_reports_error_and_does_not_raise, 1 failed |
      All seven killed. Tree re-verified clean after the last revert: 28
      passed, ruff clean.
  S7 R3  f9920705  test(signals): pin the ATR reason onto the attempt row
    - Three test files, no source file. Ten failing tests, committed alone.
      Uncached ruff clean.
    - Red run, each file alone, with its stated reason:
      * tests/test_signal_attempts_repo.py, 3 failed 22 passed:
        test_table_columns, test_atr_reason_round_trips and
        test_staging_attempt_stores_the_atr_too, on
        "TypeError: record_staging_attempt() got an unexpected keyword
         argument 'atr_reason'" and the missing column.
      * tests/ai/test_orchestrator_attempts.py, 5 failed 17 passed:
        the three existing seam tests plus the two new ones, on
        "AttributeError: 'AttemptRecord' object has no attribute
         'atr_reason'".
      * tests/ai/test_mechanical_geometry.py, 2 failed 12 passed:
        both named arms, on "KeyError: 'atr_reason'".
    - _ReadingATR is the double that exposes atr_reading, and
      test_a_providers_own_reason_reaches_the_attempt_row is the ONLY arm that
      can kill the mutant where _atr_reading ignores it and falls through to
      atr_points, because all three pre-existing doubles expose only
      atr_points and would record UNATTRIBUTED either way.
    - Private state is ARRANGED, never asserted: orchestrator._atr_provider is
      set, following the three existing tests in that file.
  S8 G3  8adc7df4  feat(signals): persist the ATR reason beside the value
    - Seven files, exactly the S8 list. The new migration 0045 adds the
      nullable column to both tables with ADD COLUMN IF NOT EXISTS; both
      models gain it; attempts.py mirrors atr_points at all six sites with NO
      validation; orchestrator.py gains _atr_reading and DELETES _atr_points;
      signal_capture.py and signal_review_dossiers.py take the C27 and column
      corrections. websocket/serializers.py was NOT touched (C24).
    - All of R3 green: 61 passed over the three files. Full suite 7749 passed,
      1 skipped, 26 deselected, 242 warnings in 189.55s. The delta from the
      7746 at S6 is exactly the three tests added at S7; the two heatmap
      commits that landed between the runs add none to pytest, since 02e6ba44
      touches only a frontend .test.ts file. Re-derive rather than quote.
    - Uncached ruff clean. python -m alembic heads prints exactly
      "0045 (head)", one head, so the chain did not fork under the other
      sessions.
    - _atr_points census, run before the delete and re-run after: ZERO hits in
      src/. The five remaining hits are four test NAMES that merely start with
      test_atr_points_ and one prose docstring at
      tests/ai/test_orchestrator_attempts.py:953. The plan's NEXT predicted a
      single non-src hit; the four name matches are substring noise, not
      references, so nothing is left pointing at the deleted method except
      that one docstring sentence.
    - MUTATION PASS, eight mutants, each applied, run, and reverted by Edit
      rather than by git checkout, because the fix was uncommitted:
      | mutant | result |
      | _atr_reading ignores the provider's atr_reading | KILLED by exactly
        test_a_providers_own_reason_reaches_the_attempt_row, 1 failed |
      | drop the "provider is None" branch | KILLED, 2 failed, the named
        test_an_attempt_with_no_provider_records_no_provider plus
        test_an_absent_atr_records_a_null_floor_and_still_emits |
      | ATR_UNATTRIBUTED returned as None | KILLED by exactly
        test_attempt_records_a_null_atr_when_the_provider_has_none, 1 failed |
      | ATR_ERROR to ATR_UNATTRIBUTED in the except | KILLED by exactly
        test_a_failing_atr_provider_does_not_break_the_attempt, 1 failed |
      | drop atr_reason= from the record_attempt call | KILLED, 4 failed, the
        three seam tests the plan names plus the NO_PROVIDER arm |
      | drop the atr_reason mapping in _row_to_record | KILLED, 5 failed, the
        same four plus test_atr_reason_round_trips |
      | drop the staging column | KILLED, 2 failed, the named
        test_staging_attempt_stores_the_atr_too plus one collateral staging
        test, on "TypeError: 'atr_reason' is an invalid keyword argument" |
      | drop signal["atr_reason"] in the geometry path | KILLED, 2 failed,
        exactly both test_mechanical_geometry.py arms |
      All eight killed. Tree re-verified clean after the last revert: 61
      passed, uncached ruff clean.
  S9 W1  this commit  docs(inventory): record the Q1/Q2 rulings and close the
      plan. The sha cannot be written into the commit that creates it; read it
      as the HEAD of the nine, or as git log --oneline -1 at the time of the
      close.
    - docs/work-inventory.md and this file only. All six IN FLIGHT placeholders
      in D519 and D520 are replaced with what shipped: the nine shas, the red
      evidence for all three R commits, the twenty-one mutants (six at G1 with
      one survivor, seven at G2, eight at G3), the _atr_points census, and the
      deploy state.
    - Both rows say NOT DEPLOYED in every column that could be read as a
      production claim, and D520 says the column is EMPTY in production because
      0045 is unapplied and the image is unbuilt.
NEXT: NOTHING IN THE PLAN. All nine commits are landed and the build is
      closed. What remains is not the implementer's:
      * S10, the deploy, is the operator's decision. It is a rebuild plus a
        recreate plus the 0045 migration, in scripts/deploy.ps1's own order,
        which must not be taken apart. Until it runs, the stale STOP_HIT is
        still live and atr_reason is written nowhere.
      * The Telegram card can now read "Status: CLOSED" once deployed. That is
        text a trader reads, so the wording is the operator's call.
      * The STALE emission gate stays deferred behind a week of atr_reason
        data, per tasks/signal-options-2026-09-06.md:48-53. It re-enters after
        the first weekly review that can read the column, which is the first
        review after a deploy rather than the next one.
      * scripts/score_week_signals.py:387 keys off the literal INVALIDATED, so
        the weekly review's invalidated count drops at the deploy boundary.
        That is the analysis discontinuity D519 names, not a regression.
DECIDED:
  - C1-C32 are locked, and so is the "Ruled out, with reasons" list under
    ## Working notes. Do not re-propose any of it. The five unmeasured
    questions from the brief are answered at N1-N5. The commit order is fixed
    at S1-S9: W0, P1, R1, G1, R2, G2, R3, G3, W1. Implementation runs at
    xhigh, which SUPERSEDES the "build at high" line at
    tasks/signal-options-2026-09-06.md:90.
  - This STATUS block does NOT ride in the S1 or S2 commits, and that is
    deliberate rather than an omission. Both steps carry an explicit
    single-file verify ("names exactly docs/work-inventory.md" at S1, "names
    exactly one file" at S2), and at S2 that verify is the resilience probe
    itself. The block is written to disk as each step closes and is committed
    with S3, whose path scope tolerates it; from S3 on it rides with every
    commit. The shas are in git log either way, so the resume risk is one
    commit wide.
  - Two line-number drifts from the plan text, both cosmetic, both re-anchored
    on the identifier per AGENTS.md:
      * C25/S8 calls the mapper _to_record; the real name is _row_to_record,
        at src/booksmart/signals/attempts.py:391, mapping atr_points at :416.
      * The brief names HEAD at dispatch as 17530c68; the actual HEAD when this
        build started was f66064a4, one tasks-file commit later, and two more
        heatmap commits from another session landed before S1 (982bd6f4).
        No plan citation is affected.
  - A third comment stating the retired "emission is conditional on the ATR"
    premise sits at src/booksmart/ai/orchestrator.py:2056-2058. C27 names only
    core/booksmart_data_models.py:130-135 and research/signal_capture.py:285-288,
    so this one is left as written and recorded in the D520 row instead. The
    plan is locked and widening it is not the implementer's call.
  - The docstring at tests/ai/test_orchestrator_attempts.py:953 names
    ``_atr_points``, which S8 deleted, so that one sentence is now stale prose.
    It is left as written for the same reason: S8's path scope is the seven
    source files, a test-file edit inside a G commit muddies the red-green
    evidence, and the plan anticipated this exact hit in its own census note
    without asking for a fix. Recorded in the D520 row. Nothing reads it at
    runtime and no assertion turns on it.
OPEN:
  - Nothing in the plan. Two things belong to the operator and are named under
    ## Risks: the Telegram card can now read "Status: CLOSED", which is text a
    trader reads; and the session-level instruction to add a Claude co-author
    footer is refused mechanically by scripts/hooks/commit_msg_check.py, so no
    footer is written.
  - The deploy (S10) is a separate decision and is not part of the build.
```

Two items of the weekend signal sprint, both settled at design level by the
two-model council in `docs/signal-review/2026-09-06/` and ratified by the
operator in `tasks/signal-options-2026-09-06.md`.

- **Item 1, Q2/O2** - write a terminal status when a signal's target ladder has
  no unhit target left.
- **Item 2, Q1/O1** - record WHY `atr_points()` returned `None`, alongside the
  value.

Naming warning carried from `tasks/signal-options-2026-09-06.md:13-17`: Q1 is the
volatility read (option O1), Q2 is the terminal status (O2), Q3 is the `trend_1h`
term (O7, retired by D516 and out of scope).

## Goal & success criteria

**Item 1 is done when** a signal whose target ladder has no unhit target left is
written `CLOSED` in the same persist as the target hit that completed it, is
skipped by every later lifecycle tick, and can therefore never publish a
`STOP_HIT` after its last target. Verified by: a test that completes a ladder and
then prints far through the stop and asserts that nothing is published; a test
that a rehydrated already-complete ladder is closed and persisted; the existing
partial-ladder and empty-ladder tests still asserting `ACTIVE`; and a mutation
pass on each of the three clauses of the predicate.

**Item 2 is done when** every `signal_attempts` row and every emitted signal
payload carries, beside `atr_points`, a reason string drawn from one closed
vocabulary, and the reason separates a stale live tape from a contiguity break
from an empty live tape. Verified by: one test per reason at the
`MinuteBarATR.atr_reading` seam, including a control that the same series with a
tolerant threshold produces a value and no reason; a test that `atr_points()`
returns exactly `atr_reading().points`; a test that the vocabulary is closed; the
reason arriving on the `signal_attempts` row and on the signal payload; and
`alembic upgrade head` adding the column to both tables.

**Both are done when** `PYTHONPATH=src python -m pytest tests -q` is green and
`python -m ruff check --no-cache src scripts tests` is clean, with the output
shown, and `docs/work-inventory.md` carries one `Dnnn` row per item.

**Explicitly NOT in scope**, so it does not creep in: the `STALE` emission gate
(deferred behind a week of the new column's data by
`tasks/signal-options-2026-09-06.md:48-53`), pooling the history tape into the
ATR, the contiguity repair, `trend_1h` (O7, retired by D516), and backfilling the
22 historical rows (N3).

## Working notes

Everything below was read during this run. `file:line` citations are against the
working tree at 2026-09-06.

### N1. Three test fakes implement the `atr_points()` seam (brief question 1)

The seam at `ai/orchestrator.py:479` is duck-typed: "Anything exposing
``atr_points() -> float | None``". Grep for `atr_points` over `*.py` finds three
implementers outside `src/`:

| fake | file:line | shape |
|---|---|---|
| `_FixedATR` | `tests/ai/test_mechanical_geometry.py:53` | `def atr_points(self) -> float \| None` |
| `_StubATR` | `tests/ai/test_orchestrator_attempts.py:883` | same, docstring quotes the seam |
| `_ExplodingATR` | `tests/ai/test_orchestrator_attempts.py:948` | raises |

**Consequence, and it decides the whole shape of item 2:** changing what
`atr_points()` RETURNS breaks all three silently, because
`orchestrator._atr_points()` (`:3811-3820`) wraps the call in
`except Exception: return None`. A dataclass arriving where a float was expected
would be swallowed by `geometry._finite()` and the ATR would vanish system-wide
with no error. Adding a REQUIRED second method fails the same silent way, because
the `AttributeError` also lands in that `except`.

So: `atr_points()` keeps its exact signature and contract, and the reason travels
on a SEPARATE, OPTIONAL method that the orchestrator reaches with `getattr`.

### N2. The terminal predicate's home and its next-tick behaviour (brief question 2)

- The lifecycle tick is `ai/orchestrator.py:3915` `check_signal_levels`, called
  from the hot feed loop on each throttled print.
- It iterates `self._active_signals.values()` (`:3942`) and skips
  `status != "ACTIVE"` at `:3944`.
- Stop first, `:3963-3981`: sets `status = "INVALIDATED"`, publishes
  `SignalUpdated(update_type="STOP_HIT")`, `await self._persist_signal_mutation`,
  `continue`.
- Targets, `:3983-4011`: flips `target["hit"]`, sets `mutated`, publishes
  `TARGET_HIT` per rung, then `if mutated: await self._persist_signal_mutation`.
- **`_active_signals` is never pruned.** All twelve occurrences of the name in
  `src/` are init `:503`, reads `:1134`, `:1188`, `:3427`, `:3913`, `:3942`,
  `:4120`, the write `:1757`, the rehydrate write `:4161`, and the binding lines.
  There is no `del`, no `.pop`. An `INVALIDATED` entry already sits there for the
  process's life and is skipped every tick by `:3944`.
- **Therefore a `CLOSED` signal costs exactly what an `INVALIDATED` one costs
  today**: one dict lookup and a `continue`, forever, and no new growth. It is
  never re-evaluated. `repository.py:203` also drops it from rehydration.

### N3. The 22 rows: backfill or leave (brief question 3)

Decided: **leave them, forward-only.** Reasons, in order of weight:

1. Rewriting them destroys the evidence that the defect existed. The window's
   review reconstructed outcomes from bars precisely because the status column
   could not be trusted; a silent rewrite makes the fix unfalsifiable.
2. A backfill is a production data rewrite - the highest-risk class named in the
   escalation rules - to repair 29 rows that have no live consumer. Nothing reads
   historical `signals.payload->>'status'` on the emission path.
3. The `signal_events` rows for those 22 carry a real `STOP_HIT` that genuinely
   happened. Repairing `status` without repairing `signal_events` leaves the two
   disagreeing; repairing both is a much larger irreversible operation.
4. The dashboard defect is repaired forward from the deploy, which is what the
   operator sees. The 22 historical cards are not re-rendered.

The consequence must be stated where a reader will hit it: **the
`signals.payload->>'status'` series changes shape at the deploy**, so any
analysis spanning that boundary splits at it.

### N4. The reason must reach the database (brief question 4)

Decided: **database column, not logs only.** `signal_attempts.atr_reason` and
`staging_signal_attempts.atr_reason`, plus the same string on the signal payload
JSON (no migration for the payload half).

- The population to characterise is EVERY attempt, including the non-directional
  outcomes, and it has to be joined to `outcome` and to `created_at`. Logs cannot
  be joined.
- `docker logs` on this host silently returns a stale rotated capture once you
  ask for more lines than the current file holds (AGENTS.md, measured
  2026-08-13), so a several-thousand-row census out of logs is not available.
- The precedent is exact: migration `0041` added `atr_points` to the same two
  tables for the same reason (D377), and its own docstring argues the case.
- Chain: current head is **0044** (`alembic/versions/0044_mech_directive_inputs.py:24-25`,
  `revision "0044"`, `down_revision "0043"`), and grep finds no file with
  `down_revision = "0044"`. So the new revision is **0045**, chaining from 0044.
  See the risk note about the shared working tree before writing that number.

### N5. Every bare-string status comparison in the tree (brief question 5)

Grep over `src/` for `status` within 40 characters of a status literal, plus a
tree-wide grep for `SignalStatus`. The complete set of SIGNAL-status readers and
writers:

| site | text | effect of a fifth value `CLOSED` |
|---|---|---|
| `ai/orchestrator.py:1135` | `s.get("status") == "ACTIVE"` in `_select_active_position` | already excluded a full ladder via the `any(not hit)` clause at `:1138-1141`; now excluded one line earlier. No change. |
| `ai/orchestrator.py:1189` | `prior.get("status") != "ACTIVE"` in `_invalidate_opposing_active_signals` | same: `:1195-1202` already skipped a full ladder. No change. |
| `ai/orchestrator.py:1203` | writes `"INVALIDATED"` | unreachable for a full ladder both before and after. |
| `ai/orchestrator.py:1698` | writes `"ACTIVE"` on emission | unaffected. |
| `ai/orchestrator.py:3456` | writes `"INVALIDATED"` in `check_confirmation` | reads `self._active_signals.get(signal_id)` at `:3427`; a CLOSED signal could still be confirmed-checked, but that path is LLM confirmation and is not on the mech path. No behaviour change from this item. |
| `ai/orchestrator.py:3913` | `get_active_signals` filters `== "ACTIVE"` | a closed signal drops out of the active list. Correct and intended. |
| `ai/orchestrator.py:3944` | `!= "ACTIVE": continue` | the skip that makes item 1 terminal. |
| `ai/orchestrator.py:3967` | writes `"INVALIDATED"` on a stop touch | THIS is the defect: it fires on a completed ladder. |
| `signals/repository.py:203` | `payload.get("status") != "ACTIVE"` in `load_active_signals` | a closed signal is not rehydrated. Correct. |
| `signals/repository.py:505` | same, `load_active_staging_signals` | same. |
| `telegram/formatters.py:605` | `if status and status != "ACTIVE": lines.append(field("Status", status))` | **a visible product change**: a re-rendered card shows `Status: CLOSED`. It already shows `Status: INVALIDATED` today, so the shape is not new. |
| `websocket/serializers.py:522-533` | `_signal_status(payload)` returns `str(status)` when truthy | passes `CLOSED` through unchanged. No whitelist. |
| `frontend/src/store/signals.ts:18` | `type SignalStatus = 'ACTIVE' \| 'WAITING' \| 'HIT' \| 'INVALIDATED' \| string` | an OPEN union, so no type breaks. |
| `frontend/src/store/signals.ts:116-119` | `derivedStatus`: `INVALIDATED` first, then `'HIT'` on `allTargetsHit`, then fallthrough | a completed ladder hits `:118` and returns `'HIT'` before the fallthrough could surface `'CLOSED'`. **No frontend change needed**, and the display becomes stable because the later flip to `INVALIDATED` can no longer happen. |
| `signals/episode_emission.py:90-91` | writes NO `status` key by design | unaffected; `_signal_status` maps it to `EMISSION` at `serializers.py:523`. |

Not signal status, and deliberately NOT touched:

- `signals/emission.py:42`, `:415`, `bias_tracker.py:145`,
  `prompt_builder.py:2280`, `orchestrator.py:1316` are `bias_status`, whose
  vocabulary is `HOLDS|FLIPPED|INVALIDATED_AMBIGUOUS`.
- `INVALIDATED` under `episodes/` is `EpisodeVerdict` (`episodes/events.py:35`).
- `HolidayType.CLOSED` (`core/types.py:74`) and market-closed text.

**Verdict: writing `CLOSED` is safe at every existing comparison.** The only two
surfaces where a human sees the new word are the Telegram signal card
(`formatters.py:606`) and the WebSocket payload; neither has a whitelist.

### N6. `core/types.py:854` disagrees with the enum, and it stays

`status: str  # ACTIVE / WAITING / INVALIDATED` on the dataclass at `:854`. The
enum at `:46-50` is `ACTIVE, CONFIRMED, INVALIDATED, CLOSED`. `WAITING` is not an
enum member; `CONFIRMED` and `CLOSED` are not in the comment. **The plan does not
unify these** - `SignalStatus.<MEMBER>` has zero member-access readers anywhere
in `src/`, so unifying is a refactor of a type nobody reads, and it is not what
was asked. The comment is corrected in place to name the four real members,
because item 1 makes it actively misleading (it would now omit the value the
system writes most often at end of life). That is a one-line comment edit inside
the file the change already touches.

### N7. Two superseded diagnoses are transcribed into `src/` as settled fact

Both name the retired "stale feed" premise that item 2 exists to replace:

1. `core/booksmart_data_models.py:130-135` - "emission is itself conditional on
   the ATR, so the emitted rows over-represent the instants where it was
   present." Emission is NOT conditional on the ATR: the volatility floor fails
   open when `atr_points` is None, and `EmissionInputs` (`signals/emission.py`)
   carries no ATR field at all.
2. `research/signal_capture.py:285-288` - "Eight of the 45 rows in the review
   window carry a null ``atr_points`` **because the feed was stale**." The
   measured population is 1,203 nulls of 3,659, of which the night block (591 of
   612) is a contiguity break and not staleness.

Neither is load-bearing on behaviour. Both will be read by the next agent as
evidence. They are corrected as part of item 2, because item 2 is the change that
makes them checkable.

### N8. The two ATR reads are independent and separated by a whole cycle

`orchestrator.py:2059` calls `self._atr_points()` inside `_record_attempt_safely`
for the attempts row; `orchestrator.py:3762` makes a DIFFERENT call for the
geometry, whose result reaches the payload at `:3785-3787`. Two provider reads
per cycle. So the reason must be captured at BOTH sites, each paired with its own
value, and the two may legitimately disagree when the cause is staleness.

### N9. The seven `None` sites, and what separates them

From `signals/geometry.py`, read this run:

| site | condition | function |
|---|---|---|
| `:183-184` | `period <= 0` **or** `len(bars) < period + 1` (compound) | `average_true_range` |
| `:196-197` | `not math.isfinite(atr) or atr <= 0` | `average_true_range` |
| `:218-219` | `_trailing_contiguous` returned `[]` | `atr_from_minute_bars` |
| `:264-266` | `self._series.latest() is None` | `MinuteBarATR.atr_points` |
| `:276-277` | no bar in the window carries a wanted `source` | `MinuteBarATR.atr_points` |
| `:281-282` | `now - (bars[-1].epoch + 60) > staleness_s` | `MinuteBarATR.atr_points` |
| `:290-292` | `except Exception` -> `logger.warning("geometry.atr_read_failed")` | `MinuteBarATR.atr_points` |

`:219` is itself compound: `_trailing_contiguous` (`:158-173`) returns `[]` when
`count <= 0`, when `len(bars) < count` (too few buckets), and when any adjacent
pair is not `step` apart (a gap).

⚠️ **This paragraph used to continue "The nightly CME break lands in the third
branch. Separating the second from the third is what lets the column answer how
much of the residual is a cold series versus a scheduled break." Both sentences
are wrong, corrected 2026-09-07 by the build council (D525), and the premise row
at `:576` below already held the fact that refutes them.** The length test runs
ahead of the contiguity test, and the window spans only `period + 3` buckets
against the `period + 1` contiguous it needs, so at most 2 buckets may be
missing before too-few-buckets fires first. The nightly CME break is 60 minutes,
which is 4 buckets, so it lands in the SECOND branch and reads `THIN`.

**What each value actually means**, measured by the council's Fable leg against
the shipped code and confirmed against `geometry.py` independently:

| Condition | Reason recorded |
|---|---|
| The break itself, tape not advancing | `STALE`, for its whole 60 minutes |
| The first 3 h 45 min after the reopen | `THIN` |
| A cold start, no earlier tape at all | `THIN`, for about 3 h 30 min |
| A dropout of 30 minutes or less inside an otherwise full window | `GAP` |

So `THIN` is the residual, and it pools a cold series with a scheduled break.
`STALE` is what separates the break from a cold series, not `GAP`, and it does
so only while the break is open. `GAP` is the narrow case, not the common one.

The classifier is correct as shipped and is deliberately not changed. Making
`GAP` mean "the newest run is broken" regardless of bucket count would need
`_trailing_contiguous` to report which branch returned nothing, which C15 chose
not to do, and it moves a shipped test to buy a distinction nothing has asked
for.

### Ruled out, with reasons, so they are not re-proposed

- **Changing `atr_points()` to return a reading object.** Rejected: three test
  fakes implement the duck-typed seam (N1) and the orchestrator's `except
  Exception` at `:3818` swallows the resulting failure, so the ATR would go dark
  system-wide with no error.
- **Making the reason a REQUIRED second method on the seam.** Rejected for the
  same reason: `AttributeError` lands in the same `except` and is silent.
- **Storing the reason on `MinuteBarATR` as `self._last_reason` with an
  accessor.** Rejected: the provider is read twice per cycle from two call sites
  (N8), so a stashed reason belongs to whichever call ran last. Racy by
  construction.
- **Threading a reason return through `average_true_range` and
  `atr_from_minute_bars` as a tuple.** Rejected: both are public module API with
  direct tests, and changing their return type has a far wider blast radius than
  adding one function.
- **Logging the reason instead of storing it.** Rejected, N4.
- **Backfilling the 22 rows.** Rejected, N3.
- **A new `SignalStatus.COMPLETED` / `TERMINAL` member.** Rejected: `CLOSED` is
  declared at `core/types.py:50` and written nowhere. A synonym beside an unused
  member is accumulation.
- **A new `UpdateType.LADDER_COMPLETE` event.** Rejected as unearned: no consumer
  needs it that cannot read the payload, and every event type is a new branch in
  the bot and the serializer.
- **Suppressing the stale `STOP_HIT` at the broadcast site instead.** Rejected:
  it fixes the phone and leaves `signal_events` corrupted, and it puts
  trade-lifecycle knowledge in the delivery layer.
- **A second terminal check at the top of the per-signal body, ahead of the stop
  check.** Rejected: with the write landing in the same persist as the last
  target hit, the state "persisted ACTIVE with a complete ladder" can no longer
  be created, so the extra site guards a state the fix makes unreachable.
- **Q1's contiguity repair (the per-true-range gap skip) and the `STALE` gate.**
  Out of scope by operator ruling: `tasks/signal-options-2026-09-06.md:48-53`
  scopes this build to two changes and defers the gate behind a week of the
  column's own data.

## Premises

Every row below was established during this run, by opening the file or running
the grep named in the evidence column. Nothing here is inherited from
`docs/signal-review/2026-09-06/` or from the brief.

⚠️ **The population figures are deliberately NOT premises.** "22 of 126
`INVALIDATED` plus 7 dangling `ACTIVE`" and "591 of 612 night attempts" are
motivation, not load-bearing: no step below is sized by them, no decision turns
on them, and this run had no shell with which to re-run either query. If a later
reader needs them, they are in `docs/signal-review/2026-09-06/adjudication.md`
§1 and must be re-run before being acted on.

| claim | label | evidence | when |
|---|---|---|---|
| `MinuteBarATR.atr_points` returns `None` from four sites in its own body and delegates a fifth | mechanism | `signals/geometry.py:265-266`, `:276-277`, `:281-282`, `:290-292`, delegating at `:283-289` | 2026-09-06 |
| `atr_from_minute_bars` returns `None` from one site, on an empty contiguous window | mechanism | `signals/geometry.py:217-219` | 2026-09-06 |
| `_trailing_contiguous` returns `[]` for two distinguishable reasons: too few buckets, and a non-`step` adjacent pair | mechanism | `signals/geometry.py:167` (`count <= 0 or len(bars) < count`) and `:170-172` | 2026-09-06 |
| `average_true_range` returns `None` on a non-finite or non-positive mean | mechanism | `signals/geometry.py:196-197` | 2026-09-06 |
| Called from `atr_from_minute_bars`, `average_true_range`'s length test at `:183` cannot fire, because `_trailing_contiguous` returns exactly `period + 1` bars or none | mechanism | `signals/geometry.py:169` (`bars[-count:]`) with `count=period + 1` from `:217`, against the test at `:183` | 2026-09-06 |
| The ATR window spans `period + 3` buckets while `period + 1` contiguous are required, so at most 2 buckets may be missing before the length test fires ahead of the gap test | mechanism | `signals/geometry.py:270` (`span = (self._period + 3) * step`) and `:217` (`count=period + 1`) | 2026-09-06 |
| The `atr_points()` seam is duck-typed: the orchestrator calls the method on whatever object it holds, with no Protocol or ABC in the path | mechanism | `ai/orchestrator.py:3813-3817`; the seam comment at `:478-481` | 2026-09-06 |
| Any exception from the provider is swallowed and becomes `None` | mechanism | `ai/orchestrator.py:3818-3820` (`except Exception: ... return None`) | 2026-09-06 |
| Three test doubles implement that seam | measured (Grep) | `Grep "def atr_points" tests/` returns `tests/ai/test_mechanical_geometry.py:53`, `tests/ai/test_orchestrator_attempts.py:883`, `:948` | 2026-09-06 |
| `signals/geometry.py` already imports `dataclass`, so `ATRReading` needs no new import | mechanism | `signals/geometry.py:22` | 2026-09-06 |
| `ai/orchestrator.py` already imports from `..signals.geometry` at module level | mechanism | `ai/orchestrator.py:27` (`from ..signals.geometry import TARGET_R_MULTIPLES`) | 2026-09-06 |
| The module's existing constant style is a bare module-level string with a one-line comment above the group | mechanism | `signals/geometry.py:51-54` (`STOP_SOURCE_RECIPE/STRUCTURE/ATR`) | 2026-09-06 |
| No code anywhere in `src/` reads a `SignalStatus` member | measured (Grep) | `Grep "SignalStatus\." src/` returns 0 matches across 0 files | 2026-09-06 |
| `SignalStatus` declares exactly `ACTIVE`, `CONFIRMED`, `INVALIDATED`, `CLOSED` | mechanism | `core/types.py:46-50` | 2026-09-06 |
| The lifecycle tick skips any signal whose `status` is not `"ACTIVE"` | mechanism | `ai/orchestrator.py:3942-3944` | 2026-09-06 |
| The stop branch runs before the target loop and `continue`s | mechanism | `ai/orchestrator.py:3963-3981`, loop from `:3983` | 2026-09-06 |
| `_active_signals` is never pruned anywhere in `src/` | measured (Grep) | `Grep "_active_signals" src/` returns 12 occurrences, none a `del` or `.pop` | 2026-09-06 |
| `check_signal_levels` has exactly one caller | measured (Grep) | `Grep "check_signal_levels" src/` returns the definition at `ai/orchestrator.py:3915` and one call at `main.py:6481` | 2026-09-06 |
| Both attempts tables store text columns as `Column(Text, nullable=True)` | mechanism | `core/booksmart_data_models.py:105-129` and `:153-180` | 2026-09-06 |
| The alembic head is `0044` and nothing chains from it | measured (Grep) | `Grep "down_revision" alembic/versions/`: highest `revision = "0044"` at `0044_mech_directive_inputs.py:24-25`, no file declares `down_revision = "0044"` | 2026-09-06 |
| Migration `0041` is the exact precedent, adding `atr_points` to both attempts tables with `ADD COLUMN IF NOT EXISTS` | mechanism | `alembic/versions/0041_signal_attempts_atr_points.py`, `_SCHEMA`/`_TABLES`/upgrade loop | 2026-09-06 |
| `docs/work-inventory.md` is tracked despite `docs/` being ignored | mechanism | `.gitignore:84` (`docs/*`) with the negation at `:89` (`!docs/work-inventory.md`) | 2026-09-06 |
| The pre-commit hook runs four gates in order: encoding, ruff on staged Python, comment budget, test hygiene | mechanism | `scripts/hooks/pre-commit:54`, `:68`, `:78`, `:83` | 2026-09-06 |
| The comment budget scores `alembic/versions/*.py`, because it filters on `*.py` and not on a directory | mechanism | `scripts/comment_budget.py` `findings()` diff args end `["--", "*.py"]` | 2026-09-06 |
| The comment budget's caps are 3 consecutive comment lines, 15 docstring lines, and a 50% share above a 10-line net floor | mechanism | `scripts/comment_budget.py` `BLOCK_CAP`, `DOCSTRING_CAP`, `SHARE_CAP`, `SHARE_FLOOR` | 2026-09-06 |
| `test_hygiene.py` refuses a NEW assert that reads another object's `_private` attribute, including via a local alias, `getattr` or the instance dict | mechanism | `scripts/test_hygiene.py:205-226`, `_local_aliases:142-168`, `_getattr_name:171-179`, `_reflective_name:182-202` | 2026-09-06 |
| It does NOT refuse a private METHOD call inside an assert | mechanism | `scripts/test_hygiene.py:212` builds `called` from every `Call.func` and `:215` excludes those ids; the docstring at `:209-210` states the exemption | 2026-09-06 |
| It scores only paths under `tests/`, over added lines the same diff did not also delete | mechanism | `scripts/test_hygiene.py:54-56` (`scores`) and `:272-289` (`_new_lines`) | 2026-09-06 |
| The commit-msg hook mechanically refuses a Claude co-author footer | mechanism | `scripts/hooks/commit_msg_check.py:36` (`ATTRIBUTION`) and `:139-140` | 2026-09-06 |
| `_signal_status` passes any truthy status string through with no whitelist | mechanism | `websocket/serializers.py:522-533` | 2026-09-06 |
| A new signal-payload key does not reach the WebSocket unless it is in `_PASSTHROUGH_KEYS` | mechanism | `websocket/serializers.py:400-441` | 2026-09-06 |
| The Telegram card renders any non-`ACTIVE` status verbatim | mechanism | `telegram/formatters.py:604-606` | 2026-09-06 |
| The frontend returns `HIT` for a complete ladder before it could see a `CLOSED` wire value, and its status type is an open union | mechanism | `frontend/src/store/signals.ts:18`, `:107-109`, `:116-119` | 2026-09-06 |
| The weekly review scorer keys "invalidated" off the exact string `INVALIDATED` | mechanism | `scripts/score_week_signals.py:387` | 2026-09-06 |
| The dossier extractor selects an explicit column list for `signal_attempts` and coerces only `atr_points` to float | mechanism | `scripts/signal_review_dossiers.py:33` and `:147` | 2026-09-06 |
| `research/signal_capture.py` reads `atr_points` off the attempts row as its ATR candidate source | mechanism | `research/signal_capture.py:277-300` | 2026-09-06 |
| Two `src/` comments state the retired "stale feed" premise as settled fact | mechanism | `core/booksmart_data_models.py:130-135` and `research/signal_capture.py:285-288` | 2026-09-06 |
| The ATR provider is read twice per emission cycle, from two independent call sites | mechanism | `ai/orchestrator.py:2059` (attempts row) and `:3762` (geometry) | 2026-09-06 |
| `MinuteBarATR` is constructed at exactly one site, live-tape only | mechanism | `main.py:2453-2459`, `sources=(SOURCE_LIVE,)` | 2026-09-06 |

## Decisions

Every one of these is settled. Do not re-open one, and do not substitute an
alternative that the "Ruled out, with reasons" list already rejected.

⚠️ **Path warning for a cold reader.** The brief's census writes the orchestrator
as `orchestrator.py`. There are two files with that basename
(`src/booksmart/backfill/orchestrator.py` and `src/booksmart/ai/orchestrator.py`)
and **every line number in this plan is against `src/booksmart/ai/orchestrator.py`**.

### Item 1, the terminal status

**C1. The predicate is "a non-empty ladder with no unhit target", not "target
index 3 was hit".** It survives a ladder of a different length, and it is the
exact wording both council legs converged on.

**C2. It runs in `check_signal_levels`, immediately after the target loop closes
(`ai/orchestrator.py:4007`) and before the `if mutated:` persist at `:4010`.** The
status flip and the hit flag then land in one write, so the state "persisted
`ACTIVE` with a complete ladder" can no longer be created.

**C3. The branch sets `signal["status"] = "CLOSED"` and `mutated = True`.**
Setting `mutated` is what repairs a signal rehydrated from the existing dangling
population, where no target flips in the pass that closes it.

**C4. The value is the bare string `"CLOSED"`, not `SignalStatus.CLOSED.value`.**
`Grep "SignalStatus\." src/` returns zero matches, so every status in this file is
a bare string; importing the enum at one site is a half-migration, and migrating
all of them is not what was asked.

**C5. No new `UpdateType`, and no `SignalUpdated` published for the close.** The
last `TARGET_HIT` of the same pass already told every consumer, and a new event
type is a new branch in the bot and the serializer for no reader.

**C6. Do NOT call `self._path_sampler.observe_terminal(...)` in the new branch.**
This is the single most likely wrong move, because the stop branch at `:3963-3981`
is the structural template and `_invalidate_opposing_active_signals` does call it.
`path_metrics.observe` already finalises the path with
`TERMINAL_TARGET_LADDER_COMPLETE` on the completing print
(`signals/path_metrics.py:288-294`), and `observe_terminal` silently returns
`_NOOP` for any reason outside `_LIFECYCLE_TERMINALS`
(`signals/path_metrics.py:329-330`, the set at `:45` being `INVALIDATION` and
`REVERSED`). A call there would do nothing and would read as if it did something.

**C7. The predicate is extracted to one helper first, as a prefactor.** The same
expression already exists twice, at `ai/orchestrator.py:1138-1141` and
`:1195-1198`, and they are character-identical:
`any(isinstance(t, dict) and not t.get("hit") for t in (X.get("targets") or []))`.
The new site would be a third copy of the predicate that is the whole point of
this item. Extract it to a `@staticmethod` on `AIOrchestrator` named
`_has_unhit_target(targets)`, placed immediately above `_select_active_position`
at `:1123`, matching `_signal_recency_key` at `:1147` which is a `@staticmethod`
in the same neighbourhood.

**C8. The helper keeps the `isinstance(t, dict)` guard exactly.** A target that is
not a dict therefore counts as hit and does not block closure. That is what both
existing sites do today, and matching them is what makes the extraction
behaviour-preserving. Do not "improve" it.

**C9. The 22 historical rows are left alone (N3).** Forward-only. The consequence,
that the `signals.payload->>'status'` series changes shape at the deploy, is
recorded in the `Dnnn` row rather than in a comment.

**C10. `core/types.py:854`'s comment is corrected to name the four real enum
members.** One line, in a file this item does not otherwise touch, and that is
accepted: the comment reads `# ACTIVE / WAITING / INVALIDATED`, which omits the
value the system is about to write at the end of most signals' lives. Nothing
else in `core/types.py` changes, and the enum itself is not touched.

### Item 2, the ATR reason

**C11. `atr_points()` keeps its exact signature, return type and docstring.**
Three test doubles implement the duck-typed seam and `_atr_points` swallows every
exception, so a changed return shape or a newly required method would take the
ATR dark system-wide with no error (N1).

**C12. A frozen dataclass `ATRReading` in `signals/geometry.py`:**

```python
@dataclass(frozen=True, slots=True)
class ATRReading:
    """An ATR in points, or None with the reason it is absent."""

    points: float | None
    reason: str | None
```

Invariant: `points is None` if and only if `reason is not None`. It is pinned by
a test and **not** by a `__post_init__` raise, because a raise inside a module
whose edge promises never to raise would be swallowed into `ERROR` and hide
itself. `dataclass` is already imported at `signals/geometry.py:22`.

**C13. Nine reason strings, all module-level constants in `signals/geometry.py`,
plus one `ATR_REASONS: frozenset[str]` holding all nine.** One closed vocabulary
in one home is what makes the database column analysable and the closed-set test
possible. Write them beside `STOP_SOURCE_*` at `:51-54`, in that style.

| constant | value | fires when | site today |
|---|---|---|---|
| `ATR_NO_SERIES` | `"NO_SERIES"` | the bar series holds no bar at all | `geometry.py:265-266` |
| `ATR_NO_BARS` | `"NO_BARS"` | no bar in the window carries a requested `source` | `:276-277` |
| `ATR_STALE` | `"STALE"` | newest requested-tape bar older than `staleness_s` | `:281-282` |
| `ATR_THIN` | `"THIN"` | fewer than `period + 1` buckets in the window | `_trailing_contiguous:167` |
| `ATR_GAP` | `"GAP"` | `period + 1` buckets present, newest run not contiguous | `_trailing_contiguous:170-172` |
| `ATR_DEGENERATE` | `"DEGENERATE"` | the mean true range is non-finite or `<= 0` | `:196-197` |
| `ATR_ERROR` | `"ERROR"` | the read raised | `:290-292` and `ai/orchestrator.py:3818` |
| `ATR_NO_PROVIDER` | `"NO_PROVIDER"` | the orchestrator holds no provider | `ai/orchestrator.py:3814` |
| `ATR_UNATTRIBUTED` | `"UNATTRIBUTED"` | a provider returned `None` and exposes no `atr_reading()` | new |

**C14. `STALE`, `THIN` and `GAP` are three separate values, and that is the
operator's hard requirement.** `geometry.py:282` (a stale feed, the only thing O1
was ever about) must be separable from `geometry.py:219` (the contiguity break).
This design splits `:219` further into its two causes, which is more than was
asked and costs one comparison.

**C15. `THIN` versus `GAP` is decided by `len(buckets) >= period + 1` at the
classifier, not by changing `_trailing_contiguous`'s return type.** The caller
already holds `buckets`; re-deriving the discriminator there changes no signature
and leaves the private helper and its tests untouched.

**C16. A known, deliberately unguarded edge: a misconfigured `period <= 0` with a
non-empty `buckets` is classified `GAP`.** `MinuteBarATR` does not validate
`period` today, `ATR_PERIOD = 14` is a module constant
(`signals/geometry.py:32`), and nothing overrides it at the one construction site
(`main.py:2453-2459`). Adding a guard is out of scope. Record it, do not fix it.

**C17. A new public `atr_reading_from_minute_bars(...) -> ATRReading` carries the
classification; `atr_from_minute_bars` becomes a one-line delegate returning
`.points`.** Same keyword signature, same defaults. The existing function and its
tests are preserved exactly, which is the resilience property.

```python
def atr_reading_from_minute_bars(bars, *, now_epoch, period=ATR_PERIOD,
                                 bucket_minutes=ATR_BUCKET_MINUTES,
                                 min_bucket_bars=ATR_MIN_BUCKET_BARS) -> ATRReading:
    step = bucket_minutes * 60
    buckets = aggregate_minute_bars(bars, bucket_seconds=step,
                                    min_bucket_bars=min_bucket_bars, now_epoch=now_epoch)
    window = _trailing_contiguous(buckets, step=step, count=period + 1)
    if not window:
        return ATRReading(None, ATR_GAP if len(buckets) >= period + 1 else ATR_THIN)
    atr = average_true_range(window, period)
    return ATRReading(atr, None) if atr is not None else ATRReading(None, ATR_DEGENERATE)
```

**C18. A new `MinuteBarATR.atr_reading(*, now_epoch=None) -> ATRReading` takes the
body `atr_points` holds today; `atr_points` becomes a one-line delegate.** Every
`return None` becomes `return ATRReading(None, <constant>)`, the final `return`
delegates to `atr_reading_from_minute_bars`, and the `except Exception` returns
`ATRReading(None, ATR_ERROR)`. Leave the `# pragma: no cover` comment on the
`except` line exactly as it is: changing it is unrelated tidying.

**C19. The orchestrator gets `_atr_reading(self) -> ATRReading` and `_atr_points`
is DELETED**, with both call sites rewritten. Two readers of one provider must not
be able to disagree about which method they call. Before deleting, grep
`_atr_points` across `src/`, `tests/` and `scripts/` and report the count; the
only expected non-`src` hit is a docstring mention at
`tests/ai/test_orchestrator_attempts.py:940`, which is prose and stays.

```python
def _atr_reading(self) -> ATRReading:
    """The ATR in points from the injected provider, with why it is absent."""
    provider = getattr(self, "_atr_provider", None)
    if provider is None:
        return ATRReading(None, ATR_NO_PROVIDER)
    try:
        reading = getattr(provider, "atr_reading", None)
        if reading is not None:
            return reading()
        points = provider.atr_points()
    except Exception:  # pragma: no cover - defensive
        logger.debug("ATR provider failed", exc_info=True)
        return ATRReading(None, ATR_ERROR)
    return ATRReading(points, None if points is not None else ATR_UNATTRIBUTED)
```

**C20. The reason reaches the provider through `getattr`, never as a required
method.** An `AttributeError` from a required method lands in the same `except`
and is silent (N1). Extend the existing import at `ai/orchestrator.py:27` rather
than adding a second import line; ruff sorts the names.

**C21. Both call sites take one reading and use both halves.** At
`ai/orchestrator.py:2059`, `atr_points=self._atr_points()` becomes a local
`reading = self._atr_reading()` with `atr_points=reading.points,
atr_reason=reading.reason`. At `:3762` the same, with the reason written to
`signal["atr_reason"]` beside `signal["atr_points"]` at `:3785-3787`. The two
reads stay independent and may legitimately disagree (N8); do not cache one for
the other.

**C22. The reason is persisted: `atr_reason` as `Column(Text, nullable=True)` on
both `SignalAttemptModel` and `StagingSignalAttemptModel`, behind migration
`0045`.** Logs cannot be joined to `outcome` and `created_at`, and `docker logs`
on this host returns a stale rotated capture past a few hundred lines (N4).
`Text` matches every other string column in both models
(`core/booksmart_data_models.py:105-129`, `:153-180`).

**C23. Migration `0045_signal_attempts_atr_reason.py`, `down_revision = "0044"`,
copying `0041`'s structure exactly**: `_SCHEMA = "booksmart_data"`,
`_TABLES = ("signal_attempts", "staging_signal_attempts")`, an upgrade loop of
`ALTER TABLE ... ADD COLUMN IF NOT EXISTS atr_reason TEXT;` and a downgrade loop
of `DROP COLUMN IF EXISTS`. **Its module docstring must be at most 8 lines.**
`0041`'s is about 45 and would breach `DOCSTRING_CAP = 15`; the rationale goes to
the `Dnnn` row in `docs/work-inventory.md`, which is D429 rule 4. Do not reach for
a `# budget:` pragma on line 1 to keep a long docstring, even though the gate
would honour one there.

**C24. `atr_reason` is NOT added to `_PASSTHROUGH_KEYS`
(`websocket/serializers.py:400-441`).** It is a diagnostic for the attempts table.
Putting it on the wire is a contract change nobody asked for, and the dashboard
renders nothing from it.

**C25. `AttemptRecord` gains `atr_reason: str | None = None` after `atr_points`,
and `_to_record` maps it.** `list_attempts()` is how both the tests and
`research/signal_capture.py` see the row.

**C26. `scripts/signal_review_dossiers.py:33` gains `atr_reason` at the end of the
`attempts` column list.** The weekly review is the instrument this column exists
for, and the extractor selects an explicit list. `:147`'s `convert(...)` is
unchanged: the value is text and needs no coercion.

**C27. The two superseded comments (N7) are corrected in the commits that already
touch their files**, each to at most 3 lines:
`core/booksmart_data_models.py:130-135` (drop "emission is itself conditional on
the ATR", which is false) and `research/signal_capture.py:285-288` (drop "because
the feed was stale"). The record goes to the `Dnnn` row, not into the comment.

### Cross-cutting

**C28. No prefactor for item 2; one prefactor for item 1.** Item 2 is purely
additive: a dataclass, nine constants, one function and one method, with two
one-line delegates. Nothing has to move first, so a prefactor would measure
nothing. Item 1's helper extraction (C7) is a genuine behaviour-preserving move
and is the resilience probe.

**C29. Tests carry no explicit size marker, matching the file each one lands in.**
`tests/conftest.py`'s collection hook makes the directory the default and unmarked
means `small`; the persistence tests already in
`tests/ai/test_orchestrator_lifecycle.py` carry no marker either. If a neighbour
in the same file does carry one, match the neighbour. Re-classifying the existing
`bd_session` tests is a separate change and is not in scope.

**C30. Never assert through `_active_signals` or any other private attribute.**
`scripts/test_hygiene.py:205-226` refuses a new assert that reads another object's
private attribute, including one laundered through a local alias (`:142-168`),
`getattr` (`:171-179`) or the instance dict (`:182-202`). Assert on the payload
dict the test itself built and inserted (that insertion is an ARRANGE and is
allowed), on the events the fake bus captured, and on the persisted row. Note the
gate does not refuse a private METHOD call inside an assert (`:212`, `:215`), but
do not use that: `_atr_reading()` has cheaper seams above it.

**C31. Every commit is path-scoped.** `git commit --only -F <msgfile> -- <paths>`,
with the paths spelled out. Never `git add -A`, never `git stash`. Two other
sessions share this working tree and both have uncommitted work in it.

**C32. No Claude attribution footer in any commit message.**
`scripts/hooks/commit_msg_check.py:36` and `:139-140` refuse
`co-authored-by: claude` mechanically, so a commit carrying one cannot land. See
the Risks section: this contradicts a session-level instruction, and the
contradiction is reported to the operator rather than resolved by bypassing the
hook.

## Steps

Nine commits, in this order. Item 1 first, on the adjudication's ordering
(`docs/signal-review/2026-09-06/adjudication.md` §6): the instrument comes before
the change it is used to judge, and item 1 repairs a live dashboard defect while
needing no new mechanism.

Every command below is PowerShell. Set `$env:PYTHONPATH="src"` once per shell:
the editable install resolves `booksmart` to the SIBLING repo, so without it you
are testing another tree.

### S0. Preflight, no commit

1. **Prove the Bash tool executes**, if you use it at all. It has silently
   accepted every call and run nothing on this host before, which makes every
   gate report false-clean, because a passing gate IS empty output. Probe with a
   side effect, never with `echo` alone: write a file from Bash, then read it
   back with `PowerShell`. If the file is not there, use `PowerShell` for
   everything.
2. **Baseline the suite.** `$env:PYTHONPATH="src"; python -m pytest tests -q`.
   Record the pass count. **A test failing here is a STOP condition**: stop and
   report rather than starting.
3. **Baseline ruff.** `python -m ruff check --no-cache src scripts tests`. The
   `--no-cache` is load-bearing: the cache is keyed on mtime, so without it this
   returns clean on a tree that is not.
4. `git status --short` and note which paths the other two sessions are holding,
   so no commit below accidentally widens onto one.

→ verify: pass count and ruff output pasted into the task log before any edit.

### S1. W0, allocate the two decision numbers

`docs/work-inventory.md` only. Grep it for the highest `**Dnnn**`, take the next
two, and append one row each: one for item 1 (the terminal status, carrying C1,
C5, C6, C9 and the consequence that the `signals.payload->>'status'` series
changes shape at the deploy), one for item 2 (the reason column, carrying C11 to
C27 and the nine-member vocabulary). Expect roughly D517 and D518, but
**re-derive it**: two other sessions append to the same table with no locking.

Commit within seconds of the grep, so the race is seconds rather than the length
of the build. Every later commit cites these numbers, which is why they are
allocated first.

```powershell
git commit --only -F <msgfile> -- docs/work-inventory.md
```
Subject: `docs(inventory): allocate D5nn and D5nn for the Q1/Q2 build`

→ verify: `git show --stat HEAD` names exactly `docs/work-inventory.md`, and
`Select-String -Path docs/work-inventory.md -Pattern '\*\*D5nn\*\*'` finds both.

### S2. P1, the prefactor: extract `_has_unhit_target`

`src/booksmart/ai/orchestrator.py` ONLY. **This commit touches no test file, and
that is the whole point of it.**

Add, as a `@staticmethod` on `AIOrchestrator` immediately above
`_select_active_position` at `:1123`:

```python
    @staticmethod
    def _has_unhit_target(targets: object) -> bool:
        """True while the ladder still holds a target nothing has hit."""
        return any(
            isinstance(t, dict) and not t.get("hit")
            for t in (targets or [])
        )
```

Rewrite the two existing copies to call it:

- `:1138-1141` becomes `and self._has_unhit_target(s.get("targets"))`
- `:1195-1198` becomes `if not self._has_unhit_target(prior.get("targets")):`

Leave the explanatory comment at `:1199-1201` where it is; it explains the
`continue`, not the predicate.

→ verify, and all four are required:
1. `$env:PYTHONPATH="src"; python -m pytest tests -q` matches the S0 baseline
   exactly.
2. `git show --stat HEAD` names exactly one file.
3. **`git diff HEAD^ HEAD -- tests/` is EMPTY.** If it is not, you have found a
   change detector and the edit is the evidence. Stop, record which assert moved,
   and report it: do not fold the test edit into this commit.
4. `python -m ruff check --no-cache src scripts tests` clean.

Subject: `refactor(signals): extract the unhit-target predicate`

⚠️ Before reading any test edit as change-detector evidence, satisfy yourself the
move was behaviour-preserving. The two expressions are character-identical, so a
side-by-side read of the diff is enough here; a census of names would not be.

### S3. R1, the red tests for the terminal status

`tests/ai/test_orchestrator_lifecycle.py` ONLY. Reuse the file's existing
helpers: `_make_orchestrator:52` (returns the orchestrator and the captured
`SignalUpdated` list), `_drain:70`, `_long_signal:80`. Assert on the payload dict
the test itself inserted, on the captured events, and on the persisted row.
**Never on `orch._active_signals[...]`** (C30).

Tests 3 and 4 below are persistence tests and must take the file's `_init_bd`
fixture at `:320`, exactly as
`test_target_hit_persists_hit_flag_so_restart_does_not_refire:489` and
`test_stop_hit_persists_invalidation_so_restart_does_not_reactivate:459` do.
Those two are the structural template for the save, the rehydrate, and the
second-orchestrator check; `test_long_invalidated_signal_no_longer_checked:198`
is the template for test 2.

Four tests:

1. `test_a_fully_hit_ladder_closes_in_the_same_pass` - insert a two-target long,
   print through both targets in one call, drain, then assert the two
   `TARGET_HIT` events in order and `sig["status"] == "CLOSED"`.
2. `test_a_closed_signal_does_not_publish_a_later_stop_hit` - the defect itself.
   Complete the ladder, drain, clear the captured events, then print far below
   the stop, drain, and assert nothing was published and the status is still
   `CLOSED`. **This is the seam the trader observes**, and it is the test that
   matters most.
3. `test_a_closed_signal_is_not_rehydrated` - save the signal, rehydrate,
   complete the ladder, then build a second orchestrator and assert
   `rehydrate_active_signals()` returns 0. Pins that the close is persisted.
4. `test_a_rehydrated_complete_ladder_is_closed_and_persisted` - the existing
   dangling population. Save a payload whose targets are ALREADY `hit: True` and
   whose status is `ACTIVE`, rehydrate, then print a price that hits no new
   target and is nowhere near the stop. Assert nothing was published, and that a
   second orchestrator rehydrates 0. **This is the only test that kills the
   `mutated = True` mutant**, because no target flips in the closing pass.

Two existing tests are the controls and must NOT be edited:
`test_long_target_hit_publishes_with_index_and_sets_hit` (one of two rungs hit,
asserts `ACTIVE`) is the boundary arm one rung short of complete, and
`test_signal_without_targets_or_stop_skipped_silently:269-277` (`targets=[]`,
asserts `ACTIVE`) is what pins the non-empty half of the predicate.

Keep each docstring to at most 4 lines: the name carries the intent, and
`scripts/comment_budget.py` scores the added lines of a test-only commit at a 50%
share once net commentary passes 10 lines.

→ verify: `$env:PYTHONPATH="src"; python -m pytest tests/ai/test_orchestrator_lifecycle.py -q`
shows exactly these four failing, and paste the failure reason for each. Tests 1
and 2 fail on `INVALIDATED`/`ACTIVE` where `CLOSED` was expected; 3 and 4 fail on
a rehydrate count of 1.

Subject: `test(signals): pin the terminal status on a full ladder`

### S4. G1, the terminal status

Two files: `src/booksmart/ai/orchestrator.py` and `src/booksmart/core/types.py`.

In `check_signal_levels`, between the end of the target loop (`:4007`) and the
persist comment at `:4008`:

```python
                if targets and not self._has_unhit_target(targets):
                    signal["status"] = "CLOSED"
                    mutated = True
```

Nothing else. No `SignalUpdated`, no `observe_terminal`, no new `UpdateType`
(C5, C6). In `core/types.py:854`, correct the comment to name the four enum
members (C10) and change nothing else in that file.

→ verify:
1. The four new tests pass and the whole suite matches the S0 baseline plus four.
2. `python -m ruff check --no-cache src scripts tests` clean.
3. **Mutation pass**, each applied, confirmed to fail the named test, then
   reverted:

| mutant | must fail |
|---|---|
| drop `targets and ` | `test_signal_without_targets_or_stop_skipped_silently` |
| `not self._has_unhit_target(...)` to `self._has_unhit_target(...)` | `test_long_target_hit_publishes_with_index_and_sets_hit` |
| drop `mutated = True` | `test_a_rehydrated_complete_ladder_is_closed_and_persisted` |
| `"CLOSED"` to `"ACTIVE"` | `test_a_fully_hit_ladder_closes_in_the_same_pass` |
| move the branch below the `if mutated:` persist | `test_a_closed_signal_is_not_rehydrated` |
| drop `isinstance(t, dict)` from `_has_unhit_target` | see below |

The last one is expected to SURVIVE from `check_signal_levels`, and that is not a
defect in this change: a non-dict target aborts the whole per-signal body one
line earlier at `:3986` (`target.get("hit")` raises `AttributeError` into the
`except` at `:4012`), so the guard is unreachable from here. Run it anyway, and
if it survives from the other two call sites as well, **report it as a
pre-existing untested guard in the D-row and do not add an arm for it** - that
would be new coverage for old behaviour on a path this change did not alter.

Subject: `fix(signals): close a signal whose ladder has no unhit target`

### S5. R2, the red tests for the ATR reason

`tests/signals/test_minute_bar_atr_sources.py` ONLY.

⚠️ **Follow the file's own convention at its docstring `:25-27`: assert reason
values as STRING LITERALS, never by importing the constant.** A test asserting
`reading.reason == ATR_STALE` passes even when `ATR_STALE` is changed to
`"THIN"`, which is exactly the falsifiability this file already protects for the
tape names.

Add one helper beside `_series`:

```python
def _series_with_missing(present: list[int], *, newest_end: int = NOW) -> BarSeries:
    """Live buckets at the given slot offsets back from ``newest_end``.

    Slot 0 ends at ``newest_end``; a slot absent from ``present`` is a hole.
    """
    series = BarSeries(maxlen=10_000)
    for slot in present:
        base = 2000.0 + slot
        for bar in _bucket(
            newest_end - slot * BUCKET_SECONDS, source="live",
            high=base + 3 + slot * 0.1, low=base - 3, close=base
        ):
            series.upsert(bar)
    return series
```

Then one test per reason, each asserting both halves of the reading:

| test | arrangement | asserts |
|---|---|---|
| `test_an_empty_series_reports_no_series` | `BarSeries(maxlen=10)` | `points is None`, `reason == "NO_SERIES"` |
| `test_a_history_only_series_reports_no_bars_for_a_live_read` | `_series(["history"] * (ATR_PERIOD + 4))`, `sources=("live",)` | `reason == "NO_BARS"` |
| `test_a_stale_live_tape_reports_stale_and_not_thin` | the exact construction of `test_staleness_is_measured_on_the_requested_tape:204-215`, both the strict and the tolerant provider | strict: `reason == "STALE"`; tolerant: `points is not None` **and `reason is None`** |
| `test_too_few_buckets_report_thin` | `_series(["live"] * ATR_PERIOD)`, one bucket short | `reason == "THIN"` |
| `test_a_hole_in_a_sufficient_window_reports_gap` | `_series_with_missing([s for s in range(16) if s != 5])`, exactly `ATR_PERIOD + 1` present | `reason == "GAP"` |
| `test_a_flat_series_reports_degenerate` | `ATR_PERIOD + 1` contiguous buckets with `high == low == close` | `reason == "DEGENERATE"` |
| `test_a_wedged_series_reports_error_and_does_not_raise` | a local fake whose `latest()` raises | `reason == "ERROR"`, and `atr_points()` returns `None` |
| `test_atr_points_returns_exactly_the_reading_points` | one healthy series and one `NO_BARS` series | `atr_points(...) == atr_reading(...).points` in both |
| `test_every_atr_reason_is_a_distinct_string` | imports `ATR_REASONS` | `len(ATR_REASONS) == 9`, with the sorted set as the failure message |

⚠️ **The GAP case must hold EXACTLY `ATR_PERIOD + 1` buckets**, which is why it is
built from 16 slots with one hole rather than from 17 with two. That puts it on
the boundary, so the mutant that weakens `len(buckets) >= period + 1` to `>`
flips it to `THIN` and this test is what fails. Off the boundary the mutant
survives.

⚠️ **The STALE test's tolerant control is not optional.** Without it, a `None`
caused by too few buckets satisfies the assertion and the staleness guard is
never reached. The existing test's docstring at `:196-202` records that this
exact mutant survived once already.

→ verify:
`$env:PYTHONPATH="src"; python -m pytest tests/signals/test_minute_bar_atr_sources.py -q`
fails, and the stated reason is an `ImportError` on `ATRReading` / `ATR_REASONS`
at collection, which takes the whole file down. That is the expected red for a
new API; paste it.

Subject: `test(geometry): pin the reason an ATR read is absent`

### S6. G2, the reason vocabulary and the reading

`src/booksmart/signals/geometry.py` ONLY. Exactly C12, C13, C17 and C18: the nine
constants plus `ATR_REASONS` beside `STOP_SOURCE_*` at `:51-54`, the `ATRReading`
dataclass, `atr_reading_from_minute_bars`, `atr_from_minute_bars` reduced to a
one-line delegate, `MinuteBarATR.atr_reading` holding today's body, and
`MinuteBarATR.atr_points` reduced to a one-line delegate keeping its docstring
verbatim.

Keep every docstring to 3 lines or fewer and every comment block to 3 lines or
fewer, so `scripts/comment_budget.py` never engages its share cap.

→ verify:
1. The nine new tests pass, and every pre-existing test in
   `tests/signals/test_geometry_atr.py` and
   `tests/signals/test_minute_bar_atr_sources.py` still passes untouched. **If
   any pre-existing ATR test needed an edit, the delegation is not
   behaviour-preserving.** Stop and re-derive it.
2. Full suite matches the S0 baseline plus thirteen.
3. Mutation pass:

| mutant | must fail |
|---|---|
| swap `ATR_GAP` and `ATR_THIN` in the classifier | the GAP test and the THIN test |
| `len(buckets) >= period + 1` to `>` | the GAP test |
| delete the staleness branch | the STALE test |
| return `ATR_NO_BARS` where `ATR_NO_SERIES` is returned | the NO_SERIES test |
| invert `ATRReading(atr, None) if atr is not None` | the DEGENERATE test |
| `atr_points` delegating to `.reason` instead of `.points` | the delegate test, plus every pre-existing `atr_points` test |
| `except Exception` returning `ATRReading(None, None)` | the wedged-series test |

Subject: `feat(geometry): record why the ATR is absent`

### S7. R3, the red tests for persisting the reason

Three test files, no source files.

**`tests/test_signal_attempts_repo.py`**
- add `"atr_reason"` to the required column set at `:57`;
- add `test_atr_reason_round_trips`, mirroring `test_atr_points_round_trips:232`;
- extend `test_staging_attempt_stores_the_atr_too:288` with
  `atr_reason="STALE"` and an assertion on the stored value.

**`tests/ai/test_orchestrator_attempts.py`**
- extend the three existing seam tests with one assertion each:
  `test_no_signal_attempt_carries_the_atr:910` gains
  `assert rows[0].atr_reason is None`;
  `test_attempt_records_a_null_atr_when_the_provider_has_none:934` gains
  `assert rows[0].atr_reason == "UNATTRIBUTED"`;
  `test_a_failing_atr_provider_does_not_break_the_attempt:963` gains
  `assert rows[0].atr_reason == "ERROR"`;
- add a double that DOES expose the new method, and the test that pins it end to
  end. **This is the only test that kills the mutant where `_atr_reading`
  ignores the provider's `atr_reading` and falls through to `atr_points()`**,
  because all three existing doubles expose only `atr_points`:

```python
class _ReadingATR:
    """A provider that attributes its own absent reading."""

    def atr_points(self) -> float | None:
        return None

    def atr_reading(self) -> ATRReading:
        return ATRReading(None, "STALE")
```

  Then `test_a_providers_own_reason_reaches_the_attempt_row` asserting
  `rows[0].atr_reason == "STALE"`;
- add `test_an_attempt_with_no_provider_records_no_provider`, setting
  `orchestrator._atr_provider = None`, asserting
  `rows[0].atr_reason == "NO_PROVIDER"`.

**`tests/ai/test_mechanical_geometry.py`**
- `test_the_atr_provider_is_the_fallback_when_no_structure_exists:243` gains
  `assert signal["atr_reason"] is None`;
- `test_an_absent_atr_records_a_null_floor_and_still_emits:303` gains
  `assert signal["atr_reason"] == "NO_PROVIDER"`.

→ verify: each of the three files run alone fails, and each failure reason is
pasted. The repo file fails on a missing model attribute; the two orchestrator
files fail on `KeyError`/`None` where the reason was expected.

Subject: `test(signals): pin the ATR reason onto the attempt row`

### S8. G3, persist the reason

Seven files:

1. **`alembic/versions/0045_signal_attempts_atr_reason.py`** - new, per C23.
   `revision = "0045"`, `down_revision = "0044"`, module docstring at most 8
   lines citing the item-2 D-number.
2. **`src/booksmart/core/booksmart_data_models.py`** - `atr_reason =
   Column(Text, nullable=True)` after `atr_points` on both `SignalAttemptModel`
   (`:136`) and `StagingSignalAttemptModel` (`:185`), each with a comment of at
   most 2 lines; and correct the false clause in the existing comment at
   `:130-135` down to at most 3 lines (C27).
3. **`src/booksmart/signals/attempts.py`** - `atr_reason: str | None = None` on
   `AttemptRecord` after `:139`; the kwarg on `record_attempt` (`:166`) and its
   model kwarg (`:215`); the mapping in `_to_record` (`:416`); the kwarg on
   `record_staging_attempt` (`:453`) and its model kwarg (`:508`). Six sites,
   mirroring `atr_points` exactly. Do not add validation: `_validate_outcome` is
   not the precedent to follow here, because an unknown reason must reach the
   column rather than raise on the emission path.
4. **`src/booksmart/ai/orchestrator.py`** - extend the import at `:27`; add
   `_atr_reading` per C19; DELETE `_atr_points` (`:3811-3820`); rewrite `:2059`
   and `:3762` per C21; write `signal["atr_reason"]` beside
   `signal["atr_points"]` at `:3785-3787`.
5. **`src/booksmart/research/signal_capture.py`** - correct the superseded
   premise in the docstring at `:285-288` (C27), at most 3 lines.
6. **`scripts/signal_review_dossiers.py`** - append `atr_reason` to the
   `attempts` column list at `:33`. `:147` is unchanged.
7. Nothing else. **`_PASSTHROUGH_KEYS` in `websocket/serializers.py` is NOT
   touched** (C24).

Before deleting `_atr_points`, run
`Select-String -Path src,tests,scripts -Include *.py -Pattern '_atr_points' -Recurse`
and report the count. The only expected non-`src` hit is the prose mention in the
docstring at `tests/ai/test_orchestrator_attempts.py:940`, which stays.

→ verify:
1. All of R3 passes; full suite matches the S0 baseline plus the new test count.
2. `python -m ruff check --no-cache src scripts tests` clean.
3. **One head, and it is 0045**: `python -m alembic heads` prints exactly
   `0045 (head)`. If alembic will not start without a database URL, substitute
   two greps: `revision = "0045"` and `down_revision = "0044"` in the new file,
   and no other file in `alembic/versions/` declaring `down_revision = "0045"`.
4. Mutation pass:

| mutant | must fail |
|---|---|
| `_atr_reading` ignoring the provider's `atr_reading` | `test_a_providers_own_reason_reaches_the_attempt_row` |
| drop the `provider is None` branch | `test_an_attempt_with_no_provider_records_no_provider` |
| `ATR_UNATTRIBUTED` to `None` on a null value | `test_attempt_records_a_null_atr_when_the_provider_has_none` |
| `ATR_ERROR` to `ATR_UNATTRIBUTED` in the `except` | `test_a_failing_atr_provider_does_not_break_the_attempt` |
| drop `atr_reason=` from the `record_attempt` call | the three seam tests |
| drop the `atr_reason` mapping in `_to_record` | the three seam tests |
| drop the staging column | `test_staging_attempt_stores_the_atr_too` |
| drop `signal["atr_reason"]` at `:3785-3787` | both `test_mechanical_geometry.py` arms |

Subject: `feat(signals): persist the ATR reason beside the value`

### S9. W1, close the record

`docs/work-inventory.md` and `tasks/signal-q1q2-plan-2026-09-06.md` only.

Fill in the two D-rows allocated at S1 with what actually shipped: the file list,
the mutation results including any survivor and why it survived, the
`_atr_points` grep count, and the deploy state. Update this plan's `STATUS` block
to `complete` with the shas.

→ verify: `git show --stat HEAD` names exactly those two files, and
`git log --oneline -9` reads P1, R1, G1, R2, G2, R3, G3 in that order with W0
first and W1 last.

Subject: `docs(inventory): record the Q1/Q2 rulings and close the plan`

### S10. Deploy, and it is a SEPARATE decision

Do not fold this into S9. The build above is deploy-ready and changes nothing in
production until a deploy runs.

- The `atr_reason` column is additive and nullable, so migration `0045` is safe
  to apply ahead of the image that writes it.
- `scripts/deploy.ps1` builds, migrates from the freshly built image, then
  recreates. **Never run a bare `alembic upgrade head` against production and
  never run a bare `npm run build`**: `frontend/dist` is bind-mounted into the
  live caddy container and served per request, and only `deploy.ps1`'s
  `dist.next` indirection makes a build safe.
- The Claude Code safety classifier denies `deploy.ps1` unpredictably and a
  refusal is retryable rather than a fact about the command. If you attempt it,
  **report the attempt count**.
- Nothing in this plan requires the deploy to happen in the same session.

## Risks / escalation

### Effort: this must be implemented at `xhigh`, not `high`

This plan touches two of the named high-risk surfaces, and it touches both:

1. **The live emission and signal-lifecycle path.** `check_signal_levels` is
   called from the hot feed loop at `main.py:6481`, throttled to once per trade
   second, and the change writes a new terminal status inside it. The ATR half
   sets the stop distance on every emitted signal
   (`signals/geometry.py` `ATR_STOP_MULTIPLE`, `ATR_STOP_FLOOR_MULTIPLE`), and
   the reason travels through a duck-typed seam whose failures are swallowed by
   design.
2. **A schema migration**, `0045`, against the production `booksmart_data`
   schema on both attempts tables.

⚠️ **`tasks/signal-options-2026-09-06.md:90` recommends "build at `high`". That
recommendation is SUPERSEDED by this plan and must not be followed.** It was
written before the seam analysis in N1, which is the reason the effort has to go
up: the single most dangerous property of item 2 is that getting the seam wrong
takes the ATR dark on all three products with no error anywhere, and the same
`except Exception` that makes the pipeline robust is what makes the mistake
invisible.

No irreversible data operation is planned: nothing is purged, deleted or
rewritten, and the 22 historical rows are deliberately left alone (N3, C9).

### STOP conditions, checked against this plan

None of the five fire, and here is the check rather than the assertion:

- **`BaseFeed` / `BaseOptionsFeed`**: not touched. The change reaches
  `feeds/bars/series.py` only as a read in a test helper.
- **A Rithmic path in Python**: none added. Nothing here touches the bridge, NATS
  subjects, or any feed.
- **Writing `.env`**: none. No new environment variable and no config key. The
  reason vocabulary is a module constant, not a setting.
- **Deleting substantial logic that is not ours**: the only deletion is
  `AIOrchestrator._atr_points`, a ten-line private helper whose entire body moves
  into `_atr_reading` in the same commit. That is "replace, do not accumulate",
  not a removal. If the grep at S8 finds a caller outside the two known sites,
  **stop and report rather than deleting**.
- **A test failing before the work starts**: S0 step 2 is the gate. If the
  baseline is red, stop.

### Hard stops during implementation

Any of these means stop and report, not push through:

1. The prefactor at S2 forces an edit to an **assert** in any test file. That is
   change-detector evidence and it changes what the rest of the plan should do.
2. A pre-existing ATR test needs an edit at S6. The delegation was supposed to be
   behaviour-preserving; if it is not, the reduction is wrong.
3. `python -m alembic heads` prints two heads. Another session has allocated a
   revision; re-chain rather than merging heads blind.
4. A pre-commit gate refuses and the fix is not obvious. **`--no-verify` is never
   the answer**, and neither is deleting the check. The four gates are encoding,
   ruff on staged Python, comment budget, and test hygiene, in that order
   (`scripts/hooks/pre-commit:54`, `:68`, `:78`, `:83`).

### Concurrency on this working tree

Two other sessions are editing this tree with no branches.

- Every commit is `git commit --only -F <msgfile> -- <explicit paths>`. Never
  `git add -A`, never `git stash`: a stash takes the other sessions' work with
  it.
- **The `Dnnn` allocation at S1 is a race.** Grep and commit in the same breath.
  If the numbers collide, take the next free pair and re-cite them everywhere
  downstream.
- **The alembic revision at S8 is the same race.** Re-run the head check
  immediately before committing, not only when writing the file.
- `git commit --only` builds a temporary index and the hooks score that index, so
  the gates see the `--only` set and not the other sessions' edits. That is the
  intended behaviour; do not widen the path list to "make the hook see
  everything".

### Product-visible changes, both small and both worth naming

- **A Telegram signal card can now read `Status: CLOSED`.**
  `telegram/formatters.py:604-606` renders any non-`ACTIVE` status verbatim, so a
  re-rendered card shows the new word. The shape is not new (it already renders
  `Status: INVALIDATED`), but this is text a trader reads, and by the operator's
  own rule a decision whose product is text a human reads belongs to the
  operator. **Ship it and flag it in the report**; do not invent a friendlier
  word without being asked.
- **The dashboard stops flipping a completed winner to `INVALIDATED`.** That is
  the repair, not a side effect: `frontend/src/store/signals.ts:116-119` already
  returns `HIT` for a complete ladder, and the late `STOP_HIT` that overwrote it
  can no longer happen. No frontend change and no frontend build.

### Analysis discontinuities the change creates

Both are consequences of shipping, not defects, and both must be written into the
D-rows so the next reader hits them rather than re-deriving them:

- **The `signals.payload->>'status'` series changes shape at the deploy.** Before
  it, a completed ladder that later touched its stop reads `INVALIDATED`; after
  it, `CLOSED`. Any analysis spanning the boundary splits at it. The 22 existing
  rows are not rewritten.
- **The weekly signal review's "invalidated" count drops.**
  `scripts/score_week_signals.py:387` keys off the literal `INVALIDATED`, so the
  first review after the deploy is not comparable with the one before it. The
  review runs every weekend (D506), so this lands within seven days.

### Residual technical risks

- **The seam is duck-typed and its failures are silent.** `_atr_reading` reaches
  `atr_reading` through `getattr` precisely so that a provider without it keeps
  working (N1). The residual case is a provider that HAS the method and raises
  inside it: that is caught and becomes `ERROR`, which is correct but means a
  broken reason implementation reports as a stale feed. The
  `test_a_providers_own_reason_reaches_the_attempt_row` arm is what keeps the
  happy path honest.
- **The new terminal branch sits inside a `try` that swallows everything**
  (`ai/orchestrator.py:4012`). If it raised, the whole per-signal body would be
  skipped for that tick with only a warning. It is two statements and one call to
  a helper that cannot raise on a list, so the exposure is small, but do not grow
  the branch later without revisiting this.
- **`_active_signals` is never pruned**, so `CLOSED` entries persist for the
  process's life exactly as `INVALIDATED` ones already do (N2). No new growth,
  one dict lookup and a `continue` per tick.
- **`AttemptRecord` gains a field.** It must be appended AFTER `atr_points` so
  any positional construction keeps working; it has a default, so every existing
  caller is unaffected.
- **The comment budget scores the new migration.** `0041`'s 45-line docstring is
  the precedent and would be refused. Keep the new one at 8 lines and put the
  rationale in `docs/work-inventory.md` (C23).
- **The Bash tool has silently executed nothing on this host before**, which makes
  a green gate indistinguishable from an unrun one. S0 step 1 is the probe, and it
  must have a side effect.

### One unresolved conflict, for the operator

A session-level instruction in this run asks for a
`Co-Authored-By: Claude ...` / `Claude-Session: ...` footer on every commit.
**This repo refuses that mechanically**: `scripts/hooks/commit_msg_check.py:36`
lists `co-authored-by: claude` in `ATTRIBUTION` and `:139-140` fails the commit,
and both `AGENTS.md` and the global instructions forbid AI attribution footers
outright.

The plan therefore writes **no** attribution footer (C32). The conflict is
reported to the operator rather than resolved by bypassing the hook, disabling
it, or editing it. If the operator wants the footer, that is a change to
`scripts/hooks/commit_msg_check.py` and to two instruction files, and it is their
call, not the implementer's.
