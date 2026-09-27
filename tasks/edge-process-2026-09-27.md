# Edge process, revision 1: minimum edge, pooled tests, and a ranking of strategies (plan)

```
STATUS: in progress (second `opus-planner-xhigh` run, continuing from the Working notes; the
  inputs below are decided)
LAST UPDATED: 2026-09-27T17:52:20Z, second run; on disk: CONTRACT (FROZEN placeholder; deliverable
  1 now states the None defaults), Premises (rows 1 to 45 and N1 to N7), Decisions (S, D1 to D15;
  D6 states the None defaults), Steps 1 to 3 with their rules, Step 4a (edge_search); Steps 4b,
  4c, 5, 6 and Risks not written yet
TOOLS: first run: PowerShell answered 2026-09-27T09:51Z (`git rev-parse HEAD` printed d9f32bcc...),
  10:02Z (e0208980...), 10:19Z (f7caa9208e7707cd862c5d6199e77d2ec7005306), 10:54Z (7906ed7d...)
  and 11:05Z (7bf8a8be5e9c457736f8f0b961ae92f4d8047380); Bash returned empty twice. Second run:
  Bash returned empty on `git rev-parse HEAD` at 14:02Z; PowerShell printed
  36176b8a5a1d42f06a1b23ede3236ae65db81c25 at 14:02:59Z and is the shell used.
DONE: the ruling, `8b6b6e6c`; the answer, the library's edge track, the lesson and this seed,
  `8f05d332`.
NEXT: wait for the third `opus-planner-xhigh` run, dispatched 2026-09-27 about 19:10Z. The first
  died on a usage limit at about 11:06Z (Working notes only); the second at about 18:05Z, after
  Step 4a. The third writes Steps 4b, 4c, 5 and 6, Risks, the 458-session OPEN item and the
  closing Working notes. The measurement scripts and their outputs are tracked in
  `tasks/edge-process-2026-09-27/` (copied from the session scratchpad, unused imports removed
  and B023 marked; outputs unchanged). Report path: this file, edited in place. It reads `main`
  at the commit that logs this re-dispatch. Scope: plan only, no code, no scratch build, nothing
  under `src/`, `scripts/`, `tests/`, `config/` or `skills/`, and no edit to the walk-forward
  tuner's or the confirmation round's files. Check it left something:
  `Select-String -Path tasks/edge-process-2026-09-27.md -Pattern '^STATUS:'` reads `complete`,
  and `git status --short tasks/` shows no other file changed. When it returns: write out its
  answer, report, and stop; implementation waits for a go in words (2026-09-22).
DECIDED: see "Decided inputs"; Decisions S and D1 to D15 are written below and locked for this run.
OPEN: writing Step 4b (edge_report) and 4c (edge_screen), then Steps 5 and 6, Risks, the
  second run's later Working notes, then vale.
```

## CONTRACT

**FROZEN:** YYYY-MM-DD

**Deliverables.**

1. **Prefactor** (Step 1, one commit, no test file): `segment_sql` and `pull_sql` delegating to it;
   `admitted_sessions(..., end=None)`, where None means `END_DATE`; `sized_entry` and
   `score_firing` using it; `fs.contexts_for` and `half_contexts` delegating to it;
   `fs.scored_trades(..., detect=None)`; `wf.variants` and `wf.point_label` taking `axes=None`;
   `wf.folds(..., first=None)`, where None means `TRAIN`. Every new parameter that stands for a
   module constant defaults to None and is resolved in the body, because tests monkeypatch those
   constants.
2. **Admission for a growing window** (Step 2a): ES's and NQ's expiry week from the contract
   calendar, the volume median frozen over trading dates up to `END_DATE`, `EXPIRY_WEEK` deleted.
3. **Scoring keywords** (Step 2b): `pull_end` and `slip_ticks` through `forward_window`, `race`,
   `score_firing`, `control_r`, `with_controls` and `fs.scored_trades`; a STOP or AMBIGUOUS exit
   charged the slippage constant plus the stop bar's gap when `slip_ticks` is given.
4. **`scripts/edge_card.py` and `scripts/edge_power.py`** with their tests (Step 3).
5. **`scripts/edge_search.py`, `scripts/edge_report.py` and `scripts/edge_screen.py`** with their
   tests (Step 4).
6. **Batch 1 registered** (Step 5, the caller): the library's section 11 row, the four cards
   `tasks/edge-cards/{F1,F4,A4,A5}.toml`, and the files `register` writes.
7. **Records** (Step 6): the library's edge row and Changes bullet, ledger 8.75, the rulings
   register's two destinations; `AGENTS.md:52` only on the operator's go in words.

**Checks that decide done.** Each is yes or no.

- C1. The prefactor commit's `git diff --stat HEAD~1 HEAD -- tests/` prints nothing, and the seven
  baseline files pass at exactly their baseline counts on it (data 15, features 31, arms 29,
  scoring 27, stats 53, tuner 36, tuner run 12).
- C2. The repro script (Step 1.8) prints `tuner trades identical: True` and `first-screen
  discovery cells identical: True` on the prefactor commit, and again on the last Step 2 commit.
- C3. Each red commit's named test fails on that commit with the failure the step names, and passes
  on the green commit after it.
- C4. Each mutation a step names makes its named test fail, and the file is restored afterwards
  (`git diff --stat` empty for that file).
- C5. On the last Step 4 commit: `PYTHONPATH=src python -m pytest tests -q` reports no failure and
  no error; `python -m ruff check --no-cache src scripts tests` prints `All checks passed!`.
- C6. `python scripts/edge_screen.py register batch-1 F1 F4 A4 A5` exits 0, and afterwards
  `tasks/edge-registry.csv` holds four rows of batch `batch-1`, each `status` `screened` or
  `parked`, and `tasks/edge-pulls.csv` three rows of segment 0 whose `sha256` equals the SHA-256 of
  the matching uncompressed file under `data/edge-segments/`.
- C7. Running the same `register` line a second time exits non-zero with `refused: batch exists`.
- C8. `git diff --stat <base> HEAD -- src config skills alembic frontend services deploy` prints
  nothing, where `<base>` is the commit before Step 1.
- C9. `git diff --stat <base> HEAD -- tasks/walk-forward-tuner-2026-09-26.md
  tasks/walk-forward-tuner-results.md tasks/walk-forward-tuner-trades.csv
  tasks/edge-confirmation-2026-09-23.md` prints nothing.
- C10. `python scripts/vale_changed.py` reports no alert on a line this task added.

**Anti-goals.**

- No slippage charge on a target or timeout exit.
- No edit to the tuner's plan, results or trades files, or to the confirmation round's plan.
- No deletion of the first screen's or the tuner's drivers (`main` in `first_screen.py` and
  `walk_forward_tuner.py`), and no change to any result either one reproduces.
- No product-level significance test; products are reported, not tested.
- No outcome scored for a parked card, and no outcome figure between looks.
- No new detector; batch 1 is the four that exist.
- Nothing under `src/`, `config/`, `skills/`, `alembic/`, `frontend/`, `services/` or `deploy/`,
  and no write to the database.
- No edit to `AGENTS.md` without the operator's go in words.
- No new package: `tomllib`, `gzip`, `hashlib` and `csv` are standard library, and `scipy` is
  already imported by the first screen.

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

## Premises

Every row was established by this run (the second `opus-planner-xhigh` run) on 2026-09-27, against
`main` between `42a94967` and `c6f29970`; a stamp is UTC. A scratch script named here is in the
session scratchpad, reads only, and its method is in Working notes. Line numbers are against
`4aadebb3`, and row 45 shows they are unchanged at `c6f29970`.

| # | claim | label | evidence | when |
|---|---|---|---|---|
| 1 | Stop slippage, the worst live print at the trigger print's timestamp, means GC 0.720, ES 0.059, NQ 1.234 ticks over 6,388, 4,585 and 5,754 measured events (trading dates 2026-06-15 to 09-24) | measured | Decision S's query, 14:38:27Z, 28.4 s; rerun inside `stop_slippage_fills.sql` at 16:31:31Z, 47.3 s: `GC 9942 6388 0.399 0.720 0.423`, `ES 9910 4585 0.023 0.059 0.023`, `NQ 12250 5754 0.623 1.234 0.909` (events, measured, trigger, worst, next) | 2026-09-27 |
| 2 | Of the three fills, the worst print at the trigger timestamp is the largest mean on every product | measured | row 1's rerun: 0.720 > 0.423 > 0.399 (GC), 0.059 > 0.023 (ES), 1.234 > 0.909 > 0.623 (NQ) | 2026-09-27 |
| 3 | `public.bbo_quotes` drops rows after 90 days and starts 2026-07-08; `public.trades` keeps 730 days; live prints start GC 2026-06-15, ES and NQ 2026-07-19 | measured | `retention_check.sql`, 16:32Z: `bbo_quotes policy_retention drop_after 90 days`, `trades ... 730 days`; `bbo_first 2026-07-08 12:21:48`; `first_live ES 2026-07-19 23:09, GC 2026-06-15 13:27, NQ 2026-07-19 23:09` | 2026-09-27 |
| 4 | `public.minute_bars` has no retention policy; its only job is compression after 14 days, and 30 of its 33 chunks are compressed | measured | `history_mutability.sql`, 16:22:26Z: `minute_bars policy_compression {"compress_after": "14 days"}`; `chunks 33, compressed 30`; the retention list in row 3 has no `minute_bars` | 2026-09-27 |
| 5 | The bar store's upsert overwrites a stored bar's prices, volumes and source on a key conflict and never touches `created_at` | mechanism | `src/booksmart/feeds/bars/repository.py:66` (`created_at` default at insert), `:70-81` (`_UPSERT_COLUMNS`, no `created_at`), `:166-168` (`on_conflict_do_update(index_elements=["timestamp", "instrument"], set_=...)`) | 2026-09-27 |
| 6 | Three writers go through that upsert: the history backfill, the backfill script and the live bar feed | mechanism | `src/booksmart/backfill/orchestrator.py:566`, `scripts/backfill_minute_bars.py:617`, `src/booksmart/feeds/bars/feed.py:198` and `:233` (`upsert_many`) | 2026-09-27 |
| 7 | So a pull filtered on `created_at <= as_of` fixes which rows it returns and not the values in them | mechanism | inference from rows 5 and 6; `track_commit_timestamp` is `off` (16:22:26Z), so no other column records a rewrite | 2026-09-27 |
| 8 | Segment 0 is 415,561 rows (GC 201,456, ES 107,724, NQ 106,381), 32.7 MB as text and 6.2 MB gzip-compressed; two pulls a product returned identical text | measured | `segment_store.py`, 16:22:38Z to 16:22:57Z, 17.6 s: `GC rows 201456 bytes 15424090 gzip 2867504 same True`, `ES 107724 8496203 1559803 True`, `NQ 106381 8738139 1805920 True` | 2026-09-27 |
| 9 | `data/` is ignored by git, so `data/edge-segments/` is untracked with no `.gitignore` edit | measured | `git check-ignore -v data/edge-segments/segment-0-GC.csv.gz`, 16:22:27Z: `.gitignore:48:data/` | 2026-09-27 |
| 10 | No compose file mounts the repo's `data/` directory | measured | `Select-String -Path docker-compose*.yml, deploy\*.yml -Pattern '\./data\|/data:'`, 16:37:00Z: `hits: 0`; the control, the same search for `\./config:`, 16:37:10Z: `control hits: 8`; `data/` holds `logs, recordings` | 2026-09-27 |
| 11 | The sd constant `eff sd / sqrt(mean reach / d)` runs 0.745 to 1.198 for net and 0.740 to 1.242 for net minus control over the 12 cells with n >= 30 | measured | `calibrate_ctrl.out` (14:14:44Z, 49.6 s): largest `A5 GC net-ctrl/sqrtT 1.242`, smallest `F4 NQ net/sqrtT 0.745`, `A4 ES net-ctrl/sqrtT 0.740` | 2026-09-27 |
| 12 | Pooling the three products changes the clustered sd by a design effect of 0.85 (F4), 0.96 (A4) and 1.19 (A5) | measured | `calibrate_pooled.out` (15:57:40Z, 43.3 s): `F4 pooled ... design effect 0.85`, `A4 ... 0.96`, `A5 ... 1.19` | 2026-09-27 |
| 13 | The worst-case count (a 240-minute hold) ran 63% to 90% of the realized P10 count on the 9 product cells with n >= 30 | measured | `calibrate.out` (14:40:05Z): lowest `F4 GC worst-case 165 ... kept 263`, highest `A5 GC worst-case 46 ... kept 51` | 2026-09-27 |
| 14 | The worst-case count exceeds the realized P10 count only through firings the race drops | mechanism | P10 takes a trade when it enters after the last taken trade's exit (`scripts/first_screen_scoring.py:213`); every realized exit is before entry plus 240 minutes (`:135-137`); a greedy pass over intervals each inside its worst-case interval takes at least as many | 2026-09-27 |
| 15 | n_req at family 8, T 2.0, df 236 is 3,609 trades; at family 44 it is 4,904 (x1.359) | measured | `d3_family.py`, rerun 16:37:00Z: `T 2.0: F8 3609, F24 4444, F44 4904 ratio 44/8 1.359` | 2026-09-27 |
| 16 | The 0.1 / 0.9 two-look split needs x1.022 the trades of one look at family 8; an equal split x1.147; O'Brien-Fleming x1.003 with a look-1 bar of 3.539 against 3.227 | measured | `plan_arith.out` (14:36:03Z), section A, line `F  8` | 2026-09-27 |
| 17 | Retiring at look 1 when E net <= 0 at half of n_req retires a true +0.1 R edge with probability 0.0085 at family 8 | measured | `plan_arith.out` section B: `F  8: 0.0085` (normal approximation) | 2026-09-27 |
| 18 | Batch 1's projection to 2027-09-24 at kappa 1.25 and family 8: F1 50 against 2,976 (MDE 0.775 R), F4 1,771 against 1,369 (0.088 R), A4 873 against 3,604 (0.203 R), A5 659 against 3,604 (0.234 R) | measured | `plan_arith.out` section C; admission rates GC 0.650, ES 0.526, NQ 0.534 a calendar day | 2026-09-27 |
| 19 | The expected gate screens F4 and parks F1, A4 and A5 | observed | an inference from row 18's projection on the discovery rates; the harness computes the gate from counted firings, so the real gate can differ | 2026-09-27 |
| 20 | P5's admission with `EXPIRY_WEEK` replaced by the calendar week rule admits GC 115, ES 61, NQ 62 dates, each list identical to P5 | measured | `admission_calendar.out` (14:23:16Z, 6.9 s): `GC: P5 115, calendar-week rule 115, identical True` and the same for ES 61 and NQ 62 | 2026-09-27 |
| 21 | The calendar rule applied to GC would drop 2026-05-26, 07-27 and 07-28 from P5 | measured | `admission_calendar_gc.out` (14:36:00Z): `2026-05-26 GCM6 (expiry 2026-05-27)`, `2026-07-27 GCQ6 (expiry 2026-07-29)`, `2026-07-28 GCQ6` | 2026-09-27 |
| 22 | A whole-window median cut at 2026-06-30 flips ES 2026-06-12; a causal 20-date median adds ES 06-05, 06-09 to 06-12 and NQ 06-05, 06-08 to 06-12 | measured | `admission_rule.out` (14:39:09Z, 12.6 s) | 2026-09-27 |
| 23 | Calendar expiries: ESU6 2026-09-18, ESZ6 2026-12-18, NQZ6 2026-12-18, ESH7 2027-03-19, ESM7 2027-06-17, GCZ6 2026-11-25 | measured | `python -c` over `get_product(p).calendar.contract_for_symbol(s, as_of=d).expiry_date`, 16:24:27Z | 2026-09-27 |
| 24 | `contract_for_symbol` takes `(symbol, *, as_of: date)` and returns the contract whose `expiry_date` the rule reads | mechanism | `src/booksmart/core/contract_calendar.py:355-388` | 2026-09-27 |
| 25 | `EXPIRY_WEEK` is read only at `scripts/first_screen_data.py:214` and defined at `:34-37`; no test names it | measured | `Grep` of `src/`, `scripts/`, `tests/` for `EXPIRY_WEEK`, 16:36Z: `scripts\first_screen_data.py:34` and `:214` only | 2026-09-27 |
| 26 | The admission test `tests/scripts/test_first_screen_data.py:114-125` holds under the calendar rule: its 2026-09-15 ESU6 date falls in ESU6's expiry week | mechanism | the test at `:116` and `:123`; row 23's ESU6 expiry 2026-09-18 | 2026-09-27 |
| 27 | Both tracked outputs rebuild identically from `main`: the tuner's trades file (559 lines) and the first screen's discovery cells file (121 lines) | measured | `repro_baseline.py`, 14:43:30Z to 14:47:03Z: `tuner trades CSV identical: True (559 lines made, 559 tracked); 167.0 s`, `first-screen discovery cells CSV identical: True (121 lines ...); 211.2 s` | 2026-09-27 |
| 28 | Baseline file-scoped counts: data 15, features 31, arms 29, scoring 27, stats 53, tuner 36, tuner run 12, every file under 10 s wall | measured | `python -m pytest tests/scripts/<file>.py -q` each, 16:30:48Z to 16:31:24Z: `15 passed in 0.56s` ... `12 passed in 6.81s`; wall 2.7 s to 9.4 s | 2026-09-27 |
| 29 | Outside tests, the functions this plan extends are called only from `scripts/first_screen*.py` and `scripts/walk_forward_tuner.py` | measured | `Grep` over `src/` and `scripts/` for the definitions and calls of `admitted_sessions`, `pull_sql`, `half_contexts`, `scored_trades`, `score_firing`, `control_r`, `with_controls`, `race`, `variants`, `point_label`, `folds`, `forward_window`, 16:36Z: every hit is in those files except `scripts/replay_ledger.py:214` (`def race`) and `src/booksmart/research/episode_outcomes.py:210` (`def forward_window`), which are different functions | 2026-09-27 |
| 30 | The tuner calls `fs.half_tape`, `fs.half_contexts`, `fs.scored_trades`, `build_pool`, `with_controls`, `variants`, `folds` positionally, so a keyword with a default leaves each call's result unchanged | mechanism | `scripts/walk_forward_tuner.py:251-273` | 2026-09-27 |
| 31 | A stop exit is scored -1 at `stop_hit_at`, the first bar touching the stop; a target at `reach / d` at its touch; a timeout at the last bar's close | mechanism | `scripts/first_screen_scoring.py:154-159` | 2026-09-27 |
| 32 | A trade's entry minute is under 1380, the last being 16:59 New York time, and its window ends by entry plus 240 minutes | mechanism | `scripts/first_screen_scoring.py:95` (`min(trigger_end + ENTRY_SLACK + 1, SESSION_MINUTES)`), `:135`; `scripts/first_screen_data.py:39-40` | 2026-09-27 |
| 33 | All three products run on `America/New_York` with the cash session 09:30 to 16:00 | mechanism | `src/booksmart/products/gc.py:56`, `:63`; `es.py:73`, `:80`; `nq.py:71`, `:78` | 2026-09-27 |
| 34 | Pooled trades passed through `cell_stats` are clustered by trading date with no new code | mechanism | `scripts/first_screen.py:289-290` (`CellRow(t.day, ...)`); `scripts/score_state_expectancy.py:274-290` (`sessions = [r.session ...]`, `z_stat(net, sessions)`) | 2026-09-27 |
| 35 | The first screen's detectors are exactly F1, F4, A4 and A5, each `Callable[[Context], list[Firing]]` | mechanism | `scripts/first_screen_arms.py:266-282` | 2026-09-27 |
| 36 | P6's holdout starts GC 2026-08-11, ES 2026-08-28, NQ 2026-08-27 | mechanism | `tests/scripts/test_first_screen_data.py:46-58` asserts `split_sessions` on `FROZEN_ADMITTED` (`scripts/first_screen_data.py:43-76`) | 2026-09-27 |
| 37 | The first screen's holdout has never been scored | measured | `Test-Path tasks/first-screen-cells-holdout.csv`, 16:37:00Z: `False`; `main` writes that file on every holdout run (`scripts/first_screen.py:600`) | 2026-09-27 |
| 38 | The first screen's code has changed since its discovery run, so its holdout already refuses `code changed` | measured | `git log --oneline 9bc7fa1e..HEAD -- scripts/first_screen.py`, 16:37:00Z: `a39eafae refactor(screen): let the tuner pass parameters to the arms`; the gate adds that diff at `scripts/first_screen.py:571` and refuses at `:418` | 2026-09-27 |
| 39 | `scripts/` has no `__init__.py` and Python is 3.12.10 | measured | `Test-Path scripts/__init__.py` `False`, `python --version` `Python 3.12.10`, 16:37:00Z | 2026-09-27 |
| 39a | So `tomllib` is in the standard library, and `from scripts import ...` resolves as a namespace package, as the tuner already does | mechanism | row 39; `scripts/walk_forward_tuner.py` imports `from scripts import first_screen as fs` | 2026-09-27 |
| 40 | The library headings give batch 1's titles: F1 "Extension, pause, turn", F4 "Post-flow give-back of about a third", A4 "The paid-against candle", A5 "Absorbed counter-dip inside a 1h trend" | mechanism | `docs/strategy-library/F1.md:1`, `F4.md:1`, `A4.md:1`, `A5.md:1` | 2026-09-27 |
| 41 | None of the edge harness's state files is tracked yet | measured | `git ls-files tasks/edge-cards tasks/edge-registry.csv tasks/edge-looks.csv tasks/edge-pulls.csv tasks/edge-ranking.md tasks/edge-results.md`, 16:37:00Z: `tracked: 0`; the control, `git ls-files` over three files known to be tracked, returned 3 | 2026-09-27 |
| 42 | The newest stored bar is 2026-09-25 20:59Z and the newest write 2026-09-26 19:39Z | measured | `history_mutability.sql`, 16:22:26Z: `newest_bar 2026-09-25 20:59:00+00`, `newest_write 2026-09-26 19:39:38+00` | 2026-09-27 |
| 43 | The test arithmetic: `n_required(1.0, 2, 100)` 1,292, `(2.0, 8, 236)` 3,609, `(0.5, 4, 150)` 776; `mde(2.0, 8, 236, 900)` 0.20023322283133024 and `(1.0, 2, 100, 400)` 0.17970928393264307; look bars at G 50, F 2: 2.939729818420928 (share 0.1) and 2.05729676899035 (0.9); at G 200, F 8: 3.2741083819932673 and 2.558691458202848; the ratio example 0.08333333333333333 with SE 0.21381672664362017; `t.isf(0.025/3, 40)` 2.498855818693542 | measured | `plan_test_numbers.py`, 16:37:00Z, the printed values above | 2026-09-27 |
| 44 | The library files a card names are tracked and not ignored | measured | `git ls-files docs/strategy-library/F1.md docs/strategy-library/F4.md docs/strategy-library/A4.md docs/strategy-library/A5.md docs/strategy-library.md docs/market-dynamics-ledger.md`, 16:45:30Z: all six listed; `git check-ignore docs/strategy-library/F4.md` exit 1 (not ignored) | 2026-09-27 |
| 45 | No file under `scripts/`, `tests/` or `src/` changed between `4aadebb3` and `c6f29970` | measured | `git diff --stat 4aadebb3 HEAD -- scripts tests src`, 16:51:58Z: empty, exit 0, over 9 commits | 2026-09-27 |

