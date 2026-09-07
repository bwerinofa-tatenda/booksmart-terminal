# Build review, Q1/Q2 signal build (Fable leg)

```
STATUS: COMPLETE
TOOLS: Bash executes (side-effect probe: file written to scratchpad and echo returned). PowerShell available. Docker DOWN, no container/DB probe possible.
RANGE: 36b1da77^..7f3908ca (nine commits W0 P1 R1 G1 R2 G2 R3 G3 W1); all citations against 7f3908ca
DONE: gates (suite, ruff, alembic heads); 26 mutants applied in memory, 20 claimed kills reproduced, 2 survivors confirmed against the whole suite; CME-break simulation; live-path reads of the consumers; 3 MAJOR, 4 MINOR, verdict SHIP with three pre-review items
NEXT: nothing; the caller adjudicates against the other leg. Tree untouched: git status --short -- src tests alembic scripts is empty
```

Reviewer: Fable 5.1, blind leg. Second leg on another model reads the same range concurrently.

## Findings (appended as established; ranked at the end)


### Gate results (run 2026-09-07, working copy byte-identical to 7f3908ca on all 13 build files: `git diff --stat 7f3908ca -- <build files>` empty)

- Full suite: `PYTHONPATH=src python -m pytest tests -q -p no:cacheprovider` -> `7749 passed, 1 skipped, 26 deselected, 242 warnings in 246.54s`, exit 0. Matches the plan's S8 count exactly.
- `python -m ruff check --no-cache src scripts tests` -> `All checks passed!`, exit 0.
- `PYTHONPATH=src python -m alembic heads` -> `0045 (head)`, one head. `0044` is `0044_mech_directive_inputs.py` (the plan's own name for it is correct; the brief's is not load-bearing).

### Mutation pass (APPLIED, in memory)

`scratchpad/mutate_q1q2.py` patches the function source at import time (`inspect.getsource` + text replace + `exec` + `setattr`) and runs pytest in the same process. No repo file is written; `git status --short` on the three source files is empty afterwards. Each mutant ran in its own subprocess. Baseline over the three target sets: 113 passed.

Test sets: G1 = `tests/ai/test_orchestrator_lifecycle.py`; G1-wide adds `test_mech_candidate.py` and `test_reversal_surfacing.py` (73 tests, every file that reaches `_has_unhit_target`); G2 = `tests/signals/test_minute_bar_atr_sources.py` + `tests/signals/test_geometry_atr.py` + `tests/ai/test_mechanical_geometry.py`; G3 = `tests/ai/test_orchestrator_attempts.py` + `tests/ai/test_mechanical_geometry.py` + `tests/test_signal_attempts_repo.py` (61 tests).

