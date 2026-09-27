# Walk-forward tuner for the first screen's arms (plan)

```
STATUS: complete (revision 1, written against the first screen at 15412d95; a revision 2 is
  required before step 3.0 can pass, OPEN 1). No code may start: plan hold of 2026-09-22
LAST UPDATED: 2026-09-26T19:14:10Z, every section on disk: CONTRACT (unfrozen), Premises 1 to 34,
  Decisions 1 to 23, Steps (Rules, phases 1 to 3), Blocks, Risks, Working notes 1 to 22
TOOLS: Bash answered `git rev-parse HEAD` = e3b9598ea68d8ae5c7edc55dacc1c1686019ba7c at 18:04:22Z;
  PowerShell answered 2e95c89cf776dd6cb82aded6ef7ea8c1aab9d2b9 at 18:21:41Z,
  4b31c1d2bca71a6add86e395fee8ceb4d67336d5 at 18:44:32Z, 18:48:13Z and 18:59:48Z, and
  a6c04d00df6015caae5e15ea4a106343667da5cd at 19:14:10Z
DONE: none (the planner commits nothing; the caller commits this plan path-scoped)
HELD: 2026-09-26T19:16Z the operator asked whether this is the best next step or only built because
  they asked. My recommendation: shelve the build until the first screen's discovery result names
  an arm worth tuning, or more history exists. ANSWERED 2026-09-27 at about 05:20Z: the tuner joins
  `tasks/priority-order-2026-09-25.md` as row 15 and is built in list order, which is the go in
  words 3.0 asks for (register, same date). The first screen's discovery (`9bc7fa1e`) named no arm,
  and the operator is told so
RULED 2026-09-27 about 09:00Z (register, "the tuner's scratch build ships instead of being
  rebuilt"): revision 2 brings scratch commit 79f3f68 up to main and that build ships; no leg
  rebuilds it. The first screen is closed (6.8 at 05:18Z, holdout unspent) and its scripts haven't
  changed since its merge bff7dee8
NEXT: revision 2 dispatched 2026-09-27 about 09:20Z to opus-planner (high, background).
  - Report: this file (revision 2 rewrites STATUS and adds a working note), plus the scratch
    worktree `<scratchpad 35333c95>/wf2`, detached, holding three commits (prefactor, red, green).
  - Reads main at 8ec2649a (its line citations resolve with `git show 8ec2649a:<path>`).
  - Scope: OPEN 1 only (ids, counts, prefactor edits, the tape cap, the holdout question), the
    rebuild in wf2, and Steps rewritten as a port. No merge, no branch, no real-data run.
  - Check: `git worktree list` shows wf2, and `git -C <wf2> log --oneline 8ec2649a..HEAD` shows
    the three commits.
  Then this session ports (branch `tuner` at wf2's last commit, worktree `booksmart-tuner`), runs
  the checks, and brings step 3.0 to the operator
DECIDED: the Brief's four decisions; three phases (prefactor leg, tuner leg, session steps); GC
  discovery only, anchored folds 20 + 5 = 9 folds, 44 out-of-sample sessions; a 3 x 3 grid per arm
  centred on the frozen values; J = sum / (n + 30), n >= 10, neighbour smoothing; C1 and C2 in one
  family of 48, bar t.isf(0.05 / 48, G - 1) = 3.276 at 44 sessions; start after the first screen's
  step 6.8 (Decision 16); review need check: needed (Decision 20)
OPEN: 1. Revision 2 against the first screen's review round 1 (Working note 22, Risk W3): new ids,
  counts, prefactor edits and the tuner's tape cap; the planner's, once round 1 is on main.
  2. The operator: the go in words for the build, and whether this plan gets `opus-plan-reviewer`
  or a waiver (step 3.0). 3. The operator: the database stack is down (Premises row 22); steps 3.2
  and 3.8 to 3.9 need it up. 4. Measured only at run time: the real scoring time (3.2) and the
  tuner's real runtime (3.9); the synthetic run tuned in 527.6 s and 533.1 s. 5. The Cline route
  hasn't run a leg of this plan; refusal and throttling behaviour unmeasured (Risk W6)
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

**FROZEN:** YYYY-MM-DD

### Deliverables

1. **The prefactor** (phase 1): the 16 edits of "Prefactor edit 1" to "Prefactor edit 16" in the
   Blocks section, applied to `scripts/first_screen_arms.py`, `scripts/first_screen_features.py`,
   `scripts/first_screen_scoring.py` and `scripts/first_screen.py` in one commit that touches no
   other file. It adds `ArmParams` and the optional `Context.params`, `GIVE_BACK_PARTS`,
   `norms_for(window, upper=90)`, `geometry(..., floor_t3=STOP_FLOOR_T3, target_r=TARGET_R)`,
   `half_contexts` and `scored_trades`. Every default is the first screen's frozen value, so the
   first screen's behaviour doesn't change.
2. **`scripts/walk_forward_tuner.py`** (phase 2), the tuner, from its block.
3. **`tests/scripts/test_walk_forward_tuner.py`** (32 tests) and
   **`tests/scripts/test_walk_forward_tuner_run.py`** (6 tests), committed before the module.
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
  2026-08-10. It never scores a holdout session, and never ES or NQ.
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
  - *C*: an arm passes nothing. No evidence on 44 sessions; the report gives the edge the test could
    see half the time (0.696 R at 44 trades, note 6).
  - *D*: only a bucket, a weekday, or a slot passes. A timing candidate that needs its own holdout
    (ruling 2026-09-24), never a verdict on the arm.
  - *E*: the fingerprint differs, `check_admitted` stops, or the run fails. Nothing is written or
    read, and the plan is revised before any rerun.
  Every status in `docs/strategy-library.md` is the operator's.
- **W15, once.** The run refuses when the results file exists (`refused: tuner spent`) or when any
  file of the first screen's CODE or the tuner is uncommitted (`refused: code uncommitted`). It runs
  once, from `main`, at a head recorded before it. A result seen isn't rerun.
- **W16, output rows.** The trades CSV holds every out-of-sample trade of both series: arm, series,
  fold, trading day, entry time, minute, side, grid point, exit kind, net R, and control R. Rows stay
  per session with their dates, so a later split (by regime, for instance) needs no rerun; this plan
  builds no regime conditioning.

### Checks that decide done

1. `git show --name-only --format= <prefactor commit>` lists exactly the four scripts of
   deliverable 1, and no path under `tests/`.
2. After the prefactor, the first screen's five test files print `124 passed`.
3. Step 3.2's reproduction prints `cells csv identical` and `results section identical`.
4. The red commit holds the two test files and nothing else; the green commit holds the module and
   nothing else; the red commit is the green commit's parent.
5. `tests/scripts/test_walk_forward_tuner.py` prints `32 passed` and
   `tests/scripts/test_walk_forward_tuner_run.py` prints `6 passed`.
6. The mutation run's last line is `killed 26 of 26; worktree clean`.
7. On `main` after the merge, the suite ends with the baseline's passed count plus 38, and the same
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
| 1 | The first screen's harness is not on `main` at `4b31c1d2` | measured | `git ls-files scripts/first_screen*.py tests/scripts/test_first_screen*.py tasks/first-screen-cells-discovery.csv tasks/first-screen-results.md` printed nothing | 2026-09-26 |
| 2 | The harness is built on branch `first-screen` at `15412d95`, with module blobs `68b3af9c` (arms), `4da8fb81` (features), `78e25447` (scoring), `d36fad37` (`first_screen.py`), `e4f39a00` (data) | measured | `git -C <wt1> rev-parse HEAD` and `git -C <wt1> rev-parse HEAD:<path>` for each | 2026-09-26 |
| 3 | Those five blobs equal the scratch base's, so every anchor validated in `<wf>` is an anchor in the built code | measured | `git -C <wf> rev-parse 784e9286:<path>` printed the same five ids | 2026-09-26 |
| 4 | The 16 prefactor edits, applied by `tuner_apply.py` to those blobs, give `847ca02a` (arms, 9,711 bytes), `8120eb28` (features, 9,007), `0aa5e6ac` (scoring, 9,022) and `a2f459f1` (`first_screen.py`, 20,027) | measured | `python tuner_apply.py <path>` in `<wf>`, per file (Working note 11) | 2026-09-26 |
| 5 | After the prefactor the first screen's five test files still pass, with their count unchanged | measured | `python -m pytest -o "pythonpath=src ." <the five files> -q -p no:cacheprovider` in `<wf>`: `124 passed in 18.07s` | 2026-09-26 |
| 6 | The prefactor leaves `score_sessions` and `screen` output unchanged on 45 synthetic sessions, both halves | measured | `<wf>/repro_synth.py` before and after: sha256 `e7481e04...cf91b` both times (Working note 12) | 2026-09-26 |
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
| 22 | The database is down: `booksmart-timescaledb-1 Exited (0) 10 hours ago` | measured | `docker ps -a --format "{{.Names}} {{.Status}}"` at 18:47Z | 2026-09-26 |
| 23 | The first screen's plan blocks give `first_screen_extract.py` blob `447dffa4` and `first_screen_mutate.py` blob `abac564e` | measured | its own extraction regex run over `tasks/first-screen-2026-09-25.md` at `4b31c1d2` | 2026-09-26 |
| 24 | The first screen's CODE tuple is its five scripts | mechanism | `<wt1>` `scripts/first_screen.py:83-85` | 2026-09-26 |
| 25 | Library section 11's table has the columns Screen, Date, Track, Tests counted, Result, Source, and its first-screen row is at line 425 | mechanism | `docs/strategy-library.md:419-425` | 2026-09-26 |
| 26 | The planner saw no real firing count, trade count, or R of any arm before fixing W1 to W16 | observed | the database was down all run (row 22), and the first screen's blind pass printed none by design (its row 57) | 2026-09-26 |
| 27 | Host free memory was 4,009 MB with the benchmark running | measured | `(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory` at 18:45Z | 2026-09-26 |
| 28 | The blocks of this file extract to the ids the steps name: `tuner_extract.py` `a5127a87`, the four other helpers, `first_screen_mutate.py` `abac564e` from the first screen's plan, the two test files, and the module | measured | `<scratchpad>/rehearse.ps1` over a copy of this file (Working note 21) | 2026-09-26 |
| 29 | The three commits of phases 1 and 2 pass the repo's pre-commit and commit-msg hooks with the messages given, with the changed-files lines the steps name | measured | the same replay, `core.hooksPath` = `scripts/hooks` (Working note 21) | 2026-09-26 |
| 30 | Every leg command of phases 1 and 2 took at most 12.6 s of wall time | measured | two timed replays, host CPU 16% to 68% (Working notes 17 and 21) | 2026-09-26 |
| 31 | Each of the 26 mutants is killed by the test it names | measured | `first_screen_mutate.py tuner_mutants.json wf`: `killed 26 of 26; worktree clean` (Working note 18) | 2026-09-26 |
| 32 | `tuner_repro.py` prints `identical` twice for an unchanged output, CRLF line ends and an appended holdout section included, and `DIFFER` for a one-byte change in the CSV | measured | `<wf>/repro_plumbing.py` (Working note 20) | 2026-09-26 |
| 33 | The main repo's `core.hooksPath` is `scripts/hooks`; the two output files under `tasks/` are not ignored; `docs/walk-forward-tuner-code-review.md` is un-ignored by `.gitignore:225` | measured | `git config --get core.hooksPath`; `git check-ignore -v --no-index <paths>` | 2026-09-26 |
| 34 | The first screen's five test files at `15412d95` equal the scratch base's, blob for blob | measured | `git -C <wt1> rev-parse HEAD:<path>` against `git -C <wf> rev-parse 784e9286:<path>` | 2026-09-26 |
## Decisions

Each is mine (D298 for the go on the plan; the Brief's four are fixed inputs).

1. **Three phases.** Phase 1 is the prefactor, one leg and one commit. Phase 2 is the tuner, one leg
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
   admitted list extended past 2026-09-24 (a later plan).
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
16. **The worktree is `booksmart-tuner` on branch `tuner`, created from `main` only after the first
    screen's STATUS records step 6.8** (its holdout committed, or `refused: nothing passed`), because
    a changed script before then locks that screen's holdout (row 7). *Rejected*: building earlier
    and holding the merge, which saves minutes (6.7 and 6.8 run back to back) and adds a condition a
    cold reader can miss.
17. **The prefactor is proven on real data from the main tree.** `tuner_repro.py` imports the
    worktree's first screen, pulls through the main tree's container (row 8), scores discovery as
    that screen's `main` does, and compares the cell CSV byte for byte and the results section as a
    substring of the committed file, with the head read from it (row 14). *Rejected*: copying
    `.env.prod` into the worktree (forbidden), and the synthetic hash alone (row 6), which is
    supporting evidence, not the proof the Brief asks for.
18. **Helpers.** `tuner_extract.py` (the first screen's extractor with this plan's path, and an
    optional second argument naming another plan), `tuner_apply.py`, `tuner_brief.py`,
    `tuner_repro.py` and `tuner_mutants.json` sit untracked in the worktree's root; the mutation
    runner is the first screen's `first_screen_mutate.py`, extracted from that plan's block by
    `tuner_extract.py` with the plan named (rows 23 and 28), not copied or rewritten. Every code block of this plan sits in
    the Blocks section, outside the phase sections, so a brief holds no code without a stripping
    step.
19. **The leg runs the pure test file and ruff; the session runs the end-to-end file.** The
    end-to-end file ran in 17.79 s inside pytest with other jobs running (Working note 17), too
    close to Cline's 30 s cap on a loaded host. *Rejected*: a lighter fixture, because about 70% of
    its time is `mirrored` (Working note 13), harness code this plan doesn't change.
20. **Review need check: needed.** `opus-code-reviewer` reads the branch before the merge. The run
    is a one-shot measurement, expensive to undo (a result seen can't be unseen), and C2's error
    model carries correctness tests show only in part. Scope: the prefactor's diff, the tuner module,
    its two test files, and the first-screen functions it calls.
21. **The mutation routine runs (26 mutants),** though the tuner isn't on the signal, sizing or
    persistence paths: the purge, the halves, the once-only guard and the pass rules decide whether
    the one number means anything. The table was run in scratch before this plan was written
    (Working note 18).
22. **Records.** No `Dnnn` row: nothing in the running system changes. The screen-ledger row goes in
    before the run (Q9, step 3.8). After the run, one `docs/market-dynamics-ledger.md` entry and the
    row's Result cell; any library status is the operator's.
23. **The ledger row (Q9)**, added under the first-screen row:
    `| Walk-forward tuner: F1, F4, A4, A5 on GC | <commit date> | edge | 48: C1 44 (40 cells, 4 slot tests), C2 4; out-of-sample only, the 36 grid points tried inside the windows uncounted by design | | tasks/walk-forward-tuner-2026-09-26.md |`
    with the Source in backticks as the other rows have it.

## Steps

**Dependency.** Nothing below starts before two things hold: the first screen's harness is merged
into `main` (its step 6.5), and its STATUS records its step 6.8 done, the holdout committed or
`refused: nothing passed` (Decision 16, Premises row 7). Phases 1 and 2 are for the implementer,
one Cline leg each. Phase 3 is the session's, and it dispatches the legs (step 3.1), so the session
reads phase 3 first. The order is 3.0, 3.1 for phase 1, 3.2, 3.1 for phase 2, then 3.3 to 3.10.

### Rules for every implementer phase

1. Work only in the worktree the session names, on branch `tuner`.
2. Never type or edit code. Phase 1's changes come out of `python tuner_apply.py <path>`, which
   applies that file's edits from the plan and prints one line,
   `<path> edits [<numbers>], <bytes> bytes, blob <id>`. Phase 2's files come out of
   `python tuner_extract.py <path>`, which copies the file out of the plan byte for byte and prints
   one line, `<path> <bytes> bytes blob <id>`. When a line differs from the one the step expects,
   stop and report it. A line such as `edit 4 found 0 times; nothing written` means the code has
   moved since this plan was checked: stop and report it. Do not change a test to make it pass, and
   do not edit code to fix a failure. When any command prints something other than what the step
   expects, stop and report the whole output.
3. Each line of a command block is one command. Run each on its own, from the worktree root, in
   whichever shell you have. Read the printed output, never the exit code. `-o "pythonpath=src ."`
   makes pytest import `booksmart` from this worktree's `src`; without it Python imports the copy in
   the sibling repo, so never drop it and never replace it with an environment variable. Every
   command must finish inside 30 seconds, because Cline kills a command at 30,000 ms. In a
   rehearsal of these steps each pytest line took 3.6 to 12.6 seconds of wall time and every other
   line under 2 seconds (Working note 21). If a command is killed at the cap, stop and report it;
   do not retry it and do not split it. Never run the whole suite, never run ruff over a whole
   directory, and never run anything that reaches the database or Docker.
   `tests/scripts/test_walk_forward_tuner_run.py` runs only where step 2.1 names it; the session
   runs it after that (Decision 19).
4. Stage only the files the step names, with `git add`, then commit with `git commit -m` and the
   message given, exactly, with no attribution line. `git add` may print `warning: in the working
   copy of '<file>', LF will be replaced by CRLF the next time Git touches it`; that is expected
   on this host. The hooks check the staged files (ruff, the frozen contract, the comment budget and
   test hygiene) and then the message. A commit that went through prints `All checks passed!` (the
   hook's ruff; PowerShell may show it wrapped as an error record, which is not a failure), then a
   line `[tuner <short id>] <the message>`, then the changed-files line the step names. If a hook
   refuses, stop and report its output. Never use `--no-verify`, never amend, and never stage any
   other file.
5. Baselines, measured 2026-09-26 in the rehearsal: the first screen's four test files of step 1.2's
   first command run 87 tests and `tests/scripts/test_first_screen_stats.py` runs 37. The tuner's
   two test files exist nowhere yet, so step 2.1's expected output is `1 error in`, never a count of
   failures: the test files can't import a module that doesn't exist yet.
6. Leave the untracked helper files in the worktree root (`tuner_extract.py`, `tuner_apply.py`,
   `tuner_brief.py`, `tuner_repro.py`, `tuner_mutants.json`, `first_screen_mutate.py` and this
   brief) where they are: never stage, edit, or delete them. Run only `tuner_apply.py` and
   `tuner_extract.py`, and only as the steps say.

### Phase 1: prefactor

**Step 1.1 (prefactor).** Apply the plan's sixteen edits to the first screen's four scripts:

```text
python tuner_apply.py scripts/first_screen_arms.py
python tuner_apply.py scripts/first_screen_features.py
python tuner_apply.py scripts/first_screen_scoring.py
python tuner_apply.py scripts/first_screen.py
```

Expected, one line per command, in order:

- `scripts/first_screen_arms.py edits [1, 2, 3, 4, 5, 6, 7, 8], 9711 bytes, blob 847ca02a1d03207ca8114c10ff5072a9426fbb5e`
- `scripts/first_screen_features.py edits [9, 10], 9007 bytes, blob 8120eb28b5f81484aa85652e73dc652f3cf890ce`
- `scripts/first_screen_scoring.py edits [11, 12, 13], 9022 bytes, blob 0aa5e6ac83510df28d3a349b67af0ce703081956`
- `scripts/first_screen.py edits [14, 15, 16], 20027 bytes, blob a2f459f1406c1cdf96888887b66d8b66dc2665b9`

**Step 1.2 (verify).** The first screen's own tests still pass, with their counts unchanged, and no
test file was touched:

```text
python -m pytest -o "pythonpath=src ." tests/scripts/test_first_screen_data.py tests/scripts/test_first_screen_features.py tests/scripts/test_first_screen_arms.py tests/scripts/test_first_screen_scoring.py -q -p no:cacheprovider
python -m pytest -o "pythonpath=src ." tests/scripts/test_first_screen_stats.py -q -p no:cacheprovider
python -m ruff check --no-cache scripts/first_screen_arms.py scripts/first_screen_features.py scripts/first_screen_scoring.py scripts/first_screen.py
git status --porcelain --untracked-files=no
```

Expected: the first ends with `87 passed`, the second with `37 passed`, the third prints `All checks
passed!`, and the fourth lists exactly the four scripts of step 1.1, each with `M`, and no path
under `tests/`.

**Step 1.3 (commit).**

```text
git add scripts/first_screen_arms.py scripts/first_screen_features.py scripts/first_screen_scoring.py scripts/first_screen.py
git commit -m "refactor(screen): let the tuner pass parameters to the arms"
```

Expected: `[tuner <short id>] refactor(screen): let the tuner pass parameters to the arms`, then
` 4 files changed, 77 insertions(+), 26 deletions(-)`. Then stop: phase 1 is done.

### Phase 2: tuner

**Step 2.1 (red).** Write the two test files from the plan:

```text
python tuner_extract.py tests/scripts/test_walk_forward_tuner.py
python tuner_extract.py tests/scripts/test_walk_forward_tuner_run.py
```

Expected:

- `tests/scripts/test_walk_forward_tuner.py 11474 bytes blob 2d3eaea2e13b3584049fcd0d4953c78d69557c0b`
- `tests/scripts/test_walk_forward_tuner_run.py 4938 bytes blob a31d3b00471e968eb805291cb587023a131f62ab`

Verify that both fail for the stated reason, the tuner module not existing yet:

```text
python -m pytest -o "pythonpath=src ." tests/scripts/test_walk_forward_tuner.py -q -p no:cacheprovider
python -m pytest -o "pythonpath=src ." tests/scripts/test_walk_forward_tuner_run.py -q -p no:cacheprovider
python -m ruff check --no-cache tests/scripts/test_walk_forward_tuner.py tests/scripts/test_walk_forward_tuner_run.py
```

Expected: each pytest run stops at collection with `ModuleNotFoundError: No module named
'scripts.walk_forward_tuner'` and ends with `1 error in`; ruff prints `All checks passed!`. Commit:

```text
git add tests/scripts/test_walk_forward_tuner.py tests/scripts/test_walk_forward_tuner_run.py
git commit -m "test(tuner): pin the walk-forward tuner's rules"
```

Expected: `[tuner <short id>] test(tuner): pin the walk-forward tuner's rules`, then ` 2 files
changed, 444 insertions(+)` and two `create mode 100644` lines naming the two files.

**Step 2.2 (green).** Write the tuner from the plan:

```text
python tuner_extract.py scripts/walk_forward_tuner.py
```

Expected: `scripts/walk_forward_tuner.py 15505 bytes blob 8a9e61dc79a2e74fe09d0b5c9a27dc7806c1d3dc`.
Verify:

```text
python -m pytest -o "pythonpath=src ." tests/scripts/test_walk_forward_tuner.py -q -p no:cacheprovider
python -m ruff check --no-cache scripts/walk_forward_tuner.py
```

Expected: `32 passed`, then `All checks passed!`. Commit:

```text
git add scripts/walk_forward_tuner.py
git commit -m "feat(tuner): walk the four arms forward on gc discovery"
```

Expected: `[tuner <short id>] feat(tuner): walk the four arms forward on gc discovery`, then
` 1 file changed, 404 insertions(+)` and `create mode 100644 scripts/walk_forward_tuner.py`. Then
stop: phase 2 is done.

### Phase 3: the session's steps

Every step here is the dispatching session's, never an implementer's. The commands are for the
PowerShell tool and write every path in full, apart from `<scratchpad>`, which the session replaces
with its scratchpad directory. In the prose, `$wt` stands for
`C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner`; write it out in full in a command, because
PowerShell keeps no variable between calls. `CODE` stands for the six files
`scripts/first_screen.py scripts/first_screen_data.py scripts/first_screen_features.py
scripts/first_screen_arms.py scripts/first_screen_scoring.py scripts/walk_forward_tuner.py`,
written out in full in a command.

**3.0 (session, once).** Nothing below starts until all of these hold, each recorded in STATUS:

- the operator has said to build the tuner, in words; the first screen's go doesn't extend to it
  (the Brief's decision 4), and an approved plan or a taken recommendation is not a go;
- the plan review: `opus-plan-reviewer` has passed this plan, or the operator has waived it in
  words, as for the first screen (OPEN);
- the CONTRACT's FROZEN line carries a date;
- this plan is committed on `main` and unchanged since, because the worktree's helpers read it
  from the branch: `git status --porcelain -- tasks/walk-forward-tuner-2026-09-26.md` prints nothing;
- the Dependency above holds: `git ls-files scripts/first_screen.py tasks/first-screen-cells-discovery.csv`
  prints both paths, and the first screen's STATUS records its step 6.8;
- the first screen's files on `main` are the ones this plan was checked against (Premises rows 2,
  3, and 34):

  ```text
  git rev-parse HEAD:scripts/first_screen_arms.py HEAD:scripts/first_screen_features.py HEAD:scripts/first_screen_scoring.py HEAD:scripts/first_screen.py HEAD:scripts/first_screen_data.py
  git rev-parse HEAD:tests/scripts/test_first_screen_data.py HEAD:tests/scripts/test_first_screen_features.py HEAD:tests/scripts/test_first_screen_arms.py HEAD:tests/scripts/test_first_screen_scoring.py HEAD:tests/scripts/test_first_screen_stats.py
  ```

  The first prints `68b3af9c682b9e0383d23804461f9372f399535e`,
  `4da8fb814c7e999082214c0c458b4bb3279e22a5`, `78e2544708266bc63828a6edcf62b2c4e4b7bfad`,
  `d36fad37e98de33973ac351ea3c0cb8d553b7f5c` and `e4f39a00e3022d5f63c6286db5feb99b4db8caef`; the
  second `c78160c59bd512be284a1fb5e7cb63f74381d8d4`, `0180db4cbb4e92f25573d37e965d81b7075bb8bd`,
  `50032405efbb7dac0be28215ca229b2e5fdd8e5f`, `9c2076670a44f029a74d95d19714b1a603885111` and
  `ed5830b0de8b7810e7b96ab8813de94d9bd28dcd`. Any other id means a review fix of the first screen
  moved its code or its tests: the planner revises the prefactor edits, their ids, and the counts
  before anything else (Risk W3).

Then, in order:

1. Probe the implementer: `cline --version` prints a version and exits 0. Anything else stops the
   task here and goes to the operator.
2. Create the worktree from `main` and check that it carries the hooks:

   ```text
   git worktree add "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner" -b tuner main
   git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner" config --get core.hooksPath
   ```

   The second prints `scripts/hooks`.
3. Write `tuner_extract.py` into `$wt` from its block with the Write tool, and check it; then let it
   write the other helpers, the mutation runner coming from the first screen's plan:

   ```text
   git hash-object --no-filters "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner\tuner_extract.py"
   Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner"; python tuner_extract.py tuner_apply.py; python tuner_extract.py tuner_brief.py; python tuner_extract.py tuner_repro.py; python tuner_extract.py tuner_mutants.json; python tuner_extract.py first_screen_mutate.py tasks/first-screen-2026-09-25.md
   ```

   The first prints `a5127a877fbcb1257c4cf2a30f6df38f31209fdd`; any other id means the Write tool
   changed the text, so write it again. The second prints these five lines (Working note 21):

   - `tuner_apply.py 1365 bytes blob 34f95db5ee8a85795bdc7ed081e22a1890bfbeea`
   - `tuner_brief.py 1387 bytes blob f137ce7568329a9646a1371684fbd381414395ad`
   - `tuner_repro.py 2103 bytes blob 8f471c67d2cedd9ec971a128ba1439552e6b8543`
   - `tuner_mutants.json 8074 bytes blob 151ad8f759d49ae8126df81bd6a14cb45c585538`
   - `first_screen_mutate.py 3052 bytes blob abac564e12fe1ecec723c5f951ee5ae6dd879fe1`
4. Measure the suite's baseline in the worktree, in the background (about five minutes):

   ```text
   Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner"; $env:PYTHONPATH = "src"; python -m pytest tests -q -p no:cacheprovider > "<scratchpad>\tuner-baseline.log"
   ```

   Write its last line into STATUS as the baseline: its passed, skipped and deselected counts. A
   failure or an error in it is a STOP condition (a test already failing before the changes):
   report it to the operator and wait.

**3.1 (session, once per phase `N`, 1 and then 2).**

1. The previous step passed its checks, no other leg is running, and the host CPU reads below 90%
   (`(Get-CimInstance Win32_Processor | Measure-Object -Property LoadPercentage -Average).Average`).
2. Write the brief:

   ```text
   Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner"; python tuner_brief.py N
   ```

   It prints `tuner-brief-phaseN.md <lines> lines, <blocks> command blocks`, with the numbers of the
   table in item 5.
3. Before the dispatch, write into STATUS's NEXT: the leg's log `<scratchpad>\tuner-leg-N.log`, the
   commit it starts from (`git -C $wt rev-parse HEAD`), its scope (phase N only), and the check that
   shows what it left behind (`git -C $wt log --format="%h %s" -3`).
4. Dispatch the leg in the background, with no double quote inside the prompt:

   ```text
   Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner"; cline -c "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner" -m cline-free/deepseek-v4.1-flash --thinking xhigh --auto-approve true "Read tuner-brief-phaseN.md in this directory and carry out every step in it in order, exactly as written, then stop." > "<scratchpad>\tuner-leg-N.log"
   ```

5. When the leg exits, check its work from the session, each line in `$wt`. After phase 1:

   ```text
   git log --format="%h %s" -2
   git show --name-only --format= HEAD
   git rev-parse HEAD:scripts/first_screen_arms.py HEAD:scripts/first_screen_features.py HEAD:scripts/first_screen_scoring.py HEAD:scripts/first_screen.py
   git status --porcelain --untracked-files=no
   ```

   The first shows the prefactor's message on top; the second names the four scripts and nothing
   under `tests/` (check 1); the third prints the four ids of step 1.1; the fourth prints nothing.
   After phase 2:

   ```text
   git log --format="%h %s" -3
   git show --name-only --format= HEAD~1
   git show --name-only --format= HEAD
   git rev-parse HEAD~1:tests/scripts/test_walk_forward_tuner.py HEAD~1:tests/scripts/test_walk_forward_tuner_run.py HEAD:scripts/walk_forward_tuner.py
   git status --porcelain --untracked-files=no
   python -m pytest -o "pythonpath=src ." tests/scripts/test_walk_forward_tuner.py -q -p no:cacheprovider
   ```

   The first shows the module's message, the tests' below it and the prefactor's below that; the
   second names the two test files and the third the module (check 4); the fourth prints the three
   ids of steps 2.1 and 2.2; the fifth prints nothing; the last ends `32 passed`.

   | N | brief lines | command blocks |
   |---|---|---|
   | 1 | 89 | 3 |
   | 2 | 105 | 6 |

   Then write the phase's commits into STATUS's DONE.
6. When the leg reports a command killed at the 30-second cap, run that command from the session.
   If its output is what the step expects, add one line under the brief's title with the Edit tool,
   naming the steps already committed and the step to start from, and dispatch again (items 3 to 5).
7. Any other difference, in the leg's log or in item 5, stops the phase. Put the branch back to the
   commit recorded in item 3 (`git -C $wt reset --hard <that commit>`; the branch holds this task's
   work and nothing else), then read the log. When this plan is at fault (a block, an id, a count
   or a command is wrong), the planner revises the plan before anything reruns. When the leg
   departed from its brief, dispatch it once more; a second departure goes to the operator.
8. A leg that has written nothing to its log for 15 minutes: read the log and the process list
   before reading it as slow. How Cline behaves on a refused or throttled call has not been
   measured (OPEN).

**3.2 (session): prove the prefactor on real data**, after phase 1's checks and before phase 2's
dispatch (check 3, Decision 17). It needs the database, which was down on 2026-09-26 (Premises row
22); starting the stack is the operator's call (OPEN). From the main tree:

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
   in 48.2 s (its row 57). A `DIFFER` line means the prefactor changed behaviour: put the branch
   back to the commit phase 1 started from (3.1 item 7), and the planner revises. A stop inside
   `check_admitted` is reading E.

**3.3 (session): the end-to-end file**, after phase 2's checks (Decision 19), in `$wt`:

```text
python -m pytest -o "pythonpath=src ." tests/scripts/test_walk_forward_tuner_run.py -q -p no:cacheprovider
python -m pytest -o "pythonpath=src ." tests/scripts/test_walk_forward_tuner.py tests/scripts/test_walk_forward_tuner_run.py -q -p no:cacheprovider
```

The first ends `6 passed`, the second `38 passed` (check 5).

**3.4 (session): the mutation routine** (Decision 21), with no leg running and nothing else writing
to `$wt`, in the background:

```text
Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner"; python first_screen_mutate.py tuner_mutants.json . > "<scratchpad>\tuner-mutants.log"
```

The scratch run took about five minutes with a benchmark running beside it (Working note 18). Its
last line reads `killed 26 of 26; worktree clean` (check 6), and it exits 0. A `SURVIVED`,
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
brief. Each fix is made first to this plan's blocks, by the planner, with its new ids, counts and
mutants, and then goes to a leg as a red commit and a green commit. The planner edits each block
where it stands, notes the ids it supersedes, and writes the fix's steps as a section of their own,
`### Phase R<round>: review fixes`, placed before `### Phase 3`, which `python tuner_brief.py
R<round>` turns into the brief. The leg's helpers read the plan from the branch, so once the
revised plan is committed on `main`, bring it into the branch and write the helpers again (3.0
item 3's second command, expecting the revised ids) before the fix leg:

```text
git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner" merge main -m "merge(tuner): bring the revised plan into the branch"
```

After any fix, 3.3 and 3.4 run again in full. From review round three, a finding that isn't a
blocker becomes a `docs/work-inventory.md` row with a trigger (D564); a blocker still blocks.

**3.6 (session): the suite in the worktree**, the first in the background:

```text
Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner"; $env:PYTHONPATH = "src"; python -m pytest tests -q -p no:cacheprovider > "<scratchpad>\tuner-suite.log"
Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner"; python -m ruff check --no-cache src scripts tests
```

The suite's last line is 3.0's baseline with 38 more passed and the same skipped and deselected
counts. Ruff prints `All checks passed!`.

**3.7 (session): merge into `main`.** Git refuses a merge while the index holds a staged change,
and another session shares `main`. So first, in the main tree, `git diff --cached --name-only` must
print nothing; when it lists files, they are the other session's: wait for them to be committed,
and never unstage them. Then:

```text
git merge --no-ff tuner -m "merge(tuner): bring in the walk-forward tuner"
python -m ruff check --no-cache src scripts tests
$env:PYTHONPATH = "src"; python -m pytest tests/scripts/test_first_screen_data.py tests/scripts/test_first_screen_features.py tests/scripts/test_first_screen_arms.py tests/scripts/test_first_screen_scoring.py tests/scripts/test_first_screen_stats.py tests/scripts/test_walk_forward_tuner.py tests/scripts/test_walk_forward_tuner_run.py -q
```

Ruff prints `All checks passed!` and the tests `162 passed`. When the merge prints an error
instead, or the commit-msg hook refuses the message, run `git merge --abort`, check that `git
status --porcelain --untracked-files=no` lists only the other session's files, and stop. Then take
the helpers out of the worktree and remove it:

```text
Remove-Item "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner\tuner_*.py", "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner\tuner_mutants.json", "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner\first_screen_mutate.py", "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner\tuner-brief-phase*.md"
git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner" status --porcelain
git worktree remove "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tuner"
git branch -d tuner
```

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
   git status --porcelain -- scripts/first_screen.py scripts/first_screen_data.py scripts/first_screen_features.py scripts/first_screen_arms.py scripts/first_screen_scoring.py scripts/walk_forward_tuner.py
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
git diff --name-only <H0> HEAD -- scripts/first_screen.py scripts/first_screen_data.py scripts/first_screen_features.py scripts/first_screen_arms.py scripts/first_screen_scoring.py scripts/walk_forward_tuner.py
python scripts/walk_forward_tuner.py
git merge-base --is-ancestor <ledger commit> HEAD; $LASTEXITCODE
```

The first prints nothing; the second prints `refused: tuner spent` (check 9); the third prints `0`
(check 8). Write the results commit into STATUS's DONE.

**3.10 (session): the records** (deliverable 6).

1. `docs/market-dynamics-ledger.md` (tracked through `.gitignore:162`): one entry naming which of
   W14's readings applied to each arm, with the numbers the results file gives: the tuned `ALL`
   cell (`n`, `G`, mean net R, `t0`, `tc`, the bar), the slot test's `p`, C2's `D`, `t` and bar,
   the stability line, and the runs, labelled measured, with the results commit.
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

Every line of code this plan adds is here, outside the phase sections, so a brief carries no code.
Nothing here is typed by hand. `tuner_apply.py` applies a "Prefactor edit" block to the path it
names, and refuses unless its Find text occurs exactly once; `tuner_extract.py` writes a `File:`
block byte for byte. Each was produced and run in the planner's scratch copy (Working notes 11, 17,
18 and 20) and then copied here by a script, and step 3.0 checks the ids they give.

