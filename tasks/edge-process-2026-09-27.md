# Edge process, revision 1: minimum edge, pooled tests, and a ranking of strategies (plan)

```
STATUS: in progress (plan being written by `opus-planner-xhigh`; the inputs below are decided)
LAST UPDATED: 2026-09-27T11:05:43Z, by the planner: Working notes extended (tuner run, baselines,
  admission, expiry, slippage re-measured); no CONTRACT, Premises, Decisions, Steps or Risks
  section written yet
TOOLS: PowerShell answered 2026-09-27T09:51Z (`git rev-parse HEAD` printed d9f32bcc...), 10:02Z
  (e0208980...), 10:19Z (f7caa9208e7707cd862c5d6199e77d2ec7005306), 10:54Z (7906ed7d...) and
  11:05Z (7bf8a8be5e9c457736f8f0b961ae92f4d8047380); Bash returned empty twice on the same check
  and is not used this run.
DONE: the ruling, `8b6b6e6c`; the answer, the library's edge track, the lesson and this seed,
  `8f05d332`.
NEXT: wait for the second `opus-planner-xhigh` run, dispatched 2026-09-27 after the first died
  on a usage limit at about 11:06Z with only Working notes written. The second continues from
  this file and its notes; the notes' measurement scripts are in the session scratchpad
  (`calibrate.py`, `calibrate_pooled.py`, `power2.py`, `admission_rule.py`,
  `stop_slippage_final.sql`). Report path: this file, edited in place. It reads `main` at the
  commit that logs this re-dispatch. Scope: plan only, no code, no scratch build, nothing
  under `src/`, `scripts/`, `tests/`, `config/` or `skills/`, and no edit to the walk-forward
  tuner's or the confirmation round's files. Check it left something:
  `Select-String -Path tasks/edge-process-2026-09-27.md -Pattern '^STATUS:'` reads `complete`,
  and `git status --short tasks/` shows no other file changed. When it returns: write out its
  answer, report, and stop; implementation waits for a go in words (2026-09-22).
DECIDED: see "Decided inputs".
OPEN: none yet.
```

## Request

The operator, 2026-09-27, after the first screen found no edge and I showed that it could only have
seen an edge of about 0.18 R (F4 on gold) to 0.87 R (A5 on gold):

> i see, ok makes sense. I can get behind that. we can do that minimum edge size adjustment you
> mentioned before

> and any other effective adjustments to our process

> Remember our goal is to find how well a strategy would work given all the best conditions for it
> to work - and deciding which ones are the most viable or profitable

Register: `tasks/operator-rulings.md`, "2026-09-27, an edge screen states its minimum edge first".

## Decided inputs

Each is my recommendation taken by the operator (D298), except where marked the operator's own.

