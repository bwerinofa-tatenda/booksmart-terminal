# `CON-6`. Reload areas

**Status:** idea. **Track:** flag. **Prior:** none given; rank 16 in Flags section 10, where the
register gives its priority as low.
**Products:** the author trades ES; GC and NQ need their own sessions measured (Flags bound 1).
**Data, from:** bars, as BOOK-1's census (GC 2026-04-01; ES and NQ 2026-06-01).
**Timeframes:** intraday; none named.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

A pullback that comes without a failed breakout meets the side that reloads there: buyers reload
lower in an up move, sellers reload higher in a down move. It is the other arm of BOOK-1. Where
BOOK-1 fades a breakout that failed, CON-6 expects the move to resume after a pullback that didn't
come from a failure.

## Why it should work

- The practice is the author's (*convention*, Flags CON-6). The sources give no mechanism for it.

## Definition

- **The reading:** "An immediate pullback without a failed breakout is likely to encounter reloading
  buyers." (*observed*, 2023-12-24); "Sellers tend to reload at higher levels, so caution is
  necessary." (*observed*, capture 2023-08-03).
- **In the code:** nothing (*mechanism*, Flags CON-6).

### Parameters a screen must still fix

- **The reload area:** a price or a zone, and where it sits; the sources don't say.
- **"Pullback" and "immediate":** depth and time are undefined.
- **"Without a failed breakout":** the complement of BOOK-1's event, which the census defines as a
  probe beyond a reference that closes back inside within N bars.
- **The trade, if any:** the flag names a reading, not an entry.

## How it would be measured

- **Track, flag:** the three checks; an outcome sets the parameters, never a verdict (library
  section 1).
- **The register's screen:** inside BOOK-1, "as the arm without a failure" (Flags CON-6).
- **As run, the census has no such arm.** Its verdict covers the failed-auction events at the gate,
  the reclaim window, the penetration, GC's RTH reference, the references, firing hours, and slots
  (BOOK-1 census verdict). So the register's screen for CON-6 hasn't been run, and would need an arm
  the census plan didn't define.
- **Test count:** none added to an edge family.

## Evidence so far

- **The corpus** (*measured*, Flags census): S-RELOAD in 28 captures (27 posts) and 82 text posts, 98
  in the union. Captures by year, 2023 to 2026: 18, 8, 2, and 0.
- **The nearest screened setup** is A5, which the index doesn't map to CON-6: in a one-hour trend, a
  5 to 30-minute pullback on selling delta whose low held near a session reference, entered on the
  first 5-minute candle with buying delta (ledger 8.72). No cell of the first screen passed. A5 made
  +0.24 R over 51 trades on GC (t0 1.02 against a bar of 3.71), -0.09 R over 36 on ES and -0.36 R over
  49 on NQ (*measured*, ledger 8.72). A5 conditions on delta and a reference, which CON-6 doesn't
  name, so this is my reading of what is closest, not a screen of CON-6.

## Related entries

- **BOOK-1 and B1:** the failed-breakout arm that CON-6 is the complement of.
- **A5:** an absorbed counter-dip inside a one-hour trend, screened (above).
- **C3:** a broken level retested and held, a pullback after an accepted break.
- **C1:** the break accepted by time and volume.

## What would move it

- A definition of the reload area and the pullback, then the arm without a failure added to a later
  run of the census.

## Sources

- `docs/trader-corpus-specialist-flags-2026-09.md:51-54` (bound 1), `:446-489` (BOOK-1), `:883-894`
  (CON-6), `:996` (rank), `:1197` (census row).
- `tasks/book1-screen-2026-09-24.md:421-480` (section 8).
- `tasks/combination-ideas-2026-09-24.md:366-378` (A5), `:489-495` (C3).
- `docs/market-dynamics-ledger.md`: 8.72 at `:8224`, rows at `:8244-8245`, `:8264-8272`.
- `docs/strategy-library.md:42-55`, `:188`, `:200`, `:362`.
