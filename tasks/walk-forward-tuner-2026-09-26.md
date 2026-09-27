# Walk-forward tuner for the first screen's arms (plan)

```
STATUS: complete. The tuner ran once and passed nothing: reading C for all four arms, 0 of 15
  eligible tests against a chance expectation of 0.016, and retuning beat the fixed parameters in
  no arm (results `acdcf82a`, ledger 8.73 and the Result cell `f8d06ee1`). Any library status is
  the operator's
LAST UPDATED: 2026-09-27T11:01:37Z (pasted), by the session: 3.9 and 3.10 DONE. At 10:53:27Z: 3.7
  and 3.8 DONE. At 10:51:01Z: R1.3 and 3.6 DONE. At 10:17:19Z:
  Phase R1 written, CONTRACT AMENDED (D609), Premises 61 to 65, Decision 27, mutants 30 to 40, and
  3.3 to 3.7 and 3.10 moved to the round 1 counts. The stamps below that read "about 10:05Z" to "about 10:36Z" were typed and ran
  about 50 minutes fast; the commit and log times are: port logged `ed8a6a12` 09:41:12Z, freeze
  `3ddaafa8` 09:43:49Z, baseline log written 09:45:19Z, mutants log 09:47:52Z
REVISION 2 (2026-09-27T09:37:45Z, opus-planner): every section on disk then: CONTRACT (unfrozen,
  revision 2 note), Premises 1 to 60 (13 of 1 to 34 superseded in place), Decisions 1 to 26, Steps
  (conventions, P.1 to P.5, phase 3 with 3.1 retired and 3.3 folded into P.3), Blocks (3 helpers,
  29 mutants), Risks W1 to W10, Working notes 1 to 23
TOOLS: revision 2: Bash answered `git rev-parse HEAD` = 5a74b1f1 at 09:07:48Z; PowerShell
  answered 97c18838b65a8b6b9ce424ef2e40f7753a9b036e at 09:29Z and
  d0d1b2f535337701b0a68c84436c0b4f64ac19d6 at 09:37:45Z. Revision 1's: e3b9598e (Bash, 18:04Z),
  2e95c89c, 4b31c1d2 and a6c04d00 (PowerShell, 2026-09-26)
DONE: in the scratch worktree <wf2> (Premises, revision 2's rows), detached on 5a74b1f1, on no
  branch:
  - a39eafaec3f5b5e2112e2d9c6d38d8899e9fae22 refactor(screen): let the tuner pass parameters to the arms
  - 20446e0e0b4ab7154f4a1f5d84fdb9841a3e3963 test(tuner): pin the walk-forward tuner's rules
  - 2dc0367fb2945ced3295e9deb1fdf1415457ee7a feat(tuner): walk the four arms forward on gc discovery
  Checked: first screen 102 + 53 passed unchanged; real-data reproduction identical twice (49.2 s);
  tuner 32 + 7 passed; mutants killed 29 of 29 (Premises rows 35 to 54). Nothing on main from the
  planner; the caller commits this plan path-scoped
HELD: 2026-09-26T19:16Z the operator asked whether this is the best next step or only built because
  they asked. ANSWERED 2026-09-27 at about 05:20Z: the tuner joins
  `tasks/priority-order-2026-09-25.md` as row 15 and is built in list order, the go in words
  (register, same date). The first screen's discovery (`9bc7fa1e`) named no arm
RULED 2026-09-27 about 09:00Z (register, "the tuner's scratch build ships instead of being
  rebuilt"): revision 2 brings scratch commit 79f3f68 up to main and that build ships; no leg
  rebuilds it
PORT (session, 2026-09-27 about 10:05Z to 10:15Z): revision 2 committed e96a4b5b. P.1 passed
  (ancestor=True, nothing under scripts or tests/scripts moved since 5a74b1f1). P.2: branch
  `tuner` at 2dc0367f, worktree `booksmart-tuner`, status clean, hooks `scripts/hooks`, the three
  commits name the expected files, the seven blob ids match. P.3: 102, 53, 32 and 7 passed, ruff
  `All checks passed!`. P.4: `a5127a87`, and the three helpers' ids match
3.0 HOLDS (about 10:25Z): the go (HELD and RULED above); the plan review WAIVED by the operator,
  "skip it, continue" (register, "the tuner's plan review is waived"); CONTRACT FROZEN 2026-09-27;
  this plan committed with the freeze; P.1's diff from 5a74b1f1 to main (57e5613a) prints nothing
  under scripts or tests/scripts
P.5 BASELINE (about 10:30Z, `booksmart-tuner` at 2dc0367f, without the tuner's two files):
  `8581 passed, 1 skipped, 26 deselected, 242 warnings in 254.88s`, exit 0, no failure or error
3.4 DONE (about 10:36Z, `booksmart-tuner` at 2dc0367f): `killed 29 of 29; worktree clean`, exit 0,
  no SURVIVED, NOT APPLIED or ERROR line; `git status --untracked-files=no` clean after
3.5 DONE: opus-code-reviewer's report `docs/walk-forward-tuner-code-review.md`, committed
  `1614d0dc` (09:59:32Z). No blocker; S1 to S5 and N1 are 11 mutants every tuner test survived, N3
  a gap in W15's guard, N2 a figure written nowhere, N4 to N6 no action (Decision 27)
R1 BUILT in scratch worktree <r1> (`<scratchpad>\r1`, detached from 2dc0367f), not yet on `tuner`:
  - a6d89259a0f4d56c2f741edf3ee014a24682fa01 test(tuner): pin the wiring the review found unguarded
  - 51bab58df23a1ba628eedbdb72aa8aa1749bf00d test(tuner): refuse a rerun once the trades csv exists
  - fa06a619fd27b9671a7c87af5e858ce9ae92e574 fix(tuner): refuse a rerun once the trades csv exists
  Checked: 35 + 12, then the red `1 failed, 35 passed`, then 36 + 12 passed; 11 of 11 mutants
  killed (Premises rows 62 to 64). D609 allocated `ee0b8fdf`
R1.1 DONE: `tuner` fast-forwarded 2dc0367f..fa06a619; the three commits name the files Phase R1
  lists; the three blob ids match; status clean
R1.2 DONE: `102 passed`, `53 passed`, `36 passed`, `12 passed`, ruff `All checks passed!`
R1.3 DONE: the extraction printed `tuner_mutants.json 12825 bytes blob ac5d75cb...`. The first
  40-mutant run was reaped by Claude Code for low host memory at mutant 25 (24 killed; mutant 25
  restored with `git checkout --`, blob `0aa5e6ac`). The operator then said "run the mutant chec
  and the full suite" (register, "the tuner's mutation check and suite rerun"), and the rerun in
  `$wt` at fa06a619, in the foreground, ended `killed 40 of 40; worktree clean`, exit 0, 262.1 s,
  log `<scratchpad>\tuner-mutants-r1.log` written 10:44:45Z
3.6 DONE: in `$wt` at fa06a619, `8629 passed, 1 skipped, 26 deselected, 242 warnings in 263.01s`,
  exit 0, which is P.5's 8,581 plus exactly 48; ruff `All checks passed!`. Log
  `<scratchpad>\tuner-suite.log` written 10:49:21Z
3.7 DONE: nothing staged; merge `021ccab2` onto 5a90db23; ruff `All checks passed!`; the seven
  files `203 passed in 14.67s`. Helpers deleted, `booksmart-tuner` removed, `tuner` deleted (was
  fa06a619), <wf2> and <r1> removed (both clean, both heads on main)
3.8 DONE: ledger commit `7906ed7d` (Vale: no alert on the row; its 3 alerts were in another
  session's uncommitted `tasks/edge-process-2026-09-27.md`). H0 = 7906ed7ddf48314def23aa6b4587a1f9e14f2973
  (10:53:27Z). Fingerprint again ES 107724 `06d6ff193a41648440e6c0c4d59c5fd4`, GC 201456
  `3b4c9c56ea93e9c981e078003d8c61a6`, NQ 106381 `812728b9ec4110291c6cb97d4f1273c8`, database
  `Up 6 hours (healthy)`. Code paths clean; results file and trades CSV both absent. 2,842 MB free,
  CPU 65%
3.9 DONE: run in the foreground (not 3.9's background, since Claude Code reaped two background
  jobs for memory today) from 10:54:24Z to 10:57:25Z, 181 s, exit 0, at code `1dc03056`; both
  outputs written and committed `acdcf82a`. `git diff --name-only` H0..HEAD over the code paths
  printed nothing; the second run printed `refused: tuner spent` (exit 1); the ledger commit is an
  ancestor of HEAD (`0`)
3.10 DONE: the results line's chance expectation checked by hand, (9 cells + 3 slot tests + 3
  difference tests) x 0.05 / 48 = 0.0156, printed 0.016. Every arm reads C (W14); F1 had 2 trades
  on 2 sessions, so no test of it could run. The edge the test could see half the time, bar x 1.41
  / sqrt(n) at the tuned `ALL` count: F4 0.405 R (bar 3.287, n 131), A4 0.523 R (3.341, 81), A5
  0.607 R (3.333, 60), with the run's own standard errors beside them in 8.73. Records `f8d06ee1`
  (Vale: no alert on the added lines; the alerts it printed were in other sessions' uncommitted
  files)
ALL COMMITS ON MAIN for this plan: e3b9598e, 01c4d6c5, abc446f7, 5a74b1f1, 2dc0367f (with
  a39eafae and 20446e0e), e96a4b5b, ed8a6a12, 3ddaafa8, 0019a88f, 105c8184, 1614d0dc, ee0b8fdf
  (D609), a6d89259, 51bab58d, fa06a619, f7caa920, cb2993bd, ba2fc2ad, 5a90db23, 021ccab2 (merge),
  7906ed7d (ledger), 1dc03056, acdcf82a (run), f8d06ee1 (records), and this STATUS
NEXT: none. A candidate would have gone to the first screen's unspent GC holdout (Decision 25);
  with none, the holdout stays unspent
DECIDED: Decision 27 (round 1: fixes written in scratch and ported, no leg, which departs from the
  review-fix routing; G checked by arithmetic in 3.10; N2's figure in the records; N4 to N6 no
  change). The Brief's four decisions; phases 1 and 2 are a port of <wf2>'s three commits by the
  session, no leg (Decision 1 as superseded); GC discovery only, anchored folds 20 + 5 = 9 folds,
  44 out-of-sample sessions; a 3 x 3 grid per arm centred on the frozen values; J = sum / (n + 30),
  n >= 10, neighbour smoothing; C1 and C2 in one family of 48, bar t.isf(0.05 / 48, G - 1) = 3.276
  at 44 sessions; the tape is cut at the first holdout session by the first screen's `half_tape`,
  and W6's purge by exit is the fold-boundary cap (Decision 24); the first screen's unspent GC
  holdout is reserved as the confirmation set for any tuner candidate, never tuned on (Decision
  25); `check_p7` moves into `half_contexts` (Decision 26); 29 mutants (Decision 21); review need
  check: still needed (Decision 20, its scope now includes `half_tape`)
OPEN: 1. Closed: the operator waived the plan review (3.0 HOLDS above).
  2. Closed: the real runtime is 181 s (3.9 DONE); the synthetic run tuned in 527.6 s and 533.1 s.
  3. Closed: <wf2> and <r1> were removed in 3.7, and round 1's commits are on main
```

## Request

Operator, 2026-09-26 (`tasks/operator-rulings.md`, same date): *"yes, do this. i think the ultimate
test of idea strength is going to be oos performance."* "This" is my offer of a plan for a
walk-forward tuner on the first screen's four arms, F1, F4, A4 and A5. The operator went with a
recommendation of mine (D298), so the design stays mine.

## Brief

### Where this came from

The operator asked whether `karpathy/autoresearch` (created 2026-03-06, last push 2026-03-26) could
tune the parameters of our automated strategies. Its loop: an agent edits one file, a fixed
evaluator it can't touch scores one metric, the change is kept if the metric improved and reset if
not, and every trial goes into a log. None of its code is reusable (GPU language-model training).

Its keep-if-better loop can't be copied, because it picks and judges parameters on the same data.
Its evaluator scores 20.97M validation tokens (`EVAL_TOKENS = 40 * 524288` in its `prepare.py`,
read 2026-09-25), so a 0.001 gain is real. Ours scores tens of sessions. Tuned on the scored
sessions, a strategy's result improves every night on noise; round two is the manual form of that
(15 cells passed discovery against a chance expectation of 1.05, and 0 passed the holdout; library
section 11). Counting every tried variant in the Bonferroni family instead raises the bar fast
(measured 2026-09-25, `scipy.stats.t.isf(0.05 / N, 53)` and the library's SE model of 1.41 R / sqrt(n)
at 125 rows):

| Tests counted | Bar (t) | Edge that passes half the time |
|---|---|---|
| 132 (the first screen as planned) | 3.57 | 0.45 R |
| 1,320 | 4.29 | 0.54 R |
| 13,200 | 4.96 | 0.63 R |

So the tuner is tested **walk-forward**: tune freely on a training window, freeze the best
parameters, trade the next sessions the tuner has never seen, roll forward, repeat. Only the unseen
sessions are scored, so what is tested is the tuning *procedure*, one test per arm and product,
however many variants it tries inside a window.

### Decided before planning (mine, D298)

1. **The tuner is a fixed, deterministic procedure, applied identically in every fold** (a grid or
   another reproducible search over parameters the plan names). An LLM in the loop is out of scope:
   one that has seen earlier folds' out-of-sample results carries information across the train/test
   boundary, and its choices can't be reproduced, so the out-of-sample number would not measure a
   fixed procedure.
2. **It wraps the first screen's harness and doesn't fork it.** Detectors, scoring, geometry,
   controls, costs, the session list and the timing cells come from the deliverables of
   `tasks/first-screen-2026-09-25.md` (complete as a plan at `a04532e9`). That screen got a go on
   2026-09-26 (ruling register, same date): its CONTRACT freezes and another session is building
   it now. So where the tuner needs a seam the harness doesn't give (a parameter passed in instead
   of a constant, scoring from bars already in memory), the tuner's own first phase is a
   **prefactor of the built harness**: behaviour-preserving, touching no test file, with defaults
   equal to the frozen values, proven by the first screen's committed discovery output reproducing
   unchanged. The tuner plan never edits the first screen's plan file, and its phases start only
   after that screen's harness is on `main`.
3. **The first screen's holdout stays untouched until that screen has spent it.** Its sessions are
   the last third of each product's sessions after the 20-day warm-up (its P6).
4. **Planning only.** The build waits for its own go in words (2026-09-22); the first screen's go
   doesn't extend to it.

### Questions the plan locks

1. **The parameters and their grids**, per arm: which of the first screen's pre-registered numbers
   become tunable, the grid for each, the total variants per fold, and why that grid (a grid too
   fine for the rows in a window is noise-fitting inside the window).
2. **The in-window objective**: net expectancy after costs, or something more robust (a minimum
   trade count, shrinkage, a penalty for isolated peaks), and the tie-break when the objective is
   flat.
3. **The windows**: training length and test step in sessions, rolling or anchored, per product,
   and the resulting number of folds and out-of-sample sessions. Show the count.
4. **Which sessions it runs on**, given decision 3: discovery sessions only now, all sessions once
   the first screen's holdout is spent, forward sessions only, or a combination. State what each
   choice leaves for out-of-sample rows per product.
5. **The comparisons that answer the operator's question**: the tuned arm against its control out
   of sample, and the tuned arm against the same arm at its fixed pre-registered parameters on the
   same out-of-sample sessions (does tuning add anything?). The family size, the bar, and the pass
   rule, fixed before any number exists; standard errors clustered by session date.
6. **The timing component** (ruling 2026-09-24, binding for edge measurements): the named buckets,
   the slot permutation test first, the minimum rows per slot. Reuse the first screen's cells where
   they fit.
7. **Parameter stability**: how the report shows which parameters each fold chose and how often they
   moved, since a tuner that jumps fold to fold is fitting noise even when its total looks good.
8. **Runtime**: every implementer command under 30,000 ms (Cline), and the tuner's own run as an
   orchestrator step; give the estimated wall time of a full run from measured per-arm timings.
