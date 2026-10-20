# Plan: does bar 2's answer to bar 1 carry information? (2026-10-20)

```
STATUS: complete, null result (0 PASS in all four families)
LAST UPDATED: 2026-10-21, full run read and recorded
DONE (Step 5): full run at --permutations 10000 from 639da315, 278 s, Reading written on top of
      tasks/follow-through-results-2026-10-20.md; ledger 8.79; gates: full pytest 9853 passed,
      1 skipped, ruff clean; worktree removed (the commit that adds this line)
DONE: plan written, 7b703127; go recorded and CONTRACT frozen, 9f47c91d; Steps 1-4 red/green
      52f01e47, 223b6d91, 02ca0371, 14e7c166, impl report 3657f3b3 (fast-forwarded to main,
      152 passed, 4 mutants killed); smoke at --permutations 200 passed its checks (30m pairs
      GC 6143, ES 3597, NQ 3680; 0 PASS in all four families)
NEXT: none. A pass would have gone to the operator as a candidate to replace the 30m candles vote;
      there is none.
TOOLS: Bash answered `git rev-parse HEAD` with a802d5d8496aae013635cc84cf65a0b538870c7b at 2026-10-20T15:37:01Z;
       PowerShell answered the same sha and ran the psql reads at 15:39Z
DECIDED: (brief) 30m primary; slope of the 2-bar outcome on F; reuse the bar-pattern data, unit,
         split and verdict machinery. (this plan) D1-D13: F capped at 3 for the slope; GC flow
         floor 0.90; CARRY 0.25; four disjoint readings; every family two-sided; flow contrast
         among answers past bar 1's open; no Dnnn; review not needed (D12)
OPEN: none
```

Request: `tasks/operator-rulings.md`, 2026-10-20, "follow-through from the previous candle replaces
the pattern framing"; brief `tasks/follow-through-planner-brief-2026-10-20.md`. Main at `a802d5d8`.

## CONTRACT

**FROZEN:** 2026-10-21

**Deliverables**

1. `scripts/follow_through.py`: a read-only research script that, for every pair of consecutive
   closed candles of one session on the 15m, 30m and 1h timeframes of GC, ES and NQ, scores bar 1's
   push and bar 2's answer (Decisions D2 to D6), reads the move after bar 2 in the bar-pattern unit
   net of the drift, and judges the slope, flow and reading families of D7 to D9 with the timing
   split of D10. It writes nothing to the database. It imports from `scripts/bar_patterns.py`,
   `scripts/bias_backtest.py` and `booksmart.indicators.candles.model`, and copies none of them.
2. `tests/scripts/test_follow_through.py`: the 28 tests named in Steps 1 and 3, each step's tests
   committed red before the code that turns them green.
3. `tasks/follow-through-results-2026-10-20.md`: the report of the full run (`--permutations
   10000`), with the caller's reading on top.
4. The records of D12: a `docs/market-dynamics-ledger.md` entry citing the results file, and this
   plan's STATUS.

**Done when** (each is yes or no)

- [ ] `PYTHONPATH=src python -m pytest tests/scripts/test_follow_through.py tests/scripts/test_bar_patterns.py tests/scripts/test_bias_backtest.py -q`
      reports `152 passed` (28 new, plus 41 and 83 of the baseline).
- [ ] `git log` shows the Step 1 red commit before the Step 2 green commit, and the Step 3 red commit
      before the Step 4 green commit, each red commit touching only the files its step names.
- [ ] `python -m ruff check --no-cache src scripts tests` prints `All checks passed!`.
- [ ] `git diff a802d5d8 --stat -- src config skills alembic frontend scripts/bias_backtest.py scripts/bar_patterns.py`
      is empty.
- [ ] The four mutations of Step 4 were each run, each killed by the named test, and each reverted.
- [ ] The results file exists, was produced by one run at `--permutations 10000`, and holds the
      family summary, the primary table (3 rows), the F-bin table (15 rows), the secondary table
      (6 rows), the flow table (3 rows), the readings table (36 rows), the timing tables, and the
      detail blocks of D11.
- [ ] The ledger entry cites the results file.

**Anti-goals**

- No prompt, skill, profile or `config/` change, and nothing under `src/`. A pass goes back to the
  operator as a candidate to replace the 30m candles vote; it is not wired in here.
- No database write of any kind.
- No edit to `scripts/bias_backtest.py` or `scripts/bar_patterns.py`; import from them only.
- No new detector of named shapes. The four readings are cells of one scoring, not patterns.
- No timeframe, horizon, cut point, bin, window or bucket beyond those fixed in D2 to D11, no sweep,
  and no re-run with changed parameters after a number exists.
- No 4h timeframe.
- No new package.
- No assertion on rendered report text in any test.
- A pass is never reported as an edge: it is a candidate for sessions after 2026-10-19. A timing
  candidate is a candidate for the next discovery round.

## Premises

