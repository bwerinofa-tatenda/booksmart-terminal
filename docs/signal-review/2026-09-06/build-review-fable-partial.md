# Build review, Fable leg: the Q1/Q2 signal build (W0 to W1)

```
STATUS:  COMPLETE
TOOLS:   Bash executes (probe-fq7x2 echoed; side-effect file found via Glob; the mutation harness
         and the suite ran through it with real output). Docker is down, so no container or
         database probe was possible; every claim needing one is marked as such.
RANGE:   36b1da77 (W0) .. 7f3908ca (W1), nine commits, reviewed against 7f3908ca
DONE:    nine commits read; plan, D519, D520 read; live path traced; classifier probe; F2 probe
         executed; baseline suite green; 17 mutants applied and reverted (16 killed, 1 survivor
         reproduced against the whole suite); ruff, alembic heads, test_hygiene and comment_budget
         run; tree byte-identical and `git status --short` empty on every build file
NEXT:    none. The caller commits this file.
```

Revision cited throughout: `7f3908ca` unless a finding names another sha. Line numbers are against
that revision (`git show 7f3908ca:<path>`). **HEAD moved to `d5c48662` while this review ran**
(four commits: `a8966620`, `1f205812`, `70a4f27b`, `d5c48662`, the flaky `derived_at` fix and its
task log). `git diff --stat 7f3908ca HEAD -- <the 15 build files>` returns one line, a D522 row
appended to `docs/work-inventory.md`, so every citation below resolves unchanged on HEAD.