**Reasons for not doing work**, on the same bar:

| # | claim | label | evidence | when |
|---|---|---|---|---|
| N1 | Charging slippage on target and timeout exits isn't needed: P8 fills a target at its level and a timeout at a close, and the two-tick round trip already charges both | mechanism | row 31; `net_r` at `scripts/first_screen_scoring.py:162-164` | 2026-09-27 |
| N2 | Measuring slippage again at each look isn't needed, and would move history: a new constant changes every earlier trade's net R | mechanism | `net_r` enters every `Trade.net` (`scripts/first_screen_scoring.py:204`), which the digest reads (Decision D13) | 2026-09-27 |
| N3 | Bucket-by-weekday filters aren't worth building: the most frequent pair, F4 under ALL, projects 1,771 against 1,369 needed, so a combination would need 77% of ALL's firings in one bucket of one weekday | measured | row 18 (1,369 / 1,771 = 0.773) | 2026-09-27 |
| N4 | A GC expiry-week rule isn't wanted: it would change P5's GC list | measured | row 21 | 2026-09-27 |
| N5 | Tracking segment files in git isn't needed: the tracked SHA-256 detects any change, and segment 0 alone is 6.2 MB | measured | row 8 | 2026-09-27 |
| N6 | The first screen's holdout loses nothing it hasn't lost already when the prefactor touches `first_screen.py` | measured | row 38 | 2026-09-27 |
| N7 | No `Dnnn` row: the harness writes only `tasks/` and the gitignored `data/`, and changes nothing the running system does | mechanism | Steps 1 to 4 touch only `scripts/` and `tests/scripts/`; row 29 | 2026-09-27 |

## Decisions

Each decision names what it rejected, so a later run doesn't propose it again. "Input N" is decided
input N above; "P8" and the like are the first screen's rules (`tasks/first-screen-2026-09-25.md`).
The evidence for every number is a row in Premises.

### Decision S. How stop slippage is measured

**Event.** A minute of the day's front contract (the contract with the most volume on that trading
date) that a buy stop one tick above the highest high of the 60 bars before it would have triggered,
or the mirror for a sell stop below the lowest low. The 60 bars must span exactly 60 minutes, so no
reopen or hole sits inside them, and the minute must open inside the stop, so the event is a stop
being run and not a gap (gaps are Decision D9's). **Fill:** the worst live print (`public.trades`,
`source = 'live'`) at the timestamp of the first live print at or through the stop inside that
minute (Decision D8). **Slippage:** the fill's distance past the stop, in ticks, rounded to a whole
tick. An event with no live print through the stop in its minute is counted and not measured; the
live tape covers GC from 2026-06-15 and ES and NQ from 2026-07-19, and about 800 of a session's
1,380 minutes.

**The query.** Read-only, about 28 s. Save it to a file and pipe it in from PowerShell:
`Get-Content <file> -Raw | docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql
-U booksmart -d booksmart`.

```sql
SET statement_timeout = '300s';
WITH params(product, tick) AS (VALUES ('GC', 0.1::float8), ('ES', 0.25::float8), ('NQ', 0.25::float8)),
bars AS (
  SELECT p.product, p.tick, b.instrument, b."timestamp" AS ts, b.open, b.high, b.low, b.volume,
         ((b."timestamp" AT TIME ZONE 'America/New_York') + interval '6 hours')::date AS tdate
  FROM public.minute_bars b JOIN params p ON left(b.instrument, 2) = p.product
  WHERE b."timestamp" >= '2026-06-14 22:00+00' AND b."timestamp" < '2026-09-25 01:00+00'
    AND b.created_at <= '2026-09-25 16:00+00'
),
front AS (
  SELECT DISTINCT ON (product, tdate) product, tdate, instrument
  FROM (SELECT product, tdate, instrument, sum(volume) AS v FROM bars GROUP BY 1, 2, 3) s
  ORDER BY product, tdate, v DESC, instrument DESC
),
fb AS (
  SELECT b.* FROM bars b JOIN front f USING (product, tdate, instrument)
  WHERE b.tdate BETWEEN '2026-06-15' AND '2026-09-24'
),
w AS (
  SELECT fb.*, max(high) OVER win AS hh, min(low) OVER win AS ll,
         first_value(ts) OVER win AS first_ts, count(*) OVER win AS nprev
  FROM fb
  WINDOW win AS (PARTITION BY product, instrument ORDER BY ts ROWS BETWEEN 60 PRECEDING AND 1 PRECEDING)
),
ev AS (
  SELECT product, tick, instrument, ts, tdate, 'BUY' AS side, hh + tick AS stop FROM w
   WHERE nprev = 60 AND ts - first_ts = interval '60 minutes'
     AND high >= hh + tick - 1e-9 AND open < hh + tick - 1e-9
  UNION ALL
  SELECT product, tick, instrument, ts, tdate, 'SELL', ll - tick FROM w
   WHERE nprev = 60 AND ts - first_ts = interval '60 minutes'
     AND low <= ll - tick + 1e-9 AND open > ll - tick + 1e-9
),
trig AS (
  SELECT ev.*, f.ts AS trig_ts
  FROM ev LEFT JOIN LATERAL (
    SELECT t.ts FROM public.trades t
    WHERE t.instrument = ev.instrument AND t.source = 'live'
      AND t.ts >= ev.ts AND t.ts < ev.ts + interval '1 minute'
      AND CASE WHEN ev.side = 'BUY' THEN t.price >= ev.stop - 1e-9 ELSE t.price <= ev.stop + 1e-9 END
    ORDER BY t.ts, t.trade_id LIMIT 1
  ) f ON true
),
fill AS (
  SELECT trig.*,
         round(((CASE WHEN side = 'BUY' THEN sweep.worst - stop ELSE stop - sweep.worst END)
                / tick)::numeric) AS slip
  FROM trig LEFT JOIN LATERAL (
    SELECT CASE WHEN trig.side = 'BUY' THEN max(t.price) ELSE min(t.price) END AS worst
    FROM public.trades t
    WHERE t.instrument = trig.instrument AND t.source = 'live' AND t.ts = trig.trig_ts
  ) sweep ON trig.trig_ts IS NOT NULL
)
SELECT product, count(*) AS events, count(slip) AS measured,
       count(DISTINCT tdate) FILTER (WHERE slip IS NOT NULL) AS measured_days,
       round(avg(slip), 3) AS mean_ticks,
       percentile_cont(0.9) WITHIN GROUP (ORDER BY slip) AS p90,
       percentile_cont(0.99) WITHIN GROUP (ORDER BY slip) AS p99,
       max(slip) AS max_ticks
FROM fill GROUP BY product ORDER BY product;
```

**Result** (2026-09-27T14:38:27Z, 28.4 s; bars written by 2026-09-25 16:00Z; trading dates
2026-06-15 to 2026-09-24):

| product | events | measured | measured dates | mean ticks | p90 | p99 | max |
|---|---|---|---|---|---|---|---|
| GC | 9,942 | 6,388 | 61 | 0.720 | 2 | 6 | 57 |
| ES | 9,910 | 4,585 | 48 | 0.059 | 0 | 2 | 13 |
| NQ | 12,250 | 5,754 | 48 | 1.234 | 3 | 11.47 | 109 |

**The charge** is the mean: `STOP_SLIP_TICKS = {"GC": 0.720, "ES": 0.059, "NQ": 1.234}`, a constant
in `scripts/edge_screen.py`. It isn't measured again at each look, because a new constant would
change the net R of every trade a spent look already read (Decision D13). A later measurement is a
new constant for a new batch, recorded with its query and its date.

Rejected:
- **`public.bbo_quotes` as the source.** It keeps 90 days and starts 2026-07-08, so a measurement on
  it can't be rerun once July has aged out.
- **Measuring again at each look.** It moves history a spent look read.

### Decision D1. The power gate

Before any outcome is scored, each card's firings are counted and the gate decides whether the card
can see +0.1 R.

- **What counts.** A firing counts when `sized_entry` (Step 1.3) finds its entry bar and a geometry.
  Nothing is raced. The count is P10's **worst case**: within each product, in entry order, a firing
  is kept only when it enters more than 240 minutes after the last kept one, as if every trade held
  to its horizon. A real trade exits before its entry plus 240 minutes, so the worst case can
  overstate the sample only by firings the race later drops (unscorable, or no control); it ran
  63% to 90% of the realized count on the 9 cells measured.
- **The sd.** The sd of one trade's net R is modelled as `KAPPA * sqrt(T)`, where T is the mean of
  `reach / d` over the counted firings and `KAPPA = 1.25`: the largest of the 24 clustered
  constants measured on the first screen's discovery trades was 1.242. T comes from geometry alone,
  so the gate reads no outcome.
- **Trades needed.** `n_req = ceil(((t.isf(0.9 * 0.05 / F, df) + t.isf(0.2, df)) * 1.25 * sqrt(T)
  / 0.1) ** 2)`: 80% power to see +0.1 R at the final look's level (Decision D11). df is the
  largest product's projected unseen sessions less one; it barely matters, since df 236 against
  df 150 moves n_req by a factor of 1.007 at family 8.
- **Projection, per product.** The firings counted so far on the card's unseen sessions, plus the
  worst-case rate per post-warm-up session times the sessions expected by the horizon. Sessions
  expected are the product's admitted dates per calendar day over its window (`WINDOW_START` to
  `through`) times the calendar days from `through` to the horizon, `through` plus 365 days.
- **Eligible.** A pair of (grid point, filter) is eligible when its projection reaches its `n_req`
  at `F_gate`, twice the number of cards in the batch, which is the largest family the batch can
  have. A card is **screened** when its frozen point under ALL is eligible, and **parked**
  otherwise, with its minimum detectable edge reported. The eligible set is written to the registry
  at registration and never computed again.
- **Schedule.** A screened card's `n_req` is the largest over its eligible pairs at the batch's
  test family (Decision D3), and `look1_at = ceil(n_req / 2)`.

Rejected:
- **An iid sd from outcomes.** It reads outcomes before the gate, and the clustered sd differs from
  it by a design effect of 0.85 to 1.19 on the three pooled cells.
- **Realized counts.** P10's realized count depends on exits, and exits depend on outcomes.
- **A fixed floor of 30 trades.** That is the first screen's eligibility rule, which could only see
  edges of 0.18 R to 0.87 R.
- **KAPPA from the three pooled cells only** (largest 1.155). It would understate the sd of a card
  whose products don't pool as well.