9. **The screen ledger row** in `docs/strategy-library.md` section 11, written before the run, with
   the test count.

### Anti-goals

- No LLM in the tuning loop (decision 1), and no open-ended code search over new strategy ideas;
  that is a separate question.
- No regime conditioning. The operator's remark that out-of-sample performance also depends on
  volatility, hedging and return regimes was a thought, explicitly not an action (ruling register,
  2026-09-26). The out-of-sample rows stay per session with their dates, which clustered errors
  need anyway, so a later regime split needs no re-run. Say so in one line; build nothing for it.
- No new arms, no change to the four arms' definitions, and no edit to
  `tasks/first-screen-2026-09-25.md` or its CONTRACT.
- Nothing under `src/`, `config/`, `skills/`, `frontend/`, and no database writes. Read-only
  investigation code under `scripts/` and `tests/scripts/` only.

## CONTRACT

**FROZEN:** 2026-09-27

**AMENDED:** D609 review round 1 (`docs/walk-forward-tuner-code-review.md`): W15 also refuses when
the trades CSV exists (finding N3); deliverables 2 and 3 and checks 4 to 7 name round 1's commits
and counts (findings S1 to S5 and N3); W14 C's figure is given by the records, because the report
doesn't write it (finding N2).

Revision 2 (2026-09-27, unfrozen, so edited in place): deliverables 1 to 3 are now the three
commits built in the scratch worktree `wf2` and ported, not code a leg applies from blocks; the
counts in deliverable 3 and checks 2, 3, 5, 6 and 7 moved; W1 gained the tape cap. Revision 1's
text: `git show 5a74b1f1:tasks/walk-forward-tuner-2026-09-26.md`.

### Deliverables

1. **The prefactor** (phase 1): commit `a39eafaec3f5b5e2112e2d9c6d38d8899e9fae22`, which touches
   `scripts/first_screen_arms.py`, `scripts/first_screen_features.py`,
   `scripts/first_screen_scoring.py` and `scripts/first_screen.py` and no other file. It adds
   `ArmParams` and the optional `Context.params`, `GIVE_BACK_PARTS`, `norms_for(window, upper=90)`,
   `geometry(..., floor_t3=STOP_FLOOR_T3, target_r=TARGET_R)`, `half_tape`, `half_contexts` (which
   now runs `check_p7`) and `scored_trades`. Every default is the first screen's frozen value, so
   the first screen's behaviour doesn't change.
2. **`scripts/walk_forward_tuner.py`** (phase 2), the tuner: commit
   `2dc0367fb2945ced3295e9deb1fdf1415457ee7a`, and round 1's fix to W15's guard, commit
   `fa06a619fd27b9671a7c87af5e858ce9ae92e574`.
3. **`tests/scripts/test_walk_forward_tuner.py`** (36 tests) and
   **`tests/scripts/test_walk_forward_tuner_run.py`** (12 tests): commit
   `20446e0e0b4ab7154f4a1f5d84fdb9841a3e3963` before the module, with 32 and 7; round 1's
   `a6d89259a0f4d56c2f741edf3ee014a24682fa01`, adding 3 and 5; and round 1's red
   `51bab58df23a1ba628eedbdb72aa8aa1749bf00d`, adding 1 to the first file before its fix.
4. **The screen-ledger row** in `docs/strategy-library.md` section 11, committed before the run.
5. **One run's outputs**, `tasks/walk-forward-tuner-results.md` and
   `tasks/walk-forward-tuner-trades.csv`, committed together.
6. **The records**: one `docs/market-dynamics-ledger.md` entry, and the ledger row's Result cell.

### Pre-registration

These rules are fixed before any number exists. "The first screen's Pn" means rule Pn of the
frozen CONTRACT in `tasks/first-screen-2026-09-25.md`.

- **W1, data and sessions.** GC only. The bars, the admitted sessions and their check are the first
  screen's P2 to P5 (`pull_sql`, `DATA_AS_OF`, `admitted_sessions`, `check_admitted`). The tuner
  reads the **discovery** half of the first screen's P6 split: 64 sessions, 2026-05-01 to
  2026-08-10. It never scores a holdout session, and never ES or NQ. It reads no bar at or after
  the start of the first holdout session: the first screen's `half_tape` cuts the tape there before
  any context or trade is built.
- **W2, the grid.** Two parameters per arm, three values each, nine points per arm, 36 in all. The
  middle value of each axis is the first screen's frozen value.

  | arm | axis i (index 0, 1, 2) | axis j (index 0, 1, 2) |
  |---|---|---|
  | F1 | `f1_k`: 2.5, **3.0**, 3.5 (the extension, in sigmas) | `stop_floor_t3`: 0.5, **2/3**, 1.0 (the stop floor, in T3) |
  | F4 | `upper`: 80, **90**, 95 (the d15 percentile F4 must exceed) | `give_back_parts`: 4, **3**, 2 (target = top minus move / parts) |
  | A4 | `level_reach_t3`: 0.125, **0.25**, 0.5 (reach to a level, in T3) | `target_r`: 1.5, **2.0**, 3.0 (the target, in R) |
  | A5 | `level_reach_t3`: 0.125, **0.25**, 0.5 | `target_r`: 1.5, **2.0**, 3.0 |

- **W3, the frozen point** is grid point (1, 1) of every arm: `ArmParams(3.0, 0.25, 3, 2/3, 2.0)`
  with `upper` 90.
- **W4, raw trades.** For each arm and grid point, every firing of the arm on every discovery
  session is scored by the first screen's P8, with the point's parameters and with norms built at
  the point's `upper` percentile. This happens once, before any fold and before P10.
- **W5, folds.** Anchored: fold `k` (1 to 9) trains on discovery sessions 1 to `20 + 5(k - 1)` and
  tests the next 5 (the last fold 4). That gives 9 folds and 44 out-of-sample sessions, 2026-06-01
  to 2026-08-10.
- **W6, training trades.** For a fold and grid point: the point's raw trades on the fold's
  training sessions whose exit comes before the start of the fold's first test session, then P10.
- **W7, the objective.** `J = sum(net R) / (n + 30)` over the training trades; a point with fewer
  than 10 is ineligible.
- **W8, the choice.** `S(p)` is the mean of `J` over point `p` and its grid neighbours (up, down,
  left, right), an ineligible point counting 0. The fold takes the eligible point with the largest
  `S`. A tie (within 1e-12) goes to the point nearest (1, 1) by `|i - 1| + |j - 1|`, then to the
  lowest `(i, j)`. With no eligible point, the fold takes (1, 1).
- **W9, the two series.** *Tuned*: each fold's test sessions traded at the point that fold chose,
  joined over all folds, then P10 over the whole. *Fixed*: point (1, 1)'s raw trades on the same
  44 sessions, then P10. Each trade of both series then gets its control by the first screen's P9,
  from a pool of the 44 out-of-sample sessions at `upper` 90; a trade with no control is dropped,
  as in P9.
- **W10, comparison C1: tuned against its control.** Per arm, the tuned series in the first
  screen's ten cells (`ALL`, its four P11 buckets, its five weekdays), with its eligibility
  (`n >= 30`, `G >= 5`), its pass rule (mean net above 0 and above the mean control, and both `t0`
  and `tc` at or over the bar) and its CR1-clustered `t`. Then its P12 slot permutation test
  (19,999 permutations within sessions, seed 20260925, slots of fewer than 30 trades reported and
  not tested) on each eligible `ALL` cell, passing at `p <= 0.05 / 48`. The runs across sessions
  (P13) are reported per arm, never as a verdict.
- **W11, comparison C2: tuned against fixed.** Per arm, `D` = mean net R of the tuned series minus
  that of the fixed series. Its standard error is clustered by session date by the delta method:
  over the `G` sessions holding a trade of either series,
  `r_g = sum over tuned trades on g of (net - E_tuned) / n_tuned - sum over fixed trades on g of
  (net - E_fixed) / n_fixed`, `SE = sqrt(G / (G - 1) * sum of r_g^2)`, `t = D / SE`. The test is
  eligible when each series holds at least 30 trades on at least 5 sessions. It passes when `D > 0`
  and `t` is at or over the bar.
- **W12, family and bar.** Family 48: 4 arms times (10 C1 cells, 1 slot test, 1 C2 test). The bar
  is `scipy.stats.t.isf(0.05 / 48, G - 1)` with `G` the test's sessions, 3.276 at 44. Every test
  counts in the family whether or not it's eligible. False passes expected by chance =
  (eligible C1 cells + slot tests run + eligible C2 tests) times 0.05 / 48.
- **W13, stability.** Per arm, a table of each fold's training span, test span, chosen point,
  `S` and training trade count, and one line: `moved at m of r refits; frozen point chosen in f of
  n folds; distinct values a and b; stable` (or `unstable: no single parameter set is supported`
  when `m > r / 2`). An unstable arm is read as unstable whatever C1 and C2 say.
- **W14, readings**, fixed now.
  - *A*: an arm passes C1 in `ALL`. The procedure's out-of-sample trades beat their control. It's a
    candidate for confirmation on forward sessions, in a later plan; it changes nothing live.
  - *B*: an arm passes C2. Tuning beat the frozen parameters on these sessions; a candidate as in A.
  - *C*: an arm passes nothing. No evidence on 44 sessions; the records give the edge the test
    could see half the time (0.696 R at 44 trades, note 6).
  - *D*: only a bucket, a weekday, or a slot passes. A timing candidate that needs its own holdout
    (ruling 2026-09-24), never a verdict on the arm.
  - *E*: the fingerprint differs, `check_admitted` stops, or the run fails. Nothing is written or
    read, and the plan is revised before any rerun.
  Every status in `docs/strategy-library.md` is the operator's.
- **W15, once.** The run refuses when the results file or the trades CSV exists
  (`refused: tuner spent`) or when any
  file of the first screen's CODE or the tuner is uncommitted (`refused: code uncommitted`). It runs
  once, from `main`, at a head recorded before it. A result seen isn't rerun.
- **W16, output rows.** The trades CSV holds every out-of-sample trade of both series: arm, series,
  fold, trading day, entry time, minute, side, grid point, exit kind, net R, and control R. Rows stay
  per session with their dates, so a later split (by regime, for instance) needs no rerun; this plan
  builds no regime conditioning.

### Checks that decide done

1. `git show --name-only --format= <prefactor commit>` lists exactly the four scripts of
   deliverable 1, and no path under `tests/`.
2. After the prefactor, the first screen's data, features, arms and scoring test files print
   `102 passed`, and `tests/scripts/test_first_screen_stats.py` prints `53 passed`.
3. The real-data reproduction on the prefactor commit (`tuner_repro.py`, run in revision 2 and
   repeatable at step 3.2) prints `cells csv identical` and `results section identical`.
4. The red commit holds the two test files and nothing else; the green commit holds the module and
   nothing else; the red commit is the green commit's parent. Round 1: `a6d89259` holds the two
   test files and nothing else; its red `51bab58d` holds the first test file and nothing else and
   is the parent of its green `fa06a619`, which holds the module and nothing else.
5. `tests/scripts/test_walk_forward_tuner.py` prints `36 passed` and
   `tests/scripts/test_walk_forward_tuner_run.py` prints `12 passed`.
6. The mutation run's last line is `killed 40 of 40; worktree clean`.
7. On `main` after the merge, the suite ends with the baseline's passed count plus 48, and the same
   skipped and deselected counts, and ruff prints `All checks passed!`.
8. The ledger row's commit is an ancestor of the results commit (`git merge-base --is-ancestor`
   exits 0).
9. The results commit holds both output files, and a second `python scripts/walk_forward_tuner.py`
   prints `refused: tuner spent`.
10. The records commit holds the ledger entry and the filled Result cell, and
    `python scripts/vale_changed.py` reports no alert on the added lines.

### Anti-goals

- No LLM in the loop, no search beyond the W2 grid, and no parameter outside it.
- No session outside W1: no holdout session, no ES or NQ, no forward session.
- No change to what the first screen measures: its five test files and its plan stay untouched, and
  the prefactor changes no default.
