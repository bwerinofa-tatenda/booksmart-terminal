# B1d. B1 with a delta divergence on the probe

**Status:** assigned: a split of the same replay. **Track:** as B1; the index's variant table names
none. **Prior:** none of its own; C grade, and M1 leans against it (index section 5).
**Products:** GC, ES, and NQ. **Data, from:** as B1: bars, GC 04-01; ES and NQ 06-01.
**Timeframes:** the probe bars.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

B1's failed break, taken only when the probe makes a new extreme on less aggressive volume than the
move that led into it. Price pokes above the overnight high, but fewer aggressive buyers made the new
high, and price comes back inside. The divergence is the trader's evidence that the failure is real,
and the trade is B1's fade (FLOW-3). It is the reverse hypothesis of B1t, which wants heavy
aggression on the same probe.

## Why it should work

- Fewer aggressive buyers made the new high (*mechanism* as claimed, Valtos, grade C; Bookmap uses
  the same idea, grade C; R-A 15).
- The corpus trader reads the divergence at a failed extreme as exhaustion and fades it
  (*convention*, FLOW-3: "The look below the ON low and fail had a notable delta divergence,
  indicating downward exhaustion", 2023-05-15).
- Weak support: the positive relation between lagged order imbalance and returns vanishes, or turns
  negative, once current imbalance is controlled for (Chordia and Subrahmanyam 2004, grade A, NYSE;
  R-A 15).
- Against it: no specialist state leads price on its own side, on four instruments (*measured*,
  catalog M1; ledger 8.69). R-A 15 names the conflict with M1.
- The live code stands aside where the author fades: DIVERGENT carries bias NEUTRAL and no level,
  and directive rule R3 turns a price and delta divergence into WAIT unless the reversal gate passes
  (*observed*, FLOW-3).

## Definition

B1's event and trade in full (census section 6; catalog 2.6), plus one condition:

- **Condition:** a delta divergence on the probe, "a new extreme on less aggressive volume" (catalog
  3.3; index section 5).
- **What the census records:** the delta over the probe bars (census 6.3).

R-A 15, a standalone form, triggers on the first 5-minute close back below the prior high and adds a
30-minute candle rejection as a second reading. Inside B1 the trigger is B1's reclaim, so that form
is not this one.

### Parameters a screen must still fix

- **The divergence lookback:** what the probe's delta is compared with. R-A 15: "fix the divergence
  lookback in the plan; a divergence picked after the fact always exists."
- **Delta measure:** per-bar delta or cumulative delta; FLOW-3 folds F-DIV, F-CVD, F-EXHPRINT and
  D-EXH, and the author uses both ("price made a new low while cumulative volume delta (CVD) did
  not", 2026-04-29). Catalog X9 scales any threshold by its 30-minute slot.
- **Invalidation:** R-A 15 invalidates on a new extreme with delta confirming; B1's stop is beyond
  the probe's extreme. Whether the variant adds that exit is open.

## How it would be measured

- **Track:** as B1: the score says whether the condition belongs in the integration, not whether the
  concept passes (index section 2, revision 3).
- **Control:** the plain failed break without the condition, as for B1 and B1t (index section 2).
- **Data:** the census's events: ES and NQ 83 sessions, GC 126 (census 8).
- **Test count:** one arm in the Tower replay's family (index section 11; catalog X3).

**Two sources disagree on whether it runs.** The superseded catalog section 5 left B1d out, "because
it's C grade and M1 leans against a delta divergence". The index assigns it as a split of the census
and the Tower replay (index sections 5 and 8), and FLOW-3's own screen is that split.

## Evidence so far

- None for the setup (*not measured and it matters*, R-A 15). The census recorded the probe delta
  and scored no trade (ledger 8.71).
- Corpus counts, *measured* as counts: F-DIV 14 captures and 18 posts, F-CVD 8 and 4, F-EXHPRINT 10
  and 13, D-EXH 18 and 57 (FLOW-3).

## Related entries

- **FLOW-3** (rank 1, inside BOOK-1), folded in: delta divergence at a failed extreme. "Failure
  above ONH with notable delta divergence." (capture 2023-06-30)
- **B1:** the parent event. **B1t:** heavy aggression on the same probe, the opposite hypothesis
  read from the same delta.
- **C1:** the accepted break, the replay's other direction.
- **Tower trigger:** Breakout or breakdown, mapped to B1, B1t, B1d, and C1.

## What would move it

- The replay's score of the condition against the plain failed break, with the lookback fixed before
  any number exists.

## Sources

- `docs/strategy-library.md:110-118`, `:278`, `:335`, `:377`, `:430`.
- `tasks/combination-ideas-2026-09-24.md:80`, `:406-408`, `:877`, `:958-959`.
- `tasks/combination-ideas-2026-09-24/research-orderflow.md:260-272` (R-A 15).
- `tasks/book1-screen-2026-09-24.md:364-370`, `:421-426`.
- `docs/trader-corpus-specialist-flags-2026-09.md:394-411` (FLOW-3).
- `docs/market-dynamics-ledger.md`: 8.69 at `:8088`, 8.71 at `:8180`.