| claim | label | evidence | when |
|---|---|---|---|
| GC 30m candles in the bar-pattern windows: 6,631; flow coverage `sum(bid+ask)/sum(volume)` is >= 0.95 on 87.1%, >= 0.90 on 94.9%, >= 0.80 on 97.2%, >= 0.50 on 100%; no candle has zero flow or coverage over 1; 5th percentile 0.897, median 0.981 | measured | psql over `time_bucket('30 minutes')` of `public.minute_bars` for GCM6, GCQ6, GCZ6 in the D3 windows of the bar-pattern plan, `having count(*) >= 15` | 2026-10-20 |
| That 30m bucket count equals the bar-pattern run's GC 30m candle count, so the SQL buckets reproduce `build_candles` on this data | measured | 6,631 above against `tasks/bar-patterns-results-2026-10-20.md` "GC 30m 6631", produced by the committed engine | 2026-10-20 |
| ES and NQ minute bars since 2026-03-22 carry flow on every bar and cover all volume, both sources; GC carries it on 95.2% of history and 99.0% of live bars, covering 88.8% and 94.1% of volume | measured | the brief's psql, re-run this session: ES and NQ history and live 1.000 and 1.000; GC history 0.952 and 0.888, live 0.990 and 0.941 | 2026-10-20 |
| At 30m, non-doji consecutive pairs inside a session: ES 3,852, GC 6,436, NQ 3,937. F percentiles (1, 5, 25, 50, 75, 95, 99): ES -2.02, -1.17, -0.42, 0.00, 0.39, 1.19, 2.10; GC -2.06, -1.19, -0.40, -0.01, 0.39, 1.19, 2.11; NQ -2.10, -1.18, -0.42, -0.02, 0.40, 1.24, 2.24. Share with abs(F) > 3: ES 0.49%, GC 0.56%, NQ 0.74% | measured | psql: 30m buckets as above for all seven contracts, the 17:00 ET hour dropped, pairs joined on `t + 30 min`, `o1 <> c1` | 2026-10-20 |
| At 30m, with the D5 cuts and a global mean range standing in for U: answers past bar 1's open ES 924, GC 1,551, NQ 978; of those, bar 1 flow AGAINST and bar 2 flow WITH ES 159, GC 289, NQ 105; strong pushes 598, 916, 626; CONTINUATION 98, 174, 117; PAUSE 113, 156, 129; REVERSAL 146, 242, 158; FAILED_PUSH 28, 33, 33 | measured | same query, flow at the 2% FLOW_FLAT share; the query reads bar 1 and bar 2 only | 2026-10-20 |
| The sizing above is approximate for the script's cells, because the script's U is the prior five sessions' mean range, not a global mean | mechanism | `scripts/bar_patterns.py:372-381` (`session_units`) against the query's `avg(h-l)` per product | 2026-10-20 |
| `bar_patterns.load` builds `Bar`s with volume, bid and ask at 0, so its candles can't carry flow | mechanism | `scripts/bar_patterns.py:944-955` | 2026-10-20 |
| `aggregate` sums `volume` and sets `delta = sum(bid_volume - ask_volume)` per candle | mechanism | `src/booksmart/indicators/candles/model.py:82-84` | 2026-10-20 |
| `flow_state` returns FLOW_FLAT for a doji, for zero volume, and under 2% of volume; else WITH or AGAINST by the delta's sign against the body | mechanism | `src/booksmart/indicators/candles/model.py:173-181` | 2026-10-20 |
| `classify_candle` returns BUYERS_IN_CONTROL only for an up candle with body share >= 0.60 and close location >= 0.67 (SELLERS mirrored), after the defended-wick rules, which can't fire on a 0.60 body | mechanism | `src/booksmart/indicators/candles/model.py:148-166` | 2026-10-20 |
| The live candles vote reads only the 30m candle's state, through `lean_of` | mechanism | `src/booksmart/ai/mech_dimensions.py:999-1002` | 2026-10-20 |
| `bar_patterns.judge` and `bucket_family` test one side only (`mean > 0`, `t >= line`) | mechanism | `scripts/bar_patterns.py:535-540`, `:587-589` | 2026-10-20 |
| `bias_backtest.slot_test`'s statistic is the weighted variance of slot means, so it has no direction, and it permutes within each session | mechanism | `scripts/bias_backtest.py:974-1009` | 2026-10-20 |
| `bar_patterns.measure(...).baseline` is the per-half mean of the 2-candle move in U over every candle with a unit and a forward window | mechanism | `scripts/bar_patterns.py:423-440` | 2026-10-20 |
| The committed bar-pattern engine loads, builds and measures all three products at four timeframes and renders in 9.7 s with `--permutations 0` | measured | `Measure-Command { python scripts/bar_patterns.py --permutations 0 --out <scratchpad>/bp-p0.md }` -> 9.73 s, 759 lines | 2026-10-20 |
| `slot_test` takes 0.89 s per 1,000 permutations at 13,000 rows over 147 sessions | measured | timed `bias_backtest.slot_test` on synthetic `Obs` -> `0.89` | 2026-10-20 |
| Two-sided chance of abs(t) >= 2.0 is 0.0455; `inv_cdf(1 - 0.05/K)` is 1.6449, 1.96, 2.128, 2.2414, 2.394 for K = 1, 2, 3, 4, 6 | measured | `python -c "from statistics import NormalDist ..."` | 2026-10-20 |
| The hand-built slope fixtures of Step 3 give: x [0,1,2,0,1,2], y [0,1,3,1,2,2], clusters aaabbb -> slope 1.0, t 2.0; the D9 ten-session member at c = 0.5 -> t 12.0, at c = 3 -> t 2.0, both pooled -> t 4.05; indicator x [1,1,0,0,1,0], y [3,5,1,2,4,0] -> slope 3.0; contributions of the first fixture average 1.0 | measured | scratchpad `cs_check.py`, an independent implementation of the D7 formula | 2026-10-20 |
| Baseline: `test_bar_patterns.py` 41 passed, `test_bias_backtest.py` 83 passed; `scripts/follow_through.py` and `tests/scripts/test_follow_through.py` don't exist | measured | `PYTHONPATH=src python -m pytest <file> -q`; `Test-Path` -> False, False | 2026-10-20 |

## Decisions

**D1. One new script that imports, never copies.** `scripts/follow_through.py` imports from
`bar_patterns`: `WINDOWS`, `DISCOVERY_LAST`, `FLOOR`, `SMALL`, `HORIZONS`, `PRIMARY`, `MIN_ROWS`,
`MIN_HALF_SESSIONS`, `SLOT_MIN_ROWS`, `ALPHA`, `CHANCE`, `PERMUTATIONS`, `WINDOW_ORDER`, `WEEKDAYS`,
`CONTRACTS`, `FIRST_BAR`, `LAST_BAR`, `Session`, `Placed`, `BucketFamily`, `window_of`,
`build_sessions`, `session_units`, `forward_candles`, `signed_excess`, `measure`, `stage_two_line`, `runs_z`. From
`bias_backtest`: `EDGE_T`, `PERMUTATION_SEED`, `Obs`, `SlotTest`, `clustered_t`, `half_of`,
`slot_test`, `query`, `_md`, `_f`, `_pct`. From `booksmart.indicators.candles.model`: `Candle`,
`shape_of`, `classify_candle`, `flow_state`. From `booksmart.feeds.bars.series`: `Bar`. From
`booksmart.products.registry`: `get_product`. Rejected: editing either script (both carry a frozen
CONTRACT and published results); copying their pieces (two copies drift).