1. **Minimum edge.** A screen names the smallest net edge per trade worth finding before it runs:
   **+0.1 R net a trade** (my reading of the figure discussed; the operator didn't state a number),
   at **80% power**. A power gate runs before any outcome is scored: count the setup's firings
   (outcome-free), and compute the smallest edge the sample can see; a setup that can't see +0.1 R
   isn't screened on its own.
2. **Pool the three products** into one test per setup, in R, with standard errors clustered by
   session date; each product's numbers are reported, not tested.
3. **A smaller test family.** Only the timing buckets eligible on outcome-free counts, fixed before
   scoring, count in the multiple-comparison bar. **This amends the 2026-09-24 timing ruling's
   "every bucket counts in the comparisons the chance expectation and the edge bar are computed
   from"** (`AGENTS.md`, "Edge measurements carry a timing component"). The rest of that ruling
   stands: buckets named before any number, exchange-clock slots, the slot permutation as one
   question first, a minimum rows per slot, clustering by session date, no re-slicing a frozen
   confirmation.
4. **Forward accrual with looks.** A setup short of its sample keeps collecting sessions, scored at
   pre-registered looks with the error rate spent across them, as the confirmation round does at 16
   and 32 sessions.
5. **Stop slippage is measured and charged.** Net R today is gross minus a two-tick round trip
   (first-screen P8); a stop exits at market. The slippage is measured from the stored tape and
   charged in net R, not invented.
6. **One reusable harness.** New setups plug into `scripts/first_screen.py` (or its successor) as a
   detector plus a one-page pre-registration card, not a new plan of thousands of lines each.
7. **The output is a ranking** (the operator's own words, the third quote). Every screened strategy
   gets its estimated edge under the conditions that suit it best, with an interval, and the
   strategies are ranked by how viable and profitable they are. My reading: the best conditions are
   searched on one stretch of sessions and scored on sessions the search never saw (round two had 15
   discovery passes and 0 in its holdout, `tasks/state-expectancy-results.md`); profitability ranks
   by **net R a session** (edge per trade times trades a session); **viable** means the unseen-data
   edge clears +0.1 R. The significance bar decides what is confirmed; it doesn't replace the ranking.

## What exists to build on

- `scripts/first_screen.py` and its plan `tasks/first-screen-2026-09-25.md` (P8 to P15 are the
  scoring, control, cell, permutation and holdout rules), results `tasks/first-screen-results.md`,
  ledger 8.72.
- The walk-forward tuner, **another session's work**: `tasks/walk-forward-tuner-2026-09-26.md`,
  branch `tuner`, row 15 of `tasks/priority-order-2026-09-25.md`. It searches the four arms'
  parameters walk-forward on gold's discovery sessions. It is the nearest existing "best conditions"
  machinery; read it, build on it, and don't edit its files.
- The confirmation round, `tasks/edge-confirmation-2026-09-23.md`: frozen, waiting on its first
  Cline leg. Its looks at 16 and 32 sessions are the model for decision 4. Don't edit it.
- The strategy library, `docs/strategy-library.md` and `docs/strategy-library/<id>.md`: every
  strategy's definition, data tier and start date, and the parameters a screen must still fix.

## Working notes

Findings as they land, each with its source. Revisions of `main` cited: `d9f32bcc` (run start) and
`e0208980` (10:02Z; the 5 commits between touch nothing under `scripts/` and not this file). Tuner
code is cited against `tuner` at `2dc0367f`.

- **Shell.** PowerShell answers; Bash returned empty on `git rev-parse HEAD` twice. PowerShell 5.1
  has no `Get-Date -AsUTC`; the stamp is `(Get-Date).ToUniversalTime()`.
- **The harness today** is five modules on `main`: `scripts/first_screen.py` (570 lines: cells,
  family, bar, permutation, runs, holdout gate, report), `first_screen_data.py` (272: the pull,
  admitted sessions, the split), `first_screen_features.py` (263: sessions, features, norms,
  slots), `first_screen_arms.py` (266: `Firing`, `Context`, `DETECTORS`), and
  `first_screen_scoring.py` (255: entry, geometry, the bracket race, `net_r`, P10, controls). Tests:
  `tests/scripts/test_first_screen_{data,features,arms,scoring,stats}.py`.
- **The family is a module constant**: `FAMILY = 4 * 3 * (10 + 1) = 132` in `first_screen.py`
  (4 arms, 3 products, 10 cells plus the slot test). The bar is `t.isf(0.05 / family, G - 1)`,
  one-sided, and the t is CR1-scaled `z * sqrt((G - 1) / G)`.
- **The cost insertion point** is `net_r(gross, tick, d)` in `first_screen_scoring.py`, which
  subtracts `COST_TICKS * tick / d` with `COST_TICKS = 2` imported from
  `scripts/score_state_expectancy.py`. A stop scores -1 gross before cost.
- **The tuner's seams are on branch `tuner`, not `main`**: `ArmParams`, `Context.params`,
  `GIVE_BACK_PARTS`, `norms_for(window, upper)`, `geometry(..., floor_t3, target_r)`,
  `half_tape`, `half_contexts(..., upper)`, `scored_trades`. Diff `main..tuner`: 7 files, +974
  and -30. Its tuner module `scripts/walk_forward_tuner.py` exists only on `tuner`.
- **The tuner's design** (`tasks/walk-forward-tuner-2026-09-26.md`, frozen 2026-09-27): GC
  discovery only (64 sessions), anchored folds train 20 step 5 (9 folds, 44 out-of-sample sessions
  from 2026-06-01), a 3x3 grid per arm around the frozen values, objective `sum(net) / (n + 30)`
  with n >= 10 and neighbour smoothing, family 48, bar 3.276 at 44 sessions. Its Decision 25
  reserves the first screen's GC holdout (31 sessions) as the confirmation set for its candidates.
- **The first screen's split** (P6): GC 64 discovery / 31 holdout, ES 28 / 13, NQ 28 / 14. Its
  holdout is unspent. Discovery result: 0 of 25 eligible cells passed at family 132.
- **The confirmation round's looks** (`tasks/edge-confirmation-2026-09-23.md`, frozen): 16 and 32
  complete sessions, Bonferroni over candidates x looks (`t.isf(0.05 / 30, sessions - 1)` for 15
  candidates and 2 looks), look L reads the first L sessions, no verdict at look 1 beyond retiring,
  results in `tasks/edge-confirmation-results.md` one dated section per run.
- **The timing ruling's bullet** is `AGENTS.md:52`, one line. The clause being amended reads
  "every bucket counts in the comparisons the chance expectation and the edge bar are computed
  from".
- **Market hours**: all three products use `tz=America/New_York` and `cash_session=(09:30, 16:00)`
  (`src/booksmart/products/{gc,es,nq}.py`); ES and NQ carry an `extra_breaks` 16:15 to 16:30.
- **The tuner's refusal gate** (`tuner:scripts/walk_forward_tuner.py:304-310`) refuses only when its
  results file exists or its CODE is uncommitted; it holds no code hash. Its CODE is
  `(*fs.CODE, "scripts/walk_forward_tuner.py")` (`:76`). It calls `fs.half_tape`,
  `fs.half_contexts`, `fs.scored_trades`, `with_controls(tuned, pool, tapes, hours, tick)`,
  `take_non_overlapping`, `build_pool`, `tapes_of` (`:251-273`). So any change this plan makes to
  those functions must keep every existing call's result identical, or the tuner's frozen P8 moves
  under it before it runs. The tuner has not run: `tasks/walk-forward-tuner-results.md` doesn't
  exist (Glob, 10:05Z).
- **Stop exits today** (`scripts/first_screen_scoring.py:138-158`): `bracket` scores STOP and
  AMBIGUOUS at exactly -1 with `exit_at = score.stop_hit_at`, the stop bar's stamp; `net_r`
  subtracts two ticks for every exit kind. `control_r` (`:228-243`) calls `net_r` too, so a
  slippage charge that skipped the controls would bias `tc` towards the setup.
- **Stored tape for slippage.** Tables: `public.trades` (ts, instrument, price, volume, side,
  aggressor_raw, trade_id, source), `public.bbo_quotes` (ts, bid, ask, sizes), `public.mbp_snapshots`
  (one chunk, 07-08 only). Retention: `trades` 730 days, `bbo_quotes` 90 days (so it starts
  dropping July in October). Live prints (`source = 'live'`) exist for GC from 2026-06-15 and for ES
  and NQ from 2026-07-19; August coverage is about 20,100 minutes over 25 days per product, about
  800 of a session's 1,380 minutes. `backfill_vp` rows carry no aggressor (09-16: 0 of 2,516 ES).
  `bbo_quotes` is rejected as the source: it drops at 90 days and starts 07-08, so a measurement on it
  couldn't be rerun.
- **Slippage measured** (the stamp first written here, "10:30Z to 10:45Z", was typed, not pasted,
  and is wrong: the query ran on 2026-09-27 before 10:41Z, and its text was never recorded, so it
  can't be rerun). **Superseded** by "Slippage re-measured" below, whose query is in Decision S.
  The original note follows unchanged. Event: a minute of the day's
  highest-volume contract whose high trades at least a tick above the highest high of the 60 bars
  before it (a buy stop there), or the mirror for lows, where those 60 bars span exactly 60 minutes
  and the minute opened inside the stop. Fill: the first live print at or through the stop inside
  that minute. Result, 2026-06-15 to the 2026-09-24 session, bars written by 2026-09-25 16:00Z: GC
  0.661 ticks mean (6,388 measured of 9,920 events, 70 days, p90 2, p99 6, max 57); ES 0.052 (4,585
  of 9,897, 55 days, p90 0, p99 1.2, max 13); NQ 1.141 (5,754 of 12,231, 55 days, p90 3, p99 11,
  max 109). Query time 26.5 s.
- **Gaps are a separate and much larger cost.** The same events where the bar OPENED past the stop,
  or where the 60 bars before it weren't one continuous hour (a reopen or a hole), measured with
  the unfrozen window: GC 15.65 ticks mean (157 measured), ES 13.95 (38), NQ 51.78 (86), max 1,534
  ticks on NQ. A P8 window runs across the daily break (`forward_window` cuts only on more than 15
  OPEN minutes without a bar, `first_screen_scoring.py:117-135`), so a held trade can gap through
  its stop at the reopen. The gap is on the minute bar itself (the stop bar's open), so it's
  charged per trade from bars and needs no tape.

Notes from 10:41Z on, against `main` as it moved: `1dc03056` (10:54Z) and `7bf8a8be` (11:04Z).

- **The tuner merged, ran and closed while this plan was being written.** Branch `tuner` is gone
  (`git log tuner` fails, 10:54Z); the merge is `021ccab2`, the run `acdcf82a`, the result in the
  library's ledger `f8d06ee1`, the plan closed `7bf8a8be`. `git diff --stat 2dc0367f 1dc03056 --
  scripts/ tests/scripts/` shows only `walk_forward_tuner.py` (1 line) and its two test files, so
  every tuner citation above holds on `main`; `git diff --stat acdcf82a HEAD -- scripts tests` is
  empty at 11:04Z. Its result: 0 of 15 eligible tests pass on 44 out-of-sample GC sessions
  (2026-06-01 to 2026-08-10); A5 tuned has E net +0.231 on 60 trades over 35 sessions, t0 1.04
  (`tasks/walk-forward-tuner-results.md:41`). Its trades file holds 558 rows, 274 of them tuned.
- **The dependency gate is met.** The results and trades files are tracked (`git ls-files`, 11:04Z).
- **Baseline counts on `1dc03056`** (10:55Z): `test_first_screen_{data,features,arms,scoring}.py`
  102 passed in 4.86 s, `test_first_screen_stats.py` 53 in 5.43 s, `test_walk_forward_tuner.py`
  36 in 2.06 s, `test_walk_forward_tuner_run.py` 12 in 8.16 s.
- **The first screen's holdout already refuses `code changed`** (the tuner's plan, W2): its
  prefactor `a39eafae` changed `first_screen.py` after the discovery commit `9bc7fa1e`. So a second
  prefactor to those files costs that holdout nothing it hasn't already lost; the tuner's Decision
  25 keeps it for a later plan with its own code.
- **The four scripts this plan needs from the first screen, on `main`**:
  `first_screen_data.py:120` `pull_sql(product)` hard-codes `WINDOW_START[product]`, `PULL_END` and
  `DATA_AS_OF`; `:199` `admitted_sessions(bars, product)` hard-codes `WINDOW_START`, `END_DATE`, the
  whole-window median and the `EXPIRY_WEEK` constant; `first_screen_scoring.py:131`
  `forward_window` and `:167` `race` read `PULL_END`; `first_screen.py:177` `half_contexts` builds
  every admitted session's Context and keeps a half's days. `score_firing` (`:175`) and `control_r`
  (`:235`) read neither a card's point nor a stop charge.
- **Pooled calibration** (`calibrate_pooled.py`, 48.8 s, the first screen's discovery trades, each
  arm's three products pooled and clustered by date): F4 n 483, G 79, 27 dates with two or more
  products, iid sd 0.863, clustered sd 0.797, design effect 0.85, eff/sqrt(mean T) 0.885; A4 n 189,
  G 70, design effect 0.96, 0.929; A5 n 136, G 51, design effect 1.19, 1.073. F1 pooled n 8.
- **Per-product calibration** (`calibrate.py`, 89.0 s): over the 9 product cells with n >= 30,
  eff/sqrt(mean T) runs 0.745 (F4 NQ) to 1.198 (A5 GC); with the 3 pooled cells, 12 cells, the
  same range. The stop charge per trade (slip at the lost figures plus gaps) runs 0.0010 R (F4 ES)
  to 0.0172 R (F4 NQ, one gap of 1.727 R). The worst-case (240-minute hold) count is 63% to 90% of
  the realized P10 count over the 9 product cells with n >= 30 (lowest F4 GC, 165 of 263; highest
  A5 GC, 46 of 51; `calibrate.out` lines 5 to 37). An earlier figure of "62 to 87%" in my own
  summary was wrong.
- **Power arithmetic** (`power2.py`): n_req at sd = 1.2 sqrt(T), 6 trades a date, df iterated; at
  T 2.0, family 8, 12, 16 and 24 need 3,230, 3,507, 3,704 and 3,980; at T 0.8, 1,303, 1,415, 1,494
  and 1,606. At kappa 1.0 and T 2.0: 2,248, 2,442 and 2,579 at family 8, 12 and 16. Retiring at
  look 1 when E net <= 0 at n_req/2 retires a true +0.1 R edge with probability 0.0068 at family 12.
  Family 12 against 16 changes n_req by a factor 1.056.
- **Admission for a growing window** (`admission_rule.py`, 15.4 s). The first screen's whole-window
  median, cut at 2026-06-30, admits ES 2026-06-12, which the full window drops: a date's admission
  moves as later dates arrive. A causal median (the 20 dates before) adds ES 06-05 and 06-09 to
  06-12 and NQ 06-05 and 06-08 to 06-12 against P5 (back-month days before the June roll, judged
  against equally thin days). Rejected both; Decision D5 freezes the median at registration.
- **The expiry week from the calendar.** `get_product(p).calendar` is the product's
  `ContractCalendar` (`src/booksmart/products/base.py:664`), and `contract_for_symbol(symbol, *,
  as_of)` (`src/booksmart/core/contract_calendar.py:355`) returns a `FuturesContract` whose field is
  `expiry_date` (`:50`). "The front contract's `expiry_date` falls in the Monday-to-Friday week
  holding the date" drops 0 of P5's 61 ES and 62 NQ dates and, with the causal run above, removes
  every 2026-09-14 to 09-18 date as the constant does. On GC it would drop 3 dates (its calendar
  expiries are late in the month before delivery), so it applies to ES and NQ only.
- **Slippage re-measured** (11:02Z, 26.0 s, the query in Decision S, bars written by 2026-09-25
  16:00Z, trading dates 2026-06-15 to 2026-09-24). The restatement reproduces the lost query's
  measured counts exactly (GC 6,388, ES 4,585, NQ 5,754) and its maxima (57, 13, 109 ticks) with the
  fill taken as the worst live print at the trigger print's timestamp. Three fills compared (11:01Z,
  39.3 s): the trigger print itself, GC 0.399, ES 0.023, NQ 0.623 ticks mean; the worst print at
  the trigger timestamp, 0.720, 0.059, 1.234; the first print after it, 0.423, 0.023, 0.909.
  Events: GC 9,942, ES 9,910, NQ 12,250. The worst print at the trigger timestamp is chosen
  (Decision D8).
- **`scripts/` has no `__init__.py`** (`Test-Path`, 11:03Z): it imports as a namespace package from
  the repo root, as `from scripts import first_screen` does today. Python is 3.12.10, so `tomllib`
  is in the standard library.