- **Alpha-investing.** It spends error rate as results arrive, so the family would depend on
  outcomes; a registered family doesn't.

### Decision D2. Pooling the products

A card's products are pooled into one test, in R, with the standard error clustered by trading
date: every trade on a date, whatever its product, sits in one cluster. `cell_stats` clusters by
`CellRow.session`, and `fs._rows` fills that with `t.day`, so pooled trades passed through them are
clustered by date with no new code. Each product's E net and n are reported and not tested. The
products' different start dates are handled by giving each product its own unseen start (Decision
D12): a date carries one, two or three products' sessions, and net R a session is taken over
product-sessions (Decision D14).

Rejected:
- **The product as a search condition.** It triples the search and lets it pick a product on
  noise; input 2 reports products and doesn't test them.
- **Clusters by product and date.** Input 2 names the session date as the cluster.

### Decision D3. The test family

A batch is one family. Each screened card counts **two** tests: its pooled edge test, spent over two
looks (Decision D11), and its slot permutation test, run once at the final look. So the family is
`F = 2 * screened cards`. The gate uses `F_gate = 2 * all cards in the batch`, which is at least F,
so a pair eligible at `F_gate` is at least as well powered at F. The clock buckets and weekdays are
**search conditions** (Decision D7): chosen walk-forward, scored only on unseen sessions, and adding
no test of their own.

This goes one step past input 3, which counts the buckets eligible on outcome-free counts; here
those buckets count zero, because the search's choice is scored out of sample. The replacement text
for `AGENTS.md:52` carries both halves, so the operator rules on the second (Step 6.1, applied only
on the operator's go). The clause to replace, once in the file:

> every bucket counts in the comparisons the chance expectation and the edge bar are computed from;

Its replacement:

> only the buckets eligible on outcome-free counts, fixed before any outcome is scored, count in
> the comparisons the chance expectation and the edge bar are computed from (operator ruling
> 2026-09-27), and where the buckets are conditions a walk-forward search chooses among, they are
> scored only on sessions the search never saw and add no test of their own;

Rejected:
- **Each bucket as a test** (the first screen's 11 a product and arm). For a batch of four it makes
  the family 44 instead of 8, and at T 2.0 and df 236 family 44 needs 4,904 trades against family
  8's 3,609 (Decision D1's formula), 1.36 times as many, to buy protection the out-of-sample scoring
  already gives.

### Decision D4. The card

A card is a TOML file, `tasks/edge-cards/<id>.toml`, read with `tomllib` (standard library). It
holds only what a screen needs that isn't already in code or in the library:

```toml
id = "F4"
title = "Post-flow give-back of about a third"
library = "docs/strategy-library/F4.md"
detector = "F4"
products = ["GC", "ES", "NQ"]

[[axes]]
name = "upper"
values = [80, 90, 95]

[[axes]]
name = "give_back_parts"
values = [4, 3, 2]
```

The rules, each a `ValueError` naming the card and the rule broken:
- The top-level keys are exactly `id`, `title`, `library`, `detector`, `products` and `axes`.
- `id` equals the file's stem. `title` is a non-empty string.
- `library` starts `docs/strategy-library/`, ends `.md`, and the file exists.
- `detector` is a key of the detectors passed in (`edge_screen.DETECTORS`).
- `products` is non-empty, has no duplicate, and holds only `GC`, `ES` and `NQ`; it is stored in
  `PRODUCTS` order.
- `axes` holds exactly two tables, each with exactly the keys `name` and `values`. A name is
  `upper` or a field of `ArmParams`, and the two names differ. `values` holds exactly three
  numbers running strictly up or strictly down, so the tuner's grid neighbours (`wf.neighbours`,
  which the smoothing averages over) are neighbours in value too. The middle one equals the frozen
  value (`FROZEN_UPPER` or the field of `wf.FROZEN`) to a relative 1e-9; the stored middle is then
  the frozen value itself, so 2/3 can be written as `0.6666666666666666`. `upper` and
  `give_back_parts` take TOML integers, and `upper` lies in 1 to 99; the other fields take numbers
  and are stored as floats. A TOML boolean is neither.

Batch 1's four cards use the tuner's `AXES` and the library titles (Step 5.2).

A card is frozen at registration: the registry row carries the SHA-256 of the card file's bytes
(`card_sha`), and a later run refuses `card changed: <id>` when the file's hash differs. (Added at
16:50Z, while the Steps were written: without it a card's axes could be edited between looks.)

Rejected:
- **YAML.** Nothing in a card needs more than TOML, and TOML's standard-library parser keeps
  integers and floats apart, which the axis rule reads.
- **A hypothesis field.** The library file holds the definition; a copy in the card would drift from
  it.
- **A card written in Python.** A card must be data that can be read without running it.

### Decision D5. Admission in a window that grows

P4's rule stays, with two changes, so every date's admission is fixed the day it is first pulled and
never moves:
- **The volume median is taken over the first screen's own window** (trading dates up to
  `END_DATE`, 2026-09-24) and never grows. A later date is admitted when its front contract's
  volume is at least half that median.
- **ES's and NQ's expiry week comes from the calendar**, replacing the `EXPIRY_WEEK` constant: a
  date is dropped when its front contract's `expiry_date` (from the product's `ContractCalendar`)
  falls in the Monday-to-Friday week holding the date. GC keeps no expiry-week rule, as in P4.

`admitted_sessions` gains an `end` date (Step 1.2), and `check_admitted` is applied to the part of a
growing list up to `END_DATE`, which must still equal P5. Both changes leave P5's three lists
identical: the calendar rule with the fixed median admits GC 115, ES 61 and NQ 62 dates, each list
equal to P5's.

Rejected:
- **The whole-window median.** Cut at 2026-06-30 it admits ES 2026-06-12, which the full window
  drops, so a date's admission would move as later dates arrive and change history a look read.
- **A causal median** (the 20 dates before). It admits ES 06-05, 06-09 to 06-12 and NQ 06-05, 06-08
  to 06-12, back-month days before the June roll that P5 drops.
- **An expiry week for GC.** It would drop 2026-05-26, 07-27 and 07-28 from P5's GC list.

### Decision D6. Reuse, and its proof

The edge harness calls the first screen's and the tuner's functions. The prefactor (Step 1) only
extracts three functions (`segment_sql`, `sized_entry`, `contexts_for`) and adds parameters whose
default None gives today's behaviour (`admitted_sessions`'s `end`, `scored_trades`'s `detect`, and
`axes` on `wf.variants` and `wf.point_label`, `first` on `wf.folds`); Step 2 adds keywords whose
default None does the same. None is resolved in the body, never bound at definition: the tuner's
run tests monkeypatch `wf.TRAIN` and `wf.STEP` (`tests/scripts/test_walk_forward_tuner_run.py:103-104`
and `:258-259`) and `fs.DETECTORS` (`:99`, `:257`), and a default bound at definition would keep the
old value. Each added parameter is pinned by a later red test that passes a non-default
value (Steps 2 to 4 name them). The proof that
no existing call's result moved is twofold: the seven file-scoped test commands pass with their
baseline counts and no test edit, and the repro script (Step 1.8) prints `True` twice, having
rebuilt the tuner's trades file (558 rows) and the first screen's discovery cells file from the
database and compared them with the tracked files as strings. It runs after Step 1 and again after
Step 2.

Rejected:
- **A copied harness.** Two scoring paths drift, and the tuner's and the first screen's tracked
  results would stop being reproducible from the code the edge screen runs.

### Decision D7. The search for best conditions

For each screened card, the search runs over the 3x3 grid of its two axes (`wf.variants`, fed the
card's axes) crossed with the ten filters of the first screen's cells (`fs.CELLS`: ALL, four clock
buckets, five weekdays), limited to the pairs the gate made eligible.

- **Folds.** The tuner's anchored walk-forward (`wf.folds`, `STEP` 5) on the union calendar of the
  card's products' post-warm-up admitted dates up to `through`, with the first fold testing from the
  earliest unseen date.
- **Choice in a fold.** For each filter, in `fs.CELLS` order: the tuner's objective
  (`sum(net) / (n + 30)`, None under 10 trades) on the training trades inside the filter, with P10
  within each product and only trades that exited before the fold's first session opened; the
  tuner's `choose` picks the grid point (smoothed with its grid neighbours, ties to the frozen
  point). Across filters the highest smoothed score wins, and the earlier filter keeps a tie within
  `wf.TIE`. When no filter has a scored point, the fold trades the frozen point under ALL.
- **Scored series.** Each fold's test trades are the picked pair's trades, inside its filter, on
  test dates that are unseen for their product; P10 runs within each product over the whole series.

Rejected:
- **One discovery and holdout split.** It spends the unseen sessions once and can't grow.
- **The product as a condition.** Decision D2.
- **Bucket and weekday combinations as filters.** The gate would find none eligible: F4 under ALL,
  the most frequent pair, projects 1,771 trades by the horizon against 1,369 needed, so a
  combination would need 77% of ALL's firings inside one bucket of one weekday.
- **Smoothing across all 90 pairs.** Filters have no neighbours, so an average across them means
  nothing.
- **The 30-minute slots as filters.** 46 slots of about 5 signals each is the thin grain the timing
  ruling warns about; the slots stay a single permutation test (Decision D3).

### Decision D8. The fill in the slippage measurement

The fill is the worst live print at the trigger print's timestamp: a stop becomes a market order
when a print reaches it, and the prints sharing that stamp are the sweep it joins. This was chosen
after the three candidates' values were seen (means in ticks):

| fill | GC | ES | NQ |
|---|---|---|---|
| the trigger print itself | 0.399 | 0.023 | 0.623 |
| **the worst print at the trigger's timestamp** | **0.720** | **0.059** | **1.234** |
| the first print after the trigger | 0.423 | 0.023 | 0.909 |

It is the largest on every product, so the choice can only make an edge look smaller.

Rejected:
- **The trigger print.** It assumes the stop fills at the first level the sweep reached.
- **The first print after.** It depends on how soon the next print came, which has nothing to do
  with the stop.

### Decision D9. What a stop exit is charged

A STOP or AMBIGUOUS exit is charged `(STOP_SLIP_TICKS[product] * tick + gap) / d` in R, on top of
P8's two-tick round trip. The gap is how far the stop's own bar opened past the stop,
`max(0, sign * (stop - open))`, read from the bar, so it needs no tape. The same charge applies to
every control race, so `tc` isn't tilted toward the setup. It is passed as a keyword,
`slip_ticks`, that defaults to None, and None charges nothing, so every existing call is unchanged.

Rejected:
- **Charging the p90** (GC 2, ES 0, NQ 3 ticks). Expectancy needs the mean cost a stop, not a tail.
- **Charging every exit.** Input 5 names stop exits. P8 scores a target as a fill at its level
  (`first_screen_scoring.py:154-155`) and a timeout at its last bar's close (`:156-157`), and the
  two-tick round trip already charges the spread for both.

### Decision D10. Controls

