# Research leg R-A: order flow, auction theory, and the AuclairsDad sequence

```
STATUS:       done
LAST UPDATED: 2026-09-24 (all five sections complete)
DONE:         web research; section 1 (summary table, 24 setups); section 2 (entries 1 to 24);
              section 3 (AuclairsDad sequence); section 4 (excluded sources);
              section 5 (refutations); source list
NEXT:         none for this leg; the catalog owner merges it with R-B and R-C
DECIDED:      one report file only; sources graded A to D per the brief; a setup's grade
              is the grade of the best source that supports the setup itself, and an
              A-grade mechanism under a practitioner setup does not lift the setup to A
OPEN:         none
```

## How to read this file

- **Grades.** A: peer-reviewed paper, serious working paper, or exchange or regulator research. B: an established practitioner with a verifiable background and a specific, falsifiable method. C: a coherent mechanism and no evidence. D: excluded (section 4).
- **Evidence field.** Every entry says whether any out-of-sample evidence exists, and on which market. "In-sample" means the only numbers are from the sample the rule was found on. Most academic evidence here is on US equities or FX, not on GC, ES or NQ, and I say so each time.
- **Mapping field.** Readings are named in the specialists' own vocabulary. Where a setup needs something the specialists don't publish, the entry says "needs new data: X" and whether X can be derived from what we already store (1-minute bars with buy and sell volume, trades, book events, session boundaries).
- **Conflict flags.** Five of our own measurements are the test every setup has to face:
  - M1: delta explains the move it accompanied and predicts little until the horizon is about 1 hour.
  - M2: no single specialist state predicts direction at 1h or 4h out of sample; going with the last hour paid on discovery dates.
  - M3: 4 in 5 flow-absorption events resolve to nothing within 5 minutes.
  - M4: large prints with follow-through have no edge at a realistic entry.
  - M5: the only confirmation that beat its control was a FADED break-and-accept.
- **Timing.** Per the operator ruling of 2026-09-24, each entry names the time window the evidence points at, so that the window can be fixed in a plan before any number exists. GC's pit-era day session and settlement (08:20 to 13:30 ET) is what the gold studies used; our own cash session is whatever `MarketHoursSpec.cash_session` says, and I didn't check it.
- **Tick size.** Kurth, Eisler, Rej and Bouchaud (2026) find that short-term trend following survived after 2009 only on contracts whose tick is large relative to daily volatility. The paper doesn't publish which side of its median ES, NQ and GC fall on. From contract specifications, ES has the largest tick relative to its daily range of our three and NQ the smallest, with GC between. That ordering is my inference, not a measurement; our own bars can settle it with one ratio per product (tick divided by median daily range).

## 1. Summary table

| # | Setup | Source (grade) | Family | Conditions | Evidence | Mapping |
|---|---|---|---|---|---|---|
| 1 | Failed break of balance, faded (look above or below and fail) | Dalton (B); Osler 2003, 2005 (A, FX); CME stop logic (exchange) | Failed auction | Balance context, break beyond a balance edge, price back inside | Mechanism A in FX; no futures return study; matches our M5 winner | volume_profile REVERSAL + cumulative_delta DIVERGENT or UNREWARDED; options MEAN_REVERSION |
| 2 | Failed IB break rotates back inside | TradingStats (C); Dalton (B) | Failed auction | IB broken, next 30-min period closes back inside | Descriptive ES, NQ 2015 to 2025, no control | needs new data: IB high and low (derivable) |
| 3 | Poor high or low gets revisited | Dalton (B); Valtos (C) | Auction completion | Flat extreme, no excess | None quantified | needs new data: poor-extreme flag (derivable) |
| 4 | Excess tail rejects, fade the retest | Dalton (B) | Auction completion | Single-print tail at a session extreme | None quantified | candles rejection shape + volume_profile REVERSAL; needs new data: single-print count (derivable) |
| 5 | Open-drive continuation | Dalton (B); Gao et al. 2018, Baltussen et al. 2021 (A, context) | Opening type | Open outside prior value, no return through the open | A for first-half-hour momentum in SPY, conditional on negative gamma; weak in commodities | cumulative_delta TRENDING + svi TRENDING; options MOMENTUM |
| 6 | Open-test-drive or open-rejection-reverse | Dalton (B) | Opening type | Early probe of a reference fails, price drives back through the open | None quantified | liquidity ABSORPTION_WALL or large_trades ABSORBED + cumulative_delta DIVERGENT |
| 7 | Overnight inventory correction | Dalton (B); Boyarchenko et al. (A, context) | Inventory | Overnight trade entirely above or below prior settlement | A on ES for overnight reversal after selloffs, not tradeable after costs | needs new data: overnight inventory share (derivable) + svi ABSORBING |
| 8 | 80% rule: value-area traversal | Dalton (B); numeric claims D | Value | Open outside prior value, two 30-min periods back inside | No audited statistic | volume_profile REVERSAL or BALANCE; options MEAN_REVERSION |
| 9 | Narrow IB break, shallow retest holds | TradingStats (C); Crabel (B) | Range break | IB under 0.5x ATR, retest before 1.2x extension | Descriptive ES, NQ; no control | needs new data: IB width vs ATR (derivable) + cumulative_delta TRENDING |
| 10 | Balance breakout with value migration | Dalton (B) | Range break | Developing value moves outside prior balance | None quantified; CONTRADICTED by our M5 | volume_profile CONTINUATION + liquidity BREAKOUT; options MOMENTUM |
| 11 | Gap context: large-gap drive versus small-gap fill | TradingStats (C); Dalton (B) | Opening type | Gap size relative to ATR, first 30 min | Descriptive ES, NQ; the touch-frequency flaw applies | needs new data: gap vs ATR (derivable) + cumulative_delta |
| 12 | Absorption or iceberg with the trend at a pullback end | Jigsaw (B); Zotikov and Antonov 2021 (A, detection only) | Absorption | Higher-timeframe trend, pullback into a level, passive refill | Anecdotal; M3 says absorption alone is noise | liquidity ABSORPTION_WALL + candles 4h relation trending or svi DRIFT |
| 13 | Failed absorption: trade the break through the wall | Jigsaw (B); Axia (B) | Absorption | Wall gives way as opposing market orders arrive in size | Anecdotal; M4 conflict | liquidity ABSORPTION_WALL then BREAKOUT + large_trades CONTINUATION |
| 14 | Unrewarded aggression fade (effort without result) | Cont, Kukanov and Stoikov 2014 (A, mechanism); setup C | Absorption | Heavy one-sided delta, price flat | Mechanism A (NYSE); setup untested | cumulative_delta UNREWARDED + svi ABSORBING |
| 15 | Delta divergence at a new extreme | Valtos (C); Bookmap (C) | Divergence | New high on a weaker delta high, at a reference | None; M1 conflict | cumulative_delta DIVERGENT + candles rejection shape |
| 16 | Persistent flow as a 1h direction filter | Chordia and Subrahmanyam 2004; Toth et al. 2015 (A) | Metaorder | 1h delta and svi agree | A on NYSE and LSE for persistence; returns contemporaneous; fits M1 | cumulative_delta 1h TRENDING + svi TRENDING or DRIFT |
| 17 | Post-metaorder relaxation: partial give-back after flow stops | Toth et al. 2015; Zarinelli et al. 2015 (A) | Metaorder | Sustained one-sided flow ends | A on equities; metaorders unobservable to us | svi TRENDING then NEUTRAL + cumulative_delta BALANCED |
| 18 | Round-number stop cascade: trade with the break | Osler 2005 (A, FX); Fett and McPhail 2017 (A, CFTC) | Stop cascade | Price trades a few ticks through a round number | A in FX 1996 to 1998; CFTC confirms stops add flow with the move on ES | liquidity BREAKOUT + large_trades CONTINUATION; needs new data: round-number grid |
| 19 | Round-number first-touch fade | Osler 2003 (A, FX); Kavajecz and Odders-White 2004 (A) | Take-profit | First approach to a round number | A in FX; NYSE depth peaks | liquidity ABSORPTION_WALL + cumulative_delta UNREWARDED |
| 20 | Failed velocity burst (stop run) reverses | SEC 2010, Brunnermeier and Pedersen 2005 (A, mechanism); setup C | Predatory | 1 to 3 minute burst through a level that stalls | Mechanism documented; no return study | candles long-wick bar + large_trades ABSORBED; needs new data: cancel bursts |
| 21 | Gamma-conditional momentum into the close | Baltussen et al. 2021 (A) | Intraday momentum | Negative dealer gamma, rest-of-day move | A on ES 1996 to 2020, OOS R-squared 2.9% pooled equity; commodities 0.07% | options MOMENTUM + cumulative_delta TRENDING (day) |
| 22 | Positive-gamma short-horizon reversal | Baule, Schlie and Zhou 2025 (A) | Intraday reversal | Positive dealer gamma, 15-min move into a value edge | A on US stocks, not futures | options MEAN_REVERSION + svi CHOPPY + volume_profile BALANCE |
| 23 | Volatility-scaled breakout from the open (noise area, ORB) | Zarattini, Aziz and Barbon 2024 (B); Crabel (B); refuted in part by Holmberg et al. 2013 (A) | Range break | Price leaves open plus a volatility band | In-sample SPY; Crabel gross, decaying; crude ORB not robust | needs new data: time-of-day noise band (derivable) + svi TRENDING |
| 24 | Spoof filter: a displayed wall that never trades is not a level | CFTC 2020 JPMorgan order (A, existence) | Predatory (veto) | Wall pulled as price approaches | Enforcement record in COMEX gold; no return study | liquidity TWO_SIDED; needs new data: per-level add and cancel counts |