Verdict: **FIX-FIRST, and the fix is text.** No BLOCKER. One MAJOR (F1) sits in the record the range
itself commits (D520 at W0/W1, N9 in the plan), not in the code: the classifier is consistent with
its own tests and can deploy as built, but the vocabulary table the weekly review will read to
interpret `atr_reason` says the nightly break lands in `GAP` and the code says `THIN`. Correct
D520 and N9 (or choose F1's second option and move one test) before the column is read. Four
MINOR, one of them PLAUSIBLE.

## Findings, ranked

### F1. MAJOR. The `THIN`/`GAP` boundary cannot label the nightly CME break `GAP`; the record says it will

`src/booksmart/signals/geometry.py:261-262` (classifier) with `:332` (window `span = (period + 3) * step`).

What the record claims: plan N9 ("The nightly CME break lands in the third branch", the gap), C14
("`geometry.py:282` must be separable from `geometry.py:219` (the contiguity break)"), and the D520
evidence column in `docs/work-inventory.md:548` ("the nightly CME break lands in the second branch",
meaning the non-`step` adjacent pair). The stated purpose of the split at N9 is "how much of the
residual is a cold series versus a scheduled break".

What the code does: the window is 17 buckets wide and 15 contiguous are required, so any hole of
**three or more** 15-minute buckets inside the window leaves fewer than 15 buckets and classifies
`THIN` at `:262` before the contiguity test can ever return `GAP`. The daily CME halt is 60 minutes,
four buckets. So from reopen until fifteen post-break buckets exist (about 3 h 45 min), every read is
`THIN`; during the halt itself it is `STALE` at the 180 s default. `GAP` fires only for a hole of one
or two buckets in an otherwise full window.

Evidence, run against HEAD with the test file's own helpers
(`scratchpad/hole_probe.py`, output verbatim):

```
17 slots, no hole (healthy)                             present=17 -> points=True  reason=None
17 slots, 1-bucket hole at slot 5                       present=16 -> points=False reason=GAP
17 slots, 2-bucket hole at slots 5-6                    present=15 -> points=False reason=GAP
17 slots, 3-bucket hole at slots 5-7                    present=14 -> points=False reason=THIN
17 slots, 4-bucket hole (60-min CME break) at slots 5-8 present=13 -> points=False reason=THIN
40 slots, 4-bucket break, 13 post-break buckets         present=36 -> points=False reason=THIN
40 slots, 4-bucket break, 14 post-break buckets         present=36 -> points=False reason=THIN
40 slots, 4-bucket break, 15 post-break buckets         present=36 -> points=True  reason=None
40 slots, 4-bucket break, 3 post-break buckets          present=36 -> points=False reason=THIN
```

The plan's own Premises table already holds the fact that refutes N9 ("at most 2 buckets may be
missing before the length test fires ahead of the gap test", also transcribed into D520), and drew
the opposite conclusion from it two sections earlier. This is axis 5 (the number does not support the
sentence) and axis 1 (the diff does not do what the plan says at N9): the code is internally
consistent with C15/C17, so **the plan is what is wrong**, and D520's vocabulary table is the
document the weekly review will read to interpret the column.

Failure scenario: the first weekly review after the deploy counts `atr_reason` over the night block,
reads D520, attributes every `THIN` row to a cold series, and reports the scheduled break as absent
from the population, or reports `GAP` as near zero and concludes the contiguity break is not
happening. Either reading is wrong on the row's own definitions.

The operator's hard requirement in C14 (`STALE` separable from the break) IS met: the break reads
`STALE` then `THIN`, never `STALE` alone. What is not delivered is the extra split the plan added
"beyond what was asked" (C14's own words), whose stated purpose the classifier cannot serve.

One-line fix options, for the caller to pick (a text-facing decision): either correct N9 and D520 to
say the break reads `THIN` and `GAP` means a 1-2 bucket dropout, or classify `GAP` on "the newest
run is broken" regardless of count (`_trailing_contiguous` would need to report which branch
returned `[]`, which C15 chose not to do). The test at
`tests/signals/test_minute_bar_atr_sources.py:355-368` pins the boundary as built, so the second
option moves that test.

### F2. MINOR. A provider whose `atr_reading()` returns the wrong shape declines the signal, where the same fault on `atr_points()` takes only the ATR dark

`src/booksmart/ai/orchestrator.py:3834-3836` returns `reading()` unchecked; `:3773` and `:3799`
read `.points`/`.reason` outside `_atr_reading`'s `try`; `:3817-3821` is the `except` that catches
the resulting `AttributeError` and declines the signal (`signal["targets"] = []`, `return False`).
At `:2029` and `:2068-2069` the same error lands in `_record_attempt_safely`'s `try` (`:2027`) and
the attempt row is lost.

**Executed**, through `_apply_mechanical_geometry` with the `test_mechanical_geometry.py` helpers
(`scratchpad/f2_probe.py`, output verbatim; `levels=True` is a context with value-area structure):

```
levels=True  control: atr_points()=12.0   emitted=True  stop=1982.0 targets=3 atr_points=12.0 atr_reason=None
levels=True  atr_reading() -> tuple       emitted=False stop=None targets=0 atr_points=None atr_reason=None
levels=True  atr_points() raises          emitted=True  stop=1999.5 targets=3 atr_points=None atr_reason='ERROR'
levels=False control: atr_points()=12.0   emitted=True  stop=1982.0 targets=3 atr_points=12.0 atr_reason=None
levels=False atr_reading() -> tuple       emitted=False stop=None targets=0 atr_points=None atr_reason=None
levels=False atr_points() raises          emitted=False stop=None targets=0 atr_points=None atr_reason=None
```

Row 3 is the degradation the plan designed (N1, C11, C20): a broken provider reads `ERROR`, the
structure stop ships with a null floor. Row 2 is the new method's inverse failure: a malformed
`atr_reading()` return is not caught inside `_atr_reading`, so the signal is declined and nothing
records why. The only production provider is `MinuteBarATR`, whose `atr_reading` is typed and
tested, so this is not a live defect; it is the duck-typed seam the brief asked me to attack, with
an asymmetry the plan did not name. Fix is one line: `isinstance(result, ATRReading)` inside the
`try` at `:3836`, falling through to `atr_points()` otherwise.

### F3. MINOR. The retired "emission is conditional on the ATR" premise survives on the exact lines G3 edited

`src/booksmart/ai/orchestrator.py:2065-2067`, three lines above the `atr_points=reading.points`
line that `8adc7df4` rewrote (the hunk context shows it). Plan N7 says both transcriptions of this
premise "will be read by the next agent as evidence" and C27 corrects two files; the implementer
recorded this third site in D520 and left it, on the ground that the plan was locked. The plan is
wrong here, not the code: C27's own rule is "corrected in the commits that already touch their
files", `orchestrator.py` is touched by G3, and the false sentence sits inside the diff's context
lines. A fourth copy is at `tests/ai/test_orchestrator_attempts.py:903-905` (pre-existing prose).
Cost if it ships: nil at runtime; a future reader of `_record_attempt_safely` is told something D520
itself calls false. This is the second of the three unapplied items the caller named.

### F4. MINOR. D519 misdescribes the shape of the weekly-review discontinuity

`docs/work-inventory.md:547` says the review's "invalidated count drops" because
`scripts/score_week_signals.py:387` keys off `INVALIDATED`. Read the surrounding code:
`:372` sets `tape_stop = item.score.stop_hit_at is not None`, and
`src/booksmart/research/signal_outcomes.py:204` computes `stop_hit_at` as the first stop touch on
the tape with no reference to the ladder. `:387-391` then emits a `status` disagreement row whenever
`invalidated != tape_stop`. So after the deploy every winner that completes its ladder and later
touches its stop inside the scoring horizon produces a **spurious `status` disagreement row**, not
merely a lower count. Out of range (the scorer is not a build file) and the plan did name a
discontinuity; the description of it is what is wrong, and it is the description the next review
will act on.

### F5. MINOR, PLAUSIBLE. A closed signal whose placement path is still `PENDING` is never terminalised

`src/booksmart/ai/orchestrator.py:3965` skips a `CLOSED` signal before `_sample_placement_path`
(`:3977-3980`) runs. C6 relies on `path_metrics.observe` having finalised the path with
`TERMINAL_TARGET_LADDER_COMPLETE` on the completing print (`signals/path_metrics.py:288-294`), which
holds only when `path["state"] == STATE_ACTIVE`. A path still `PENDING` (entry zone never sampled)
on the print that clears the ladder is not finalised there; before this build, sampling continued
and `TERMINAL_ENTRY_NOT_TOUCHED` (`:300-307`) or `TERMINAL_STOP_HIT` eventually closed it. After it,
sampling stops and the path stays `PENDING` in the persisted payload. Telemetry only, no product
surface. Not executed: needs a placement-path fixture I did not build.

## Mutation work (axis 2, sensitivity)

Harness: `scratchpad/mut.py`. For each mutant it reads the target's bytes, requires the old text to
occur **exactly once** (aborts otherwise; no abort occurred), writes the mutant with the file's own
CRLF line endings, runs `pytest -q -p no:cacheprovider` with `PYTHONPATH=src` on the named tests,
restores the original bytes in a `finally`, and compares SHA-256 before and after. All 17 restored
byte-identical (`e2b54a8fd7a0` for `orchestrator.py`, `01452d504f7b` for `geometry.py`, both
sides), and `git status --short` on the twelve tracked build files printed nothing afterwards.
Output: `scratchpad/mut_run1.txt` and `scratchpad/mut_m1_full.txt`.

| # | Mutant (file) | Tests run | Result | Plan's claim | Match |
|---|---|---|---|---|---|
| M1 | drop `isinstance(t, dict)` in `_has_unhit_target` (`orchestrator.py:1133`) | lifecycle + attempts + reversal_surfacing + mech_candidate (95 tests) | **SURVIVED**, 95 passed | survivor | yes |
| M1 | same, **whole suite** | `tests` | **SURVIVED**: `7749 passed, 1 skipped, 26 deselected in 188.03s` | survived the suite | yes |
| M2 | drop `mutated = True` (`:4031`) | lifecycle | killed, exactly `test_a_rehydrated_complete_ladder_is_closed_and_persisted` | exactly that test | yes |
| M3 | drop `targets and` (`:4029`) | lifecycle | killed, exactly `test_signal_without_targets_or_stop_skipped_silently` | exactly that test | yes |
| M4 | move the terminal branch below the persist (`:4029-4035`) | lifecycle | killed, 2: `test_a_closed_signal_is_not_rehydrated`, `test_a_rehydrated_complete_ladder_is_closed_and_persisted` | 2 incl. the rehydration test | yes |
| M5 | `"CLOSED"` to `"ACTIVE"` (`:4030`) | lifecycle | killed, 4 (all four new tests) | killed | yes |
| M6 | drop the `not` (`:4029`) | lifecycle | killed, 7 incl. the control `test_long_target_hit_publishes_with_index_and_sets_hit` | the control is among them | yes |
| M7 | `>=` to `>` in the classifier (`geometry.py:262`) | minute_bar_atr_sources + geometry_atr | killed, exactly `test_a_hole_in_a_sufficient_window_reports_gap` | exactly the GAP test | yes |
| M8 | swap `GAP`/`THIN` (`:262`) | same | killed, 2: `test_too_few_buckets_report_thin`, the GAP test | killed | yes |
| M9 | `except` returns `ATRReading(None, None)` (`:354`) | same | killed, exactly `test_a_wedged_series_reports_error_and_does_not_raise` | killed | yes |
| M10 | delete the staleness branch (`:343-344`) | same | killed, 3 staleness tests | killed | yes |
| M18 | `NO_SERIES` to `NO_BARS` (`:328`) | same | killed, exactly `test_an_empty_series_reports_no_series` | killed | yes |
| M11 | `_atr_reading` ignores `atr_reading` (`orchestrator.py:3834-3837`) | attempts + mechanical_geometry | killed, exactly `test_a_providers_own_reason_reaches_the_attempt_row` | "the only arm that can see it" | yes |
| M12 | drop `signal["atr_reason"] = reading.reason` (`:3799`) | same | killed, 2: both `mechanical_geometry` arms | both arms | yes |
| M13 | drop the `provider is None` branch (`:3831-3832`) | same | killed, 2 (`..._records_no_provider`, `..._null_floor_and_still_emits`) | killed | yes |
| M16 (mine) | reason set even when points exist (`:3841`) | same | killed, 2 (`test_no_signal_attempt_carries_the_atr`, `..._fallback_when_no_structure_exists`) | not claimed | n/a |
| M19 (mine) | drop `atr_reason=reading.reason,` at the attempts site (`:2069`) | same | killed, 4 attempts tests | not claimed | n/a |

Every kill the plan described as "exactly one test" or "the only arm" reproduced with that exact
test and no other. The survivor reproduced against the whole suite. It is a pre-existing guard
(`aed11688` moved it; `4af71ce2` did not write it) that `check_signal_levels` cannot reach: `:4007`
calls `target.get("hit")` unguarded on every element, so a non-dict target raises into `:4036`
before the predicate runs. The first of the three unapplied items is therefore correctly described.
Not re-run: the repository round-trip, model-column and capture mutants pinned by
`tests/test_signal_attempts_repo.py`, whose kills are one-line column reads.

## Resilience (axis 2, second direction) and structure-pinning (axis 3)

- **Prefactor.** `aed11688` (P1) touches `src/booksmart/ai/orchestrator.py` alone (`git show
  --stat`): no test file moved, which is the instrument D497 asks for.
- **Private-state asserts.** `Grep '^\s*assert\b.*\b\w+\._[a-z]'` over the five build test files:
  no match. `_atr_provider` is set at `tests/ai/test_orchestrator_attempts.py:914,940,969,995,1020`
  and in `f2_probe.py`, all arrange. The new lifecycle tests assert through `sig["status"]`, the
  published events (`_drain`), and the rehydrated set.
- **Project instruments.** `python scripts/test_hygiene.py --range 36b1da77..7f3908ca` exit 0, no
  output; `python scripts/comment_budget.py --range 36b1da77..7f3908ca` exit 0, no output. A pass
  is empty output for both, so I note that Bash was live (the harness above ran through it).
- **Rendered-string asserts.** None in the new tests; the reason vocabulary is asserted as the
  constant, not as prose.
- **Size markers and timeouts.** No `@pytest.mark.timeout`, `small`, `medium` or `large` in any of
  the five files (grep), so the new tests inherit the directory default and the class-level hook.
  The `_init_bd` tests use the in-memory SQLite `bd_session` fixture
  (`tests/ai/test_orchestrator_lifecycle.py:320-321`), one process, memory.

## Trace to request (axis 3 in the brief, axes 6 and 7 here)

| Plan step | Commit | Delivered |
|---|---|---|
| W0 allocate D519/D520 | `36b1da77` | yes, `docs/work-inventory.md` only |
| P1 prefactor `_has_unhit_target` | `aed11688` | yes, orchestrator only |
| R1/G1 terminal `CLOSED` on a full ladder | `b81655a6` / `4af71ce2` | yes; `core/types.py` gains the status |
| R2/G2 `ATRReading` and the reason vocabulary | `588ccaf7` / `1c266c20` | yes |
| R3/G3 reason onto the attempt row, migration 0045, capture, dossiers | `f9920705` / `8adc7df4` | yes |
| W1 close the plan, record rulings | `7f3908ca` | yes |

- **Outside the caller's build-file list but inside the plan:** `scripts/signal_review_dossiers.py:33`
  gains `atr_reason` at the end of the `attempts` column list in `8adc7df4`. That is plan C26 and
  S-list item 6, so it is requested; the caller's list omitted it.
- **Missing:** nothing the plan asked for is unimplemented. The three declared unapplied items are,
  in order, correctly described (survivor, reproduced above), F3 (stale prose), and S10 deploy, which
  was not run and cannot be checked with Docker down.
- **Nobody asked for:** nothing found. The `_atr_reading` seam is the plan's C11/C20; `ATRReading`
  is frozen and slotted per C-series; no configuration or abstraction with one caller was added.
- **Migration.** `python -m alembic heads` prints `0045 (head)`; `0045_signal_attempts_atr_reason.py:20`
  is the only `down_revision = "0044"`; `upgrade`/`downgrade` loop over both tables with
  `IF NOT EXISTS`/`IF EXISTS`. Not run against a database (Docker down).

## Refuted suspicions

- **`get_active_signals` dropping `CLOSED` entries is product-visible.** No: `Grep get_active_signals
  src/` returns only the definition at `orchestrator.py:3933`. Nothing calls it.
- **The payload invariant `points is None iff reason is not None` can break at `:3796-3799`
  through `_finite`.** `plan.atr_points` is `_finite(atr_points)` (`geometry.py:501`, `:541`), so a
  NaN/inf provider value would give `atr_points=None, atr_reason=None`. `MinuteBarATR` cannot
  produce one (`average_true_range:235` refuses non-finite and non-positive), and no test double
  does. Not reachable today.
- **The "drop the `not`" mutant could not be killed by `test_long_target_hit_publishes_with_index_and_sets_hit`
  because that test does not assert status.** It does, at
  `tests/ai/test_orchestrator_lifecycle.py:137`, and M6 above failed it.
- **A `MagicMock` ATR provider somewhere in the suite would now route through `getattr(provider,
  "atr_reading")` and fabricate a reading.** `Grep "_atr_provider" tests/` and `atr_provider=`
  find only the four hand-written doubles and `None`. No mock.
- **`atr_points` is on the WebSocket wire and `atr_reason` is not.** Neither is:
  `Grep atr_ src/booksmart/websocket/serializers.py` returns nothing. C24 is consistent.
- **The migration chain forked under the other sessions.** Single head, above.
- **A staging-side reader was missed in the six `attempts.py` sites.** `Grep "atr_points|atr_reason"
  attempts.py` shows the field (`:139-140`), both kwargs (`:167-168`, `:459-460`), both model
  kwargs (`:219-220`, `:515-516`) and the one mapper (`:421-422`). There is no staging mapper to
  miss.
- **The `isinstance(t, dict)` survivor is reachable from `check_signal_levels`.** It is not (M1 and
  `:4007`, above).
- **The F2 asymmetry is an artefact of the no-structure context.** It is not: rows 2 and 3 of the
  probe differ with structure present (`levels=True`); without structure both decline, because there
  is then no stop source at all (`plan is None`, `:3775`).
- **HEAD moving mid-review invalidated the citations.** `git diff --stat 7f3908ca HEAD -- <build
  files>` shows one appended row in `docs/work-inventory.md` (D522) and nothing else.

## Gates run

| Gate | Command | Result |
|---|---|---|
| Suite, baseline | `PYTHONPATH=src python -m pytest tests -q` (600 s budget, to file) | `7749 passed, 1 skipped, 26 deselected, 242 warnings in 187.55s`, exit 0 |
| Lint | `python -m ruff check --no-cache src scripts tests` | `All checks passed!`, exit 0 |
| Migrations | `python -m alembic heads` | `0045 (head)` |
| Test hygiene | `python scripts/test_hygiene.py --range 36b1da77..7f3908ca` | exit 0, silent |
| Comment budget | `python scripts/comment_budget.py --range 36b1da77..7f3908ca` | exit 0, silent |
| Tree | `git status --short` on all twelve tracked build files, after the last mutant | empty |
| Not run | `alembic upgrade head`, any container or DB probe, S10 deploy | Docker Desktop down |

## Verdict

**FIX-FIRST.** No BLOCKER. 1 MAJOR (F1, in the record the range commits, not in the code), 4 MINOR
(F2 executed, F3, F4, F5 plausible). The code half of the range is consistent with its tests, every
claimed kill reproduced and the claimed survivor reproduced against the whole suite; it can deploy
as built. What must change before the `atr_reason` column is read is D520's vocabulary table and
plan N9, which describe a `GAP` the classifier cannot produce for the nightly break. F3 is a
three-line comment on lines G3 already touched. F2 is a one-line guard the caller can take or leave.