### Prefactor edits

The sixteen edits of phase 1, in the order `tuner_apply.py` applies them: 1 to 8 in
`scripts/first_screen_arms.py`, 9 and 10 in `scripts/first_screen_features.py`, 11 to 13 in
`scripts/first_screen_scoring.py`, 14 to 16 in `scripts/first_screen.py`. Every new argument
defaults to the first screen's frozen value, and `Context.params` defaults to `None`, which reads
the module constants.

Prefactor edit 1: `scripts/first_screen_arms.py`

Find:

```python
LEVEL_REACH_T3 = 0.25
```

Replace with:

```python
LEVEL_REACH_T3 = 0.25
GIVE_BACK_PARTS = 3
```

Prefactor edit 2: `scripts/first_screen_arms.py`

Find:

```python
@dataclass(frozen=True)
class Context:
```

Replace with:

```python
@dataclass(frozen=True)
class ArmParams:
    """One variant's tunable numbers; a Context without one reads the module constants."""

    f1_k: float
    level_reach_t3: float
    give_back_parts: int
    stop_floor_t3: float
    target_r: float


@dataclass(frozen=True)
class Context:
```

Prefactor edit 3: `scripts/first_screen_arms.py`

Find:

```python
    t3: float


def mirrored(ctx: Context) -> Context:
```