Grades by setup: A 7 (16, 17, 18, 19, 21, 22, 24), B 11 (1, 3, 4, 5, 6, 7, 8, 10, 12, 13, 23), C 6 (2, 9, 11, 14, 15, 20).

## 2. Setups

Each entry pairs two readings from different kinds of evidence (auction structure, flow, book, options), as step 2 of the operator's frame asks. Options regime is context, not one of the two readings, unless the entry says otherwise.

### 1. Failed break of balance, faded

- **Source and grade:** Dalton, *Mind Over Markets* and *Markets in Profile* (B): "look above and fail" and "look below and fail", a failed auction outside balance that then targets the other side of balance. Mechanism: Osler 2003 (*J. Finance*) and Osler 2005 (*J. Int. Money Finance*) (A, FX): take-profit orders cluster at round numbers, stop-losses cluster just beyond them. CME Stop Spike Logic and Velocity Logic exist because triggered stops overshoot.
- **Mechanism:** the break triggers stops and breakout entries beyond the edge. If no initiative flow follows, those new positions are trapped and become the flow that carries price back through the range.
- **Context:** balance. Prior volume_profile BALANCE, svi CHOPPY or NEUTRAL, options MEAN_REVERSION (positive dealer gamma).
- **Location:** balance-area high or low, prior value-area high or low, prior-day high or low, IB extreme.
- **Two agreeing readings:** volume_profile REVERSAL, price back inside prior value (auction) and cumulative_delta DIVERGENT or UNREWARDED at the break extreme: aggression beyond the edge that didn't move price (flow). large_trades ABSORBED at the extreme is a third, optional reading.
- **Trigger:** a 5-minute bar closes back inside after trading beyond the edge, and the first retest of the edge from inside fails to close outside.
- **Side and invalidation:** fade the break. Stop beyond the failed extreme; first target the POC, second the far edge.
- **Timing:** no source names a window. Name the buckets before measuring: first hour of the cash session, midday, final hour. Osler's cascade effects last hours, not days.
- **Evidence:** no futures return study. Our M5 is the only measurement, and it favours this side. No published out-of-sample test.
- **Mapping:** available now, except multi-day balance edges (needs new data: multi-day balance high and low, derivable from stored profiles).
- **Caution:** Osler found that the reaction to stop cascades is larger and lasts longer than the reaction to take-profits. When a break does find follow-through, the fade loses on the fat side, so the stop sits beyond the failed extreme, never inside a buffer.

### 2. Failed IB break rotates back inside

- **Source and grade:** TradingStats.net IB study (C): ES and NQ, 2015 to 2025, 5,519 days, IB 09:30 to 10:30 ET. When the C period fails to close beyond the IB after a break, 37.9% of days close inside the IB. Dalton (B): failed IB extension marks a responsive market.
- **Mechanism:** setup 1 at intraday scale. The other-timeframe participant who would extend the range didn't appear.
- **Context:** normal or neutral day. Firich (2012) put neutral days at 30.2% and normal-variation days at 22.4% of ES days.
- **Location:** IB high or low.
- **Two agreeing readings:** price back inside the IB (auction) and cumulative_delta 5m DIVERGENT or large_trades ABSORBED at the break extreme (flow).
- **Trigger:** the C period closes back inside the IB.
- **Side and invalidation:** fade toward the IB midpoint, then the other extreme. Invalid on a new extreme beyond the break.
- **Timing:** 10:30 to 11:30 ET for ES and NQ. GC needs its own IB definition from its cash open.
- **Evidence:** descriptive, in-sample, no costs, no control. "Closes inside the IB" is a frequency, not the move from entry. No out-of-sample test.
- **Mapping:** needs new data: IB high, low and C-period close (derivable from 1-minute bars and session boundaries).
- **Caution:** the IB breaks on 97.8% (ES) and 96.2% (NQ) of days, so a break is not an event; the failure is. Double-break days are 28.7% of ES days, and a failed break that becomes a break on the other side is the target, not the risk.

### 3. Poor high or low gets revisited, and breaks on the revisit

- **Source and grade:** Dalton (B): a poor high or low has little or no excess (fewer than two TPOs of single prints, flat or lined-up TPOs at the extreme). The auction is unfinished, so price tends to revisit, and a revisit tends to break. Valtos (C) calls this an unfinished auction.
- **Mechanism:** an extreme made by short covering or thin participation has no responsive seller or buyer defending it.
- **Context:** any; clearest after a balance day.
- **Location:** the prior session's poor extreme.
- **Two agreeing readings:** a poor-extreme flag (auction) and, on the approach, cumulative_delta TRENDING toward the level with no liquidity ABSORPTION_WALL at it (flow and book: nobody defends it).
- **Trigger:** a trade through the poor extreme with liquidity BREAKOUT or large_trades CONTINUATION.
- **Side and invalidation:** with the break. Invalid on a close back inside the prior range.
- **Timing:** Dalton's revisit is the next session or two; no finer window is published.
- **Evidence:** none quantified. The revisit rate is a touch frequency (section 5).
- **Mapping:** needs new data: poor-extreme flag (derivable: number of 30-minute periods reaching within one tick of the extreme, and single-print length there, from 1-minute bars).
- **Caution:** "revisit" and "break on revisit" are two claims, and only the second is a trade. Setup 1 is its opposite at the same level; the flow reading decides which applies.

### 4. Excess tail rejects; fade the retest

- **Source and grade:** Dalton (B): excess, a tail of two or more single prints at a session extreme, marks the end of an auction where the other timeframe responded.
- **Mechanism:** a responsive participant large enough to reverse the move was present at the tail.
- **Context:** a completed move into a reference; options MEAN_REVERSION helps.
- **Location:** the tail of the current or prior session.
- **Two agreeing readings:** candles rejection shape on the 30-minute bar at the extreme, with volume_profile REVERSAL (auction) and cumulative_delta DIVERGENT or large_trades ABSORBED inside the tail (flow).
- **Trigger:** the first retest of the tail from inside that fails to trade beyond its extreme.
- **Side and invalidation:** fade toward value. Invalid on a trade beyond the tail.
- **Timing:** none published.
- **Evidence:** none quantified.
- **Mapping:** candles and volume_profile now; needs new data: single-print tail length (derivable).
- **Caution:** M3 applies to the flow half: most absorption resolves to nothing, so the tail has to carry the setup and the flow reading only confirms it.