| mutant | plan STATUS claim | my result | killers |
|---|---|---|---|
| G1 drop `targets and` | killed by exactly `test_signal_without_targets_or_stop_skipped_silently` | REPRODUCED, 1 failed | exactly that test |
| G1 drop `not` | killed, 7 | REPRODUCED, 7 failed | incl. `test_long_target_hit_publishes_with_index_and_sets_hit` |
| G1 drop `mutated = True` | killed by exactly `test_a_rehydrated_complete_ladder_is_closed_and_persisted` | REPRODUCED, 1 failed | exactly that test, so the "only arm" claim holds |
| G1 `"CLOSED"` to `"ACTIVE"` | killed, 4 | REPRODUCED, 4 failed | the four new tests |
| G1 branch moved below the persist | killed, 2 | REPRODUCED, 2 failed | `test_a_closed_signal_is_not_rehydrated`, `test_a_rehydrated_complete_ladder_is_closed_and_persisted` |
| G1 drop `isinstance(t, dict)` | SURVIVED the whole suite | REPRODUCED over G1-wide (73 passed); whole-suite run below | none |
| G1 (mine) persist only while still `ACTIVE`, so the close never reaches the row | not claimed | KILLED, 2 failed | the same two persistence tests |
| G2 swap GAP/THIN | killed by exactly the two named | REPRODUCED, 2 failed | `test_too_few_buckets_report_thin`, `test_a_hole_in_a_sufficient_window_reports_gap` |
| G2 `>=` to `>` | killed by exactly the GAP test | REPRODUCED, 1 failed | exactly `test_a_hole_in_a_sufficient_window_reports_gap` |
| G2 (mine) `period + 1` to `period` | not claimed | KILLED, 1 failed | exactly `test_too_few_buckets_report_thin`, so the THIN arm sits on its boundary too |
| G2 delete the staleness branch | killed, 3 | REPRODUCED, 3 failed | the new STALE test plus two pre-existing staleness tests |
| G2 NO_BARS where NO_SERIES | killed by exactly the NO_SERIES test | REPRODUCED, 1 failed | exactly `test_an_empty_series_reports_no_series` |
| G2 invert `if atr is not None` | killed, 9 | REPRODUCED, 9 failed | incl. `test_a_flat_series_reports_degenerate` |
| G2 (mine) healthy reading carries `ATR_DEGENERATE` as its reason | not claimed | KILLED, 1 failed | exactly `test_a_stale_live_tape_reports_stale_and_not_thin` (its tolerant control asserts `reason is None`) |
| G2 `atr_points` returns `.reason` | killed, 6 | REPRODUCED, 6 failed | the delegate test, the wedged test, four pre-existing |
| G2 `except` returns `ATRReading(None, None)` | killed by exactly the wedged test | REPRODUCED, 1 failed | exactly `test_a_wedged_series_reports_error_and_does_not_raise` |
| G3 `_atr_reading` ignores `atr_reading` | killed by exactly `test_a_providers_own_reason_reaches_the_attempt_row` | REPRODUCED, 1 failed | exactly that test, so the "only arm" claim holds |
| G3 drop the `provider is None` branch | killed, 2 | REPRODUCED, 2 failed | `test_an_attempt_with_no_provider_records_no_provider`, `test_an_absent_atr_records_a_null_floor_and_still_emits` |
| G3 UNATTRIBUTED to None | killed by exactly one | REPRODUCED, 1 failed | exactly `test_attempt_records_a_null_atr_when_the_provider_has_none` |
| G3 (mine) healthy value carries UNATTRIBUTED | not claimed | KILLED, 2 failed | `test_no_signal_attempt_carries_the_atr`, `test_the_atr_provider_is_the_fallback_when_no_structure_exists` |
| G3 ERROR to UNATTRIBUTED in the `except` | killed by exactly one | REPRODUCED, 1 failed | exactly `test_a_failing_atr_provider_does_not_break_the_attempt` |
| G3 drop the `atr_reason=` kwarg | killed, 4 | REPRODUCED, 4 failed | the three seam tests plus the NO_PROVIDER arm |
| G3 drop the `_row_to_record` mapping | killed, 5 | REPRODUCED, 5 failed | the same four plus `test_atr_reason_round_trips` |
| G3 drop `signal["atr_reason"]` in the geometry path | killed, 2 | REPRODUCED, 2 failed | exactly both `test_mechanical_geometry.py` arms |
| G3 drop the staging column | killed, 2 | NOT RE-RUN. A mapped SQLAlchemy column cannot be removed in memory after declaration. Analytic: `record_staging_attempt` passes `atr_reason=` to the model constructor, so a missing column raises `TypeError` there, which is the failure the plan quotes | - |
| G3 (mine) rich seam's POINTS discarded: `return reading()` to `return ATRReading(None, reading().reason)` | not claimed | **SURVIVED** G3 (61 passed); whole-suite run below | none |

20 of the 21 claimed results reproduced exactly; the 21st (staging column) is analytic. Two survivors, one of them new, are findings below.

### Whole-suite confirmation of the two survivors (APPLIED, background, 600 s budget)