Replace with:

```python
    t3: float
    params: ArmParams | None = None


def mirrored(ctx: Context) -> Context:
```

Prefactor edit 4: `scripts/first_screen_arms.py`

Find:

```python
    return any(
        level < close and abs(low - level) <= LEVEL_REACH_T3 * ctx.t3
```

Replace with:

```python
    reach = LEVEL_REACH_T3 if ctx.params is None else ctx.params.level_reach_t3
    return any(
        level < close and abs(low - level) <= reach * ctx.t3
```

Prefactor edit 5: `scripts/first_screen_arms.py`

Find:

```python
def _f1(ctx: Context) -> Iterator[Firing]:
    bars = ctx.session.bars
```

Replace with:

```python
def _f1(ctx: Context) -> Iterator[Firing]:
    bars = ctx.session.bars
    k = F1_K if ctx.params is None else ctx.params.f1_k
```

Prefactor edit 6: `scripts/first_screen_arms.py`

Find:

```python
        if sigma is None or top.high - bars[o].low < F1_K * sigma:
```

Replace with:

```python
        if sigma is None or top.high - bars[o].low < k * sigma:
```

Prefactor edit 7: `scripts/first_screen_arms.py`

Find:

```python
def _f4(ctx: Context) -> Iterator[Firing]:
    bars = ctx.session.bars
```