Each chosen trade gets P9's control: up to 20 same-slot entries from its product's other unseen
sessions (A5's filtered to its trend side), raced at the trade's own `d` and `reach`, with the
same stop charge. The pool is built from the product's unseen sessions up to `through`, at the frozen
upper percentile 90, as the tuner built its pool from its tested sessions.

Rejected:
- **A pool from every post-warm-up session.** The first screen and the tuner both drew controls from
  the sessions they tested, so `tc` compares a trade with its own period.
- **Controls without the stop charge.** `tc` would favour the setup by the charge.

### Decision D11. The looks

Two looks per screened card, timed by W: the worst-case count (Decision D1's rule) of the chosen
pairs' firings on unseen dates up to `through`. W counts scored firings, the chosen series before
P10, so a firing the race dropped (unscorable) doesn't count. On the dates it counts, W reads
entries only, never an outcome.
- **Look 1** at the first look run with `W >= look1_at`; **look 2**, the final one, at the first run
  with `W >= n_req` or `through >= horizon`. A run can move a card from no look straight to look 2;
  it then records look 2 only.
- **Error rate.** The card's 0.05 / F is split Bonferroni-style, a tenth at look 1 and nine tenths
  at look 2: bars `t.isf(0.1 * 0.05 / F, G - 1)` and `t.isf(0.9 * 0.05 / F, G - 1)`.
- **Look 1** reads **confirmed** when P11's rule passes at its bar, **retired** when E net <= 0, and
  **accruing** otherwise. **Look 2** reads **confirmed** when P11 passes at its bar or look 1 was
  confirmed, and **not confirmed** otherwise. A card is live until it has a look 2 or a retired
  look 1.
- **Between looks**, a run records a look-0 row: counts and the history digest, no outcome figure.

Computed costs: the split needs 1.022 times the trades of a single look at family 8, and retiring
at look 1 retires a true +0.1 R edge with probability 0.0085 at family 8.

Rejected:
- **An equal split.** 1.147 times the trades at family 8.
- **O'Brien-Fleming bars.** 1.003 times at family 8, but its bars assume the looks' statistics are
  correlated as the square root of the information fraction, which the walk-forward choices and the
  clustered SE don't guarantee; the Bonferroni split holds without it.
- **Estimates between looks.** Every extra read of the outcome spends error rate.
- **Looks at session counts** (the confirmation round's 16 and 32). Cards fire at very different
  rates (by the horizon F1 projects 50 trades and F4 1,771), so a session count fixes nothing about
  power.

### Decision D12. Unseen sessions

For the first screen's four detectors, a product's unseen sessions start at the first screen's
holdout: GC 2026-08-11, ES 2026-08-28, NQ 2026-08-27 (P6). No run has scored them: discovery passed
no cell, so P14 never opened the holdout, and `tasks/first-screen-cells-holdout.csv` doesn't exist;
the tuner's Decision 25 reserved GC's holdout for its candidates, and it had none. For any other
detector, the unseen sessions start the day after its registration's `through`.

Rejected:
- **Past sessions as unseen for a new detector.** A detector written now was designed by someone who
  has seen those sessions.
- **GC's discovery sessions for batch 1.** The first screen and the tuner both scored them.

### Decision D13. Pulls, and history that can't move

**Revised in this run, 2026-09-27 at about 16:25Z.** The first text of this decision pulled every
segment again from the database at each run with the segment's own `as_of`, said that no later pull
could change a date, and rejected storing the bars on disk because "the database keeps them". That
premise is false: the bar store's upsert rewrites a stored bar's prices and volumes in place and
leaves its `created_at` as first written (Premises), so `created_at <= as_of` fixes which rows a
pull returns and not what they hold. The segments are now frozen on disk at their first pull. What
changed: the first two bullets below, the refusals, and the second rejected option.

- **Segments.** Segment 0 is the first screen's pull (`pull_sql`: its window, `PULL_END`,
  `DATA_AS_OF`), recorded at registration with `through` = `END_DATE`. A run whose `through` is
  later than the last segment's pulls one new segment per product: the bars stamped from the last
  segment's `end` up to the new `end`, written by the run's `as_of` (now, floored to the minute).
- **Frozen at first pull.** A segment's CSV text, exactly as psql returned it, is written
  gzip-compressed to `data/edge-segments/segment-<n>-<product>.csv.gz` (`data/` is gitignored), and
  one row a product is appended to the tracked `tasks/edge-pulls.csv`:
  `segment,product,through,start,end,as_of,rows,sha256`, the hash taken over the uncompressed
  text's UTF-8 bytes. (`start` was added at 16:50Z, while the Steps were written, so a missing file
  can be pulled again from the row alone.) Every run reads every recorded segment from its file and checks the hash; a mismatch
  refuses `segment file altered: segment <n> <product>`. A missing file is pulled again with its
  recorded bounds and `as_of`; if the hash then differs, the run refuses `history moved: segment
  <n> <product>`, and if it matches, the file is written back.
- **`through` and `end`.** `through` is the last trading date T with `session_start(T + 1 day) +
  PULL_SETTLE + WRITE_LAG <= now` (3 hours and 1 hour), and `end = session_start(through + 1 day) +
  PULL_SETTLE`, which is 21:00 New York time on `through`. A trade enters by 16:59 on its date and
  its forward window ends 240 minutes after its entry, by 20:59, so every window of a date up to
  `through` lies inside that date's segment or an earlier one.
- **Digest.** Each look row carries the SHA-256 of the chosen series (after P10, before controls) up
  to its `through`, one line a trade: `product,day,entry_at,side,key,kind,net` with net to six
  places. Every run recomputes every earlier row's digest and refuses `results moved: <card>
  through <date>` on a mismatch, writing nothing. With the segments frozen, a mismatch means the
  code's result moved.

Rejected:
- **A moving `as_of`.** A bar written late would change a session a spent look read.
- **The database alone, refusing when a re-pulled segment's hash changes.** One backfill rewrite
  of one stored bar would stop every live card for good, since the values a spent look read could
  not be recovered. (This replaces the first text's rejection of storing the bars on disk, whose
  reason is the false premise above.)
- **Tracking the segment files in git.** Segment 0 alone is 6.2 MB gzip-compressed, and a segment
  is added every week; the tracked hash is enough to detect a changed file.

### Decision D14. The ranking, and the order of batches

`tasks/edge-ranking.md` is written again from `tasks/edge-registry.csv` and `tasks/edge-looks.csv`
at the end of every run. Three tables:
- **Ranked:** every card with a look-1 or look-2 row, at its latest such row, sorted by net R a
  session, highest first. Columns: rank, card, products, verdict, viable, look, through, n, G, S,
  trades a session, E net (interval), net R a session (interval), E ctrl, t0, tc, bar, conditions
  chosen, E net by product.
- **Accruing:** screened cards with no look-1 row yet: card, products, through, W, look 1 at,
  n_req, horizon.
- **Parked:** card, products, projected trades, n_req at the gate, minimum detectable edge.

Definitions:
- **Net R a session** is the summed net R divided by the product-sessions scored (S), a ratio
  estimator with its SE clustered by date: `sqrt(D / (D - 1) * sum_d (X_d - R * s_d) ** 2) / sum_d s_d`,
  where `X_d` is date d's summed net R, `s_d` its product-sessions, R the ratio, and D the dates
  with at least one product-session, trades or not.
- **E net's SE** is the clustered SE times `sqrt(G / (G - 1))`, the CR1 scaling of P11.
- **Intervals** are simultaneous over the K ranked cards: `t.isf(0.025 / K, G - 1)` for E net and
  `t.isf(0.025 / K, D - 1)` for net R a session.
- **Viable** means E net >= +0.1 R. **Confirmed** is Decision D11's verdict.

The ranking orders by profitability, and the verdict says which rows are confirmed; neither replaces
the other (input 7).

**The results file.** Each run that records a look-1 or look-2 row appends one dated section to
`tasks/edge-results.md`, never rewriting an earlier one: for each card read, the look, the verdict,
the timing tables of the timing ruling (the ten filters' E net and n on the scored series, a
reported table and not a test), the runs of winning and losing sessions (`fs.runs_summary`), E net
by product, and the pairs chosen with the folds that chose each ("k of m folds"); at look 2, the
slot permutation p and, when it is at or under its bar, the slot rows (`fs.slot_rows`).

**Order of batches.** Batch 1 is F1, F4, A4 and A5, because they are the only detectors that exist
(`scripts/first_screen_arms.py:282`) and their unseen sessions are waiting. Batch 2 onward is the
operator's selection from the library; each needs a detector added to `edge_screen.DETECTORS` by its
own red-then-green step, and this plan adds none.

### Decision D15. Where the record goes

- `docs/strategy-library.md` section 11 gets batch 1's row before registration runs (Step 5.1), and
  section 1's edge row gets the text in Step 6.2.
- `docs/market-dynamics-ledger.md` gets 8.75, the slippage and gap measurement (Step 6.3).
- `tasks/operator-rulings.md` gets its two destinations filled (Step 6.4).
- `AGENTS.md:52` changes only on the operator's go (Step 6.1).
- **No `Dnnn` row.** The harness is read-only research and changes no system behaviour.

## Steps

Six phases: Step 1 (prefactor), Step 2 (admission, pull end and slippage), Step 3 (card and power
modules), Step 4 (search, report and screen), Step 5 (registration, the caller's) and Step 6 (the
records).

**Rules for every step.**

- **The code below was not executed by the planner** (the dispatch allowed no scratch build). The
  Decisions are the specification and the code is their exact reading. A syntax, import-order or
  ruff fix is fine and needs no report. A fix that changes what a Decision says is a stop: report it
  with the failing command's output and wait.
- **Find-and-replace texts are quoted from `main` at `45ed564c`** (no file under `scripts/`,
  `tests/` or `src/` changed from `c5d352fa` to `45ed564c`, measured 2026-09-27T17:15:31Z). Anchor
  on the identifier, not the line number.
- **One command per test file**, in PowerShell from the worktree root:
  `$env:PYTHONPATH="src"; python -m pytest tests/scripts/<file>.py -q`. Each baseline file ran in
  under 10 s wall (Premises row 28), inside Cline's 30 s. Baselines: `test_first_screen_data.py`
  15, `test_first_screen_features.py` 31, `test_first_screen_arms.py` 29,
  `test_first_screen_scoring.py` 27, `test_first_screen_stats.py` 53, `test_walk_forward_tuner.py`
  36, `test_walk_forward_tuner_run.py` 12.
- **Lint per file**: `python -m ruff check --no-cache <the files the step touched>` prints
  `All checks passed!`.
- **Commits**: `git commit --only -- <paths>`, never `git add -A` (two sessions share the tree). A
  red commit holds only test files; a green commit holds only code. The subject keeps the repo's
  lowercase conventional prefix, 72 characters at most, no em dash.
- **Mutations** (CONTRACT C4): make the named edit, run the named test file, see the named test
  fail, then undo the edit with the editor, not with `git checkout --`, and confirm
  `git diff --stat -- <file>` prints nothing.
- **The full suite, the repro script and every `edge_screen.py` run are the caller's**: each takes
  longer than 30 s.

### Step 1. Prefactor: open the seams (one commit, no test file)

Every change keeps today's result for every existing call. Commit subject:
`refactor(edge): open the first screen's seams for the edge harness`.

**1.1 `scripts/first_screen_data.py`: `segment_sql`.** Find:

```python
def pull_sql(product: str) -> str:
    start = session_start(WINDOW_START[product], get_product(product).market_hours.tz)
    return (
        "COPY (SELECT timestamp, instrument, open, high, low, close, volume, bid_volume, "
        "ask_volume FROM public.minute_bars "
        f"WHERE left(instrument, 2) = '{product}' "
        f"AND timestamp >= '{start.isoformat()}' "
        f"AND timestamp < '{PULL_END.isoformat()}' "
        f"AND created_at <= '{DATA_AS_OF.isoformat()}' "
        "ORDER BY instrument, timestamp) TO STDOUT WITH CSV"
    )
```

Replace with:

```python
def segment_sql(product: str, start: datetime, end: datetime, as_of: datetime) -> str:
    """The COPY of one product's bars stamped in ``[start, end)`` and written by ``as_of``."""
    return (
        "COPY (SELECT timestamp, instrument, open, high, low, close, volume, bid_volume, "
        "ask_volume FROM public.minute_bars "
        f"WHERE left(instrument, 2) = '{product}' "
        f"AND timestamp >= '{start.isoformat()}' "
        f"AND timestamp < '{end.isoformat()}' "
        f"AND created_at <= '{as_of.isoformat()}' "
        "ORDER BY instrument, timestamp) TO STDOUT WITH CSV"
    )


def pull_sql(product: str) -> str:
    start = session_start(WINDOW_START[product], get_product(product).market_hours.tz)
    return segment_sql(product, start, PULL_END, DATA_AS_OF)
```

**1.2 `admitted_sessions` takes an `end`.** Find:

```python
def admitted_sessions(bars: list[MinuteBar], product: str) -> list[tuple[date, str]]:
    """The trading dates P4 admits, each with its front contract, in date order."""
    hours = get_product(product).market_hours
    front = {
        day: pick
        for day, pick in front_by_date(bars, hours.tz).items()
        if WINDOW_START[product] <= day <= END_DATE
    }
```

Replace with:

```python
def admitted_sessions(
    bars: list[MinuteBar], product: str, end: date | None = None
) -> list[tuple[date, str]]:
    """The trading dates P4 admits up to ``end`` (``END_DATE`` when None), in date order."""
    hours = get_product(product).market_hours
    last = END_DATE if end is None else end
    front = {
        day: pick
        for day, pick in front_by_date(bars, hours.tz).items()
        if WINDOW_START[product] <= day <= last
    }
```

The rest of the function is unchanged in this step.

**1.3 `scripts/first_screen_scoring.py`: `sized_entry`.** Find:

```python
def score_firing(
    firing: Firing, ctx: Context, tapes: dict[str, Tape], hours: MarketHoursSpec, product: str
) -> Trade | str:
    """One firing scored by P8, or the reason it was dropped."""
    found = entry_bar(ctx.session, firing.trigger_end)
    if found is None:
        return "no entry bar"
    minute, bar = found
    tuned = () if ctx.params is None else (ctx.params.stop_floor_t3, ctx.params.target_r)
    sized = geometry(firing.side, bar.open, firing.stop_level, firing.target, ctx.t3, *tuned)
    if isinstance(sized, str):
        return sized
    d, reach = sized
    tape = tapes[ctx.session.contract]
```

Replace with:

```python
def sized_entry(firing: Firing, ctx: Context) -> tuple[int, MinuteBar, float, float] | str:
    """The entry minute and bar, the stop and target distances, or why the firing is dropped."""
    found = entry_bar(ctx.session, firing.trigger_end)
    if found is None:
        return "no entry bar"
    minute, bar = found
    tuned = () if ctx.params is None else (ctx.params.stop_floor_t3, ctx.params.target_r)
    sized = geometry(firing.side, bar.open, firing.stop_level, firing.target, ctx.t3, *tuned)
    if isinstance(sized, str):
        return sized
    return (minute, bar, *sized)


def score_firing(
    firing: Firing, ctx: Context, tapes: dict[str, Tape], hours: MarketHoursSpec, product: str
) -> Trade | str:
    """One firing scored by P8, or the reason it was dropped."""
    sized = sized_entry(firing, ctx)
    if isinstance(sized, str):
        return sized
    minute, bar, d, reach = sized
    tape = tapes[ctx.session.contract]
```

The rest of `score_firing` is unchanged in this step.

**1.4 `scripts/first_screen.py`: `contexts_for`.** Find the whole `half_contexts` function (from
`def half_contexts(` to its closing `]`) and replace it with:

```python
def contexts_for(
    product: str,
    bars: list[MinuteBar],
    admitted: list[tuple[date, str]],
    days: set[date],
    upper: int = 90,
) -> list[Context]:
    """One Context per admitted session in ``days``, its norms from the 20 sessions before it."""
    tick, t3 = check_p7(product)
    hours = get_product(product).market_hours
    grouped = session_bars(bars, admitted, hours.tz)
    sessions = [build_session(day, name, grouped[(day, name)], hours.tz) for day, name in admitted]
    features = [features_of(session) for session in sessions]
    history = [slot_values(feats) for feats in features]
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


def half_contexts(
    product: str,
    bars: list[MinuteBar],
    admitted: list[tuple[date, str]],
    half: str,
    upper: int = 90,
) -> list[Context]:
    """One Context per session of the half, its norms from the 20 sessions before it (P6)."""
    days = set(half_days(split_sessions([day for day, _ in admitted]), half))
    return contexts_for(product, bars, admitted, days, upper)
```

**1.5 `fs.scored_trades` takes a detector.** In `scripts/first_screen.py`, change the import
`from scripts.first_screen_arms import DETECTORS, Context  # noqa: E402` to
`from scripts.first_screen_arms import DETECTORS, Context, Firing  # noqa: E402`, and add
`from collections.abc import Callable` on the line after `from collections import Counter,
defaultdict`. Then find:

```python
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
```

Replace with:

```python
def scored_trades(
    arm: str,
    contexts: list[Context],
    tapes: dict[str, Tape],
    hours: MarketHoursSpec,
    product: str,
    *,
    detect: Callable[[Context], list[Firing]] | None = None,
) -> tuple[list[Trade], Counter[str]]:
    """Every firing of ``arm`` (or of ``detect``) scored by P8, before P10, and the drops."""
    find = DETECTORS[arm] if detect is None else detect
    dropped: Counter[str] = Counter()
    scored = []
    for ctx in contexts:
        for firing in find(ctx):
```

`DETECTORS[arm]` is looked up at call time, so the tests that monkeypatch `fs.DETECTORS` still work.

**1.6 `scripts/walk_forward_tuner.py`: `axes`.** Add `Axes = tuple[tuple[str, tuple[float, ...]], ...]`
on the line after `Cell = tuple[int, int]`. Find:

```python
def variants(arm: str) -> list[Variant]:
    """The arm's nine grid points in (i, j) order; (1, 1) is the first screen's frozen point."""
    (name_a, values_a), (name_b, values_b) = AXES[arm]
```

Replace with:

```python
def variants(arm: str, axes: Axes | None = None) -> list[Variant]:
    """The arm's nine grid points in (i, j) order; (1, 1) is the first screen's frozen point."""
    (name_a, values_a), (name_b, values_b) = AXES[arm] if axes is None else axes
```

Find:

```python
def point_label(arm: str, cell: Cell) -> str:
    (name_a, values_a), (name_b, values_b) = AXES[arm]
```

Replace with:

```python
def point_label(arm: str, cell: Cell, axes: Axes | None = None) -> str:
    (name_a, values_a), (name_b, values_b) = AXES[arm] if axes is None else axes
```

**1.7 `wf.folds` takes a first test index.** Find:

```python
def folds(days: tuple[date, ...]) -> list[Fold]:
    """Anchored: each fold trains on every session before it and tests the next STEP."""
    return [
        Fold(days[:start], days[start : start + STEP]) for start in range(TRAIN, len(days), STEP)
    ]
```

Replace with:

```python
def folds(days: tuple[date, ...], first: int | None = None) -> list[Fold]:
    """Anchored: each fold trains on every session before it and tests the next STEP.

    The first fold tests from index ``first``, which is ``TRAIN`` when None.
    """
    start0 = TRAIN if first is None else first
    return [
        Fold(days[:start], days[start : start + STEP]) for start in range(start0, len(days), STEP)
    ]
```

**1.8 Verify** -> the seven baseline commands pass at exactly 15, 31, 29, 27, 53, 36 and 12;
`python -m ruff check --no-cache scripts/first_screen_data.py scripts/first_screen_scoring.py
scripts/first_screen.py scripts/walk_forward_tuner.py` prints `All checks passed!`; after the
commit, `git diff --stat HEAD~1 HEAD -- tests/` prints nothing (C1).

**The caller then runs the repro** (C2), about 211 s, from the worktree root with
`$env:PYTHONPATH="src"`, saved outside the repository (a scratch directory):

```python
"""Do the tuner's trades file and the first screen's discovery cells rebuild identically?"""

import sys
from pathlib import Path

ROOT = Path.cwd()
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from scripts import first_screen as fs  # noqa: E402
from scripts import walk_forward_tuner as wf  # noqa: E402
from scripts.first_screen_data import (  # noqa: E402
    PRODUCTS,
    admitted_sessions,
    check_admitted,
    parse_bars,
    pull_sql,
    run_psql,
)

pulled = {}
for product in PRODUCTS:
    bars = parse_bars(run_psql(pull_sql(product)))
    admitted = admitted_sessions(bars, product)
    check_admitted(product, admitted)
    pulled[product] = (bars, admitted)
made = wf.trades_csv(wf.tune(*pulled["GC"]))
print(f"tuner trades identical: {made == (ROOT / wf.TRADES_CSV).read_text(encoding='utf-8')}")
runs = [fs.score_sessions(p, *pulled[p], "discovery") for p in PRODUCTS]
cells = fs.cells_csv("discovery", [r for run in runs for r in fs.product_cells(run, fs.FAMILY)])
tracked = (ROOT / fs.CELLS_CSV["discovery"]).read_text(encoding="utf-8")
print(f"first-screen discovery cells identical: {cells == tracked}")
```

-> it prints `tuner trades identical: True` and `first-screen discovery cells identical: True`.
This is the same comparison `repro_baseline.py` made on `main` at 14:43Z to 14:47Z (Premises row
27). Either `False` is a stop: the prefactor moved a result.

### Step 2. Admission, pull end and stop slippage (red, green, red, green)

#### 2a. Admission for a growing window (Decision D5)

**2a red** (`tests/scripts/test_first_screen_data.py` only). Commit subject:
`test(edge): pin admission for a window that grows`. Append:

```python
def test_a_later_date_in_its_contracts_expiry_week_is_dropped():
    kept, early, expiry = date(2026, 9, 22), date(2026, 12, 9), date(2026, 12, 16)
    bars = (
        _day_bars(kept, "ESZ6", 10.0)
        + _day_bars(early, "ESZ6", 10.0)
        + _day_bars(expiry, "ESZ6", 10.0)
    )
    admitted = data.admitted_sessions(bars, "ES", end=date(2026, 12, 31))
    assert admitted == [(kept, "ESZ6"), (early, "ESZ6")]


def test_the_volume_median_stays_on_the_first_screens_window():
    kept = date(2026, 9, 22)
    thin = [date(2026, 10, 6), date(2026, 10, 7), date(2026, 10, 8)]
    bars = _day_bars(kept, "ESZ6", 10.0)
    for day in thin:
        bars += _day_bars(day, "ESZ6", 4.0)
    assert data.admitted_sessions(bars, "ES", end=date(2026, 12, 31)) == [(kept, "ESZ6")]
```

-> verify: the data file runs 17 tests, 15 pass and these 2 fail. The first fails because the
list also holds `(datetime.date(2026, 12, 16), 'ESZ6')`: the constant only knows September's
expiry week, and ESZ6 expires 2026-12-18 (Premises row 23). The second fails because the list
holds all four dates: over the whole window the median volume is 5,460 (1,365 grid minutes at 4.0),
so the thin dates clear half of it.

**2a green** (`scripts/first_screen_data.py` only). Commit subject:
`feat(edge): freeze the volume median and read expiry weeks`. Replace the `EXPIRY_WEEK = {...}`
constant (four lines) with `EXPIRY_WEEK_PRODUCTS = ("ES", "NQ")`. Add above `admitted_sessions`:

```python
def in_expiry_week(product: str, day: date, instrument: str) -> bool:
    """Whether ``instrument`` expires in the Monday-to-Friday week holding ``day`` (P4, D5)."""
    if product not in EXPIRY_WEEK_PRODUCTS:
        return False
    monday = day - timedelta(days=day.weekday())
    expiry = get_product(product).calendar.contract_for_symbol(instrument, as_of=day).expiry_date
    return monday <= expiry <= monday + timedelta(days=4)
```

In `admitted_sessions`, replace
`median = statistics.median(total for _, total in front.values())` with
`median = statistics.median(total for day, (_, total) in front.items() if day <= END_DATE)`,
delete the line `week = EXPIRY_WEEK.get(product)`, and replace

```python
        if week is not None and week[0] <= day <= week[1]:
            continue
```

with

```python
        if in_expiry_week(product, day, instrument):
            continue
```

-> verify: the data file passes 17; ruff on the file passes; `Grep` for `EXPIRY_WEEK\b` over
`scripts/` and `tests/` returns nothing.

**2a mutations.** (1) Put the median back over every date (drop `if day <= END_DATE`): the second
new test fails. (2) Make `in_expiry_week` return False on its first line: the first new test and
`test_admission_applies_the_hole_the_volume_and_the_expiry_week` fail.

#### 2b. The pull end and the stop charge (Decisions D9, D10, D13)

**2b red** (the scoring and stats test files only). Commit subject:
`test(edge): pin the pull end and the stop slippage charge`.

Append to `tests/scripts/test_first_screen_scoring.py`:

```python
def _flat_session_with(minute, ohlc):
    bars = {m: _bar(START + timedelta(minutes=m)) for m in range(1380)}
    bars[minute] = _bar(START + timedelta(minutes=minute), *ohlc)
    return _session(bars)


def test_window_is_complete_when_it_ends_by_the_given_pull_end():
    late = _tape(PULL_END - timedelta(minutes=100), 240)
    later = PULL_END + timedelta(hours=3)
    assert scoring.forward_window(late, 0, HOURS, pull_end=later)[1] is True


def test_race_scores_a_window_the_given_pull_end_completes():
    late = _tape(PULL_END - timedelta(minutes=100), 240)
    later = PULL_END + timedelta(hours=3)
    assert scoring.race(late, 0, "LONG", 1.0, 2.0, HOURS) is None
    assert scoring.race(late, 0, "LONG", 1.0, 2.0, HOURS, pull_end=later).kind == "TIMEOUT"


@pytest.mark.parametrize(
    ("side", "stop_level", "gap_bar"),
    [("LONG", 99.0, (93.0, 93.0, 93.0, 93.0)), ("SHORT", 101.0, (107.0, 107.0, 107.0, 107.0))],
)
def test_a_stop_exit_is_charged_the_slippage_and_its_bars_gap(side, stop_level, gap_bar):
    session = _flat_session_with(610, gap_bar)
    firing = Firing("A4", side, 600, stop_level, None, 585)
    args = (firing, _context(session), _session_tapes(session), HOURS, "GC")
    charged = scoring.score_firing(*args, slip_ticks=0.5)
    assert charged.kind == "STOP"
    assert charged.net == pytest.approx(-1 - 1 / 30 - 1.05 / 6)
    assert scoring.score_firing(*args).net == pytest.approx(-1 - 1 / 30)


@pytest.mark.parametrize(
    ("bar_610", "kind", "net"),
    [
        ((100.0, 112.0, 100.0, 100.0), "TARGET", 2 - 1 / 30),
        ((100.0, 100.0, 100.0, 100.0), "TIMEOUT", -1 / 30),
    ],
)
def test_a_target_or_timeout_exit_is_not_charged_slippage(bar_610, kind, net):
    session = _flat_session_with(610, bar_610)
    firing = Firing("A4", "LONG", 600, 99.0, None, 585)
    args = (firing, _context(session), _session_tapes(session), HOURS, "GC")
    trade = scoring.score_firing(*args, slip_ticks=0.5)
    assert trade.kind == kind
    assert trade.net == pytest.approx(net)


def test_a_control_stop_is_charged_the_same_slippage():
    trade = _trade(0, 30)
    down_pool, up_pool = {28: _candidates(Y_DAY, "DN")}, {28: _candidates(Y_DAY, "UP")}
    down = scoring.control_r(trade, down_pool, TAPES, HOURS, 0.1, slip_ticks=0.5)
    up = scoring.control_r(trade, up_pool, TAPES, HOURS, 0.1, slip_ticks=0.5)
    assert down == pytest.approx(-1.25)
    assert up == pytest.approx(1.8)
    kept, _ = scoring.with_controls([trade], down_pool, TAPES, HOURS, 0.1, slip_ticks=0.5)
    assert kept[0].control == pytest.approx(-1.25)
```

The arithmetic: entry is bar 600's open, 100; the stop level is 1 point away, so `d` is the floor,
`2/3 * 9.0 = 6`, and the stop sits at 94 (LONG) or 106 (SHORT). Bar 610 opens at 93 or 107, a
1-point gap past the stop. The charge is `(0.5 * 0.1 + 1.0) / 6 = 1.05 / 6` on top of the round trip
`2 * 0.1 / 6 = 1 / 30`. The DN control stops inside its entry bar with no gap: `-1 - 0.2 - 0.05`.
The UP control reaches its target: `2 - 0.2`, uncharged.

Append to `tests/scripts/test_first_screen_stats.py`:

```python
def _fire(ctx):
    return [Firing("T1", "LONG", 910, 90.0, None, 895)]


def test_scored_trades_takes_a_detector_and_charges_a_stop_exit():
    stop_bar = session_start(DAYS[20], TZ) + timedelta(minutes=915)
    bars = [
        replace(bar, open=89.0, high=89.0, low=89.0, close=89.0) if bar.at == stop_bar else bar
        for bar in LEAN
    ]
    contexts = fs.contexts_for("GC", bars, ADMITTED, {DAYS[20]})
    tapes, hours = fs.tapes_of(bars), get_product("GC").market_hours
    plain, _ = fs.scored_trades("T1", contexts, tapes, hours, "GC", detect=_fire)
    charged, _ = fs.scored_trades("T1", contexts, tapes, hours, "GC", detect=_fire, slip_ticks=0.5)
    assert [t.net for t in plain] == [pytest.approx(-1.02)]
    assert [(t.kind, t.net) for t in charged] == [("STOP", pytest.approx(-1.125))]


def test_scored_trades_drops_a_window_the_given_pull_end_cuts():
    bars = LEAN + _flat_bars(DAYS[20], range(930, 1380))
    contexts = fs.contexts_for("GC", bars, ADMITTED, {DAYS[20]})
    tapes, hours = fs.tapes_of(bars), get_product("GC").market_hours
    cut = session_start(DAYS[20], TZ) + timedelta(minutes=1000)
    kept, _ = fs.scored_trades("T1", contexts, tapes, hours, "GC", detect=_fire)
    none, dropped = fs.scored_trades("T1", contexts, tapes, hours, "GC", detect=_fire, pull_end=cut)
    assert [t.kind for t in kept] == ["TIMEOUT"]
    assert (none, dropped["unscorable"]) == ([], 1)
```

The arithmetic: entry is bar 910's open, 100, the stop 10 points away at 90, so `d` is 10 and the
round trip `0.2 / 10`. Bar 915 opens at 89, a 1-point gap: `-1.02 - (0.05 + 1.0) / 10 = -1.125`. In
the second test the window runs to minute 1150, past the cut at minute 1000, and touches nothing.

-> verify: the scoring file runs 34 tests (27 plus 7 new, counting parameters) and the 7 new fail
with `TypeError: ... got an unexpected keyword argument 'pull_end'` or `'slip_ticks'`; the stats
file runs 55 and the 2 new fail with `TypeError: ... unexpected keyword argument 'slip_ticks'` or
`'pull_end'`. The first stats test's `plain` call passes on red, since `detect` exists after Step
1; its `charged` call is what fails.

**2b green** (`scripts/first_screen_scoring.py` and `scripts/first_screen.py` only). Commit subject:
`feat(edge): charge stop slippage and take a pull end`.

In `scripts/first_screen_scoring.py`, replace `forward_window`, `race`, `score_firing` (the Step 1
form), `control_r` and `with_controls` with these, and add `stop_cost` after `net_r`:

```python
def forward_window(
    tape: Tape, index: int, hours: MarketHoursSpec, *, pull_end: datetime | None = None
) -> tuple[list[MinuteBar], bool]:
    """The bars of ``[entry, entry + 240 minutes)`` before the first hole, and completeness.

    A window is complete only when it ends by ``pull_end``, P2's ``PULL_END`` when None.
    """
    last = PULL_END if pull_end is None else pull_end
    end = tape.stamps[index] + HORIZON
    window = [tape.bars[index]]
    for bar in tape.bars[index + 1 : bisect_left(tape.stamps, end, lo=index)]:
        if _hole(window[-1].at, bar.at, hours):
            return window, False
        window.append(bar)
    return window, end <= last and not _hole(window[-1].at, end, hours)


def stop_cost(outcome: Outcome, tape: Tape, index: int, side: str, d: float, slip: float) -> float:
    """A stop exit's slippage ``slip`` (points) plus its bar's gap past the stop, in R (D9)."""
    if outcome.kind not in ("STOP", "AMBIGUOUS"):
        return 0.0
    sign = 1.0 if side == "LONG" else -1.0
    stop = tape.bars[index].open - sign * d
    bar = tape.bars[bisect_left(tape.stamps, outcome.exit_at, lo=index)]
    return (slip + max(0.0, sign * (stop - bar.open))) / d


def race(
    tape: Tape,
    index: int,
    side: str,
    d: float,
    reach: float,
    hours: MarketHoursSpec,
    *,
    pull_end: datetime | None = None,
) -> Outcome | None:
    """A bracket entered at the open of ``tape.bars[index]``."""
    window, complete = forward_window(tape, index, hours, pull_end=pull_end)
    return bracket(side, tape.bars[index].open, d, reach, window, complete)


def score_firing(
    firing: Firing,
    ctx: Context,
    tapes: dict[str, Tape],
    hours: MarketHoursSpec,
    product: str,
    *,
    pull_end: datetime | None = None,
    slip_ticks: float | None = None,
) -> Trade | str:
    """One firing scored by P8, or the reason it was dropped; ``slip_ticks`` charges a stop."""
    sized = sized_entry(firing, ctx)
    if isinstance(sized, str):
        return sized
    minute, bar, d, reach = sized
    tape = tapes[ctx.session.contract]
    index = bisect_left(tape.stamps, bar.at)
    outcome = race(tape, index, firing.side, d, reach, hours, pull_end=pull_end)
    if outcome is None:
        return "unscorable"
    net = net_r(outcome.gross, ctx.tick, d)
    if slip_ticks is not None:
        net -= stop_cost(outcome, tape, index, firing.side, d, slip_ticks * ctx.tick)
    return Trade(
        arm=firing.arm,
        product=product,
        day=ctx.session.day,
        side=firing.side,
        key=firing.key,
        entry_at=bar.at,
        minute=minute,
        d=d,
        reach=reach,
        kind=outcome.kind,
        gross=outcome.gross,
        net=net,
        exit_at=outcome.exit_at,
    )
```

(`race` stays where it is, after `net_r`; put `stop_cost` between `net_r` and `race`.) Then:

```python
def control_r(
    trade: Trade,
    pool: Pool,
    tapes: dict[str, Tape],
    hours: MarketHoursSpec,
    tick: float,
    *,
    pull_end: datetime | None = None,
    slip_ticks: float | None = None,
) -> float | None:
    """The mean net R of up to 20 entries in the trade's slot of other sessions (P9)."""
    candidates = [
        c
        for c in pool.get(trade.slot, [])
        if c.day != trade.day and (trade.arm != "A5" or c.trend == trade.side)
    ]
    rng = random.Random(f"{trade.arm}|{trade.product}|{trade.entry_at.isoformat()}")
    nets = []
    for c in rng.sample(candidates, min(CONTROL_DRAWS, len(candidates))):
        tape = tapes[c.contract]
        outcome = race(tape, c.index, trade.side, trade.d, trade.reach, hours, pull_end=pull_end)
        if outcome is None:
            continue
        net = net_r(outcome.gross, tick, trade.d)
        if slip_ticks is not None:
            net -= stop_cost(outcome, tape, c.index, trade.side, trade.d, slip_ticks * tick)
        nets.append(net)
    return fmean(nets) if nets else None


def with_controls(
    trades: list[Trade],
    pool: Pool,
    tapes: dict[str, Tape],
    hours: MarketHoursSpec,
    tick: float,
    *,
    pull_end: datetime | None = None,
    slip_ticks: float | None = None,
) -> tuple[list[Trade], int]:
    """Each trade with its control R, and the count dropped as ``no control``."""
    kept = []
    for trade in trades:
        control = control_r(
            trade, pool, tapes, hours, tick, pull_end=pull_end, slip_ticks=slip_ticks
        )
        if control is not None:
            kept.append(replace(trade, control=control))
    return kept, len(trades) - len(kept)
```

In `scripts/first_screen.py`, change `from datetime import date` to
`from datetime import date, datetime`, and give `scored_trades` the two keywords after `detect`:

```python
    *,
    detect: Callable[[Context], list[Firing]] | None = None,
    pull_end: datetime | None = None,
    slip_ticks: float | None = None,
```

with its call `result = score_firing(firing, ctx, tapes, hours, product)` replaced by
`result = score_firing(firing, ctx, tapes, hours, product, pull_end=pull_end, slip_ticks=slip_ticks)`.

-> verify: scoring 34, stats 55, and the five other baseline files at their counts (data 17 after
2a); ruff on the two files passes. **The caller reruns the Step 1 repro on this commit** (C2): both
lines `True`.

**2b mutations.** (1) In `stop_cost`, delete the `if outcome.kind not in ...` return: the
target-or-timeout test fails. (2) Drop `max(0.0, ...)` from the charge, leaving `slip / d`: the
stop test and the first new stats test fail. (3) Delete the two `slip_ticks` lines in `control_r`:
the control test fails. (4) In `forward_window`, use `PULL_END` in place of `last`: the two pull-end
scoring tests and the second new stats test fail.

### Step 3. The card and the power arithmetic (red, green, red, green)

Both modules import through the `scripts` namespace package with no `sys.path` lines (Premises row
39a); only `scripts/edge_screen.py`, the entry point, carries them. The new test files load their
module with `importlib`, as the first screen's tests do, so the red commit passes ruff's import
sort.

#### 3a. `scripts/edge_card.py` (Decision D4)

**3a red** (`tests/scripts/test_edge_card.py`, new). Commit subject:
`test(edge): pin the pre-registration card's rules`.

```python
"""The edge screen's pre-registration card (tasks/edge-process-2026-09-27.md, Decision D4).

The module is loaded with ``importlib`` so the red commit passes ruff's import sort.
"""

from __future__ import annotations

import importlib
import re

import pytest

from scripts import walk_forward_tuner as wf

card = importlib.import_module("scripts.edge_card")

DETECTORS = {"F1": None, "F4": None, "A4": None, "A5": None}
F4 = """
id = "F4"
title = "Post-flow give-back of about a third"
library = "docs/strategy-library/F4.md"
detector = "F4"
products = ["NQ", "GC", "ES"]

[[axes]]
name = "upper"
values = [80, 90, 95]

[[axes]]
name = "give_back_parts"
values = [4, 3, 2]
"""
F1 = """
id = "F1"
title = "Extension, pause, turn"
library = "docs/strategy-library/F1.md"
detector = "F1"
products = ["GC", "ES", "NQ"]

[[axes]]
name = "f1_k"
values = [2.5, 3.0, 3.5]

[[axes]]
name = "stop_floor_t3"
values = [0.5, 0.66666666667, 1.0]
"""


def _parse(stem, text):
    return card.parse_card(stem, text, DETECTORS, card.ROOT_DIR)


def test_a_card_parses_to_the_tuners_axes_and_products_in_order():
    parsed = _parse("F4", F4)
    assert parsed.products == ("GC", "ES", "NQ")
    assert parsed.axes == wf.AXES["F4"]
    assert wf.variants("F4", axes=parsed.axes) == wf.variants("F4")


def test_a_float_axis_stores_the_frozen_middle_exactly():
    assert _parse("F1", F1).axes == wf.AXES["F1"]


def test_the_grid_and_its_labels_follow_the_cards_axes():
    axes = _parse("F4", F4.replace("[80, 90, 95]", "[70, 90, 99]")).axes
    grid = wf.variants("F4", axes=axes)
    assert [v.upper for v in grid[::3]] == [70, 90, 99]
    assert wf.point_label("F4", (2, 0), axes=axes) == "upper 99, give_back_parts 4"


@pytest.mark.parametrize(
    ("old", "new", "rule"),
    [
        ('id = "F4"', 'id = "F5"', "id must equal the file name"),
        ('title = "Post-flow give-back of about a third"', 'title = "  "',
         "title must be a non-empty string"),
        ('"docs/strategy-library/F4.md"', '"docs/F4.md"',
         "library must be a docs/strategy-library/<name>.md path"),
        ('"docs/strategy-library/F4.md"', '"docs/strategy-library/Z9.md"',
         "library file docs/strategy-library/Z9.md does not exist"),
        ('detector = "F4"', 'detector = "T9"', "no detector 'T9'"),
        ('["NQ", "GC", "ES"]', '["GC", "GC"]', "products must be distinct"),
        ('["NQ", "GC", "ES"]', '["GC", "CL"]', "products must be distinct"),
        ('["NQ", "GC", "ES"]', "[]", "products must be distinct"),
        ("[80, 90, 95]", "[80.0, 90.0, 95.0]", "axis upper needs three integers"),
        ("[80, 90, 95]", "[80, 90, 100]", "axis upper lies in 1 to 99"),
        ("[80, 90, 95]", "[80, 95, 90]", "axis upper must run strictly up or strictly down"),
        ("[80, 90, 95]", "[70, 80, 95]", "axis upper: the middle value must be the frozen 90"),
        ("[80, 90, 95]", "[80, 90]", "axis upper needs three integers"),
        ("[4, 3, 2]", "[4, true, 2]", "axis give_back_parts needs three integers"),
        ('name = "upper"', 'name = "width"', "unknown axis 'width'"),
        ('detector = "F4"', 'detector = "F4"\nnote = "x"', "the keys must be exactly"),
        ('id = "F4"', "id = ", "not TOML"),
    ],
)
def test_a_card_breaking_a_rule_is_refused_naming_the_rule(old, new, rule):
    assert old in F4
    with pytest.raises(ValueError, match=re.escape(f"card F4: {rule}")):
        _parse("F4", F4.replace(old, new))


def test_the_two_axes_must_differ():
    text = F1.replace('name = "stop_floor_t3"', 'name = "f1_k"')
    text = text.replace("[0.5, 0.66666666667, 1.0]", "[2.5, 3.0, 3.5]")
    with pytest.raises(ValueError, match="card F1: the two axes must differ"):
        _parse("F1", text)


def test_a_missing_card_file_is_refused():
    with pytest.raises(ValueError, match="card Z9: no card file tasks/edge-cards/Z9.toml"):
        card.load_card("Z9", DETECTORS)
```

The tests read the tracked library files `docs/strategy-library/F1.md` and `F4.md` (Premises row
44) and nothing else on disk; `Z9.md` doesn't exist (`Glob docs/strategy-library/*.md`,
2026-09-27). They are small.