### 5. Open-drive continuation

- **Source and grade:** Dalton (B): open-drive is the most confident opening type; price leaves the open and doesn't return through it. Context: Gao, Han, Li and Zhou 2018 (*JFE*, A): SPY 1993 to 2013, the first half-hour return predicts the last half hour, more so on volatile, high-volume and news days. Baltussen, Da, Lammers and Martens 2021 (*JFE*, A): on the S&P, the rest-of-day return predicts the last half hour with beta 6.63 (t 4.78) when dealer net gamma is negative and 0.82 (t 1.03, not significant) when it isn't.
- **Mechanism:** an other-timeframe participant opens the session with size; when dealers are short gamma, their hedging adds to the move.
- **Context:** open outside prior value or range; options MOMENTUM (negative net gamma); news days.
- **Location:** the open.
- **Two agreeing readings:** an open outside prior value with no trade back through the open (auction) and cumulative_delta TRENDING with svi TRENDING in the first 15 to 30 minutes (flow).
- **Trigger:** the first pullback that holds above the open or the opening-range high.
- **Side and invalidation:** with the drive. Invalid on a trade back through the open.
- **Timing:** entry in the first 30 to 60 minutes of the cash session; the documented effect runs into the last half hour.
- **Evidence:** A for time-of-day momentum in SPY and pooled equity futures (Baltussen pooled equity out-of-sample R-squared 2.88%), weak in commodities (pooled out-of-sample R-squared 0.07%). Mesfin 2026 (arXiv 2605.04004, not peer-reviewed): MNQ, 947 days 2021 to 2025, walk-forward; none of 14 OHLCV intraday momentum families passed, and 11 failed because the gross edge (0.07 to 1.50 points) sat below a 2.0-point friction floor. Dalton gives no statistics.
- **Mapping:** available now.
- **Conflict:** M2. Going with the last hour paid on discovery dates only.
- **Caution:** the effect is gamma-conditional, and in GC the Rithmic-path options regime is the only way to condition on it.

### 6. Open-test-drive or open-rejection-reverse

- **Source and grade:** Dalton (B). Open-test-drive: price tests beyond a reference, fails, then reverses and drives. Open-rejection-reverse: price moves one way from the open, meets opposing activity, and reverses through the open.
- **Mechanism:** the test clears resting orders at the reference, and the lack of follow-through shows there is no business there.
- **Context:** a reference close to the open.
- **Location:** prior-day or overnight high or low, prior value-area edge.
- **Two agreeing readings:** liquidity ABSORPTION_WALL or large_trades ABSORBED at the test extreme (book and flow) and a trade back through the open (auction).
- **Trigger:** the trade back through the opening price.
- **Side and invalidation:** in the drive direction. Invalid on a new extreme beyond the test.
- **Timing:** first 30 minutes of the cash session.
- **Evidence:** none quantified.
- **Mapping:** available now; overnight high and low are derivable from session boundaries.
- **Caution:** this is setup 1 compressed into the open, so M5 is indirect support for it.

### 7. Overnight inventory correction

- **Source and grade:** Dalton (B): overnight inventory is measured against the prior cash-session settlement; when it is "100% short, the odds favor a counter auction or correction". Context: Boyarchenko, Larsen and Whelan, FRBNY Staff Report 917 (A): ES 1998 to 2020; selloffs at the US close are followed by strong overnight reversals and rallies by modest ones, which the authors tie to dealer inventory.
- **Mechanism:** overnight traders who are all on one side have to flatten into the cash open, and dealers who absorbed the close's imbalance lean against it.
- **Context:** overnight trade entirely above or below the prior settlement.
- **Location:** the cash open.
- **Two agreeing readings:** overnight inventory 100% one-sided (auction) and early-session svi ABSORBING or cumulative_delta DIVERGENT against the inventory (flow).
- **Trigger:** the first 15-minute bar of the cash session that closes against the inventory.
- **Side and invalidation:** against the inventory, targeting a partial retrace toward the prior settlement. Invalid on a new overnight extreme in the inventory direction.
- **Timing:** first hour of the cash session.
- **Evidence:** Dalton gives no statistics. The A evidence is on another horizon: the 02:00 to 03:00 ET drift has a Sharpe ratio of 1.1 before costs and -0.5 after the spread. It supports the direction of the mechanism, not this trade.
- **Mapping:** needs new data: overnight inventory share (derivable: the fraction of overnight minutes trading above or below the prior settlement).
- **Caution:** GC trades nearly 23 hours with a full London session, so its "overnight" holds real price discovery, not thin inventory. The rule may not transfer.

### 8. The 80% rule: value-area traversal

- **Source and grade:** Dalton (B), from Dalton Capital's Profile Reports of 1987 to 1991: open outside prior value, re-enter, hold for two consecutive 30-minute periods, and the chance of traversing the value area is said to be 80%. Dalton's own "The Perils of Probability" warns against probability formulas and gives no statistic. The circulated percentages are D (section 4).
- **Mechanism:** re-entry after an open outside value says the open was rejected, and value is where two-sided trade happens.
- **Context:** open outside prior value; volume_profile BALANCE; options MEAN_REVERSION.
- **Location:** prior value-area high or low.
- **Two agreeing readings:** two 30-minute closes inside prior value (auction) and cumulative_delta on the re-entry DIVERGENT from the open's direction, or svi NEUTRAL (flow).
- **Trigger:** the second 30-minute close inside value.
- **Side and invalidation:** toward the far edge. Invalid on a 30-minute close back outside the entry edge.
- **Timing:** the first 90 minutes (the two periods), then the midday rotation.
- **Evidence:** none audited.
- **Mapping:** available now.
- **Caution:** a touch rule. The only question that matters is whether the far edge is reached more often than a stop at the same distance on the other side.

### 9. Narrow IB break with a shallow retest

- **Source and grade:** TradingStats (C), ES and NQ 2015 to 2025. An IB narrower than 0.5x the 14-day ATR breaks on 98.7% of days with a median extension of 74.8%; one wider than 1.5x breaks on 66.7% with 22.3%. Retest study, February 2014 to May 2026, about 3,000 break days each: retest continuation is 73% after a narrow IB and 54% after a wide one, 62% after a fast extension and 42% after a slow one, 58% from 10:30 to 12:00 and 23% from 14:00 to 16:00. At 1.2x extension, retests continue 52%, reverse 22% and run away 26%; at 1.4x, 26%, 27% and 47%. The crossover sits near 1.4x in NQ and 1.5x in ES. Crabel (B): narrow-range days precede range expansion.
- **Mechanism:** compression, then expansion; a narrow IB means the other timeframe hasn't acted yet.
- **Context:** IB narrow against ATR; options MOMENTUM helps.
- **Location:** the broken IB edge.
- **Two agreeing readings:** narrow IB (auction) and cumulative_delta TRENDING with svi TRENDING at the break (flow).
- **Trigger:** the first retest of the broken edge that holds, if the extension before the retest is under about 1.2x IB.
- **Side and invalidation:** with the break. Invalid on a close back inside the IB.
- **Timing:** 10:30 to 12:00 ET. Skip afternoon retests.
- **Evidence:** descriptive, in-sample, no costs, no control. "Fast" and "narrow" partly define the outcome they predict.
- **Mapping:** needs new data: IB width over ATR, and extension multiple at the retest (derivable).
- **Caution:** "continues" has no distance attached, so nothing here sizes a trade.