Replace with:

```python
def _f4(ctx: Context) -> Iterator[Firing]:
    bars = ctx.session.bars
    parts = GIVE_BACK_PARTS if ctx.params is None else ctx.params.give_back_parts
```

Prefactor edit 8: `scripts/first_screen_arms.py`

Find:

```python
        yield Firing("F4", "SHORT", s + 5, stop + ctx.tick, top - move / 3, b)
```

Replace with:

```python
        yield Firing("F4", "SHORT", s + 5, stop + ctx.tick, top - move / parts, b)
```

Prefactor edit 9: `scripts/first_screen_features.py`

Find:

```python
def norms_for(window: list[SlotValues]) -> Norms:
```

Replace with:

```python
def norms_for(window: list[SlotValues], upper: int = 90) -> Norms:
    """Per slot, the median and the ``upper`` percentile, which ``Norms.p90`` holds."""
```

Prefactor edit 10: `scripts/first_screen_features.py`

Find:

```python
        p90[metric] = [nearest_rank(values, 90) for values in pooled]
```

Replace with:

```python
        p90[metric] = [nearest_rank(values, upper) for values in pooled]
```

Prefactor edit 11: `scripts/first_screen_scoring.py`

Find:

```python
def geometry(
    side: str, entry: float, stop_level: float, target: float | None, t3: float
) -> tuple[float, float] | str:
```

Replace with:

```python
def geometry(
    side: str,
    entry: float,
    stop_level: float,
    target: float | None,
    t3: float,
    floor_t3: float = STOP_FLOOR_T3,
    target_r: float = TARGET_R,
) -> tuple[float, float] | str:
```

Prefactor edit 12: `scripts/first_screen_scoring.py`

Find:

```python
    d = max(risk, STOP_FLOOR_T3 * t3)
    reach = TARGET_R * d if target is None else sign * (target - entry)
```

Replace with:

```python
    d = max(risk, floor_t3 * t3)
    reach = target_r * d if target is None else sign * (target - entry)
```

Prefactor edit 13: `scripts/first_screen_scoring.py`

Find:

```python
    sized = geometry(firing.side, bar.open, firing.stop_level, firing.target, ctx.t3)
```

Replace with:

```python
    tuned = () if ctx.params is None else (ctx.params.stop_floor_t3, ctx.params.target_r)
    sized = geometry(firing.side, bar.open, firing.stop_level, firing.target, ctx.t3, *tuned)
```

Prefactor edit 14: `scripts/first_screen.py`

Find:

```python
from booksmart.products.registry import get_product  # noqa: E402
```

Replace with:

```python
from booksmart.products.base import MarketHoursSpec  # noqa: E402
from booksmart.products.registry import get_product  # noqa: E402
```

Prefactor edit 15: `scripts/first_screen.py`

Find:

```python
from scripts.first_screen_scoring import (  # noqa: E402
    Trade,
```

Replace with:

```python
from scripts.first_screen_scoring import (  # noqa: E402
    Tape,
    Trade,
```

Prefactor edit 16: `scripts/first_screen.py`

Find:

```python
def score_sessions(
    product: str, bars: list[MinuteBar], admitted: list[tuple[date, str]], half: str
) -> ProductRun:
    """Every arm's trades on one half of ``admitted``, each with its control (P6 to P10)."""
    hours = get_product(product).market_hours
    days = set(half_days(split_sessions([day for day, _ in admitted]), half))
    grouped = session_bars(bars, admitted, hours.tz)
    sessions = [build_session(day, name, grouped[(day, name)], hours.tz) for day, name in admitted]
    features = [features_of(session) for session in sessions]
    history = [slot_values(feats) for feats in features]
    tick, t3 = LOCKED_PRODUCT_PARAMS[product]["tick"], t3_distance(product)
    contexts = [
        Context(
            sessions[k],
            features[k],
            norms_for(prior_window(history, k)),
            sessions[k - 1],
            cash_open_minute(hours),
            tick,
            t3,
        )
        for k in range(len(sessions))
        if sessions[k].day in days
    ]
    tapes = tapes_of(bars)
    pool = build_pool(contexts, tapes)
    trades: dict[str, list[Trade]] = {}
    drops: dict[str, Counter[str]] = {}
    for arm, detect in DETECTORS.items():
        dropped: Counter[str] = Counter()
        scored = []
        for ctx in contexts:
            for firing in detect(ctx):
                result = score_firing(firing, ctx, tapes, hours, product)
                if isinstance(result, str):
                    dropped[result] += 1
                else:
                    scored.append(result)
        taken = take_non_overlapping(scored)
        dropped["overlap"] = len(scored) - len(taken)
        trades[arm], dropped["no control"] = with_controls(taken, pool, tapes, hours, tick)
        drops[arm] = dropped
    return ProductRun(product, len(days), trades, drops)
```

Replace with:

