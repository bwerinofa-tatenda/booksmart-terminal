# B1t. B1 with heavy aggressor delta on the probe

**Status:** assigned: Tower breakout replay. **Track:** as B1; the index's variant table names none.
**Prior:** none of its own; B1's is High.
**Products:** GC, ES, and NQ. **Data, from:** as B1: bars, GC 04-01; ES and NQ 06-01.
**Timeframes:** the probe bars.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

B1's failed break, taken only when heavy aggressive volume traded beyond the level during the probe.
A look above and fail on heavy buying means many buyers paid up beyond the high and are now
underwater; the more that traded beyond the level, the more is trapped (catalog M6). The trade is
B1's fade. The corpus trader carries the same idea as trapped traders: a failed break leaves the side
that initiated it offside, and the author marks where they are trapped as a level to carry forward
(FLOW-4).

## Why it should work

- Delta counts aggression, not outcome: gold's heaviest selling hour on 2026-08-20 was its biggest
  rally hour (*measured* on two hours, ledger 7.9). The catalog reads this as "delta against a price
  that holds names the trapped side and points the other way" (catalog M6).
- The trapped side's exit fuels the move back (*convention*: FLOW-4 has 285 in the union of
  captures and posts; "TRAPPED AGGRESSIVE BUYERS", capture 2026-03-18).
- The code has no trapped side today: "trapped" isn't an identifier in `src/`, and `_squeeze_watch`
  uses no level and no trapped side (*observed*, FLOW-4 and DIR-2).
- Against a flow reading as a forecast: no specialist state leads price on its own side, and flow
  states lean slightly against the side they name (*measured*, catalog M1; ledger 8.69). B1t uses
  flow to name who is trapped, not as a forecast; whether that difference holds is untested.

## Definition

B1's event and trade in full (census section 6; catalog 2.6), plus one condition:

- **Condition:** heavy aggressor delta on the probe: "the more that traded beyond the level, the
  more is trapped" (catalog 3.3; index section 5). Under M6 the trapped side is the one whose delta
  the price refused to pay.
- **What the census records:** the delta over the probe bars for every event (census 6.3), which is
  what the Tower replay reads (index section 2, revision 3).

### Parameters a screen must still fix

- **"Heavy":** no source gives a threshold. Catalog X9 scales every threshold by its 30-minute slot,
  and catalog 2.5 normalises every delta by its slot.
- **Which bars count as the probe:** the census's delta runs over the probe bars; whether that is
  the bars beyond the level or from the probe to the reclaim is the replay's to state.
- **FLOW-4's second half:** carrying the trapped level forward and testing whether moves toward the
  trapped side's stops travel further than a control. The register pairs that screen with DIR-2; no
  source defines the level's lifetime.

## How it would be measured

- **Track:** as B1. Under the flag ruling the failed auction isn't passed or failed; the score says
  whether a delta condition belongs in its integration (index section 2, revision 3).
- **Control:** the plain failed break, without the delta condition (index section 2). The
  superseded catalog section 5 already named "B1 without the delta condition".
- **Data:** the census's events: ES and NQ 83 sessions, GC 126 (census 8).
- **Test count:** one arm in the Tower replay's family, which holds B1, B1t, B1d and C1 (index
  section 11; catalog X3).

## Evidence so far

- None on the condition itself. The census recorded the probe delta and scored no trade (*measured*
  as a count; the outcome is *not measured and it matters*, ledger 8.71).
- B1's evidence (M7, the census counts) applies to the event B1t filters, not to the filter.

## Related entries

- **FLOW-4** (rank 6), folded in: trapped traders. "I marked an area from Tuesday's session where
  sellers are potentially trapped, given how Wednesday's session rejected Tuesday's weakness"
  (2024-12-12).
- **DIR-2** (rank 6, with FLOW-4): a squeeze has a trapped side, a level and a time; the live
  `SQUEEZE_SETUP` signal has none of the three (index section 3).
- **B1:** the parent event. **B1d:** the opposite probe condition, a new extreme on less aggressive
  volume. The two read the same probe delta with opposite hypotheses.
- **A4:** the same 7.9 mechanism, read on a single candle at a support level.
- **Tower triggers:** Breakout (B1, B1t, B1d; C1), and Large trades, where FLOW-4 is the level at
  which continuation against reversal is posed.

## What would move it

- The Tower replay's score of B1t against the plain failed break, with the threshold for "heavy"
  fixed before the run.
- A measured result on FLOW-4's carried level: moves toward the trapped side's stops against a
  control.

## Sources

- `docs/strategy-library.md:86`, `:110-118`, `:156`, `:277`, `:341-342`, `:377-379`, `:430`.
- `tasks/combination-ideas-2026-09-24.md:80`, `:85`, `:202-205`, `:406-408`, `:877`, `:952`.
- `tasks/book1-screen-2026-09-24.md:364-370`, `:421-426`.
- `docs/trader-corpus-specialist-flags-2026-09.md:413-428` (FLOW-4), `:764-774` (DIR-2).
- `tasks/tower-autodesk-2026-09-23.md:300`, `:302`.
- `docs/market-dynamics-ledger.md`: 7.9 at `:4637`, 8.69 at `:8088`, 8.71 at `:8180`.
