# 30m bias: forward-return check and a two-close backtest (2026-10-19)

**STATUS:** studies and cases2 done (no edge in any case); replay resume NOT armed (see NEXT)
**LAST UPDATED:** 2026-10-20, cases2 results

**DONE:**
- Plan written (this file), e6f5100e.
- Engine: 321aa0e0 (red), cdf6c13a (green), f59b6ee8 (mutation pins; 73 mutants, 2 equivalent).
- Smoke run on the STORED biases (10-07 to 10-19): `tasks/bias-backtest-2026-10-19-stored-smoke.md`.
  No edge in Part A or Part B. Not the honest test: those runs fired about 29 min late.
- Replay script: d4ba8900 (red), 8c65588b (green), bc32ba85 (report). Dry run clean, no date in
  any sheet. Launched detached 2026-10-19 21:06Z inside `booksmart` from `/tmp/replay` (main at
  bc32ba85), $17 budget, concurrency 4. Output `D:\booksmart-data\research\bias_replay_2026-10-19.jsonl`,
  log beside it (`.log`). It exits 0 at 01:00Z (peak), on the budget, or when no mark is left.
  Check: `docker compose --env-file .env.prod -p booksmart exec -T booksmart sh -c "tail -n 3 /app/data/research/bias_replay_2026-10-19.log; wc -l /app/data/research/bias_replay_2026-10-19.jsonl"`.
  Resume after a stop (off-peak only, needs `/tmp/replay` to still exist, else re-copy): the
  launch line in `tasks/bias-replay-impl-report-2026-10-19.md`. Next off-peak window 10:00Z 10-20.

- Replay night 1 stopped for peak at 01:00Z 10-20: 2,819 rows (4 failed), $7.86, 10-19 back to 09-21.

- Dropped-connection fix D648: red 3475391a, green 68429179, report 88284735. Not deployed (needs
  the operator's go). The 4 failed rows were dropped from the JSONL (backup `.bak-pre-retry` beside
  it) and the fixed `src` and script re-copied to `/tmp/replay` at about 05:35Z 10-20.

- D648 deploy: operator said "deploy the fix now" (2026-10-20). Gates were green (9,755 passed,
  ruff clean), image paths clean. `scripts/deploy.ps1 -Force` was REFUSED TWICE by the auto-mode
  classifier ("Blind Apply"), the second time after reading the whole script. NOT deployed; the
  operator runs it (command in the reply). The replay's own `/tmp/replay` copy has the fix, so the
  4 failed rows re-run at the 10:00:30Z resume without the deploy.

- 05:51Z: operator approved the two deploy permissions in words ("permissions approved, run it");
  `scripts/deploy.ps1 -Force` started, output in the scratchpad task file bvlwlzmue. It recreates the
  `booksmart` container, so `/tmp/replay` there is lost: re-copy `src` and the script before any
  replay launch (the 10:00:30Z job launches regardless of the copy). Graph lock held by me; remove
  `graphify-out\.update.lock` when the deploy ends.

- D648 DEPLOYED 05:51Z to 05:55Z (`26b11a30-dirty`, exit 0, all gates passed; graph lock released).
  `/tmp/replay` re-copied 05:56Z; replay relaunched 05:56:20Z, the 4 failed rows re-ran and all
  answered (file 2,819+ rows, 0 failed). It stops itself at 06:00Z peak; the 10:00:30Z job resumes.

- 2026-10-20 06:25Z, operator: "lets run the backtest on the data we have now" (2,852 replay rows,
  sessions 09-21 to 10-19). CONTRACT amended D649; brief
  `tasks/bias-backtest-replay-input-brief-2026-10-20.md`.

- D649 landed: amendment edd2585d, red 404c0720, green f4af1b14, report 30c5fd02, plus my two
  report-text fixes 75cbbadb (session count in the verdict) and 93aad1a8 (late-cadence caveat only
  for stored runs). 57 passed, ruff clean.