```python
def half_contexts(
    product: str,
    bars: list[MinuteBar],
    admitted: list[tuple[date, str]],
    half: str,
    upper: int = 90,
) -> list[Context]:
    """One Context per session of the half, its norms from the 20 sessions before it (P6)."""
    hours = get_product(product).market_hours
    days = set(half_days(split_sessions([day for day, _ in admitted]), half))
    grouped = session_bars(bars, admitted, hours.tz)
    sessions = [build_session(day, name, grouped[(day, name)], hours.tz) for day, name in admitted]
    features = [features_of(session) for session in sessions]
    history = [slot_values(feats) for feats in features]
    tick, t3 = LOCKED_PRODUCT_PARAMS[product]["tick"], t3_distance(product)
    return [
        Context(
            sessions[k],
            features[k],
            norms_for(prior_window(history, k), upper),
            sessions[k - 1],
            cash_open_minute(hours),
            tick,
            t3,
        )
        for k in range(len(sessions))
        if sessions[k].day in days
    ]


def scored_trades(
    arm: str,
    contexts: list[Context],
    tapes: dict[str, Tape],
    hours: MarketHoursSpec,
    product: str,
) -> tuple[list[Trade], Counter[str]]:
    """Every firing of ``arm`` scored by P8, before P10, and the reasons for the drops."""
    dropped: Counter[str] = Counter()
    scored = []
    for ctx in contexts:
        for firing in DETECTORS[arm](ctx):
            result = score_firing(firing, ctx, tapes, hours, product)
            if isinstance(result, str):
                dropped[result] += 1
            else:
                scored.append(result)
    return scored, dropped


def score_sessions(
    product: str, bars: list[MinuteBar], admitted: list[tuple[date, str]], half: str
) -> ProductRun:
    """Every arm's trades on one half of ``admitted``, each with its control (P6 to P10)."""
    hours = get_product(product).market_hours
    tick = LOCKED_PRODUCT_PARAMS[product]["tick"]
    contexts = half_contexts(product, bars, admitted, half)
    tapes = tapes_of(bars)
    pool = build_pool(contexts, tapes)
    trades: dict[str, list[Trade]] = {}
    drops: dict[str, Counter[str]] = {}
    for arm in DETECTORS:
        scored, dropped = scored_trades(arm, contexts, tapes, hours, product)
        taken = take_non_overlapping(scored)
        dropped["overlap"] = len(scored) - len(taken)
        trades[arm], dropped["no control"] = with_controls(taken, pool, tapes, hours, tick)
        drops[arm] = dropped
    return ProductRun(product, len(contexts), trades, drops)
```

### Files

The two test files (phase 2, red), the tuner (phase 2, green), and the session's helpers: the
extractor, the edit applier, the brief writer, the real-data reproduction and the mutation table.
The helpers sit untracked in the worktree's root and never reach a commit.

File: `tests/scripts/test_walk_forward_tuner.py`

```python
"""The walk-forward tuner's grid, folds, choice, series, difference test, stability and guards.

The rules are the CONTRACT in ``tasks/walk-forward-tuner-2026-09-26.md``. The module is loaded
with ``importlib`` so the red commit passes ruff's import sort, as in the first screen's tests.
"""

from __future__ import annotations

import importlib
from dataclasses import replace
from datetime import date, datetime, time, timedelta, timezone

import pytest

from booksmart.products.registry import get_product
from scripts import first_screen as fs
from scripts.first_screen_arms import ArmParams, Context, detect_a4, detect_f1, detect_f4
from scripts.first_screen_data import MinuteBar, session_start
from scripts.first_screen_features import METRICS, Norms, Session, features_of, norms_for
from scripts.first_screen_scoring import Trade, geometry

wf = importlib.import_module("scripts.walk_forward_tuner")

TZ = get_product("GC").market_hours.tz
START = datetime(2026, 7, 19, 22, 0, tzinfo=timezone.utc)


def _weekdays(start, count):
    days, day = [], start
    while len(days) < count:
        if day.weekday() < 5:
            days.append(day)
        day += timedelta(days=1)
    return days


DAYS = _weekdays(date(2026, 6, 3), 30)
ALL_POINTS = [(i, j) for i in range(3) for j in range(3)]


def _trade(day, net, key=0, hour=14, hours=0.5):
    at = datetime.combine(day, time(hour, 0), tzinfo=timezone.utc)
    return Trade(
        arm="A4",
        product="GC",
        day=day,
        side="LONG",
        key=key,
        entry_at=at,
        minute=950,
        d=6.0,
        reach=12.0,
        kind="TIMEOUT",
        gross=net,
        net=net,
        exit_at=at + timedelta(hours=hours),
    )


def _grid(net_of):
    """One trade per day at every grid point; ``key`` is the point's index ``3 * i + j``."""
    return {
        (i, j): [_trade(day, net_of((i, j), k), key=3 * i + j) for k, day in enumerate(DAYS)]
        for i, j in ALL_POINTS
    }


def _series(shift):
    return [
        _trade(DAYS[g], base + shift * (1 + 0.2 * (-1) ** g), hour=hour)
        for g in range(6)
        for hour, base in zip(range(8, 14), (0.5, -0.5, 1.0, -1.0, 0.2, -0.2), strict=True)
    ]


def _bar(minute, o, h, lo, c, volume=1.0, delta=0.0):
    return MinuteBar(START + timedelta(minutes=minute), "GCZ6", o, h, lo, c, volume, delta)


def _flat(minutes, price):
    return {m: _bar(m, price, price, price, price) for m in minutes}


def _ctx(bars_by_minute, d15=50.0, params=None):
    grid = [None] * 1380
    for minute, bar in bars_by_minute.items():
        grid[minute] = bar
    session = Session(date(2026, 7, 20), "GCZ6", START, tuple(grid))
    median = {"d15": [d15] * 46, "d60": [100.0] * 46, "r60": [1.0] * 46, "rng60": [1.0] * 46}
    p90 = {"d15": [100.0] * 46, "d60": [None] * 46, "r60": [None] * 46, "rng60": [None] * 46}
    norms = Norms(median, p90)
    return Context(session, features_of(session), norms, None, 930, 0.1, 9.0, params)


def _f1_bars():
    bars = _flat(range(480), 101.0)
    bars[480] = _bar(480, 101.0, 101.0, 99.5, 100.0)
    for m in range(481, 601):
        close = 100.0 + 0.1 * (m - 480)
        bars[m] = _bar(m, close - 0.1, close, close - 0.1, close, 20.0, 10.0 if m <= 540 else 20.0)
    bars.update(_flat(range(601, 675), 111.5))
    bars[675] = _bar(675, 111.5, 111.6, 109.5, 109.6, 100.0, -50.0)
    return bars


def _f4_bars():
    bars = _flat(range(600), 100.0)
    for m in range(600, 610):
        o = 100.0 + 0.5 * (m - 600)
        bars[m] = _bar(m, o, o + 0.5, o, o + 0.5, 20.0, 20.0)
    bars.update(_flat(range(610, 651), 105.0))
    bars[635] = _bar(635, 105.0, 105.2, 105.0, 105.0)
    bars[646] = _bar(646, 105.0, 105.25, 105.0, 105.0)
    return bars


def _a4_bars():
    bars = _flat(range(990), 97.0)
    bars[990] = _bar(990, 100.0, 102.0, 99.9, 101.9, 100.0, -10.0)
    return bars


def test_the_family_is_twelve_tests_for_each_of_four_arms():
    assert wf.FAMILY == 48


def test_the_frozen_point_is_the_first_screen():
    assert wf.FROZEN == ArmParams(3.0, 0.25, 3, 2 / 3, 2.0)
    for arm in ("F1", "F4", "A4", "A5"):
        (centre,) = [v for v in wf.variants(arm) if v.cell == (1, 1)]
        assert (centre.upper, centre.params) == (90, wf.FROZEN)


@pytest.mark.parametrize(
    ("arm", "first", "second"),
    [
        ("F1", ("f1_k", (2.5, 3.0, 3.5)), ("stop_floor_t3", (0.5, 2 / 3, 1.0))),
        ("F4", ("upper", (80, 90, 95)), ("give_back_parts", (4, 3, 2))),
        ("A4", ("level_reach_t3", (0.125, 0.25, 0.5)), ("target_r", (1.5, 2.0, 3.0))),
        ("A5", ("level_reach_t3", (0.125, 0.25, 0.5)), ("target_r", (1.5, 2.0, 3.0))),
    ],
)
def test_each_arm_has_the_planned_three_by_three_grid(arm, first, second):
    def value(variant, name):
        return variant.upper if name == "upper" else getattr(variant.params, name)

    grid = wf.variants(arm)
    assert [v.cell for v in grid] == ALL_POINTS
    assert [value(v, first[0]) for v in grid[::3]] == list(first[1])
    assert [value(v, second[0]) for v in grid[:3]] == list(second[1])


def test_folds_train_on_every_earlier_session_and_test_the_next_five():
    days = tuple(_weekdays(date(2026, 5, 1), 64))
    plan = wf.folds(days)
    assert [len(f.train) for f in plan] == [20, 25, 30, 35, 40, 45, 50, 55, 60]
    assert all(f.train == days[: len(f.train)] for f in plan)
    assert [len(f.test) for f in plan] == [5] * 8 + [4]
    assert tuple(day for f in plan for day in f.test) == days[20:]


def test_the_objective_is_the_mean_shrunk_by_thirty_and_needs_ten_trades():
    assert wf.objective([_trade(DAYS[0], 1.0)] * 9) is None
    assert wf.objective([_trade(DAYS[0], 1.0)] * 10) == pytest.approx(0.25)


def test_smoothing_averages_each_point_with_its_neighbours_counting_missing_as_zero():
    scores = dict.fromkeys(ALL_POINTS)
    scores[(0, 0)], scores[(1, 1)] = 0.9, 0.3
    smooth = wf.smoothed(scores)
    assert smooth[(0, 0)] == pytest.approx(0.3)
    assert smooth[(0, 1)] == pytest.approx(0.3)
    assert smooth[(1, 1)] == pytest.approx(0.06)


def test_a_broad_plateau_beats_an_isolated_peak():
    scores = dict.fromkeys(ALL_POINTS, 0.0)
    scores[(0, 0)], scores[(0, 1)], scores[(1, 0)] = 0.9, -0.5, -0.5
    scores[(2, 2)], scores[(2, 1)], scores[(1, 2)] = 0.2, 0.2, 0.2
    assert wf.choose(scores) == (2, 2)


def test_with_no_eligible_point_the_frozen_point_is_chosen():
    assert wf.choose(dict.fromkeys(ALL_POINTS)) == (1, 1)


def test_a_tie_goes_to_the_point_nearest_the_frozen_one():
    scores = dict.fromkeys(ALL_POINTS)
    scores[(0, 0)], scores[(2, 1)] = 0.225, 0.3
    assert wf.choose(scores) == (2, 1)


def test_training_leaves_out_a_trade_still_open_when_the_test_sessions_begin():
    fold = wf.Fold(tuple(DAYS[:20]), tuple(DAYS[20:25]))
    held = _trade(DAYS[19], 1.0, hour=20, hours=20)
    kept = _trade(DAYS[18], 1.0)
    assert wf.training_trades([kept, held], fold, session_start(DAYS[20], TZ)) == [kept]


def test_each_fold_trades_the_point_its_own_training_chose():
    def net(cell, k):
        if cell == (2, 2) and k < 20:
            return 1.0
        if cell == (0, 0) and 20 <= k < 25:
            return 6.0
        return 0.0

    tuned, choices = wf.walk_forward(_grid(net), wf.folds(tuple(DAYS)), TZ)
    assert [(c.cell, c.trades) for c in choices] == [((2, 2), 20), ((0, 0), 25)]
    expected = [(day, 8) for day in DAYS[20:25]] + [(day, 0) for day in DAYS[25:]]
    assert [(t.day, t.key) for t in tuned] == expected


def test_one_trade_at_a_time_holds_across_a_fold_boundary():
    raw = _grid(lambda cell, k: 0.0)
    late = _trade(DAYS[24], 0.0, key=4, hour=20, hours=20)
    raw[(1, 1)] = [t for t in raw[(1, 1)] if t.day != DAYS[24]] + [late]
    tuned, _ = wf.walk_forward(raw, wf.folds(tuple(DAYS)), TZ)
    assert late in tuned
    assert DAYS[25] not in {t.day for t in tuned}


def test_the_fixed_series_is_the_frozen_point_on_the_tested_sessions():
    fixed = wf.fixed_series(_grid(lambda cell, k: 0.0), wf.folds(tuple(DAYS)))
    assert [(t.day, t.key) for t in fixed] == [(day, 4) for day in DAYS[20:]]


def test_the_difference_se_is_clustered_by_session_with_the_cr1_factor():
    tuned = [_trade(DAYS[0], 1.0), _trade(DAYS[0], 0.0, hour=16), _trade(DAYS[1], 0.0)]
    fixed = [_trade(DAYS[0], 0.0), _trade(DAYS[1], 0.0), _trade(DAYS[1], 0.0, hour=16)]
    result = wf.difference("A4", tuned, fixed)
    assert result.diff == pytest.approx(1 / 3)
    assert result.t == pytest.approx(1.5)
    assert (result.bar, result.passed) == (None, False)


@pytest.mark.parametrize(("shift", "expected"), [(0.5, True), (-0.5, False), (0.0, False)])
def test_the_difference_passes_only_when_tuned_is_better_by_the_bar(shift, expected):
    result = wf.difference("A4", _series(shift), _series(0.0))
    assert result.bar == pytest.approx(fs.pass_bar(6, 48))
    assert result.passed is expected


def test_the_difference_needs_thirty_trades_and_five_sessions_in_each_series():
    result = wf.difference("A4", _series(0.5)[:29], _series(0.0))
    assert (result.bar, result.passed) == (None, False)


def test_stability_reads_unstable_when_the_point_moves_at_over_half_the_refits():
    fold = wf.Fold((), ())
    steady = [wf.Choice(fold, cell, 0.1, 20) for cell in [(1, 1), (1, 1), (2, 1), (2, 1)]]
    jumpy = [wf.Choice(fold, cell, 0.1, 20) for cell in [(1, 1), (0, 2), (2, 1), (2, 1)]]
    assert "moved at 1 of 3 refits; frozen point chosen in 2 of 4" in wf.stability(steady)
    assert wf.stability(steady).endswith("; stable")
    assert wf.stability(jumpy).endswith("; unstable: no single parameter set is supported")


@pytest.mark.parametrize(
    ("done", "dirty", "expected"),
    [
        (True, [], "tuner spent"),
        (False, [" M scripts/walk_forward_tuner.py"], "code uncommitted"),
        (False, [], None),
    ],
)
def test_the_tuner_runs_once_on_committed_code(done, dirty, expected):
    assert wf.refusal(done, dirty) == expected


def test_the_code_guard_covers_the_harness_and_the_tuner():
    assert set(wf.CODE) == {*fs.CODE, "scripts/walk_forward_tuner.py"}


def test_the_tuner_builds_contexts_at_each_upper_percentile(monkeypatch):
    seen = []
    monkeypatch.setattr(fs, "half_contexts", lambda *args: seen.append(args[4]) or [])
    run = wf.tune([], [])
    assert seen == [80, 90, 95]
    assert run.plan == []


def test_the_upper_percentile_reaches_the_norms():
    values = [float(v) for v in range(1, 21)]
    window = [{metric: [values] + [[] for _ in range(45)] for metric in METRICS}]
    assert norms_for(window).p90["d15"][0] == 18.0
    assert norms_for(window, 80).p90["d15"][0] == 16.0


def test_f1_k_reaches_the_detector():
    firings = detect_f1(_ctx(_f1_bars()))
    assert firings != []
    assert detect_f1(_ctx(_f1_bars(), params=wf.FROZEN)) == firings
    assert detect_f1(_ctx(_f1_bars(), params=replace(wf.FROZEN, f1_k=40.0))) == []


def test_give_back_parts_sets_the_f4_target():
    params = replace(wf.FROZEN, give_back_parts=2)
    (firing,) = detect_f4(_ctx(_f4_bars(), d15=20.0, params=params))
    assert firing.target == pytest.approx(102.5)


def test_level_reach_widens_the_a4_level_test():
    assert detect_a4(_ctx(_a4_bars(), params=wf.FROZEN)) == []
    wide = replace(wf.FROZEN, level_reach_t3=0.5)
    assert [f.side for f in detect_a4(_ctx(_a4_bars(), params=wide))] == ["LONG"]


def test_geometry_takes_the_stop_floor_and_the_target_multiple():
    assert geometry("LONG", 100.0, 99.8, None, 9.0, 1.0, 3.0) == pytest.approx((9.0, 27.0))
```