### 10. Balance breakout with value migration (break-and-accept, continuation)

- **Source and grade:** Dalton (B): acceptance outside balance shows as time and volume building beyond the edge while developing value moves out.
- **Mechanism:** the other timeframe has repriced and responsive participants are absent.
- **Context:** multi-day balance; options MOMENTUM; svi TRENDING.
- **Location:** the balance edge.
- **Two agreeing readings:** volume_profile CONTINUATION with the developing POC outside prior balance (auction) and liquidity BREAKOUT or CONTINUATION with cumulative_delta TRENDING (book and flow).
- **Trigger:** the first pullback to the broken edge that holds after the developing POC has moved out.
- **Side and invalidation:** with the break. Invalid when the developing POC moves back inside.
- **Timing:** none published.
- **Evidence:** none quantified.
- **Mapping:** available now.
- **Conflict:** M5 contradicts it directly: our break-and-accept confirmation beat its control only when faded. Kurth et al. (2026) add that short-term continuation survived after 2009 only on large-tick contracts, and ES is the most likely of our three to qualify.
- **Caution:** keep this as the control arm for setup 1, not as a trade.

### 11. Gap context: large-gap drive versus small-gap fill

- **Source and grade:** TradingStats gap study (C): gaps under 0.3x ATR fill 78% of the time, gaps over 1.2x ATR fill 8%. Dalton (B): an open outside the prior range is a high-confidence imbalance; one inside it signals balance.
- **Mechanism:** small gaps are noise inside the prior auction; large gaps are repricing.
- **Context and location:** the open, relative to the prior close.
- **Two agreeing readings:** gap size against ATR (auction) and first 30-minute cumulative_delta (flow). A large gap with delta TRENDING in the gap direction is setup 5, not a fade. A small gap with delta BALANCED or DIVERGENT is a fade toward the prior close.
- **Trigger:** for the fade, the first 5-minute close back toward the prior close after the opening range forms.
- **Side and invalidation:** for the fade, invalid beyond the opening-range extreme.
- **Timing:** first 60 minutes.
- **Evidence:** descriptive, ES and NQ, no control. A small gap fills often because it is small.
- **Mapping:** needs new data: gap over ATR (derivable; the plan must name the reference, cash close or settlement).
- **Caution:** GC trades nearly 23 hours and has almost no gap outside weekends, so for GC this setup either uses the cash-session close or is dropped.

### 12. Absorption or iceberg with the trend, at the end of a pullback

- **Source and grade:** Jigsaw Trading, Peter Davies, Lesson 11 (B): fade absorption only with "1 or 2 other reasons"; "icebergs against a trend fairly insignificant but icebergs with a trend, ending a pullback more significant"; "don't try to trade reversals"; enter on confirmation and give up a few ticks. Axia Futures (B): absorption levels that ratchet with initiative, then an impulse break. Zotikov and Antonov 2021 (*Quantitative Finance*, A): CME iceberg detection from the mismatch between resting size and trade summaries (native) and from limit orders arriving right after a trade (synthetic); detection only, no returns claim.
- **Mechanism:** a passive participant with a large order in the higher-timeframe direction buys the pullback, and the refills end it.
- **Context:** higher-timeframe trend: candles 4h-versus-30m relation trending in the trade direction, or svi DRIFT or TRENDING over the hour.
- **Location:** a pullback into a reference: prior value-area edge, developing POC, IB edge.
- **Two agreeing readings:** liquidity ABSORPTION_WALL or refill at the level (book) and the higher-timeframe trend state (price structure).
- **Trigger:** a 1-minute close beyond the absorption bar's extreme in the trend direction.
- **Side and invalidation:** with the trend. Invalid on a trade through the absorbed price with opposing size.
- **Timing:** none published; Jigsaw's examples are cash-session.
- **Evidence:** anecdotal. M3 says 4 in 5 absorption events resolve to nothing within 5 minutes, which is why this setup conditions on trend and location.
- **Mapping:** available now.
- **Caution:** test the conditioned subset against unconditioned absorption at the same locations, and against the trend filter alone. The trend filter may explain everything.

### 13. Failed absorption: trade the break through the wall

- **Source and grade:** Jigsaw, Lesson 11 (B): trade against absorption that fails to hold when opposing market orders arrive in size; watch for pulling on one side and stacking on the other. Axia Futures (B): a "personality shift" before a breakout, where passive bid holders turn into initiative buyers, the bid reloads, and price "flicks"; "light size = lack of initiative".
- **Mechanism:** once the passive seller is done or pulls, the absorbed buyers face a thin book and the stops above it.
- **Context:** price pressing a known wall repeatedly.
- **Location:** a level where liquidity reported ABSORPTION_WALL.
- **Two agreeing readings:** liquidity ABSORPTION_WALL followed by BREAKOUT (book) and cumulative_delta TRENDING into the wall with large_trades CONTINUATION through it (flow).
- **Trigger:** trades through the wall price after its displayed size is gone.
- **Side and invalidation:** with the break. Invalid on a trade back through the wall price.
- **Timing:** none published.
- **Evidence:** anecdotal.
- **Mapping:** available now.
- **Conflict:** M4. Large prints with follow-through have no edge at a realistic entry, and this setup enters after the break, where M4 says the edge is gone.
- **Caution:** setups 12 and 13 are the two outcomes of one event. Measure them together: at an ABSORPTION_WALL, does the hold or the break pay, and does trend decide which?

### 14. Unrewarded aggression fade (effort without result)

- **Source and grade:** mechanism from Cont, Kukanov and Stoikov 2014 (*J. Financial Econometrics* 12(1), A): NYSE TAQ, 50 US stocks; over short intervals, price change is linear in order-flow imbalance with a slope inversely proportional to depth. The setup is mine (C). Van Kervel and Menkveld 2019 (*J. Finance*, A, Swedish stocks): HFTs first lean against a large institutional order, then trade with it once it looks informed.
- **Mechanism:** if imbalance is large and price doesn't move, effective depth is large, so a hidden or refilling passive participant is absorbing it. Van Kervel and Menkveld suggest that fast traders may soon join the passive side.
- **Context:** balance, or the end of an extended move; options MEAN_REVERSION.
- **Location:** a reference or the session extreme.
- **Two agreeing readings:** cumulative_delta UNREWARDED (flow) and liquidity ABSORPTION_WALL at the same price (book). svi ABSORBING is a check, not a third vote.
- **Trigger:** price leaves the level in the passive side's direction by more than the absorption bar's range.
- **Side and invalidation:** with the passive side. Invalid on a trade through the absorbed level.
- **Timing:** none published.
- **Evidence:** mechanism A on equities; setup untested. Ready and Ready (2019, A) give a gold baseline: 1-minute GC returns regressed on 1-minute signed dollar imbalance, January 2007 to April 2014, 07:30 to 16:00 NY, coefficient 0.0022% per $1 million (t 99.8), R-squared 0.305. A flow-price mismatch in GC is measurable against that.
- **Mapping:** available now.
- **Conflict:** M3.
- **Caution:** the depth slope moves with time of day; Ready and Ready find gold's impact lowest just before the 13:30 ET settlement. "Unrewarded" needs a time-of-day baseline or it will flag every settlement window.

### 15. Delta divergence at a new extreme