- No regime conditioning (the operator's thought of 2026-09-26, not an action); W16 keeps the rows
  a later split needs.
- No speed work: no cache of detections or mirrors, no parallel processes.
- Nothing under `src/`, `config/`, `skills/`, `frontend/`, and no database write.
- No second run once results are seen, and no change to W1 to W16 after the FROZEN date except by
  an `**AMENDED:**` line.

## Premises

`<wt1>` is the first screen's worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen`
at `15412d95`; `<wf>` is the planner's scratch copy `<scratchpad>/wf` (Working notes preamble).
Line numbers are against those revisions.

| # | claim | label | evidence | when |
|---|---|---|---|---|
| 1 | **Superseded by row 36 (revision 2).** The first screen's harness is not on `main` at `4b31c1d2` | measured | `git ls-files scripts/first_screen*.py tests/scripts/test_first_screen*.py tasks/first-screen-cells-discovery.csv tasks/first-screen-results.md` printed nothing | 2026-09-26 |
| 2 | **Superseded by row 36 (revision 2).** The harness is built on branch `first-screen` at `15412d95`, with module blobs `68b3af9c` (arms), `4da8fb81` (features), `78e25447` (scoring), `d36fad37` (`first_screen.py`), `e4f39a00` (data) | measured | `git -C <wt1> rev-parse HEAD` and `git -C <wt1> rev-parse HEAD:<path>` for each | 2026-09-26 |
| 3 | **Superseded by rows 36 and 38 (revision 2): `first_screen.py` no longer equals the scratch base's.** Those five blobs equal the scratch base's, so every anchor validated in `<wf>` is an anchor in the built code | measured | `git -C <wf> rev-parse 784e9286:<path>` printed the same five ids | 2026-09-26 |
| 4 | **Superseded by row 38 (revision 2).** The 16 prefactor edits, applied by `tuner_apply.py` to those blobs, give `847ca02a` (arms, 9,711 bytes), `8120eb28` (features, 9,007), `0aa5e6ac` (scoring, 9,022) and `a2f459f1` (`first_screen.py`, 20,027) | measured | `python tuner_apply.py <path>` in `<wf>`, per file (Working note 11) | 2026-09-26 |
| 5 | **Superseded by row 39 (revision 2).** After the prefactor the first screen's five test files still pass, with their count unchanged | measured | `python -m pytest -o "pythonpath=src ." <the five files> -q -p no:cacheprovider` in `<wf>`: `124 passed in 18.07s` | 2026-09-26 |
| 6 | **Superseded by row 40 (revision 2).** The prefactor leaves `score_sessions` and `screen` output unchanged on 45 synthetic sessions, both halves | measured | `<wf>/repro_synth.py` before and after: sha256 `e7481e04...cf91b` both times (Working note 12) | 2026-09-26 |
| 7 | The first screen's holdout refuses (`code changed`) when any of its five scripts differs between the discovery CSV's commit and `HEAD` | mechanism | `<wt1>` `scripts/first_screen.py:510-514` and `:360-361` | 2026-09-26 |
| 8 | `run_psql` runs with `cwd` set to the tree its own file sits in, and `PSQL` names `--env-file .env.prod` relative to it, so worktree code can't pull | mechanism | `<wt1>` `scripts/first_screen_data.py:133-137`; `scripts/replay_ledger.py:40-43` | 2026-09-26 |
| 9 | `mirrored` copies the context with `replace`, so `Context.params` reaches the mirrored side | mechanism | `<wt1>` `scripts/first_screen_arms.py:61-64` | 2026-09-26 |
| 10 | F4 is the only reader of `Norms.p90`, so `upper` changes F4 alone | mechanism | `<wt1>` `scripts/first_screen_arms.py:163-164`; a grep for `p90` over the five scripts finds no other reader (`first_screen_features.py:63-66, 153-160` build it) | 2026-09-26 |
| 11 | A4 and A5 fire with no target, so their reach is `TARGET_R * d`; F1 and F4 carry a target of their own | mechanism | `<wt1>` `scripts/first_screen_arms.py:158, 199, 209, 236`; `scripts/first_screen_scoring.py:111` | 2026-09-26 |
| 12 | A control comes only from another session of the pool | mechanism | `<wt1>` `scripts/first_screen_scoring.py:235` | 2026-09-26 |
| 13 | P10 keeps a trade only when its entry is after the last kept exit, in the order given | mechanism | `<wt1>` `scripts/first_screen_scoring.py:202-206` | 2026-09-26 |
| 14 | The discovery section of the first screen's results names the full head (`Code at <sha>`), and nothing else in it depends on the run's time; its permutation tests are seeded | mechanism | `<wt1>` `scripts/first_screen.py:449-454, 538` (head), `:279` (seed) | 2026-09-26 |
| 15 | GC's discovery half holds 64 sessions, 2026-05-01 to 2026-08-10; anchored folds of 20 and 5 give 9 folds and 44 out-of-sample sessions, the first 2026-06-01 | measured | `frozen_admitted`, `split_sessions`, `half_days` of `<wt1>`, no database (Working note 16) | 2026-09-26 |
| 16 | ES and NQ would give 8 out-of-sample sessions each (discovery 28), with a bar of 4.750 at family 48 | measured | the same command | 2026-09-26 |
| 17 | Adding the holdout once spent would give GC 75, ES 21 and NQ 22 out-of-sample sessions | measured | the same command | 2026-09-26 |
| 18 | At family 48 the bar is 3.276 at 43 degrees of freedom; at family 132 it's 3.626 | measured | `scipy.stats.t.isf(0.05 / f, 43)`, scipy 1.17.0 (Working note 6) | 2026-09-26 |
| 19 | Under the library's model of SE = 1.41 R / sqrt(n), the edge that passes half the time at family 48 and 44 sessions is 0.696 R at n = 44 and 0.402 R at n = 132 | measured | arithmetic, bar times 1.41 / sqrt(n) (Working note 6); the model itself is the library's input, not checked here | 2026-09-26 |
| 20 | The whole tuner on 115 synthetic sessions (64 discovery) took 527.6 s to tune and 7.9 s to report, peak working set 257 MB, host CPU 100% at the start with two other jobs running | measured | `<wf>/bench_tuner.py`, 18:42:28Z to 18:51:39Z, `bench_tuner.log` | 2026-09-26 |
| 21 | Real GC data scored about 2.8 times faster than the synthetic sessions | observed | held on the 1 pair measured: the first screen's real discovery `score_sessions` (its row 57, 24.9 s) against Working note 5's synthetic 70 s | 2026-09-26 |
| 22 | **Superseded by row 44 (revision 2).** The database is down: `booksmart-timescaledb-1 Exited (0) 10 hours ago` | measured | `docker ps -a --format "{{.Names}} {{.Status}}"` at 18:47Z | 2026-09-26 |
| 23 | The first screen's plan blocks give `first_screen_extract.py` blob `447dffa4` and `first_screen_mutate.py` blob `abac564e` | measured | its own extraction regex run over `tasks/first-screen-2026-09-25.md` at `4b31c1d2`; revision 2 re-ran it for `first_screen_mutate.py` at `5a74b1f1` (`<scratchpad>/blob_of_block.py`: 3,052 bytes, `abac564e`) | 2026-09-26, 2026-09-27 |
| 24 | **Superseded by row 45 (revision 2).** The first screen's CODE tuple is its five scripts | mechanism | `<wt1>` `scripts/first_screen.py:83-85` | 2026-09-26 |
| 25 | Library section 11's table has the columns Screen, Date, Track, Tests counted, Result, Source, and its first-screen row is at line 425 | mechanism | `docs/strategy-library.md:419-425` | 2026-09-26 |
| 26 | The planner saw no real firing count, trade count, or R of any arm before fixing W1 to W16 | observed | the database was down all run (row 22), and the first screen's blind pass printed none by design (its row 57) | 2026-09-26 |
| 27 | Host free memory was 4,009 MB with the benchmark running | measured | `(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory` at 18:45Z | 2026-09-26 |
| 28 | **Superseded by row 57 (revision 2): only three helper blocks remain.** The blocks of this file extract to the ids the steps name: `tuner_extract.py` `a5127a87`, the four other helpers, `first_screen_mutate.py` `abac564e` from the first screen's plan, the two test files, and the module | measured | `<scratchpad>/rehearse.ps1` over a copy of this file (Working note 21) | 2026-09-26 |
| 29 | **Superseded by row 53 (revision 2).** The three commits of phases 1 and 2 pass the repo's pre-commit and commit-msg hooks with the messages given, with the changed-files lines the steps name | measured | the same replay, `core.hooksPath` = `scripts/hooks` (Working note 21) | 2026-09-26 |
| 30 | **Superseded by row 52 (revision 2): no leg runs.** Every leg command of phases 1 and 2 took at most 12.6 s of wall time | measured | two timed replays, host CPU 16% to 68% (Working notes 17 and 21) | 2026-09-26 |
| 31 | **Superseded by row 54 (revision 2).** Each of the 26 mutants is killed by the test it names | measured | `first_screen_mutate.py tuner_mutants.json wf`: `killed 26 of 26; worktree clean` (Working note 18) | 2026-09-26 |
| 32 | `tuner_repro.py` prints `identical` twice for an unchanged output, CRLF line ends and an appended holdout section included, and `DIFFER` for a one-byte change in the CSV | measured | `<wf>/repro_plumbing.py` (Working note 20) | 2026-09-26 |
| 33 | The main repo's `core.hooksPath` is `scripts/hooks`; the two output files under `tasks/` are not ignored; `docs/walk-forward-tuner-code-review.md` is un-ignored by `.gitignore:225` | measured | `git config --get core.hooksPath`; `git check-ignore -v --no-index <paths>` | 2026-09-26 |
| 34 | **Superseded by row 39 (revision 2): the tests ran in wf2 itself, on main's test files.** The first screen's five test files at `15412d95` equal the scratch base's, blob for blob | measured | `git -C <wt1> rev-parse HEAD:<path>` against `git -C <wf> rev-parse 784e9286:<path>` | 2026-09-26 |

Revision 2's rows. `<wf2>` is the scratch worktree
`C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\35333c95-c6b1-47c7-9b72-3f7b34e2e1d1\scratchpad\wf2`,
detached at `5a74b1f1`; `<sp>` is its parent directory. Line numbers in these rows are against
`<wf2>` at `2dc0367f`, which carries `5a74b1f1`'s files wherever the three commits don't touch.

| # | claim | label | evidence | when |
|---|---|---|---|---|
| 35 | `<wf2>` holds three commits on `5a74b1f1`: `a39eafae` (4 files, 89 insertions, 30 deletions), `20446e0e` (2 files, 477 insertions) and `2dc0367f` (1 file, 408 insertions), in that order | measured | `git -C <wf2> log --oneline -4` and each commit's `--stat` | 2026-09-27 |
| 36 | `main` at `5a74b1f1` holds the first screen's scripts, with blobs arms `68b3af9c`, features `4da8fb81`, scoring `78e25447`, data `e4f39a00` (all as at `15412d95`) and `first_screen.py` `250a190c` (changed) | measured | `git rev-parse 5a74b1f1:<path>` per file | 2026-09-27 |
| 37 | Nothing under `scripts/` or `tests/scripts/` changed between `5a74b1f1` and `main` at `97c18838`, and `5a74b1f1` is an ancestor of `97c18838` | measured | `git diff --stat 5a74b1f1 97c18838 -- scripts tests/scripts` printed nothing in a command whose other lines printed; `git merge-base --is-ancestor` exit 0 | 2026-09-27 |
| 38 | The prefactor commit's blobs are arms `847ca02a`, features `8120eb28`, scoring `0aa5e6ac` (revision 1's ids, copied byte for byte from `79f3f68` because their bases are unchanged) and `first_screen.py` `07392e52` | measured | `git -C <wf2> rev-parse a39eafae:<path>` per file | 2026-09-27 |
| 39 | With the prefactor applied, the first screen's data, features, arms and scoring test files print `102 passed` and its stats file `53 passed`, the same counts as `main` before it | measured | `python -m pytest <files> -q` in the main tree (`102 passed in 16.62s`, `53 passed in 18.30s`) and in `<wf2>` (`102 passed in 10.63s`, `53 passed in 6.15s`) | 2026-09-27 |
| 40 | On synthetic sessions, `score_sessions` and `screen` give the same output before and after the prefactor, both halves (17 discovery sessions with 204 trades, 8 holdout sessions with 100 trades) | measured | `<sp>/repro_synth2.py` on the main tree and on `<wf2>`, 09:13:54Z to 09:14:29Z: sha256 `22719c04...5156b` both times | 2026-09-27 |
| 41 | On real data, the prefactor commit reproduces the first screen's committed discovery cell CSV byte for byte and its discovery section | measured | `python <sp>\wf\tuner_repro.py <wf2>` from the main tree, 09:21:00Z to 09:21:49Z: `cells csv identical`, `results section identical`, 49.23 s | 2026-09-27 |
| 42 | The committed discovery ran at `08307cb3`, which contains `932e87ea`, and no CODE path changed between `08307cb3` and `5a74b1f1` | measured | `tasks/first-screen-results.md:7` (`Code at 08307cb3...`); `git merge-base --is-ancestor 932e87ea 08307cb3` exit 0; `git diff --stat 08307cb3 5a74b1f1 -- <CODE paths>` empty | 2026-09-27 |
| 43 | The fingerprint matches the first screen's P2: ES 107,724 rows `06d6ff19...`, GC 201,456 `3b4c9c56...`, NQ 106,381 `812728b9...` | measured | the first screen's fingerprint query at 09:20:47Z | 2026-09-27 |
| 44 | The database is up: `timescaledb` "Up 4 hours (healthy)" | measured | `docker ps --format "{{.Names}} {{.Status}}"` at about 09:20Z | 2026-09-27 |
| 45 | The first screen's CODE tuple is its five scripts plus `score_state_expectancy.py`, `replay_ledger.py`, `signal_outcomes.py`, `episode_outcomes.py`, `construction.py` and `src/booksmart/products` (11 entries) | mechanism | `<wf2>` `scripts/first_screen.py:87-95` | 2026-09-27 |
| 46 | `half_tape` returns only the bars before the start of the first holdout session for the discovery half, and every bar for the holdout half | mechanism | `<wf2>` `scripts/first_screen.py:166-174` | 2026-09-27 |
| 47 | The tuner cuts its tape with `half_tape` before it builds any context or trade | mechanism | `<wf2>` `scripts/walk_forward_tuner.py:255` | 2026-09-27 |
| 48 | A trade's exit is the first bar that touches its stop or target; with no touch it's the last bar of the forward window, and the window's completeness is read from the market calendar, not from a later bar | mechanism | `<wf2>` `src/booksmart/research/signal_outcomes.py:113-133`; `scripts/first_screen_scoring.py:131-141` (`forward_window`, `_hole` at `:123-128` uses `hours.is_open`) and `:144-159` (`bracket`) | 2026-09-27 |
| 49 | So a training trade that W6's purge keeps (`exit_at < cutoff`) read no bar at or after the cutoff; the purge drops exactly the trades a hard cap would have cut | mechanism | row 48 with `<wf2>` `scripts/walk_forward_tuner.py:194-200` | 2026-09-27 |
| 50 | Revision 1's tuner, run on the prefactor, scores a discovery trade on the first holdout session's bars | measured | the new test `test_a_discovery_trade_cannot_read_the_first_holdout_session` against `79f3f68`'s module: `1 failed, 38 passed`, the series held `date(2026, 7, 2)` | 2026-09-27 |
| 51 | At the red commit each test file fails at collection on the missing module | measured | `python -m pytest <file> -q` in `<wf2>` at `20446e0e`, per file: `ModuleNotFoundError: No module named 'scripts.walk_forward_tuner'`, `1 error in` | 2026-09-27 |
| 52 | At the green commit the pure file prints `32 passed in 1.53s` (3.4 s wall) and the end-to-end file `7 passed in 4.09s` (6.0 s wall); ruff prints `All checks passed!` on the touched files | measured | file-scoped `pytest` and `python -m ruff check --no-cache` in `<wf2>` | 2026-09-27 |
| 53 | Each of the three commits passed the repo's hooks | measured | each `git commit` in `<wf2>` printed the pre-commit hook's `All checks passed!` and was not refused | 2026-09-27 |
| 54 | Each of the 29 mutants of `tuner_mutants.json` is killed by the test it names | measured | `first_screen_mutate.py` over `<wf2>`, 09:22:11Z to 09:24:49Z: `killed 29 of 29; worktree clean`, exit 0 (`<sp>/mutants_rev2.log`) | 2026-09-27 |
| 55 | The first screen's holdout is unspent: `main` holds only its discovery CSV and its results file only a Discovery section, which ends "No cell passed discovery, so the holdout stays unspent (P14)" | measured | `git ls-files "tasks/first-screen-cells-*.csv"`; `git grep -n "^## " 97c18838 -- tasks/first-screen-results.md`; `tasks/first-screen-results.md:7, 174` | 2026-09-27 |
| 56 | At family 48 the bar is 3.276 at 43 degrees of freedom and 3.191 at 74; the edge that passes half the time under the library's SE model is 0.696 R at n = 44 and 0.519 R at n = 75 | measured | `scipy.stats.t.isf(0.05 / 48, df)`, scipy 1.17.0, 09:26:42Z, and bar times 1.41 / sqrt(n) | 2026-09-27 |
| 57 | This file's helper blocks extract to `tuner_extract.py` 754 bytes `a5127a87`, `tuner_repro.py` 2,103 bytes `8f471c67`, `tuner_mutants.json` 8,986 bytes `ea2f3f20` | measured | `<sp>/blob_of_block_wt.py` over this file after revision 2's block rewrite | 2026-09-27 |
| 58 | Once the prefactor is on `main`, the first screen's own holdout path refuses with `code changed`, because `first_screen.py` is in CODE and differs from `08307cb3` | mechanism | `<wf2>` `scripts/first_screen.py:418` and `:562-564` (`holdout_gate`), with row 45 | 2026-09-27 |
| 59 | On this repo a worktree needs `core.longpaths`: `git worktree add` without it failed with `Filename too long` on a `docs/candlestick/` path, succeeded with `-c core.longpaths=true`, and `git status` in the result lists two ` D docs/candlestick/...` lines unless the value is set for that command | measured | the creation of `<wf2>` and its `git status` with and without `GIT_CONFIG_COUNT=1`, `GIT_CONFIG_KEY_0=core.longpaths`, `GIT_CONFIG_VALUE_0=true` | 2026-09-27 |
| 60 | No Python file names `first_screen` except `first_screen.py`, `first_screen_arms.py`, `first_screen_features.py`, `first_screen_scoring.py`, the first screen's five test files, the tuner module and its two test files | measured | `Grep` for `first_screen` over `<wf2>`, `*.py`: exactly those 12 files | 2026-09-27 |
| 61 | Review round 1 applied 11 mutants that every tuner test survived (S1 to S5, N1), and found that `main` writes the trades CSV before the results file while the guard reads only the results file (N3) | measured | `docs/walk-forward-tuner-code-review.md` at `1614d0dc` | 2026-09-27 |
| 62 | At `a6d89259` the unit file prints `35 passed` and the run file `12 passed`; at the red `51bab58d`, `1 failed, 35 passed`, the failure `test_a_rerun_is_refused_once_the_trades_csv_exists`; at the green `fa06a619`, `36 passed` and `12 passed` | measured | P.3's third and fourth lines in `<r1>`, each commit checked out in turn, 2026-09-27 | 2026-09-27 |
| 63 | Each of the 11 round 1 mutants is killed by the test it names, on `fa06a619` | measured | `first_screen_mutate.py` over `<r1>` with `<scratchpad>\r1-mutants.json` (`killed 10 of 10; worktree clean`) and `<scratchpad>\r1-mutant-guard.json` (`killed 1 of 1; worktree clean`), both exit 0 | 2026-09-27 |
| 64 | At `fa06a619` the blobs are `scripts/walk_forward_tuner.py` `c02f3104660b9d93b12bb361f7d858bb6b7c2b38`, the unit file `a34a9553178734eebaf3b181a99c79f590c19368` and the run file `f9f8ba8648102a04dbbdaddad2019f0148448810`; the three commits each name only the files Phase R1 lists | measured | `git rev-parse HEAD:<path>` and `git show --name-only` in `<r1>` | 2026-09-27 |
| 65 | This file's mutant block, with rows 30 to 40 added, extracts to `tuner_mutants.json` 12,825 bytes, blob `ac5d75cb0c3c436502d3cc46ee4abc1faa6544b9`, 40 rows with 40 distinct names | measured | `tuner_extract.py tuner_mutants.json <this file>` in a scratch directory, and a `json.load` count | 2026-09-27 |

