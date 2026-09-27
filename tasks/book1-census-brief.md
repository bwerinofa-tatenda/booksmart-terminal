# Brief: the BOOK-1 failed-auction census

For `opus-implementer` (operator ruling 2026-09-25). The plan is `tasks/book1-screen-2026-09-24.md`;
its CONTRACT is frozen, and its section 6 is the specification this brief makes exact. Where this
brief and section 6 differ, this brief wins and says why. Don't edit the plan.

## 0. Setup

- **Worktree:** `C:\Users\Tatenda Bwerinofa\Projects\bs-book1-census`, branch `book1-census`, cut
  from the base named in the plan's STATUS NEXT. Work and commit only there.
- **Your files, and only these:** `scripts/failed_auction_census.py`,
  `tests/scripts/test_failed_auction_census.py`, and your report
  `tasks/book1-census-legs/impl-report.md`.
- **No database access.** You don't run the census and you don't query production. The caller
  runs it from the main tree after your work merges, because `.env.prod` lives there and must never
  be copied. Every column and value format you need is in section 2, measured on 2026-09-25.
- **Gates you run:** `$env:PYTHONPATH="src"; python -m pytest tests/scripts/test_failed_auction_census.py -q`
  and `python -m ruff check --no-cache scripts/failed_auction_census.py tests/scripts/test_failed_auction_census.py`.
  The pre-commit hook runs ruff on staged files, the comment budget, and the test-hygiene gate (no
  nonzero `sleep`, no `assert` on another object's `_private` attribute).
- **Commits, in order:** (1) the report file with its STATUS; (2) red: the test file plus the
  script with every public function stubbed to `raise NotImplementedError`, the red run pasted in
  the report; (3) green: the implementation; (4) the mutation table in the report. More commits are
  fine; that order isn't optional.

## 1. Shape of the script

Follow `scripts/score_week_capture.py`: `sys.path.insert(0, "src")`, then imports. Pure functions
first, one database reader, a renderer, and `main(argv: list[str] | None = None) -> int`. The test
loads the script by path, as `tests/scripts/test_score_week_capture.py` does.

Reuse, don't copy:

- `booksmart.research.signal_capture`: `prior_cash_session_extremes`, `CASH_OPEN`, `CASH_CLOSE`,
  `Extremes`.
- `booksmart.research.episode_outcomes`: `Bar`, `forward_window`, `favourable_excursion`,
  `t3_distance`. `Bar` holds only `at`, `high`, `low` and `close`, and `signal_capture` takes the
  same type. The census needs `open`, `bid_volume`, `ask_volume` and `instrument` as well, so it
  keeps its own frozen row type and hands the helpers `Bar(at, high, low, close)` copies.
- `booksmart.products.registry.get_product(pid)`: `.tick_size` and `.market_hours`
  (`MarketHoursSpec`: `.tz`, `.cash_session`, `.is_open(utc_dt)`).
- `booksmart.episodes.detectors.stop_run_reclaim.StopRunReclaimDetector`: the class constants
  `RECLAIM_WINDOW_BARS` (3), `RECLAIM_WINDOW_S` (600.0) and `CONFIRMATION_DEADLINE_S` (300.0).
  Import them; don't retype them.

Constants the script declares, each with a one-line pointer comment to the plan's premises:

```python
PRODUCTS = ("ES", "NQ", "GC")
START = {"ES": date(2026, 6, 1), "NQ": date(2026, 6, 1), "GC": date(2026, 4, 1)}  # P1-P3
SYSTEM_ERA = date(2026, 8, 25)                     # P16: episodes and panels exist from here
GATE_TICKS = {"ES": 1.6, "GC": 5.0, "NQ": 12.5}    # P39: STOP_RUN_RECLAIM min_penetration_ticks
BREAK_BAND_TICKS = {"ES": 18, "GC": 40, "NQ": 95}  # P36
ZONE_TICKS = {"ES": 16, "GC": 20, "NQ": 60}        # P39: median stored confirmation_band_ticks
EPISODE_MATCH_TICKS = 4
EPISODE_MATCH_S = 15 * 60
JOIN_S = 60 * 60
SCAN_BARS = 30                                     # how far bars_to_reclaim is followed
PIT_WINDOW = (time(8, 20), time(13, 30))           # GC only
COVERAGE_MIN = 0.95
FIRST_MIN_N = 10                                   # bucket rule and slot test
Z_99 = 2.5758                                      # 0.05 shared across five buckets
PERMUTATIONS = 10_000
SEED = 20260925
```

Penetration levels, run separately: `one_tick` (1), `gate` (`GATE_TICKS`), `double_gate`
(2 x `GATE_TICKS`), `break_band` (`BREAK_BAND_TICKS`). **Every decision and every table except the
penetration-count table reads the `gate` level only.**

## 2. What the tables hold (measured 2026-09-25)

- `public.minute_bars`: `timestamp` (the bar's START, UTC), `instrument` (bare, `ESZ6`, `GCZ6`),
  `exchange`, `open`, `high`, `low`, `close`, `volume`, `bid_volume`, `ask_volume`. Primary key
  (`timestamp`, `instrument`), so no duplicates. Instruments in range: `ESU6`, `ESZ6`, `NQU6`,
  `NQZ6`, `GCM6`, `GCQ6`, `GCZ6`; select with `instrument LIKE '<P>%'`. No null bid or ask volume
  since March, but treat a null as missing (the event's delta becomes `None`).
- `public.pattern_episodes`: `episode_type` (`STOP_RUN_RECLAIM`, `BREAK_ACCEPT`), `instrument`
  (bare), `side` (`LONG`/`SHORT`), `level_price`, `verdict` (`PROMOTED`, `EXPIRED`,
  `INVALIDATED`), `opened_at`, `transitions` (jsonb array of `[state, iso_stamp]` pairs; a reclaimed
  episode carries `RECLAIMED`, and the confirmation route is its own state, `CONFIRMED_MARKER` or
  `CONFIRMED_ABSORPTION`).
- `booksmart_data.signals`: `instrument` WITH exchange (`ESZ6:CME`, `GCZ6:COMEX`), `signal_type`
  (`LONG`/`SHORT`), `signal_code` (an episode emission starts `EP`), `generated_at`.
- `booksmart_data.staging_specialist_findings`: `specialist_key` (`liquidity`), `instrument` WITH
  exchange, `state` (`BREAKOUT`, `CONTINUATION`, `TWO_SIDED`, ...), `bias` (`LONG`, `SHORT`,
  `NEUTRAL`), `degraded` (bool), `generated_at`.
- `public.absorption_events`: `instrument` (bare), `timestamp`, `price_level`, `absorbing_side`
  (`BUY`/`SELL`), `outcome`.

**The reader.** One function, `query(sql) -> list[dict[str, str]]`, the same shape as
`scripts/score_week_signals.py` `query`, with a `PSQL` list of its own:

```python
PSQL = ["docker", "compose", "--env-file", ".env.prod", "-p", "booksmart", "exec", "-T",
        "-e", "PGOPTIONS=-c statement_timeout=120s",
        "timescaledb", "psql", "-U", "booksmart", "-d", "booksmart"]
```

`PGOPTIONS` is how every statement gets `statement_timeout` (plan premise P38): `SET` inside `-c`
would print a command tag into the CSV. Measured: `show statement_timeout` returns `2min` through
this route.
Every SQL is `COPY (SELECT ...) TO STDOUT WITH CSV HEADER`, `SELECT` only. Five reads: bars per
product (from `START[p] - 14 days`, to cover the first prior week), and episodes, signals, liquidity
findings and absorption events from `SYSTEM_ERA - 1 day`.

## 3. Time

- **Trading day** of a bar: the date of (bar start in `America/New_York` + 6 h). 17:59 ET belongs
  to the same calendar date, 18:00 ET to the next. Its window is [18:00 ET on date - 1, 17:00 ET on
  date).
- **Contract** for a trading day: the instrument with the most summed `volume` over that day's
  bars (P32's rule); break a tie by the instrument name, higher wins.
- **Expected minutes** of any window: the count of minutes in it for which
  `market_hours.is_open(minute)` is true, as `scripts/tape_coverage.py` `expected_open_minutes`
  counts them. **Coverage** is (bars of the day's contract in the window) / expected. A window
  with expected 0 has no reference.
- **Windows are [start, end)**: a bar whose start equals `start` is in, one whose start equals
  `end` is out.

## 4. References (pure `references(...)`)

For each trading day D with contract C, computed only from bars whose instrument is C. A reference
is `None` when its window's coverage is under `COVERAGE_MIN` or it holds no bar of C. That filter is
the plan's same-contract gate: another contract's bars never contribute, even with a higher high.

| name | window | live from | live until |
|---|---|---|---|
| `prior_rth_high` / `_low` | `prior_cash_session_extremes(C_bars, at=start of D)`; coverage over that ET date's 09:30 to 16:00 | start of D | 17:00 ET of D |
| `pit_high` / `_low` (GC only) | the same ET date as `prior_rth`, 08:20 to 13:30; write `prior_window_extremes(bars, at, open, close)` for it | start of D | 17:00 ET of D |
| `overnight_high` / `_low` | start of D to 09:30 ET of D | 09:30 ET of D | 17:00 ET of D |
| `prior_day_high` / `_low` | the whole window of the latest trading day before D that has bars of any contract | start of D | 17:00 ET of D |
| `prior_week_high` / `_low` | the whole windows of the trading days dated Monday to Friday of the ISO week before D's; coverage over all five together | start of D | 17:00 ET of D |

Before anything else, `main` checks that every product's `market_hours.cash_session` equals
`(CASH_OPEN, CASH_CLOSE)` and exits with code 2 and a message naming the product if not (P34).

## 5. Events (pure `probe_events(...)`)

```python
def probe_events(bars, ref, *, tick, penetration_ticks, window_bars, window_s, scan_bars) -> list[Probe]
```

`bars` is one contract's bars for one trading day, ascending. `ref` carries name, price, kind
(`high`/`low`), live_from, live_until. Fade side: `high` gives `SHORT`, `low` gives `LONG`.

- **Beyond by the penetration:** for a high, `(bar.high - price) / tick >= penetration_ticks - 1e-9`;
  for a low, `(price - bar.low) / tick >= penetration_ticks - 1e-9`.
- **Inside, strictly:** for a high, `close < price`; for a low, `close > price`. A close equal to the
  price is not inside.
- **State machine.** The state at the first live bar is INSIDE when the close of the last bar of C
  before `live_from` is strictly inside, or, with no such bar, when the first live bar's `open` is
  strictly inside; otherwise OUTSIDE. Walk the live bars (`live_from <= bar.at < live_until`):
  - INSIDE and the bar is beyond by the penetration: a **probe** starts; that bar is bar 1.
  - Follow the probe through the day's later bars (still before `live_until`) until a bar closes
    strictly inside. `bars_to_reclaim` is that bar's number (1 when the probe bar itself closes
    inside), or `None` past `scan_bars`.
  - The probe **failed** (a failed auction, an event) when `bars_to_reclaim <= window_bars` and
    `(reclaim_bar.at + 60 s) - probe_bar.at <= window_s`. The second clause is the detector's
    wall-clock bound, which a gap in the tape can breach.
  - After the reclaim bar, the state is INSIDE again from the next bar. A probe that never closes
    back inside leaves the state OUTSIDE, and OUTSIDE turns INSIDE only on a bar that closes
    strictly inside. No new probe starts while OUTSIDE.
  - A bar that isn't live never starts a probe.
- **Recorded per probe:** `probe_at`, `reclaim_at` (the reclaim bar's start, or `None`),
  `bars_to_reclaim`, `failed`, `depth_ticks` (the largest penetration over the bars from the probe
  through the reclaim bar, or through bar `scan_bars` when none), and `delta`: the sum of
  `ask_volume - bid_volume` over the same bars, signed so positive means aggression in the probe's
  direction (a high's probe keeps the sign; a low's is negated), `None` if any bar lacks either
  volume.
- **Event time:** `event_at = reclaim_at + 60 s`, the moment the failure is known. Joins use
  `event_at`. The bucket and the slot use `reclaim_at`, so an event can't fall outside its day.
- **First of session:** the first failed probe per (trading day, reference name).

## 6. Timing (pure)

- `bucket(at_utc, market_hours) -> str`, cut from `market_hours.cash_session`, never typed in,
  in `market_hours.tz`, each [start, end): `overnight` 18:00 to cash open; `cash_open` the first 60
  minutes of the cash session; `midday` to 60 minutes before the cash close; `cash_close` the last
  60 minutes; `after_close` the cash close to 17:00.
- `slot(at_utc, tz) -> int`: minutes from 18:00 on the exchange clock (the previous calendar day's
  18:00 when the local time is before 18:00), integer-divided by 30. Range 0 to 45. The exchange
  clock, never UTC: 09:30 ET is slot 31 on 2026-10-30 (EDT) and on 2026-11-02 (EST).

## 7. Outcomes (pure)

At the `gate` level only, for each failed probe, with the product's `Bar` series and stamps:

- `ref_close, window, complete = forward_window(series, stamps, reclaim_at, timedelta(minutes=h), hours=market_hours)`
  for h = 15 and 60. The reference is the reclaim bar's close.
- `exc{h}_t3 = favourable_excursion(side, ref_close, window) / t3_distance(product)`, `None` when
  not `complete`.
- `move60_t3`: `(window[-1].close - ref_close)` for LONG, `(ref_close - window[-1].close)` for
  SHORT, over `t3_distance(product)`; `None` when the 60-minute window isn't `complete`.

## 8. The system at each event (pure joins)

Gate level, failed probes with `event_at` on or after `SYSTEM_ERA`. C is the day's contract.

- `srr_match` / `ba_match`: a `STOP_RUN_RECLAIM` / `BREAK_ACCEPT` episode on C with
  `abs(level_price - ref.price) <= EPISODE_MATCH_TICKS * tick` and
  `abs(opened_at - probe_at) <= EPISODE_MATCH_S`. Record the nearest one's verdict.
- `liq_state`, `liq_bias`, `liq_against`: the first non-degraded `liquidity` finding on `C:%` with
  `event_at < generated_at <= event_at + JOIN_S`. `liq_against` is true when its bias is the side
  opposite the fade side.
- `signal_any`, `signal_fade`, `signal_ep`: signals on `C:%` with
  `event_at <= generated_at <= event_at + JOIN_S`; any, any on the fade side, any whose code starts
  `EP`.
- `absorption_defending`: an absorption on C with `absorbing_side` equal to `BUY` for a LONG fade
  and `SELL` for a SHORT fade, `abs(price_level - ref.price) <= ZONE_TICKS * tick`, and
  `probe_at <= timestamp <= reclaim_at + 60 s + CONFIRMATION_DEADLINE_S`. That is the detector's
  confirmation reach (`stop_run_reclaim.py` `_confirm` accepts from the break until the deadline).
- **Stored episodes for the B-or-A rule:** STOP_RUN_RECLAIM on or after `SYSTEM_ERA`, per product
  and pooled: reclaimed (a `RECLAIMED` transition), promoted among reclaimed, and promoted through
  `CONFIRMED_ABSORPTION` among reclaimed.

## 9. Statistics (pure)

- `clustered_mean(values_by_date) -> (n, mean, se)`: CR1 standard error of the mean clustered by
  trading day: `se = sqrt(G / (G - 1) * sum_g S_g**2) / n`, `S_g` the sum over cluster g of
  `x - mean`. `se` is `None` when G < 2.
- `firing_hours(first_events) -> per bucket (n, mean, se, lo, hi, verdict)`: over first-of-session
  events with a `move60_t3`. Interval `mean -/+ Z_99 * se`. Verdict `out` only when
  `n >= FIRST_MIN_N` and `hi < 0`; otherwise `in`, and `in (n<10)` when `n` is short. A bucket whose
  `se` is `None` stays `in`.
- `slot_test(first_events, rng) -> (tested_slots, statistic, p or None)`: slots with at least
  `FIRST_MIN_N` first-of-session events with a `move60_t3` are tested; the others are reported and
  left out of the test, events included. With fewer than two tested slots, `p` is `None`. The
  statistic is the population variance of the tested slots' means. Each permutation shuffles the
  outcomes among the events of the same trading day only, then recomputes the statistic.
  `p = (1 + count(perm >= observed)) / (1 + PERMUTATIONS)`, with `random.Random(SEED)`.
- The GC reference choice: first-of-session GC events at `prior_rth_*` against `pit_*`, the mean of
  `exc60_t3` and its clustered SE for each; the difference and `sqrt(se1**2 + se2**2)`. The pick is
  the larger mean when the difference exceeds that combined SE, else `pit`.

## 10. Output

`main` writes two files, paths from arguments with these defaults:
`--out-md tasks/book1-census-results.md`, `--out-csv tasks/book1-census-events.csv`,
`--author tasks/book1-author-events-2026.csv` (read if it exists), `--products ES,NQ,GC`,
`--until <date>` (the last trading day to include; default the latest whose 17:00 ET close is
before now).

**The CSV:** one row per probe at every penetration level, with product, trading_day, contract,
reference, ref_price, fade_side, penetration (label), penetration_ticks, probe_at, failed,
reclaim_at, bars_to_reclaim, depth_ticks, delta, bucket, slot, first_of_session, exc15_t3,
exc60_t3, move60_t3, and the section 8 fields (blank before the system era and off the gate level).

**The markdown**, in this order, each table per product unless stated:

1. Run: git commit (`git rev-parse HEAD`), start and end UTC stamps and wall time, the
   `statement_timeout`, the span per product, the constants above.
2. Days: trading days, contract changes with their dates, and every short day (RTH coverage under
   `COVERAGE_MIN`) by date (P6). The full per-day table (trading day, contract, RTH bars, overnight
   bars, short or not) goes last, as an appendix.
3. References: per reference, days live and days `None`, with the None days listed when fewer than
   ten, and the days around each contract change.
4. Penetration counts: per reference and level, probes, failed, first-of-session failed, and
   first-of-session failed per session.
5. Reclaim window: `bars_to_reclaim` among gate probes in bins 1, 2, 3, 4 to 5, 6 to 10, 11 to 30,
   none within 30; and how many failed on bars but not on the wall clock.
6. Check 2 on ES: first-of-session events per session across references (the bar is 0.5), and the
   share of system-era events with `srr_match` or `signal_fade` (the bar is under 0.5), each with
   its n and a PASS or FAIL beside the bar. GC and NQ beside it, marked information.
7. Which references ship: ES first-of-session events per session per reference, `ships` at 0.1 or
   more.
8. The system at each event: counts and shares of each section 8 field, and the liquidity finding's
   state and bias crossed against the fade side.
9. B or A: the census share with `absorption_defending` among system-era failed probes against the
   stored promoted share and the through-absorption share, per product and pooled, and the rule's
   answer for ES and for pooled.
10. Excursion: `exc15_t3` and `exc60_t3` per reference, n and mean, first-of-session and all.
11. GC's reference window: the section 9 comparison and the pick.
12. Firing hours: the bucket table and verdicts. Then day of the week (n, mean) and each ISO week
    (n, mean, share positive), information only.
13. Slots: every slot's n and mean, the tested set, the statistic and `p`. Only when `p < 0.05`,
    the single slots' readings, each marked `candidate, needs its own holdout`.
14. Author fidelity, when the author file exists: per row (date, product, reference, side, price),
    the census's failed probes that trading day at that reference and side at the gate level, and
    our reference price with the difference in ticks from the author's where given. Columns of that
    file: `date,product,reference,side,price,source,note`; `reference` uses this brief's names.

Every figure carries its n. No table says an edge passed or failed.

## 11. Tests (small: no socket, no subprocess, no sleep, no database, no wall clock)

Synthetic bars, built by a helper such as `_bars(start_et, closes_or_ohlc, instrument)`. Each test
name states the behaviour. At least these, one or more per guard:

1. A bar at 17:59 ET on date d is trading day d; a bar at 18:00 ET on date d is trading day d + 1.
2. The higher summed volume picks the contract.
3. A window includes a bar at its start and excludes one at its end.
4. An overnight probe at 09:29 ET is no event; the same shape at 09:30 is one.
5. The prior week ignores a higher high in the current week and one two weeks back.
6. Coverage just under 95% gives `None`; exactly 95% gives the reference.
7. Another contract's bars in the window never set the reference; a window with no bar of C is
   `None`.
8. A bar exactly at the penetration starts a probe; one tick short doesn't.
9. A close equal to the reference is not a reclaim.
10. A reclaim on bar 3 fails the probe; on bar 4 it doesn't, and `bars_to_reclaim` is 4.
11. A gap that puts bar 3's close past 600 s means no event.
12. No probe starts before `live_from`.
13. A high reference fades SHORT and a low one LONG.
14. A signal at exactly `event_at + 60 min` joins and one a second later doesn't; a liquidity
    finding at exactly `event_at` doesn't; an absorption on the wrong side, or one tick outside the
    zone, doesn't.
15. An episode at 4 ticks and 15 minutes matches; at 5 ticks, or 15 minutes and one second, it
    doesn't.
16. `main` exits 2 when a product's cash session differs (monkeypatch the registry lookup; don't
    touch the database: the check runs before any query).
17. Bucket edges: with the real 09:30 to 16:00 spec, 09:29 is `overnight`, 09:30 `cash_open`,
    10:30 `midday`, 15:00 `cash_close`, 16:00 `after_close`; with a made-up 10:00 to 15:00 spec the
    edges move with it.
18. The firing-hours rule keeps a bucket of 9 strongly negative events `in`; drops a bucket of 10
    strongly negative events on separate days; and keeps a bucket of 10 negative events whose
    values are identical within two days only, because clustering widens the interval.
19. `slot` gives 31 for 09:30 ET on 2026-10-30 and on 2026-11-02.
20. The permutation keeps each trading day's multiset of outcomes; a slot under 10 events is
    outside the tested set; with one tested slot `p` is `None`.
21. After a probe that never closes back inside, a second push further out starts no new probe until
    a close back inside.
22. `move60_t3` and `exc60_t3` read the reclaim bar's close as the reference.
23. On a Monday trading day, `prior_rth` is Friday's cash session.

## 12. Mutation pinning

For each guard below, apply the mutant, run the file-scoped tests, record the killing test's name,
revert, and confirm green. The report's table has one row per mutant: guard, the change made, the
killing test, and the reverted run's pass count. A survivor gets a test that kills it, then the row.

| guard | mutant |
|---|---|
| trading-day boundary | 18:00 moved to 17:00 (or the +6 h to +7 h) |
| contract by volume | pick by bar count, or by name only |
| window bounds | `<=` at the end, or `>` at the start |
| overnight not before 09:30 | `live_from` = start of D |
| prior week only | include the current week |
| 95% coverage | `>` 0.95 against `>=`, or the gate removed |
| same contract | bars of every contract used |
| penetration boundary | `>` against `>=` |
| strict close back inside | `<=` against `<` |
| N bars, not N + 1 | `<= window_bars + 1` |
| no event before the reference | the live check removed |
| fade side | sides swapped |
| 60-minute joins | `<` against `<=` at the far edge, or 61 minutes |
| cash-session check | the check removed |
| bucket bounds | a bucket edge typed as 09:30 instead of cut from the spec |
| firing-hours rule | the `n >= 10` clause removed, or an unclustered SE |
| slot on the exchange clock | slot computed from UTC |
| permutation within a date | shuffle across all events; slots under 10 kept |

## 13. Report

`tasks/book1-census-legs/impl-report.md`: STATUS at the top (from your first commit), the commits
with shas, the red run's output, the green run's output, ruff's output, the mutation table, and
every OPEN item with its `file:line`. Your final answer summarises it.
