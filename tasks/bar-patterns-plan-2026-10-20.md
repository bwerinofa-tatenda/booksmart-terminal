# Bar-pattern measurement on GC, ES and NQ (plan)

```
STATUS: complete
LAST UPDATED: 2026-10-20T14:41:41Z, CONTRACT, Premises, Decisions D1-D13, Steps 0-5, Risks, Working notes
TOOLS: Bash answered (git rev-parse HEAD -> 2dc93f79acc431520d12779668364cd339bca024) 2026-10-20T14:25Z;
       PowerShell answered the psql reads; HEAD re-read as 2c558834 at 14:35Z
DONE: plan written; frozen 2026-10-20 with the brief, dab42556
      Steps 0-4 by sonnet-implementer-high, rebased and fast-forwarded: 96097899 red, 43625fd8 green,
      3cae2745 red, afcf9bad green, 0b1fe836 report; 3 of 3 mutations killed.
      Smoke run at 200 permutations: 25 s, clean. Real-data check: excess == raw - signed baseline
      on all 20,646 events (the implementer's OPEN 1 mutant has no test; the behaviour is right).
NEXT: full run in background (job bdiqfc1d4), writing tasks/bar-patterns-results-2026-10-20.md.
      Check: ls that file and its line count. Full suite + ruff + Vale in background (bytmvqz8e).
      Then: reading on top of the results, DE-83 status, ledger entry, worktree removal.
DECIDED: D1-D13 below; three phases (Steps 1-2, Steps 3-4, Step 5), so the high tier holds;
         review need check: not needed (D12)
OPEN: none
```

Request: `tasks/operator-rulings.md`, 2026-10-20 entries "two-candle patterns" and "the bar-pattern
measurement gets its go". Main at `2dc93f79` when dispatched, `2c558834` when this plan was written
(one docs commit between them, no code). Pattern set: `tasks/bar-patterns-reference-2026-10-20.html`.
Decision rule fixed in advance by DE-83 (`docs/work-inventory.md`).

## CONTRACT

**FROZEN:** 2026-10-20

**Deliverables**

1. `scripts/bar_patterns.py`: a read-only research script that counts the ten patterns of Decision 6
   on the 15m, 30m, 1h and 4h candles of GC, ES and NQ over the front-month windows of Decision 3,
   reads the move after each in the unit of Decision 5, and judges every cell by Decision 10 and the
   timing split by Decision 11. It writes nothing to the database. It imports from
   `scripts/bias_backtest.py` and `booksmart.indicators.candles.model` and copies neither.
2. `tests/scripts/test_bar_patterns.py`: the 41 tests named in Steps 1 and 3, committed red before
   the code that turns them green.
3. `tasks/bar-patterns-results-2026-10-20.md`: the report of the full run (`--permutations 10000`),
   with the caller's reading on top.
4. The records of Decision 12: the DE-83 row's status, a `docs/market-dynamics-ledger.md` entry, and
   this plan's STATUS.

**Done when** (each is yes or no)

- [ ] `PYTHONPATH=src python -m pytest tests/scripts/test_bar_patterns.py tests/scripts/test_bias_backtest.py -q`
      reports `124 passed` (41 new plus the 83 of the baseline).
- [ ] `git log` shows the Step 1 red commit before the Step 2 green commit, and the Step 3 red commit
      before the Step 4 green commit, each red commit touching only the files its step names.
- [ ] `python -m ruff check --no-cache src scripts tests` prints `All checks passed!`.
- [ ] `git diff 2c558834 --stat -- src config skills alembic frontend scripts/bias_backtest.py` is empty.
- [ ] The three mutations of Step 4 were each run, each killed by the named test, and each reverted.
- [ ] The results file exists, was produced by one run at `--permutations 10000`, and holds one
      verdict row for each of the 240 cells, the family summary, the timing tables and the detail
      blocks of Decision 11.
- [ ] The DE-83 row and the ledger entry cite the results file.

**Anti-goals**

- No prompt, skill, profile or `config/` change, and nothing under `src/`. A pattern that passes goes
  back to the operator; it does not go into the bias prompt here.
- No database write of any kind: no table, view, row, or edit to `research.front_month`.
- No edit to `scripts/bias_backtest.py`; import from it only.
- No pattern, horizon, threshold, window or bucket beyond those fixed in Decisions 3 to 11, no sweep
  over any parameter, and no re-run with changed parameters after a number exists.
- No filter on `minute_bars.source`, and no use of `research.fm_bars`.
- No new package. The normal quantile is `statistics.NormalDist`.
- No assertion on rendered report text in any test.
- A timing cell that clears its line is never reported as an edge; it is a candidate for the next
  discovery round.

## Premises