- **Source and grade:** Valtos, orderflows.com (C): a new high on a weaker cumulative-delta high or on negative delta, and "exhaustion prints". Bookmap (C) uses the same idea.
- **Mechanism:** fewer aggressive buyers made the new high, so it runs on short covering or a thin book.
- **Context:** an extended move; options MEAN_REVERSION.
- **Location:** a reference level.
- **Two agreeing readings:** cumulative_delta DIVERGENT (flow) and a candles rejection shape on the 30-minute bar (price structure).
- **Trigger:** the first 5-minute close back below the prior high.
- **Side and invalidation:** fade. Invalid on a new extreme with delta confirming.
- **Timing:** none published.
- **Evidence:** none for the setup. Chordia and Subrahmanyam 2004 (*JFE* 72, A, NYSE): lagged imbalance's positive relation with returns disappears, or turns negative, once current imbalance is in the regression. That's weak support for fading past flow and a strong warning that delta's information is contemporaneous.
- **Mapping:** available now.
- **Conflict:** M1.
- **Caution:** a divergence is defined against an earlier extreme picked after the fact. The plan has to fix the lookback before measuring.

### 16. Persistent flow as a 1-hour direction filter

- **Source and grade:** Chordia and Subrahmanyam 2004 (A): NYSE; imbalances are autocorrelated because large traders split orders, and imbalance-based strategies earn moderate returns. Tóth, Palit, Lillo and Farmer 2015 (*J. Economic Dynamics and Control* 51, A): LSE; order-sign autocorrelation lasts tens of thousands of orders and, on horizons under a few hours, comes from order splitting rather than herding. Takahashi (arXiv 2508.06788, working paper, A): E-mini at 1-second resolution; return and flow shocks dissipate within about one second.
- **Mechanism:** a metaorder being worked keeps adding same-signed flow for hours. Its price effect arrives with the flow, but its persistence says more flow is coming.
- **Context:** any; clearest with options MOMENTUM.
- **Location:** none. This is a filter for the side of a location setup (1, 9, 12).
- **Two agreeing readings:** cumulative_delta 1h TRENDING (flow) and the candles 4h-versus-30m relation in the same direction (price structure).
- **Trigger:** none of its own; it gates another setup's trigger.
- **Side and invalidation:** with the 1-hour flow. Invalid when 1-hour delta flips.
- **Timing:** the persistence studies cover minutes to hours; no intraday window.
- **Evidence:** A for persistence (NYSE, LSE); price impact is contemporaneous (Cont et al., Takahashi). No futures out-of-sample test of the filter.
- **Mapping:** available now.
- **Fit with our data:** this is the academic result that matches M1. Delta starting to carry information near 1 hour is what persistence from order splitting would look like.
- **Caution:** M2 says no single state predicts at 1 hour out of sample. Test this as a filter that raises another setup's hit rate, never as a signal of its own.

### 17. Post-metaorder relaxation: partial give-back after the flow stops

- **Source and grade:** Tóth et al. 2015 (A) and the studies it reviews: Moro et al. 2009, Zarinelli et al. 2015, Bershova and Rakhlin 2013 (A, equities). Metaorder impact grows roughly with the square root of size and relaxes to about two-thirds of its peak after the order completes. Baule, Schlie and Zhou 2025 (CESA working paper 14, A): US stocks; intraday return autocorrelation is mostly negative, with the strongest reversal at 15 minutes.
- **Mechanism:** the temporary part of the impact fades once the metaorder stops.
- **Context:** a sustained one-sided flow episode that ends; options MEAN_REVERSION.
- **Location:** the episode extreme.
- **Two agreeing readings:** svi moving from TRENDING to NEUTRAL or CHOPPY (flow) and price failing to extend: a lower high on 5 minutes, or developing value that stops migrating (auction).
- **Trigger:** the first lower high after a buying episode (mirror for selling) once svi has left TRENDING.
- **Side and invalidation:** fade the episode; target about one-third of its move. Invalid on a new extreme with svi TRENDING again.
- **Timing:** 15 to 60 minutes after the episode ends.
- **Evidence:** A on equities with identified metaorders. We see anonymous flow, so the episode is a proxy. No futures test.
- **Mapping:** available now; needs new data: an episode definition (start, end, net signed volume), derivable from 1-minute bars.
- **Caution:** the two-thirds figure averages completed metaorders the studies could identify. A proxy episode mixes many participants and will relax less cleanly.

### 18. Round-number stop cascade: trade with the break

- **Source and grade:** Osler 2005 (NY Fed Staff Report 150; *J. Int. Money Finance*, A): DEM, JPY and GBP minute quotes in New York hours, January 1996 to April 1998, bootstrap tests. Trends are unusually fast when rates reach stop clusters; the reaction to stops is larger and lasts longer than the reaction to take-profits; effects are significant for hours but not days; stops are sometimes run in waves. Fett and McPhail 2017 (CFTC Office of the Chief Economist, A): ES, 10-year note and WTI, 2014 to 2016, CME audit trail. Stop orders are 0.3% to 2% of volume (about 0.9% in ES), their executions rise with the daily range, and they "provide significant liquidity in the direction of the move".
- **Mechanism:** buy stops sit just above round numbers. A trade through triggers them, their market orders lift the offer, and the next cluster is closer.
- **Context:** options MOMENTUM; svi TRENDING.
- **Location:** round numbers. My grid, not measured: GC $10 and $50 multiples, ES 25 and 50 points, NQ 100 points.
- **Two agreeing readings:** price trading a few ticks through the round number (location) and liquidity BREAKOUT with large_trades CONTINUATION (book and flow).
- **Trigger:** a trade at the round number plus two ticks, outside the take-profit cluster.
- **Side and invalidation:** with the break. Invalid on a trade back through the round number.
- **Timing:** Fett and McPhail find the share of stop orders among new orders peaks right after the close, so clusters should be densest into the next open. Name buckets: overnight and first hour of the cash session.
- **Evidence:** A in FX from 1996 to 1998, before HFT; the CFTC paper confirms the direction of stop flow on ES but has no return test. No gold test.
- **Mapping:** needs new data: a round-number grid per product (configuration, not market data). Resting stops are invisible; the CFTC paper notes they aren't in the book.
- **Conflict:** M4.
- **Caution:** CME Velocity Logic pauses the market if price moves too far within 1 second (regular hours) or 2 seconds (overnight), so a cascade can halt in a reserved state and reopen somewhere else.

### 19. Round-number first-touch fade

- **Source and grade:** Osler 2003 (*J. Finance*; NY Fed Staff Report 125, A, FX): take-profit orders cluster at round numbers, and trends reverse there more often. Osler 2000 (FRBNY *Economic Policy Review* 6(2), A): published support and resistance levels from six firms predicted intraday trend interruptions in FX, with power varying by firm and currency. Kavajecz and Odders-White 2004 (*RFS* 17(4), A, NYSE): support and resistance coincide with peaks in limit-order-book depth.
- **Mechanism:** take-profits and resting limit orders at the round number meet the first approach.
- **Context:** options MEAN_REVERSION; svi not TRENDING.
- **Location:** a round number, first approach of the session.
- **Two agreeing readings:** liquidity ABSORPTION_WALL at the number (book) and cumulative_delta UNREWARDED on the approach (flow).
- **Trigger:** the first 1-minute close back away from the number after a touch.
- **Side and invalidation:** fade. Invalid on a trade two ticks through, where setup 18 takes over.
- **Timing:** none published.
- **Evidence:** A in FX and on NYSE; no futures test.
- **Mapping:** needs new data: round-number grid.
- **Caution:** setups 18 and 19 are two sides of one level. The question is which pays in which regime, and Osler says the cascade side is the larger.

### 20. Failed velocity burst reverses (stop run)

