# `CON-2`. Moving averages

**Status:** idea: its use in the corpus is falling. **Track:** flag. **Prior:** none given; rank 15
in Flags section 10.
**Products:** the author trades ES; GC and NQ need their own sessions measured (Flags bound 1).
**Data, from:** bars (daily closes built from `public.minute_bars`). **Timeframes:** daily.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

Daily moving averages, the 200-day above all, are marked on the chart as references, like any other
level. A breach of the 200-day is news in the plan. CON-2 is a level type, not a trade.

## Why it should work

- The practice is the author's (*convention*, Flags CON-2). The sources give no mechanism and no
  measurement for it.

## Definition

- **The level:** a daily moving average; "we've breached the daily MA200." (*observed*, 2026-03-22).
  The most common key line in the captures that place one reads `ma# #`, in 23 captures (*measured*,
  Flags legend check).
- **In the code:** no price moving average exists in `src/`. The only EMA is svi's pressure EMA
  (*measured*, Flags P10).

### Parameters a screen must still fix

- **Which averages:** the 200-day is named; the others, and simple or exponential, are open.
- **The close:** which daily close the average is built from, and across which contracts. The
  author's chart isn't back-adjusted (CAL-2), so the author's average spans rolls unadjusted; our
  store holds one contract at a time (Flags section 3).
- **"Retest" and the window:** as for CON-1.

## How it would be measured

- **Track, flag:** the three checks; an outcome sets the parameters, never a verdict (library
  section 1).
- **The register's screen, read as a census:** the first retest against a random level, as for CON-1
  (Flags CON-2).
- **Data check, on the 200-day:** it needs 200 daily closes. Bar-tier history is about six and a half
  months on GC and about four on ES and NQ (catalog 2.6), and the ES bars in `public.minute_bars`
  cover 189 dates since 2026-02-12 (*measured*, Flags P32). So no product has 200 sessions stored
  today (*mechanism*, from those counts), and expired contracts can't be fetched to extend it
  (*measured*, ledger 3.3). A shorter average fits in the store.
- **Test count:** none added to an edge family.

## Evidence so far

- **The corpus** (*measured*, Flags census): S-MA in 282 captures (273 posts) and 90 text posts, 343
  in the union. Placed by year, 2023 to 2026: 89, 76, 87 and 29, so use is falling; 281 of the 282
  place it at a price. Text posts by year, 2022 to 2026: 12, 40, 22, 13, and 3.
- **On our tape:** nothing (*not measured and it matters*).

## Related entries

- **CON-1:** the VWAP family, the other computed average-price reference, with the same screen.
- **CON-4:** milestone levels, scored the same way.
- **CAL-2:** the unadjusted chart the author's averages are drawn on.

## What would move it

- The 200-day becomes computable once the store holds 200 sessions on a product, with a rule for the
  rolls inside them.
- Then the first-retest census, which would set which averages carry and on which products.

## Sources

- `docs/trader-corpus-specialist-flags-2026-09.md:51-54` (bound 1), `:137-139` (section 3), `:224`
  (legend check), `:818-819` (CON-1), `:824-832` (CON-2), `:995` (rank), `:1039` (P10), `:1061`
  (P32), `:1188` (census row).
- `tasks/combination-ideas-2026-09-24.md:224-236` (2.6).
- `docs/market-dynamics-ledger.md`: 3.3 at `:2858`.
- `docs/strategy-library.md:42-55`, `:359`.