| claim | label | evidence | when |
|---|---|---|---|
| `minute_bars` holds, for the seven contracts used, history and live rows: ESU6 97,235 history (02-12 to 09-18) and 20,827 live (07-19 to 08-19); ESZ6 28,140 history and 2,808 live; GCM6 76,609 history; GCQ6 88,870 history and 10,279 live; GCZ6 63,927 history and 13,059 live; NQU6 98,051 history and 18,000 live; NQZ6 28,137 history and 2,810 live | measured | `select instrument, source, count(*), min(timestamp), max(timestamp) from public.minute_bars where instrument ~ '^(GC\|ES\|NQ)[A-Z][0-9]+$' group by 1,2` | 2026-10-20 |
| `minute_bars` has one row per minute per contract (primary key `(timestamp, instrument)`), so history and live rows never duplicate a minute | measured | `pg_constraint` query: `minute_bars_pkey PRIMARY KEY ("timestamp", instrument)` | 2026-10-20 |
| `minute_bars.timestamp` is the opening edge of the minute | mechanism | `alembic/versions/0037_minute_bars_opening_edge.py:1-11` | 2026-10-20 |
| Front month by weekly volume per day: ESU6/NQU6 from the week of 06-15 (ES 722,595, NQ 287,129; the week before 107,033 and 25,904); ESU6 still 206,160 and NQU6 84,204 in the week of 09-14; ESZ6/NQZ6 rows start 2026-09-17 23:26Z; GCM6 from the week of 03-23 (51,075) to 05-25; GCQ6 from 05-25 (63,714) to the week of 07-27 (25,952 over 4,601 minutes); GCZ6 from the week of 08-03 (100,636) | measured | weekly `sum(volume) / count(distinct date)` per contract over `public.minute_bars` since 2026-03-01 | 2026-10-20 |
| Before 06-15, ESU6 and NQU6 traded under 5,000 contracts a day (untraded back month) | measured | same query, weeks 03-02 to 06-01 | 2026-10-20 |
| `research.front_month` is stale: ESU6 and NQU6 valid to 2026-12-31 and no Z6 rows | measured | `select * from research.front_month` | 2026-10-20 |
| `research.fm_bars` reads `minute_bars_pre0037` and keeps only `source = 'history'` | measured | `select pg_get_viewdef('research.fm_bars'::regclass, true)` | 2026-10-20 |
| Sessions with at least 1,200 minutes in the Decision 3 windows: all sources ES 84, GC 141, NQ 85; history only ES 64, GC 121, NQ 66 | measured | session-count query over the windows, `count(*) filter (where n >= 1200)` with and without `source = 'history'` | 2026-10-20 |
| Sessions with at least 690 minutes, up to 2026-10-19: ES 88, GC 144, NQ 88; the session at half the count is 2026-08-17 for ES and NQ and 2026-07-01 for GC | measured | `row_number()` over sessions with `n >= 690`, `rn = tot/2` | 2026-10-20 |
| No row of the seven contracts since 2026-03-22 has an impossible OHLC (low <= 0, high < low, open or close outside the range) | measured | `count(*) filter (where low <= 0 or high < low or ...)` per instrument: 0 for all seven | 2026-10-20 |
| The session window runs 18:00 ET of the day before to 17:00 ET, end exclusive, so the 17:00 to 18:00 ET break (populated only in history-plant rows) is in no candle | mechanism | `src/booksmart/indicators/liquidity/historical_levels.py:544-566`; `src/booksmart/products/gc.py:57-59` | 2026-10-20 |
| `build_candles` anchors candles on the session start and steps 14,400 s for 4h, so 4h candles are 18-22, 22-02, 02-06, 06-10, 10-14 and 14-17 ET, the reference page's 17:00 Chicago anchor | mechanism | `src/booksmart/indicators/candles/model.py:13`, `:89-107` | 2026-10-20 |
| `aggregate` builds no candle with under 50% of its minutes | mechanism | `src/booksmart/indicators/candles/model.py:22`, `:69-71` | 2026-10-20 |
| The live indicator's size measure, `size_ratio`, divides by the mean range of the last 10 candles of the same timeframe, so in Asia it is measured against Asia candles | mechanism | `src/booksmart/indicators/candles/model.py:197-205` | 2026-10-20 |
| `MarketHoursSpec.tz` is America/New_York and `cash_session` is 09:30 to 16:00 for GC, ES and NQ | mechanism | `src/booksmart/products/gc.py:56,63`; `es.py:73,80`; `nq.py:71,78` | 2026-10-20 |
| `general_bucket`, `slot_label` and `session_date` in `bias_backtest.py` are on the New York clock, the session being the NY date six hours after the moment | mechanism | `scripts/bias_backtest.py:87`, `:335-358` | 2026-10-20 |
| `slot_test` permutes values within each session, takes `n_perm`, `seed` and `min_rows`, and returns `p = (1 + hits) / (1 + n_perm)` | mechanism | `scripts/bias_backtest.py:965-1010` | 2026-10-20 |
| `edge_verdict` is DE-83's fixed bar (mean > 0, clustered t >= 2.0, both halves positive) and takes `discovery_last` | mechanism | `scripts/bias_backtest.py:942-962` | 2026-10-20 |
| On 15m candles against the week's mean 15m range, the share at 1.0x or more is ES 15.4% Asia vs 67.1% 10:00-16:00 ET, GC 35.3% vs 40.3% (GC 08:00-10:00 ET 73.8%), NQ 23.1% vs 58.6%; at 1.5x, ES 3.3% vs 36.2%, GC 12.4% vs 15.4%, NQ 5.4% vs 29.9% | measured | `time_bucket('15 minutes')` ranges over the windows, ratio to `avg(r) over (partition by p, week)`, grouped by ET window | 2026-10-20 |
| The Decision 5 unit (prior five sessions) gives the floor the same effect as that weekly mean | not measured | the weekly mean above includes the same week's later candles; the script prints the floor's effect per window (Step 2) | 2026-10-20 |
| Price drifted inside the windows: GCQ6 4,540.7 to 4,028.8 (05-27 to 07-28), NQU6 30,329.0 to 29,435.75, ESU6 7,558.0 to 7,636.0 | measured | first and last close per contract window | 2026-10-20 |
| `1 - Phi(2.0) = 0.02275`; the one-sided Bonferroni line `Phi^-1(1 - 0.05/K)` is 1.645, 2.128, 2.326, 2.576 and 2.807 for K = 1, 3, 5, 10 and 20 | measured | `python -c "from statistics import NormalDist ..."` | 2026-10-20 |
| `slot_test` takes 0.87 s per 1,000 permutations at 2,800 rows over 140 sessions, and 0.08 s at 300 rows | measured | timed run of `bias_backtest.slot_test` on synthetic `Obs` | 2026-10-20 |
| The full run's slot tests take at most about 35 minutes (240 cells x 8.7 s), less in practice because most cells are far smaller | not measured | inference from the row above; the caller runs it in the background (Step 5) | 2026-10-20 |
| At 10,000 permutations the smallest p is 1/10,001 = 0.0001, below the smallest slot line 0.05/240 = 0.00021, so a slot test can clear its line | mechanism | `scripts/bias_backtest.py:1010` (the p formula) and the cell count of Decision 6 | 2026-10-20 |
| `tests/scripts/test_bias_backtest.py` passes 83 on this tree | measured | `PYTHONPATH=src python -m pytest tests/scripts/test_bias_backtest.py -q`: `83 passed in 1.07s` | 2026-10-20 |
| The earlier candle studies score candle states against signal outcomes and count no bar pattern, so they hold nothing to reuse but the candles model | mechanism | `scripts/candle_replay.py:273` (`score(signals, events, days)`); `tasks/candlestick-specialist-2026-09-21.md:235` mentions NR4/NR7 only as practitioner reading | 2026-10-20 |