- `G3-reading-points-dropped` over `tests`: `7749 passed, 1 skipped, 26 deselected, 243 warnings in 230.79s`, rc 0, `MUTANT APPLIED` printed once. **SURVIVED the whole suite.**
- `G1-drop-isinstance` over `tests`: `7749 passed, 1 skipped, 26 deselected, 243 warnings in 226.73s`, rc 0, `MUTANT APPLIED` printed once. **SURVIVED the whole suite**, which reproduces the plan's own report of it.
- `git status --short -- src tests alembic scripts` afterwards: empty.

### Measurement: what `atr_reason` says across the nightly break, a hole, and a cold start (APPLIED: `scratchpad/sim_break.py`, the shipped `MinuteBarATR.atr_reading` unmodified, `sources=("live",)`, `staleness_s=180`)

```
A. nightly 60-minute break [BREAK, BREAK+3600), tape otherwise full for 8h before
  reopen    -45 min: STALE
  reopen    +15 min: THIN
  reopen   +225 min: value 11.85
B. one hole of k buckets ending 2 buckets before now, tape otherwise full
  k=1: GAP
  k=2: GAP
  k=3: THIN
  k=4: THIN
C. cold start: only the newest k whole buckets exist
  k= 1..14: THIN
  k=15: value 11.88
```

The break reads `STALE` while it is open and `THIN` for 3 h 45 min after it reopens. It never reads `GAP`. `GAP` fires only for a hole of one or two buckets (15 to 30 minutes) inside an otherwise full window. A cold start reads `THIN` for the same 3.5 hours.

## Ranked findings

Citations are against `7f3908ca`. The working copy of every file cited is byte-identical to that revision (`git diff --stat 7f3908ca -- <file>` empty for the 13 build files plus `main.py`, `telegram/`, `websocket/`, `signals/repository.py`, `research/signal_outcomes.py`, `scripts/score_week_signals.py`).

### MAJOR 1. The `GAP` reason cannot see the nightly CME break, so the column does not answer the question the plan built it to answer. The plan is wrong, not the code.

- **Where.** `tasks/signal-q1q2-plan-2026-09-06.md:516-518` (N9): "The nightly CME break lands in the third branch [a gap]. Separating the second from the third is what lets the column answer how much of the residual is a cold series versus a scheduled break." `docs/work-inventory.md:548` (D520) repeats it: "the nightly CME break lands in the second branch" of `_trailing_contiguous`. The classifier is `signals/geometry.py:262`, `ATR_GAP if len(buckets) >= period + 1 else ATR_THIN`.
- **Why it is wrong.** The window is `(period + 3) * step` = 17 buckets (`geometry.py:332`), 15 contiguous are required, so the length test fires first whenever more than two buckets are missing. The plan's own premise row at `:576` states exactly that ("at most 2 buckets may be missing before the length test fires ahead of the gap test") and N9 contradicts it in the same document. The break is four buckets.
- **Measured** (block above): the break is `STALE` then `THIN` for 3 h 45 min; a restart is `THIN` for 3 h 30 min; `GAP` is a sub-31-minute feed hole. Both populations the column was meant to separate read `THIN`.
- **Cost if it ships as recorded.** The first weekly review that reads `atr_reason` (the deferred `STALE` gate re-enters after it, `tasks/signal-options-2026-09-06.md:48-53`) will attribute the nightly post-break block to a cold series, and will find `GAP` nearly empty and conclude the break is not in the data. The `STALE` value, which is the only one O1 was about, is correct and is unaffected.
- **Which side is the defect.** The code does what C15 asked and the tests pin the boundary correctly (my `>= period + 1` to `>= period` mutant is killed). Correct N9 and D520 to say what `GAP` measures, and decide whether a break needs its own classification (a hole whose position, not count, is the discriminator) or whether `THIN` plus the timestamp is enough. That is a design call for the operator; my recommendation is to record it and not build more until the column has a week of data, which is what the plan already says about the gate.

### MAJOR 2. `scripts/score_week_signals.py` will report every `CLOSED`-then-stop-touched signal as two "unexplained" clashes on the next weekly review. D519 describes this number wrongly.