**D2. Same data, sessions, unit, split and forward windows as the bar-pattern run.** The front-month
windows (its D3), candles (D4), unit U (D5), forward windows and horizons 1, 2, 4 with 2 primary
(D7), the per-half drift baseline (D8) and the split dates (D9) all come by import: `build_sessions`,
`session_units` inside `measure`, `forward_candles`, and `measure(product, sessions, tf).baseline`.
The one new piece is the loader, because `bar_patterns.load` zeroes the flow columns (Premises):
`FLOW_BARS_SQL` selects `instrument, extract(epoch from timestamp)::bigint, open, high, low, close,
volume, bid_volume, ask_volume, source` for `bar_patterns.CONTRACTS` between `FIRST_BAR` and
`LAST_BAR`, ordered by instrument and timestamp, and `load()` returns the bars per product and
contract (a `Bar` with `num_trades = 0`) and, per contract, `minutes: dict[int, int]` mapping each
minute epoch to `bid_volume + ask_volume`.

**This is a new question on the same six months, not a re-slice of the bar-pattern cells, and it
costs something.** The framing was chosen after the bar-pattern result had been read on both halves,
so neither half is untouched by the choice of question. A pass here is therefore a candidate for
sessions after 2026-10-19, never an edge, and the report says so in its summary. Rejected: waiting
for new sessions before measuring at all (the operator asked for the measurement now, and the
discovery and holdout halves still guard against selection among the cells this plan fixes).

**D3. The pair and its scores, fixed now.** A pair is two candles `b1`, `b2` of one session and
one timeframe with `b1.end_epoch == b2.start_epoch`; pairs never span a session. Timeframes are
`15m`, `30m` (primary) and `1h`; 4h is out (brief). For each pair, in this order:

1. `d1 = sign(C1 - O1)`. `d1 == 0` (a doji, including a zero-range bar) has no push: the pair is
   counted as `doji` and skipped.
2. A session with no unit contributes no pair; its candles are counted as `no_unit`.
3. The 2-candle forward window after `b2` must exist (`forward_candles(series, index of b2, 2)`);
   otherwise the pair is counted as `no_forward` and skipped.
4. `R1 = H1 - L1`, `body1 = abs(C1 - O1) / R1`.
5. `F_raw = d1 * (C2 - C1) / R1`. `F = max(-F_CAP, min(F_CAP, F_raw))` with `F_CAP = 3.0`; the
   slope uses `F`, everything else uses `F_raw`. Pairs with `abs(F_raw) > F_CAP` are counted as
   `clipped`.
6. `past_open = F_raw < -body1` (strict): bar 2 closed beyond bar 1's open, against the push.

The event time is `b2.end_epoch`; the session and half are `b2`'s. Rejected: no cap (a bar 1 of a
tick or two gives F in the tens, and one such pair moves an OLS slope more than hundreds of ordinary
ones; the cap touches 0.49% to 0.74% of 30m pairs, Premises); dropping those pairs (the brief says
every bar counts); a cap at 2 (it would touch 2.2% to 2.9%, more than the tail it exists for).

**D4. Flow per candle, and the GC coverage floor.** `coverage(candle, minutes) = sum(minutes.get(e,
0) for e in range(start_epoch, end_epoch, 60)) / candle.volume`, None when `volume <= 0`.
`flow_of(candle, minutes)` returns `FLOW_MISSING` when coverage is None or under
`FLOW_COVERAGE_FLOOR = 0.90`, else `flow_state(candle, shape_of(candle))` unchanged (FLOW_WITH,
FLOW_AGAINST, FLOW_FLAT). `FLOW_MISSING` never satisfies a flow condition, including "not
AGAINST". On ES and NQ the floor never binds (coverage 1.000); on GC it marks about 5.1% of 30m
candles missing (Premises). Rejected: no floor, because a candle with 10% of its volume of unknown
aggressor can carry a delta error of 10% of volume against a FLOW_FLAT band of 2%, enough to flip
WITH and AGAINST; a 0.95 floor (12.9% of GC candles lost); dropping GC from the flow questions (it
loses the product with the most sessions for a problem confined to a few percent of its candles).

**D5. The four readings, cut points fixed now.** With `U` the session's unit:

