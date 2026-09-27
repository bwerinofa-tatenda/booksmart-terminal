# `CAL-5`. Earnings

**Status:** blocked: needs new data. **Track:** flag. **Prior:** none given; rank 10 in Flags
section 10.
**Products:** ES and NQ only (Flags CAL-5). **Data, from:** none; it needs an earnings calendar.
**Timeframes:** the session after a report.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

Megacap earnings reported after the close are event risk for the next session. The author names
them in the plan, as with a scheduled release. CAL-5 is a calendar input, not a trade: it would
widen the set of events the system treats as event risk on the equity index products.

## Why it should work

- The practice is the author's (*convention*, Flags CAL-5). The sources give no mechanism or
  measurement for it.

## Definition

- **The event:** "NVDA earnings tomorrow after hours." (*observed*, 2024-08-27).
- **In the code:** "earning" appears only in `ai/prompt_builder.py`, on the LLM path, which is off
  (*mechanism*, Flags CAL-5; the LLM specialists are off in all three products, *measured*, Flags
  P2). The calendar the directive reads keeps USD, EUR, GBP and JPY events of impact 3 and above
  (*mechanism*, Flags P23).

### Parameters a screen must still fix

- **Which companies:** "megacap" has no list in the sources.
- **What the system does with the event:** a CAUTION line as for a release, a stand-aside window as
  in DIR-3, or a mark on the brief. No source says.
- **The source of dates and times:** no source names one.

## How it would be measured

- **Track, flag:** the three checks; an outcome sets a parameter, never a verdict (library
  section 1).
- **Data check:** it fails today; the register's screen "needs an earnings calendar first" (Flags
  CAL-5).
- **Test count:** none added to an edge family.

## Evidence so far

- **The corpus** (*measured*, Flags census): C-EARN in 1 capture and 55 posts, plus 97 posts carrying
  a standing sentence; 56 in the union. Text posts by year, 2022 to 2026: 0, 8, 8, 29, and 10.
- **On our tape:** nothing (*not measured and it matters*).

## Related entries

- **DIR-3:** stand aside around events; earnings would be one more event.
- **CAL-1:** release-anchored levels, the scheduled-release half of the calendar.
- **CAL-6:** unscheduled headlines, the other event source the code lacks.

## What would move it

- An earnings calendar with usable times, which removes the data block. Then the same census as
  DIR-3's, inside and outside the sessions after a report.

## Sources

- `docs/trader-corpus-specialist-flags-2026-09.md:654-662` (CAL-5), `:990` (rank), `:1031` (P2),
  `:1052` (P23), `:1151` (census row).
- `docs/strategy-library.md:42-55`, `:351`.
