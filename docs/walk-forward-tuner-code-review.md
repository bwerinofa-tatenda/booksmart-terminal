# Walk-forward tuner: code review (step 3.5)

```
STATUS: complete
LAST UPDATED: 2026-09-27T09:54:51Z
TOOLS: Bash live throughout (git rev-parse HEAD printed a 40-char sha at start and end). Tests and
  mutants ran in my own detached worktree <scratchpad 35333c95>/rv at 2dc0367f, never in
  booksmart-tuner; no database, no tuner run, no .env.prod
RANGE: 5a74b1f1..2dc0367f (a39eafae prefactor, 20446e0e red tests, 2dc0367f tuner)
DONE: plan rev 2 read from main 3ddaafa8 (CONTRACT W1-W16, Decisions 1-26, Steps P.1-3.10); prefactor
  diff; tuner module; both test files; baseline 39 passed; 12 reviewer mutants applied and reverted
  (sanity mutant killed, 11 survived); two runtime probes of tune()
NEXT: none. The caller merges this with any second review and writes the fix brief
```

Revision read: `2dc0367fb2945ced3295e9deb1fdf1415457ee7a`. Every `file:line` below resolves with
`git show 2dc0367f:<path>`. The plan was read at `3ddaafa8` (revision 2, FROZEN 2026-09-27); the
branch still carries revision 1 of the plan file, which is expected (P.4).

## Summary

| severity | count |
|---|---|
| blocker | 0 |
| should-fix | 5 |
| note | 6 |

**I found no code defect.** On the four questions:

1. **Look-ahead.** I found none. Decision 24's argument holds against the code (R1), and the
   holdout cut is applied before any context, trade or control is built (R2). But the fold-boundary
   guard is pinned only at the helper, not where `walk_forward` computes the cutoff: a mutant that
   moves the cutoff to the last test session, which is a real leak, survives every test (S3).
2. **The prefactor is behaviour-preserving** for the first screen, by reading (R3), and that agrees
   with the plan's real-data reproduction.
3. **The statistics match W7, W8 and W11 to W13 by reading, and W15's guard and the 12 CODE paths
   behave as the Steps say.** But the half of C2's standard error that comes from the fixed series
   can't be seen by any test (S4).
4. **The tests are the weak point.** The tuner's central seam has no killing test: every grid point
   scored with its own parameters and its own `upper`, and the stop floor reaching a scored trade
   (S1, S2). I applied 11 mutants that are absent from `tuner_mutants.json`, and all 11 survived
   both files (table below). The claim "29 of 29 killed" is true, but it overstates coverage,
   because the table never mutated the tuner's own wiring. The end-to-end fixture produces trades
   for A4 only, one per session, and every fold falls back to (1, 1). So nothing past the unit
   tests ever sees a non-frozen point chosen.

A probe (not a test) confirms that the code as committed is right where the tests are blind:
`tune()` scored exactly the 36 planned `(arm, params, upper)` combinations (P2 below). That is why
none of these is a blocker. The run is once-only, though, so any edit to the tuner before 3.9 (a
review fix, for instance) would be made with these seams unguarded.

## Mutants applied (axis 2)

Each mutant was applied by exact find and replace in `<scratchpad>/rv` at 2dc0367f. Both tuner test
files then ran with `-x`, and the file was restored byte for byte. Runner: `<scratchpad>/rv_mutate.py`.
The last line printed `worktree clean`. A sanity mutant (`FAMILY = 47`) printed
`killed | 1 failed in 1.97s`, so the harness imports the mutated tree. Output as printed:

