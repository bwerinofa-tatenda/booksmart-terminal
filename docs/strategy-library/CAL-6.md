# `CAL-6`. Unscheduled news and weekend headlines

**Status:** blocked: needs new data. **Track:** flag. **Prior:** none given; rank 10 in Flags
section 10.
**Products:** the author trades ES; GC and NQ need their own sessions measured (Flags bound 1).
**Data, from:** stored news items, if they carry unscheduled headlines with usable times (not
measured). **Timeframes:** the move after a headline; the Sunday open.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

Headlines move the market off the schedule. A weekend full of headlines sets up an emotional open,
and a gap a headline makes is marked as unfinished business until it fills. CAL-6 is context and a
level type, not a trade: the calendar the system reads holds scheduled events only.

## Why it should work

- The practice is the author's (*convention*, Flags CAL-6). The sources give no mechanism or
  measurement for it.

## Definition

- **The weekend:** "Plenty of headlines over the weekend could set the stage for an emotional open,
  so stay sharp." (*observed*, 2026-04-12).
- **The move:** "tariff pause headlines triggered a vicious move to the upside" (*observed*,
  2025-04-07); "Change occurred when a headline about Trump and Xi holding a call dropped, causing the
  market to spike higher." (*observed*, 2025-06-05).
- **The level:** "Unfilled news business AT ~7040.00" (*observed*, capture 2026-02-02); "Election gap
  at 5813.50 filled, triggering a reversal" (*observed*, capture 2025-01-14). CON-3 lists election
  gaps among the gaps the author carries.
- **In the code:** the directive's calendar inputs carry scheduled events only, and `ai/` imports
  nothing from `news/` (*mechanism*, Flags CAL-6).

### Parameters a screen must still fix

- **What counts as a headline:** the sources give no filter.
- **The time of a headline:** whether stored items carry one usable to the minute (below).
- **The weekend reading:** "emotional open" has no measure in the sources.
- **The news gap's two prices:** as for CON-3's other gap types.

## How it would be measured

- **Track, flag:** the three checks; an outcome sets a parameter, never a verdict (library
  section 1).
- **Data check:** whether stored news items carry unscheduled headlines with usable times is *not
  measured and it matters*, and nothing can be screened until it is (Flags CAL-6). The scheduled
  times in `news_items.event_time` are already known to run late by the New York offset (D575), so
  any time taken from that table needs checking first.
- **Test count:** none added to an edge family.

## Evidence so far

- **The corpus** (*measured*, Flags census): C-NEWS in 6 captures (5 posts) and 154 posts, plus 185
  posts carrying a standing sentence; 157 in the union; text posts by year, 2022 to 2026: 15, 22, 28,
  52 and 37. C-WEEKEND in 14 posts and never authored in a capture. G-GEO in 7 captures and 31 posts; 37 in the
  union.
- **On our tape:** nothing (*not measured and it matters*).

## Related entries

- **CON-3:** gaps; the news and election gaps are the level half of CAL-6.
- **CAL-1:** release-anchored levels, the scheduled half, blocked on D575.
- **DIR-3:** stand aside and caution, which an emotional open would call for.
- **CAL-5:** earnings, the other event source the code lacks.

## What would move it

- A measurement of the stored news items: whether they hold unscheduled headlines, and with what
  timestamps. That settles the data check.

## Sources

- `docs/trader-corpus-specialist-flags-2026-09.md:51-54` (bound 1), `:143-145` (D575), `:664-682`
  (CAL-6), `:834-846` (CON-3), `:990` (rank), `:1143`, `:1153`, `:1210` (census rows), `:1215`.
- `docs/work-inventory.md:626` (D575).
- `docs/strategy-library.md:42-55`, `:352`.