-> verify: `python -m pytest tests/scripts/test_edge_card.py -q` reports `1 error` during
collection, `ModuleNotFoundError: No module named 'scripts.edge_card'`.

**3a green** (`scripts/edge_card.py`, new). Commit subject:
`feat(edge): read and check a pre-registration card`.

```python
"""The edge screen's pre-registration card: one TOML file a strategy (Decision D4).

The rules are Decision D4 of ``tasks/edge-process-2026-09-27.md``. Each broken rule raises a
``ValueError`` naming the card and the rule.
"""

from __future__ import annotations

import tomllib
from collections.abc import Container
from dataclasses import fields
from pathlib import Path
from typing import NamedTuple

from scripts import walk_forward_tuner as wf
from scripts.first_screen_arms import ArmParams
from scripts.first_screen_data import PRODUCTS

ROOT_DIR = Path(__file__).resolve().parents[1]
CARDS_DIR = "tasks/edge-cards"
LIBRARY_DIR = "docs/strategy-library/"
KEYS = {"id", "title", "library", "detector", "products", "axes"}
AXIS_KEYS = {"name", "values"}
PARAM_FIELDS = {f.name for f in fields(ArmParams)}
INTEGER_AXES = {"upper", "give_back_parts"}


class Card(NamedTuple):
    card_id: str
    title: str
    library: str
    detector: str
    products: tuple[str, ...]
    axes: wf.Axes


def _fail(stem: str, rule: str) -> ValueError:
    return ValueError(f"card {stem}: {rule}")


def _frozen(name: str) -> float:
    return wf.FROZEN_UPPER if name == "upper" else getattr(wf.FROZEN, name)


def _axis(stem: str, table: object) -> tuple[str, tuple[float, ...]]:
    """One ``[[axes]]`` table, its middle stored as the frozen value itself."""
    if not isinstance(table, dict) or set(table) != AXIS_KEYS:
        raise _fail(stem, "an axis holds exactly name and values")
    name, values = table["name"], table["values"]
    if not isinstance(name, str) or (name != "upper" and name not in PARAM_FIELDS):
        raise _fail(stem, f"unknown axis {name!r}")
    integer = name in INTEGER_AXES
    kinds = (int,) if integer else (int, float)
    if (
        not isinstance(values, list)
        or len(values) != 3
        or any(isinstance(v, bool) or not isinstance(v, kinds) for v in values)
    ):
        raise _fail(stem, f"axis {name} needs three {'integers' if integer else 'numbers'}")
    low, middle, high = values
    if not (low < middle < high or low > middle > high):
        raise _fail(stem, f"axis {name} must run strictly up or strictly down")
    frozen = _frozen(name)
    if abs(middle - frozen) > 1e-9 * abs(frozen):
        raise _fail(stem, f"axis {name}: the middle value must be the frozen {frozen:.6g}")
    if name == "upper" and not all(1 <= v <= 99 for v in values):
        raise _fail(stem, "axis upper lies in 1 to 99")
    if integer:
        return name, (low, frozen, high)
    return name, (float(low), frozen, float(high))


def parse_card(stem: str, text: str, detectors: Container[str], root: Path) -> Card:
    """The card named ``stem``, checked against every rule of Decision D4."""
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError as err:
        raise _fail(stem, "not TOML") from err
    if set(data) != KEYS:
        raise _fail(stem, f"the keys must be exactly {', '.join(sorted(KEYS))}")
    if data["id"] != stem:
        raise _fail(stem, "id must equal the file name")
    title = data["title"]
    if not isinstance(title, str) or not title.strip():
        raise _fail(stem, "title must be a non-empty string")
    library = data["library"]
    if not (
        isinstance(library, str) and library.startswith(LIBRARY_DIR) and library.endswith(".md")
    ):
        raise _fail(stem, "library must be a docs/strategy-library/<name>.md path")
    if not (root / library).is_file():
        raise _fail(stem, f"library file {library} does not exist")
    detector = data["detector"]
    if not isinstance(detector, str) or detector not in detectors:
        raise _fail(stem, f"no detector {detector!r}")
    products = data["products"]
    if (
        not isinstance(products, list)
        or not products
        or any(not isinstance(p, str) or p not in PRODUCTS for p in products)
        or len(set(products)) != len(products)
    ):
        raise _fail(stem, "products must be distinct and drawn from GC, ES and NQ")
    axes = data["axes"]
    if not isinstance(axes, list) or len(axes) != 2:
        raise _fail(stem, "axes must hold exactly two tables")
    first, second = (_axis(stem, table) for table in axes)
    if first[0] == second[0]:
        raise _fail(stem, "the two axes must differ")
    ordered = tuple(p for p in PRODUCTS if p in products)
    return Card(stem, title, library, detector, ordered, (first, second))


def load_card(card_id: str, detectors: Container[str], root: Path | None = None) -> Card:
    """The card file ``tasks/edge-cards/<card_id>.toml`` under ``root`` (the repository if None)."""
    base = ROOT_DIR if root is None else root
    path = base / CARDS_DIR / f"{card_id}.toml"
    if not path.is_file():
        raise _fail(card_id, f"no card file {CARDS_DIR}/{card_id}.toml")
    return parse_card(card_id, path.read_text(encoding="utf-8"), detectors, base)
```