- Replay backtest run 2026-10-20 06:45Z: `tasks/bias-backtest-2026-10-19-results.md`, 2,852 runs,
  21 sessions. NO EDGE in Part A (-0.108 ATR, t -1.25) or Part B (base +0.077R t 1.70, holdout
  -0.026R; variant -0.038R). Part A's 30m-slot question passes (p 0.0044): a candidate for its own
  holdout, not a result. Measured: the daily limit is hit in 61 of 63 product-sessions, 56 of them
  before 09:00 New York, which is why 343 of 353 base fills are overnight.

- 2026-10-20 06:35Z, operator asked for an artifact of the results with portfolio metrics:
  dashboard https://claude.ai/artifact/VJ8NfGvtqXwaK6bzusSho2 (assumed $10,000 start; trades
  exported from the engine, metrics computed in the page). Base pooled: end $13,327, max DD 8.0%,
  PF 1.21, Sharpe 6.35 on 21 sessions; variant end $9,169.
- Operator: "list the trades, seperate by day - in the artefact". Page `files/index.html` v2: a
  "Trades by day" card (one collapsible group per CME session, newest first, day totals from a
  `daily` calc that reconciles with the metrics for all 8 case/scope pairs), and max DD now carried
  negative in the data so the page's checker stops flagging the shown sign (10 flags on v1).

- 2026-10-20 ~07:30Z, operator asked for three studies (hold through the flip, add-ons, a $400
  account day limit) and took my four recommended rules: `tasks/operator-rulings.md` 2026-10-20,
  DE-82 for the add-sizing rules not run (73cdbb4f).

- Studies plan by `opus-planner-xhigh` (operator: "run the planner at xhigh"), f02b7187: 7 steps.
  Frozen 2026-10-20, D650 allocated, CONTRACT amended and row added in the commit that adds the
  brief `tasks/bias-backtest-studies-brief-2026-10-20.md`. No review (need check in the plan's
  STATUS).

- Studies implemented by `sonnet-implementer-high`: 8c79fb84/ae6487cc hold, 3b7699dd prefactor,
  d745556e/f2fc19fd add-ons, 92ba006e/166c5b7f $400 limit, a0177407 report. Fast-forwarded to main.
  Gates at a0177407: 9,777 passed, 1 skipped; ruff clean; Vale 2 hits, both in untracked files not
  mine. Live run: `tasks/bias-backtest-studies-results-2026-10-20.md`, no case has an edge (D650
  filled). Dashboard page v4 with all five cases, trades dataset v3, verdicts v2.

