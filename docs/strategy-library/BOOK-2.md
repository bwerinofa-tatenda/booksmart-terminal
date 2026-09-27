# `BOOK-2`. Order-flow levels carried forward

**Status:** idea. **Track:** flag. **Prior:** none given; rank 11 in Flags section 10.
**Products:** the author trades ES; GC and NQ need their own sessions measured (Flags bound 1).
**Data, from:** stored absorption and sweep events, 2026-08-25 (catalog 2.6, the episodes tier).
**Timeframes:** the session that made the level, then later sessions.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

A price where order flow did something notable, an absorption or a defended level, stays a level
after the session ends. The author carries it forward and dates it by the session that made it:
"4040 short term, orderflow level from 1/23". BOOK-2 is a level type, not a trade; the trade at it
would be another strategy's, scored on the retest.

## Why it should work

- The practice is the author's (*convention*, Flags BOOK-2). The doctrine's H7 reads such
  references "by how price reacts when it returns to them, not by their size when they printed"
  (*convention*, doctrine H7), and H7 rests on 2 posts of text (doctrine section 5).
- The doctrine's F3 says repeated absorption at a level that already matters precedes a move the
  other way, and the pullback after the first bounce is where the reaction shows (*convention*,
  doctrine F3, 258 posts). That is the same-session reading; BOOK-2 carries the level beyond the
  session.
- Against it as a target: a resting level is reached no more often than an empty price the same
  distance away (*measured*, ledger 1.22, catalog M9). That is about reaching a level, not the
  reaction once there.

## Definition

- **The level:** "I'm observing 4040 short term, orderflow level from 1/23." (*observed*, capture
  2023-01-25); "Notable orderflow activity was observed at 4410, which is the Monthly Extreme High
  (June)." (*observed*, 2023-06-22).
- **What makes one:** notable order-flow activity, an absorption or a defended level (Flags BOOK-2).
  The sources give no threshold.
- **In the code:** no identifier names a carried order-flow level (*measured*, Flags P12). Refill
  episodes (D358) are published and persisted with no influence on emission (*mechanism*, Flags
  P25, `indicators/liquidity/refill.py:25-26`). The stored absorption and sweep events are the raw
  material (Flags BOOK-2); the nearest live reading is the liquidity dimension's absorption wall,
  `_absorption_wall` (*mechanism*, VP plan 23.3).
- **Where it would live:** the VP design leaves the absorption price out of R3's reference store,
  because the book-liquidity specialist detects the event that makes it; the store "can hold it
  later without a new shape" (VP design, R3).

### Parameters a screen must still fix

- **"Held":** the register's screen builds levels "from held absorptions", and no source says what
  held means: a reclaim, a time without a break, or the episode's own verdict.
- **Which side:** `absorption_events` holds both sides on every product (ES 144 BUY and 148 SELL
  since 2026-08-24, *measured*, BOOK-1 census verdict); whether a carried level keeps its side is
  open.
- **Carry length:** how many sessions a level lives, and whether a touch retires it.
- **The roll:** a level made on the old contract; VP R3 moves such levels by the spread at the last
  common minute (VP design), and BOOK-2 would need the same rule.

## How it would be measured

- **Track, flag:** the three checks; an outcome sets the parameters, never a verdict (library
  section 1).
- **The register's screen, read as a census:** carried levels built from held absorptions, scored on
  the first retest against a random price at the same distance (Flags BOOK-2). The same shape as
  CON-1's and CON-4's control, and as M9's.
- **Data:** the episode tier starts 2026-08-25, about one month deep at 2026-09-24 (catalog 2.6).
- **Test count:** none added to an edge family.

## Evidence so far

- **The corpus** (*measured*, Flags census): B-OFL in 9 captures and 83 posts, 88 in the union.
  Plan premise 63 counted 32 of 666 typed pivots that are a level named for what order flow did
  there (VP design, R3). F-IMB in 2 captures and 2 posts.
- **On our tape:** no carried level has been built or scored (*not measured and it matters*).

## Related entries

- **FLOW-1 and A2:** absorption, then the other side initiates; the same-session event BOOK-2 carries.
- **A6:** a defended wall in long gamma, an options-side defended level.
- **CON-1 and CON-4:** other level types scored by first retest against a random level.
- **VP R3:** the reference store that could hold the level.
- **M9:** reaching a level is no likelier than reaching an empty price.

## What would move it

- A definition of "held" fixed before the census, then the first-retest census on the stored
  events. Its result would set the carry length and the side rule.
- More depth in the episode tier; one month is thin for levels meant to live several sessions.

## Sources

- `docs/trader-corpus-specialist-flags-2026-09.md:51-54` (bound 1), `:500-516` (BOOK-2), `:991`
  (rank), `:1041` (P12), `:1054` (P25), `:1123` and `:1132` (census rows).
- `docs/vp-doctrine-2026-09.md:238` (F3), `:240` (H7), `:245-249`.
- `docs/vp-upgrade-design-2026-09.md:309`, `:316-320`.
- `tasks/vp-specialist-upgrade-2026-09-21.md:2595-2597`.
- `tasks/combination-ideas-2026-09-24.md:88` (M9), `:224-230` (2.6).
- `tasks/book1-screen-2026-09-24.md:446-450`.
- `docs/market-dynamics-ledger.md`: 1.22 at `:1130`.
- `docs/strategy-library.md:42-55`, `:353`.