-> verify: `test_edge_card.py` passes 22 (3 plus 17 parameters plus 2); the tuner's two files pass
36 and 12; ruff on the two new files passes.

**3a mutations.** (1) In `wf.variants`, read `AXES[arm]` whatever `axes` is: the grid test fails.
(2) In `_axis`, return `middle` in place of `frozen`: the float-axis test fails, since
`0.66666666667` isn't `2/3`.

#### 3b. `scripts/edge_power.py` (Decisions D1 and D11)

**3b red** (`tests/scripts/test_edge_power.py`, new). Commit subject:
`test(edge): pin the power gate's arithmetic`.

```python
"""The edge screen's power gate (tasks/edge-process-2026-09-27.md, Decisions D1 and D11).

The module is loaded with ``importlib`` so the red commit passes ruff's import sort.
"""

from __future__ import annotations

import importlib
import math
from datetime import date, datetime, timedelta, timezone

import pytest

from scripts.first_screen_arms import Context, Firing
from scripts.first_screen_data import MinuteBar
from scripts.first_screen_features import Session, features_of

power = importlib.import_module("scripts.edge_power")

START = datetime(2026, 7, 19, 22, 0, tzinfo=timezone.utc)
DAY = date(2026, 7, 20)


def _flat_session():
    bars = tuple(
        MinuteBar(START + timedelta(minutes=m), "GCZ6", 100.0, 100.0, 100.0, 100.0, 1.0, 0.0)
        for m in range(1380)
    )
    return Session(DAY, "GCZ6", START, bars)


@pytest.mark.parametrize(
    ("t_mean", "family", "df", "n"), [(1.0, 2, 100, 1292), (2.0, 8, 236, 3609), (0.5, 4, 150, 776)]
)
def test_trades_needed_to_see_the_minimum_edge(t_mean, family, df, n):
    assert power.n_required(t_mean, family, df) == n


def test_minimum_detectable_edge():
    assert power.mde(2.0, 8, 236, 900) == pytest.approx(0.20023322283133024)
    assert power.mde(1.0, 2, 100, 400) == pytest.approx(0.17970928393264307)
    assert power.mde(1.0, 2, 100, 0) == math.inf


@pytest.mark.parametrize(
    ("sessions", "family", "share", "bar"),
    [
        (50, 2, 0.1, 2.939729818420928),
        (50, 2, 0.9, 2.05729676899035),
        (200, 8, 0.1, 3.2741083819932673),
        (200, 8, 0.9, 2.558691458202848),
    ],
)
def test_the_two_looks_split_the_error_rate(sessions, family, share, bar):
    assert power.look_bar(sessions, family, share) == pytest.approx(bar)


def test_expected_sessions_scale_the_admission_rate():
    assert power.expected_sessions(10, 20, 40) == pytest.approx(20.0)


def test_worst_case_keeps_an_entry_only_after_the_last_kept_one_held_240_minutes():
    at = datetime(2026, 7, 20, 14, 0, tzinfo=timezone.utc)
    items = [
        power.Free("GC", DAY, at, 960, 2.0),
        power.Free("GC", DAY, at + timedelta(minutes=240), 1200, 2.0),
        power.Free("GC", DAY, at + timedelta(minutes=241), 1201, 2.0),
        power.Free("ES", DAY, at + timedelta(minutes=10), 970, 2.0),
    ]
    assert power.worst_case(items) == [items[0], items[3], items[2]]


def test_free_firings_counts_only_firings_with_an_entry_and_a_geometry():
    session = _flat_session()
    ctx = Context(session, features_of(session), None, None, 930, 0.1, 9.0)
    firings = [
        Firing("A4", "LONG", 600, 99.0, None, 585),
        Firing("A4", "LONG", 1380, 99.0, None, 586),
        Firing("A4", "LONG", 700, 101.0, None, 587),
    ]
    found = power.free_firings(lambda c: firings, [ctx], "GC")
    assert found == [power.Free("GC", DAY, START + timedelta(minutes=600), 600, 2.0)]
```

The expected numbers are Premises row 43's. In the last test the first firing enters at 100 with
the floor stop, `d` 6 and reach 12; the second has no bar in its entry minutes; the third's stop is
above a long entry (`stop through`).

-> verify: `test_edge_power.py` reports `1 error` during collection, `ModuleNotFoundError: No
module named 'scripts.edge_power'`.

**3b green** (`scripts/edge_power.py`, new). Commit subject:
`feat(edge): count firings and the trades a test needs`.

```python
"""The power gate's arithmetic: firings counted without outcomes, and the trades a test needs.

The rules are Decisions D1 and D11 of ``tasks/edge-process-2026-09-27.md``.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from datetime import date, datetime
from math import ceil, inf, sqrt
from typing import NamedTuple, TypeVar

from scipy.stats import t as student_t

from scripts.first_screen_arms import Context, Firing
from scripts.first_screen_scoring import HORIZON, Trade, sized_entry

ALPHA = 0.05
KAPPA = 1.25
MIN_EDGE = 0.1
POWER = 0.8
LOOK1_SHARE = 0.1
FINAL_SHARE = 0.9
HORIZON_DAYS = 365


class Free(NamedTuple):
    """A firing counted without an outcome: where it enters and its reach over its stop."""

    product: str
    day: date
    entry_at: datetime
    minute: int
    ratio: float


Item = TypeVar("Item", Free, Trade)


def free_firings(
    detect: Callable[[Context], list[Firing]], contexts: Iterable[Context], product: str
) -> list[Free]:
    """Every firing with an entry bar and a geometry, in entry order; nothing is raced (D1)."""
    found = []
    for ctx in contexts:
        for firing in detect(ctx):
            sized = sized_entry(firing, ctx)
            if isinstance(sized, str):
                continue
            minute, bar, d, reach = sized
            found.append(Free(product, ctx.session.day, bar.at, minute, reach / d))
    return sorted(found, key=lambda f: f.entry_at)


def worst_case(items: Iterable[Item]) -> list[Item]:
    """P10 as if every trade held 240 minutes, within each product, in entry order (D1)."""
    last: dict[str, datetime] = {}
    kept = []
    for item in sorted(items, key=lambda x: (x.entry_at, x.product)):
        previous = last.get(item.product)
        if previous is None or item.entry_at > previous + HORIZON:
            kept.append(item)
            last[item.product] = item.entry_at
    return kept


def z_sum(family: int, df: float) -> float:
    """The final look's one-sided critical value plus the 80%-power quantile."""
    return float(student_t.isf(FINAL_SHARE * ALPHA / family, df) + student_t.isf(1 - POWER, df))


def n_required(t_mean: float, family: int, df: float) -> int:
    """Trades for 80% power to see ``MIN_EDGE`` when one trade's sd is ``KAPPA * sqrt(t_mean)``."""
    return ceil((z_sum(family, df) * KAPPA * sqrt(t_mean) / MIN_EDGE) ** 2)


def mde(t_mean: float, family: int, df: float, n: int) -> float:
    """The smallest net edge ``n`` trades see at 80% power; infinite under one trade."""
    if n < 1:
        return inf
    return z_sum(family, df) * KAPPA * sqrt(t_mean) / sqrt(n)


def look_bar(sessions: int, family: int, share: float) -> float:
    """A look's one-sided bar: ``share`` of ``ALPHA / family`` at ``sessions - 1`` df (D11)."""
    return float(student_t.isf(share * ALPHA / family, sessions - 1))


def expected_sessions(admitted: int, window_days: int, remaining_days: int) -> float:
    """Admitted sessions a calendar day of the window, times the calendar days to come."""
    return admitted / window_days * remaining_days
```

-> verify: `test_edge_power.py` passes 11; ruff on the two new files passes.

**3b mutations.** (1) In `n_required`, drop `KAPPA *`: the trades-needed test fails. (2) In
`worst_case`, use `>=` in place of `>`: the worst-case test fails, since the entry at +240 is kept.

### Step 4. The search, the report and the screen (red, green, red, green, red, green)

`scripts/edge_search.py` and `scripts/edge_report.py` import through the `scripts` namespace
package with no `sys.path` lines, like Step 3's modules; `scripts/edge_screen.py` is the entry
point and carries them, with `# noqa: E402` on each import after them, as `walk_forward_tuner.py`
does. Each new test file loads its module with `importlib`. All three new modules take today's
functions as they stand after Steps 1 and 2: `wf.folds(..., first=)`, `wf.variants(..., axes=)`,
`wf.point_label(..., axes=)`, `fs.contexts_for`, `fs.scored_trades(..., detect=, pull_end=,
slip_ticks=)`, `with_controls(..., pull_end=, slip_ticks=)` and `admitted_sessions(..., end=)`.

