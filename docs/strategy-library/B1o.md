# B1o. B1 at the overnight extreme, in the cash open only

**Status:** idea. **Track:** as B1; the index's variant table names none. **Prior:** none of its own;
B1's is High.
**Products:** GC, ES, and NQ. **Data, from:** as B1: bars, GC 04-01; ES and NQ 06-01.
**Timeframes:** the cash open bucket, 09:30 to 10:29 New York.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

At the cash open, price trades beyond the overnight high or low, finds no continuation, and closes
back inside. The trade is B1's fade. It is restricted to the overnight references, and only in the
first cash hour. The corpus trader uses the same shape: "a failure below the overnight low (ONL) is a solid fade
setup when gapping lower" (2026-07-23, BOOK-1). It is the overnight form of B5's opening-range
rejection at the same hour (catalog 3.3).

## Why it should work

- B1's mechanism, at the overnight extremes: the side that broke the level is trapped, and its exit
  fuels the move back (*convention*, BOOK-1; R-A 1, grade B).
- Dalton's open-rejection-reverse puts the same failure just after the open, at a prior-day or
  overnight extreme; none of it is quantified (*convention*, R-A 6, grade B).

## Definition

B1's event and trade in full (census section 6; catalog 2.6), narrowed twice:

- **References:** the overnight high and low only, 18:00 to 09:30 ET, which the census makes usable
  only from 09:30 (census 6.2).
- **Hours:** the event's reclaim bar falls in the cash open bucket, 09:30 to 10:29 New York (catalog
  2.6 and 3.3). The census cuts the same bucket as the first 60 minutes of each product's cash
  session (census section 5).

### Parameters a screen must still fix

- **GC's open:** `MarketHoursSpec.cash_session` is 09:30 to 16:00 on all three products, while
  gold's own day session opens at 08:20 (catalog 2.6). No source says which open B1o uses on GC.
- **"When gapping lower":** the corpus example adds a gap condition; no source defines it as a
  parameter.
- Every parameter B1 leaves open (the delta condition, penetration, target, stop buffer).

## How it would be measured

- **Track:** as B1, inside the Tower replay. The index says the replay's cash-open timing cell reads
  it (index section 5), so it needs no arm of its own there.
- **Control:** as B1, the plain failed break without the delta condition.
- **Data:** the census's events: ES and NQ 83 sessions, GC 126 (census 8).
- **Test count:** read from a timing cell the replay reports anyway. If run as its own arm it counts
  (catalog X3).

**Two sources differ on whether it is a separate test.** The superseded catalog section 5 left B1o
out "because the cash open bucket already covers it". The index keeps it as an idea and assigns its
reading to that same cell.

## Evidence so far

From the census, *measured*, and none of it a scored trade (census results; ledger 8.71):

- ES first events per session: overnight high 0.386 (32 in 83), overnight low 0.398 (33 in 83).
- The cash open bucket, all references pooled, signed fade-side move at 60 minutes: ES +0.530 T3
  (n 58), NQ +0.489 (56), GC +0.481 (79); none of the three intervals excludes zero. The census
  reports no split of that bucket by reference.
- ES first-event excursion at 60 minutes: overnight low 2.76 T3 (n 31) and overnight high 2.50 (32),
  the two largest among ES references. These cover all hours from 09:30, not the open alone.
- *Not measured and it matters:* the cell B1o names, overnight references inside the cash open.

## Related entries

- **B1:** the parent event. **B5:** the opening-range rejection at the same hour; B1o is its
  overnight form (catalog 3.3; index 4.2).
- **B5i:** the initial-balance form of B5, one hour later.
- **BOOK-1** and **CON-5** name the overnight high and low among the author's references.
- **G5:** gold's own day-session open, which bears on GC's open here.

## What would move it

- The Tower replay's cash-open cell, split by reference, on the replay's score.

## Sources

- `docs/strategy-library.md:188`, `:192`, `:279`.
- `tasks/combination-ideas-2026-09-24.md:207-222` (2.6), `:406-408`, `:444-450`, `:958-959`.
- `tasks/combination-ideas-2026-09-24/research-orderflow.md:65-77` (R-A 1), `:135-147` (R-A 6).
- `tasks/book1-screen-2026-09-24.md:314-321`, `:353-363`, `:421-427`.
- `tasks/book1-census-results.md:305-316`, `:415-428`, `:493-503`, `:536-544`, `:577-585`.
- `docs/trader-corpus-specialist-flags-2026-09.md:446-498` (BOOK-1), `:865-881` (CON-5).
- `docs/market-dynamics-ledger.md`: 8.71 at `:8180`.
