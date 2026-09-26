# Walk-forward tuner for the first screen's arms (plan)

```
STATUS: planning; no code may start (plan hold of 2026-09-22)
LAST UPDATED: 2026-09-26T18:02:26Z, file created with the request and the brief; planner dispatched
DONE: none
NEXT: opus-planner writes the plan into this file below the Brief, reading main at the commit that
  created this file (its parent is a04532e9, where tasks/first-screen-2026-09-25.md is complete).
  Scope: plan only, per the Brief. Check it left something: `git log --oneline -3 --
  tasks/walk-forward-tuner-2026-09-26.md` and this STATUS block (the planner updates it from its
  first step). When it returns: commit the plan path-scoped, then stop; no review, brief or build
  without a go in words.
DECIDED: see the Brief's "Decided before planning"
OPEN: everything under "Questions the plan locks"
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