## Decisions

**D1. One new script that imports, never copies.** `scripts/bar_patterns.py` imports from
`bias_backtest` (`query`, `session_date`, `half_of`, `general_bucket`, `clustered_t`, `edge_verdict`,
`slot_test`, `Obs`, `EDGE_T`, `PERMUTATION_SEED`, `_md`, `_f`, `_pct`) and from the candles model
(`Candle`, `build_candles`, `CLOSE_HIGH_SHARE`, `CLOSE_LOW_SHARE`), plus `_trading_date_window_utc`
from `indicators/liquidity/historical_levels.py`, `get_product` from `products/registry.py` and `Bar`
from `feeds/bars/series.py`. Rejected: editing `bias_backtest.py` (it carries a frozen CONTRACT and
the D650/D651 results); copying its statistics (two copies drift).

**D2. The loader reads `public.minute_bars` directly, all sources.** One `COPY` through `query()`:
`instrument, extract(epoch from timestamp)::bigint, open, high, low, close, source` for the seven
contracts of D3, `timestamp >= '2026-03-22 22:00+00' and timestamp < '2026-10-19 21:00+00'`, ordered by
instrument and timestamp. Each row becomes a `series.Bar` with `volume`, `bid_volume`, `ask_volume`
and `num_trades` set to 0, because the study reads price only. Rejected: `research.fm_bars` (stale map,
the pre-0037 table, history only); a `source = 'history'` filter (loses 20, 20 and 19 complete
sessions on ES, GC and NQ, and price from either writer is the exchange's print); `bias_backtest.load`
(it reads runs and events and refuses a second contract).

**D3. Front-month windows by session date, fixed now.** A session's trading date `d` belongs to one
contract; bars of any other contract in that session are ignored. `LAST_SESSION = 2026-10-19`.

| product | contract | first session | last session |
|---|---|---|---|
| GC | GCM6 | 2026-03-23 | 2026-05-26 |
| GC | GCQ6 | 2026-05-27 | 2026-07-28 |
| GC | GCZ6 | 2026-08-03 | 2026-10-19 |
| ES | ESU6 | 2026-06-15 | 2026-09-17 |
| ES | ESZ6 | 2026-09-18 | 2026-10-19 |
| NQ | NQU6 | 2026-06-15 | 2026-09-17 |
| NQ | NQZ6 | 2026-09-18 | 2026-10-19 |

GC has no data from 07-29 to 08-02; those sessions are simply absent. ESU6 and NQU6 stay in use
through the roll week because they still traded 206,160 and 84,204 a day; Z6 has no rows before the
evening of 09-17. Rejected: the stale `research.front_month` map.

**D4. Candles are the live indicator's.** For each session, take the window from
`_trading_date_window_utc(d, mh)` (start inclusive, end exclusive, on bar epochs), select that
session's contract's bars inside it, and call `build_candles(bars, tf, start, end)` for each of
`15m`, `30m`, `1h`, `4h`. A candle under 50% coverage does not exist. Rejected: a separate
aggregation, which would measure candles the live system never builds.

**D5. The unit ("ATR" in the report) is the mean candle range of the prior five sessions.**
`U(product, tf, d)` is the mean of `high - low` over every candle of that timeframe in the five most
recent earlier sessions of the product that have at least one candle of it, across contract
boundaries. No unit (fewer than five earlier sessions, or a mean of 0) means no event from session
`d`. One unit serves the size floors and the returns. Rejected: ATR(14) on the same timeframe and the
live `size_ratio`, because both are built from the last few candles, so in Asia they are Asia-sized
and the floor would pass the ripples it exists to drop; the 5m ATR from `signals/geometry.py` (the bias
test's), because a 5m scale says nothing about a 4h candle.

**D6. Ten patterns, both sides, exact definitions, fixed now.** Bars `b1..bn` are consecutive candles
of one session: each starts where the previous ends. The last bar is `bn`; the event is at its end.
`R = H - L`. `CLV = (C - L) / R` and needs `R > 0`. `P = (C2 - L1) / R1`. Constants: `FLOOR = 1.0`,
`WIDE = 1.5`, `SMALL = 0.5`, `TWEEZER = 0.1`, `WICK = 2/3`, `HI = CLOSE_HIGH_SHARE` (0.67),
`LO = CLOSE_LOW_SHARE` (0.33). The floor rule: the bar that carries the signal needs `R >= FLOOR * U`;
a bar the pattern calls wide needs `R >= WIDE * U`.

| code | name | LONG | SHORT |
|---|---|---|---|
| OB | Outside bar | `H2 > H1`, `L2 < L1`, `R2 >= 1.0U`, `CLV2 >= HI` | same range test, `CLV2 <= LO` |
| ENG | Engulfing (bodies) | `C1 < O1`, `C2 > O2`, `C2 > O1`, `R2 >= 1.0U` | `C1 > O1`, `C2 < O2`, `C2 < O1`, `R2 >= 1.0U` |
| IB | Inside bar after a wide bar | `R1 >= 1.5U`, `H2 <= H1`, `L2 >= L1`, `P >= HI` | same, `P <= LO` |
| SC | Small candle in a wide bar's range (the operator's wording, inside bars included) | `R1 >= 1.5U`, `R2 <= 0.5 R1`, `L1 <= C2 <= H1`, `P >= HI` | same, `P <= LO` |
| TBR | Two-bar reversal (tweezer) | `abs(L2 - L1) <= 0.1U`, `C1 < O1`, `C2 > O2`, `CLV2 >= HI`, `R2 >= 1.0U` | `abs(H2 - H1) <= 0.1U`, `C1 > O1`, `C2 < O2`, `CLV2 <= LO`, `R2 >= 1.0U` |
| KR | Key reversal bar | `L2 < L1`, `C2 > C1`, `CLV2 >= HI`, `R2 >= 1.0U` | `H2 > H1`, `C2 < C1`, `CLV2 <= LO`, `R2 >= 1.0U` |
| FT | Follow-through bar | `C1 > O1`, `R1 >= 1.5U`, `C2 > H1` | `C1 < O1`, `R1 >= 1.5U`, `C2 < L1` |
| PIN | Pin bar (b1 is the prior bar) | `min(O2, C2) - L2 >= (2/3) R2`, `L2 < L1`, `L1 <= C2 <= H1`, `R2 >= 1.0U` | `H2 - max(O2, C2) >= (2/3) R2`, `H2 > H1`, `L1 <= C2 <= H1`, `R2 >= 1.0U` |
| 3BR | Three-bar reversal | `C1 < O1`, `R1 >= 1.5U`, `R2 <= 0.5 R1`, `C3 > O3`, `R3 >= 1.0U`, `C3 > (O1 + C1)/2` | `C1 > O1`, `R1 >= 1.5U`, `R2 <= 0.5 R1`, `C3 < O3`, `R3 >= 1.0U`, `C3 < (O1 + C1)/2` |
| NR7 | Narrowest of seven, then a close-confirmed break (b8 is the break bar) | `0 < R7 < min(R1..R6)`, `C8 > H7`, `R8 >= 1.0U` | `0 < R7 < min(R1..R6)`, `C8 < L7`, `R8 >= 1.0U` |

That is 10 patterns x 2 sides x 4 timeframes x 3 products = **240 cells**, every one counted. One
event may belong to several patterns (an outside bar can also be a key reversal); each cell is its
own question. Rejected: the "last engulfing" variant and NR4 (each needs a definition the reference
page doesn't give, and adds cells); a floor sweep (selection on noise). The NR7 break is
close-confirmed because the candles carry no intrabar order of high and low.

**D7. Event, entry and horizons.** The event is at the end of the last pattern bar, entry at its
close `C0`. The primary horizon is **2 candles** of the same timeframe (the operator's 30m and 60
minutes); 1 and 4 candles are reported, never judged. A forward candle must follow the previous one
with a gap of exactly 0 or 3,600 s (the daily break) and be of the same contract as the event's
session; otherwise that horizon has no value, and an event with no 2-candle value is dropped and
counted. `fwd_h = s * (C_h - C0) / U` with `s = +1` LONG, `-1` SHORT. At the 2-candle horizon, MFE is
`(max high - C0) / U` LONG and `(C0 - min low) / U` SHORT, and MAE the mirror. Pattern bars never span
a session; forward candles may cross the daily break, because otherwise every late-session event,
including all 4h events from 10:00 ET, loses its outcome.

**D8. The judged value is the excess over the drift.** For each product, timeframe and half, the
baseline is the mean of `(C_2 - C0) / U` over every candle of that half (by its own session) that has
a unit and a 2-candle forward window. The judged value is `excess = s * (fwd_long - baseline)`. The
raw signed move is reported beside it. Rejected: judging the raw move, because GCQ6 fell 512 points
inside the window, so every short pattern there would collect drift as edge.

**D9. Halves per product, fixed now.** `DISCOVERY_LAST = {GC: 2026-07-01, ES: 2026-08-17, NQ:
2026-08-17}`, the session at half the count of each product's sessions (Premises). The first five
sessions of each product fall in discovery and carry no unit, so discovery is about five sessions
short of half. Rejected: one date for all three (GC's window starts 12 weeks earlier, so one date
splits it unevenly).

**D10. The verdict, and how it accounts for 240 cells.** A cell is **tested** when it has at least
`MIN_ROWS = 30` events and at least `MIN_HALF_SESSIONS = 10` sessions in each half; a thinner cell is
listed as thin and counted nowhere. For every tested cell:

1. **Fixed bar** (DE-83, unchanged): `edge_verdict(excess, sessions, DISCOVERY_LAST[product]).edge`.
2. **Stage 1, discovery screen**: discovery mean > 0 and `clustered_t` on the discovery rows >= 2.0.
   Under no edge, the expected number of stage-1 candidates is `tested x 0.02275`; the report prints
   it beside the count found.
3. **Stage 2, holdout confirmation**: with `K` the number of stage-1 candidates, the line is
   `z* = NormalDist().inv_cdf(1 - 0.05 / K)`. A candidate is confirmed when its holdout mean > 0 and
   its holdout `clustered_t >= z*`. Because the holdout sessions played no part in the selection,
   this holds the chance of any false confirmation at 5% however many cells were screened.
4. **PASS** = fixed bar and confirmed. A pass is a candidate for the replay re-test with new held-out
   sessions (DE-83), not a prompt change.

Rejected: the fixed bar alone (about 5.5 of 240 tested cells clear `t >= 2` by chance at
`240 x 0.02275`); a Bonferroni line on the pooled t over all 240 (`z = 3.53`, it spends the holdout on
selection and buries every real but modest effect); a false-discovery-rate procedure (more machinery
for the same purpose, and its guarantee is weaker for a go/no-go call).

**D11. The timing split, buckets named now** (ruling 2026-09-24). All on the New York clock, which is
`MarketHoursSpec.tz` for all three. The event time is the end of the last pattern bar (when the
trade is taken).

- **Windows** (`window_of(epoch, mh)`), the ruling's buckets with the reference page's overnight
  windows inside "overnight": `asia` 18:00 to 03:00, `london` 03:00 to 08:00, `us data` 08:00 to cash
  open, `cash open` the first 60 minutes of `mh.cash_session`, `midday` to 60 minutes before the cash
  close, `close` the last 60 minutes of the cash session, `late` cash close to 18:00 (it holds the
  17:00 end of the last 4h candle). Collapsing `asia`, `london`, `us data` and `late` to `overnight`
  gives `general_bucket` exactly; a test pins that.
- **Weekday** of the session date, Monday to Friday.
- **30-minute slots**: `slot_test(obs, n_perm, seed=PERMUTATION_SEED, min_rows=SLOT_MIN_ROWS)` with
  `SLOT_MIN_ROWS = 10`, one question per tested cell; a slot below 10 rows is listed, not tested.
- **Runs across sessions**: the Wald-Wolfowitz z over the signs of the per-session mean excess, in
  session order (sessions with a mean of exactly 0 left out; no z with no positive or no negative
  session). A negative z means wins and losses cluster in runs.
- **Families and lines.** Window and weekday cells with at least 30 events form one bucket family of
  size `K_b`; a bucket cell is a timing candidate when its mean > 0 and its `clustered_t >=
  inv_cdf(1 - 0.05 / K_b)`, and the report prints how many reach `t >= 2.0` beside `K_b x 0.02275`.
  Slot tests form a family of size `K_s` (tested cells with a p); a cell's slots are read only when
  `p < 0.05 / K_s`. Runs z is descriptive; the report prints how many tested cells have `z <= -2.0`
  beside `tested x 0.02275`. Every timing candidate is a candidate for the next discovery round,
  never an edge.
- **Detail blocks** for every stage-1 candidate, every pass, and every timing candidate: the window
  and weekday rows with n, mean and t; the slot table when its test clears; the mean excess per ISO
  week of the session date.

**D12. Records and gates.** The report goes to `tasks/bar-patterns-results-2026-10-20.md`; the caller
writes its reading on top, updates the DE-83 row (status and the results path), and adds a
`docs/market-dynamics-ledger.md` entry with the evidence labels. No `Dnnn`: nothing changes system
behaviour. Review need check: not needed, because this is read-only investigation code whose guards
are pinned by red-then-green tests and mutations, it reaches no running system, and it is cheap to
undo. Any prompt change from a pass comes back to the operator.

**D13. What the report prints, in order.** (1) Source, windows, split dates, sessions per product and
half, candles per timeframe, events found, events dropped for no unit and for no forward window, and
for each product, timeframe and window the share of candles with `R >= 1.0U` and `R >= 1.5U` (the
floor's measured effect). (2) The family summary of D10 and D11. (3) The verdict table, one row per
cell, all 240: product, timeframe, pattern, side, n, sessions, raw mean, excess mean, pooled
clustered t, discovery mean, holdout mean, fixed bar, stage 1, holdout t, PASS, hit rate (raw > 0),
mean at 1 and 4 candles, MFE, MAE; thin cells show n and `thin`. (4) The timing table, one row per
tested cell: the seven window means with n, slot p, runs z. (5) The weekday table. (6) The detail
blocks. The script prints the report or writes it with `--out`, and takes `--permutations` (default
10,000).

## Steps

The implementer works in its own worktree off `main`. Every test is small: no socket, database,
subprocess, sleep or wall clock. Tests load the script the way `tests/scripts/test_bias_backtest.py`
does (`importlib.util.spec_from_file_location`), after putting the `scripts` directory on `sys.path`
so the script's `import bias_backtest` resolves. Candle fixtures are `model.Candle` values with
`volume=0, delta=0, bar_count=30`, 30m long, consecutive unless a test says otherwise, and `U = 10`.

**Step 0 (baseline).** `PYTHONPATH=src python -m pytest tests/scripts/test_bias_backtest.py -q` ->
verify: `83 passed`.

**Step 1 (red): skeleton and the detection and pipeline tests.**
Create `scripts/bar_patterns.py` with the module docstring (read-only, what it reads, the plan path),
the constants of D3, D5, D6, D7, D9, D10 and D11, these dataclasses, and every public function with its
final signature returning a neutral value (`[]`, `{}`, `0.0`, `""`, or a dataclass of neutral fields):

- `Session(day: date, contract: str, candles: dict[str, list[Candle]])`
- `Placed(candle: Candle, day: date, contract: str)`
- `Event(product, timeframe, pattern, side, when: int, session: date, half: str, raw: dict[int, float | None], mfe: float, mae: float, excess: float)`
- `Measured(events: list[Event], baseline: dict[str, float], no_unit: int, no_forward: int, floor_share: dict[str, tuple[int, int, int]])`
  (`floor_share` maps each D11 window to candles with a unit, those with `R >= 1.0U`, those with
  `R >= 1.5U`)
- `Cell(product, timeframe, pattern, side, events: list[Event])`
- `CellVerdict(tested: bool, fixed: Verdict | None, discovery_t: float | None, holdout_t: float | None, candidate: bool, passed: bool)`
- `Family(verdicts: dict[tuple[str, str, str, str], CellVerdict], tested: int, candidates: int, line: float | None, expected_candidates: float, passes: list[tuple[str, str, str, str]])`
- `BucketFamily(rows: list[tuple[tuple[str, str, str, str], str, int, float, float | None]], k: int, line: float | None, over_two: int, expected_over_two: float, candidates: list)`
- `detect(candles: Sequence[Candle], i: int, unit: float) -> list[tuple[str, str]]`
- `window_of(epoch: float, mh: MarketHoursSpec) -> str`
- `build_sessions(product: str, bars_by_contract: dict[str, list[Bar]], mh) -> list[Session]`
- `session_units(sessions: list[Session], timeframe: str) -> dict[date, float]`
- `forward_candles(series: list[Placed], i: int, h: int) -> list[Candle] | None` (the stub returns `[]`)
- `signed_excess(fwd_long: float, baseline: float, side: str) -> float`
- `measure(product: str, sessions: list[Session], timeframe: str) -> Measured`
- `judge(cells: list[Cell]) -> Family`
- `stage_two_line(k: int) -> float | None`
- `bucket_family(cells: list[Cell], verdicts: dict) -> BucketFamily`
- `runs_z(signs: list[int]) -> float | None` (the stub returns `0.0`)
- `render(...)`, `load()`, `main()` (stubs).

Create `tests/scripts/test_bar_patterns.py` with these tests. Each detection test asserts its positive
arm and its near miss in the same test, so a stub that finds nothing fails it.

| test | arrange (O, H, L, C) | asserts |
|---|---|---|
| `test_outside_bar_needs_close_in_top_third` | b1 (100, 105, 95, 100), b2 (100, 108, 93, 107.5); miss: b2 close 100 | `("OB","LONG")` in `detect(..., 1, 10)`; absent for the miss |
| `test_size_floor_drops_small_outside_bar` | the OB fixture | present at `unit=10`, absent at `unit=20` |
| `test_inside_bar_side_follows_close_position` | b1 (100, 120, 100, 119); b2 (119, 119.5, 112, 118), (119, 119.5, 100.5, 101), (119, 119.5, 109, 110) | `IB LONG`; `IB SHORT`; no `IB` of either side |
| `test_small_candle_counts_when_not_inside` | b1 as above, b2 (119, 121, 114, 118) | `("SC","LONG")` present, no `IB` |
| `test_engulfing_needs_close_past_first_open` | b1 (110, 111, 101, 102), b2 (102, 113, 101.5, 112); miss: b2 close 109 | present; absent |
| `test_two_bar_reversal_needs_matching_low` | b1 (110, 111, 100, 101), b2 (101, 112, 100.5, 111); miss: b2 low 98.5 | present; absent |
| `test_key_reversal_needs_new_low` | b1 (106, 108, 100, 101), b2 (101, 110, 98, 109); miss: b2 low 100 (range 10, CLV 0.9, only the new low fails) | present; absent |
| `test_follow_through_needs_close_past_high` | b1 (100, 116, 99, 115), b2 (115, 119, 114, 118); miss: b2 close 115.5 | present; absent |
| `test_pin_bar_needs_close_inside_prior_range` | b1 (110, 112, 104, 106), b2 (106, 108, 96, 107); miss: b2 (106, 107, 96, 103.5) | present; absent |
| `test_three_bar_reversal_needs_close_past_body_midpoint` | b1 (120, 121, 104, 105), b2 (105, 106, 102, 104), b3 (104, 116, 103.5, 115); miss: b3 close 112 | present at `i=2`; absent |
| `test_nr7_needs_wide_break_bar` | b1..b6 (100, 105, 95, 100), b7 (100, 101.5, 98.5, 100), b8 (100, 110, 99.5, 109); miss: b8 (100, 108.5, 99.5, 108) | `("NR7","LONG")` at `i=7`; absent |
| `test_mirror_gives_short` | parametrized over the ten LONG fixtures above (`ids` = pattern codes); each candle reflected as `(200-O, 200-L, 200-H, 200-C)` | `(code, "SHORT")` in the result |
| `test_pattern_never_spans_a_gap` | the OB fixture, then b2 moved 1,800 s later | OB present when consecutive, absent with the gap |
| `test_window_of_collapses_to_general_bucket` | parametrized over GC, ES, NQ; every minute of 2026-10-14 UTC | `COLLAPSE.get(window_of(t, mh)) == bias_backtest.general_bucket(t)`, with the test's own `COLLAPSE` mapping asia, london, us data and late to overnight |
| `test_window_edges_follow_cash_session` | GC's `mh`; ET wall times on 2026-10-14 and 2026-11-18 | 09:29 us data, 09:30 cash open, 10:30 midday, 15:00 close, 16:00 late, 17:00 late, 18:00 asia, 03:00 london, 08:00 us data |
| `test_build_sessions_uses_window_contract_only` | one full session 2026-08-03 of 1m GCZ6 bars at 4,100 to 4,101 plus GCQ6 bars at 4,000 inside the same window | one `Session` with `contract == "GCZ6"`; every 30m candle's low >= 4,100 |
| `test_four_hour_candles_anchor_at_session_open` | one full session of 1m bars for trading date 2026-10-14 | 4h candle starts in ET are 18:00, 22:00, 02:00, 06:00, 10:00, 14:00 and the last ends 17:00 ET |
| `test_unit_is_mean_range_of_prior_five_sessions` | six `Session`s on consecutive weekdays, each with 30m candles of one range (10, 20, 30, 40, 50, 60) | `session_units(...)[day6] == 30.0`; `day5` not in the result |
| `test_forward_crosses_daily_break` | `Placed` A ending 17:00 ET, B starting 3,600 s later, C after B, same contract | `forward_candles(series, 0, 2) == [B, C]` |
| `test_forward_stops_at_weekend_gap` | B starts 49 h after A ends | `forward_candles(series, 0, 2) is None` |
| `test_forward_stops_at_contract_change` | B contiguous, other contract | `is None` |
| `test_signed_excess_subtracts_baseline` | none | `signed_excess(0.5, 0.2, "LONG") == approx(0.3)`; `"SHORT"` gives `approx(-0.3)` |
| `test_measure_baseline_is_per_half` | GC sessions 2026-06-22 to 2026-07-01 (eight weekdays) and 2026-07-02 to 2026-07-07 (four weekdays), each with four consecutive 30m candles of range 10 from 18:00 ET; closes rise 1 point a candle in the first group and fall 1 a candle in the second | `measure("GC", ...).baseline.get("discovery") == approx(0.2)` and `.get("holdout") == approx(-0.2)` |

The mirror cases call `detect` at the same index as their LONG fixture (1, except 3BR at 2 and NR7
at 7). That is 21 single tests plus 10 and 3 parametrized cases: **34 collected**.
-> verify: `PYTHONPATH=src python -m pytest tests/scripts/test_bar_patterns.py -q` ends with
`34 failed`, no `error` in the summary, and each failure is an `AssertionError` (none an
`ImportError`, `KeyError` or `TypeError`). Then the bias baseline still passes 83. Commit the two
files alone.

**Step 2 (green): detection, sessions, units, forward windows, measure.**
In `scripts/bar_patterns.py` implement `detect` (D6, with the consecutive-bar check inside it and a
`[]` when `i` is too early for a pattern), `window_of` (D11, cash bounds read from
`mh.cash_session`), `build_sessions` (D3, D4: iterate each contract window's dates, skip a date with no
bars of its contract), `session_units` (D5), `forward_candles` (D7: `None` when any of the `h`
candles is missing, breaks the 0-or-3,600 s rule, or changes contract), `signed_excess` (D8), and
`measure` (D7, D8: flatten the sessions into a `Placed` series in time order; per half, compute the
baseline; for every candle index of every session with a unit, call `detect` and turn each hit into an
`Event`; count `no_unit` and `no_forward`). The floor-effect shares of D13 come from the same pass.
-> verify: `PYTHONPATH=src python -m pytest tests/scripts/test_bar_patterns.py -q` -> `34 passed`;
the bias file still `83 passed`; `python -m ruff check --no-cache scripts/bar_patterns.py
tests/scripts/test_bar_patterns.py` -> `All checks passed!`. Commit.

**Step 3 (red): the verdict and family tests.** Append to the test file:

| test | arrange | asserts |
|---|---|---|
| `test_cell_under_min_rows_is_untested` | cell A: 29 events; cell B: 30 events over 10 discovery and 10 holdout sessions | `tested` False for A, True for B |
| `test_candidate_needs_positive_discovery_t` | two cells of 40 events, 2 per session, 10 sessions a half; discovery values `[1.0, 0.8] * 5` per session in one, `[-1.0, -0.8] * 5` in the other | `candidate` True for the first, False for the second |
| `test_stage_two_line_values` | none | `stage_two_line(1) == approx(1.645, abs=1e-3)`, `stage_two_line(10) == approx(2.576, abs=1e-3)`, `stage_two_line(0) is None` |
| `test_stage_two_line_scales_with_candidate_count` | a cell with discovery `[1.0, 0.8] * 5` and holdout `[1.0, -0.2] * 5` per session, two events per session (its holdout `clustered_t` is 2.0: assert that first, in the arrange); family one: that cell alone; family two: that cell and two copies under other pattern codes | `passed` True in family one; False for all three in family two |
| `test_expected_candidates_counts_tested_cells_only` | three tested cells and two thin cells | `family.tested == 3`; `family.expected_candidates == approx(3 * 0.02275, rel=1e-3)` |
| `test_bucket_family_counts_populated_buckets` | one tested cell, all 40 events at 12:00 ET on Wednesdays | `bucket_family(...).k == 2` (one window, one weekday) |
| `test_runs_z_sign` | none | `runs_z([1,1,1,1,-1,-1,-1,-1]) < 0`; `runs_z([1,-1]*4) > 0`; `runs_z([1,1,1]) is None` |

Every cell in these tests is a GC cell, so the split is 2026-07-01: discovery sessions are weekdays on
or before it and holdout sessions weekdays after it. "Per session" means the k-th session gets the
k-th value of the list. In `test_candidate_needs_positive_discovery_t` both cells use the first cell's
holdout values; in `test_bucket_family_counts_populated_buckets` the 20 Wednesdays are 10 on each
side of the split, two events each.

Seven tests: **41 collected**.
-> verify: the file reports `7 failed, 34 passed`, each failure an `AssertionError`. Commit the test
file alone.

**Step 4 (green): verdicts, families, slots, render, load, main.**
Implement `stage_two_line`, `judge` (D10; it splits every cell's rows with
`bias_backtest.half_of(e.session, DISCOVERY_LAST[e.product])`, the same rule `edge_verdict` applies,
and never reads `Event.half`, which exists for the report), `bucket_family` (D11), `runs_z` (D11), a
slot pass that
calls `bias_backtest.slot_test` per tested cell with `min_rows=SLOT_MIN_ROWS` and `n_perm` from the
command line, `load` (D2, through `bias_backtest.query`), `render` (D13, built with `_md`, `_f`,
`_pct`), and `main` (`--out`, `--permutations`; it writes UTF-8 with `newline="\n"` like
`bias_backtest.main`).
-> verify: `PYTHONPATH=src python -m pytest tests/scripts/test_bar_patterns.py -q` -> `41 passed`;
the bias file `83 passed`; ruff on both files clean. Commit.
Then, on the committed code, run each mutation, run the named test, see it fail, and restore with
`git checkout -- scripts/bar_patterns.py`:

| mutation | test that must fail |
|---|---|
| `judge` uses the fixed 2.0 instead of `stage_two_line(K)` | `test_stage_two_line_scales_with_candidate_count` |
| `signed_excess` ignores `baseline` | `test_signed_excess_subtracts_baseline` |
| `detect` drops the `R2 >= FLOOR * U` test from OB | `test_size_floor_drops_small_outside_bar` |

-> verify: three failures seen, then `git status --short scripts/bar_patterns.py` prints nothing.
Report the three outputs.

**Step 5 (caller): run and record.** From the main tree after the merge (the worktree has no
`.env.prod`, and none is copied), with `$env:PYTHONPATH="src"`:

1. Smoke: `python scripts/bar_patterns.py --permutations 200 --out <scratchpad>/bar-patterns-smoke.md`
   -> verify: the file exists and its verdict table has 240 rows.
2. Full, in the background: `python scripts/bar_patterns.py --out
   tasks/bar-patterns-results-2026-10-20.md` -> verify: the file exists, and the family summary names
   `K` and the stage-two line.
3. Records of D12, then this plan's STATUS.

The caller also runs the gates: `PYTHONPATH=src python -m pytest tests -q`, `python -m ruff check
--no-cache src scripts tests`, and `python scripts/vale_changed.py` for the plan and results prose.

## Risks and escalation

- **High-risk surfaces: none.** No live trading or emission path, no schema, no concurrency, no
  data write. The one live dependency is a read through `docker compose exec` on the production
  database, the same route `bias_backtest.py` uses.
- **The run takes minutes, not seconds.** The slot tests dominate (Premises: up to about 35 minutes,
  not measured end to end). Run it in the background and log it in STATUS as a running job.
- **Live-written minutes may be short of trades** in feed outages, so a candle's high or low can be off
  by a tick or more. The 50% coverage gate drops the worst candles; the rest is accepted because the
  alternative, history only, drops about 20 complete sessions per product (Premises). If the results
  hinge on ES's 07-19 to 08-19 live block, the caller notes it in the reading; it is not re-sliced.
- **Thin 4h cells.** About 85 sessions x 6 candles leaves many 4h cells under 30 events; they are
  listed as thin, and that is the answer for them on this history.
- **STOP** and come back if Step 1's red run shows an error rather than an assertion failure that a
  rename can't fix, if any step needs a change to `bias_backtest.py` or to anything under `src/`, or
  if the smoke run finds a product with fewer sessions than the Premises table measured.

## Working notes

Established this run (2026-10-20), each with its source:

- `bias_backtest.py` reusable pieces: `query`/`PSQL` (:35-50, :1369-1381), `session_date` NY+6h (:335-337),
  `half_of(session, discovery_last)` (:340), `general_bucket` NY clock, cash open 09:30-10:30, midday to
  15:00, close to 16:00, else overnight (:344-353), `slot_label` NY 30m (:356-358), `clustered_t` (:922-939),
  `edge_verdict(values, sessions, discovery_last)` = DE-83's fixed bar (:942-962), `slot_test(obs, n_perm,
  seed, min_rows)` permuting within session (:965-1010), `Obs(when, value)` (:263), `_md`/`_f`/`_pct`
  (:1077-1088), `PERMUTATION_SEED` (:110). `load()` is NOT reusable: it loads runs and events and refuses
  more than one contract per product (:1442-1444).
- Live candles model `src/booksmart/indicators/candles/model.py`: `build_candles(bars, tf, start, end)`
  anchors on the session start with `STEP_SECONDS` 900/1800/3600/14400 (:13, :89-107), so 4h bars from an
  18:00 ET start are 18-22, 22-02, 02-06, 06-10, 10-14, 14-17 ET = the reference page's 17:00 CT anchor;
  `aggregate` drops a candle under 50% minute coverage (:22, :69-71); `CLOSE_HIGH_SHARE` 0.67,
  `CLOSE_LOW_SHARE` 0.33 (:19-20). `size_ratio` uses the last 10 candles (:197-205), which shrinks in Asia.
- Session window: `_trading_date_window_utc(d, mh)` = 18:00 ET d-1 to 17:00 ET d, end exclusive
  (`indicators/liquidity/historical_levels.py:544-566`). `MarketHoursSpec.tz` is America/New_York and
  `cash_session` 09:30-16:00 on all three (`products/gc.py:56,63`, `es.py:73,80`, `nq.py:71,78`); ES/NQ
  carry an extra 16:15-16:30 break (`es.py:77`, `nq.py:75`). Registry ids are "GC", "ES", "NQ".
- `feeds/bars/series.Bar` needs epoch, OHLC, volume, bid_volume, ask_volume, num_trades, source (:41-50).
- Tape (queries below in Premises): contracts per product and source; front-month windows by weekly
  volume; all-source vs history-only complete sessions; split medians; drift; no impossible OHLC rows.
- `research.front_month` is stale (ESU6/NQU6 valid to 2026-12-31, no Z6 rows) and `research.fm_bars`
  reads `minute_bars_pre0037` with `source = 'history'`: ruled out as the loader.
- `slot_test` costs 0.87 s per 1,000 permutations at 2,800 rows over 140 sessions.
- Earlier candle studies (`scripts/candle_replay.py:273` `score(signals, events, days)`) score candle
  states against signal outcomes; nothing there counts bar patterns or forward returns, so only the
  candles model is reused from them.
- DE-83 (`docs/work-inventory.md:903`) fixed the decision rule in advance: the bias test's bar, patterns
  and horizons named first, every pattern in the chance expectation, the 2026-09-24 timing split, and a
  pass is a candidate for its own holdout. It also lists the minimum readouts: signed move in ATR at fixed
  horizons, MFE, MAE, hit rate, per product and timeframe.
- Ruled out, with the reason recorded in Decisions: `research.fm_bars` and a history-only filter (D2),
  local ATR(14), `size_ratio` and the 5m geometry ATR as the unit (D5), the raw move as the judged
  value (D8), one split date for all products (D9), the fixed bar alone, a pooled Bonferroni line
  (z 3.529 at 240) and FDR (D10), NR4 and "last engulfing" (D6).
- HEAD moved to `2c558834` during this run (one docs commit to `tasks/bias-backtest-2026-10-19.md`); no
  code path this plan reads changed.