- **Where.** `scripts/score_week_signals.py:372-374` (the "stop" field) and `:387-391` (the "status" field), both inside `disagreements()`. D519 (`docs/work-inventory.md:547`) says the consequence is that "the weekly review's 'invalidated' count drops, because `:387` keys off the literal `INVALIDATED`". `:387` is not a count. It is a clash detector: `invalidated = item.row.status == "INVALIDATED"; if invalidated != tape_stop: out.append(_row(item, "status", ...))`.
- **Mechanism.** `tape_stop` is `item.score.stop_hit_at is not None`, and `stop_hit_at` is the plain first touch anywhere in the forward window (`research/signal_outcomes.py:204`, `_first_touch(ordered, stop_touched)`), with no regard to whether the ladder had completed first. After the deploy a completed ladder that later touches its stop has `status == "CLOSED"` and no `STOP_HIT` event, so `tape_stop=True`, `live_stop=False`, `invalidated=False`: both the "stop" row and the "status" row fire. `_reason` (`:452-458`) then goes to `_tape_only` (`:480-487`), where `_live_stamp(members, "stop")` is `None` because no `STOP_HIT` exists, so both rows are labelled `("unexplained", "the bars reach this level and nothing was written")`. Before the deploy these signals were `INVALIDATED` with a `STOP_HIT`, so both comparisons agreed and no row was written.
- **Population.** Exactly the class the fix was built for: 22 rows in the last review window per the plan. Up to 44 new "unexplained" rows, in the class the review procedure treats as needing a diagnosis.
- **Cost if it ships.** Nothing in production. The operator hits it on the next scheduled run (D506, every weekend). ANALYTIC on the row count (no DB here to re-score); the code path is read end to end and quoted above.
- **Fix, one condition.** In `disagreements`, when `item.row.status == "CLOSED"` (or when every target verdict is `HIT_BEFORE_STOP`) skip the stop and status comparisons for a stop touch later than the last target touch. This file is outside the build's scope, so it is a plan omission rather than a diff defect; it should land before the next review runs, and it can be done in the review-script commit rather than in a deploy.

### MAJOR 3. Test strength: the production ATR seam has no test in which a healthy value survives it. A mutant that discards the points on that seam survives the whole suite.

- **Mutant.** `ai/orchestrator.py:3823-3841` `_atr_reading`, `return reading()` to `return ATRReading(None, reading().reason)`. APPLIED, whole suite: 7749 passed.
- **Why it survives.** Production wires `MinuteBarATR` as the provider (`main.py:2455-2459`, passed at `:3201`, `:3246`, `:3332`), and `MinuteBarATR` exposes `atr_reading` (`geometry.py:322`), so every production read takes the `reading()` branch. `MinuteBarATR(` occurs 20 times under `tests/`, all in `tests/signals/test_minute_bar_atr_sources.py`, and 0 times in any orchestrator test. The only orchestrator-side double that exposes `atr_reading` is `_ReadingATR` (`tests/ai/test_orchestrator_attempts.py`, diff `:534-541`), and it returns `ATRReading(None, "STALE")`. Every assertion that a healthy value reaches the attempt row (`atr_points == pytest.approx(2.5)`) or the geometry (`test_mechanical_geometry.py`, `_FixedATR`) runs through the legacy `atr_points` branch that production never takes.
- **What the STATUS block's "only arm that can see it" claim covers.** It covers the REASON reaching the row, and I reproduced that kill exactly. It does not cover the VALUE, which is the half the volatility floor and the stop geometry read.
- **Cost if it ships.** None today: the code is correct and I read it. The cost is that the failure class N1 was written to prevent, "the ATR would go dark on all three products with no error anywhere", now has a green path through the suite: a regression in the rich branch nulls `atr_points` on every attempt row and every signal's floor, with 7749 passing.
- **Fix, one arm.** A double whose `atr_reading` returns `ATRReading(2.5, None)`, asserting `rows[0].atr_points == pytest.approx(2.5)` and `rows[0].atr_reason is None`; or better, one test in `test_orchestrator_attempts.py` that wires a real `MinuteBarATR` over `_series(["live"] * (ATR_PERIOD + 4))` and asserts the row carries a positive value, which pins the seam as deployed rather than as duck-typed.