- **Source and grade:** SEC Concept Release on Equity Market Structure, January 2010 (A, regulator): momentum ignition is rapid order entry and cancellation, with some trades, meant to trigger other algorithms and start a move; order anticipation trades ahead of a detected large order. Brunnermeier and Pedersen 2005 (*J. Finance* 60(4), A, theory): predators sell alongside a distressed seller, then buy back, so price overshoots. Kirilenko, Kyle, Samadi and Tuzun 2017 (*J. Finance* 72(3), A): E-mini on 6 May 2010 from the CFTC audit trail. The setup is mine (C).
- **Mechanism:** a burst through a stop level, engineered or forced, overshoots. When the igniter or predator covers, price comes back.
- **Context:** a thin book (overnight, or just before news); options MEAN_REVERSION.
- **Location:** just beyond a reference with stops behind it (setup 18's level).
- **Two agreeing readings:** a 1-minute bar with a range several times its time-of-day norm and a long wick back (price structure) and large_trades ABSORBED or cumulative_delta BALANCED within the next 5 minutes (flow).
- **Trigger:** a 1-minute close back inside the reference.
- **Side and invalidation:** fade. Invalid on a new extreme beyond the burst.
- **Timing:** overnight and around scheduled releases; name the buckets before measuring.
- **Evidence:** the mechanism is documented by regulators and in theory; I found no return study.
- **Mapping:** needs new data: per-second message and cancel counts (derivable from book events only if the full MBO stream is stored; I didn't check).
- **Caution:** setups 18 and 20 read the same event at different moments. What separates them is whether flow follows within minutes.

### 21. Gamma-conditional momentum into the close

- **Source and grade:** Baltussen, Da, Lammers and Martens 2021 (*JFE* 142, A): over 60 futures, 1974 to 2020, tick data; gold is COMEX GC, 08:20 to 13:30 ET, 1984 to 2020. The rest-of-day return predicts the last half hour. Pooled equity: beta 4.18 (t 7.29), R-squared 2.45%, out-of-sample R-squared 2.88%. Pooled commodities: beta 1.21 (t 3.63), R-squared 0.15%, out-of-sample 0.07%. S&P by net gamma: 6.63 (t 4.78) when negative, 0.82 (t 1.03) otherwise. The effect reverses over the next days; leveraged-ETF rebalancing adds power, and Todorov (2019) finds leveraged-ETF effects in gold. No transaction costs.
- **Mechanism:** short-gamma dealers and leveraged ETFs rebalance in the direction of the day's move near the close.
- **Context:** options MOMENTUM is the gate.
- **Location:** time, not price.
- **Two agreeing readings:** options MOMENTUM (options) and the day's cumulative_delta TRENDING in the direction of the day's return (flow).
- **Trigger:** time: 15:30 ET for ES and NQ; 13:00 ET for GC, ahead of the 13:30 settlement.
- **Side and invalidation:** with the day; exit at the close or settlement.
- **Timing:** last half hour only.
- **Evidence:** A, with out-of-sample R-squared on pooled equity futures. Commodities at 0.07% out of sample is close to nothing, so GC is weak. A blog retest (C) found the effect flat on SPX from 2022 to 2026; the QuantSeeker retest is paywalled and I didn't read it.
- **Mapping:** available now.
- **Caution:** Ready and Ready (A) find gold's volume highest and price impact lowest just before settlement, so the flow reading is least informative exactly here. For GC, only the negative-gamma subset is worth testing.

### 22. Positive-gamma short-horizon reversal

- **Source and grade:** Baule, Schlie and Zhou 2025 (CESA working paper 14, A): US stocks; intraday autocorrelation is mostly negative with the strongest reversal at 15 minutes; sub-minute continuation appears in large stocks, under stress and in the first half hour; autocorrelation is lower when option market makers are long gamma.
- **Mechanism:** long-gamma dealers sell rallies and buy dips to stay hedged, which damps moves.
- **Context:** options MEAN_REVERSION; not the first 30 minutes; not a stress day.
- **Location:** the developing value-area edge, or a call or put wall.
- **Two agreeing readings:** options MEAN_REVERSION (options) and svi CHOPPY with volume_profile BALANCE (flow and auction).
- **Trigger:** a 15-minute move larger than k times its time-of-day standard deviation into the value edge; enter on the first 1-minute close back.
- **Side and invalidation:** fade. Invalid on a close outside the value edge with svi TRENDING.
- **Timing:** after the first 30 minutes of the cash session.
- **Evidence:** A on US stocks; no futures test. The same paper's continuation findings say where the fade fails: first half hour, stress, negative gamma.
- **Mapping:** available now; k is a plan parameter.
- **Caution:** an autocorrelation is not a trade after costs. The gross move per event has to clear the spread in GC and ES.

### 23. Volatility-scaled breakout from the open (noise area, ORB)

- **Source and grade:** Zarattini, Aziz and Barbon 2024, "Beat the Market" (SSRN 4824172, B: two authors run Concretum, which sells research; Barbon is at St. Gallen). SPY 2007 to early 2024: boundaries at the open plus or minus the 14-day average absolute move from the open at the same time of day; long above, short below; dynamic trailing stops; 19.6% a year net, Sharpe 1.33, in-sample. Crabel (B), "Opening Range Breakout: A Century of Evidence" (his Substack): 84 futures, daily data from January 1923 to July 2025; stops at 0.8 times the 10-day range from the open, no stop-loss, exit at the next open; Sharpe 1.40 over the whole period, falling by decade to 0.91 in the 2010s; gross of commission and slippage. Holmberg, Lönnbark and Lundström 2013 (*Finance Research Letters* 10(1), A): ORB on crude oil 1983 to 2011 looks strong on the full sample but isn't robust across sub-periods.
- **Mechanism:** a move beyond the day's expected noise is imbalance, and stops and trend followers extend it.
- **Context:** options MOMENTUM; a narrow prior day (Crabel).
- **Location:** the open plus or minus the noise band.
- **Two agreeing readings:** price beyond the noise band (price and volatility) and svi TRENDING with cumulative_delta TRENDING (flow).
- **Trigger:** a half-hour check beyond the band (Zarattini checks on the half hour).
- **Side and invalidation:** with the break; trailing stop at the band or VWAP; exit at the close.
- **Timing:** the whole cash session, checked every 30 minutes.
- **Evidence:** in-sample on SPY; Crabel gross of costs and decaying; Holmberg not robust. Kurth et al. and Mesfin cut against it on small-tick contracts and on MNQ.
- **Mapping:** needs new data: a time-of-day noise band (derivable from 14 days of 1-minute bars).
- **Caution:** a later retail follow-up optimised the parameters to a Sharpe above 3, a sign of fitting (section 4).

### 24. Spoof filter: a displayed wall that never trades is not a level

- **Source and grade:** CFTC order against JPMorgan, September 2020 (A, regulator): $920.2 million for spoofing precious-metals futures (COMEX gold and silver) and Treasury futures from 2008 to 2016, by layering orders opposite genuine ones and cancelling them fast. Navinder Sarao was convicted in 2015 over E-mini spoofing. Jigsaw (B): watch for pulling on one side and stacking on the other.
- **Mechanism:** size displayed to move other traders and pulled before it trades.
- **Context:** any. It's a veto on the setups that read a wall (1, 12, 13, 19).
- **Location:** large displayed size near price.
- **Two agreeing readings:** liquidity shows a wall (book) and, as price approaches, the wall's price trades little volume while the size is cancelled (book events).
- **Trigger:** none; the veto removes the wall from the other setups' readings.
- **Side and invalidation:** not applicable.
- **Timing:** any.
- **Evidence:** the enforcement record proves the behaviour in COMEX gold; there's no return study.
- **Mapping:** liquidity TWO_SIDED or ABSORPTION_WALL today; needs new data: per-level add and cancel counts and traded volume at the level (derivable from book events only if the full MBO stream is stored; I didn't check).
- **Caution:** a wall that trades and refills is setup 12's reading, the opposite. Only traded volume at the price separates the two.

## 3. The AuclairsDad sequence

**The claim** (anonymous X account, 2026-09-24, on an ES 5-minute chart; text as quoted in the brief, because I couldn't retrieve the post itself): "For me there's 4 different type of Algos. 1) Low or High Delta reading which starts the trend - Delta Algos enter and start the momentum. 2) The momentum algos trigger and join. 3) Once momentum catches on then the Range Break Algo activate. 4) Mean reversion buying where the other 3 algos take profit." A reply added a fifth type, predatory algos that disrupt the sequence so the other four misfire.