```
A tune drops the variant params: SURVIVED | 39 passed in 6.14s
B tune ignores the variant upper: SURVIVED | 39 passed in 4.53s
C C2 drops the fixed-series residual: SURVIVED | 39 passed in 4.26s
C2 C2 fixed residual with the wrong sign: SURVIVED | 39 passed in 4.19s
D score_firing ignores the stop floor: SURVIVED | 39 passed in 5.03s
E fold cutoff at the last test session: SURVIVED | 39 passed in 4.95s
F control pool from all discovery sessions: SURVIVED | 39 passed in 5.28s
G chance expectation without C2 tests: SURVIVED | 39 passed in 5.29s
H fixed series without P10: SURVIVED | 39 passed in 4.82s
I tuned point label in the csv is the frozen one: SURVIVED | 39 passed in 4.26s
J C2 G from the tuned series only: SURVIVED | 39 passed in 4.63s
```

| id | file:line at 2dc0367f | edit |
|---|---|---|
| A | `scripts/walk_forward_tuner.py:267` | `[replace(c, params=variant.params) for c in contexts[variant.upper]]` to `list(contexts[variant.upper])` |
| B | `scripts/walk_forward_tuner.py:267` | `contexts[variant.upper]` to `contexts[FROZEN_UPPER]` |
| C | `scripts/walk_forward_tuner.py:238` | fixed residual `-= (t.net - e_fixed) / len(fixed)` to `-= 0.0` |
| C2 | `scripts/walk_forward_tuner.py:238` | `-=` to `+=` |
| D | `scripts/first_screen_scoring.py:183` | `(ctx.params.stop_floor_t3, ctx.params.target_r)` to `(2 / 3, ctx.params.target_r)` |
| E | `scripts/walk_forward_tuner.py:210` | `session_start(fold.test[0], tz)` to `session_start(fold.test[-1], tz)` |
| F | `scripts/walk_forward_tuner.py:262` | pool over the 44 tested sessions to pool over all 64 discovery contexts |
| G | `scripts/walk_forward_tuner.py:339` | `eligible_cells + diffs_run` to `eligible_cells` |
| H | `scripts/walk_forward_tuner.py:224` | `take_non_overlapping(...)` removed from `fixed_series` |
| I | `scripts/walk_forward_tuner.py:384` | tuned rows labelled with `FROZEN_CELL` |
| J | `scripts/walk_forward_tuner.py:229` | `G` from the tuned series' sessions only |

## Probes (executed, not tests)

- **P1, the end-to-end fixture.** `<scratchpad>/rv_probe.py` runs `wf.tune` on the fixture of
  `test_walk_forward_tuner_run.py` with `TRAIN = STEP = 1`:

  ```
  F1 tuned 0 fixed 0 cells [(1, 1), (1, 1)] nets []
  F4 tuned 0 fixed 0 cells [(1, 1), (1, 1)] nets []
  A4 tuned 2 fixed 2 cells [(1, 1), (1, 1)] nets [-0.0333]
  A5 tuned 0 fixed 0 cells [(1, 1), (1, 1)] nets []
  ```

  So `test_the_frozen_point_reproduces_the_first_screen` passes vacuously for F1, F4 and A5. Every
  fold has fewer than 10 training trades, so `choose()` never meets an eligible point in any
  end-to-end test.
- **P2, the seam is right as committed.** `<scratchpad>/rv_probe2.py` wraps `fs.scored_trades` and
  `fs.half_contexts` during the same `wf.tune` call. It prints
  `calls 36 distinct 36 match plan grid True`: each call's `(arm, ctx.params, upper of ctx.norms)`
  is exactly the set `{(arm, v.params, v.upper) for v in variants(arm)}`.

## Should-fix

### S1. `tune()` can drop the grid and every test still passes (mutants A and B)

`scripts/walk_forward_tuner.py:266-268` is where each grid point gets its parameters and its
`upper`. No test covers that line with a point other than (1, 1):

- `test_the_tuner_builds_contexts_at_each_upper_percentile`
  (`tests/scripts/test_walk_forward_tuner.py:274-280`) records the positional `args[4]` of
  `half_contexts` calls. That is an internal call sequence (axis 3). It passes with B applied,
  because it never checks that F4's (0, j) and (2, j) points *read* the 80 and 95 contexts. It
  would also fail if the call switched to `upper=` as a keyword, a change nobody could observe.