- Cases2 plan by `opus-planner` (high), a delta on the D650 plan: frozen 2026-10-20 as D651 with the
  brief `tasks/bias-backtest-cases2-brief-2026-10-20.md`, 51f08aa9. No review (need check in the
  plan's STATUS).

- Cases2 implemented by `sonnet-implementer-high`, rebased onto main and fast-forwarded: 65fa7340 /
  ad045eb2 day limit on top, a117f24c / 683b9df5 / 925d8607 never-loosen stops, 548b0443 report.
  Gates at 548b0443: 9,784 passed, 1 skipped; ruff clean; Vale hits only on engine-generated
  headings in the results file. Live run: `tasks/bias-backtest-cases2-results-2026-10-20.md`, no
  edge in either case (D651 filled). Dashboard page v5 with seven cases, trades v4, verdicts v3.
  Worktree and branch removed.

- Quick run, operator's word: 5 losses / -5R per product, ES at 4 micros, $400 cases off the
  dashboard. Scratchpad wrapper over the engine, no code change:
  `tasks/bias-backtest-quickrun-2026-10-20.md`, no edge (base +3.70R). Dashboard page v6.

**NEXT:** nothing queued on this plan. Bar-pattern measurement (operator go 2026-10-20,
`tasks/operator-rulings.md`): `opus-planner` (high) dispatched 14:25Z, reading main at 2dc93f79,
scope plan only, writes `tasks/bar-patterns-plan-2026-10-20.md`. Check: `ls` that path. Then
freeze, brief, `sonnet-implementer-high` in a worktree, run, results; its own STATUS takes over. Rule 8 (time stop, session-end exit) is still the
operator's call. The operator is discussing a no-LLM measurement of two-candle patterns on 30m bars
(`tasks/operator-rulings.md` 2026-10-20, candles); no plan until they say so.
The 10:00:30Z replay resume job was killed by Claude Code for host memory pressure while still in
its wait loop (empty output), so the resume never launched. It restarts only on the operator's
word: the launch line in `tasks/bias-replay-impl-report-2026-10-19.md`, off-peak, after checking
host memory and that `/tmp/replay` still exists in `booksmart`.

**THEN:** when the replay stops, amend the CONTRACT (Dnnn) so the engine reads the JSONL (per-session
contracts, bars back to 07-20, halves redefined), then run it into
`tasks/bias-backtest-2026-10-19-results.md`. History of the second leg: Second leg, dispatched 2026-10-19 ~21:05Z: `sonnet-implementer-high` builds the bias replay from
`tasks/bias-replay-brief-2026-10-19.md` in its own worktree, reading `main` at the commit that adds
the brief. Report: `tasks/bias-replay-impl-report-2026-10-19.md`. Then cherry-pick, copy `src/` and
the script into the `booksmart` container, launch it in the background before 01:00Z, and give the
backtest a way to read the replay file (CONTRACT amendment).

**DECIDED:** see the CONTRACT and "Rules" below. Review need check: no review. This is a
read-only measurement script; it doesn't reach the running system and its answer is a number.

**OPEN:** operator, 2026-10-19: the stored runs from 10-14 on fired about 29 min after their
candle, so they may not test this strategy; the bias may have to be regenerated on the mark.
Measured the same day: every outlook input is queried at or before `ref` (`loader.py:78-179`),
and bars, book snapshots and prints all exist for GC, ES and NQ from 2026-07-20 on, 5 to 6 days a
week. A replay is waiting on the operator's go; the engine being built here takes the runs as
input either way.
Replay feasibility, measured 2026-10-19: 66 weekday sessions per product from 07-20 to 10-19;
full bars on 61 to 63 (short: 09-07 Labor Day, 09-08 all three, GC 07-29 to 07-31, ES 07-31, NQ
09-17); book snapshots median about 131 minutes per session, 3 to 4 thin sessions per product;
prints present on 63 to 65. Rolls: GC Q6 to Z6 on 08-02/03, ES and NQ U6 to Z6 on 09-17/18. The
fact sheet's first line carries the calendar date. Token probe, 6 live DeepSeek V4.1 Flash calls
on stored sheets: prompt 2,807 to 3,199 tokens, completion 1,329 to 5,178 (mean about 3,650, of
which reasoning 726 to 4,554). Stored runs average 1.41 calls each (0.41 failed or retried), and
24% of runs since 10-12 were answered by the Qwen fallback.
Operator, 2026-10-19: this is a quick backtest; the replay's total spend is capped at $17 of Go
quota, off-peak.

---

## CONTRACT

**FROZEN:** 2026-10-19

**AMENDED:** D649 the engine also reads the on-mark replay file (`--runs`), bars from 2026-09-20
22:00Z, and replay halves 09-21 to 10-02 and 10-05 on; brief
`tasks/bias-backtest-replay-input-brief-2026-10-20.md`.
**AMENDED:** D650 Part B gains three cases beside the base case, each read alone on the same edge bar and halves: hold through the flip (the flip exit off), add-ons (up to 2 adds on a different same-side run, every stop moved to the newest entry's stop, each add about 1R of the first entry), and a $400 account day limit across GC, ES and NQ that flattens and stops for the session and replaces 3 losses / -3R; the add stop move is the operator's rule and not a trailing stop, and the $400 flatten is a loss limit and not a time stop; rules and tests in `tasks/bias-backtest-studies-plan-2026-10-20.md`.
**AMENDED:** D651 Part B gains two more cases, each read alone on the same edge bar: the $400 account day limit with 3 losses / -3R still on, and add-ons whose stops never loosen (each older entry keeps the tighter of its own stop or breakeven and the new shared stop); rules and tests in `tasks/bias-backtest-cases2-plan-2026-10-20.md`.
**AMENDED:** D652 Part C reads five pre-named cases on GC and NQ only (C1 base, C2 adds after TP1 with stops that never loosen, C3 a structure stop sized to $121 risk, C4 both, C5 a no-bias control), on the in-sample replay and, separately, on a forward replay file starting 2026-10-20 that only confirms; Parts A and B are unchanged; rules and tests in `tasks/bias-backtest-cases3-plan-2026-10-21.md`.

Deliverables:
1. `scripts/bias_backtest.py`: reads the 30m bias runs, the 1m bars and the high-impact USD
   calendar for GC, ES and NQ through `psql` (the `score_directives.py` route), and prints a
   markdown report (or writes it with `--out`). Writes nothing else.
2. Part A of the report: the bias alone, 60-minute forward return after each run.
3. Part B of the report: the strategy backtest under the Rules below, base case and variant
   "exit on NONE".
4. `tests/scripts/test_bias_backtest.py`: the behaviour tests listed under "Tests".

Checks that decide done:
- The tests listed under "Tests" pass, and each one fails if the rule it names is removed.
- `python -m ruff check --no-cache scripts/bias_backtest.py tests/scripts/test_bias_backtest.py`
  is clean.
- The script runs against the live database and produces both parts for all three products.

Anti-goals:
- No product code: nothing under `src/`, `config/`, `skills/`, `frontend/`, and no database writes.
- No tuning. Every parameter is fixed here; the report shows the result, not the best variant.
- No time stop and no session-end exit (operator: skip for now, raise later).
- No trailing stop (operator: later).
- No other confidence filter than "any confidence".

## Rules (operator answers of 2026-10-19, plus the coding decisions they left open)

Products: GC, ES, NQ, traded as 2 micro contracts each (MGC $10/pt, MES $5/pt, MNQ $2/pt;
tick GC 0.10, ES 0.25, NQ 0.25). Products are independent: one position at a time per product.

**Bias stream.** Rows of `booksmart_data.outlook_runs` with `frame='30m'`, `trigger='scheduled'`
and a non-null `generated_at`. A run whose `status` isn't `answered` counts as NONE. A run is in
force from its `generated_at` until the earlier of the next scheduled run's `generated_at` (same
product) and `generated_at + 60 min`; after that the bias is NONE.

**Horizon close.** The operator's rule: the first 5m close the pattern may use is the close at
the bias horizon (08:30 for the 08:30 bias, known at about 08:32). In the stored runs the
horizon is the 5m boundary at or before `as_of`, because the run read the tape up to `as_of`
(`loader.py:215`). For the on-mark cadence that is the mark itself; for runs from 10-14 on
(D646, fired about 29 min after the mark) it is about 25 min after `close_at`. That keeps the
backtest from using a bias before its information existed.

**5m bars.** Built from 1m bars (timestamp = opening edge) on the 300 s epoch grid. Open = the
first minute's open, close = the last minute's close. A bucket with fewer than 4 of its 5 minutes
doesn't exist. Green = close > open, red = close < open; equal is neither.

**Entry (LONG; SHORT is the mirror with red).** A signal fires at the end of 5m bucket k when
buckets k-1 and k are adjacent, both green, and both end at or after the horizon close and at or
before the bias expiry. Fill time = the later of bucket k's end and `generated_at` rounded up to
the next whole minute. Fill price = the open of the first 1m bar starting at or after the fill
time, plus 1 tick against the trade. Skip the signal (and count the reason) if the permission
in force at fill time isn't the signal's side, a position is open, the news window is active,
the daily limit is hit, or the ATR is None.

**Re-arming.** After any exit, the next entry needs a counter-bias close (red for a long) that
ends after the exit time, followed by the two with-bias closes. The requirement clears when the
permission in force changes (any change, NONE included). A new run with the same side doesn't
clear it.

**ATR.** The project's `booksmart.signals.geometry.atr_from_minute_bars` with `bucket_minutes=5`,
`min_bucket_bars=4`, period 14 (its default), `now_epoch` = bucket k's end. It needs 15 contiguous
5m buckets, so it is None for 75 minutes after any break. Fixed at entry.

**Stop and targets.** Stop distance = max(1.5 × ATR, 8 ticks) (operator: take the trade with a
larger stop, never skip it; 8 ticks is my value). TP1 = entry ± 2 × ATR, TP2 = entry ± 3 × ATR,
both on the ATR, not on the floored stop. Count how often the floor binds.

**Exits, on 1m bars from the fill bar onward.** One contract exits at TP1, the other at TP2.
Within one bar, in this order:
1. A scheduled market exit at this bar's open (bias flip, news) fills at the open, 1 tick against.
2. An open beyond the stop fills at the open, 1 tick against.
3. If the bar's range reaches the stop, the stop fills first even when a target is also in range
   (conservative), 1 tick against.
4. Targets fill at the target price, no slippage. TP1 and TP2 can both fill in one bar.
After TP1 fills, the remaining contract's stop moves to the entry price from the NEXT bar on.

**Bias flip.** A run that makes the permission opposite to the open position schedules a market
exit at the first 1m bar starting at or after its `generated_at` rounded up to the minute. Base
case: NONE (including a non-answered run or expiry) holds the position. Variant: NONE also exits,
the same way.

**News.** Events: `booksmart_data.news_items` with `kind='econ_event'`, `impact='3'`,
`country='USD'`, applied to all three products. No fill inside [event − 5 min, event + 5 min]. An
open position exits at the open of the 1m bar at event − 5 min.

**Daily limits.** Per product per CME session (session date = the New York date of
`ts + 6 h`). No new entries after the third losing trade, or once the session's summed net R is
≤ −3.

**Costs.** $0.50 per contract per side (taken as per side, the conservative reading), so $2.00
per round trip for the 2 contracts. Slippage 1 tick on every market fill, none on targets.

**R.** 1R = stop distance × point value × 2 contracts. A trade's R = its net dollars / 1R.

**Data end.** A position open at the last bar closes at that bar's close, flagged
`data_end`.

## Part A: the bias alone

For every bias run in force (answered, scheduled): reference price = the open of the first 1m
bar at or after `generated_at` rounded up to the minute. Outcome = the close of the 1m bar that
ends at reference + 60 min (the newest bar at or before it if that one is missing; skip if none
within 5 min) minus the reference price. For LONG and SHORT, sign it in favour of the bias. In
points and in ATR units (ATR as above at the reference time; runs with no ATR count in points
only). For NONE, report the mean absolute 60-minute move, as the control for how much the
market moved.

## Report contents

Per product and pooled (pooled only in ATR units for Part A and in R for Part B):
- Part A: n, mean signed move, hit rate (signed > 0), session-clustered t, split LONG / SHORT;
  NONE n and mean absolute move.
- Part B, base and variant: trades, win rate (net > 0), mean R, total R, total $, profit
  factor, max drawdown in R, the break-even win rate implied by the realised mean win and loss,
  exit-reason counts, TP1 and TP2 hit rates, stop-floor binds, and skipped signals by reason.
- Both parts by **half**: discovery = sessions 2026-10-07 to 10-13, holdout = 10-14 to 10-19.
  The holdout coincides with the D646 cadence (bias fired about 29 min late), so a difference
  between the halves can't be pinned on chance or on the cadence alone; the report says so.

**Timing (operator ruling 2026-09-24).** Buckets fixed here, before any number exists, on the New
York clock with `cash_session` 09:30 to 16:00 (all three products):
- General buckets: overnight (outside the cash session), cash open 09:30 to 10:30, midday 10:30
  to 15:00, close 15:00 to 16:00; and day of week of the session date.
- 30-minute slots on the New York clock (46 per Globex day). One question first: permute the
  outcomes across slots within each session date (10,000 permutations, seed 20261019); the
  statistic is Σ n_s × (mean_s − grand mean)² over slots with at least 5 rows. Slots under 5
  rows are listed with "not tested". A single slot is read only if the permutation passes
  (p < 0.05), and even then it is a candidate for a new holdout, never a result.
- Per-session table (session date, n, mean, win rate) so a run of good or bad sessions shows.
Part A uses the run time; Part B uses the fill time. Standard errors cluster by session date.

**Edge bar, fixed now.** A part shows an edge only if its pooled mean (signed ATR for Part A, net
R per trade for Part B) is > 0 with session-clustered t ≥ 2.0 over all sessions AND positive in
both halves. With 9 sessions this is a smoke test; the report says that next to the verdict.

## Tests (small; synthetic bars and runs, no database)

Each names the rule it pins and asserts on the returned trades or outcomes, never on the
rendered report:
1. Two green closes before `generated_at` fill at the first 1m open at or after `generated_at`
   rounded up, not earlier.
2. A green bucket that ends before the horizon close doesn't count toward the two.
3. A 1m bar that reaches both the stop and TP1 is a stop: both contracts lose.
4. After TP1, the second contract exits at entry (break-even) on a later bar; it can't exit at
   break-even in the TP1 bar.
5. An opposite-side run exits at the first 1m open at or after its `generated_at` rounded up,
   with 1 tick against; a NONE run holds in the base case and exits in the variant.
6. After an exit, two with-bias closes without a counter close don't re-enter; a counter close
   then two with-bias closes do.
7. No fill inside an event's ±5 min window; an open position exits at event − 5 min.
8. After three losing trades in a session, a fourth signal in that session is skipped.
9. When 1.5 × ATR is under 8 ticks the stop is 8 ticks and the targets stay at 2 and 3 ATR.
10. Part A: the outcome is signed by the permission and measured from the open at
    `generated_at` rounded up to the close of the bar ending 60 min later.

Verification (file-scoped):
`PYTHONPATH=src python -m pytest tests/scripts/test_bias_backtest.py -q` and
`python -m ruff check --no-cache scripts/bias_backtest.py tests/scripts/test_bias_backtest.py`.
The dispatching session runs the full suite and the live script.

## Premises

| Claim | Label | Evidence | Date |
|---|---|---|---|
| The 30m bias is stored in `booksmart_data.outlook_runs` with `permission`, `confidence`, `close_at`, `as_of`, `generated_at`, `trigger`, `status` | measured | `information_schema` query; `outlook/store.py:41-56` | 2026-10-19 |
| Answered 30m runs from 2026-10-06 22:30Z to 10-19 19:00Z: GC 396, ES 390, NQ 391; 13 `on_demand` rows have no `close_at` | measured | group-by query on `outlook_runs` | 2026-10-19 |
| A run reads bars, book and prints up to its `as_of` | mechanism | `outlook/loader.py:215,224,232-233` | 2026-10-19 |
| `as_of − close_at` was 150 to 535 s through 10-13 and about 1,740 to 1,932 s from 10-14 on | measured | per-date query on `outlook_runs` | 2026-10-19 |
| The on-mark cadence (`c93410df`) isn't deployed | observed | `tasks/bias-boundary-cadence-2026-10-16.md:3` | 2026-10-19 |
| Since 10-06 22:00Z `minute_bars` holds one contract per product (ESZ6, GCZ6, NQZ6) with no duplicate minute | measured | count vs count distinct per instrument | 2026-10-19 |
| A full session holds 1,366 (ES, NQ) or 1,380 (GC) 1m bars, 10-16 included | measured | per-date count on `minute_bars` | 2026-10-19 |
| A 1m bar's timestamp is its opening edge | mechanism | `feeds/bars/series.py:31`, `feeds/bars/repository.py:105` | 2026-10-19 |
| The project ATR takes a bucket size and needs `period + 1` contiguous closed buckets | mechanism | `signals/geometry.py:197-212,240-282` | 2026-10-19 |
| High-impact USD events in the window: 10 rows at 5 distinct times, stored in correct UTC (CPI at 12:30Z) | measured | `news_items` query | 2026-10-19 |
| `cash_session` is 09:30 to 16:00 New York time for GC, ES and NQ | mechanism | `products/gc.py:63`, `es.py:80`, `nq.py:78` | 2026-10-19 |
| Postgres is reached through `docker compose exec ... psql`, not a host port | mechanism | `scripts/score_directives.py:12-13,45-60` | 2026-10-19 |
