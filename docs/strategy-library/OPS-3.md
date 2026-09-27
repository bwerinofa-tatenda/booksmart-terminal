# `OPS-3`. Process and psychology

**Status:** operations. **Track:** flag. **Prior:** none given; rank 14, with OPS-1, in Flags
section 10.
**Products:** the trader, not a product. **Data, from:** none on the tape; the MT5 journal for the
trader's own trades. **Timeframes:** none.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

Avoid impulsive entries at poor locations, review what went wrong, keep emotions in check, and think
in odds. OPS-3 is a practice for the trader, not a signal. The register ranks it as "operations
material rather than a specialist", and its uses are the manuals, the trade journal, and the wording
of odds in the narrative.

## Why it should work

- The practice is the author's (*convention*, Flags OPS-3). The sources give no measurement of it,
  and the register sets none.

## Definition

- **Location discipline:** a standing sentence whose first words are "my strategy for preventing
  impulsive decisions at unfavorable locations involves following a simple yet effective rule", in
  413 posts, and a second wording in 327 (*convention*, Flags section 7). The rule the sentence
  introduces isn't quoted in the register.
- **Odds:** "Remaining within the short-term balance increases the odds of sustained responsive
  activity." (*observed*, 2023-12-17).
- **Review:** "That time is better spent reflecting on what went wrong, as it's the only way to truly
  improve." (*observed*, 2024-07-10).
- **Emotions:** "Always strive to keep your emotions in check, and if lacking clarity, take a step
  back and reassess the situation." (*observed*, 2024-02-18).
- **In the code:** not a specialist (Flags OPS-3).

### Parameters a screen must still fix

- None; the register sets no screen. What the manuals and the journal take from OPS-3 is text a
  person reads, so it comes back to the operator (Flags section 11).

## How it would be measured

- **Track, flag:** the three checks (library section 1). There is no data check on the tape to run.
- **The register's screen:** none (Flags OPS-3).
- **Where it could be measured instead:** the MT5 journal, which the register asks for a setup tag
  per trade, so the weekly review (D506) can score the trader's own trades by setup (Flags section 11,
  row 4). That scores setups, not OPS-3's process rules.
- **Test count:** none.

## Evidence so far

- **The corpus** (*measured*, Flags census): R-PSY in 8 captures and 115 posts, plus 899 posts
  carrying a standing sentence; 120 in the union. R-SIZE in 2 posts, 1 of them genuine (*observed*).
  R-REVIEW in 2 captures and 5 posts. R-STATS in 6 captures and 43 posts, 48 in the union. The census
  counts 378 and 302 posts whose only R-PSY hit is one of its two top standing sentences.

## Related entries

- **DIR-3:** stand aside; the "take a step back" of the last quote.
- **OPS-1:** trade management, ranked with OPS-3 and testable on stored paths.
- **OPS-2:** invalidation by reclaim.
- **The Tower desk's pre-trade list:** DIR-3's stand-aside and OPS-2's invalidation sit in it, with
  the journal review's "No entry without a written pre-trade line".

## What would move it

- The operator's decisions on the manuals and the journal tags (Flags section 11, rows 4 and 9).

## Sources

- `docs/trader-corpus-specialist-flags-2026-09.md:308`, `:313`, `:325-327` (section 7), `:896-925`
  (OPS-1, OPS-2), `:927-943` (OPS-3), `:994` (rank), `:1004-1014` (section 11), `:1202-1206` (census
  rows).
- `tasks/tower-autodesk-2026-09-23.md:548-556`.
- `docs/strategy-library.md:42-55`, `:357-358`.
