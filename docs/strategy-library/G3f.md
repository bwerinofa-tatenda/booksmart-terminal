# G3f. The large gap faded inside the prior range

**Status:** idea. **Track:** edge, as G3. **Prior:** Medium (catalog 4.2, "G3f medium").
**Products:** ES and NQ; GC only with its gap measured from the 13:30 settlement, or not at all
(catalog 4.2). **Data, from:** bars, options 06-15, as G3. **Timeframes:** the open against the
prior day, as G3.
**Written:** 2026-09-27, from sources at `635d46fd`.

## The idea

The market opens well above the prior close, but the open is still inside the prior day's range.
Dealers are long gamma, so their hedging leans against the move. The trade fades the gap back toward
the prior close (catalog 4.2, R-C E7). It is the fill half of G3, changed by the research from a
small gap to a large one.

## Why it should work

- **Large opens reverse in futures.** S&P 500 futures, 1987 to 2002: highly significant intraday
  reversals after large opens, stronger after large up opens (Grant, Wolf, and Yu 2005, grade A; R-C
  E7). An earlier study puts the reversal in the first half hour to hour (Fung, Mok, and Lam 2000;
  R-C E7). R-C's candidate is this entry almost word for word: "large gap up, open inside the prior
  range, dealers long gamma, fade toward the prior close" (R-C E7).
- **Long gamma is the reverting regime.** An extension continues when dealers are short gamma and
  reverts when they are long, and large opening extensions revert on average (R-C E27, from E2, E7,
  and E22). The regime is a permission, never a vote (catalog X2). Our dealer sign transfers to ES
  and NQ as a noisy label (catalog X8).
- **Why large, not small.** The catalog's sketch faded a small gap. A small gap fills often because
  it is small, so its fill rate is a touch statistic (R-A 11; catalog 4.2, X5).
- **Against it:** the reversal lost most of its significance after a bid-ask cost proxy in 2005, and
  it weakens over time (R-C R4). Published effects run 26% lower out of sample and 58% lower after
  publication (catalog X4). Gaps over 1.2 times ATR fill only 8% of the time (TradingStats, grade C,
  descriptive, ES and NQ; R-A 11), which bears on a target at the prior close.

## Definition

The catalog's verdict gives the whole definition: "a *large* gap up with the open still inside the
prior day's range, in long gamma, faded" (catalog 4.2).

- **Context (positioning):** long gamma at the open.
- **Location (structure):** the open, above the prior close by a large gap, and still inside the
  prior day's range.
- **Side:** short, the fade toward the prior close.
- **Entry, stop, target, time limit:** the catalog's defaults: the open of the minute after the
  trigger; beyond the structural invalidation and never tighter than two thirds of a T3; 2 R or a
  named reference, here the prior close; four hours (catalog 2.6).

R-A 11 gives a trigger and an invalidation for the fade, which the catalog doesn't adopt: the first
5-minute close back toward the prior close after the opening range forms, invalid beyond the
opening-range extreme, in the first 60 cash minutes. R-C E7 puts the trigger in the first 30 to 60
minutes.

### Parameters a screen must still fix

- **"Large":** in units of recent overnight range or ATR (R-C E7), with the threshold frozen before
  any number exists, since "gap definitions are the whole game" (R-C E7). Every threshold is scaled
  by its slot (catalog X9).
- **The gap reference:** the cash close or the settlement; R-A 11 leaves it to the plan.
- **"The prior day's range":** the prior cash session or the full Globex day. No source says.
- **The trigger:** R-A 11's 5-minute close, another, or none. Each is a variant (catalog X3).
- **The target:** the prior close or 2 R; one is named before the screen (catalog 2.6).
- **The gamma label:** a mixed and an open-interest-only label disagree on 18% of ES rows and 21% of
  NQ (*measured*, catalog 4.5, finding 3). Which one gates G3f isn't written.
- **The gap down.** The verdict names only a gap up, and R-C E7 finds the reversal stronger after up
  opens. A faded gap down would be a separate arm.
- **GC:** the verdict keeps GC only from its 13:30 settlement; R-A 11 says its cash close. And GC's
  regime "neither vetoes nor directs a GC trade" (catalog X8), so the long-gamma condition can't be
  read on GC. No source says whether GC runs without it or drops out.

## How it would be measured

- **Track, edge:** net expectancy after costs against a control, every variant counted (library
  section 1).
- **Control:** the same statistic at an equally distant empty price (catalog X5): the touch rate of
  a level at the same distance on the other side, over the same horizon, from the same entry moment
  (R-A method row).
- **Data:** bars; the gamma condition needs options, which start 2026-06-15, about three months deep
  at 09-24 (catalog 2.6). How many sessions open with a large gap inside the prior range in that
  window is *not measured and it matters*.
- **Test count:** one arm per product, times the size, reference and trigger variants, times its
  clock cells (catalog X3).

## Evidence so far

None on G3f itself.

## Related entries

- **G3:** the parent, which carries CON-3, the corpus's gap flag.
- **G3g:** the join half, dropped.
- **E1:** the balance-edge fade in long gamma; its verdict cites a reversal that is stronger when
  dealers are long gamma (R-B S2).
- **B5:** opening-range rejection, a TRAP at the same open.
- **A6, B4, B5, C5, E4, E6, and I2:** the other entries that take X5's same-distance control.

## What would move it

- On ES or NQ: a net R above the same-distance control that clears the family's bar in discovery
  and then the holdout.
- For GC: a measured dealer side in gold options (catalog X8).

## Sources

- `tasks/combination-ideas-2026-09-24.md:207-222` (2.6), `:616-620` (G3), `:785` (E1 verdict),
  `:794` (verdict), `:870-877` (X2 to X9), `:920-936` (finding 3).
- `tasks/combination-ideas-2026-09-24/research-timing.md:132-141` (E7), `:285-290` (E27), `:357`
  (R4).
- `tasks/combination-ideas-2026-09-24/research-orderflow.md:205-216` (R-A 11), `:462` (method row).
- `docs/strategy-library.md:42-55`, `:244`, `:282`.