**Grade: C, a hypothesis.** The mechanism is coherent, and there is no evidence behind it. As stated it can't be falsified, because "algos" aren't observable in an anonymous tape. It becomes falsifiable once each phase is given a measurable signature, which the table below does.

| Phase | Published support | Published contradiction | Signature in our vocabulary |
|---|---|---|---|
| 1. Delta algos start the move | Order-flow imbalance moves price: Cont, Kukanov and Stoikov 2014 (NYSE); Ready and Ready 2019 (gold, 1-minute R-squared 0.305); Fed FEDS Note of 2025-11-03 (Treasuries, April 2025: a one-sided imbalance of about $2 billion moved price sharply in thin depth, while balanced flow of similar volume didn't). Metaorders begin as bursts and continue (Tóth et al. 2015). | Flow doesn't lead price; it is the price move. Takahashi: E-mini flow and return shocks dissipate within about 1 second. Chordia and Subrahmanyam: lagged imbalance adds nothing once current imbalance is known. Our M1. | cumulative_delta 5m TRENDING with a delta z-score above about 2 against its time-of-day baseline; svi moving from NEUTRAL or CHOPPY to DRIFT; location inside or at the edge of balance. Needs new data: time-of-day delta baseline (derivable). |
| 2. Momentum algos join | The SEC's 2010 taxonomy lists directional strategies, momentum among them; Kirilenko et al. 2017 identify aggressive HFTs in E-mini. Intraday momentum exists under negative dealer gamma (Baltussen et al. 2021, beta 6.63 against 0.82). Baule et al. 2025 find sub-minute continuation in large stocks and in the first half hour. | Kurth et al. 2026: short-term trend following on small-tick futures collapsed after 2009, which the authors link to high-frequency liquidity provision; it survived on large-tick contracts. Mesfin 2026: no OHLCV momentum family cleared costs on MNQ. Baule et al.: the 15-minute reversal dominates, and positive gamma weakens continuation. | svi TRENDING; cumulative_delta 5m to 30m TRENDING, same sign; liquidity CONTINUATION; options MOMENTUM as the regime in which phase 2 should appear at all. Needs new data: rolling autocorrelation of 1-minute returns and trade count per minute (both derivable). |
| 3. Range-break algos activate | Stop cascades: Osler 2005 (FX); Fett and McPhail 2017 (stop executions add flow in the direction of the move and rise with the range, ES, note, WTI); CME Velocity Logic and Stop Spike Logic exist for this. Breakout rules show gross profits: Crabel, Zarattini et al. | Holmberg et al. 2013: crude ORB not robust across sub-periods. Marshall, Cahan and Cahan 2008: none of 7,846 intraday technical rules on E-mini survived a data-snooping correction. Our M4 and M5. | Price crossing a pre-named reference (IB edge, prior high or low, balance edge, round number) with liquidity BREAKOUT, large_trades CONTINUATION and 1-minute range expansion against its time-of-day norm. Needs new data: far-side depth within N ticks before the cross (derivable from book events). |
| 4. Mean reversion where the others take profit | Take-profits cluster at round numbers (Osler 2003); metaorder impact relaxes to about two-thirds of its peak (Tóth, Zarinelli, Bershova and Rakhlin); 15-minute reversal (Baule et al.); intraday momentum reverses over the next days (Baltussen et al.); the close's imbalance reverses overnight (Boyarchenko et al.). TradingStats' IB retests turn from continuation to coin-flip near 1.4x to 1.5x IB. | Nothing says reversion doesn't happen; the problem is where. "Where the others take profit" can't be observed, and Osler finds the cascade reaction larger than the take-profit reaction, so fading early loses on the fat side. | svi from TRENDING to NEUTRAL or ABSORBING; cumulative_delta UNREWARDED or DIVERGENT at the extreme; large_trades ABSORBED; volume_profile REVERSAL; location at a round number or beyond about 1.4x IB; options MEAN_REVERSION. |
| 5. Predatory algos | Momentum ignition and order anticipation (SEC 2010; ESMA and CME treat ignition as manipulation). Back-running: van Kervel and Menkveld 2019 find institutions pay 169% more when HFTs trade with their orders. Predatory trading (Brunnermeier and Pedersen 2005). Spoofing and layering in COMEX gold (CFTC against JPMorgan, 2020) and in E-mini (Sarao). | Kirilenko et al. 2017: the flash crash was set off by a large automated sell program, and HFT behaviour didn't change during it, so predators aren't needed to explain a violent break. | Many adds and cancels at levels near price; displayed size pulled before it trades; a burst of 1 to 3 seconds that reverses within minutes; CME velocity pauses. Needs new data: per-level add and cancel counts and message rates (derivable only if the full MBO stream is stored). |

**Verdict.** Every phase maps onto a documented mechanism, and none of the sources I found tests the four as an ordered sequence. As written, the sequence describes how a trend day looks on a 5-minute chart after the fact. Three problems follow.

1. **Phase 1 is not a lead signal.** Flow is contemporaneous everywhere it has been measured (Cont et al., Chordia and Subrahmanyam, Takahashi, Ready and Ready in gold), and M1 finds the same in our data. The delta burst is the start of the move, and it's only known to have started a trend once phase 2 follows. A trade on phase 1 alone is a trade on noise.
2. **Phase 2 depends on regime.** Continuation is conditional on dealer gamma (Baltussen et al.) and on tick size (Kurth et al.). If the hypothesis is right, the full sequence should show mainly on negative-gamma days, and more in ES than in NQ or GC. That is a prediction our data can check.
3. **There is no base rate.** Any trend day decomposes into start, join, break and give-back in hindsight. The question is how often phase 1 is followed by phase 2, and so on, compared with random times in the same state.

Where it helps is as a vocabulary that ties the setups together. Phase 3 is setups 9, 10, 18 and 23; phase 4 is setups 1, 17 and 19; the predatory type is setups 20 and 24. Our one winner, the faded break-and-accept (M5), is phase 4 arriving at phase 3's location: a range break that found no phase 2 behind it.

**How to test it on our data** (a design for a later plan, not run here):

- Define the events before looking at any number. P1: 5-minute delta z-score above 2 against its time-of-day baseline. P2: svi TRENDING of the same sign within 15 minutes of P1. P3: a trade through a pre-named reference, same sign, within 60 minutes. P4: a retrace of at least one-third of the P1-to-P3 move within 60 minutes after P3.
- Measure P(P2 given P1), P(P3 given P1 and P2) and P(P4 given P3), and the same probabilities at random times matched on the 30-minute slot and on svi state. Also measure P(P3 without P1) to see whether phase 1 matters at all.
- Split by options regime (MOMENTUM against MEAN_REVERSION) and by product, report by the operator's timing buckets, and cluster standard errors by session date.
- Support looks like: P(P3 given P1 and P2) above control mainly under MOMENTUM, and more in ES than in NQ or GC. Refutation looks like: transition rates that match the control.

## 4. Excluded sources (grade D)

| Source | Reason |
|---|---|
| futureshive.com, "70 to 75% win rate" for stacked imbalances with delta divergence | Unaudited performance claim with no sample, market or period. |
| quantvps.com and metrotrade blog claims: 80% rule "67% accuracy", "72% POC revisit 2018 to 2024" | No method, no sample definition, no control; vendor pages. |
| tradethatswing, "opening range breakout up 400% this year" | Unaudited performance claim. |
| TradingView invite-only and closed-source order-flow scripts (for example "StructureX Order Flow System") | Closed source; can't be falsified. |
| LuxAlgo, Tradezella and similar indicator explainers | Definitions without evidence; marketing. |
| SMB Capital tape-reading courses and the "Context + Order Flow = Success" webinar | Course marketing; no published, falsifiable futures method. |
| Valtos and orderflows.com performance and background claims | Not verifiable. The concepts themselves stay at C in setups 3 and 15. |
| Maróy's follow-up to Zarattini et al., parameters optimised to a Sharpe above 3 | In-sample optimisation, a fitting red flag. |
| ICT vocabulary (order blocks, fair-value gaps, "liquidity sweeps", "smart money") | Excluded by the brief; unfalsifiable as practised. Where a term overlaps a real mechanism (a sweep is a stop run), setups 18 and 20 use the A-grade source instead. |

Not excluded, but kept at C: Tom Alexander, *Practical Trading Applications of Market Profile* (2009), a coherent synthesis of Steidlmayer, Jones and Dalton with no statistics; the dev.to "firmtape" SPX retest of intraday momentum, a null result from a blog, used only as a weak hint in setup 21.

## 5. Refutations

| Source (grade) | What it refutes | Market, sample | Setups it hits |
|---|---|---|---|
| Marshall, Cahan and Cahan 2008, *J. Empirical Finance* 15 (A) | Intraday technical rules as a class: none of 7,846 rules was profitable after a bootstrap data-snooping correction. | US equity index futures (E-mini) | 9, 11, 23, and any price-pattern trigger |
| Cont, Kukanov and Stoikov 2014; Chordia and Subrahmanyam 2004; Cont, Cucuringu and Zhang 2023; Gould and Bonart; Takahashi 2025 (A) | Flow as a lead signal: price impact is contemporaneous; lagged imbalance adds nothing once current imbalance is known; lagged cross-asset OFI helps only at short horizons and decays fast; queue imbalance predicts only the next tick; E-mini shocks dissipate within a second. Agrees with our M1. | NYSE, Nasdaq; E-mini | 5, 15, phase 1 of section 3 |
| Andersen and Bondarenko 2014, *J. Financial Markets* (A) | Flow-toxicity metrics as predictors: VPIN peaked after the flash crash, not before; its apparent predictive content is mechanical, through trading intensity; bulk-volume classification did worse than the tick rule. | E-mini, 2010 | Any setup that reads a toxicity or bulk-classified flow measure as a forecast |
| Holmberg, Lönnbark and Lundström 2013, *Finance Research Letters* (A) | ORB robustness: strong on the full sample, not robust across sub-periods, driven by the latest volatile period. | Crude oil futures, 1983 to 2011 | 9, 23 |
| Firich 2012, WSEAS (A, low-tier venue) | Day-type persistence: yesterday's type doesn't predict today's (transitions match base rates); Steidlmayer's types cover only 71.4% of days; the IB breaks on more than 81% of days. Descriptive, no costs. | ES, September 2005 to June 2012, 1,688 days | Any setup that uses yesterday's day type; 2 and 9 as "IB holds" logic |
| Mesfin 2026, arXiv 2605.04004 (A, not peer-reviewed) | Intraday momentum after costs: none of 14 OHLCV families passed all five criteria in walk-forward; 11 failed on a gross edge of 0.07 to 1.50 points against a 2.0-point friction floor. | MNQ, 947 days, 2021 to 2025, 5-minute bars | 5, 21, 23, phase 2 |
| Baltussen et al. 2021 (A), commodity panel | Intraday momentum in commodities: pooled out-of-sample R-squared 0.07%. | Commodity futures including GC, to 2020 | 21 for GC; 5 for GC |
| Kurth, Eisler, Rej and Bouchaud 2026, arXiv 2607.01550 (A) | Short-term trend on small-tick contracts: Sharpe about 0.8 before 2009, about 0 after. Large-tick contracts fell only from about 1.4 to between 1.0 and 1.2. | 101 futures including S&P mini, Nasdaq mini and gold, 1995 to 2025 | 10, 13, 18, 23, phase 2, most likely in NQ and GC (my tick-ratio inference) |
| Boyarchenko, Larsen and Whelan (A) | Tradeability of the overnight drift: Sharpe 1.1 before costs, -0.5 after the spread for 02:00 to 03:00 ET; 1.3 and 0.3 for 01:30 to 03:30. | ES, 1998 to 2020 | 7 as a stand-alone trade |
| McLean and Pontiff 2016, *J. Finance* 71 (A) | Published effects shrink: across 97 predictors, returns were 26% lower out of sample and 58% lower after publication. | US stocks | Every A-grade setup here; expect decay from the published size |
| Dalton, "The Perils of Probability"; Steenbarger (B) | Market Profile as a probability engine: Dalton warns against probability formulas and gives none; Steenbarger says the profile "identifies; it does not predict". | Not applicable | 3, 4, 8 and the circulated percentages in section 4 |
| Method: the touch-frequency flaw | IB-extension, gap-fill, 80%-rule and POC-revisit statistics count how often price touches a nearby level, which it does often regardless of any edge. The control is the touch rate of a level at the same distance on the other side, over the same horizon, from the same entry moment. Without it, a 78% fill rate is compatible with zero edge. | TradingStats and every vendor statistic above | 2, 3, 8, 9, 11 |

## Sources

Academic and regulator (A): Cont, Kukanov and Stoikov 2014 (SSRN 1712822, arXiv 1011.6402); Chordia and Subrahmanyam 2004 (*JFE* 72:485-518); Tóth, Palit, Lillo and Farmer 2015 (*JEDC* 51:218-239); Cont, Cucuringu and Zhang 2023 (*Quantitative Finance* 23(10)); Takahashi (arXiv 2508.06788); Ready and Ready 2019, "Order Flows and Financial Investor Impacts in Commodity Futures Markets"; Gould and Bonart (arXiv 1512.03492); Gao, Han, Li and Zhou 2018 (*JFE*); Baltussen, Da, Lammers and Martens 2021 (*JFE* 142:377-403); Baule, Schlie and Zhou 2025 (CESA WP 14); Boyarchenko, Larsen and Whelan (FRBNY SR 917); Osler 2000 (FRBNY EPR 6(2)), 2003 (*J. Finance*, NY Fed SR 125), 2005 (NY Fed SR 150); Kavajecz and Odders-White 2004 (*RFS* 17(4)); van Kervel and Menkveld 2019 (*J. Finance* 74(3)); Kirilenko, Kyle, Samadi and Tuzun 2017 (*J. Finance* 72(3)); Brunnermeier and Pedersen 2005 (*J. Finance* 60(4)); SEC Concept Release on Equity Market Structure, January 2010; CFTC order against JPMorgan, September 2020; Fett and McPhail 2017 (CFTC OCE Staff Paper 2017-009); Fed FEDS Note, 2025-11-03; Zotikov and Antonov 2021 (*Quantitative Finance* 21(11), arXiv 1909.09495); Andersen and Bondarenko 2014 (*J. Financial Markets*); Marshall, Cahan and Cahan 2008 (*J. Empirical Finance* 15); Holmberg, Lönnbark and Lundström 2013 (*Finance Research Letters* 10(1)); Firich 2012 (WSEAS); Kurth, Eisler, Rej and Bouchaud 2026 (arXiv 2607.01550); Mesfin 2026 (arXiv 2605.04004); McLean and Pontiff 2016 (*J. Finance* 71(1)). Exchange: CME Stop Spike Logic and Velocity Logic (CME client documentation; Globex notice of 2015-09-28).

Practitioners: Dalton, *Mind Over Markets* and *Markets in Profile* (B); Crabel, "Opening Range Breakout: A Century of Evidence", tobycrabel.substack.com (B); Zarattini, Aziz and Barbon 2024 (SSRN 4824172, B); Jigsaw Trading, Lesson 11 (B); Axia Futures blog (B); Bookmap (C); Valtos, orderflows.com (C); TradingStats.net (C); Tom Alexander (C).