#### 4a. `scripts/edge_search.py` (Decision D7)

**4a red** (`tests/scripts/test_edge_search.py`, new). Commit subject:
`test(edge): pin the walk-forward search over grid and filter`.

```python
"""The edge screen's walk-forward search (tasks/edge-process-2026-09-27.md, Decision D7).

The module is loaded with ``importlib`` so the red commit passes ruff's import sort.
"""

from __future__ import annotations

import importlib
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from scripts.first_screen import CELLS
from scripts.first_screen_scoring import Trade

search = importlib.import_module("scripts.edge_search")

TZ = ZoneInfo("America/New_York")
ALL_POINTS = [(i, j) for i in range(3) for j in range(3)]
EVERY_PAIR = {(cell, cond) for cell in ALL_POINTS for cond in CELLS}


def _weekdays(start, count):
    days, day = [], start
    while len(days) < count:
        if day.weekday() < 5:
            days.append(day)
        day += timedelta(days=1)
    return days


DAYS = _weekdays(date(2026, 6, 3), 30)


def _trade(day, net, key=0, product="GC", hour=14, minute=950, hours=0.5):
    at = datetime(day.year, day.month, day.day, hour, tzinfo=timezone.utc)
    return Trade(
        arm="A4", product=product, day=day, side="LONG", key=key, entry_at=at, minute=minute,
        d=6.0, reach=12.0, kind="TIMEOUT", gross=net, net=net, exit_at=at + timedelta(hours=hours),
    )


def _grid(product="GC"):
    """Every grid point trading once a day at 14:00 UTC, entry minute 950, net 0."""
    return {
        cell: [_trade(day, 0.0, key=3 * cell[0] + cell[1], product=product) for day in DAYS]
        for cell in ALL_POINTS
    }


def _with_a_paying_close():
    raw = _grid()
    raw[(0, 0)] = raw[(0, 0)] + [_trade(day, 1.0, hour=20, minute=1300) for day in DAYS]
    return raw


def test_the_first_fold_tests_from_the_first_unseen_date():
    plan = search.plan_folds(tuple(DAYS), DAYS[22])
    assert [(len(f.train), f.test) for f in plan] == [
        (22, tuple(DAYS[22:27])),
        (27, tuple(DAYS[27:30])),
    ]


def test_p10_runs_within_each_product():
    day = DAYS[0]
    gc, es = _trade(day, 0.0, hours=2), _trade(day, 0.0, product="ES", hours=2)
    gc_late = _trade(day, 0.0, key=1, hour=15)
    assert search.per_product_p10([gc, es, gc_late]) == [es, gc]


def test_a_filter_that_pays_beats_all():
    plan = search.plan_folds(tuple(DAYS), DAYS[20])
    series, picks, w = search.walk_forward(
        _with_a_paying_close(), plan, {"GC": DAYS[20]}, EVERY_PAIR, TZ
    )
    assert [(p.pair, p.trades) for p in picks] == [
        (((0, 0), "close"), 20),
        (((0, 0), "close"), 25),
    ]
    assert [(t.day, t.minute) for t in series] == [(day, 1300) for day in DAYS[20:]]
    assert w == 10


def test_only_eligible_pairs_are_searched():
    plan = search.plan_folds(tuple(DAYS), DAYS[20])
    only_all = {(cell, "ALL") for cell in ALL_POINTS}
    series, picks, _ = search.walk_forward(
        _with_a_paying_close(), plan, {"GC": DAYS[20]}, only_all, TZ
    )
    assert [p.pair for p in picks] == [((0, 0), "ALL")] * 2
    assert len(series) == 20


def test_with_no_eligible_pair_a_fold_trades_the_frozen_point_under_all():
    plan = search.plan_folds(tuple(DAYS), DAYS[20])
    series, picks, _ = search.walk_forward(_grid(), plan, {"GC": DAYS[20]}, set(), TZ)
    assert [(p.pair, p.smoothed, p.trades) for p in picks] == [(search.FROZEN_PAIR, None, 0)] * 2
    assert [(t.day, t.key) for t in series] == [(day, 4) for day in DAYS[20:]]


def test_each_product_is_scored_only_from_its_own_unseen_date():
    gc, es = _grid(), _grid(product="ES")
    raw = {cell: gc[cell] + es[cell] for cell in ALL_POINTS}
    plan = search.plan_folds(tuple(DAYS), DAYS[20])
    series, _, _ = search.walk_forward(raw, plan, {"GC": DAYS[20], "ES": DAYS[25]}, EVERY_PAIR, TZ)
    expected = [("GC", d) for d in DAYS[20:25]] + [(p, d) for d in DAYS[25:] for p in ("ES", "GC")]
    assert [(t.product, t.day) for t in series] == expected


def test_a_training_trade_still_open_when_the_fold_starts_is_not_read():
    raw = _grid()
    held = [_trade(day, 0.0, hour=20, minute=1300) for day in DAYS[10:19]]
    held.append(_trade(DAYS[19], 100.0, hour=20, minute=1300, hours=30))
    raw[(2, 2)] = raw[(2, 2)] + held
    plan = search.plan_folds(tuple(DAYS), DAYS[20])
    _, picks, _ = search.walk_forward(raw, plan, {"GC": DAYS[20]}, EVERY_PAIR, TZ)
    assert picks[0].pair == ((1, 1), "ALL")
```

The arithmetic. `DAYS` runs 2026-06-03 to 07-14, so `DAYS[:20]` holds each weekday four times and
`DAYS[:25]` five times. In the paying-close test the first fold's training has, under `close`,
point (0, 0)'s 20 trades at +1.0 and no other point, so its objective is `20 / 50 = 0.4` and its
smoothed score `0.4 / 3 = 0.133`; under `ALL` point (0, 0) has 40 trades summing 20, `20 / 70`,
smoothed `0.095`; `cash_open` scores 0 everywhere; each weekday holds 8 trades of (0, 0) and 4 of
the rest, under 10, so no score. The second fold gives `close` `25 / 55 / 3 = 0.152` against the
weekdays' `(5 / 40) / 3 = 0.042` and `ALL`'s `(25 / 80) / 3 = 0.104`. Each close trade exits at
20:30 UTC, before the next fold's first session opens at 22:00 UTC. In the held-trade test the
+100 trade exits 30 hours after 20:00 UTC on 06-30, after the first fold's cutoff (22:00 UTC on
06-30), so point (2, 2) under `close` keeps 9 trades, under 10: every live score is 0 and the tie
goes to the frozen point under the first filter, `ALL`.

-> verify: `python -m pytest tests/scripts/test_edge_search.py -q` reports `1 error` during
collection, `ModuleNotFoundError: No module named 'scripts.edge_search'`.

**4a green** (`scripts/edge_search.py`, new). Commit subject:
`feat(edge): search a card's grid and filters walk-forward`.

```python
"""The walk-forward search for a card's best conditions (Decision D7).

The rules are Decision D7 of ``tasks/edge-process-2026-09-27.md``: the tuner's anchored folds,
objective and grid choice, crossed with the first screen's ten filters.
"""

from __future__ import annotations

from bisect import bisect_left
from collections import defaultdict
from datetime import date
from typing import NamedTuple
from zoneinfo import ZoneInfo

from scripts import edge_power as ep
from scripts import first_screen as fs
from scripts import walk_forward_tuner as wf
from scripts.first_screen_data import session_start
from scripts.first_screen_scoring import Trade, take_non_overlapping

Pair = tuple[wf.Cell, str]
FROZEN_PAIR: Pair = (wf.FROZEN_CELL, "ALL")


class Pick(NamedTuple):
    fold: wf.Fold
    pair: Pair
    smoothed: float | None
    trades: int


def per_product_p10(trades: list[Trade]) -> list[Trade]:
    """P10 within each product, the products' trades merged in entry order (D2)."""
    by_product: dict[str, list[Trade]] = defaultdict(list)
    for trade in trades:
        by_product[trade.product].append(trade)
    taken = [t for group in by_product.values() for t in take_non_overlapping(group)]
    return sorted(taken, key=lambda t: (t.entry_at, t.product, t.side, t.key))


def plan_folds(days: tuple[date, ...], first_unseen: date) -> list[wf.Fold]:
    """The tuner's anchored folds, the first testing from the earliest unseen date (D7)."""
    return wf.folds(days, bisect_left(days, first_unseen))


def walk_forward(
    raw: dict[wf.Cell, list[Trade]],
    plan: list[wf.Fold],
    unseen: dict[str, date],
    eligible: set[Pair],
    tz: ZoneInfo,
) -> tuple[list[Trade], list[Pick], int]:
    """The picked pairs' unseen test trades after P10, the picks, and W (D7, D11)."""
    tagged = {cell: [(t, fs.cells_of(t)) for t in trades] for cell, trades in raw.items()}
    chosen: list[Trade] = []
    picks = []
    for fold in plan:
        cutoff = session_start(fold.test[0], tz)
        train = set(fold.train)
        best: tuple[float, Pair, int] | None = None
        for cond in fs.CELLS:
            inside = {
                cell: per_product_p10(
                    [
                        t
                        for t, conds in pairs
                        if cond in conds and t.day in train and t.exit_at < cutoff
                    ]
                )
                for cell, pairs in tagged.items()
            }
            scores = {
                cell: wf.objective(trades) if (cell, cond) in eligible else None
                for cell, trades in inside.items()
            }
            if all(score is None for score in scores.values()):
                continue
            cell = wf.choose(scores)
            value = wf.smoothed(scores)[cell]
            if best is None or value > best[0] + wf.TIE:
                best = (value, (cell, cond), len(inside[cell]))
        if best is None:
            pick = Pick(fold, FROZEN_PAIR, None, 0)
        else:
            pick = Pick(fold, best[1], best[0], best[2])
        picks.append(pick)
        (cell, cond), test = pick.pair, set(fold.test)
        chosen += [
            t
            for t, conds in tagged[cell]
            if t.day in test and t.day >= unseen[t.product] and cond in conds
        ]
    return per_product_p10(chosen), picks, len(ep.worst_case(chosen))
```

`fs.cells_of` reads only `minute` and `day`, so it takes a `Trade` here and a `Free` in Step 4c.
`wf.choose` already returns the frozen point when a filter has no live score, and `wf.smoothed`
counts a missing neighbour as 0; both are used unchanged.

-> verify: `test_edge_search.py` passes 7; `test_walk_forward_tuner.py` passes 36; ruff on the two
new files passes.

**4a mutations.** (1) Replace `for cond in fs.CELLS:` with `for cond in ("ALL",):`: the
paying-close test fails. (2) Delete `and t.exit_at < cutoff`: the held-trade test fails, the pick
becoming `((2, 2), "close")`. (3) Delete `and t.day >= unseen[t.product]`: the unseen-date test
fails, since ES's trades on `DAYS[20:25]` join the series.

#### 4b. `scripts/edge_report.py` (Decisions D11, D13 and D14)

**4b red** (`tests/scripts/test_edge_report.py`, new). Commit subject:
`test(edge): pin a look's statistics, verdict and ranking`.

```python
"""The edge screen's report (tasks/edge-process-2026-09-27.md, Decisions D11, D13 and D14).

The module is loaded with ``importlib`` so the red commit passes ruff's import sort.
"""

from __future__ import annotations

import hashlib
import importlib
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone

import pytest

from scripts.first_screen_scoring import Trade
from scripts.score_state_expectancy import CellStats

report = importlib.import_module("scripts.edge_report")

D1, D2, D3 = date(2026, 9, 1), date(2026, 9, 2), date(2026, 9, 3)
HORIZON = date(2027, 9, 30)


def _trade(day, net):
    at = datetime(day.year, day.month, day.day, 14, tzinfo=timezone.utc)
    return Trade(
        arm="A4", product="GC", day=day, side="LONG", key=0, entry_at=at, minute=950, d=6.0,
        reach=12.0, kind="TIMEOUT", gross=net, net=net, exit_at=at + timedelta(minutes=30),
        control=0.0,
    )


def _look(e_net, t):
    stats = CellStats(
        n=40, sessions=20, win_rate=0.5, avg_win=None, avg_loss=None, e_gross=e_net, e_net=e_net,
        e_ctrl=-0.1, z0=t, zc=t, ambiguous=0,
    )
    return report.LookStats(stats, 20, 20, 0.1, t, t, e_net, 0.1)


def _row(card, look, per_session):
    return {
        "card": card, "look": str(look), "e_net": "0.100000" if per_session else "",
        "se_net": "0.100000", "per_session": per_session, "se_session": "0.200000",
        "sessions": "41", "dates": "41",
    }


def test_net_r_a_session_is_a_ratio_with_its_se_clustered_by_date():
    ratio, se = report.per_session([_trade(D1, 1.0), _trade(D2, -0.5)], {D1: 2, D2: 1, D3: 3})
    assert ratio == pytest.approx(0.08333333333333333)
    assert se == pytest.approx(0.21381672664362017)


@pytest.mark.parametrize(
    ("done1", "w", "through", "look"),
    [
        (False, 2, date(2026, 10, 7), 0),
        (False, 3, date(2026, 10, 7), 1),
        (True, 5, date(2026, 10, 7), 0),
        (True, 6, date(2026, 10, 7), 2),
        (False, 7, date(2026, 10, 7), 2),
        (True, 4, HORIZON, 2),
    ],
)
def test_the_look_is_set_by_w_and_the_horizon(done1, w, through, look):
    assert report.look_number(done1, w, 3, 6, through, HORIZON) == look


@pytest.mark.parametrize(
    ("look", "e_net", "t", "look1_confirmed", "expected"),
    [
        (1, 0.2, 3.0, False, "confirmed"),
        (1, -0.05, 3.0, False, "retired"),
        (1, 0.0, 3.0, False, "retired"),
        (1, 0.05, 1.0, False, "accruing"),
        (1, None, None, False, "accruing"),
        (2, 0.2, 3.0, False, "confirmed"),
        (2, 0.05, 1.0, True, "confirmed"),
        (2, 0.05, 1.0, False, "not confirmed"),
        (2, None, None, False, "not confirmed"),
    ],
)
def test_the_verdict_of_a_look(look, e_net, t, look1_confirmed, expected):
    stats = None if e_net is None else _look(e_net, t)
    assert report.verdict(look, stats, 2.5, look1_confirmed) == expected


def test_the_digest_reads_the_series_up_to_through_at_six_places():
    first, late = _trade(D1, 1.0), _trade(D3, 2.0)
    assert report.digest([], D1) == hashlib.sha256(b"").hexdigest()
    assert report.digest([first, late], D1) == report.digest([first], D1)
    assert report.digest([replace(first, net=1.000001)], D1) != report.digest([first], D1)


def test_the_ranking_takes_each_cards_latest_look_by_net_r_a_session():
    looks = [
        _row("C", 1, "9.900000"),
        _row("A", 1, "0.300000"),
        _row("B", 2, "-0.100000"),
        _row("C", 2, "0.500000"),
        _row("D", 0, ""),
    ]
    out = report.ranked(looks)
    assert [(r.row["card"], r.row["per_session"]) for r in out] == [
        ("C", "0.500000"),
        ("A", "0.300000"),
        ("B", "-0.100000"),
    ]
    assert out[0].e_half == pytest.approx(0.2498855818693542)
    assert out[0].session_half == pytest.approx(0.4997711637387084)
```

The arithmetic. Net R a session: the summed net is 0.5 over 6 product-sessions, so the ratio is
`0.5 / 6`; the residuals `X_d - R * s_d` are 0.8333, -0.5833 and -0.25, their squares sum to
1.0972, and `sqrt(3 / 2 * 1.0972) / 6 = 0.2138`. A look-1 row with `t` 3.0 above the bar but E net
at or under zero retires, so the E net check, not the t, decides those two rows. The half-widths
are `t.isf(0.025 / 3, 40) = 2.498855818693542` (Premises row 43) times the SEs 0.1 and 0.2.

-> verify: `python -m pytest tests/scripts/test_edge_report.py -q` reports `1 error` during
collection, `ModuleNotFoundError: No module named 'scripts.edge_report'`.

**4b green** (`scripts/edge_report.py`, new). Commit subject:
`feat(edge): compute a look's statistics and write the ranking`.

