# `CAL-2`. Roll, settlement, and the spliced chart

**Status:** idea. **Track:** flag. **Prior:** none given; rank 7, with CON-3, in Flags section 10.
**Products:** the author trades ES; GC and NQ need their own sessions measured (Flags bound 1).
**Data, from:** `settlement_price`, stored; the rolls in `research.front_month`.
**Timeframes:** the daily close; the sessions after a roll.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

The author's charts aren't back-adjusted, so a roll leaves a jump between the expiring contract and
the new one. After a roll, the author marks the expiring contract's settlement as a gap level,
because roll gaps tend to fill. Separately, the daily close is read against the settlement: a close
below it is what sellers must "secure". CAL-2 is a level and a reading, not a trade; it would enter
as a reference type for other strategies.

## Why it should work

- The practice is the author's (*convention*, Flags CAL-2). The sources give no mechanism for a roll
  gap filling.
- Settlement is a real transaction price the continuous market may not show, and two feeds of the
  same instrument disagree about whether the settlement hour exists (*measured*, ledger 3.2, with two
  qualifications: the source column records which writer ran, and a 2026-08-14 re-measure found the
  break hour empty).
- A related research idea reads overnight inventory against the prior settlement (R-A 7, Dalton,
  grade B, no statistics); its grade A context supports a direction on the overnight horizon and
  fails after costs, so it isn't evidence for this level (R-A 7).

## Definition

- **The spliced chart:** "i do not back adjust my charts", a standing sentence in two wordings, in
  19 and 7 posts (*convention*, Flags section 7).
- **The roll-gap level:** "I suggest marking 4461.75 (ESU23 Settlement) on your chart, as roll gaps
  often tend to get filled." (*observed*, 2023-09-13). The fill sentence is in 7 posts, below the
  15-post bar and kept for this flag (Flags section 7).
- **The close against settlement:** "sellers have yet to secure a daily close below Tuesday's
  settlement." (*observed*, 2025-08-18).
- **In the code:** `settlement_price` is stored by the historical feed, the backfill and the models,
  and never used as a level; `_aggregate_window` mixes contracts across a roll (*mechanism*, Flags
  P11). `minute_bars` holds one contract per product at a time, so a roll is a break in every series
  (Flags section 3; catalog 2.6).

**Which price is the level.** The register's screen tests "the old contract's settlement, in the
new contract's terms" (Flags CAL-2), and VP R3's store moves a level made on the old contract "by the
spread at the last common minute" (VP design, R3). The author's chart is unadjusted, and the roll gap
the author marks exists only there: the level is the old contract's settlement as printed, read on
the new contract's prices. The two differ by the spread at the roll. The sources don't reconcile
them, so a screen has to name one or run both.

### Parameters a screen must still fix

- **The price:** the unadjusted settlement, or the settlement moved by the spread (above).
- **N:** the sessions within which a fill counts; the register leaves it as N.
- **"Fill":** a trade at the level, or a close through it.
- **The control:** a random level at the same distance (Flags CAL-2); CON-3's screen uses the same.
- **GC:** which settlement. Catalog G3's verdict says GC measures its gap from the 13:30 settlement
  or drops out.
- **The close half:** which close is compared, the 16:00 cash close or the session's, is open.

## How it would be measured

- **Track, flag:** the three checks; an outcome sets the parameters, never a verdict (library
  section 1).
- **The register's screen, read as a census:** after each roll in `research.front_month`, whether
  price trades the old settlement within N sessions, against a random level at the same distance,
  run with CON-3's gap types (Flags CAL-2, CON-3).
- **Power:** four rolls a year on the index futures, so the power is low (Flags CAL-2; rank 7's
  reason). The census window holds one ES and NQ roll, on 2026-09-18, and two GC contract changes, on
  2026-05-27 and 2026-08-03 (*measured*, BOOK-1 census results).
- **History can't be extended backwards:** expired contracts are deleted from the plant, so depth is
  capped at the current contract's life (*measured*, ledger 3.3; Flags section 11).
- **Test count:** none added to an edge family.

## Evidence so far

- **The corpus** (*measured*, Flags census): C-ROLL in 27 captures and 99 posts, plus 46 standing,
  114 in the union. C-SETTLE in 57 captures and 92 posts, 125 in the union. C-SPLICE in 42 captures
  and 108 posts, plus 70 standing, 130 in the union.
- **On our tape:** no roll-gap fill has been measured (*not measured and it matters*).
- **What a roll does to references today:** on the roll day every BOOK-1 reference is None, because
  the new contract has no bars in the prior windows, and on the next day the prior day and prior week
  are still None (*measured*, census verdict). A live integration has to decide what that day shows.

## Related entries

- **CON-3** (G3): gaps, with CAL-2's roll gaps and CAL-3's holiday gaps as two of its types.
- **G3:** its verdict fixes GC's gap to the 13:30 settlement.
- **CAL-3:** the holiday gap, the other gap type the author carries.
- **CAND-2:** the close against a level, which the settlement reading is one case of.
- **VP R3:** the reference store and its roll rule.

## What would move it

- A census over the stored rolls with the price and N fixed, which would set the level's parameters.
- More rolls: each quarter adds one on ES and NQ; archived contracts would add more, but none are
  archived (ledger 3.3).

## Sources

- `docs/trader-corpus-specialist-flags-2026-09.md:51-54` (bound 1), `:137-147` (section 3), `:322-323` (standing
  rules), `:608-625` (CAL-2), `:834-846` (CON-3), `:987` (rank), `:1023-1024`, `:1040` (P11),
  `:1147-1149` (census rows).
- `docs/vp-upgrade-design-2026-09.md:309`.
- `tasks/combination-ideas-2026-09-24.md:232-233` (2.6), `:794` (G3).
- `tasks/combination-ideas-2026-09-24/research-orderflow.md:151-159` (R-A 7).
- `tasks/book1-screen-2026-09-24.md:427-433`.
- `tasks/book1-census-results.md:40`, `:48`, `:56`.
- `docs/market-dynamics-ledger.md`: 3.2 at `:2824`, 3.3 at `:2858`.
- `docs/strategy-library.md:42-55`, `:343-344`.
