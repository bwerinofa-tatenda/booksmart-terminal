# A1r. A1 at a named reference

**Status:** idea. **Track:** not given in the variants table; A1's is edge. **Prior:** not given in
the variants table; A1's is Medium.
**Products:** GC, ES, and NQ; no source restricts it. **Data, from:** bars, by the index's rule GC
2026-04-01 and ES and NQ 2026-06-01. **Timeframes:** as A1: 15m trigger, 30m delta, 1h context, 4h
lean.
**Written:** 2026-09-27, from sources at `359d65bb`.

## The idea

A1 with the wall taken out. Price sells down into the prior day's low, the overnight low, or the
initial balance low. A 15-minute candle there is sold down, bought back and closes near its high,
and the buyers' delta on it is paid. The trade is long at the next minute's open, with the stop just
under the candle's low and a target of 2 R; the short side is the mirror (catalog 3.2, library
section 5).

## Why it should work

- The mechanism is A1's: buyers absorbed the push at a level and their delta is now paid (*mechanism*,
  catalog 3.2). A1r moves the location from a liquidity finding to a reference built from bars.
- The reason for the variant is depth, not a different mechanism. A1r sits on the bar tier with four
  to six months of history, where the wall version has three weeks (*measured* depth, catalog 3.2
  and 2.6).
- A1's record binds it unchanged: it stands against the last hour, where signals reached T1 before
  the stop 29% of the time (n 41) (*measured*, ledger 8.63, catalog M2), and paid delta is momentum
  by construction (*mechanism*, Tower).

## Definition

- **Location:** a named reference, the prior-day low, the overnight low, or the initial balance low
  (catalog 3.2, library section 5).
- **Everything else as A1:** the 15m `BUYERS_DEFENDED_LOW` candle, its own 15m delta positive and
  paid, the 30m delta not negative and paid, 1h delta as context, the candles 4h lean not DOWN, T1,
  long, a stop 2 ticks beyond the candle's low floored at two thirds of a T3, 2 R, four hours
  (catalog 3.2 and 2.6).
- **Cancels:** no source names a cancel condition.

### Parameters a screen must still fix

- **Proximity to the reference.** No source fixes it for A1r. The first screen used
  `|low - L| <= 0.25 * T3` for A4, which is a precedent and not a rule for A1r (first-screen P7).
- **The reference definitions.** The first screen fixed bar forms of the prior session's low, the
  overnight low (minutes before 09:30 New York) and the initial balance low (09:30 to 10:30)
  (first-screen P3). The catalog also lists the cash-session and full-session prior day (2.4). Which
  set A1r uses is open.
- **"Paid" at 15m and 30m,** and the 30m window: open, as for A1.
- **The 4h lean on bars.** A1's lean is a candles specialist reading; on the bar tier it has to be
  rebuilt from bars, and no source defines that rebuild.

## How it would be measured

- **Track:** the variants table gives none. As A1's variant it would answer to A1's edge track:
  net expectancy after costs against a control, every variant counted (library sections 1 and 5).
- **Control:** A1's, M2's against-the-move tercile (catalog 3.2), and plain momentum at the same
  geometry (Tower).
- **Data:** A1r reads the aggressor split, so on bars GC starts 2026-04-01 and ES and NQ 2026-06-01
  (library section 1 and section 2, revision 4). March GC bars carry the split on 0.918 of bars
  against 0.989 to 1.000 from April (*measured*, library section 2).
- **Test count:** a variant counts as its own test when screened (library section 5, catalog X3).

## Evidence so far

None. No source scores A1r or A1.

## Related entries

- **A1:** the parent; A1r replaces its wall.
- **A3:** the sellers-not-paid reading of the same event; requiring both is a variant of either.
- **A4:** another bar-tier candle at a named support, which reads the candle's delta against it
  instead of paid (catalog 3.2).
- **Tower trigger "Rewarded 10m and 15m delta":** maps to A1 and A3 (library section 9).

## What would move it

- Enough trades on the bar history for its cells to be tested; the first screen's minimum was 30
  trades on 5 sessions (first-screen P11).
- A net expectancy above its control that clears the family's bar in discovery, and then the
  holdout.

## Sources

- `tasks/combination-ideas-2026-09-24.md:80-90` (M rules), `:150-156` (references), `:207-230`
  (geometry and data tiers), `:309-326` (A1 and A1r).
- `docs/strategy-library.md:42-55` (tracks and data rule), `:119-122` (revision 4), `:175` (A1),
  `:270-276` (variants).
- `tasks/first-screen-2026-09-25.md:104-108` (references), `:181-184` (A4's proximity), `:225`
  (eligibility).
- `tasks/tower-autodesk-2026-09-23.md:304`.
- `docs/market-dynamics-ledger.md`: 8.63 at `:7839`.