```python
"""A look's statistics, verdict and digest, and the ranking and results the edge screen writes.

The rules are Decisions D11, D13 and D14 of ``tasks/edge-process-2026-09-27.md``.
"""

from __future__ import annotations

import hashlib
from collections import Counter, defaultdict
from datetime import date
from math import sqrt
from statistics import fmean
from typing import NamedTuple

import numpy as np
from scipy.stats import t as student_t

from scripts import first_screen as fs
from scripts import walk_forward_tuner as wf
from scripts.edge_search import Pick
from scripts.first_screen_data import PRODUCTS
from scripts.first_screen_scoring import Trade
from scripts.score_episode_outcomes import table
from scripts.score_state_expectancy import CellStats, cell_stats, clustered_se

TIMING_HEADERS = ["filter", "n", "G", "E net"]
RANKED_HEADERS = [
    "rank", "card", "products", "verdict", "viable", "look", "through", "n", "G", "S",
    "trades a session", "E net (interval)", "net R a session (interval)", "E ctrl", "t0", "tc",
    "bar", "conditions chosen", "E net by product",
]
ACCRUING_HEADERS = ["card", "products", "through", "W", "look 1 at", "n_req", "horizon"]
PARKED_HEADERS = [
    "card", "products", "projected trades", "n_req at the gate", "minimum detectable edge",
]
RESULTS_TITLE = (
    "# Edge screen results\n\n"
    "One section a look run that recorded a look-1 or look-2 row, appended and never rewritten "
    "(`tasks/edge-process-2026-09-27.md`, Decision D14).\n"
)


class LookStats(NamedTuple):
    stats: CellStats
    product_sessions: int
    dates: int
    se_net: float
    t0: float
    tc: float
    per_session: float
    se_session: float


class Ranked(NamedTuple):
    row: dict[str, str]
    e_half: float
    session_half: float


def per_session(series: list[Trade], product_days: dict[date, int]) -> tuple[float, float]:
    """Net R a product-session over the dates of ``product_days``, SE clustered by date (D14)."""
    summed: dict[date, float] = defaultdict(float)
    for trade in series:
        summed[trade.day] += trade.net
    sessions = sum(product_days.values())
    ratio = sum(summed.values()) / sessions
    spread = sum((summed[day] - ratio * s) ** 2 for day, s in product_days.items())
    dates = len(product_days)
    return ratio, sqrt(dates / (dates - 1) * spread) / sessions


def look_stats(series: list[Trade], product_days: dict[date, int]) -> LookStats | None:
    """A look's pooled statistics, or None under two dates with a trade (D2, D14)."""
    if not series:
        return None
    stats = cell_stats(fs._rows(series))
    g = stats.sessions
    if g < 2:
        return None
    se_net = clustered_se([t.net for t in series], [t.day for t in series]) * sqrt(g / (g - 1))
    ratio, se_session = per_session(series, product_days)
    return LookStats(
        stats,
        sum(product_days.values()),
        len(product_days),
        se_net,
        fs.cr1(stats.z0, g),
        fs.cr1(stats.zc, g),
        ratio,
        se_session,
    )


def look_number(
    done1: bool, w: int, look1_at: int, n_req: int, through: date, horizon: date
) -> int:
    """The look a run records: 2 at ``n_req`` or the horizon, 1 at ``look1_at``, else 0 (D11)."""
    if w >= n_req or through >= horizon:
        return 2
    if not done1 and w >= look1_at:
        return 1
    return 0


def verdict(
    look: int, stats: LookStats | None, bar: float | None, look1_confirmed: bool
) -> str:
    """Look 1: confirmed, retired or accruing. Look 2: confirmed or not confirmed (D11)."""
    passed = (
        stats is not None
        and bar is not None
        and fs.passes(stats.stats, stats.t0, stats.tc, bar)
    )
    if look == 2:
        return "confirmed" if look1_confirmed or passed else "not confirmed"
    if passed:
        return "confirmed"
    if stats is not None and stats.stats.e_net <= 0:
        return "retired"
    return "accruing"


def slot_p(series: list[Trade]) -> float:
    """P12's slot permutation p, net R shuffled within each product's session (D3)."""
    values = np.array([t.net for t in series])
    slots = np.array([t.slot for t in series])
    sessions = np.array(
        [PRODUCTS.index(t.product) * 1_000_000 + t.day.toordinal() for t in series]
    )
    return fs.permutation_p(values, slots, sessions)


def digest(series: list[Trade], through: date) -> str:
    """SHA-256 of the chosen series up to ``through``, one line a trade, net to six places (D13)."""
    lines = "".join(
        f"{t.product},{t.day},{t.entry_at.isoformat()},{t.side},{t.key},{t.kind},{t.net:.6f}\n"
        for t in series
        if t.day <= through
    )
    return hashlib.sha256(lines.encode("utf-8")).hexdigest()


def by_product(series: list[Trade]) -> str:
    """Each product's E net and n, ``GC=0.123/45;ES=...``: reported, not tested (D2)."""
    grouped: dict[str, list[float]] = defaultdict(list)
    for trade in series:
        grouped[trade.product].append(trade.net)
    return ";".join(
        f"{p}={fmean(grouped[p]):.3f}/{len(grouped[p])}" for p in PRODUCTS if p in grouped
    )


def conditions(picks: list[Pick], detector: str, axes: wf.Axes) -> str:
    """Each chosen pair with the folds that chose it, the most frequent first (D14)."""
    counts = Counter(pick.pair for pick in picks)
    return "; ".join(
        f"{wf.point_label(detector, cell, axes=axes)} under {cond}, {k} of {len(picks)} folds"
        for (cell, cond), k in counts.most_common()
    )


def ranked(looks: list[dict[str, str]]) -> list[Ranked]:
    """Each card's latest look-1 or look-2 row with statistics, by net R a session (D14)."""
    latest: dict[str, dict[str, str]] = {}
    for row in looks:
        if row["look"] in ("1", "2") and row["e_net"]:
            latest[row["card"]] = row
    rows = sorted(latest.values(), key=lambda r: (-float(r["per_session"]), r["card"]))
    k = len(rows)
    return [
        Ranked(
            row,
            float(student_t.isf(0.025 / k, int(row["sessions"]) - 1)) * float(row["se_net"]),
            float(student_t.isf(0.025 / k, int(row["dates"]) - 1)) * float(row["se_session"]),
        )
        for row in rows
    ]


def _interval(value: str, half: float) -> str:
    centre = float(value)
    return f"{centre:.3f} ({centre - half:.3f} to {centre + half:.3f})"


def ranking(registry: list[dict[str, str]], looks: list[dict[str, str]], stamp: str) -> str:
    """The text of ``tasks/edge-ranking.md``: the Ranked, Accruing and Parked tables (D14)."""
    products = {row["card"]: row["products"].replace(";", ", ") for row in registry}
    top = ranked(looks)
    ranked_rows = [
        [
            str(place), r.row["card"], products[r.row["card"]], r.row["verdict"],
            r.row["viable"], r.row["look"], r.row["through"], r.row["n"], r.row["sessions"],
            r.row["product_sessions"],
            f"{int(r.row['n']) / int(r.row['product_sessions']):.3f}",
            _interval(r.row["e_net"], r.e_half), _interval(r.row["per_session"], r.session_half),
            r.row["e_ctrl"], r.row["t0"], r.row["tc"], r.row["bar"], r.row["conditions"],
            r.row["by_product"],
        ]
        for place, r in enumerate(top, start=1)
    ]
    shown = {r.row["card"] for r in top}
    last = {row["card"]: row for row in looks}
    accruing = [
        [
            row["card"], products[row["card"]], last.get(row["card"], row)["through"],
            last[row["card"]]["w"] if row["card"] in last else "-", row["look1_at"],
            row["n_req"], row["horizon"],
        ]
        for row in registry
        if row["status"] == "screened" and row["card"] not in shown
    ]
    parked = [
        [row["card"], products[row["card"]], row["projected"], row["n_req"] or "-", row["mde"]]
        for row in registry
        if row["status"] == "parked"
    ]
    parts = [
        "# Edge screen ranking",
        f"Written {stamp} from `tasks/edge-registry.csv` and `tasks/edge-looks.csv` "
        "(`tasks/edge-process-2026-09-27.md`, Decision D14). Cards rank by net R a session; the "
        "verdict says which are confirmed, and the intervals are simultaneous over the ranked cards.",
        "## Ranked",
        table(ranked_rows, RANKED_HEADERS),
        "## Accruing",
        table(accruing, ACCRUING_HEADERS),
        "## Parked",
        table(parked, PARKED_HEADERS),
    ]
    return "\n\n".join(parts) + "\n"


def timing_rows(series: list[Trade]) -> list[list[str]]:
    """The ten filters' n, G and E net on a scored series: reported, not tested (D14)."""
    grouped: dict[str, list[Trade]] = defaultdict(list)
    for trade in series:
        for cond in fs.cells_of(trade):
            grouped[cond].append(trade)
    rows = []
    for cond in fs.CELLS:
        members = grouped[cond]
        mean = fmean(t.net for t in members) if members else None
        rows.append([cond, str(len(members)), str(len({t.day for t in members})), fs._num(mean)])
    return rows


def card_block(row: dict[str, str], series: list[Trade], slot_bar: float) -> str:
    """One card's part of a look run's section of the results file (D14)."""
    runs = fs.runs_summary(fs.session_wins(series))
    parts = [
        f"### {row['card']}, look {row['look']}, through {row['through']}",
        f"Verdict **{row['verdict']}**, viable {row['viable']}. n {row['n']}, G {row['sessions']}, "
        f"S {row['product_sessions']}; E net {row['e_net']} (SE {row['se_net']}), E ctrl "
        f"{row['e_ctrl']}, t0 {row['t0']}, tc {row['tc']}, bar {row['bar']}; net R a session "
        f"{row['per_session']} (SE {row['se_session']}).",
        f"Conditions chosen: {row['conditions']}.",
        f"E net and n by product, reported and not tested: {row['by_product']}.",
        table(timing_rows(series), TIMING_HEADERS),
        f"Winning and losing sessions: {runs.sessions} sessions, {runs.wins} won, {runs.runs} "
        f"runs, longest win {runs.longest_win}, longest loss {runs.longest_loss}, "
        f"z {fs._num(runs.z, 2)}.",
    ]
    if row["slot_p"]:
        p = float(row["slot_p"])
        parts.append(f"Slot permutation p {p:.5f} against its bar {slot_bar:.5f}.")
        if p <= slot_bar:
            parts.append(table(fs.slot_rows(series), fs.SLOT_HEADERS))
    return "\n\n".join(parts)


def results_section(run_at: str, head: str, blocks: list[str]) -> str:
    """One look run's dated section of ``tasks/edge-results.md`` (D14)."""
    return "\n\n".join([f"## Look run {run_at}", f"Code at `{head}`.", *blocks]) + "\n"
```

The first screen's private helpers `fs._rows` and `fs._num` are already called from the tuner
(`scripts/walk_forward_tuner.py:320`), and ruff selects no private-access rule (`pyproject.toml`
`[tool.ruff.lint] select`). `slot_p` shuffles within each product's session, not within a date:
P12 shuffled within a product's session date, and a shuffle across products on one date would
read a difference between products as a difference between slots.

-> verify: `test_edge_report.py` passes 18 (1, 6, 9, 1 and 1); `test_edge_search.py` passes 7;
ruff on the two new files passes.

**4b mutations.** (1) In `per_session`, drop `dates / (dates - 1) *`: the ratio test fails (SE
0.1746). (2) In `verdict`, drop `look1_confirmed or`: the verdict row `(2, 0.05, 1.0, True)`
fails. (3) In `digest`, delete `if t.day <= through`: the digest test fails. (4) In `ranked`, sort
on `float(r["per_session"])` without the minus: the ranking test fails.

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

Notes from the second run, against `main` at `42a94967` (PowerShell printed the sha at 14:22:57Z and
14:35:54Z). Every scratch script named here is in the session scratchpad and reads only; its method
is stated so it can be rebuilt from this file.

- **Reruns this run, so the premises below are measured by this run.** `stop_slippage_final.sql`
  (the text is in Decision S) ran at 14:38:27Z in 28.4 s: events GC 9,942, ES 9,910, NQ 12,250;
  measured 6,388, 4,585, 5,754; measured days 61, 48, 48; mean 0.720, 0.059, 1.234 ticks; p90 2, 0,
  3; p99 6, 2, 11.47; max 57, 13, 109. The "70 days" and "55 days" of the superseded note came from
  the lost query and are wrong for this one. `admission_rule.py` (12.6 s) reproduces the first
  run's result exactly: the causal median adds ES 06-05 and 06-09 to 06-12 and NQ 06-05 and 06-08
  to 06-12, and the whole-window rule cut at 06-30 flips ES 06-12 only. `calibrate.py` (54.9 s,
  its slip constants updated to Decision S's means) reproduces every count, rate and sd of the
  first run's "Per-product calibration" note; the stop charge per trade is now 0.0005 R (F1 ES) to
  0.0175 R (F4 NQ), and F4 GC 0.0042 R with 99 stop exits of 263 and no gap.
- **The sd model's constant** (`calibrate_ctrl.py`, 49.6 s, this run). Method: the first screen's
  `score_sessions(product, bars, admitted, "discovery")`, each arm's trades per product and pooled
  over products; `clustered_se(values, days) * sqrt(G / (G - 1)) * sqrt(n)` for `net` and for
  `net - control`, divided by `sqrt(mean reach / d)`. Over the 12 cells with n >= 30, the constant
  for `net` runs 0.745 (F4 NQ) to 1.198 (A5 GC) and for `net - control` 0.740 (A4 ES) to 1.242
  (A5 GC). Pooled: F4 0.885 and 0.952, A4 0.929 and 0.911, A5 1.073 and 1.155. The gate uses 1.25,
  the largest of the 24 rounded up (Decision D1).
- **Two looks cost little** (`plan_arith.py`, pure arithmetic, normal approximation, this run).
  Trades for 80% power at the final look, against one look at `0.05 / F`: the 0.1 / 0.9 split
  costs x1.032 at F 2, x1.022 at F 8, x1.018 at F 24; an equal split costs x1.211, x1.147, x1.118;
  O'Brien-Fleming (bars `c sqrt 2` and `c`, correlation `sqrt 0.5`, solved by `brentq`) costs
  x1.013, x1.003, x1.001 but its look-1 bar is 2.797, 3.539 and 4.054 against the split's 2.807,
  3.227 and 3.529. Retiring at look 1 when E net <= 0 at half of n_req retires a true +0.1 R edge
  with probability 0.0221 at F 2, 0.0085 at F 8, 0.0041 at F 24.
- **Batch 1's expected gate** (`plan_arith.py`, from the discovery rates above, kappa 1.25, F_gate
  8, horizon 2027-09-24, forward sessions = admitted / calendar days of the window x 365). Admission
  rates GC 0.650, ES 0.526, NQ 0.534 a calendar day, so about 237, 192 and 195 forward sessions.
  Projected worst-case counts at the horizon: F1 50 against n_req 2,976 (MDE 0.775 R), F4 1,771
  against 1,369 (MDE 0.088 R), A4 873 against 3,604 (MDE 0.203 R), A5 659 against 3,604 (MDE
  0.234 R). So on the frozen point under ALL, F4 is expected to be screened and F1, A4 and A5
  parked. This is a projection for the operator; the harness computes the gate from counted
  firings (Decision D1).
- **The expiry-week rule on GC** (`admission_calendar_gc.py`, this run). Applied to P5's GC dates,
  "the front contract's calendar `expiry_date` falls in the date's Monday-to-Friday week" would drop
  2026-05-26 (GCM6, expiry 05-27), 07-27 and 07-28 (GCQ6, expiry 07-29). P4 never dropped GC's
  expiry week, so the rule stays ES and NQ only.
- **The calendar rule on ES and NQ** (`admission_calendar.py`, 6.9 s, this run): P5's whole-window
  rule with `EXPIRY_WEEK` replaced by the calendar week admits GC 115, ES 61 and NQ 62 dates, each
  list identical to P5. On 09-18 the stored front is already Z6, so the calendar rule keeps that
  date where the constant dropped it; P5 drops 09-18 anyway on a hole (86 minutes). Forward, the
  rule reads "the stored front contract is in its own expiry week".
- **The unit tests don't pin `EXPIRY_WEEK` by name.** `Grep` of `tests/` for `EXPIRY_WEEK` returns
  nothing; `tests/scripts/test_first_screen_data.py:114-125` builds an ESU6 date of 2026-09-15 and
  expects it dropped, and ESU6's calendar expiry is 2026-09-18, in the same week, so the test holds
  under the calendar rule unchanged.
- **Both tracked outputs reproduce from `main` today** (`repro_baseline.py`, started 14:43:30Z,
  finished 14:47:03Z, exit 0, stderr empty). Method: pull every product with `pull_sql`, admit with
  `admitted_sessions` and `check_admitted`; compare `wf.trades_csv(wf.tune(*gc))` with the tracked
  `tasks/walk-forward-tuner-trades.csv` as strings (True, 559 lines each, 167.0 s); then compare
  `fs.cells_csv("discovery", [r for p in PRODUCTS for r in fs.product_cells(fs.score_sessions(p,
  bars, admitted, "discovery"), fs.FAMILY)])` with `tasks/first-screen-cells-discovery.csv` (True,
  121 lines each, 211.2 s cumulative). This is the prefactor's proof instrument (Step 1.8): the same
  two comparisons after the prefactor must still print True. Both take far past Cline's 30 s, so
  they are the caller's.