- `strong1`: `classify_candle(shape_of(b1))` is `BUYERS_IN_CONTROL` or `SELLERS_IN_CONTROL`, and
  `R1 >= FLOOR * U`. (IN_CONTROL already fixes the direction: body share >= 0.60 and the close in
  the push's outer third.)
- `carry`: `F_raw >= CARRY` with `CARRY = 0.25`.
- `stall`: `abs(F_raw) < CARRY` and `R2 <= SMALL * R1`.
- `answer_opp`: `past_open`, and `classify_candle(shape_of(b2))` is the IN_CONTROL state of the
  direction `-d1`, and `R2 >= FLOOR * U`.

| reading | rule | expected sign of the outcome |
|---|---|---|
| `CONTINUATION` | `strong1` and `flow1 == FLOW_WITH` and `carry` | + |
| `PAUSE` | `strong1` and `stall` (no flow read) | none stated |
| `REVERSAL` | (`not strong1` or `flow1 == FLOW_AGAINST`) and `answer_opp` and `flow2 == FLOW_WITH` | - |
| `FAILED_PUSH` | `strong1` and `flow1 in {FLOW_WITH, FLOW_FLAT}` and `answer_opp` | - |

A pair matching none has no reading. The four are disjoint by construction (carry, stall and
`answer_opp` are disjoint ranges of F; REVERSAL and FAILED_PUSH split on `strong1` and `flow1`).
`CARRY = 0.25` puts the stall band at a quarter of bar 1's range, inside the middle half of F
(quartiles about -0.41 and +0.39, Premises). These cut points were fixed from the bar-1 and bar-2
sizing query only, with no forward bar read. FAILED_PUSH sizes at 28 to 33 at 30m (Premises), so it
may be thin; a thin cell is reported as thin and that is its answer. Rejected: allowing a pair in
two readings (a strong push with AGAINST flow answered strongly would be both a reversal and a
failed push, and the operator's logic reads it as a reversal); reading the expected sign into the
test (D7 is two-sided for every member).

**D6. The outcome.** `y = signed_excess(long_move, baseline[half], side)` with `long_move = (C_{b2+2}
- C2) / U`, `side = "LONG"` when `d1 > 0` else `"SHORT"`, and `baseline` from `measure` for the
product and timeframe: the move after bar 2, signed in bar 1's direction, net of its half's drift,
in U. `raw[h] = d1 * (C_{b2+h} - C2) / U` for h in 1, 2, 4 (None without the window), reported and
never judged, as the bar-pattern run did. Readings pool up and down pushes because `y` is already
signed by `d1`. Rejected: splitting readings by push side (it halves cells already sized at 28 to
242, and the slope pools the same way).

**D7. The slope, and the two-sided verdict machinery shared by every family.**
`clustered_slope(x, y, clusters)` returns `(beta, t)` or None: `beta = Sxy / Sxx` over centred x and
y; residual `e_i = (y_i - ybar) - beta * (x_i - xbar)`; `V = G/(G-1) * sum_g (sum_{i in g} (x_i -
xbar) * e_i)^2 / Sxx^2`; `t = beta / sqrt(V)`, None when `V <= 1e-18`. None when there are fewer
than two clusters or `Sxx == 0`. It is the slope form of `clustered_t`, with the same `G/(G-1)`
factor; on a 0/1 x, `beta` is the difference of the two group means.

A **member** is one question: `Member(family, key, kind, product, rows)`, with `Row(x, y, session,
when)` and `kind` one of `slope`, `contrast`, `mean`. Its estimate is `clustered_slope` over the rows
for `slope` and `contrast`, and `(mean y, clustered_t(y, sessions))` for `mean`. For every member:

1. **Tested** when it has at least `MIN_ROWS = 30` rows and at least `MIN_HALF_SESSIONS = 10`
   sessions in each half (halves by `half_of(row.session, DISCOVERY_LAST[product])`), and, for a
   `contrast`, at least 30 rows with `x == 1` and 30 with `x == 0`. An untested member is listed and
   counted nowhere.
2. **Consistent bar** (DE-83's fixed bar, made two-sided): pooled `abs(t) >= 2.0`, and the
   discovery and holdout estimates both nonzero with the pooled estimate's sign.
3. **Stage 1** on discovery: `abs(t_discovery) >= 2.0`; the candidate's direction is the sign of
   its discovery estimate. Chance expectation: `tested x 0.0455` (`2 * CHANCE`).
4. **Stage 2** on the holdout: with `K` the stage-1 candidates in the family, the line is
   `stage_two_line(K)`; confirmed when `direction * t_holdout >= line`. The direction is fixed
   before the holdout is read, so the one-sided line holds the family's false-confirmation chance at
   5%.
5. **PASS** = consistent bar and confirmed.

A slope member takes `x = F` and `y = y`; there is one member per product and timeframe. **Primary family**: the three at
30m. **Secondary family**: the six at 15m and 1h, with their own `K` and line. Rejected: a one-sided
test of a positive slope (the operator's continuation and reversal readings both predict a positive
slope, but a negative one, fading bar 2's answer, is just as usable for a bias, and the bar-pattern
run covered both directions by testing both sides of every pattern; the cost is a chance rate of
0.0455 instead of 0.02275); `bar_patterns.judge` (one-sided, Premises); pooling 15m and 1h into the
primary family (the brief names 30m as the question).

**D8. The flow question, named now.** Among 30m pairs with `past_open` and both flows known (not
`FLOW_MISSING`), `x = 1` when `flow1 == FLOW_AGAINST and flow2 == FLOW_WITH`, else `x = 0`, and
`y` as in D6. The statistic is `clustered_slope(x, y, sessions)`: the mean outcome of bar-2 answers
past bar 1's open when bar 1's flow disagreed with its body and bar 2's agreed with its own, minus
the mean of the other such answers. The operator's logic predicts a negative contrast (the reversal
carries further). **Flow family**: one `contrast` member per product at 30m, judged by D7 with its
own `K` and line. At 30m the sizes are 924 to 1,551 answers past the open, of which 105 to 289 have
`x = 1` (Premises). Rejected: a contrast inside the REVERSAL reading (that reading already requires
`flow2 == FLOW_WITH`, so the contrast would be degenerate); a difference of slopes (it needs a
two-regressor clustered fit, more machinery for a weaker test); flow contrasts at 15m and 1h (the
brief names one question; more cells are more chances).

**D9. The readings family.** One `mean` member per product, timeframe and reading: 3 x 3 x 4 = 36
members, `x` unused (0.0) and `y` as in D6, judged by D7 as one family with its own `K` and line,
every tested member counted in the chance expectation. They are descriptive: a reading that passes
is still a candidate under D2. The expected sign of D5 is printed beside each row and plays no part
in the verdict.

**D10. The timing split** (ruling 2026-09-24), buckets named now, all on `MarketHoursSpec.tz`
through `window_of`, at the event time `b2.end_epoch`.

- **Timed members**: the nine slope members and every tested reading member. A slope member's
  per-row value is its contribution `z_i = (x_i - xbar) * (y_i - ybar) / mean((x - xbar)^2)` over
  all its rows, whose mean is exactly `beta`, so the mean machinery reads it; a reading member's
  value is `y`. The flow contrasts are not timed: a contrast is a difference between two groups of
  answers, not a trade taken at a time, and timing it would add 6 cells per window with nothing to
  act on.
- **Windows and weekdays**: per timed member, the seven `WINDOW_ORDER` windows and the five weekdays
  of the session. A bucket with at least 30 rows joins one bucket family of size `K_b`, with its
  mean value and `clustered_t`. The line is two-sided: `stage_two_line(2 * K_b)`; a bucket is a
  timing candidate when `abs(t) >= line`. The report prints how many reach `abs(t) >= 2.0` beside
  `K_b x 0.0455`.
- **30-minute slots**: `slot_test([Obs(when, value)], n_perm, seed=PERMUTATION_SEED,
  min_rows=SLOT_MIN_ROWS)` per timed member, `SLOT_MIN_ROWS = 10` (a slot under 10 rows is listed,
  not tested); slot family line `ALPHA / K_s` over the members with a p; a member's slots are read
  only when its p clears.
- **Runs across sessions**: `runs_z` over the signs of the per-session mean value, in session order;
  the report prints how many timed members have `z <= -2.0` beside `members x CHANCE`.
- **Detail blocks** for every stage-1 candidate, every pass and every timing candidate: window and
  weekday rows with n, mean and t; the slot table when its test clears; the mean value per ISO week.
- Every timing candidate is a candidate for the next discovery round, never an edge.

**D11. What the report prints, in order.** (1) Scope: source, windows and split dates (imported),
sessions per product and half, and per product and timeframe the candles, pairs, `doji`,
`no_unit`, `no_forward`, `clipped`, and pairs with a missing flow on either bar. (2) The family
summary: for each of primary, secondary, flow and readings, tested, stage-1 candidates against
expected, `K`, line, confirmed, consistent-bar count, passes; then the bucket, slot, and runs lines
of D10; then the sentence of D2 on what a pass is. (3) Primary table, one row per product: n,
sessions, slope, t, discovery slope and t, holdout slope and t, consistent bar, stage 1 with its
direction, holdout `direction * t`, PASS, and the slope with t on `raw[1]` and on `raw[4]`
(reported, not judged). (4) F-bin table for the primary members only, descriptive: bins on `F` of
`< -1`, `-1 to -0.25`, `-0.25 to 0.25`, `0.25 to 1`, `>= 1` (lower bound inclusive), with n and mean
`y` per product (15 rows). (5) Secondary table, same columns as (3), six rows. (6) Flow table, one
row per product: rows, rows with `x = 1`, mean `y` for `x = 1` and `x = 0`, contrast, t, discovery
and holdout contrast and t, the D7 columns. (7) Readings table, 36 rows: product, timeframe,
reading, expected sign, n, sessions, mean `y`, t, discovery and holdout mean, the D7 columns, share
of `y > 0`, mean `raw[1]` and `raw[4]`; an untested row shows n and `thin`. (8) Timing tables: one
row per timed member with the seven window means (with n), slot p and runs z; one row per timed
member with the five weekday means. (9) Detail blocks. The script prints the report, or writes it
with `--out`, and takes `--permutations` (default `PERMUTATIONS`, 10,000). Rejected: MFE and MAE (a
slope has no stop to set them against; DE-83's readouts belonged to the pattern question, which is
answered).

**D12. Records and gates.** The report goes to `tasks/follow-through-results-2026-10-20.md`; the
caller writes its reading on top, adds a `docs/market-dynamics-ledger.md` entry with the evidence
labels, and closes this plan's STATUS. No `Dnnn`: nothing changes system behaviour. Review need
check: not needed, because this is read-only investigation code whose guards are pinned by
red-then-green tests and four mutations, it reaches no running system, and it is cheap to undo.

**D13. What a pass would feed, and what it would not.** The live candles vote reads one 30m candle's
state (Premises: `mech_dimensions.py:999-1002`). A primary or flow pass would make the two-bar
reading a candidate to replace that vote, to be re-tested on sessions after 2026-10-19 first. That
is a change to what the trader receives, so it is the operator's decision, and it is not part of
this plan.

## Steps

The implementer is `sonnet-implementer-high`, in its own worktree off `main`. Every test is small: no
socket, database, subprocess, sleep, or wall clock. The test file loads the script the way
`tests/scripts/test_bar_patterns.py:25-32` does: put `scripts/` on `sys.path`, load
`scripts/follow_through.py` with `importlib.util.spec_from_file_location("follow_through", ...)`,
register it in `sys.modules`, and import `bar_patterns` and `bias_backtest` with
`importlib.import_module`. Candle fixtures are `Candle("30m", start, start + 1800, O, H, L, C, volume,
delta, 30)`, with `volume = 0, delta = 0` unless a test says otherwise, and the unit is 10. "b2 after
b1" means `b2.start_epoch == b1.end_epoch`.

**Step 0 (baseline).** `PYTHONPATH=src python -m pytest tests/scripts/test_bar_patterns.py
tests/scripts/test_bias_backtest.py -q` -> verify: `124 passed`.

**Step 1 (red): skeleton, and the pair, flow, and reading tests.**
Create `scripts/follow_through.py` with its module docstring (read-only, what it reads, this plan's
path), the imports of D1, the constants `TIMEFRAMES = ("15m", "30m", "1h")`, `PRIMARY_TF = "30m"`,
`F_CAP = 3.0`, `CARRY = 0.25`, `FLOW_COVERAGE_FLOOR = 0.90`, `FLOW_MISSING = "FLOW_MISSING"`,
`READINGS = ("CONTINUATION", "PAUSE", "REVERSAL", "FAILED_PUSH")`, `EXPECTED_SIGN = {"CONTINUATION":
"+", "PAUSE": "none", "REVERSAL": "-", "FAILED_PUSH": "-"}`, `F_BINS` (D11), `TWO_SIDED = 2 * CHANCE`,
these frozen dataclasses, and every public function with its final signature returning a neutral
value (`[]`, `{}`, `0.0`, `False`, `""`, `None`, or a dataclass of neutral fields):

- `Pair(product: str, timeframe: str, when: int, session: date, half: str, f_raw: float, f: float, past_open: bool, flow1: str, flow2: str, reading: str | None, y: float, raw: dict[int, float | None])`
- `PairSet(pairs: list[Pair], baseline: dict[str, float], doji: int, no_unit: int, no_forward: int, clipped: int, missing_flow: int)`
- `Row(x: float, y: float, session: date, when: int)`
- `Member(family: str, key: tuple[str, str, str, str], kind: str, product: str, rows: list[Row])`
- `MemberVerdict(tested: bool, estimate: float | None, t: float | None, discovery_estimate: float | None, discovery_t: float | None, holdout_estimate: float | None, holdout_t: float | None, consistent: bool, candidate: bool, direction: int, passed: bool)`
- `FamilyVerdict(verdicts: dict[tuple[str, str, str, str], MemberVerdict], tested: int, candidates: int, line: float | None, expected_candidates: float, passes: list[tuple[str, str, str, str]])`
- `follow_through(b1: Candle, b2: Candle) -> float` (F_raw, D3)
- `capped(f: float) -> float`
- `past_open(b1: Candle, b2: Candle) -> bool`
- `coverage(candle: Candle, minutes: dict[int, int]) -> float | None`
- `flow_of(candle: Candle, minutes: dict[int, int]) -> str`
- `strong_push(candle: Candle, unit: float) -> bool`
- `reading_of(b1: Candle, b2: Candle, unit: float, flow1: str, flow2: str) -> str | None`
- `measure_pairs(product: str, sessions: list[Session], timeframe: str, minutes: dict[str, dict[int, int]]) -> PairSet` (`minutes` keyed by contract)
- `flow_contrast_rows(pairs: list[Pair]) -> list[Row]`
- `clustered_slope(x: list[float], y: list[float], clusters: list) -> tuple[float, float | None] | None`
- `slope_contributions(x: list[float], y: list[float]) -> list[float]`
- `judge_family(members: list[Member]) -> FamilyVerdict`
- `timing_values(member: Member) -> list[float]`
- `timing_buckets(members: list[Member], verdicts: dict) -> BucketFamily`
- `slot_pass(members: list[Member], verdicts: dict, n_perm: int) -> dict`
- `analyse(...)`, `render(...)`, `load()`, `main()` (stubs).

Member keys are `(family, product, timeframe, name)`: `("primary" | "secondary", P, tf, "slope")`,
`("flow", P, "30m", "contrast")`, `("readings", P, tf, reading)`.

Create `tests/scripts/test_follow_through.py` with these tests. Each test asserts a positive arm and
its near miss together, so a stub fails it.

| test | arrange (O, H, L, C) | asserts |
|---|---|---|
| `test_follow_through_is_signed_by_push` | b1 (100, 110, 100, 108), b2 (108, 113, 107, 112); b1 (108, 110, 100, 102), b2 (102, 103, 97, 98); b1 (100, 110, 100, 108), b2 (108, 109, 103, 104) | `approx(0.4)`, `approx(0.4)`, `approx(-0.4)` |
| `test_past_open_needs_close_beyond_first_open` | b1 (100, 110, 100, 108); b2 (108, 109, 99, 99.5) and (108, 109, 100, 100.5) | True; False |
| `test_cap_limits_f_for_the_slope` | none | `capped(5.0) == 3.0`, `capped(-4.0) == -3.0`, `capped(0.7) == approx(0.7)` |
| `test_flow_reads_missing_below_coverage_floor` | up candle (100, 110, 100, 108), volume 100, starting at `T0`; delta 30 with `{T0: 90}` and `{T0: 89}`; delta -30 with `{T0: 100}`; delta 1 with `{T0: 100}`; volume 0 with `{T0: 100}` | `FLOW_WITH`; `FLOW_MISSING`; `FLOW_AGAINST`; `FLOW_FLAT`; `FLOW_MISSING` |
| `test_strong_push_needs_control_and_unit` | (100, 110, 100, 108.5); (100, 110, 100, 105) | True at unit 10, False at unit 11; False at unit 10 |
| `test_continuation_needs_flow_with` | b1 (100, 110, 100, 108.5), b2 (108.5, 113, 108, 112) | `"CONTINUATION"` with flows (WITH, FLAT); None with (FLAT, FLAT) |
| `test_pause_needs_small_answer` | b1 as above; b2 (108.5, 110, 107, 109) and (108.5, 112, 105, 109) | `"PAUSE"` with flows (MISSING, MISSING); None with the same flows for the second b2 |
| `test_reversal_after_weak_push_needs_answer_flow` | b1 (100, 110, 100, 105), b2 (105, 106, 96, 96.5) | `"REVERSAL"` with (FLAT, WITH); None with (FLAT, FLAT) |
| `test_strong_push_answered_strongly_splits_on_flow` | b1 (100, 110, 100, 108.5), b2 (108.5, 109, 98, 98.5) | `"REVERSAL"` with (AGAINST, WITH); `"FAILED_PUSH"` with (WITH, WITH) and with (FLAT, FLAT); None with (MISSING, WITH) |
| `test_answer_must_close_past_first_open` | b1 (100, 110, 100, 108.5); b2 (108.5, 109, 98, 98.5) and (108.5, 109, 99, 100.5) | `"FAILED_PUSH"` for the first with (WITH, WITH); None for the second with (WITH, WITH) |
| `test_mirror_gives_same_reading` | parametrized over five positive arms, `ids` `continuation`, `pause`, `weak`, `strong`, `failed`: the CONTINUATION arm with (WITH, FLAT), the PAUSE arm with (MISSING, MISSING), the weak-push REVERSAL arm with (FLAT, WITH), the strong-push REVERSAL arm with (AGAINST, WITH), and the FAILED_PUSH arm of `test_strong_push_answered_strongly_splits_on_flow` with (WITH, WITH); each candle reflected as `(200 - O, 200 - L, 200 - H, 200 - C)`, flows unchanged | the same reading as the unreflected arm |
| `test_contrast_rows_flag_against_then_with` | five `Pair`s: 30m past_open (AGAINST, WITH); 30m past_open (WITH, WITH); 30m past_open (MISSING, WITH); 30m not past_open (AGAINST, WITH); 15m past_open (AGAINST, WITH) | `[r.x for r in flow_contrast_rows(pairs)] == [1.0, 0.0]` |
| `test_measure_pairs_counts_doji_and_missing_forward` | the session set below, with session 6's candle 0 replaced by (100, 105, 95, 100) | `doji == 1`, `len(pairs) == 4`, `no_forward == 2`, `no_unit == 40` |
| `test_pair_outcome_is_excess_signed_by_push` | the session set below, with session 6's candle 2 replaced by (103, 107.5, 97.5, 102) | exactly one pair has `when == ` session 6 candle 3's `end_epoch` (assert the count first); its `f == approx(-0.1)`, `y == approx(-1/3, abs=1e-9)`, `raw[4] == approx(-0.9)` |

Flows in the tables are written `(flow1, flow2)`; WITH, AGAINST, FLAT stand for `FLOW_WITH`,
`FLOW_AGAINST`, `FLOW_FLAT`, and MISSING for `FLOW_MISSING`. A mirrored candle keeps its flow state,
because a flow state is relative to the candle's own direction.

**The session set** for the last two tests: six `bar_patterns.Session(day, "GCQ6", {"30m":
candles})` on 2026-06-22, 23, 24, 25, 26 and 29, each with eight consecutive 30m candles starting at
18:00 New York time on the calendar day before `day`. Candle `i` has close `C = [100, 101, 102, 103,
104, 110, 111, 112][i]`, `O = C - 1`, `H = max(O, C) + 4.5`, `L = min(O, C) - 4.5` (range 10, so
the unit of session 6 is 10 and sessions 1 to 5 have none). Call
`measure_pairs("GC", sessions, "30m", {})`; with no minutes every flow is `FLOW_MISSING`, which
neither test reads. The hand values: the baseline of the discovery half is the mean of `(C[k+2] -
C[k]) / 10` for k = 0 to 5, `22 / 60`; the pair ending at candle 3 has `d1 = -1`, `F = -(103 - 102)
/ 10`, `y = -((110 - 103) / 10 - 22 / 60) = -1/3`, `raw[4] = -(112 - 103) / 10`.

That is 13 single tests plus 5 parametrized cases: **18 collected**.
-> verify: `PYTHONPATH=src python -m pytest tests/scripts/test_follow_through.py -q` ends with
`18 failed`, no `error` in the summary, and every failure is an `AssertionError` (none an
`ImportError`, `AttributeError`, `KeyError`, `TypeError` or `StopIteration`). The baseline of Step 0
still passes 124. Commit the two files of this step (the skeleton script and the test file) and
nothing else.

**Step 2 (green): pairs, flow, readings.**
Implement `follow_through`, `capped`, `past_open` (D3), `coverage` and `flow_of` (D4),
`strong_push` and `reading_of` (D5), `measure_pairs` (D2, D3, D6: order the sessions by day; build
the `Placed` series and per-session offsets the way `bar_patterns.measure` does at :417-421; take
`baseline = measure(product, sessions, timeframe).baseline` and `units` from
`bar_patterns.session_units`; for every session with a unit and every `k >= 1` with `b1 =
candles[k-1]`, `b2 = candles[k]` consecutive, apply the D3 order, compute both flows with
`flow_of(b, minutes.get(session.contract, {}))`, count `missing_flow` when either is
`FLOW_MISSING`, and build the `Pair`), and `flow_contrast_rows` (D8).
-> verify: `PYTHONPATH=src python -m pytest tests/scripts/test_follow_through.py -q` -> `18 passed`;
Step 0's command -> `124 passed`; `python -m ruff check --no-cache scripts/follow_through.py
tests/scripts/test_follow_through.py` -> `All checks passed!`. Commit.

**Step 3 (red): the statistics, family, and timing tests.** Append to the test file. Fixture
helpers: `DISC` = the 10 weekdays ending 2026-07-01 (06-18, 06-19, 06-22 to 06-26, 06-29, 06-30,
07-01) and `HOLD` = the 10 weekdays starting 2026-07-02 (07-02, 07-03, 07-06 to 07-10, 07-13 to 07-15);
every member is a GC member, so the split is 2026-07-01. `slope_rows(days, sign, c)` gives, for the
g-th day, three rows with `x = 0, 1, 2` and `y = sign * (x + c * u[x])`, where `u = (-0.5, -0.5, 0.5)`
for even g and `(0.5, 0.5, -0.5)` for odd g, `when` = 12:00 New York time on that day. Every test
that reads a verdict asserts `key in fam.verdicts` first.

| test | arrange | asserts |
|---|---|---|
| `test_clustered_slope_hand_computed` | x `[0, 1, 2, 0, 1, 2]`, y `[0, 1, 3, 1, 2, 2]`, clusters `aaabbb`; the same with clusters `aaaaaa`; x `[1] * 6` with clusters `aaabbb` | first is not None and `== (approx(1.0), approx(2.0))`; second None; third None |
| `test_slope_on_indicator_is_mean_difference` | x `[1, 1, 0, 0, 1, 0]`, y `[3, 5, 1, 2, 4, 0]`, clusters `abcdef` | not None; slope `approx(3.0)` |
| `test_slope_contributions_average_to_slope` | x and y of the first fixture | `len == 6`; mean `approx(1.0)` |
| `test_member_gates` | `mean` member A: two rows on each `DISC` day and one on each `HOLD` day, minus one `HOLD` row (29 rows); B: the same without the removal (30); `contrast` member C: three rows a day over `DISC` and `HOLD` with x 1 on 10 rows and 0 on 50; D: three rows a day with x `[1, 0, 1]` on even days and `[0, 1, 0]` on odd days (30 and 30); y = row index mod 5 everywhere | `tested` False, True, False, True |
| `test_stage_one_is_two_sided` | `slope` member N: `slope_rows(DISC + HOLD, -1, 0.5)`; Z: rows of `slope_rows(DISC + HOLD, 1, 0.5)` with `y` replaced by `0.5 * u[x]` | N `candidate` True and `direction == -1`; Z `candidate` False |
| `test_confirmation_needs_same_sign_in_holdout` | P: `slope_rows(DISC, -1, 0.5) + slope_rows(HOLD, -1, 0.5)`; Q: `slope_rows(DISC, -1, 0.5) + slope_rows(HOLD, 1, 0.5)`; one family | P `passed` True and `consistent` True; Q `candidate` True, `passed` False, `consistent` False |
| `test_stage_two_line_scales_with_candidate_count` | M: `slope_rows(DISC, 1, 0.5) + slope_rows(HOLD, 1, 3.0)`; in the arrange, assert `clustered_slope` over M's `HOLD` rows has `t == approx(2.0)`; family one `[M]`; family two `[M, M2, M3]`, copies of M under other keys | `passed` True in family one; False for all three in family two |
| `test_expected_candidates_is_two_sided` | three `mean` members of 30 rows as B; two of 10 rows | `fam.tested == 3`; `fam.expected_candidates == approx(3 * 2 * CHANCE, rel=1e-3)` |
| `test_bucket_line_is_two_sided` | one `mean` member: two rows on each of 20 Wednesdays, 10 on or before 2026-07-01 and 10 after, all at 12:00 New York time, y alternating 1.0 and -0.5; its verdicts from `judge_family` | `timing_buckets([member], verdicts).k == 2`; `.line == approx(stage_two_line(4))` |
| `test_timing_values_by_kind` | a `slope` member with the first fixture's six rows (sessions `DISC[0]` and `DISC[1]`); a `mean` member of three rows with y 0.5, -1.0, 2.0 | slope: `len == 6`, mean `approx(1.0)`; mean: `== [0.5, -1.0, 2.0]` |

Ten tests: **28 collected**.
-> verify: the file reports `10 failed, 18 passed`, each failure an `AssertionError`. Commit the
test file alone.

**Step 4 (green): statistics, families, timing, report, loader.**
Implement `clustered_slope` and `slope_contributions` (D7, D10), `judge_family` (D7: halves with
`half_of(row.session, DISCOVERY_LAST[member.product])`; the estimate per kind; the gate; the
consistent bar; stage 1 with `abs`; `K`, `stage_two_line(K)`, confirmation on `direction *
holdout_t`; `expected_candidates = tested * TWO_SIDED`), `timing_values` (contributions for `slope`,
`y` for `mean`; a `contrast` is never timed), `timing_buckets` (D10, rows `(key, label, n, mean, t)`
with `window_of(row.when, get_product(product).market_hours)` and the session's weekday; line
`stage_two_line(2 * K_b)`; `over_two` counts `abs(t) >= EDGE_T`; `expected_over_two = K_b *
TWO_SIDED`; candidates `abs(t) >= line`), `slot_pass` (D10, over timed members), `analyse` (sessions
by `build_sessions` per product, `measure_pairs` per product and timeframe, the members of D7 to D9,
the four families judged separately, then timing over the merged verdicts; the study keeps the
`PairSet`s, because the raw-horizon slopes and the F-bin table of D11 read `raw[1]`, `raw[4]` and
`f` from the pairs, not from the member rows), `render` (D11, with `_md`, `_f`, `_pct`), `load` (D2, through `bias_backtest.query`), and `main` (`--out`,
`--permutations`; writes UTF-8 with `newline="\n"` like `bar_patterns.main`).
-> verify: `PYTHONPATH=src python -m pytest tests/scripts/test_follow_through.py -q` -> `28 passed`;
Step 0's command -> `124 passed`; ruff on both files clean. Commit.

Then, on the committed code, run each mutation, run the named test, see it fail, and restore with
`git checkout -- scripts/follow_through.py` (safe here: the fix is committed):

| mutation | test that must fail |
|---|---|
| `reading_of` drops `past_open` from `answer_opp` | `test_answer_must_close_past_first_open` |
| `measure_pairs` signs `y` by bar 2's direction instead of `d1` | `test_pair_outcome_is_excess_signed_by_push` |
| `clustered_slope` drops the `G/(G-1)` factor | `test_clustered_slope_hand_computed` |
| `judge_family` stage 1 tests `discovery_t >= EDGE_T` without `abs` | `test_stage_one_is_two_sided` |

-> verify: four failures seen, then `git status --short scripts/follow_through.py` prints nothing.
Report the four outputs.

**Step 5 (caller): run and record.** From the main tree after the merge (the worktree has no
`.env.prod`, and none is copied), with `$env:PYTHONPATH="src"`:

1. Smoke: `python scripts/follow_through.py --permutations 200 --out
   <scratchpad>/follow-through-smoke.md` -> verify: the file exists, the primary table has 3 rows,
   the readings table 36, and the scope table shows pairs for all nine product and timeframe rows.
   Compare the 30m pair counts with the Premises sizing (ES 3,852, GC 6,436, NQ 3,937 before the
   unit and forward drops); a count far below that is a STOP.
2. Full, in the background, logged in STATUS as a running job: `python scripts/follow_through.py
   --out tasks/follow-through-results-2026-10-20.md` -> verify: the file exists, and the family
   summary names `K` and the line for each of the four families.
3. The records of D12, then this plan's STATUS.

The caller also runs the gates: `PYTHONPATH=src python -m pytest tests -q`, `python -m ruff check
--no-cache src scripts tests`, and `python scripts/vale_changed.py` for the plan and results prose.

## Risks and escalation

- **High-risk surfaces: none.** No live trading or emission path, no schema, no concurrency, no data
  write. The one live dependency is a read through `docker compose exec` on the production database,
  the route both imported scripts already use.
- **The same six months were read by the bar-pattern run** (D2). The halves still guard against
  selection among this plan's cells, but not against the choice of question, so a pass is a
  candidate for sessions after 2026-10-19 and the reading on top of the results says so.
- **GC flow is partial** (D4). The floor drops about 5% of GC 30m candles from the flow conditions;
  the scope table prints the count per product and timeframe. If GC's missing share at 15m is far
  above the 30m figure, the caller notes it in the reading; the floor is not changed after a number
  exists.
- **Thin cells.** FAILED_PUSH sized at 28 to 33 at 30m and will be smaller at 1h; thin is the answer
  for those cells on this history.
- **Import coupling.** The script depends on names inside `bar_patterns.py`; that file is frozen by
  its own CONTRACT, so the names won't move under it. If any import in D1 fails to resolve, STOP.
- **STOP** and come back if Step 1's red run shows an error that a rename can't fix, if any step
  needs a change to `bar_patterns.py`, `bias_backtest.py` or anything under `src/`, or if the smoke
  run's 30m pair counts fall far below the Premises sizing.

## Working notes

Established this run (2026-10-20), each with its source:

- `scripts/bar_patterns.py` exports what this study needs: `WINDOWS`, `DISCOVERY_LAST`,
  `LAST_SESSION` (:61-81), `FLOOR`, `SMALL` (:84-86), `HORIZONS`, `PRIMARY` (:92-93), `MIN_ROWS`,
  `MIN_HALF_SESSIONS`, `SLOT_MIN_ROWS`, `ALPHA`, `CHANCE`, `PERMUTATIONS`, `WINDOW_ORDER`, `WEEKDAYS`
  (:96-103), `Session`, `Placed`, `BucketFamily` (:106-184), `window_of` (:334), `build_sessions`
  (:353), `forward_candles` (:387), `signed_excess` (:402), `measure` (:411, whose `.baseline` is the
  per-half drift of D8), `stage_two_line` (:482), `runs_z` (:593), `CONTRACTS`, `FIRST_BAR`, `LAST_BAR`
  (:919-921).
- `bar_patterns.load` sets volume, bid and ask to 0 (:944-955), so its candles carry `delta == 0` and
  `volume == 0`; this study needs its own loader that selects `volume, bid_volume, ask_volume`.
- `bar_patterns.judge` and `bucket_family` are one-sided (`mean > 0`, `t >= line`; :535-540, :587-589),
  so they don't do the two-sided job of D7 here; reuse stops at `stage_two_line`.
- `bias_backtest.clustered_t` (:922-939) uses `G/(G-1) * sum_c (cluster deviation sum)^2 / n^2`;
  `slot_test` (:965-1010) is direction-free (variance of slot means) and permutes within session;
  `half_of` (:340); `Obs` (:263); `_f`, `_pct`, `_md` (:1077-1088); `query` (:1369).
- `candles/model.py`: `shape_of` (:123), `classify_candle` (:144; `*_IN_CONTROL` = body >= 0.60 and
  close in the outer third, and a defended wick of 0.50 can't coexist with a 0.60 body), `flow_state`
  (:173; FLOW_FLAT under 2% of volume, and for a doji), `Candle` fields (:41-52).
- The live candles vote reads one 30m candle: `ai/mech_dimensions.py:999-1002` takes the 30m `state`
  and maps `lean_of` to LONG, SHORT, or NEUTRAL.
- Measured on the tape (Premises rows 1-4): GC 30m flow coverage; the F distribution and the four
  readings' sizes at 30m. The sizing query read bar 1 and bar 2 only, never a forward bar, so no
  outcome was seen before the cut points were fixed.
- Ruled out, with reasons in Decisions: a one-sided slope (D7), a contrast inside the reversal
  reading (D8), an interaction regression (D8), the bar-pattern `judge` (D7), flow timing on the
  contrast (D10), splitting readings by push side (D6), an unclipped F (D3), MFE and MAE (D11).
