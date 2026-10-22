# A candles-only 30m bias, tested on the front-month history and against the model's bias

Operator, 2026-10-22: *"ok do the test, and for the biases we have from the model compare them to
the output we get from this test in the same period"*. The test is option (b) of the reply of
2026-10-21: a fixed rule on OHLC candles, no model call, no L2, no delta, no prints.

## STATUS

- **STATUS:** done. No edge for the candle rule on 153 sessions; on the shared 22 sessions it never
  opposes the model and trades F1 at +12.4R against the model's +39.5R. Numbers in `results.md`;
  market fact in `docs/market-dynamics-ledger.md` 8.81.
- **LAST UPDATED:** 2026-10-22
- **DONE:** plan, script and results committed together (this commit).
- **NEXT:** none. A re-run is `python tasks/candle-bias-2026-10-22/candle_bias.py --out tasks/candle-bias-2026-10-22/results.md`
  from the repo root with `$env:PYTHONPATH="scripts;src;tasks/bias-backtest-optimise-2026-10-21"`.
- **DECIDED:**
  - The rule is the draft given to the operator on 2026-10-21, strict on 4h corrections (NONE),
    with the level check on. Confidence is not computed: the engine ignores it.
  - The run is stamped `generated_at = mark + 120 s`, the replay's "known at 08:32" model.
  - F1 to F3 are run exactly as for the model: Asia C1, London K1, US off; F2 adds add-ons, F3 is C2.
- **OPEN:** loading the 2018 to 2022 history from the Rithmic history plant, for a test over years;
  needs its own plan and a go (one history session at a time, so the bridge's history login stops).
  Caveats on the comparison: F1's framing was chosen on these same sessions, and the model's edge
  verdict uses a median split.

## CONTRACT

Not frozen.

1. A script that builds the candle-rule bias at every 30m close of the front-month history of GC
   and NQ and runs it through `scripts/bias_backtest.py`'s Part A (60m forward move) and F1 to F3.
2. The same measures for the model's bias and the candle rule over the sessions both cover
   (09-21 on), plus their agreement mark by mark.
3. Timing: by phase and weekday, the 30m-slot permutation test, and wins and losses by week.

Done when `results.md` holds all three and every number in the reply comes from it.

Anti-goals: no tuning of the rule after a number is seen; no product code; no new data loaded.

## Premises

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| P1 | Front-month minute bars exist for GC from session 2026-03-23 and NQ from 2026-06-15, not years back | measured | `select instrument, min(timestamp), max(timestamp) from public.minute_bars` and `research.front_month` | 2026-10-22 |
| P2 | Front-month windows by session date: GCM6 03-23 to 05-26, GCQ6 05-27 to 07-28, GCZ6 08-02 on; NQU6 06-15 to 09-14, NQZ6 09-18 on | measured | `research.front_month` (GC, NQU6 start); NQ daily volume by contract 08-25 to 09-25 (NQU6 falls from 311k to 92k on 09-15, NQZ6 recorded from 09-17) | 2026-10-22 |
| P3 | NQ 09-15 to 09-17 has no front-month bars | measured | same volume query | 2026-10-22 |
| P4 | The USD high-impact calendar starts in July 2026, so the news guard is absent before then | measured | `news_items` count by month: Jul 5, Aug 15, Sep 16, Oct 13 | 2026-10-22 |
| P5 | `classify_candle` reads only the candle's shape | mechanism | `src/booksmart/indicators/candles/model.py:144` | 2026-10-22 |
| P6 | Candles are anchored on the 18:00 New York session open | mechanism | `model.py:89` `build_candles`; `outlook/schedule.py:16` | 2026-10-22 |
| P7 | T3 is 9.0 points on GC and 56.25 on NQ; cash is 08:20 to 13:30 on GC and 09:30 to 16:00 on NQ | mechanism | `src/booksmart/outlook/facts.py:24` | 2026-10-22 |
| P8 | The engine uses only a run's side and times, not its confidence | mechanism | `scripts/bias_backtest.py:175` `Run`, `:421` `bias_periods` | 2026-10-22 |

## The rule, fixed before any result

At each closed 30m candle of a session (end time M), for one product:

1. **Direction**: the lean of the 30m candle ending at M (`lean_of(classify_candle(shape))`). No
   lean: NONE.
2. **4h context**: the last closed 4h candle ending at or before M, this session or the one before.
   Its lean opposite the 30m lean: NONE.
3. **15m veto**: the 15m candle ending at M is SELLERS_IN_CONTROL: no LONG; BUYERS_IN_CONTROL: no
   SHORT.
4. **Room**: price is the 30m close. Levels are the prior session's high and low, the prior cash
   session's high and low, and, once the cash session has opened, this session's overnight high and
   low. A level above price within one T3 blocks LONG; below price within one T3 blocks SHORT.
5. The run is answered with that side, `as_of = M`, `generated_at = M + 120 s`; it lives 60 minutes
   or until the next run, as the model's does.

A candle needs half its minutes (`MIN_COVERAGE`), as in the live model.

## Measures

- **Part A**: `forward_outcomes`, the 60m move after each directional run, in ATR, signed by the
  bias. Edge bar unchanged: mean above zero, session-clustered t at least 2.0, positive in both
  halves. For the history the halves split at the median session.
- **F1 to F3**: trades, R, $, max drawdown, the edge verdict on R per trade.
- **History**: each front-month window is simulated alone, with three days of warm-up bars, and only
  its own sessions are kept, so no position or candle spans a roll.
- **Comparison, 09-21 on**: both biases on the same bars (`extend_probe`'s), the model's runs spliced
  as there (replay to 10-19 21:30Z, live after). Agreement per mark: both directional and the same,
  opposite, one NONE, both NONE.
- **Timing**: `bias_backtest._timing` on F1's trades and on Part A (buckets, weekday, the 30m-slot
  permutation test at 5 rows minimum), and F1's R by ISO week.
