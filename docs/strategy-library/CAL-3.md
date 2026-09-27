# `CAL-3`. Holiday sessions

**Status:** idea. **Track:** flag. **Prior:** none given; rank 16 in Flags section 10, where the
register gives its priority as low.
**Products:** the author trades ES; GC and NQ need their own sessions measured (Flags bound 1).
**Data, from:** bars; the holiday gap needs CON-3's gap level. **Timeframes:** the holiday session
and the next open.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

The author treats a holiday session as overnight trade, removes it from the chart, and marks the
gap it leaves as a level. Thin holiday liquidity is also a reason for caution. CAL-3 adds one level
type, the holiday gap; the rest of it the code already handles.

## Why it should work

- The practice is the author's (*convention*, Flags CAL-3). The sources give no mechanism for a
  holiday gap filling beyond the general gap practice in CON-3.
- Thin liquidity as a reason to stand aside is doctrine rule H5 (*convention*, doctrine H5), which
  DIR-3 carries.

## Definition

- **The session:** "Monday's holiday session has been removed from the chart, as it is treated as
  an overnight session." (*observed*, 2026-01-20).
- **The level:** "Holiday Gap 7495.00" (*observed*, capture 2026-05-29).
- **Thin trade:** B-THIN is in 24 posts. Its hand-read precision is recorded as "0/7 as
  liquidity; every sample a holiday" (*observed*, Flags census row).
- **In the code:** holidays are handled (`context_engine.py:474-487`, `mech_inputs.py:216`, and
  `CalendarFacts.holiday_semantics`). Only the holiday gap is missing, and it belongs to CON-3
  (*mechanism*, Flags CAL-3). No gap level exists in `src/` (*measured*, Flags P10).

### Parameters a screen must still fix

- **The gap's two prices:** which close before the holiday and which open after it. Because the
  author's chart drops the holiday session, my reading is that the gap runs from the last regular
  session to the next; no source states it. Nor does any source say where GC's is measured from,
  though catalog G3 fixes GC's ordinary gap to the 13:30 settlement.
- **"Fill" and the window:** as for CON-3's other gap types.

## How it would be measured

- **Track, flag:** the three checks; an outcome sets the parameters, never a verdict (library
  section 1).
- **The register's screen:** inside CON-3, whose fill rate by gap type against a random level at the
  same distance takes the holiday gap as one of its types (Flags CAL-3, CON-3).
- **Sample:** not counted by any source. The census window marks 2026-06-19 as a short day on all
  three products (*measured*, BOOK-1 census results); that it is a holiday is my reading
  of the date, not a source's.
- **Test count:** none added to an edge family.

## Evidence so far

- **The corpus** (*measured*, Flags census): C-HOL in 18 captures and 87 posts, 98 in the union;
  B-THIN in 24 posts.
- **On our tape:** no holiday gap has been measured (*not measured and it matters*). The one holiday
  measurement in the ledger is of the resting book, not of traded volume: on 2026-09-07, "the
  thinnest book of the year", the NQ book held 2,103 price levels against 2,506 in a cash session two
  days later, and almost none of the difference sat near price (*measured*, ledger 1.24).

## Related entries

- **CON-3** (G3): gaps; the holiday gap is one of its types.
- **CAL-2:** the roll gap, the other gap type the author carries on an unadjusted chart.
- **DIR-3:** thin liquidity as a reason to stand aside (H5).

## What would move it

- CON-3's gap level built; the holiday gap then needs only its two prices named.

## Sources

- `docs/trader-corpus-specialist-flags-2026-09.md:51-54` (bound 1), `:627-640` (CAL-3), `:834-846` (CON-3), `:996`
  (rank), `:1039` (P10), `:1133` and `:1146` (census rows).
- `docs/vp-doctrine-2026-09.md:329` (H5).
- `tasks/combination-ideas-2026-09-24.md:794` (G3).
- `tasks/book1-census-results.md:42`, `:50`, `:58`.
- `docs/market-dynamics-ledger.md`: 1.24 at `:1263`.
- `docs/strategy-library.md:42-55`, `:366`.
