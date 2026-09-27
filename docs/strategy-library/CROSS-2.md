# `CROSS-2`. Cash index translation

**Status:** idea. **Track:** flag. **Prior:** none given; rank 16 in Flags section 10, where the
register gives its priority as low.
**Products:** ES and NQ, whose cash indices are SPX and NDX (Flags CROSS-2).
**Data, from:** the CBOE `_SPX` and `_NDX` chains, already pulled. **Timeframes:** none.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

A level named on the cash index is translated into futures points before it goes on the chart:
"SPX 5532 ~ES 5538". CROSS-2 isn't a signal or a level type of its own. It is a unit conversion for
levels that come from the cash market.

## Why it should work

- The practice is the author's (*convention*, Flags CROSS-2). It asks nothing of the tape, so the
  sources set no test for it.

## Definition

- **The reading:** "10% correction level at 5550 (or SPX 5532 ~ES 5538)" (*observed*, 2025-03-10).
- **In the code:** the CBOE `_SPX` and `_NDX` chains are translated into futures points for the
  options dimension only (*mechanism*, Flags CROSS-2).

### Parameters a screen must still fix

- None for a screen, since the register needs none. An integration would have to name which
  cash-index levels, beyond the options chains, get translated.

## How it would be measured

- **Track, flag:** the three checks (library section 1).
- **The register's screen:** "none needed" (Flags CROSS-2).
- **Test count:** none.

## Evidence so far

- **The corpus** (*measured*, Flags census): X-CASH in 20 captures and 38 posts, plus 132 posts
  carrying a standing sentence; 55 in the union. Captures by year, 2023 to 2026: 1, 1, 5 and 13,
  rising.

## Related entries

- **CON-4:** milestone levels; the example quoted above is a correction level, one of CON-4's.
- **I1, I2, A6, B4 and E6:** the options entries whose ES and NQ walls and ranges already come
  through the translated chains.

## What would move it

- A cash-index level family that ships on ES or NQ; the translation the options path does would
  then serve it.

## Sources

- `docs/trader-corpus-specialist-flags-2026-09.md:715-724` (CROSS-2), `:848-863` (CON-4), `:996`
  (rank), `:1162` (census row).
- `tasks/combination-ideas-2026-09-24.md:261`, `:265`, `:292-293`, `:829`.
- `docs/strategy-library.md:42-55`, `:354`, `:365`.