File: `tests/scripts/test_walk_forward_tuner_run.py`

```python
"""The walk-forward tuner end to end on synthetic sessions: halves, frozen point and outputs.

The rules are the CONTRACT in ``tasks/walk-forward-tuner-2026-09-26.md``. The module is loaded
with ``importlib`` so the red commit passes ruff's import sort, as in the first screen's tests.
"""

from __future__ import annotations

import csv
import importlib
import io
from dataclasses import replace
from datetime import date, timedelta

import pytest

from booksmart.products.registry import get_product
from scripts import first_screen as fs
from scripts.first_screen_data import MinuteBar, half_days, session_start, split_sessions

wf = importlib.import_module("scripts.walk_forward_tuner")

HOURS = get_product("GC").market_hours


def _weekdays(start, count):
    days, day = [], start
    while len(days) < count:
        if day.weekday() < 5:
            days.append(day)
        day += timedelta(days=1)
    return days


DAYS = _weekdays(date(2026, 6, 1), 24)


def _session_bars(day):
    start = session_start(day, HOURS.tz)
    bars = []
    for m in range(900, 1380):
        price = 100.0 if m < 990 else 101.9
        values = (price, price, price, price, 10.0, 0.0)
        if m == 990:
            values = (100.0, 102.0, 99.9, 101.9, 100.0, -10.0)
        bars.append(MinuteBar(start + timedelta(minutes=m), "GCQ6", *values))
    return bars


def _no_control(trades):
    return [replace(t, control=None) for t in trades]


@pytest.fixture(scope="module")
def synthetic():
    bars = [bar for day in DAYS for bar in _session_bars(day)]
    admitted = [(day, "GCQ6") for day in DAYS]
    patch = pytest.MonkeyPatch()
    patch.setattr(wf, "TRAIN", 1)
    patch.setattr(wf, "STEP", 1)
    try:
        run = wf.tune(bars, admitted)
    finally:
        patch.undo()
    first = fs.score_sessions("GC", bars, admitted, "discovery")
    return {"bars": bars, "admitted": admitted, "run": run, "first": first}


def test_the_tuner_scores_only_discovery_sessions(synthetic):
    run = synthetic["run"]
    discovery = half_days(split_sessions(DAYS), "discovery")
    assert run.days == discovery
    assert [f.test for f in run.plan] == [discovery[1:2], discovery[2:3]]
    traded = {t.day for r in run.arms.values() for t in r.tuned + r.fixed}
    assert traded != set()
    assert traded == set(discovery[1:])


def test_the_frozen_point_reproduces_the_first_screen(synthetic):
    run, first = synthetic["run"], synthetic["first"]
    tested = {day for fold in run.plan for day in fold.test}
    for arm in ("F1", "F4", "A4", "A5"):
        expected = [t for t in first.trades[arm] if t.day in tested]
        assert _no_control(run.arms[arm].fixed) == _no_control(expected)


def test_target_r_reaches_the_scored_trades(synthetic):
    contexts = fs.half_contexts("GC", synthetic["bars"], synthetic["admitted"], "discovery")
    params = replace(wf.FROZEN, target_r=3.0)
    tapes = fs.tapes_of(synthetic["bars"])
    tuned = [replace(c, params=params) for c in contexts]
    trades, _ = fs.scored_trades("A4", tuned, tapes, HOURS, "GC")
    assert trades != []
    assert all(t.reach == pytest.approx(3.0 * t.d) for t in trades)


def test_the_upper_percentile_reaches_each_context():
    bars = []
    for k, day in enumerate(DAYS):
        start = session_start(day, HOURS.tz)
        for m in range(985, 1001):
            delta = -(k + 1.0) if m == 990 else 0.0
            bars.append(MinuteBar(start + timedelta(minutes=m), "GCQ6", *[100.0] * 4, 10.0, delta))
    admitted = [(day, "GCQ6") for day in DAYS]
    low = fs.half_contexts("GC", bars, admitted, "discovery", 80)
    high = fs.half_contexts("GC", bars, admitted, "discovery", 95)
    assert (low[0].norms.p90["d15"][33], high[0].norms.p90["d15"][33]) == (16.0, 19.0)


def test_the_c1_cells_and_slot_tests_use_the_tuner_family(synthetic, monkeypatch):
    monkeypatch.setattr(fs, "eligible", lambda stats: True)
    monkeypatch.setattr(fs, "slot_test", lambda arm, product, trades, family: family)
    cells, tests = wf.c1_results(synthetic["run"])
    assert len(cells) == 40
    (a4,) = [r for r in cells if (r.arm, r.cell) == ("A4", "ALL")]
    assert a4.bar == pytest.approx(fs.pass_bar(a4.stats.sessions, 48))
    assert tests != []
    assert set(tests) == {48}


def test_the_outputs_hold_every_tested_trade_and_every_section(synthetic):
    run = synthetic["run"]
    rows = list(csv.DictReader(io.StringIO(wf.trades_csv(run))))
    expected = sum(len(r.tuned) + len(r.fixed) for r in run.arms.values())
    assert len(rows) == expected
    assert {row["series"] for row in rows} == {"tuned", "fixed"}
    assert {row["fold"] for row in rows} == {"1", "2"}
    text = wf.report(run, "abc1234")
    headings = [line for line in text.splitlines() if line.startswith("#")]
    assert headings == [
        "# Walk-forward tuner results",
        "## Tuned against its control",
        "## Tuned against fixed",
        "## Parameter stability",
    ]
```

File: `scripts/walk_forward_tuner.py`

