# `FLOW-5`. Pace

**Status:** idea. **Track:** flag. **Prior:** none given; rank 16 in Flags section 10, where the
register gives its priority as low.
**Products:** the author trades ES; GC and NQ need their own sessions measured (Flags bound 1).
**Data, from:** bars (catalog trigger T7). **Timeframes:** none named by the author; T7 reads 5m.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

Pace is how fast a move travels. A false breakout should reverse at speed, and a move without pace
has no initiative behind it. The author uses pace to describe a move, not as a rule with a
threshold, so FLOW-5 is a reading attached to other setups rather than a setup.

## Why it should work

- The practice is the author's (*convention*, Flags FLOW-5). The doctrine's F11 says that when a
  level gives way, "a jump in pace shows stops being run, and a move without pace shows no
  initiative behind it" (*convention*, doctrine F11, 143 posts).
- A research idea close to it: a one-minute burst of range and volume that doesn't extend is faded
  (catalog B7, from R-A 20, grade C, mechanism A; bar form only, because no MBO is stored). R-A 20
  has no return study.

## Definition

- **The reading:** "During a false breakout, this is the downside pace you want to see." (*observed*,
  capture 2024-02-21). Used descriptively, with no threshold (Flags FLOW-5).
- **The catalog's trigger:** T7, "a 5m range above k times its slot norm, after a compressed hour",
  from bars (catalog 2.5). No catalog idea uses T7; the index maps FLOW-5 to it.
- **In the code:** two words mean other things. "Momentum" is the options regime, where MOMENTUM
  means short gamma (`ai/mech_dimensions.py:745`). In `ai/cross_context.py`, which builds the ES and
  NQ brief, "pace" is the sibling's relative volume against its 20-day pace (*mechanism*, Flags
  FLOW-5). Neither is the author's pace.

### Parameters a screen must still fix

- **k and the slot norm:** T7 leaves k open.
- **"Compressed hour":** T7's precondition has no number.
- **Range or volume per second:** the author's footprints show volume per second and bar duration
  (F-VPS), while T7 reads range; the two may differ.

## How it would be measured

- **Track, flag:** the three checks; an outcome sets the parameters, never a verdict (library
  section 1).
- **The register's screen:** none; "the corpus gives no testable rule" (Flags FLOW-5).
- **Test count:** none added to an edge family.

## Evidence so far

- **The corpus** (*measured*, Flags census): F-VPS in 20 captures, all footprints, and no post.
  F-PACE in 2 captures and 100 posts, 102 in the union. F-TAPE in 2 captures and 11 posts, with 4 of 8
  hand-read uses in the tape-reading sense (*observed*). D-MOMO in 4 captures and 325 posts.
- **On our tape:** nothing (*not measured and it matters*).

## Related entries

- **T7:** the catalog's pace trigger, defined but used by no idea.
- **B7:** a failed one-minute velocity burst, faded.
- **BOOK-1 and DIR-4:** the false breakout whose reversal the author wants to see at speed.

## What would move it

- A setup that names pace as its trigger or condition, with k fixed; T7 is ready for one.

## Sources

- `docs/trader-corpus-specialist-flags-2026-09.md:51-54` (bound 1), `:430-444` (FLOW-5), `:793-806`
  (DIR-4), `:996` (rank), `:1114-1116` and `:1180` (census rows).
- `docs/vp-doctrine-2026-09.md:243` (F11).
- `tasks/combination-ideas-2026-09-24.md:200` (T7), `:823` (B7).
- `tasks/combination-ideas-2026-09-24/research-orderflow.md:330-342` (R-A 20).
- `docs/strategy-library.md:42-55`, `:364`.