### MINOR 4. `scripts/signal_review_dossiers.py:33` now selects `atr_reason`; run against production before migration 0045 is applied it exits with `column "atr_reason" does not exist`.

`query()` raises `SystemExit` on a nonzero psql return (`:49-50`). The migration is applied by the deploy (S10); the review runs from the tree. PLAUSIBLE (no DB here; Postgres semantics are not in doubt). Order S10 ahead of the next review, or note it in S10. No code change wanted.

### MINOR 5. A comment two lines above the new `atr_reason=` write states the premise D520 refutes.

`ai/orchestrator.py:2065-2067`: "emission is conditional on the ATR, so emitted rows sample exactly the instants where it was present". D520 records this as false (the floor fails open, `EmissionInputs` carries no ATR field). The implementer left it on scope grounds and recorded it. It is now the only place in `src/` still asserting it, sitting on the line a future reader of the column will open first. One-line fix.

### MINOR 6. The `isinstance(t, dict)` survivor is pre-existing, but the prefactor widened what it guards.

Dropping it survives the whole suite (APPLIED, 7749 passed). In `check_signal_levels` it is unreachable, because a non-dict target aborts the per-signal body one line earlier at `:4007` (`target.get("hit")`), which is the plan's argument and it is right. But `_select_active_position:1152` and `_invalidate_opposing_active_signals` reach the same helper with no such pre-abort, and neither has an arm with a non-dict target. Whether any production payload carries one cannot be checked here (Docker down). Recorded correctly by the plan; cost is one arm if anyone wants the guard to mean something.

### MINOR 7 (taste). `test_every_atr_reason_is_a_distinct_string` pins `len(ATR_REASONS) == 9`.

The distinctness assertion is behaviour (two constants collapsing onto one string would corrupt the column). The count is a structure pin that fails on every legitimate tenth reason and catches nothing the distinctness half does not. The plan asked for a closed vocabulary, so this may be intended; discount accordingly.

## Refuted suspicions (each checked, each fine)

