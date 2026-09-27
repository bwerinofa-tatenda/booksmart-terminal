# G3g. The gap outside the prior range, joined

**Status:** dropped. **Track:** edge, as G3. **Prior:** Dropped (catalog 4.2, "G3g dropped").
**Products:** ES and NQ in the sketch. **Data, from:** bars, options 06-15, as G3. **Timeframes:**
the open against the prior day, and its first 30 minutes.
**Written:** 2026-09-27, from sources at `635d46fd`.

## The idea

The market opens outside the prior day's range while dealers are short gamma, so their hedging
chases the move. If the first 30 minutes accept the new prices, the trade joins the gap's direction
(catalog 3.8). It is the "go" half of G3. The research dropped it: large opens in index futures
reverse (catalog 4.2, R-C E7).

## Why it should work

- An open outside the prior range is a high-confidence imbalance (Dalton, grade B; R-A 11). Large
  gaps are repricing, where small ones are noise (*mechanism*, R-A 11).
- Short gamma makes dealers trade with the move (*mechanism*, catalog 3.8; R-C E2).
- On the cash indices, 1928 to 2018, prices move in the gap's direction on the gap day (Plastun et
  al. 2020, grade A; R-C E7). One vendor reports a 21% fill rate when a large gap, high volatility,
  and an open outside the prior range coincide (grade C; R-C E7).

Why the verdict dropped it:

- **The futures evidence runs the other way.** S&P 500 futures, 1987 to 2002, show highly
  significant reversals after large opens, stronger after large up opens (Grant, Wolf, and Yu 2005,
  grade A; R-C E7).
- **The continuation rests on a stale open.** The cash index's historical open carried yesterday's
  close for stocks that hadn't opened, which manufactures continuation, and Plastun's gap threshold
  was chosen separately for each decade to give about 100 gaps. The futures study has no stale open,
  so for ES and NQ it is the relevant one (R-C E7; catalog 4.2).
- **Both forms decay.** Futures reversals lost most of their significance after a cost proxy, and
  cash-index gap trades fell from 99% success in 1949 to 1958 to 61% to 67% since 1989 (R-C R4).

**A point the sources leave open.** The catalog grades an idea *Dropped* when there is "evidence
against it and no untested split" (catalog 3.1). R-C's account of Grant, Wolf, and Yu, from the
abstract, names no gamma split, and R-C E27 says an extension "continues when dealers are short
gamma and reverts when they are long". The verdict doesn't say why short gamma isn't an untested split here.

## Definition

The catalog's sketch, before the verdict (catalog 3.8):

- **Context (positioning):** short gamma.
- **Location (structure):** an open outside the prior day's range.
- **Trigger:** T4, acceptance: time and volume spent at the new prices, called within 10 minutes
  (catalog 2.5), applied to the first 30 minutes.
- **Side:** with the gap. **Entry, stop, target, time limit:** catalog 2.6's defaults.

### Parameters a screen must still fix

None while it is dropped. The sketch leaves open the gap's size, its reference close, what "accept"
means over 30 minutes when T4 is called within 10, and the gamma label.

## How it would be measured

It isn't screened. Were it revived, it would be an edge arm against a control, every variant counted
(library section 1, catalog X3). Momentum is the control every continuation idea has to beat
(catalog M3), and continuation ideas lead on ES (catalog X6).

## Evidence so far

None on our tape.

## Related entries

- **G3:** the parent, which carries CON-3, the corpus's gap flag.
- **G3f:** the fade half, which the verdict kept.
- **G2:** the open-drive join. R-A 11 counts a large gap with delta `TRENDING` its way as R-A 5's
  open-drive, which the library carries as G2, still an idea.
- **C4:** the short-gamma chase, the same regime read at midday.

## What would move it

- Evidence from futures, with costs, that large opens outside the prior range continue when dealers
  are short gamma. No source found has it.

## Sources

- `tasks/combination-ideas-2026-09-24.md:82` (M3), `:197` (T4), `:207-216` (2.6), `:249-252` (3.1,
  prior grades), `:616-620` (G3), `:794` (verdict), `:871` (X3), `:874` (X6).
- `tasks/combination-ideas-2026-09-24/research-timing.md:77-92` (E2), `:132-141` (E7), `:285-290`
  (E27), `:357` (R4).
- `tasks/combination-ideas-2026-09-24/research-orderflow.md:121-133` (R-A 5), `:205-216` (R-A 11).
- `docs/strategy-library.md:42-55`, `:244`, `:283`.
