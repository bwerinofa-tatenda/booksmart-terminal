# B5i. B5 at the initial balance: the C period closes back inside

**Status:** idea. **Track:** as B5 (edge); the index's variant table names none. **Prior:** none of
its own; B5's is Medium.
**Products:** ES and NQ as R-A 2 measured them; GC needs its own initial balance (R-A 2).
**Data, from:** bars, as B5. **Timeframes:** the initial balance, then the C period.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

The initial balance is the first hour of the cash session, 09:30 to 10:30 New York. Price breaks its
high or low, and the next half hour, the C period (10:30 to 11:00), closes back inside the initial
balance. The participant who would have extended the range didn't appear. The trade fades the break,
toward the initial balance's midpoint and then its far extreme, entered between 10:30 and 11:30
(R-A 2; catalog 4.2).

## Why it should work

- It is the failed break of balance at intraday scale: the participant who would extend the range
  didn't appear, and a failed extension marks a responsive market (*convention*: Dalton, grade B;
  R-A 1 and 2).
- When the C period fails to close beyond a broken initial balance, 37.9% of days close inside it
  (*measured* by TradingStats, grade C: ES and NQ, 2015 to 2025, 5,519 days; R-A 2). That is
  descriptive and in-sample, with no costs, no control and no out-of-sample test, and "closes inside"
  is a frequency, not the move from entry (R-A 2).
- The corpus trader frames each session with the initial balance and its width: S-IB, 135 captures
  and 401 posts, rising by year (*measured* as counts, CON-5). "The initial balance was 60 handles
  wide, which typically sets the stage for rotational activity" (2024-11-21).

## Definition

From R-A 2, as the catalog's verdict carries it (catalog 4.2):

- **Reference:** the initial balance high or low, 09:30 to 10:30 ET. **Products:** ES and NQ.
- **Context:** a normal or neutral day (Firich 2012: 22.4% and 30.2% of ES days).
- **Trigger:** the C period, 10:30 to 11:00, closes back inside the initial balance.
- **Readings R-A names:** price back inside the initial balance, and cumulative delta 5m DIVERGENT
  or large_trades ABSORBED at the break extreme.
- **Side:** the fade. **Entry:** between 10:30 and 11:30 ET.
- **Target:** the initial balance's midpoint, then the far extreme.
- **Cancel:** a new extreme beyond the break.
- **Stop and time limit:** none named. Catalog 2.6's defaults are a stop beyond the structural
  invalidation, never tighter than two thirds of a T3, and four hours.

**How it narrows B5.** B5's range is the first 15 or 30 minutes and its break falls in the first hour,
in the cash open bucket (catalog 3.3). B5i uses the full first hour as the range and moves the
trigger and entry into the midday bucket, 10:30 onward.

### Parameters a screen must still fix

- **"Normal or neutral day":** yesterday's type doesn't predict today's (Firich 2012, grade A,
  low-tier venue; R-A refutations). No source says how the context is read at 11:00.
- **The readings:** R-A 2's delta and large-trade states are specialist findings; on bars they have
  to be rebuilt, and no source gives the rule.
- **A double break:** a break of both sides happens on 28.7% of ES days; R-A 2 calls it "the target,
  not the risk". How the trade handles it isn't fixed.
- **GC:** R-A 2 says GC needs its own initial balance from its cash open, and names none. Gold's own
  day session opens at 08:20 (catalog 2.6; G5).
- **Stop and time limit:** the defaults, or something tied to the C period.

## How it would be measured

- **Track, edge,** as B5: net expectancy after costs against a control, every variant counted
  (library section 1).
- **Control:** the same statistic at an equally distant empty price (catalog X5). The initial
  balance breaks on 97.8% of ES days and 96.2% of NQ days, so the break is a touch statistic and the
  failure is the event (R-A 2; catalog 4.2). R-A's refutations name its setup 2 among those the
  touch-frequency flaw hits.
- **Data:** bars. ES and NQ start 2026-06-01, about four months (catalog 2.6).
- **Test count:** one arm per product beside B5's (catalog X3).

## Evidence so far

- The TradingStats frequency above, with no control (grade C). Nothing on our data (*not measured
  and it matters*).
- The corpus trader rarely quantifies: of 3,022 acceptance sentences, 15 carry a number, and those
  include the initial balance definition, "the first 60 minutes of RTH" (*measured*, ledger 8.66).

## Related entries

- **B5:** the parent, on a 15 or 30-minute range. **B1:** the failed break at session references;
  the census's reference list doesn't include the initial balance.
- **C2:** the narrow initial balance breakout, the accepted outcome at the same edge; its verdict
  cites R-A 9's retest numbers.
- **CON-5:** the session references, the initial balance among them; its width would feed VP R6.
- **G5:** gold's own day-session open, which bears on GC's initial balance.

## What would move it

- A net R above the equally distant price control on ES and NQ, clearing the family's bar in
  discovery and then the holdout, with the day-type context either defined before the run or dropped.

## Sources

- `docs/strategy-library.md:192`, `:246`, `:280`.
- `tasks/combination-ideas-2026-09-24.md:207-236`, `:444-450`, `:775`, `:778`, `:840`, `:873`.
- `tasks/combination-ideas-2026-09-24/research-orderflow.md:65-77` (R-A 1), `:79-91` (R-A 2),
  `:455`, `:462`.
- `docs/trader-corpus-specialist-flags-2026-09.md:865-881` (CON-5).
- `docs/market-dynamics-ledger.md`: 8.66 at `:7951-7956`.
- `tasks/book1-screen-2026-09-24.md:22-27`, `:353-363`.
