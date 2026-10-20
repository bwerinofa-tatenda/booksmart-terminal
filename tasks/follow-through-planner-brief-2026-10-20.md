# Planner brief: does bar 2's answer to bar 1 carry information? (2026-10-20)

```
STATUS: planner dispatched
LAST UPDATED: 2026-10-20, brief written
DONE: brief written (this file)
NEXT: opus-planner writes tasks/follow-through-plan-2026-10-20.md from this brief, reading main at
      the commit that adds this file. Check: ls tasks/follow-through-plan-2026-10-20.md.
      Scope: the plan only. No product code, no script, no worktree.
DECIDED: the framing and the two scores below (my proposal, which the operator took with
         "yes write the plan"); 30m primary; reuse the bar-pattern engine's data, unit, split and
         verdict machinery
OPEN: none
```

## The request

The operator, 2026-10-20, after the bar-pattern null result
(`tasks/bar-patterns-results-2026-10-20.md`):

> *"perhaps patterns is the wrong framing, and the right framing is follow through from previous
> candle, which is more informational. for example engulfing could mean a weak buy side push
> followed by strong sell indicating a reversal, can we put that thinking into a logic?"*

Then, on the logic below: *"yes write the plan"*. The operator's standing goal is a better bias,
"especially for the 30m bars".

## The logic the plan measures

Two consecutive closed bars of the same timeframe. Bar 1 is the **push**, bar 2 the **answer**.

**The push, scored on bar 1:**
- direction `d1` (sign of close minus open; a doji has no push and is excluded);
- commitment: body share of range and close location (CLV);
- size: range in U (the bar-pattern unit, mean bar range of the previous 5 sessions at that
  timeframe);
- flow agreement: the candle's own delta (`bid_volume - ask_volume` summed, bid is the BUY
  aggressor per D578) against its direction. `booksmart.indicators.candles.model.flow_state`
  already names FLOW_WITH, FLOW_AGAINST and FLOW_FLAT (2% of volume).

**The answer, scored on bar 2 against bar 1:**
- follow-through `F = d1 * (C2 - C1) / range1`. Positive: the push carried on. Near zero on a
  small bar: it stalled. Below `-(body1 / range1)`: bar 2 closed past bar 1's open, the engulfing
  case;
- answer flow: bar 2's delta against bar 2's own direction.

**The four readings this produces** (from my reply to the operator; the plan may refine the cut
points but must fix them before any number is read):

| Push | Answer | Reading | Old pattern it contains |
|---|---|---|---|
| Strong, flow agrees | Carries on | Continuation | Follow-through |
| Strong | Stalls, small bar | Pause, possibly absorption | Inside bar |
| Weak, or flow disagrees | Strong the other way, flow agrees | Reversal | Engulfing (the operator's example) |
| Strong | Strong the other way | Failed push, trapped side | Key reversal, outside bar |

## What the plan must lock

1. **The primary test is a slope, not a grid.** The outcome is the forward move after bar 2, signed
   in bar 1's direction, less the drift baseline of its half, in U, at 2 bars (1 and 4 reported,
   not tested), as in `scripts/bar_patterns.py`. The primary statistic is the session-clustered
   slope of that outcome on F. One slope per product at 30m is the primary family; 15m and 1h are a
   secondary family with their own line; 4h is out (thin, measured in the bar-pattern run).
2. **The flow test is the second named question:** does the slope, or the reversal reading's mean,
   differ when bar 1's flow disagreed with its body and bar 2's flow agreed with its own? Name the
   contrast and its line before the run.
3. **The four readings are reported as descriptive cells** with the bar-pattern verdict machinery
   (stage 1 on discovery at t >= 2, stage 2 on the holdout at the family line), counted in the
   chance expectation. The plan fixes their cut points.
4. **Every bar counts** for the slope (no shape filter), apart from dojis and bars with no unit.
5. **Timing per the 2026-09-24 ruling** (`AGENTS.md`, "Edge measurements carry a timing
   component"): windows and weekdays, the 30-minute slot permutation, runs across sessions, with
   the bar-pattern run's guards and seed.
6. **Same data and split as the bar-pattern run** (its plan D3 and D9). Say in the plan that this
   is a new question on the same six months, not a re-slice of the bar-pattern cells, and what that
   costs: a pass is a candidate for new held-out sessions, never an edge.
7. **What a pass would feed:** the live candle specialist's 30m vote reads ONE candle's shape
   (`classify_candle`, `lean_of`). A pass here would be a candidate to replace that vote. Not part
   of this plan's deliverables.
8. **Anti-goals:** no prompt change, no change under `src/`, `config/` or `skills/`, no database
   write, no new detector of named shapes.

## Premises already measured (cite, do not re-derive)

| Claim | Label | Evidence | Date |
|---|---|---|---|
| Bid and ask volume are present on every ES and NQ minute bar since 2026-03-22, both sources | measured | psql below: share_with_flow 1.000, flow_over_volume 1.000 | 2026-10-20 |
| On GC, 95.2% of history bars and 99.0% of live bars carry flow; it covers 88.8% and 94.1% of volume | measured | same query | 2026-10-20 |
| The ten named patterns showed no edge: 2 of 142 passed discovery against 3.23 by chance, 0 held | measured | `tasks/bar-patterns-results-2026-10-20.md`, "Reading" | 2026-10-20 |
| A 30m candle's delta opposes its body about a third of the time | measured | `docs/market-dynamics-ledger.md` 8.75 | 2026-09-28 |
| `Candle` from `build_candles` already carries `delta` and `volume` | mechanism | `src/booksmart/indicators/candles/model.py` `class Candle`, `aggregate` | 2026-10-20 |

The query, from PowerShell:
`docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "select left(instrument,2) as root, source, count(*) as bars, round(avg(case when bid_volume+ask_volume>0 then 1 else 0 end)::numeric,3) as share_with_flow, round(avg(case when volume>0 then (bid_volume+ask_volume)::numeric/volume end),3) as flow_over_volume from public.minute_bars where timestamp >= '2026-03-22' and left(instrument,2) in ('GC','ES','NQ') group by 1,2 order by 1,2;"`

The plan decides how a GC candle with thin flow coverage is handled (a coverage floor, or flow
read as missing), and states it as a decision.

## Shape of the plan

The house shape (`.claude/agents/opus-planner.md`): STATUS, CONTRACT (not frozen by the planner),
Premises, Decisions, Steps with red tests and verification commands, Risks. A plan carries no
implementation code (operator ruling 2026-10-05); the implementer is `sonnet-implementer-high`. Reuse
`scripts/bar_patterns.py` and `scripts/bias_backtest.py` by import where they already do the job; a
new script `scripts/follow_through.py` with tests under `tests/scripts/`. Expected one to three
phases. If it needs four or more, stop with OPEN "needs the xhigh tier".
