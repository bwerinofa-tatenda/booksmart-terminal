# `CAND-4`. Islands

**Status:** idea. **Track:** flag. **Prior:** none given; rank 16 in Flags section 10, where the
register gives its priority as low.
**Products:** the author trades ES; GC and NQ need their own sessions measured (Flags bound 1).
**Data, from:** bars. **Timeframes:** none named; an island is bounded by gaps.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

An island top or bottom is a stretch of trade cut off by a gap on each side. The author reads it as
inventory trapped on the far side of the gaps: the traders who bought the island top can't get out
at their price once the second gap opens.

## Why it should work

- The practice is the author's (*convention*, Flags CAND-4). The sources give no mechanism beyond
  the trapped-inventory reading, and no measurement.

## Definition

- **The reading:** "ISLAND TOP TRAPPED INVENTORY" (*observed*, capture 2025-01-31).
- **In the code:** nothing (*mechanism*, Flags CAND-4). No gap level exists in `src/` either
  (*measured*, Flags P10), so the two gaps that bound an island aren't computed.

### Parameters a screen must still fix

- **The gaps:** which session boundary makes one, and the minimum size; CON-3's gap definition
  would supply both.
- **The island's length:** one session or several.

## How it would be measured

- **Track, flag:** the three checks; an outcome sets the parameters, never a verdict (library
  section 1).
- **The register's screen:** none; the concept is "too rare on this tape to screen alone" (Flags
  CAND-4).
- **Test count:** none added to an edge family.

## Evidence so far

- **The corpus** (*measured*, Flags census): K-ISLAND in 14 captures and 8 posts, 17 in the union.
  Captures by year, 2023 to 2026: 10, 0, 4, and 0.
- **On our tape:** nothing (*not measured and it matters*).

## Related entries

- **CON-3** (G3): gaps, which an island needs on both sides.
- **FLOW-4:** trapped traders, the reading an island is one case of.
- **DIR-2:** squeeze timing and the trapped side.

## What would move it

- CON-3's gap level built; an island is then two gaps and the trade between them, countable on the
  stored bars.

## Sources

- `docs/trader-corpus-specialist-flags-2026-09.md:51-54` (bound 1), `:559-567` (CAND-4), `:834-846`
  (CON-3), `:996` (rank), `:1039` (P10), `:1139` (census row).
- `docs/strategy-library.md:42-55`, `:341-343`, `:360`.