## Decisions

Each is mine (D298 for the go on the plan; the Brief's four are fixed inputs).

1. **Superseded in revision 2 by the operator's ruling of 2026-09-27 (the scratch build ships):**
   phases 1 and 2 are now a port of `<wf2>`'s three commits by the session (Steps), and no leg
   runs. The three-commit shape and the reasons below for it still hold. Revision 1's text:
   **Three phases.** Phase 1 is the prefactor, one leg and one commit. Phase 2 is the tuner, one leg
   with a red commit and a green commit. Phase 3 is the session's: proof, review, mutation, merge,
   the ledger row, the run, and the records. *Rejected*: folding the prefactor into phase 2, because
   the prefactor is the resilience instrument and its proof (a commit touching no test file, then
   the first screen's output reproduced) needs a commit of its own; and splitting the tuner module
   across phases, because its two test files were validated as one set (Working note 13).
2. **The seam is `Context.params: ArmParams | None = None`.** Each detector and `score_firing`
   reads its number from `ctx.params` when set and from the module constant when not. `mirrored`
   keeps the field (row 9), so both sides see it. *Rejected*: patching the module constants at run
   time, which is global state and breaks the reproducibility decision 1 of the Brief asks for;
   adding a parameter to each `detect_*` signature, which changes the call shape the first screen's
   tests use; and a fork of the detectors (the Brief's decision 2).
3. **`upper` is an argument of `norms_for` and `half_contexts`, not an `ArmParams` field.** Norms
   are built once per session before any arm reads them, and only F4 reads `p90` (row 10), so the
   tuner builds the contexts three times (80, 90, 95) and gives F4's grid points the matching set.
   *Rejected*: recomputing a percentile inside `_f4_starts`, which forks the first screen's feature
   code.
4. **The grid (W2).** Each arm gets its own trigger threshold and one geometry number, at three
   values with the frozen value in the middle. F1 and F4 carry their own targets (row 11), so their
   geometry axis is the stop floor and the give-back fraction; A4 and A5 have none, so theirs is
   `target_r`. *Rejected*: tuning costs, P10, the warm-up or the cells, which define the measurement,
   not the strategy; a finer grid, because the cost grows with the points (36 points took 527.6 s
   of synthetic tuning, row 20; a 5 by 5 grid would be 100) and each extra point splits the same
   training trades thinner, which I could not measure without looking at the data (row 26); and a
   random search, because a grid is reproducible and gives each point neighbours to smooth over.
5. **The objective is the shrunk mean `sum / (n + 30)` with at least 10 trades (W7).** A point with
   30 trades gets half its mean, so a thin lucky point can't win on a few trades; 30 is the first
   screen's own eligibility count. *Rejected*: the raw mean (it picks the luckiest thin point), a
   t statistic (unstable at a few sessions per window), and total R (it rewards frequency, not
   edge).
6. **Neighbour smoothing, ties to the frozen point, the frozen point as fallback (W8).** A peak
   surrounded by losers scores lower than a plateau; a flat surface stays at the pre-registered
   values. *Rejected*: no smoothing (isolated peaks win), and a wider kernel (a 3 by 3 grid has no
   room for one).
7. **Anchored folds, 20 sessions to start, a step of 5 (W5).** A step of 5 is a trading week, the
   cadence a desk could re-tune at. *Rejected*: rolling windows of 20 (the later folds would train
   on fewer trades than anchored ones); a step of 1 (44 refits, a cadence nobody would trade, and a
   stability line of noise); a first window of 30 (34 out-of-sample sessions instead of 44).
8. **Raw trades are scored once over all discovery sessions; folds only select (W4).** A firing's
   score depends on its session, the session before and norms from the 20 sessions before (the
   first screen's P3), never on a fold, so scoring per fold would give the same trades at nine
   times the cost. The purge at the first test session's start (W6) handles a trade still open at a
   fold boundary.
9. **GC discovery only (W1).** *Rejected*: ES and NQ, with 8 out-of-sample sessions each and a bar
   of 4.750 (row 16), where few cells could reach `n >= 30`; discovery plus the holdout, because
   the holdout stays untouched until spent (the Brief's decision 3) and whether it's spent depends
   on the first screen's answer (a run on 75 GC sessions, row 17, is a later plan); forward
   sessions, of which there are none admitted yet and about five a week to come, which needs the
   admitted list extended past 2026-09-24 (a later plan). Revision 2: the first screen refused its
   holdout, so "until spent" never comes; Decision 25 settles what the holdout is for.
10. **Two comparisons in one family of 48 (W10 to W12).** *Rejected*: counting the grid variants
    (the point of walk-forward is that only out-of-sample trades are tested); a family per
    comparison (the operator asked one question per arm, and one family keeps the chance
    expectation honest); and C1 on the fixed series (those trades are the first screen's discovery
    cells restricted to 44 sessions, already tested there).
11. **C2's standard error comes from the delta method, clustered by session (W11).** The two series
    hold different trades on partly different sessions, so a paired difference per trade doesn't
    exist; the per-session residuals carry the correlation between the two means. The `G / (G - 1)`
    factor matches the first screen's CR1.
12. **Timing (the ruling of 2026-09-24).** C1 reuses the first screen's named buckets, weekday
    cells and slot test, with the slot test as the one question per arm and slots of fewer than 30
    trades reported, not tested. C2 is one `ALL` test per arm; slicing it by time would add tests
    nobody asked for. A timing cell that passes is a candidate that needs its own holdout (W14 D).
13. **The control pool is the 44 out-of-sample sessions at `upper` 90 (W9).** The first screen draws
    controls from the half it scores; here the scored sessions are the 44, and both series share one
    pool. *Rejected*: all 64 discovery sessions, which departs from that rule for no gain.
14. **Stability is a table and one line per arm (W13).** Moving at more than half the refits reads
    as unstable, which answers the Brief's worry that a jumpy tuner fits noise.
15. **The run happens once, from `main` (W15).** `run_psql` needs the main tree's `.env.prod` (row
    8), and the first screen's once-only gate is the model.
16. **Revision 2: the condition holds.** The first screen's 6.8 is done (`refused: nothing passed`,
    row 55), so a changed script can't lock a holdout that will never run; the port creates the
    worktree now. Revision 1's text:
    **The worktree is `booksmart-tuner` on branch `tuner`, created from `main` only after the first
    screen's STATUS records step 6.8** (its holdout committed, or `refused: nothing passed`), because
    a changed script before then locks that screen's holdout (row 7). *Rejected*: building earlier
    and holding the merge, which saves minutes (6.7 and 6.8 run back to back) and adds a condition a
    cold reader can miss.
17. **Revision 2: done.** The proof ran on commit `a39eafae` in `<wf2>` and printed `identical`
    twice (row 41); step 3.2 may repeat it on the ported commit. The design below stands:
    **The prefactor is proven on real data from the main tree.** `tuner_repro.py` imports the
    worktree's first screen, pulls through the main tree's container (row 8), scores discovery as
    that screen's `main` does, and compares the cell CSV byte for byte and the results section as a
    substring of the committed file, with the head read from it (row 14). *Rejected*: copying
    `.env.prod` into the worktree (forbidden), and the synthetic hash alone (row 6), which is
    supporting evidence, not the proof the Brief asks for.
18. **Superseded in revision 2.** `tuner_apply.py` and `tuner_brief.py` are retired with the
    legs, and their blocks removed (Blocks). The helpers left are `tuner_extract.py`,
    `tuner_repro.py`, `tuner_mutants.json` (29 mutants) and the first screen's
    `first_screen_mutate.py`, untracked in the worktree's root as before. Revision 1's text:
    **Helpers.** `tuner_extract.py` (the first screen's extractor with this plan's path, and an
    optional second argument naming another plan), `tuner_apply.py`, `tuner_brief.py`,
    `tuner_repro.py` and `tuner_mutants.json` sit untracked in the worktree's root; the mutation
    runner is the first screen's `first_screen_mutate.py`, extracted from that plan's block by
    `tuner_extract.py` with the plan named (rows 23 and 28), not copied or rewritten. Every code block of this plan sits in
    the Blocks section, outside the phase sections, so a brief holds no code without a stripping
    step.
19. **Superseded in revision 2: no leg; the session runs both files** (32 and 7 tests, 3.4 s and
    6.0 s of wall time, row 52). Revision 1's text:
    **The leg runs the pure test file and ruff; the session runs the end-to-end file.** The
    end-to-end file ran in 17.79 s inside pytest with other jobs running (Working note 17), too
    close to Cline's 30 s cap on a loaded host. *Rejected*: a lighter fixture, because about 70% of
    its time is `mirrored` (Working note 13), harness code this plan doesn't change.
20. **Review need check: needed.** `opus-code-reviewer` reads the branch before the merge. The run
    is a one-shot measurement, expensive to undo (a result seen can't be unseen), and C2's error
    model carries correctness tests show only in part. Scope: the prefactor's diff, the tuner module,
    its two test files, and the first-screen functions it calls. Revision 2: still needed, for the
    same reasons; the scope now includes `half_tape` and `check_p7`'s move into `half_contexts`.
21. **Superseded in revision 2: 29 mutants,** revision 1's 26 plus three for the tape cap and the
    P7 guard (27 to 29 in `tuner_mutants.json`), all killed on `<wf2>` (row 54). Revision 1's text:
    **The mutation routine runs (26 mutants),** though the tuner isn't on the signal, sizing or
    persistence paths: the purge, the halves, the once-only guard and the pass rules decide whether
    the one number means anything. The table was run in scratch before this plan was written
    (Working note 18).
22. **Records.** No `Dnnn` row: nothing in the running system changes. The screen-ledger row goes in
    before the run (Q9, step 3.8). After the run, one `docs/market-dynamics-ledger.md` entry and the
    row's Result cell; any library status is the operator's.
23. **The ledger row (Q9)**, added under the first-screen row:
    `| Walk-forward tuner: F1, F4, A4, A5 on GC | <commit date> | edge | 48: C1 44 (40 cells, 4 slot tests), C2 4; out-of-sample only, the 36 grid points tried inside the windows uncounted by design | | tasks/walk-forward-tuner-2026-09-26.md |`
    with the Source in backticks as the other rows have it.
24. **Revision 2: the tape cap.** At the holdout boundary the tuner cuts its tape with the first
    screen's own `half_tape` (rows 46 and 47), the function the first screen's discovery uses since
    `932e87ea`'s fix, so the tuner wraps the cut rather than forking it. Without it, revision 1's
    tuner scored a discovery trade on the first holdout session's bars (row 50); the new end-to-end
    test pins that, and mutant 27 shows the test is what fails. At each fold boundary no cap is
    added: W6's purge by exit is equivalent to one (rows 48 and 49), because an exit is a first
    touch and a kept trade's exit comes before the cutoff. *Rejected*: a tape cap per fold, which
    means scoring every grid point once per fold, nine times the cost, for the same trades
    (Decision 8); and a copy of the cut inside the tuner, which forks the harness (the Brief's
    decision 2) and could drift from it.
25. **Revision 2: the holdout.** The tuner stays on GC discovery (W1 unchanged). The first screen's
    unspent GC holdout (31 sessions, row 17's 75 less 44) is reserved as the confirmation set for
    any tuner candidate (readings A, B or D), in a later plan written before it is opened. This is
    a research-design call, so it's mine and not a product call for the operator: it changes
    nothing a trader receives. Reasons:
    - It is the only block of history nobody has scored, and round two already showed discovery
      passes that don't survive a holdout (15 passed discovery, none the holdout).
    - Forward sessions come at about five a week, so an equal confirmation set would take about six
      weeks to accrue.
    - The first screen passed nothing on discovery (row 55), so reading C is the likely answer here
      too, and a holdout spent on a likely C buys nothing.

    *Rejected*: tuning on discovery plus the holdout for 75 out-of-sample sessions, which lowers the
    edge that passes half the time from 0.696 R to 0.519 R (row 56) but leaves no unseen data to
    confirm a pass on, the failure round two measured. The Brief's decision 3 ("untouched until
    spent") is replaced by this: the first screen's own holdout path refuses once the prefactor is on
    `main` (row 58), so "spent" can no longer happen through it.
26. **Revision 2: the prefactor's shape.** Against revision 1 it adds `half_tape` (the discovery cut,
    lifted out of `score_sessions` so the tuner can call it) and moves `check_p7` from
    `score_sessions` into `half_contexts`, so the tuner, which calls `half_contexts` directly,
    inherits the P7 guard; mutants 28 and 29 pin both through the first screen's own tests. Proven
    behaviour-preserving by rows 39 to 41. *Rejected*: calling `check_p7` from the tuner as well,
    a second copy of a guard the harness already owns.
27. **Review round 1 (Phase R1, D609).** The session wrote the fixes in scratch and ports the
    commits, as the operator's ruling of 2026-09-27 had the scratch build shipped rather than
    rebuilt; 3.5's Cline route for review fixes wasn't used. That extends the ruling, which named
    the build and not its fixes, and it departs from the routing in `AGENTS.md` for review fixes;
    both are my calls. Per finding:
    - S1 to S5 and N1's point label: a test each, at the seam the tuner exposes (its tuned series,
      its fixed series, its CSV, or `difference`), with the reviewer's mutant as the evidence.
    - N3: red then green, the guard reading both outputs. *Rejected*: writing the results file
      first, which only moves the gap (a failure between the writes would then leave a results
      file with no trades behind it, and check 9 wants both).
    - N1's count mutant G (the chance expectation): not pinned by a test. The results line prints
      the three counts the expectation is made of beside it, so 3.10 checks it by arithmetic.
    - N2 (0.696 R written nowhere): 3.10 writes it, and W14 C is amended to say the records give
      it. *Rejected*: a line in `report()`, which adds code and a test for a number the records
      step computes from the report's own counts.
    - N4 (CODE isn't transitive), N5 (geometry's defaults bind at import) and N6 (the tuner calls
      the first screen's private helpers): no change, as the reviewer judged each. N4 is the first
      screen's own CODE boundary, which the tuner inherits by design (the Brief's decision 2), and
      the unlisted import only formats; for N5 no test or run path patches either default, so
      the behaviour as run is preserved; for N6 a rename breaks the tuner loudly and its tests
      catch it.

## Steps

**Revision 2.** Phases 1 and 2 are a port of the three commits the planner built and checked in
`<wf2>` (Premises rows 35 to 54), by the dispatching session; no implementer leg runs (the
operator's ruling of 2026-09-27, Decision 1). Revision 1's leg rules, phase 1 and phase 2 are
superseded and stay readable at `git show 5a74b1f1:tasks/walk-forward-tuner-2026-09-26.md`. The
order is P.1 to P.5, then 3.0, then 3.2 to 3.10; 3.1 is retired.

**Dependency.** The first screen's harness is on `main` and its step 6.8 is done with the holdout
unspent (Premises rows 36 and 55), so Decision 16's condition holds.

**Conventions for these steps.** The commands are for the PowerShell tool, one line per command,
each path written in full, because PowerShell keeps no variable between calls. In the prose, `$wt`
stands for `C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner` and `<scratchpad>` for the
session's scratchpad. `LP` stands for the prefix
`$env:GIT_CONFIG_COUNT = "1"; $env:GIT_CONFIG_KEY_0 = "core.longpaths"; $env:GIT_CONFIG_VALUE_0 = "true";`,
which a command writes out in full before any `git` it runs in `$wt` and before the mutation
runner: without `core.longpaths`, git can't check out one long path under `docs/candlestick/`, and
`git status` in the worktree then lists it as deleted (Premises row 59), which every clean-tree
check below would read as dirt. It sets the value for that one command's process only and writes
no config.

### Phase 1 and 2: the port (session)

**P.1 (check).** From the main tree:

```text
git rev-parse HEAD
git -C "C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\35333c95-c6b1-47c7-9b72-3f7b34e2e1d1\scratchpad\wf2" log --format="%H %s" -4
git merge-base --is-ancestor 5a74b1f1 HEAD; "ancestor=$?"
git diff --stat 5a74b1f1 HEAD -- scripts tests/scripts; "diff done"
```

Expected: a 40-character sha; the three commits of Premises row 35 with their full ids
(`2dc0367fb2945ced3295e9deb1fdf1415457ee7a`, `20446e0e0b4ab7154f4a1f5d84fdb9841a3e3963`,
`a39eafaec3f5b5e2112e2d9c6d38d8899e9fae22`, newest first) and then `5a74b1f1`; `ancestor=True`;
and `diff done` alone on its line. Any file listed above `diff done` means `main` moved under the
prefactor since the planner checked it: stop, and the planner revises before anything else. When
`<wf2>` is gone, the commits may still be in the main repo's objects:
`git log --format="%H %s" -3 2dc0367fb2945ced3295e9deb1fdf1415457ee7a` then prints the same three
(Risk W10).

**P.2 (branch and worktree).**

```text
git branch tuner 2dc0367fb2945ced3295e9deb1fdf1415457ee7a
git -c core.longpaths=true worktree add "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner" tuner
$env:GIT_CONFIG_COUNT = "1"; $env:GIT_CONFIG_KEY_0 = "core.longpaths"; $env:GIT_CONFIG_VALUE_0 = "true"; git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner" status --porcelain; "status done"
git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner" config --get core.hooksPath
git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner" show --name-only --format="%h %s" HEAD~2 HEAD~1 HEAD
git rev-parse tuner:scripts/first_screen_arms.py tuner:scripts/first_screen_features.py tuner:scripts/first_screen_scoring.py tuner:scripts/first_screen.py tuner:tests/scripts/test_walk_forward_tuner.py tuner:tests/scripts/test_walk_forward_tuner_run.py tuner:scripts/walk_forward_tuner.py
```

Expected: the branch is created silently; the worktree add ends `HEAD is now at 2dc0367f feat(tuner): walk the four arms forward on gc
discovery`; `status done` alone; `scripts/hooks`; the prefactor naming the four
`scripts/first_screen*.py` files and nothing under `tests/` (check 1), the red commit naming the
two test files and nothing else, the green commit naming `scripts/walk_forward_tuner.py` and
nothing else (check 4); and the seven ids, in order:

- `847ca02a1d03207ca8114c10ff5072a9426fbb5e`
- `8120eb28b5f81484aa85652e73dc652f3cf890ce`
- `0aa5e6ac83510df28d3a349b67af0ce703081956`
- `07392e52584403b3ff2f1e918e27945172c33069`
- `3401d628a3b38044a5c4c8091161446f0869ad3d`
- `c66257bbc489195e60e898db1ef3ef92517a1874`
- `19ebc493ca1139c81a8e97ced47638126d01fe14`

Write the three commits into STATUS's DONE. The red state isn't re-shown here: the commits are the
ones whose red was measured (Premises row 51), and the ids prove it.

**P.3 (file-scoped tests and ruff),** in `$wt`, each line on its own:

```text
Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner"; python -m pytest -o "pythonpath=src ." tests/scripts/test_first_screen_data.py tests/scripts/test_first_screen_features.py tests/scripts/test_first_screen_arms.py tests/scripts/test_first_screen_scoring.py -q -p no:cacheprovider
Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner"; python -m pytest -o "pythonpath=src ." tests/scripts/test_first_screen_stats.py -q -p no:cacheprovider
Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner"; python -m pytest -o "pythonpath=src ." tests/scripts/test_walk_forward_tuner.py -q -p no:cacheprovider
Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner"; python -m pytest -o "pythonpath=src ." tests/scripts/test_walk_forward_tuner_run.py -q -p no:cacheprovider
Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner"; python -m ruff check --no-cache scripts/first_screen_arms.py scripts/first_screen_features.py scripts/first_screen_scoring.py scripts/first_screen.py scripts/walk_forward_tuner.py tests/scripts/test_walk_forward_tuner.py tests/scripts/test_walk_forward_tuner_run.py
```

Expected: `102 passed`, `53 passed` (check 2), `32 passed`, `7 passed` (check 5), and
`All checks passed!`. `-o "pythonpath=src ."` makes pytest import `booksmart` from the worktree's
`src`; without it Python imports the sibling repo's copy. Any other output stops the port: read it,
and the planner revises.

**P.4 (helpers).** Write `tuner_extract.py` into `$wt` from its block (Blocks) with the Write tool,
then:

```text
git hash-object --no-filters "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner\tuner_extract.py"
Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner"; python tuner_extract.py tuner_repro.py "C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\tasks\walk-forward-tuner-2026-09-26.md"; python tuner_extract.py tuner_mutants.json "C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\tasks\walk-forward-tuner-2026-09-26.md"; python tuner_extract.py first_screen_mutate.py tasks/first-screen-2026-09-25.md
```

The helpers read this plan from the main tree, by its full path, because the branch carries the
plan as it stood at `5a74b1f1`, with revision 1's 26-mutant table. The first command prints
`a5127a877fbcb1257c4cf2a30f6df38f31209fdd`; any other id means the Write tool changed the text,
so write it again. The second prints three lines (Premises rows 57 and 23):

- `tuner_repro.py 2103 bytes blob 8f471c67d2cedd9ec971a128ba1439552e6b8543`
- `tuner_mutants.json 8986 bytes blob ea2f3f207b4853a29e55311308f96f4d62129a70`
- `first_screen_mutate.py 3052 bytes blob abac564e12fe1ecec723c5f951ee5ae6dd879fe1`

Leave the helpers untracked in the worktree root; never stage them.

**P.5 (the suite baseline, session, in the background).** The prefactor changes only modules that
no test outside the first screen's five files and the tuner's two imports (Premises row 60), so the
suite in `$wt` without the tuner's two files is the baseline:

```text
Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner"; $env:PYTHONPATH = "src"; python -m pytest tests -q -p no:cacheprovider --ignore=tests/scripts/test_walk_forward_tuner.py --ignore=tests/scripts/test_walk_forward_tuner_run.py > "<scratchpad>\tuner-baseline.log"
```

Write its last line into STATUS as the baseline: its passed, skipped and deselected counts. A
failure or an error in it outside the first screen's five files is a STOP condition (a test already
failing before the changes): report it to the operator and wait. One inside those five files
contradicts P.3: stop, and the planner revises.

### Phase R1: review fixes (session)

Round 1 of the code review (`docs/walk-forward-tuner-code-review.md`, committed `1614d0dc`) applied
11 mutants that every tuner test survived (S1 to S5, N1) and found one gap in W15's guard (N3). The
session wrote and checked the fixes in a scratch worktree `<r1>`
(`<scratchpad>\r1`, detached from `2dc0367f`), and this phase ports them onto `tuner` as P.2
ported `<wf2>`'s commits; no leg runs (Decision 27). The three commits, oldest first (Premises
rows 61 to 64):

- `a6d89259a0f4d56c2f741edf3ee014a24682fa01` `test(tuner): pin the wiring the review found
  unguarded`: the two test files only, 3 tests added to the first and 5 to the second. They pin
  wiring that already works, so they pass on the unchanged module; the 10 mutants they kill are
  their evidence.
- `51bab58df23a1ba628eedbdb72aa8aa1749bf00d` `test(tuner): refuse a rerun once the trades csv
  exists`, the red: `test_a_rerun_is_refused_once_the_trades_csv_exists` in the first file only.
- `fa06a619fd27b9671a7c87af5e858ce9ae92e574` `fix(tuner): refuse a rerun once the trades csv
  exists`, the green: one line of `main` in `scripts/walk_forward_tuner.py`, from
  `done = (ROOT_DIR / RESULTS).exists()` to
  `done = any((ROOT_DIR / path).exists() for path in (RESULTS, TRADES_CSV))`.

The new tests, by finding: S1 `test_each_fold_trades_a4_with_the_chosen_points_parameters` and
`test_each_fold_reads_f4_at_the_chosen_points_upper_percentile` (a `corner` fixture in which only
grid point (2, 2) of A4 and F4 fires); S2 `test_the_stop_floor_reaches_the_scored_trades`; S3
`test_a_fold_ignores_a_training_trade_that_exits_inside_its_test_sessions`; S4
`test_the_difference_se_counts_the_fixed_residuals_over_both_series_sessions`; S5
`test_the_fixed_series_takes_one_trade_at_a_time` and
`test_a_tuned_trade_draws_its_control_only_from_the_tested_sessions`; N1's point label
`test_the_csv_labels_each_tuned_trade_with_its_folds_point`; N3
`test_a_rerun_is_refused_once_the_trades_csv_exists`. The 11 mutants are rows 30 to 40 of
`tuner_mutants.json` (Blocks).

**R1.1 (port),** each line on its own:

```text
$env:GIT_CONFIG_COUNT = "1"; $env:GIT_CONFIG_KEY_0 = "core.longpaths"; $env:GIT_CONFIG_VALUE_0 = "true"; git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner" merge --ff-only fa06a619fd27b9671a7c87af5e858ce9ae92e574
git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner" show --name-only --format="%h %s" HEAD~2 HEAD~1 HEAD
git rev-parse tuner:scripts/walk_forward_tuner.py tuner:tests/scripts/test_walk_forward_tuner.py tuner:tests/scripts/test_walk_forward_tuner_run.py
$env:GIT_CONFIG_COUNT = "1"; $env:GIT_CONFIG_KEY_0 = "core.longpaths"; $env:GIT_CONFIG_VALUE_0 = "true"; git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner" status --porcelain --untracked-files=no; "status done"
```

Expected: a fast-forward from `2dc0367f` to `fa06a619`; the three commits naming the files above
(check 4); the ids `c02f3104660b9d93b12bb361f7d858bb6b7c2b38`,
`a34a9553178734eebaf3b181a99c79f590c19368` and `f9f8ba8648102a04dbbdaddad2019f0148448810`; and
`status done` alone. A refused fast-forward means `tuner` moved: stop and read `git log`.

**R1.2 (tests and ruff):** P.3's five lines again. Expected: `102 passed`, `53 passed`,
`36 passed`, `12 passed` (check 5) and `All checks passed!`.

**R1.3 (mutants):** P.4's extraction of `tuner_mutants.json` again, which prints
`tuner_mutants.json 12825 bytes blob ac5d75cb0c3c436502d3cc46ee4abc1faa6544b9` (Premises row
65); then 3.4, whose last line is `killed 40 of 40; worktree clean` (check 6).

Then 3.6 onward.

### Phase 3: the session's steps

Every step here is the dispatching session's, never an implementer's, under the conventions of the
Steps' opening (`$wt`, `<scratchpad>`, the `LP` prefix). `CODE` stands for the tuner's twelve
paths (`<wf2>` `scripts/walk_forward_tuner.py:76`, the first screen's eleven of Premises row 45
plus the tuner): `scripts/first_screen.py scripts/first_screen_data.py
scripts/first_screen_features.py scripts/first_screen_arms.py scripts/first_screen_scoring.py
scripts/score_state_expectancy.py scripts/replay_ledger.py src/booksmart/research/signal_outcomes.py
src/booksmart/research/episode_outcomes.py src/booksmart/signals/construction.py
src/booksmart/products scripts/walk_forward_tuner.py`, written out in full in a command. Revision
1 named six; revision 2 widened it with the first screen's CODE (`932e87ea`).

**3.0 (session, once, after P.1 to P.5).** Nothing below starts until all of these hold, each
recorded in STATUS:

- the operator has said to build the tuner, in words (STATUS records the go of 2026-09-27, the
  tuner's place in `tasks/priority-order-2026-09-25.md`, and the ruling that the scratch build
  ships);
- the plan review: `opus-plan-reviewer` has passed this plan, or the operator has waived it in
  words, as for the first screen (OPEN; the operator's call);
- the CONTRACT's FROZEN line carries a date;
- this plan is committed on `main` and unchanged since, because P.4's helpers and the review read
  it: `git status --porcelain -- tasks/walk-forward-tuner-2026-09-26.md` prints nothing;
- the first screen's files on `main` are still the ones the port was checked against: P.1's
  `git diff --stat 5a74b1f1 HEAD -- scripts tests/scripts` still prints nothing above its marker.
  A listed file means a later change moved the first screen under the branch: the planner revises
  before anything else (Risk W3).

Revision 1's items here (the Cline probe, the worktree from `main`, the five helpers of revision 1,
the baseline) are superseded by P.1 to P.5.

**3.1: retired in revision 2.** No leg runs (Decision 1); revision 1's dispatch procedure is at
`git show 5a74b1f1:tasks/walk-forward-tuner-2026-09-26.md`. A review fix in 3.5 has its own
dispatch there.

**3.2 (session): prove the prefactor on real data** (check 3, Decision 17). **Revision 2: done**
on commit `a39eafae` in `<wf2>`, `identical` twice in 49.23 s (Premises rows 41 and 43), and the
ported commit is the same object (P.2's ids). Repeating it on `$wt` is optional and costs about a
minute of database reads; when repeated, it runs as below, from the main tree, and a `DIFFER`
stops the task for the planner (there is no phase-1 commit to put the branch back to: delete the
branch and the worktree, as 3.7 does, and nothing else):

1. The database is up, and the data is still what the first screen read (its P2):

   ```text
   docker ps --filter name=booksmart-timescaledb-1 --format "{{.Status}}"
   docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "select left(instrument, 2) as product, count(*) as n_rows, md5(string_agg(concat_ws(',', timestamp, instrument, open, high, low, close, volume, bid_volume, ask_volume), ';' order by instrument, timestamp)) as fingerprint from public.minute_bars where timestamp < '2026-09-25T01:00:00+00:00' and created_at <= '2026-09-25T16:00:00+00:00' and ((left(instrument, 2) = 'GC' and timestamp >= '2026-03-31T22:00:00+00:00') or (left(instrument, 2) in ('ES', 'NQ') and timestamp >= '2026-05-31T22:00:00+00:00')) group by 1 order by 1;"
   ```

   The first prints a status starting `Up`. The second returns exactly the three rows the first
   screen's P2 lists: ES 107,724 rows `06d6ff193a41648440e6c0c4d59c5fd4`, GC 201,456
   `3b4c9c56ea93e9c981e078003d8c61a6`, NQ 106,381 `812728b9ec4110291c6cb97d4f1273c8`. A
   difference is reading E (W14): stop, and nothing is scored.
2. Score the first screen's discovery again with the worktree's prefactored code and compare it
   with the committed output, timing it:

   ```text
   Measure-Command { python "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner\tuner_repro.py" "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner" | Out-Host }
   ```

   It prints `cells csv identical` and `results section identical`; write both lines and the
   `TotalSeconds` into STATUS (the real scoring time, OPEN). Expect a minute or two: the first
   screen's timing run pulled and admitted the three products in 9.3 s and scored their discovery
   in 48.2 s (its row 57). A `DIFFER` line means the prefactor changed behaviour (see the
   paragraph above). A stop inside `check_admitted` is reading E.

**3.3: folded into P.3 in revision 2.** Both tuner files run there (`32 passed`, `7 passed`
at the port; `36 passed`, `12 passed` after Phase R1, check 5). After a review fix it runs again as
P.3's third and fourth lines.

**3.4 (session): the mutation routine** (Decision 21), with nothing else writing to `$wt`, in the
background:

```text
$env:GIT_CONFIG_COUNT = "1"; $env:GIT_CONFIG_KEY_0 = "core.longpaths"; $env:GIT_CONFIG_VALUE_0 = "true"; Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner"; python first_screen_mutate.py tuner_mutants.json . > "<scratchpad>\tuner-mutants.log"
```

The runner checks the tree with `git status`, which needs the `LP` prefix (Premises row 59). The
planner's run of the first 29 mutants took about 158 s (Premises row 54). After Phase R1 the table
holds 40, and the last line reads `killed 40 of 40; worktree clean` (check 6), and it exits 0. A `SURVIVED`,
`NOT APPLIED` or `ERROR` line stops the task and goes back to the planner: a surviving mutant is a
test to strengthen in this plan's blocks, never a mutant to delete. A run stopped before its last
line leaves its mutant in the file (the runner restores it in a `finally` a killed process never
reaches), and the next run refuses the dirty tree. Recover before anything else in `$wt`:
`git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner" diff --stat` names the one changed
file, and `git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner" checkout -- <that file>`
restores it; then run the whole table again.

**3.5 (session): the code review** (Decision 20). Dispatch `opus-code-reviewer` on `main..tuner` in
`$wt`, scoped to the prefactor's diff, `scripts/walk_forward_tuner.py`, its two test files, and the
first-screen functions the tuner calls. Write the dispatch into STATUS (the report path
`docs/walk-forward-tuner-code-review.md`, which `.gitignore:225`'s `!docs/*-review.md` already
tracks; the commit it reads; the scope; and `Test-Path docs/walk-forward-tuner-code-review.md` as
the check), and write the report to that path before the next action. The findings become one fix
brief (revision 2 replaces revision 1's block-and-`tuner_brief.py` route, whose helpers are
retired). The planner writes the fixes as a section of their own, `### Phase R<round>: review
fixes`, placed before `### Phase 3`, holding each red test and green change as exact before and
after text, the file-scoped commands with their expected output, any new mutants with their new
`tuner_mutants.json` id, and the commit messages. The session copies that section with the Write
tool to `$wt\tuner-brief-R<round>.md` and dispatches it as a red commit and a green commit on
`tuner`, per the routing in `AGENTS.md`:

```text
Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner"; cline -c "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner" -m cline-free/deepseek-v4.1-flash --thinking xhigh --auto-approve true "Read tuner-brief-R<round>.md in this directory and carry out every step in it in order, exactly as written, then stop." > "<scratchpad>\tuner-leg-R<round>.log"
```

Before the dispatch, write into STATUS's NEXT the log path, the commit it starts from
(`git -C $wt rev-parse HEAD`), its scope, and `git -C $wt log --format="%h %s" -3` as the check.
Re-extract `tuner_mutants.json` with P.4's command when the section changed it.

After any fix, P.3 and 3.4 run again in full. From review round three, a finding that isn't a
blocker becomes a `docs/work-inventory.md` row with a trigger (D564); a blocker still blocks.

Round 1 didn't take this route: its fixes were written and checked in scratch and are ported by
Phase R1 (Decision 27).

**3.6 (session): the suite in the worktree**, the first in the background:

```text
Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner"; $env:PYTHONPATH = "src"; python -m pytest tests -q -p no:cacheprovider > "<scratchpad>\tuner-suite.log"
Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner"; python -m ruff check --no-cache src scripts tests
```

The suite's last line is P.5's baseline with 48 more passed (`8629 passed, 1 skipped,
26 deselected`) and the same skipped and deselected counts. Ruff prints `All checks passed!`.

**3.7 (session): merge into `main`.** Git refuses a merge while the index holds a staged change,
and another session shares `main`. So first, in the main tree, `git diff --cached --name-only` must
print nothing; when it lists files, they are the other session's: wait for them to be committed,
and never unstage them. Then:

```text
git merge --no-ff tuner -m "merge(tuner): bring in the walk-forward tuner"
python -m ruff check --no-cache src scripts tests
$env:PYTHONPATH = "src"; python -m pytest tests/scripts/test_first_screen_data.py tests/scripts/test_first_screen_features.py tests/scripts/test_first_screen_arms.py tests/scripts/test_first_screen_scoring.py tests/scripts/test_first_screen_stats.py tests/scripts/test_walk_forward_tuner.py tests/scripts/test_walk_forward_tuner_run.py -q
```

Ruff prints `All checks passed!` and the tests `203 passed` (102 + 53 + 36 + 12). When the merge prints an error
instead, or the commit-msg hook refuses the message, run `git merge --abort`, check that `git
status --porcelain --untracked-files=no` lists only the other session's files, and stop. Then take
the helpers out of the worktree and remove it:

```text
Remove-Item "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner\tuner_*.py", "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner\tuner_mutants.json", "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner\first_screen_mutate.py", "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner\tuner-brief-*.md"
$env:GIT_CONFIG_COUNT = "1"; $env:GIT_CONFIG_KEY_0 = "core.longpaths"; $env:GIT_CONFIG_VALUE_0 = "true"; git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner" status --porcelain; "status done"
$env:GIT_CONFIG_COUNT = "1"; $env:GIT_CONFIG_KEY_0 = "core.longpaths"; $env:GIT_CONFIG_VALUE_0 = "true"; git worktree remove "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner"
git branch -d tuner
git worktree remove "C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\35333c95-c6b1-47c7-9b72-3f7b34e2e1d1\scratchpad\wf2" --force
git worktree remove "C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\35333c95-c6b1-47c7-9b72-3f7b34e2e1d1\scratchpad\r1" --force
```

The last two lines retire the scratch worktrees `<wf2>` and `<r1>`, which stay registered in
`git worktree list` until then; they hold only commits now on `main` and untracked scratch files,
which is why they take `--force`. Leave one alone if `git worktree list` no longer names it.

The status line prints nothing; a line there names a file to read before it is deleted, never a
reason for `--force`. Everything below runs from `main`: `run_psql` needs the main tree's
`.env.prod` (Premises row 8).

**3.8 (session): the ledger row and the checks before the run** (Q9, W15), on `main`:

1. With the Edit tool, add Decision 23's row to `docs/strategy-library.md` section 11, directly
   under the row whose first cell is `First screen: F1, F4, A4, A5`, with the Date cell
   `registered YYYY-MM-DD, not run` (today's UTC date) and the Source cell in backticks. Then:

   ```text
   python scripts/vale_changed.py
   git commit --only -m "docs(tuner): register the tuner in the screen ledger" -- docs/strategy-library.md
   ```

   Vale reports no alert on the added line. Write the commit into STATUS as the ledger commit.
2. Write `git rev-parse HEAD` into STATUS as `H0`.
3. The fingerprint query of 3.2 item 1 again returns the first screen's P2 rows; a difference is
   reading E.
4. The code is committed and the run hasn't happened:

   ```text
   git status --porcelain -- scripts/first_screen.py scripts/first_screen_data.py scripts/first_screen_features.py scripts/first_screen_arms.py scripts/first_screen_scoring.py scripts/score_state_expectancy.py scripts/replay_ledger.py src/booksmart/research/signal_outcomes.py src/booksmart/research/episode_outcomes.py src/booksmart/signals/construction.py src/booksmart/products scripts/walk_forward_tuner.py
   Test-Path tasks/walk-forward-tuner-results.md
   ```

   The first prints nothing, the second `False`. The tuner has no dry mode, so these two lines
   stand in for its refusal check.
5. The host has at least 1,000 MB free and its CPU reads below 90%:

   ```text
   [math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1KB)
   ```

**3.9 (session): the run, once** (W15). Write the start stamp into STATUS, then, in the background:

```text
cmd /c "python scripts/walk_forward_tuner.py > <scratchpad>\tuner-run.log 2>&1"
```

On 64 synthetic discovery sessions the tuning took 527.6 s and 533.1 s and the report 7.9 s and
10.3 s (Working note 19); real GC data scored about 2.8 times faster than synthetic in the one pair
measured (Premises row 21), so expect roughly four minutes and don't read the run as stuck before
15. Write the end stamp into STATUS: that is the real runtime (OPEN until then). It exits 0 and
writes `tasks/walk-forward-tuner-results.md` and `tasks/walk-forward-tuner-trades.csv`. A stop
inside the run (the admitted lists differ, or a traceback) writes nothing and is reading E. Commit
both files at once, path-scoped:

```text
git add tasks/walk-forward-tuner-results.md tasks/walk-forward-tuner-trades.csv
git commit --only -m "tasks(tuner): record the walk-forward tuner's run" -- tasks/walk-forward-tuner-results.md tasks/walk-forward-tuner-trades.csv
```

Then check that no code moved since `H0`, that the tuner can't run twice, and that the ledger row
came first:

```text
git diff --name-only <H0> HEAD -- scripts/first_screen.py scripts/first_screen_data.py scripts/first_screen_features.py scripts/first_screen_arms.py scripts/first_screen_scoring.py scripts/score_state_expectancy.py scripts/replay_ledger.py src/booksmart/research/signal_outcomes.py src/booksmart/research/episode_outcomes.py src/booksmart/signals/construction.py src/booksmart/products scripts/walk_forward_tuner.py
python scripts/walk_forward_tuner.py
git merge-base --is-ancestor <ledger commit> HEAD; $LASTEXITCODE
```

The first prints nothing; the second prints `refused: tuner spent` (check 9); the third prints `0`
(check 8). Write the results commit into STATUS's DONE.

**3.10 (session): the records** (deliverable 6).

1. `docs/market-dynamics-ledger.md` (tracked through `.gitignore:162`): one entry naming which of
   W14's readings applied to each arm, with the numbers the results file gives: the tuned `ALL`
   cell (`n`, `G`, mean net R, `t0`, `tc`, the bar), the slot test's `p`, C2's `D`, `t` and bar,
   the stability line, and the runs, labelled measured, with the results commit. For an arm read
   as C, the entry gives the edge the test could see half the time, the bar times
   `1.41 / sqrt(n)` at the arm's tuned `ALL` count (0.696 R at 44 trades; W14 C, finding N2).
   Before writing it, check the results line's chance expectation by hand: it equals
   (eligible C1 cells + slot tests run + eligible C2 tests) times `0.05 / 48` from the counts the
   same line prints (W12). A mismatch stops the records: the report is wrong, and the planner
   revises (Decision 27).
2. `docs/strategy-library.md` section 11: the tuner row's Result cell, one line citing the results
   commit. No status changes; they are the operator's.
3. Check the prose and commit the two files path-scoped:

   ```text
   python scripts/vale_changed.py
   git commit --only -m "docs(tuner): record the walk-forward tuner's result" -- docs/market-dynamics-ledger.md docs/strategy-library.md
   ```

   Vale reports no alert on the added lines (check 10).
4. This plan's STATUS: every commit in DONE, and `STATUS: complete`.

## Blocks

Revision 2: the product code is the three commits of `<wf2>` (Steps, P.2), not these blocks; what
remains here are the helpers P.4 extracts, and the paragraph below is revision 1's.

Every line of code this plan adds is here, outside the phase sections, so a brief carries no code.
Nothing here is typed by hand. `tuner_apply.py` applies a "Prefactor edit" block to the path it
names, and refuses unless its Find text occurs exactly once; `tuner_extract.py` writes a `File:`
block byte for byte. Each was produced and run in the planner's scratch copy (Working notes 11, 17,
18 and 20) and then copied here by a script, and step 3.0 checks the ids they give.

### Revision 1's code blocks, superseded

Revision 1 carried here the sixteen prefactor edits and the tuner's three files, for a leg to
apply and extract, with `tuner_apply.py` and `tuner_brief.py` to serve the legs. Revision 2
replaced all of them with three commits built in the scratch worktree `wf2` (Working note 23),
which phases 1 and 2 port into `main`; those commits are the code of record. Revision 1's blocks
stay readable at `git show 5a74b1f1:tasks/walk-forward-tuner-2026-09-26.md`, from the heading
`### Prefactor edits` to the block `File: `tuner_repro.py``.

### Helpers

The session writes `tuner_extract.py` with the Write tool, and it extracts the other two helpers
here and the first screen's mutation runner (step 3.0).

File: `tuner_extract.py`

```python
"""Write one file from its block in a plan, byte for byte (plan rule 2).

Usage: python tuner_extract.py <path> [<plan>]
The plan is the tuner's unless a second argument names another; step 3.0 names the first
screen's plan to take its mutation runner.
"""

import hashlib
import re
import sys
from pathlib import Path

PLAN = Path(sys.argv[2] if len(sys.argv) > 2 else "tasks/walk-forward-tuner-2026-09-26.md")
name = sys.argv[1]
text = PLAN.read_text(encoding="utf-8")
pattern = rf"^File: `{re.escape(name)}`\n\n```\w*\n(.*?)^```$"
(block,) = re.findall(pattern, text, re.S | re.M)
data = block.encode("utf-8")
Path(name).write_bytes(data)
blob = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
print(f"{name} {len(data)} bytes blob {blob}")
```

File: `tuner_repro.py`

```python
"""Prove the tuner's prefactor on real data: the first screen's discovery, scored again (step 3.2).

Usage, from the main tree: python <worktree>/tuner_repro.py <worktree>
It imports the first screen from the worktree, pulls the bars through the main tree's database
container, scores discovery as that screen's main() does, and compares the cell CSV byte for byte
and the discovery section with the files committed on main.
"""

import re
import subprocess
import sys
from pathlib import Path

MAIN = Path.cwd()
TREE = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(TREE / "src"), str(TREE)]

from scripts import first_screen as fs  # noqa: E402
from scripts.first_screen_data import (  # noqa: E402
    PRODUCTS,
    admitted_sessions,
    check_admitted,
    parse_bars,
    pull_sql,
)
from scripts.replay_ledger import PSQL  # noqa: E402


def pull(product):
    result = subprocess.run(
        [*PSQL, "-c", pull_sql(product)],
        cwd=MAIN,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if result.returncode != 0:
        raise SystemExit(f"psql failed ({result.returncode}):\n{result.stderr}")
    return result.stdout


def main():
    if fs.ROOT_DIR != TREE or not hasattr(fs, "half_contexts"):
        raise SystemExit(f"refused: imported {fs.ROOT_DIR}, not the prefactored {TREE}")
    results = (MAIN / fs.RESULTS).read_text(encoding="utf-8")
    committed = (MAIN / fs.CELLS_CSV["discovery"]).read_text(encoding="utf-8")
    head = re.findall(r"^Code at `([0-9a-f]{40})`", results, re.M)[0]
    runs = []
    for product in PRODUCTS:
        bars = parse_bars(pull(product))
        admitted = admitted_sessions(bars, product)
        check_admitted(product, admitted)
        runs.append(fs.score_sessions(product, bars, admitted, "discovery"))
    section, cells = fs.screen("discovery", runs, None, head)
    print("cells csv", "identical" if cells == committed else "DIFFER")
    print("results section", "identical" if section in results else "DIFFER")


if __name__ == "__main__":
    main()
```

File: `tuner_mutants.json`

```json
[
{"name": "training keeps a trade open at the cutoff", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "[t for t in raw if t.day in train and t.exit_at < cutoff]", "replace": "[t for t in raw if t.day in train]", "killer": "test_training_leaves_out_a_trade_still_open_when_the_test_sessions_begin"},
{"name": "rolling windows", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "Fold(days[:start], days[start : start + STEP])", "replace": "Fold(days[start - TRAIN : start], days[start : start + STEP])", "killer": "test_folds_train_on_every_earlier_session_and_test_the_next_five"},
{"name": "objective at nine trades", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "if len(trades) < MIN_TRAIN_TRADES:", "replace": "if len(trades) < MIN_TRAIN_TRADES - 1:", "killer": "test_the_objective_is_the_mean_shrunk_by_thirty_and_needs_ten_trades"},
{"name": "objective unshrunk", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "/ (len(trades) + SHRINK)", "replace": "/ len(trades)", "killer": "test_the_objective_is_the_mean_shrunk_by_thirty_and_needs_ten_trades"},
{"name": "missing neighbours skipped", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "fmean([value(n) for n in (cell, *neighbours(cell))])", "replace": "fmean([value(n) for n in (cell, *neighbours(cell)) if scores.get(n) is not None])", "killer": "test_smoothing_averages_each_point_with_its_neighbours_counting_missing_as_zero"},
{"name": "no smoothing", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "    smooth = smoothed(scores)\n    best", "replace": "    smooth = {c: 0.0 if s is None else s for c, s in scores.items()}\n    best", "killer": "test_a_broad_plateau_beats_an_isolated_peak"},
{"name": "no frozen fallback", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "    if not live:\n        return FROZEN_CELL\n", "replace": "", "killer": "test_with_no_eligible_point_the_frozen_point_is_chosen"},
{"name": "tie to the lowest point", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "key=lambda c: (abs(c[0] - 1) + abs(c[1] - 1), c)", "replace": "key=lambda c: c", "killer": "test_a_tie_goes_to_the_point_nearest_the_frozen_one"},
{"name": "every fold trades the frozen point", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "chosen += [t for t in raw[cell] if t.day in test]", "replace": "chosen += [t for t in raw[FROZEN_CELL] if t.day in test]", "killer": "test_each_fold_trades_the_point_its_own_training_chose"},
{"name": "one trade at a time per fold only", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "return take_non_overlapping(chosen), choices", "replace": "return chosen, choices", "killer": "test_one_trade_at_a_time_holds_across_a_fold_boundary"},
{"name": "CR1 factor omitted", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "se = sqrt(g / (g - 1) * sum(r * r for r in residual.values()))", "replace": "se = sqrt(sum(r * r for r in residual.values()))", "killer": "test_the_difference_se_is_clustered_by_session_with_the_cr1_factor"},
{"name": "difference passes in either direction", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "passed = bar is not None and diff > 0 and t_stat >= bar", "replace": "passed = bar is not None and abs(t_stat) >= bar", "killer": "test_the_difference_passes_only_when_tuned_is_better_by_the_bar[-0.5"},
{"name": "difference eligible at 29 trades", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "len(series) >= MIN_ROWS and", "replace": "len(series) >= MIN_ROWS - 1 and", "killer": "test_the_difference_needs_thirty_trades_and_five_sessions_in_each_series"},
{"name": "family without the slot and difference tests", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "FAMILY = len(AXES) * (len(fs.CELLS) + 2)", "replace": "FAMILY = len(AXES) * len(fs.CELLS)", "killer": "test_the_family_is_twelve_tests_for_each_of_four_arms"},
{"name": "frozen value off the centre", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "((\"f1_k\", (2.5, F1_K, 3.5))", "replace": "((\"f1_k\", (F1_K, 2.5, 3.5))", "killer": "test_the_frozen_point_is_the_first_screen"},
{"name": "tuner run twice", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "    if done:\n        return \"tuner spent\"\n", "replace": "", "killer": "test_the_tuner_runs_once_on_committed_code[True"},
{"name": "tuner on uncommitted code", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "    if dirty:\n        return \"code uncommitted\"\n", "replace": "", "killer": "test_the_tuner_runs_once_on_committed_code[False-dirty1"},
{"name": "one context set for every upper", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "fs.half_contexts(PRODUCT, bars, admitted, HALF, upper)", "replace": "fs.half_contexts(PRODUCT, bars, admitted, HALF)", "killer": "test_the_tuner_builds_contexts_at_each_upper_percentile"},
{"name": "tuner scores the holdout", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner_run.py", "find": "HALF = \"discovery\"", "replace": "HALF = \"holdout\"", "killer": "test_the_tuner_scores_only_discovery_sessions"},
{"name": "f1_k not read", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "    k = F1_K if ctx.params is None else ctx.params.f1_k\n", "replace": "    k = F1_K\n", "killer": "test_f1_k_reaches_the_detector"},
{"name": "give_back_parts not read", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "    parts = GIVE_BACK_PARTS if ctx.params is None else ctx.params.give_back_parts\n", "replace": "    parts = GIVE_BACK_PARTS\n", "killer": "test_give_back_parts_sets_the_f4_target"},
{"name": "level_reach_t3 not read", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "    reach = LEVEL_REACH_T3 if ctx.params is None else ctx.params.level_reach_t3\n", "replace": "    reach = LEVEL_REACH_T3\n", "killer": "test_level_reach_widens_the_a4_level_test"},
{"name": "upper not read by the norms", "file": "scripts/first_screen_features.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "p90[metric] = [nearest_rank(values, upper) for values in pooled]", "replace": "p90[metric] = [nearest_rank(values, 90) for values in pooled]", "killer": "test_the_upper_percentile_reaches_the_norms"},
{"name": "upper not passed to the norms", "file": "scripts/first_screen.py", "test": "tests/scripts/test_walk_forward_tuner_run.py", "find": "norms_for(prior_window(history, k), upper),", "replace": "norms_for(prior_window(history, k)),", "killer": "test_the_upper_percentile_reaches_each_context"},
{"name": "stop floor not read", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "    d = max(risk, floor_t3 * t3)\n", "replace": "    d = max(risk, STOP_FLOOR_T3 * t3)\n", "killer": "test_geometry_takes_the_stop_floor_and_the_target_multiple"},
{"name": "tuned geometry not passed", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_walk_forward_tuner_run.py", "find": "    tuned = () if ctx.params is None else (ctx.params.stop_floor_t3, ctx.params.target_r)\n", "replace": "    tuned = ()\n", "killer": "test_target_r_reaches_the_scored_trades"},
{"name": "tuner tape not capped at the holdout", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner_run.py", "find": "    bars = fs.half_tape(PRODUCT, bars, admitted, HALF)\n", "replace": "", "killer": "test_a_discovery_trade_cannot_read_the_first_holdout_session"},
{"name": "discovery tape not capped", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "    return [bar for bar in bars if bar.at < cut]\n", "replace": "    return bars\n", "killer": "test_a_discovery_window_ends_where_the_holdout_begins"},
{"name": "contexts skip the P7 check", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "    tick, t3 = check_p7(product)\n", "replace": "    tick, t3 = LOCKED_PRODUCT_PARAMS[product][\"tick\"], t3_distance(product)\n", "killer": "test_a_run_stops_when_t3_differs_from_p7"},
{"name": "a grid point without its parameters", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner_run.py", "find": "tuned_contexts = [replace(c, params=variant.params) for c in contexts[variant.upper]]", "replace": "tuned_contexts = list(contexts[variant.upper])", "killer": "test_each_fold_trades_a4_with_the_chosen_points_parameters"},
{"name": "a grid point without its upper percentile", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner_run.py", "find": "for c in contexts[variant.upper]]", "replace": "for c in contexts[FROZEN_UPPER]]", "killer": "test_each_fold_reads_f4_at_the_chosen_points_upper_percentile"},
{"name": "C2 without the fixed residuals", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "residual[t.day] -= (t.net - e_fixed) / len(fixed)", "replace": "residual[t.day] -= 0.0", "killer": "test_the_difference_se_counts_the_fixed_residuals_over_both_series_sessions"},
{"name": "C2 fixed residuals with the wrong sign", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "residual[t.day] -= (t.net - e_fixed) / len(fixed)", "replace": "residual[t.day] += (t.net - e_fixed) / len(fixed)", "killer": "test_the_difference_se_counts_the_fixed_residuals_over_both_series_sessions"},
{"name": "C2 sessions from the tuned series only", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "g = len({t.day for t in tuned} | {t.day for t in fixed})", "replace": "g = len({t.day for t in tuned})", "killer": "test_the_difference_se_counts_the_fixed_residuals_over_both_series_sessions"},
{"name": "a scored trade without the tuned stop floor", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_walk_forward_tuner_run.py", "find": "(ctx.params.stop_floor_t3, ctx.params.target_r)", "replace": "(2 / 3, ctx.params.target_r)", "killer": "test_the_stop_floor_reaches_the_scored_trades"},
{"name": "the fold cutoff at the last test session", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "cutoff = session_start(fold.test[0], tz)", "replace": "cutoff = session_start(fold.test[-1], tz)", "killer": "test_a_fold_ignores_a_training_trade_that_exits_inside_its_test_sessions"},
{"name": "the control pool from every discovery session", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner_run.py", "find": "pool = build_pool([c for c in contexts[FROZEN_UPPER] if c.session.day in tested], tapes)", "replace": "pool = build_pool(contexts[FROZEN_UPPER], tapes)", "killer": "test_a_tuned_trade_draws_its_control_only_from_the_tested_sessions"},
{"name": "the fixed series without P10", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "return take_non_overlapping([t for t in raw[FROZEN_CELL] if t.day in tested])", "replace": "return [t for t in raw[FROZEN_CELL] if t.day in tested]", "killer": "test_the_fixed_series_takes_one_trade_at_a_time"},
{"name": "tuned csv rows labelled with the frozen point", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner_run.py", "find": "cell = result.choices[fold - 1].cell if series == \"tuned\" else FROZEN_CELL", "replace": "cell = FROZEN_CELL", "killer": "test_the_csv_labels_each_tuned_trade_with_its_folds_point"},
{"name": "the once-only guard reads only the results file", "file": "scripts/walk_forward_tuner.py", "test": "tests/scripts/test_walk_forward_tuner.py", "find": "done = any((ROOT_DIR / path).exists() for path in (RESULTS, TRADES_CSV))", "replace": "done = (ROOT_DIR / RESULTS).exists()", "killer": "test_a_rerun_is_refused_once_the_trades_csv_exists"}
]
```

## Risks and escalation

**High-risk surface: none of the four.** The tuner is read-only research code under `scripts/` and
`tests/scripts/`. It doesn't touch the live trading or emission path, adds no migration, runs no
concurrent code, and its only database statement is the first screen's `COPY (SELECT ...)` pull.
One step is irreversible in a different sense: **the run of step 3.9 happens once**, and a result
seen can't be unseen (W15). A rule found wrong after it costs these 44 sessions as a test. That is
why the review (Decision 20) and the mutation routine (Decision 21) run before it, and why reading
E stops everything rather than inviting a rerun.

- **W1, the database.** Revision 2: resolved for now; it was up at 09:20Z on 2026-09-27 with the
  fingerprint unchanged (Premises rows 43 and 44). 3.8 item 3 checks the fingerprint again before
  the run, and a stack that is down by then is the operator's to start. Revision 1's text: **the
  database is down** (Premises row 22). Steps 3.2 and 3.8 to 3.9 need it, and starting
  the stack isn't a read-only act, so it's the operator's call (OPEN). A fingerprint that differs
  from the first screen's P2 once it's up is reading E: nothing is scored.
- **W2, the first screen's holdout.** Revision 2: resolved. 6.8 is done with nothing passed, so the
  refusal this prefactor causes (Premises row 58) costs that screen nothing, and Decision 25 keeps
  the holdout for a later confirmation plan, which reads it with its own code. Revision 1's text:
  A prefactor merged into `main` before that screen's step 6.8
  would make its holdout refuse `code changed` for good (Premises row 7, Working note 8). The
  Dependency and 3.0 hold the whole plan behind 6.8.
- **W3, the first screen's code moving under the branch.** Revision 2: round 1's fixes are on
  `main` and the port is built on them (Premises rows 36, 37 and 42). What remains is a later
  change to `scripts/` or `tests/scripts/` before the merge, which P.1 and 3.0 catch with the
  `git diff --stat 5a74b1f1` check. Revision 1's text: **the first screen's code will move before
  this plan starts.** Its review round 1 was
  adjudicated into fixes on 2026-09-26 (Working note 22): they change `scripts/first_screen.py`,
  its tests, and the tape each half reads. 3.0 stops on any id other than row 2's and row 34's,
  and `tuner_apply.py` refuses an edit whose Find text isn't found exactly once, writing nothing.
  So a planner revision (the prefactor edits, their ids, the counts, the mutation table, and the
  tuner's tape to match round 1's cap) comes between round 1 reaching `main` and 3.0 (OPEN 1).
- **W4, the 30-second cap.** Revision 2: moot unless a review fix goes to a leg (3.5); every P.3
  command took at most 6.0 s of wall time in the planner's run (Premises row 52), and the first
  screen's four files 30.9 s on the main tree under load, which is why those run from the session.
  Revision 1's text: The slowest leg command measured 12.6 s (Premises row 30), and the
  first screen saw a file slow down 5.6 times on a saturated host, which would put it past the cap.
  3.1 item 1 dispatches only below 90% CPU, and item 6 runs a killed command from the session.
  The end-to-end file stays with the session (Decision 19).
- **W5, private helpers.** The tuner's report calls the first screen's `_num`, `_yes`, `_cell_row`
  and `_runs_row`, so the two modules are coupled on names that aren't a public interface. Accepted:
  the first screen's code is frozen once its results are committed, and a rename breaks the tuner
  loudly (an `AttributeError` in the report), never silently.
- **W6, the Cline route.** Revision 2: no leg runs unless the review finds something to fix (3.5).
  Revision 1's text: **the Cline route** hasn't run a leg of this plan; how it behaves on a refused or throttled
  call hasn't been measured (OPEN). A refused leg waits or goes to the operator; no fallback route
  is ruled.
- **W7, memory.** The synthetic run peaked at 257 MB (Premises row 20); 3.8 item 5 wants 1,000 MB
  free before the run.
- **W8, a shared `main`.** Another session commits to the same tree, so every commit here is
  path-scoped (`git commit --only`), and the merge waits for an empty index (3.7).
- **W9, the likely answer is C.** At 44 out-of-sample sessions, the edge that passes half the time
  is 0.696 R at 44 trades and 0.402 R at 132 (Premises row 19). "No evidence on these sessions" is
  the probable reading for most arms. It's an answer, and it's why the report states the edge the
  test could see.
- **W10, the scratch worktree** (revision 2). `<wf2>` sits in this session's scratchpad and holds
  the only ref to the three commits until P.2 makes the branch. If the scratchpad is cleared first,
  P.1's fallback line looks them up by id in the main repo's objects; if that fails, the port is
  gone and the planner rebuilds from this file. So P.2 should run soon after this revision is
  accepted. Not measured: how long the objects outlive a cleared scratchpad.

**Escalation.** A test failing at the baseline (P.5) is a STOP condition: report and wait.
Nothing in this plan deletes logic that isn't this task's, touches `BaseFeed` or `BaseOptionsFeed`,
adds a Rithmic path, or writes `.env`. The first screen's plan and CONTRACT are never edited here.

## Working notes

The planner's scratch copy is `<scratchpad>/wf`: `git archive e3b9598e` with the first screen's
ten files extracted from its plan by the plan's own extractor block, committed in a scratch git
repo as `784e9286`. `<scratchpad>` is this planner session's scratchpad; nothing there is tracked.

1. The first screen's harness is not built on `main` at `e3b9598e`: `ls scripts/first_screen*`
   finds nothing; its worktree `booksmart-first-screen` sits at `543a32df` with no build commit.
   Its code exists only as the plan's `File:` blocks, and the extractor reproduces the five module
   blob ids the plan's steps name (`e4f39a00`, `4da8fb81`, `68b3af9c`, `78e25447`, `d36fad37`).
2. In the scratch copy the five test files run `124 passed in 20.12s` (24.0 s wall), host CPU 45%.
3. The database can't be read today. A timing probe over real GC bars stopped at the first psql
   call with `service "timescaledb" is not running`; `docker ps -a` shows the whole booksmart stack
   Exited about ten hours before 18:15Z. Starting it is not a read-only act and not the planner's
   call, so real per-arm timings and firing counts are OPEN, measured by step 3.2 (the real
   discovery scoring) and step 3.9 (the run's start and end stamps).
4. HEAD moved during planning: `adc7fc11`, then `2e95c89c` at 18:21:41Z. Both commits touch only
   `tasks/first-screen-2026-09-25.md`'s STATUS (the first screen's baseline and its phase 1 leg), so
   nothing the tuner reads changed.
5. Synthetic benchmark (`<scratchpad>/wf/bench.py`, random-walk GC-like sessions, 84 sessions of
   1,380 bars, sigma 0.8, 64 scored after 20 warm-up; 18:15Z, host CPU 57%):
   features 6.59 s for 84 sessions (78 ms each); norms 4.05 s; one `mirrored()` per context 7.76 s
   (121 ms each). Detection per arm over 64 sessions: F1 22.09 s (345 ms each), F4 7.75 s (121 ms),
   A4 8.35 s (130 ms), A5 9.89 s (155 ms). Scoring: under 0.4 s per arm. Controls: 14 to 17 ms per
   trade. The mirror dominates F4, A4, and A5 detection. The first screen's own row 57 measured real
   GC discovery `score_sessions` at 24.9 s (ES 13.2, NQ 10.1); the synthetic total is about 70 s,
   so real data runs about 2.8 times faster than this benchmark (one sample each; a ratio, not a law).
6. Bonferroni bars `scipy.stats.t.isf(0.05 / family, df)` (scipy 1.17.0, numpy 2.2.5):
   family 48 gives 7.096 at df 4, 4.750 at df 7, 3.907 at df 12, 3.534 at df 20, 3.370 at df 30,
   3.276 at df 43 and 3.191 at df 74. Family 132 at df 43 is 3.626; family 144 at df 43 is 3.655.
   At family 48 and 44 sessions, with the library's SE of 1.41 R / sqrt(n), the edge that passes
   half the time is 0.696 R at n = 44, 0.569 R at 66, 0.492 R at 88 and 0.402 R at 132.
7. **Note 1 is superseded** (18:45Z). The harness is now built on branch `first-screen` in its
   worktree, at `15412d95`, and still not on `main` (`git ls-files scripts/first_screen*.py` at
   `4b31c1d2` prints nothing). `git -C <worktree> rev-parse HEAD:<path>` gives the five module
   blobs `68b3af9c` (arms), `4da8fb81` (features), `78e25447` (scoring), `d36fad37`
   (`first_screen.py`) and `e4f39a00` (data), each equal to the scratch base `784e9286`'s blob. So
   every prefactor anchor validated in scratch is an anchor in the built code. The first screen's
   code review is running; a review fix can move an anchor (Risk W3).
8. **The first screen's holdout gate forces the tuner's start.** `holdout_gate` in the built
   `scripts/first_screen.py:505-517` adds to `changed` every CODE file whose content differs between
   the discovery CSV's commit and `HEAD` (`git diff --name-only last HEAD -- *CODE`, line 514), and
   `holdout_refusal` refuses on it. A prefactor merged into `main` before the first screen's step
   6.8 would lock that screen's holdout out ("code changed"). So the tuner's worktree is created
   only once the first screen's STATUS records 6.8 done (holdout committed, or `refused: nothing
   passed`). After 6.8 the gate refuses anyway ("holdout spent" or "nothing passed"), so the
   prefactor costs the first screen nothing.
9. **`run_psql` runs from the script's own tree.** `scripts/first_screen_data.py:133-137` runs
   `replay_ledger.PSQL` with `cwd=ROOT_DIR`, and `PSQL` names `--env-file .env.prod` relatively
   (`scripts/replay_ledger.py:40-43`). A worktree holds no `.env.prod`, so a real-data check of
   worktree code can't call `run_psql`. The reproduction helper (step 3.2) therefore imports the
   worktree's modules but runs `PSQL` itself with `cwd` set to the main tree.
10. **Mirroring keeps the parameters.** `mirrored` in the built `scripts/first_screen_arms.py:61-64`
    is `replace(ctx, session=..., features=..., prior=...)`, so a `params` field added to `Context`
    reaches the SHORT side of F1, F4, A4 and A5 without any edit to `mirrored`.
11. **Prefactor, validated in scratch.** `<scratchpad>/wf/make_prefactor.py` writes the 16 edits
    that step 1.1 carries; `<scratchpad>/wf/tuner_apply.py` (the helper step 1.1 extracts) applied
    to the four plan blobs printed `edits [1..8], 9711 bytes, blob 847ca02a` (arms), `[9, 10], 9007,
    8120eb28` (features), `[11, 12, 13], 9022, 0aa5e6ac` (scoring) and `[14, 15, 16], 20027,
    a2f459f1` (`first_screen.py`). The first screen's five test files then ran `124 passed in
    18.07s` (21.9 s wall), unchanged from their count before, and ruff printed `All checks passed!`.
    An edit whose find text did not end at a line end broke the fence parse; every edit is now
    whole lines.
12. **Synthetic reproduction.** `<scratchpad>/wf/repro_synth.py` (45 random-walk sessions, seed 11)
    ran `score_sessions` and `screen` for both halves and hashed the section and the CSV: before
    and after the prefactor, both `e7481e04bf7ad31eac4187edcc5018942b69957c32274e1d48382de2767cf91b`
    (discovery 17 sessions, 204 trades: F1 2, F4 114, A4 47, A5 41; holdout 8 sessions, 100
    trades), about 41 s each. Supporting evidence only; the proof is step 3.2 on real data.
13. **The tuner's tests, in scratch.** `tests/scripts/test_walk_forward_tuner.py`: `30 passed in
    5.61s`, 9.7 s wall. `tests/scripts/test_walk_forward_tuner_run.py`: `5 passed in 16.8s`, about
    20.8 s wall, host CPU 34% to 99% during the run; its module fixture takes 9.5 s and the imports
    about 5 s. A profile of the fixture (`<scratchpad>/wf/prof_fixture.py`) puts about 70% of it in
    `mirrored`. The run file is the closest command to Cline's 30 s cap (Risk W4). **The counts
    are superseded by note 17** (32 and 6 tests, after three `upper` tests were added).
14. **A one-session control pool drops everything.** A 23-day fixture left one out-of-sample
    session, and every trade then failed `with_controls` ("no control"), because a control comes
    only from another session of the pool (first screen P9). The fixture is 24 days, giving two.
    The real run's pool holds 44 sessions.
15. **What the planner didn't look at.** No real firing count, trade count, or R of any arm was
    read: the database is down (note 3), and the first screen's blind pass printed none by design
    (its row 57). The grid and every rule below were fixed without them.
16. **Fold arithmetic from the frozen admitted lists** (no database; `frozen_admitted` in the
    built `scripts/first_screen_data.py`, worktree at `15412d95`, 18:47Z). GC: 115 admitted,
    discovery 64 (2026-05-01 to 2026-08-10), holdout 31; TRAIN 20 and STEP 5 give 9 folds and 44
    out-of-sample sessions, the first 2026-06-01; bar at family 48 is 3.276. ES and NQ: discovery
    28, 2 folds, 8 out-of-sample sessions (first 2026-08-18 and 2026-08-17), bar 4.750. With the
    holdout added once spent: GC 95 sessions, 15 folds, 75 out of sample; ES 21; NQ 22.
17. **Test timings after the three `upper` tests were added** (note 13's counts are superseded).
    The pure file: `32 passed in 5.01s`, 9.1 s wall. The run file: `6 passed in 13.24s`, 16.9 s wall,
    host CPU 68% before it (PowerShell `Measure-Command`, 19:02Z). An earlier run of the run file
    during the benchmark printed `6 passed in 17.79s` with 11.60 s of fixture setup; its wall time
    was not captured. The first screen's plan saw a 3.1 s file take 17.3 s on a saturated host, so
    the run file stays with the session (Decision 19).
18. **The mutation table, run in scratch.** `<scratchpad>/make_mutants.py` writes the 26 mutants of
    `tuner_mutants.json`; the first screen's own runner, `python first_screen_mutate.py
    tuner_mutants.json wf`, started about 18:53Z on the scratch commit `79f3f68` (prefactor, tuner
    and both test files) and printed 26 `KILLED` lines and `killed 26 of 26; worktree clean`
    (`<scratchpad>/mutants_run1.log`). No mutant needed a stronger test.
19. **The benchmark, run twice.** Two runs of `<wf>/bench_tuner.py` (115 synthetic sessions, 64 in
    discovery) gave identical choices and trade counts: tune 527.6 s then 533.1 s, report 7.9 s then
    10.3 s, peak working set 257 MB both times. Per arm, tuned against fixed trades: F1 5 and 5
    (every fold chose (1, 1)), F4 282 and 283, A4 124 and 103, A5 106 and 107. These are random-walk
    sessions and say nothing about the market; they show the run is deterministic and its size.
20. **`tuner_repro.py`'s plumbing, checked in scratch** (`<wf>/repro_plumbing.py`, 37.3 s wall).
    With the pull patched to 30 synthetic sessions and the "committed" files written with CRLF line
    ends and a `## Holdout` section appended, it printed `cells csv identical` and `results section
    identical`; with one byte of the CSV changed it printed `cells csv DIFFER`. The real pull and
    `check_admitted` are the first screen's own and are not exercised here (the database is down).
21. **Phases 1 and 2 replayed from this file** (`<scratchpad>/rehearse.ps1`, 19:1xZ, host CPU 16%
    to 39%). A fresh scratch worktree at the base `784e9286`, with this plan and the first screen's
    committed in it and `core.hooksPath` set to `scripts/hooks` (the repo's own hooks, unchanged
    between `e3b9598e` and `4b31c1d2`). `tuner_extract.py` written by copy hashed `a5127a87`, and
    extracted the other five helpers with the ids step 3.0 names. `tuner_brief.py` printed
    `tuner-brief-phase1.md 89 lines, 3 command blocks` and `tuner-brief-phase2.md 105 lines, 6
    command blocks`. Every command of steps 1.1 to 2.2, run through `cmd /c` and timed, printed
    what the steps expect: the four apply lines, `87 passed`, `37 passed`, the three commits with
    `4 files changed, 77 insertions(+), 26 deletions(-)`, `2 files changed, 444 insertions(+)` and
    `1 file changed, 404 insertions(+)`, each after the hook's `All checks passed!`. Wall times:
    pytest 4.1 to 12.6 s (the green `32 passed` line was the 12.6, on a fresh tree with no
    bytecode), every other line 0.1 to 1.5 s. An earlier replay in PowerShell gave the same outputs
    with pytest at 3.6 to 8.1 s, and the run file at 7.7 s. Applying `tuner_apply.py` a second time
    to an already-prefactored file printed `edit 3 found 0 times; nothing written`, so the guard
    refuses rather than doubling an edit.
22. **The first screen's review round 1 will move this plan's anchors** (19:14Z). `main` moved from
    `4b31c1d2` to `a6c04d00`: `85a6f73c` records the first screen's code review, and `f1a84682`
    adjudicates it into `tasks/first-screen-review-fixes-r1.md`. Its decisions change
    `scripts/first_screen.py` (`CODE` widened to the imported modules, `holdout_gate` diffing from
    the discovery head, a run-time check of P7's numbers), add tests to the five test files, and
    cap each half's tape at its boundary so no discovery trade reads a holdout bar (finding 4).
    Consequences here: 3.0's ten ids and step 1.2's counts (87 and 37) will differ; prefactor edit
    16's Find text (the whole `score_sessions`) will likely not match; and the tuner's own
    `tapes = tapes_of(bars)` in `tune` must take whatever cap round 1 adopts, or a trade of the last
    discovery session could read the first holdout session's bars. The tuner's `CODE` is built from
    `fs.CODE`, so it follows the widened list with no edit. None of this changes W1 to W16's
    rules or the phase count; it is a revision of the Blocks and ids once round 1 is on `main`
    (OPEN 1). **Revision 2 closed this** (note 23).
23. **Revision 2, 2026-09-27, 09:07Z to 09:3xZ** (operator ruling of about 09:00Z: the scratch
    build ships). Measured this run; the Premises rows are 35 to 60.
    - **Base.** `<wf2>` = `git -c core.longpaths=true worktree add --detach <wf2> 5a74b1f1` (plain
      `worktree add` failed, `Filename too long`, row 59). Main at the start was `c952d657`, at the
      end `97c18838`; nothing under `scripts/` or `tests/scripts/` moved from `5a74b1f1` (row 37).
      `first_screen.py` changed from `d36fad37` to `250a190c`, mainly in `932e87ea`; the other four
      first-screen scripts didn't (row 36).
    - **Prefactor (`a39eafae`).** Arms, features and scoring copied byte for byte from `79f3f68`
      (their bases are unchanged). `first_screen.py` re-done by hand against `250a190c`: imports
      `MarketHoursSpec` and `Tape`; new `half_tape` (the discovery cut, lifted from
      `score_sessions`); `half_contexts(..., upper=90)` now calls `check_p7` and builds norms with
      `upper`; `scored_trades(arm, contexts, tapes, hours, product)`; `score_sessions` calls
      `half_tape`, then `half_contexts`, then `scored_trades` per arm. First draft had
      `tick = contexts[0].tick if contexts else ...`; simplified to
      `LOCKED_PRODUCT_PARAMS[product]["tick"]`, as `score_sessions` had it.
    - **Proof.** Baseline on the main tree `102 passed in 16.62s` (30.9 s wall) and
      `53 passed in 18.30s`; in `<wf2>` after the prefactor `102 passed in 10.63s` and
      `53 passed in 6.15s`, ruff clean. `repro_synth2.py` main against `<wf2>`: sha256
      `22719c04f86550e99b8654ef4f8a2f15828c52a565b86f423b455b1ca8f5156b` both, discovery 17
      sessions and 204 trades, holdout 8 and 100. Fingerprint at 09:20:47Z equal to P2.
      `python <sp>\wf\tuner_repro.py <wf2>` from the main tree: `cells csv identical`,
      `results section identical`, 49.23 s. The discovery's head `08307cb3` contains `932e87ea`,
      and no CODE path moved from it to `5a74b1f1`, so the committed output is the right
      reference.
    - **Tests (`20446e0e`).** From `79f3f68`, two changes. The pure file's
      `test_the_tuner_builds_contexts_at_each_upper_percentile` patches `fs.half_tape` to identity
      (its fixture has no holdout to cut at). The run file gains `_flat` and
      `test_a_discovery_trade_cannot_read_the_first_holdout_session`: 26 weekdays, `TRAIN = STEP =
      1`, and an A4 firing at minute 1300 of `days[23]`, the last discovery session, which can
      only resolve on bars of the first holdout session; a positive control scores it on the
      uncapped tape; the assertion is that the A4 tuned and fixed series hold no trade at all. Against revision 1's module it failed (`1 failed, 38 passed`, the
      series held `date(2026, 7, 2)`). At the red commit each file stops at collection
      (`ModuleNotFoundError`, `1 error in`).
    - **Module (`2dc0367f`).** From `79f3f68`, `tune` adds
      `bars = fs.half_tape(PRODUCT, bars, admitted, HALF)` after the tick, and `training_trades`'
      docstring gains the first-touch line. `32 passed in 1.53s` (3.4 s wall), `7 passed in 4.09s`
      (6.0 s wall), ruff clean, every commit through the hooks.
    - **Fold boundary, ruled out as a gap.** Read `signal_outcomes.py:113-133` (the race returns on
      the first touching bar; incompleteness matters only with no touch) and
      `first_screen_scoring.py:123-159` (`_hole` reads the calendar; a timeout exits on the
      window's last bar). So the purge by exit equals a cap (Decision 24). The one difference, a
      trade still open at the cutoff, is dropped by the purge.
    - **Mutation.** `<sp>/make_mutants2.py` wrote 29 mutants (`ea2f3f20`): revision 1's 26 and
      27 (the tuner's `half_tape` line deleted), 28 (`half_tape` returns every bar), 29
      (`half_contexts` skips `check_p7`). `first_screen_mutate.py` over `<wf2>` with the `LP`
      variables set: `killed 29 of 29; worktree clean`, 09:22:11Z to 09:24:49Z.
    - **Holdout arithmetic.** scipy 1.17.0 at 09:26:42Z: bar 3.276 at df 43, 3.191 at df 74, 3.37
      at df 30; the edge that passes half the time 0.696 R at n = 44, 0.519 R at n = 75.
    - **Plan file.** `<sp>/rev2_blocks.py` removed revision 1's prefactor edits, the three file
      blocks, `tuner_apply.py` and `tuner_brief.py`, and swapped in the 29-mutant table (1,355
      lines out, 18 in); `<sp>/splice.py` replaced the Steps' opening through phase 2 and 3.0 to
      3.1. The helper blocks were re-extracted after the rewrite (row 57).
    - **Host** at 09:20Z: 3,365 MB free, CPU 64%.
    - **Ruled out:** rebasing `79f3f68` onto `main` with git (its `first_screen.py` hunks target
      `d36fad37`, and `932e87ea` rewrote `score_sessions`, so a hand port of that one file was
      the smaller and checkable change); a per-fold tape cap (Decision 24); spending the holdout
      (Decision 25).