- `test_target_r_reaches_the_scored_trades` and the detector tests call `fs.scored_trades` and
  `detect_*` directly, never through `wf.tune`.
- The end-to-end fixture can't tell the grid points apart (P1).

**Failure scenario.** A later edit (a review fix, say) drops or misroutes `params` or `upper`. The
nine points of an arm then score identically, `choose()` ties to (1, 1) in every fold, the tuned
series equals the fixed one, C2's `D` is 0 for every arm, and the stability line reads `frozen
point chosen in 9 of 9 folds; stable`. On a once-only run, that null result can't be told from a
real reading C.

**Fix.** Replace the call-sequence test with one through `wf.tune` that asserts on the choice:

1. Monkeypatch `fs.DETECTORS["A4"]` with a detector that fires once per session, and
   `wf.MIN_TRAIN_TRADES` to 1.
2. On the existing synthetic bars, let the firing's outcome depend on `ctx.params.target_r`. The
   TARGET/TIMEOUT split at 1.5 R and 3.0 R does that, or so does a detector that fires only when
   `ctx.params.target_r == 3.0`.
3. Assert `run.arms["A4"].choices[k].cell[1] == 2` and that the tuned trades carry
   `reach == 3 * d`.

Do the same for F4's `upper` with a detector keyed on `ctx.norms.p90["d15"]`. That kills A and B,
and it tests the fold choice end to end.

### S2. The stop floor never reaches a scored trade in any test (mutant D)

`scripts/first_screen_scoring.py:183-184` passes `stop_floor_t3` and `target_r` into `geometry`.
`test_geometry_takes_the_stop_floor_and_the_target_multiple`
(`tests/scripts/test_walk_forward_tuner.py:309-310`) calls `geometry` directly.
`test_target_r_reaches_the_scored_trades` (`tests/scripts/test_walk_forward_tuner_run.py:119-126`)
checks only `reach == 3 * d`, which holds whatever the floor is.

**Failure scenario.** F1's axis j (0.5, 2/3, 1.0) goes dead, and its three columns score
identically.

**Fix.** In that test, also set `stop_floor_t3=1.0`, and assert `all(t.d >= 9.0 for t in trades)`
(T3 is 9). With the frozen floor, the fixture's A4 trades have `d == 6.0`, since the risk is 2.1 and
the floor is 2/3 of 9.

### S3. The fold-boundary look-ahead guard is pinned at the helper, not at the cutoff (mutant E)

`test_training_leaves_out_a_trade_still_open_when_the_test_sessions_begin`
(`tests/scripts/test_walk_forward_tuner.py:193-197`) supplies its own cutoff to
`training_trades`. The cutoff that the run actually uses is computed at
`scripts/walk_forward_tuner.py:210`, and no test covers it: `test_each_fold_trades_the_point_its_own_training_chose`
uses trades held for 30 minutes at 14:00 UTC, so no cutoff can bind.

**Failure scenario.** Mutant E moves the cutoff to the start of the fold's last test session. Fold
k's choice can then use training trades that exit during its first one to four test sessions,
which is W6's leak. All 39 tests still pass.

**Fix.** Add a `walk_forward` test in which the only reason cell (0, 0) wins fold 1 is one
training trade on `DAYS[19]` that exits inside `DAYS[20]`'s session with a large net. Every other
point gets 10 or more small positive trades. Assert that fold 1 does not choose (0, 0).

### S4. Half of C2's standard error is invisible to the tests (mutants C, C2 and J)

`difference()` (`scripts/walk_forward_tuner.py:227-248`) matches W11 by reading. But both C2
fixtures (`tests/scripts/test_walk_forward_tuner.py:228-247`) are built so the fixed series
contributes nothing to any session's residual:

- In the CR1 test, every fixed net is 0 and `E_fixed` is 0.
- In `_series(0.0)` (lines 68-73), the six bases of each session sum to 0 and `E_fixed` is 0.

The two series also always trade the same sessions, so `G` from the union equals `G` from either
one. Dropping the fixed term, flipping its sign, or computing `G` from the tuned series alone all
survive.

**Failure scenario.** C2's `t` is wrong in the one test Decision 20 named as "correctness tests show
only in part". A flipped sign roughly doubles the variance when the two series share trades, which
they mostly will, because a fold that picks (1, 1) trades exactly the fixed series. That hides a
real pass. A dropped term inflates `t`.

**Fix.** Add one hand-computed case. The fixed series varies within a session, with residuals that
don't cancel, and one session holds only a fixed trade. Assert `t` against the closed form to
1e-9, and `sessions` against the union count.

### S5. The fixed series' P10 and the control pool of 44 are unpinned (mutants H and F)

Two rules are unpinned:

- **H.** `fixed_series` applies P10 (`scripts/walk_forward_tuner.py:224`, W9). Its test
  (`tests/scripts/test_walk_forward_tuner.py:223-225`) has one 30-minute trade per day, so nothing
  can overlap.
- **F.** The pool is restricted to the tested sessions (`:262`, W9 and Decision 13). No test reads
  a control.

`test_the_frozen_point_reproduces_the_first_screen` strips controls (`_no_control`) before
comparing.

**Failure scenario.** The fixed series' `n` and `E` differ from what W9 defines, and C1's `tc` is
computed against a pool that W9 excludes.

**Fix.**

- For H, add an overlapping pair on one tested day at (1, 1) and assert that one is kept.
- For F, build a fixture in which a trade's only same-slot candidate is on a training-only session,
  and assert that the trade is dropped as `no control` from the tuned series.

## Notes

- **N1. The report's counts and the CSV's point label are unpinned (mutants G and I).**
  `report()` (`scripts/walk_forward_tuner.py:337-340`) computes the chance expectation and the
  pass count, and the only test on it checks headings (`test_walk_forward_tuner_run.py:160-167`).
  The CSV's grid-point column for tuned rows (`:384`) is never read. A test on the values
  `report()` computes needs those numbers returned rather than rendered. The cheapest fix is to
  assert the CSV's `point` column for a fold whose choice is not (1, 1), once S1's fixture exists.
- **N2. W14 C isn't fully covered.** W14 C says "the report gives the edge the test could see half
  the time (0.696 R at 44 trades)". Neither `report()` nor the records step (3.10 item 1) writes
  it. Either the plan means the 3.10 ledger entry (then add it to 3.10's list), or the results
  file should carry it. This is a plan-and-code gap; I read it as a gap in 3.10.
- **N3. The once-only guard reads the results file only** (`scripts/walk_forward_tuner.py:393`),
  and the trades CSV is written first (`:402`, then `:403`). If the results write fails after the
  CSV lands, per-trade net R has been seen and a rerun is not refused. The probability is low. The
  fix is `done = any((ROOT_DIR / p).exists() for p in (RESULTS, TRADES_CSV))`. W15's "from `main`"
  isn't enforced in code; Steps 3.7 to 3.9 cover it by procedure, as the first screen did.
- **N4. CODE is the 12 paths the Steps list** (`fs.CODE` at `scripts/first_screen.py:87-95` plus
  the tuner, `scripts/walk_forward_tuner.py:76`; `test_the_code_guard_covers_the_harness_and_the_tuner`
  pins it). It doesn't list `scripts/score_episode_outcomes.py` (`table`, imported at `:54`) or
  anything `signal_outcomes.py` imports. That is the first screen's own boundary, and `table` only
  formats, so it's acceptable. I'm recording it so nobody assumes the guard is transitive.
- **N5. The prefactor's `geometry` defaults bind at import**
  (`scripts/first_screen_scoring.py:108-109`). A monkeypatch of `STOP_FLOOR_T3` or `TARGET_R` no
  longer reaches `score_firing` when `params` is None, where before it did. No test and no
  production path patches either one (`Grep` for `setattr(... STOP_FLOOR_T3|TARGET_R ...)` under
  `tests/scripts` found only `arms.F1_K`, which is still read at call time). So this preserves the
  first screen's behaviour as it runs. It's a trap for a future test.
- **N6. The tuner calls private helpers of the first screen** (`fs._num`, `fs._yes`,
  `fs._cell_row`, `fs._runs_row`). This is a matter of taste: a rename would break the tuner
  loudly, and its tests would catch it.

## Suspicions checked and refuted

- **R1. Decision 24 holds against the code.** The verdict is the first touch
  (`src/booksmart/research/signal_outcomes.py:122-133`), `exit_at` is the touching bar or
  `window[-1]` (`scripts/first_screen_scoring.py:154-159`), and completeness comes from the calendar
  (`_hole` uses `hours.is_open`, `:123-128`). So a kept trade (`exit_at < cutoff`,
  `scripts/walk_forward_tuner.py:200`) read no bar at or after the cutoff.
  - The one input that depends on a later bar is whether the next bar opens a hole, and it matters
    only when nothing has touched yet. In that case the trade is either unscorable (dropped
    everywhere) or exits at or after the cutoff (purged).
  - Entries lie inside their session (`entry_bar`, `:93-99`), and `session_start` of the test day
    (`scripts/first_screen_data.py:114-117`) is at or after every training session's end.
  - One wording point: "the purge drops exactly the trades a hard cap would have cut" is not exact.
    Take a TIMEOUT whose horizon ends 15 or fewer open minutes into the test session. A hard cap
    keeps it: there's no hole, so it's complete, with its exit at 16:59 ET. The purge drops it,
    because its exit is on an 18:0x bar. The difference runs in the conservative direction. It's
    not a leak.
- **R2. No discovery trade or control reads a holdout bar.** `half_tape` cuts before contexts,
  tapes and the pool are built (`scripts/walk_forward_tuner.py:255-262`). Norms come from the 20
  prior sessions only (`scripts/first_screen_features.py:144-148`), and `prior` is `sessions[k-1]`.
  Admission uses a median volume over all sessions, holdout included
  (`scripts/first_screen_data.py:207`). But the list is frozen and checked (`check_admitted`,
  `:237-244`), and it selects on volume, never on outcome, so it's not a tuning leak.
- **R3. The prefactor preserves behaviour.**
  - `ProductRun.sessions` changed from `len(days)` to `len(contexts)`
    (`scripts/first_screen.py:245`). The two are equal because admitted days are unique (keyed by
    date in `front_by_date`, and the list is frozen).
  - `tick` now comes from `LOCKED_PRODUCT_PARAMS` directly (`:234`), and `check_p7` returns that
    same expression (`:160`).
  - `check_p7` still runs before any output, now inside `half_contexts` (`:185`).
  - The new `Context.params` defaults to None, and nothing hashes or caches a Context (`Grep` for
    `lru_cache|@cache|astuple|asdict` over `first_screen*.py`: no match).
  - `norms_for` and `geometry` get defaults equal to the frozen values.
  - The signature change that remains is N5, and it's invisible to the first screen as run.
- **R4. The statistics match the CONTRACT.** J (`:161-165`), smoothing with an ineligible point
  counting 0 and a fixed window of point plus neighbours (`:174-180`), the tie rule and the
  fallback (`:183-191`), the delta-method C2 with `G / (G - 1)` (`:233-241`), family 48 (`:73`),
  the bar `t.isf(0.05 / 48, G - 1)` through `fs.pass_bar` (`:246`), the chance expectation (`:339`)
  and the stability rule `moves * 2 > refits` (`:297`) all match W7, W8 and W11 to W13. When every
  fold picks (1, 1), the residuals cancel: `se = 0` gives `t = 0` and no pass, with no division
  error.
- **R5. The first screen's holdout path now refuses (`code changed`) once the prefactor is on
  `main`.** This is recorded as Premises row 58 and ruled on in Decision 25, so it's not a finding.