- **D519's "PRODUCT-VISIBLE: a re-rendered Telegram card can now read `Status: CLOSED`" cannot happen, and the operator item is moot.** `format_signal` (`telegram/formatters.py:604-606`) is called only from `bot.broadcast_signal` (`telegram/bot.py:585`) and `broadcast_signal_staging` (`:598`); the sole caller of `broadcast_signal` in `src/` is `main.py:5826`, in the specialist live-signal loop, with the signal just generated. Lifecycle pings go through `format_signal_update` (`formatters.py:612-625`), which renders no status. `CLOSED` is written only by the lifecycle tick after generation, so no card can carry it. The record should say so rather than flag it.
- **The `TARGET_HIT` handler losing the signal because it is already `CLOSED` when the handler runs.** `on_signal_update` (`main.py:5040-5048`) and `serialize_signal_updated` (`websocket/serializers.py:444`) read only the event. `get_active_signals(` has no caller in `src/`.
- **`check_confirmation` writing `INVALIDATED` over a `CLOSED` signal (`orchestrator.py:3466`, no status check).** No caller in `src/`; grep returns only the definition. Unreachable in production.
- **Terminal branch position.** The path sampler runs at `:3977-3980`, before the stop check, so the completing print is observed and finalised (C6). The dirty flush loop (`:4142-4149`) reads `_active_signals` by id, not by status, so a dirty `CLOSED` path still flushes. The branch sits after the target loop and before the single persist (`:4029-4035`); moving it below the persist is killed by two tests, and my "close without persist" mutant is killed by the same two.
- **Rehydration.** `signals/repository.py:203` and `:505` filter `payload.get("status") != "ACTIVE"`; pinned by `test_a_closed_signal_is_not_rehydrated`. Rows older than 24 h are never rehydrated (`orchestrator.py:4170`), so any dangling `ACTIVE` row older than a day at deploy stays `ACTIVE` in the DB. Consistent with forward-only (C9); the record does not say it, and nothing on the emission path reads it.
- **Migration 0045.** Differs from `0041` only in the revision pair, the column name and the type (diff in the gate section). Both tables, `ADD COLUMN IF NOT EXISTS ... TEXT`, nullable, downgrade drops both, `alembic heads` prints `0045 (head)` alone. Could not be applied here (Docker down).
- **`_PASSTHROUGH_KEYS`.** `websocket/serializers.py` is not in the range and `atr_reason` does not occur in it (C24 held).
- **The six writer sites in `signals/attempts.py`.** All in the diff; dropping the `_row_to_record` mapping is killed by 5 tests, dropping the kwarg by 4.
- **The `except Exception` in `_atr_reading`** (`:3838-3841`): a provider whose `atr_reading` raises records `ERROR`, pinned; a provider whose `atr_reading` returns the wrong shape raises `AttributeError` at `reading.points` OUTSIDE that except, in `_record_attempt_safely:2068` (loses the attempt row) and `_apply_mechanical_geometry:3773` (declines the signal). Only `MinuteBarATR` exists in production and it returns `ATRReading`, so this is a shape a test double could produce and nothing else; not a finding.
- **STALE versus THIN boundary.** The tolerant control in `test_a_stale_live_tape_reports_stale_and_not_thin` asserts `reason is None` on the healthy side, and my "healthy reading carries a reason" mutant is killed by exactly it.
- **Resilience.** No added `assert` reads private state (grep of the range diff for `assert ... <obj>._x`: no matches). `orch._active_signals[...] = sig` and `orchestrator._atr_provider = ...` are ARRANGE. No `pytest.mark` in any added line, so every new test is small by the directory default; no function-level timeout; the only sleep is `asyncio.sleep(0)`. `_init_bd` is in-memory SQLite and is the pre-existing pattern of both files.
- **Prefactor.** `aed11688` touches one file; `git diff aed11688^ aed11688 -- tests/` is empty; the helper is the two-site expression verbatim.

## Trace to request

- **Plan to diff.** C1 to C32 against the 958-line range diff: every C-item is implemented, and the 13 files touched are the plan's file list; nothing unasked is in the diff. The two operator-flagged consequences in D519 are the wrong two: the Telegram one is moot (refuted above) and the scorer one is understated (MAJOR 2).
- **Operator's words.** `tasks/signal-options-2026-09-06.md` ratifies Q1/O1 and Q2/O2 and defers the `STALE` gate behind a week of column data (`:48-53`). The build honours that; the column's `STALE` value is correct. What the operator was promised for the break is not what the column delivers (MAJOR 1), and that promise is the plan's, made on a premise its own table contradicts.
- **Production population under the OLD code.** 22 `INVALIDATED`-after-complete-ladder rows: left deliberately (C9), and they are what will surface in MAJOR 2. Dangling `ACTIVE` rows: closed on the first tick after deploy only if under 24 h old at restart; older ones stay `ACTIVE`. `atr_reason`: NULL on every row before the first post-deploy write, as D520 says.
- **The three unapplied items.** (1) The `isinstance` survivor: correctly reported, pre-existing, MINOR 6. (2) The stale prose sites: `tests/ai/test_orchestrator_attempts.py:953` docstring and `orchestrator.py:2065-2067`; the second is MINOR 5 and worth one line now. (3) Deploy S10: the caller's; MINOR 4 is the only ordering note I add.

## Verdict

**SHIP the code; the deploy is not blocked.** Nothing in the range is a defect a trader or the runtime would hit: the terminal branch is in the right place, persists once, survives a restart, and publishes nothing new; the reason vocabulary reaches the row and the payload on every path I could mutate. Three things must land before the next weekly review, and none needs a deploy: correct N9 and D520 about what `GAP` measures (MAJOR 1), add the `CLOSED` condition to `score_week_signals.py` (MAJOR 2), and add one healthy-value arm on the `atr_reading` seam (MAJOR 3). If the caller wants one word: SHIP, with those three as the review's own work list rather than the deploy's.