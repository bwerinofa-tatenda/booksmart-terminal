# Inputs to the Tower plan from other sessions

Tracked so the session planning BookSmart Tower can read it without opening another session's
task files. One entry per input. The session that owns the input appends here; the Tower session
reads it and does not edit it.

## 2026-09-22: a seventh specialist, `candles`, with no card in the terminal

Operator instruction, verbatim (`tasks/operator-rulings.md`, 2026-09-22): "we are planning to take
intel section out of booksmart terminal so if this is ui for the intel section we must make a note
of it in the project somewhere so that the session thats planning booksmart tower is aware of this".

- The candlestick specialist sprint (`tasks/candlestick-specialist-plan.md`) adds `candles` as the
  seventh specialist on the panel: a persisted finding with `specialist_key='candles'`, a vote in
  fusion on the 30-minute candle's lean, and a deny gate on the 15-minute candle.
- The terminal's specialist cards are a fixed list keyed by specialist key,
  `frontend/src/features/intel/specialists/specialistCycle.ts` (lines 31-32 and 300 at
  `0ed948c6`). An unknown key is stored and not rendered. The sprint adds no card, by ruling, so
  the terminal shows six cards while seven findings persist.
- For Tower: whichever surface inherits the specialist cycle needs a seventh card for `candles`.
  The payload fields and the state vocabulary are in the plan's section "OPERATOR-EDITABLE" (V1 to
  V5): nine candle states per timeframe, three flow states, and nine relation states that are the
  specialist's STATE. The Tower session decides the card; the candles session builds none.
- Added 2026-09-27: the vote makes the fused ledger FIVE dimensions (FLOW, BOOK-LIQUIDITY,
  OPTIONS/GAMMA, LARGE-PRINTS, CANDLES), so `dimensions_aligned` can reach 5 from the deploy that
  ships it. Any Tower surface that draws the count against a fixed maximum needs five, not four.
  The terminal's own strip is corrected with that deploy (the plan's open item O9).