```python
"""Walk-forward tuning of the first screen's four arms on GC's discovery sessions. Reads only.

Every rule is the CONTRACT in ``tasks/walk-forward-tuner-2026-09-26.md``. Run once, from the host,
on ``main``, after the ledger row is committed:

    python scripts/walk_forward_tuner.py
"""

from __future__ import annotations

import csv
import io
import sys
from collections import defaultdict
from dataclasses import dataclass, replace
from datetime import date, datetime
from math import sqrt
from pathlib import Path
from statistics import fmean
from zoneinfo import ZoneInfo

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "src"))
sys.path.insert(0, str(ROOT_DIR))

from booksmart.products.registry import get_product  # noqa: E402
from booksmart.signals.construction import LOCKED_PRODUCT_PARAMS  # noqa: E402
from scripts import first_screen as fs  # noqa: E402
from scripts.first_screen_arms import (  # noqa: E402
    F1_K,
    GIVE_BACK_PARTS,
    LEVEL_REACH_T3,
    ArmParams,
)
from scripts.first_screen_data import (  # noqa: E402
    DATA_AS_OF,
    MinuteBar,
    admitted_sessions,
    check_admitted,
    parse_bars,
    pull_sql,
    run_psql,
    session_start,
)
from scripts.first_screen_scoring import (  # noqa: E402
    STOP_FLOOR_T3,
    TARGET_R,
    Trade,
    build_pool,
    take_non_overlapping,
    tapes_of,
    with_controls,
)
from scripts.score_episode_outcomes import table  # noqa: E402
from scripts.score_state_expectancy import MIN_ROWS, MIN_SESSIONS  # noqa: E402

PRODUCT = "GC"
HALF = "discovery"
TRAIN = 20
STEP = 5
MIN_TRAIN_TRADES = 10
SHRINK = 30
TIE = 1e-12
FROZEN_UPPER = 90
FROZEN_CELL = (1, 1)
FROZEN = ArmParams(F1_K, LEVEL_REACH_T3, GIVE_BACK_PARTS, STOP_FLOOR_T3, TARGET_R)
AXES = {
    "F1": (("f1_k", (2.5, F1_K, 3.5)), ("stop_floor_t3", (0.5, STOP_FLOOR_T3, 1.0))),
    "F4": (("upper", (80, FROZEN_UPPER, 95)), ("give_back_parts", (4, GIVE_BACK_PARTS, 2))),
    "A4": (("level_reach_t3", (0.125, LEVEL_REACH_T3, 0.5)), ("target_r", (1.5, TARGET_R, 3.0))),
    "A5": (("level_reach_t3", (0.125, LEVEL_REACH_T3, 0.5)), ("target_r", (1.5, TARGET_R, 3.0))),
}
FAMILY = len(AXES) * (len(fs.CELLS) + 2)
RESULTS = "tasks/walk-forward-tuner-results.md"
TRADES_CSV = "tasks/walk-forward-tuner-trades.csv"
CODE = (*fs.CODE, "scripts/walk_forward_tuner.py")
TRADE_FIELDS = (
    "arm", "series", "fold", "day", "entry_at", "minute", "side", "point", "kind", "net", "control",
)
DIFF_HEADERS = ["arm", "n tuned", "n fixed", "G", "E tuned", "E fixed", "diff", "t", "bar", "pass"]
FOLD_HEADERS = ["fold", "train", "test", "point", "smoothed J", "train n"]

Cell = tuple[int, int]


@dataclass(frozen=True)
class Variant:
    arm: str
    cell: Cell
    upper: int
    params: ArmParams


@dataclass(frozen=True)
class Fold:
    train: tuple[date, ...]
    test: tuple[date, ...]


@dataclass(frozen=True)
class Choice:
    fold: Fold
    cell: Cell
    smoothed: float | None
    trades: int


@dataclass(frozen=True)
class Difference:
    arm: str
    n_tuned: int
    n_fixed: int
    sessions: int
    e_tuned: float | None
    e_fixed: float | None
    diff: float
    t: float
    bar: float | None
    passed: bool


@dataclass(frozen=True)
class ArmResult:
    arm: str
    tuned: list[Trade]
    fixed: list[Trade]
    choices: list[Choice]


@dataclass(frozen=True)
class TunerRun:
    days: tuple[date, ...]
    plan: list[Fold]
    arms: dict[str, ArmResult]


def variants(arm: str) -> list[Variant]:
    """The arm's nine grid points in (i, j) order; (1, 1) is the first screen's frozen point."""
    (name_a, values_a), (name_b, values_b) = AXES[arm]
    grid = []
    for i, a in enumerate(values_a):
        for j, b in enumerate(values_b):
            chosen = {name_a: a, name_b: b}
            upper = chosen.pop("upper", FROZEN_UPPER)
            grid.append(Variant(arm, (i, j), upper, replace(FROZEN, **chosen)))
    return grid


def point_label(arm: str, cell: Cell) -> str:
    (name_a, values_a), (name_b, values_b) = AXES[arm]
    return f"{name_a} {values_a[cell[0]]:.3g}, {name_b} {values_b[cell[1]]:.3g}"


def folds(days: tuple[date, ...]) -> list[Fold]:
    """Anchored: each fold trains on every session before it and tests the next STEP."""
    return [
        Fold(days[:start], days[start : start + STEP]) for start in range(TRAIN, len(days), STEP)
    ]


def objective(trades: list[Trade]) -> float | None:
    """Shrunk mean net R, ``sum / (n + 30)``; None under 10 trades."""
    if len(trades) < MIN_TRAIN_TRADES:
        return None
    return sum(t.net for t in trades) / (len(trades) + SHRINK)


def neighbours(cell: Cell) -> list[Cell]:
    i, j = cell
    steps = ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1))
    return [(a, b) for a, b in steps if 0 <= a < 3 and 0 <= b < 3]


def smoothed(scores: dict[Cell, float | None]) -> dict[Cell, float]:
    """Each point's objective averaged with its grid neighbours', a missing one counting 0."""
    def value(cell: Cell) -> float:
        score = scores.get(cell)
        return 0.0 if score is None else score

    return {cell: fmean([value(n) for n in (cell, *neighbours(cell))]) for cell in scores}


def choose(scores: dict[Cell, float | None]) -> Cell:
    """The eligible point with the highest smoothed objective; ties go nearest the frozen one."""
    live = [cell for cell, score in scores.items() if score is not None]
    if not live:
        return FROZEN_CELL
    smooth = smoothed(scores)
    best = max(smooth[cell] for cell in live)
    tied = [cell for cell in live if smooth[cell] >= best - TIE]
    return min(tied, key=lambda c: (abs(c[0] - 1) + abs(c[1] - 1), c))


def training_trades(raw: list[Trade], fold: Fold, cutoff: datetime) -> list[Trade]:
    """P10 over the fold's training sessions, without any trade still open at ``cutoff``."""
    train = set(fold.train)
    return take_non_overlapping([t for t in raw if t.day in train and t.exit_at < cutoff])


def walk_forward(
    raw: dict[Cell, list[Trade]], plan: list[Fold], tz: ZoneInfo
) -> tuple[list[Trade], list[Choice]]:
    """Each fold's test sessions traded at the point its training chose, P10 over the whole run."""
    chosen: list[Trade] = []
    choices = []
    for fold in plan:
        cutoff = session_start(fold.test[0], tz)
        train = {cell: training_trades(trades, fold, cutoff) for cell, trades in raw.items()}
        scores = {cell: objective(trades) for cell, trades in train.items()}
        cell = choose(scores)
        score = smoothed(scores)[cell] if scores[cell] is not None else None
        choices.append(Choice(fold, cell, score, len(train[cell])))
        test = set(fold.test)
        chosen += [t for t in raw[cell] if t.day in test]
    return take_non_overlapping(chosen), choices


def fixed_series(raw: dict[Cell, list[Trade]], plan: list[Fold]) -> list[Trade]:
    """The frozen point's trades on the out-of-sample sessions, P10 over them."""
    tested = {day for fold in plan for day in fold.test}
    return take_non_overlapping([t for t in raw[FROZEN_CELL] if t.day in tested])


def difference(arm: str, tuned: list[Trade], fixed: list[Trade]) -> Difference:
    """Tuned minus fixed mean net R; its SE clustered by session date by the delta method."""
    g = len({t.day for t in tuned} | {t.day for t in fixed})
    e_tuned = fmean(t.net for t in tuned) if tuned else None
    e_fixed = fmean(t.net for t in fixed) if fixed else None
    diff = t_stat = 0.0
    if e_tuned is not None and e_fixed is not None and g > 1:
        residual: dict[date, float] = defaultdict(float)
        for t in tuned:
            residual[t.day] += (t.net - e_tuned) / len(tuned)
        for t in fixed:
            residual[t.day] -= (t.net - e_fixed) / len(fixed)
        se = sqrt(g / (g - 1) * sum(r * r for r in residual.values()))
        diff = e_tuned - e_fixed
        t_stat = diff / se if se > 1e-12 else 0.0
    enough = all(
        len(series) >= MIN_ROWS and len({t.day for t in series}) >= MIN_SESSIONS
        for series in (tuned, fixed)
    )
    bar = fs.pass_bar(g, FAMILY) if enough else None
    passed = bar is not None and diff > 0 and t_stat >= bar
    return Difference(arm, len(tuned), len(fixed), g, e_tuned, e_fixed, diff, t_stat, bar, passed)


def tune(bars: list[MinuteBar], admitted: list[tuple[date, str]]) -> TunerRun:
    """Every arm walked forward over the discovery sessions, both series with their controls."""
    hours = get_product(PRODUCT).market_hours
    tick = LOCKED_PRODUCT_PARAMS[PRODUCT]["tick"]
    uppers = sorted({v.upper for arm in AXES for v in variants(arm)})
    contexts = {upper: fs.half_contexts(PRODUCT, bars, admitted, HALF, upper) for upper in uppers}
    days = tuple(ctx.session.day for ctx in contexts[FROZEN_UPPER])
    plan = folds(days)
    tested = {day for fold in plan for day in fold.test}
    tapes = tapes_of(bars)
    pool = build_pool([c for c in contexts[FROZEN_UPPER] if c.session.day in tested], tapes)
    results = {}
    for arm in AXES:
        raw = {}
        for variant in variants(arm):
            tuned_contexts = [replace(c, params=variant.params) for c in contexts[variant.upper]]
            raw[variant.cell], _ = fs.scored_trades(arm, tuned_contexts, tapes, hours, PRODUCT)
        tuned, choices = walk_forward(raw, plan, hours.tz)
        tuned, _ = with_controls(tuned, pool, tapes, hours, tick)
        fixed, _ = with_controls(fixed_series(raw, plan), pool, tapes, hours, tick)
        results[arm] = ArmResult(arm, tuned, fixed, choices)
    return TunerRun(days, plan, results)


def c1_results(run: TunerRun) -> tuple[list[fs.CellResult], list[fs.SlotTest]]:
    """The tuned series against its control: the first screen's ten cells and slot test."""
    tested = sum(len(fold.test) for fold in run.plan)
    tuned = {arm: result.tuned for arm, result in run.arms.items()}
    product_run = fs.ProductRun(PRODUCT, tested, tuned, {})
    cells = fs.product_cells(product_run, FAMILY)
    tests = [
        fs.slot_test(r.arm, PRODUCT, tuned[r.arm], FAMILY)
        for r in cells
        if r.cell == "ALL" and r.stats is not None and fs.eligible(r.stats)
    ]
    return cells, tests


def stability(choices: list[Choice]) -> str:
    """How often the chosen point moved, how often it was the frozen one, and the reading."""
    cells = [c.cell for c in choices]
    refits = len(cells) - 1
    moves = sum(a != b for a, b in zip(cells, cells[1:], strict=False))
    frozen = sum(cell == FROZEN_CELL for cell in cells)
    distinct = (len({cell[0] for cell in cells}), len({cell[1] for cell in cells}))
    reading = "unstable: no single parameter set is supported" if moves * 2 > refits else "stable"
    return (
        f"moved at {moves} of {refits} refits; frozen point chosen in {frozen} of {len(cells)} "
        f"folds; distinct values {distinct[0]} and {distinct[1]}; {reading}"
    )


def refusal(done: bool, dirty: list[str]) -> str | None:
    """Why the tuner may not run now, or None."""
    if done:
        return "tuner spent"
    if dirty:
        return "code uncommitted"
    return None


def _span(days: tuple[date, ...]) -> str:
    return f"{days[0].isoformat()} to {days[-1].isoformat()} ({len(days)})"


def _diff_row(d: Difference) -> list[str]:
    numbers = (d.e_tuned, d.e_fixed, d.diff)
    return [
        d.arm, str(d.n_tuned), str(d.n_fixed), str(d.sessions), *(fs._num(v) for v in numbers),
        fs._num(d.t, 2), fs._num(d.bar, 2), fs._yes(d.passed),
    ]


def _fold_rows(arm: str, choices: list[Choice]) -> list[list[str]]:
    return [
        [str(k), _span(c.fold.train), _span(c.fold.test), point_label(arm, c.cell),
         fs._num(c.smoothed, 4), str(c.trades)]
        for k, c in enumerate(choices, 1)
    ]


def report(run: TunerRun, head: str) -> str:
    """The results file (deliverable 5)."""
    cells, tests = c1_results(run)
    diffs = [difference(arm, r.tuned, r.fixed) for arm, r in run.arms.items()]
    eligible_cells = sum(r.stats is not None and fs.eligible(r.stats) for r in cells)
    diffs_run = sum(d.bar is not None for d in diffs)
    expected = fs.chance_expectation(eligible_cells + diffs_run, len(tests), FAMILY)
    passed = sum(x.passed for x in [*cells, *tests, *diffs])
    tested = tuple(day for fold in run.plan for day in fold.test)
    test_rows = [[t.arm, t.product, str(t.n), f"{t.p:.5f}", fs._yes(t.passed)] for t in tests]
    lines = [
        "# Walk-forward tuner results",
        "",
        "Written by `scripts/walk_forward_tuner.py`; every rule is the CONTRACT in "
        "`tasks/walk-forward-tuner-2026-09-26.md`.",
        "",
        f"Code at `{head}`, bars written by {DATA_AS_OF.isoformat()}, {PRODUCT} discovery "
        f"sessions {_span(run.days)}, {len(run.plan)} folds, out-of-sample sessions "
        f"{_span(tested)}. Family {FAMILY}, level {fs.ALPHA / FAMILY:.6f}. Eligible cells "
        f"{eligible_cells}, permutation tests {len(tests)}, difference tests {diffs_run}, tests "
        f"passed {passed}, false passes expected by chance {expected:.3f}.",
        "",
        "## Tuned against its control",
        "",
        table([fs._cell_row(r) for r in cells], fs.CELL_HEADERS),
        "",
        table(test_rows, fs.TEST_HEADERS),
    ]
    for test in tests:
        if test.passed:
            slots = table(fs.slot_rows(test.trades), fs.SLOT_HEADERS)
            lines += ["", f"Slots of {test.arm}:", "", slots]
    runs_rows = [fs._runs_row(PRODUCT, arm, r.tuned) for arm, r in run.arms.items()]
    lines += ["", table(runs_rows, fs.RUNS_HEADERS), "", "## Tuned against fixed", ""]
    lines += [table([_diff_row(d) for d in diffs], DIFF_HEADERS), "", "## Parameter stability"]
    for arm, result in run.arms.items():
        lines += ["", f"{arm}: {stability(result.choices)}.", ""]
        lines.append(table(_fold_rows(arm, result.choices), FOLD_HEADERS))
    return "\n".join(lines) + "\n"


def trades_csv(run: TunerRun) -> str:
    """One row per out-of-sample trade of both series, with its fold and grid point."""
    fold_of = {day: k for k, fold in enumerate(run.plan, 1) for day in fold.test}
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(TRADE_FIELDS)
    for arm, result in run.arms.items():
        for series, trades in (("tuned", result.tuned), ("fixed", result.fixed)):
            for t in trades:
                fold = fold_of[t.day]
                cell = result.choices[fold - 1].cell if series == "tuned" else FROZEN_CELL
                when = (t.day.isoformat(), t.entry_at.isoformat(), t.minute, t.side)
                numbers = (fs._num(t.net, 6), fs._num(t.control, 6))
                point = point_label(arm, cell)
                writer.writerow([arm, series, fold, *when, point, t.kind, *numbers])
    return out.getvalue()


def main() -> None:
    done = (ROOT_DIR / RESULTS).exists()
    reason = refusal(done, fs.git_lines("status", "--porcelain", "--", *CODE))
    if reason is not None:
        raise SystemExit(f"refused: {reason}")
    bars = parse_bars(run_psql(pull_sql(PRODUCT)))
    admitted = admitted_sessions(bars, PRODUCT)
    check_admitted(PRODUCT, admitted)
    run = tune(bars, admitted)
    text = report(run, fs.git_lines("rev-parse", "HEAD")[0])
    (ROOT_DIR / TRADES_CSV).write_text(trades_csv(run), encoding="utf-8", newline="\n")
    (ROOT_DIR / RESULTS).write_text(text, encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main()
```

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

