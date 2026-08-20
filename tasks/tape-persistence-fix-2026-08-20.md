# Fix the tape-persistence outage: fail closed, and make the writer's absence visible

STATUS: COMPLETE IN TREE, NOT DEPLOYED
LAST UPDATED: 2026-08-20, 06:25Z

Written as its own spec rather than into `tasks/todo.md` because two sessions share this working
tree with no branches and `todo.md` is the shared file. This is the task's own spec file, which is
what the progress-log rule actually requires.

The incident and its root cause are `docs/tape-persistence-outage-2026-08-19.md`. Read that first;
this file is the work, not the diagnosis.

## DONE

- `44e049a` diagnosis written into `docs/tape-persistence-outage-2026-08-19.md` section 5.
- `33ee658` this spec.
- `6308436` eleven tests, red, committed alone. Each failed for the reason it names: the guard
  function absent, `main()` not calling it, the `recorder.enabled` key absent, no threshold reading
  `recorder.write_errors`.
- `d92140b` the boot guard. `main._require_postgres_for_recorder`, called at `main.py:2202`.
- `9c9b82d` the monitoring half. `recorder.enabled` published unconditionally and outside the `try`,
  plus the first threshold on `recorder.write_errors`.
- `f1962d6` decision row, renumbered to **D293**. It was allocated as D292 and the other session
  committed a chart row under the same number in the same file, sweeping this row into their commit
  `01291ee`; the number moved rather than the content. This is the shared-counter race `AGENTS.md`
  warns about, hit live.
- Eleven mutants, applied, killed and reverted individually, tree verified clean after each. Two
  aimed at the positive controls. One (moving the gauge inside the `try`) killed the wrong test, so
  a ninth was written to pin the outside-the-`try` placement on its own.
- Gates: `python -m ruff check src scripts tests` clean; `PYTHONPATH=src python -m pytest tests -q`
  gives 5997 passed, 27 skipped in 540 s. The 7 failures in `tests/test_liquidity_frame_retention.py`
  are the other session's deliberate red commit `894c136` against `indicators/liquidity/heatmap.py`,
  which this change does not import.

## NEXT

Nothing in this task. The change is code rather than a bind mount, so it reaches production only on
the image rebuild, and running that is the operator's call to make now rather than a step here:

    powershell -File scripts/deploy.ps1

Read section 7 of the incident document before running it. A product whose Postgres is slow to
recover now crash-loops instead of booting degraded, which is the intended behaviour and will look
like a regression to anyone who has not read that section.

## DECIDED

**D1. Fail closed, not recover-in-place.** Options were: raise the 60 s budget, fail closed, or make
`postgres_ready` recoverable at runtime. Raising the budget only moves the cliff, because a
crash-recovering Postgres has no bounded start time. Recovering in place is correct and much the
largest: the recorder stack is built once and captured by roughly twenty-five closures, so making it
appear later means re-wiring all of them. Failing closed reuses `restart: unless-stopped`, which is
already a retry loop with exponential backoff, and needs no new subsystem.

**D2. This supersedes a recorded decision and therefore needs its own row.**
`tasks/d220-postgres-not-ready-on-autoheal-2026-08-13.md:154` states the fallback deliberately: "The
60 s ceiling means a genuinely dead database delays the degraded boot by a minute rather than
blocking it." That was a considered call, so this is a reversal rather than a bug fix, and the
design principles require the decision to change before the code does. A `Dnnn` row is allocated in
`docs/work-inventory.md` at step 6.

**D3. The trade is named rather than hidden.** Failing closed converts invisible data loss into
visible total outage. During this incident the live product kept working, so the cost is real: a
crash-loop takes down Telegram delivery and the WebSocket feed too. It is still the right call,
because a trading-intelligence system that silently records nothing is worse than one that is
plainly down, and because the crash-loop is bounded by Docker's own backoff.

**D4. The guard is its own function, not a branch inside `_build_recorder_stack`.** The builder has
the right predicate already, but three things argue against putting it there: a builder that kills
the process is a surprising shape; `test_warn_logged_when_store_is_enabled_but_inert` pins the
existing `postgres_ready=False` return and its subject is the heatmap warning, not this; and the
readiness decision belongs next to the readiness check. So a new module-level
`_require_postgres_for_recorder` sits at the `main.py:2200` call site. All twenty existing tests in
`tests/heatmap/test_store_wiring.py` stay untouched.

**D5. Scope of the guard is the recorder predicate, not "Postgres at all".** It fires only when
`feed_mode == NATS and (recorder_enabled or heatmap_store_enabled)`. A local
`FEED_MODE=synthetic python -m booksmart` run without a database still boots, which `AGENTS.md`
documents as a supported way to run the pipeline.

**D6. No threshold on `recorder.enabled`, and the reason is stated rather than skipped.** The gauge
is published unconditionally because the observability defect is real: with no writer,
`_collect_recorder_metric` returned at its `None` gate and every recorder series simply stopped
existing, so no rule could fire on one. A vanished series is not a zero. But `RECORDER_ENABLED=false`
is a legitimate configuration, and this seam cannot tell deliberate-off from failure without
plumbing settings through the `MonitoringService` constructor. Fix A removes the failure case, so
the gauge is kept as the RECORD and the page is left to the unambiguous condition below.

**D7. The page is on `recorder.write_errors`.** It is collected today (`service.py:711`) and no
threshold reads it, so "the writer is alive and every flush is failing" is the half of "the tape is
not being stored" that fix A does not cover. `delta_gt 0` matches the shape the two existing
counter rules already use.

## OPEN

- Whether this has bitten before. No search for earlier multi-hour gaps in `trades` has been run,
  and the readiness gate has existed since 2026-08-13, so every unclean restart since then was a
  chance to hit it.
- Whether the 19 August tape is recoverable from the Rithmic history plant. Not part of this task.

## Steps

1. Spec written and committed. Verify: the file is in `git log`.
2. Red tests, committed alone. Verify: the run fails on the missing guard, not on an assertion.
3. Implement both fixes. Verify: the same run passes.
4. Mutate each guard separately, applied, killed, reverted. Verify: each mutation kills exactly one
   test and leaves the rest green.
5. Full gates. Verify: `PYTHONPATH=src python -m pytest tests -q` and
   `python -m ruff check src scripts tests`, output shown.
6. `Dnnn` row in `docs/work-inventory.md` recording D2's reversal. Verify: the row cites D220.
7. Update `docs/tape-persistence-outage-2026-08-19.md` section 7 from "not applied" to what shipped.