File: `tuner_apply.py`

```python
"""Apply the tuner plan's prefactor edits to one file (plan step 1.1).

Usage: python tuner_apply.py <path>
Each edit's find text must occur exactly once in the file as it stands when the edit is applied;
otherwise nothing is written. Prints the file's new size and git blob id.
"""

import hashlib
import re
import sys
from pathlib import Path

PLAN = Path("tasks/walk-forward-tuner-2026-09-26.md")
EDIT = re.compile(
    r"^Prefactor edit (\d+): `([^`]+)`\n\nFind:\n\n```python\n(.*?)^```\n\n"
    r"Replace with:\n\n```python\n(.*?)^```$",
    re.S | re.M,
)

name = sys.argv[1]
plan = PLAN.read_text(encoding="utf-8")
edits = [(int(n), find, new) for n, path, find, new in EDIT.findall(plan) if path == name]
if not edits:
    raise SystemExit(f"{name}: the plan holds no prefactor edit for this path")
path = Path(name)
text = path.read_bytes().decode("utf-8")
crlf = "\r\n" in text
text = text.replace("\r\n", "\n")
for number, find, new in edits:
    found = text.count(find)
    if found != 1:
        raise SystemExit(f"{name}: edit {number} found {found} times; nothing written")
    text = text.replace(find, new)
data = text.encode("utf-8")
path.write_bytes(data.replace(b"\n", b"\r\n") if crlf else data)
blob = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
print(f"{name} edits {[n for n, _, _ in edits]}, {len(data)} bytes, blob {blob}")
```

File: `tuner_brief.py`

```python
"""Write the implementer's brief for one phase of the tuner (plan step 3.1).

Usage: python tuner_brief.py <phase>
The brief holds the plan's rules and that phase's steps. The code stays in the plan's Blocks
section, which tuner_apply.py and tuner_extract.py copy from.
"""

import sys
from pathlib import Path

PLAN = Path("tasks/walk-forward-tuner-2026-09-26.md")
INTRO = """# Walk-forward tuner, phase {n}: the implementer's brief

This directory is a git worktree on branch `tuner`. Carry out every step below in order, exactly
as written, then stop. The code is in the plan `tasks/walk-forward-tuner-2026-09-26.md`, not in
this brief: the `python tuner_apply.py` and `python tuner_extract.py` lines of the steps copy it.
Do not open the plan and do not type any code.

"""


def section(text, heading):
    start = text.index(heading)
    ends = [i for i in (text.find("\n### ", start + 1), text.find("\n## ", start + 1)) if i != -1]
    return text[start:min(ends)].rstrip("\n") + "\n"


phase = sys.argv[1]
text = PLAN.read_text(encoding="utf-8")
rules = section(text, "### Rules for every implementer phase")
brief = INTRO.format(n=phase) + rules + "\n" + section(text, f"### Phase {phase}:")
out = Path(f"tuner-brief-phase{phase}.md")
out.write_text(brief, encoding="utf-8", newline="\n")
print(f"{out} {len(brief.splitlines())} lines, {brief.count('```text')} command blocks")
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
{"name": "tuned geometry not passed", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_walk_forward_tuner_run.py", "find": "    tuned = () if ctx.params is None else (ctx.params.stop_floor_t3, ctx.params.target_r)\n", "replace": "    tuned = ()\n", "killer": "test_target_r_reaches_the_scored_trades"}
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

- **W1, the database is down** (Premises row 22). Steps 3.2 and 3.8 to 3.9 need it, and starting
  the stack isn't a read-only act, so it's the operator's call (OPEN). A fingerprint that differs
  from the first screen's P2 once it's up is reading E: nothing is scored.
- **W2, the first screen's holdout.** A prefactor merged into `main` before that screen's step 6.8
  would make its holdout refuse `code changed` for good (Premises row 7, Working note 8). The
  Dependency and 3.0 hold the whole plan behind 6.8.
- **W3, the first screen's code will move before this plan starts.** Its review round 1 was
  adjudicated into fixes on 2026-09-26 (Working note 22): they change `scripts/first_screen.py`,
  its tests, and the tape each half reads. 3.0 stops on any id other than row 2's and row 34's,
  and `tuner_apply.py` refuses an edit whose Find text isn't found exactly once, writing nothing.
  So a planner revision (the prefactor edits, their ids, the counts, the mutation table, and the
  tuner's tape to match round 1's cap) comes between round 1 reaching `main` and 3.0 (OPEN 1).
- **W4, the 30-second cap.** The slowest leg command measured 12.6 s (Premises row 30), and the
  first screen saw a file slow down 5.6 times on a saturated host, which would put it past the cap.
  3.1 item 1 dispatches only below 90% CPU, and item 6 runs a killed command from the session.
  The end-to-end file stays with the session (Decision 19).
- **W5, private helpers.** The tuner's report calls the first screen's `_num`, `_yes`, `_cell_row`
  and `_runs_row`, so the two modules are coupled on names that aren't a public interface. Accepted:
  the first screen's code is frozen once its results are committed, and a rename breaks the tuner
  loudly (an `AttributeError` in the report), never silently.
- **W6, the Cline route** hasn't run a leg of this plan; how it behaves on a refused or throttled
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

**Escalation.** A test failing at the baseline (3.0 item 4) is a STOP condition: report and wait.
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
    (OPEN 1).
