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
- **Tick size.** Kurth, Eisler, Rej and Bouchaud (2026) find that short-term trend following survived after 2009 only on contracts whose tick is large relative to daily volatility. The paper doesn't publish which side of its median ES, NQ, and GC fall on. From contract specifications, ES has the largest tick relative to its daily range of our three and NQ the smallest, with GC between. That ordering is my inference, not a measurement; our own bars can settle it with one ratio per product (tick divided by median daily range).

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
| 14 | Unrewarded aggression fade (effort without result) | Cont, Kukanov and Stoikov 2014 (A, mechanism); setup C | Absorption | Heavy one-sided delta, price flat | Mechanism A (NYSE); setup untested | cumulative_delta UNREWARDED + liquidity ABSORPTION_WALL |
| 15 | Delta divergence at a new extreme | Valtos (C); Bookmap (C) | Divergence | New high on a weaker delta high, at a reference | None; M1 conflict | cumulative_delta DIVERGENT + candles rejection shape |
| 16 | Persistent flow as a 1h side filter | Chordia and Subrahmanyam 2004; Tóth et al. 2015 (A) | Metaorder | 1h delta and the 4h-vs-30m relation agree | A on NYSE and LSE for persistence; returns contemporaneous; fits M1 | cumulative_delta 1h TRENDING + candles 4h-vs-30m relation |
| 17 | Post-metaorder relaxation: partial give-back after flow stops | Tóth et al. 2015; Zarinelli et al. 2015 (A) | Metaorder | Sustained one-sided flow ends | A on equities; metaorders unobservable to us | svi TRENDING then NEUTRAL + 5m lower high or value stops migrating |
| 18 | Round-number stop cascade: trade with the break | Osler 2005 (A, FX); Fett and McPhail 2017 (A, CFTC) | Stop cascade | Price trades a few ticks through a round number | A in FX 1996 to 1998; CFTC confirms stops add flow with the move on ES | liquidity BREAKOUT + large_trades CONTINUATION; needs new data: round-number grid |
| 19 | Round-number first-touch fade | Osler 2003 (A, FX); Kavajecz and Odders-White 2004 (A) | Take-profit | First approach to a round number | A in FX; NYSE depth peaks | liquidity ABSORPTION_WALL + cumulative_delta UNREWARDED |
| 20 | Failed velocity burst (stop run) reverses | SEC 2010, Brunnermeier and Pedersen 2005 (A, mechanism); setup C | Predatory | A 1-minute burst through a level that stalls | Mechanism documented; no return study | candles long-wick bar + large_trades ABSORBED; needs new data: cancel bursts |
| 21 | Gamma-conditional momentum into the close | Baltussen et al. 2021 (A) | Intraday momentum | Negative dealer gamma, rest-of-day move | A on ES 1996 to 2020, OOS R-squared 2.9% pooled equity; commodities 0.07% | options MOMENTUM + cumulative_delta TRENDING (day) |
| 22 | Positive-gamma short-horizon reversal | Baule, Schlie and Zhou 2025 (A) | Intraday reversal | Positive dealer gamma, 15-min move into a value edge | A on US stocks, not futures | options MEAN_REVERSION + svi CHOPPY + volume_profile BALANCE |
| 23 | Volatility-scaled breakout from the open (noise area, ORB) | Zarattini, Aziz and Barbon 2024 (B); Crabel (B); refuted in part by Holmberg et al. 2013 (A) | Range break | Price leaves open plus a volatility band | In-sample SPY; Crabel gross, decaying; crude ORB not robust | needs new data: time-of-day noise band (derivable) + svi TRENDING |
| 24 | Spoof filter: a displayed wall that never trades is not a level | CFTC 2020 JPMorgan order (A, existence) | Predatory (veto) | Wall pulled as price approaches | Enforcement record in COMEX gold; no return study | liquidity wall + traded volume at it; needs new data: per-level add, cancel, and traded volume |

Grades by setup: A 7 (16, 17, 18, 19, 21, 22, 24), B 11 (1, 3, 4, 5, 6, 7, 8, 10, 12, 13, 23), C 6 (2, 9, 11, 14, 15, 20).

## 2. Setups

Each entry pairs two readings from different kinds of evidence (auction structure, flow, book, options), as step 2 of the operator's frame asks. The options regime is context, not one of the two readings, unless the entry says so.

### 1. Failed break of balance, faded

- **Source and grade:** Dalton, *Mind Over Markets* and *Markets in Profile* (B): "look above and fail" and "look below and fail" target the other side of balance. Mechanism: Osler 2003 and 2005 (A, FX): take-profits cluster at round numbers, stop-losses just beyond them. CME Stop Spike Logic and Velocity Logic exist because triggered stops overshoot.
- **Mechanism:** the break triggers stops and breakout entries. With no initiative flow beyond the edge, those positions are trapped and carry price back through the range.
- **Context:** prior volume_profile BALANCE, svi CHOPPY or NEUTRAL, options MEAN_REVERSION.
- **Location:** balance-area edge, prior value-area edge, prior-day extreme, IB extreme.
- **Two agreeing readings:** volume_profile REVERSAL, price back inside value (auction); cumulative_delta DIVERGENT or UNREWARDED at the break extreme (flow). large_trades ABSORBED is an optional third.
- **Trigger:** a 5-minute close back inside, then a retest of the edge from inside that fails to close outside.
- **Side and invalidation:** fade; stop beyond the failed extreme; targets the POC, then the far edge.
- **Timing:** none published. Name the buckets before measuring: first cash hour, midday, final hour.
- **Evidence:** no futures return study and no published out-of-sample test. Our M5 favours this side.
- **Mapping:** available, except multi-day balance edges (needs new data: multi-day balance high and low, derivable from stored profiles).
- **Caution:** Osler finds the stop-cascade reaction larger and longer than the take-profit reaction, so a fade that meets follow-through loses on the fat side. Never put the stop inside a buffer.

### 2. Failed IB break rotates back inside

- **Source and grade:** TradingStats IB study (C): ES and NQ, 2015 to 2025, 5,519 days, IB 09:30 to 10:30 ET. When the C period fails to close beyond a broken IB, 37.9% of days close inside it. Dalton (B): failed extension marks a responsive market.
- **Mechanism:** setup 1 at intraday scale; the participant who would extend the range didn't appear.
- **Context:** normal or neutral day (Firich 2012: 22.4% and 30.2% of ES days).
- **Location:** IB high or low.
- **Two agreeing readings:** price back inside the IB (auction); cumulative_delta 5m DIVERGENT or large_trades ABSORBED at the break extreme (flow).
- **Trigger:** the C period closes back inside.
- **Side and invalidation:** fade toward the IB midpoint, then the far extreme; invalid on a new extreme beyond the break.
- **Timing:** 10:30 to 11:30 ET for ES and NQ. GC needs its own IB from its cash open.
- **Evidence:** descriptive, in-sample, no costs, no control, no out-of-sample test. "Closes inside" is a frequency, not the move from entry.
- **Mapping:** needs new data: IB high, low and C-period close (derivable from 1-minute bars and session boundaries).
- **Caution:** the IB breaks on 97.8% (ES) and 96.2% (NQ) of days, so the break is not the event; the failure is. A double break (28.7% of ES days) is the target, not the risk.

### 3. Poor high or low: revisited, and broken on the revisit

- **Source and grade:** Dalton (B): a poor extreme (fewer than two TPOs of excess, flat TPOs) is an unfinished auction that tends to be revisited and broken. Valtos (C) calls it an unfinished auction.
- **Mechanism:** an extreme made by short covering or thin participation has no responsive defender.
- **Context:** any; clearest after a balance day.
- **Location:** the prior session's poor extreme.
- **Two agreeing readings:** a poor-extreme flag (auction); on the approach, cumulative_delta TRENDING toward the level with no liquidity ABSORPTION_WALL there (flow and book).
- **Trigger:** a trade through the extreme with liquidity BREAKOUT or large_trades CONTINUATION.
- **Side and invalidation:** with the break; invalid on a close back inside the prior range.
- **Timing:** the next session or two; nothing finer is published.
- **Evidence:** none quantified; the revisit rate is a touch frequency (section 5).
- **Mapping:** needs new data: poor-extreme flag (derivable from 1-minute bars: 30-minute periods reaching the extreme, single-print length there).
- **Caution:** only "breaks on the revisit" is a trade. Setup 1 is the opposite read at the same level, and the flow reading decides between them.

### 4. Excess tail rejects; fade the retest

- **Source and grade:** Dalton (B): a tail of two or more single prints at an extreme marks an auction the other timeframe ended.
- **Mechanism:** a responsive participant large enough to reverse the move sits at the tail.
- **Context:** a completed move into a reference; options MEAN_REVERSION helps.
- **Location:** the tail of the current or prior session.
- **Two agreeing readings:** a candles rejection shape on the 30-minute bar with volume_profile REVERSAL (auction); cumulative_delta DIVERGENT or large_trades ABSORBED inside the tail (flow).
- **Trigger:** a retest from inside that fails to trade beyond the tail.
- **Side and invalidation:** fade toward value; invalid on a trade beyond the tail.
- **Timing:** none published.
- **Evidence:** none quantified.
- **Mapping:** needs new data: single-print tail length (derivable).
- **Caution:** M3 makes the flow half weak on its own; the tail has to carry the setup.

### 5. Open-drive continuation

- **Source and grade:** Dalton (B): in an open-drive, price leaves the open and doesn't return through it. Context (A): Gao, Han, Li and Zhou 2018 (*JFE*; SPY 1993 to 2013): the first half hour predicts the last. Baltussen et al. 2021: in futures the effect depends on negative dealer gamma (numbers in setup 21).
- **Mechanism:** an other-timeframe participant opens with size, and short-gamma dealer hedging adds to it.
- **Context:** open outside prior value or range; options MOMENTUM; news days.
- **Location:** the open.
- **Two agreeing readings:** an open outside prior value with no trade back through the open (auction); cumulative_delta TRENDING with svi TRENDING in the first 15 to 30 minutes (flow).
- **Trigger:** the first pullback that holds above the open or the opening-range high.
- **Side and invalidation:** with the drive; invalid on a trade back through the open.
- **Timing:** entry in the first 30 to 60 cash minutes; the documented effect runs into the last half hour.
- **Evidence:** A on SPY and equity futures, weak in commodities out of sample. Mesfin 2026 found no intraday momentum family that cleared costs on MNQ (section 5). Dalton gives no statistics.
- **Mapping:** available now.
- **Caution:** conflicts with M2 (last-hour direction paid on discovery dates only). For GC, the Rithmic-path options regime is the only way to apply the gamma condition.

### 6. Open-test-drive or open-rejection-reverse

- **Source and grade:** Dalton (B): price tests beyond a reference and fails, or meets opposing activity just after the open, then drives back through the open.
- **Mechanism:** the test clears the orders at the reference, and the lack of follow-through shows there's no business there.
- **Context:** a reference close to the open.
- **Location:** prior-day or overnight extreme, prior value-area edge.
- **Two agreeing readings:** liquidity ABSORPTION_WALL or large_trades ABSORBED at the test extreme (book and flow); a trade back through the open (auction).
- **Trigger:** that trade through the open.
- **Side and invalidation:** in the drive direction; invalid on a new extreme beyond the test.
- **Timing:** first 30 cash minutes.
- **Evidence:** none quantified.
- **Mapping:** available now; overnight extremes are derivable from session boundaries.
- **Caution:** this is setup 1 compressed into the open, so M5 is indirect support.

### 7. Overnight inventory correction

- **Source and grade:** Dalton (B): when overnight inventory, measured against the prior settlement, is "100% short, the odds favor a counter auction or correction". Context (A): Boyarchenko, Larsen and Whelan (FRBNY Staff Report 917; ES 1998 to 2020): selloffs at the US close reverse strongly overnight and rallies only modestly, which the authors tie to dealer inventory.
- **Mechanism:** one-sided overnight traders flatten into the cash open, and dealers who absorbed the close lean against it.
- **Context:** overnight trade entirely above or below the prior settlement.
- **Location:** the cash open.
- **Two agreeing readings:** 100% one-sided inventory (auction); early svi ABSORBING or cumulative_delta DIVERGENT against it (flow).
- **Trigger:** the first 15-minute cash bar that closes against the inventory.
- **Side and invalidation:** against the inventory, toward the prior settlement; invalid on a new overnight extreme in the inventory direction.
- **Timing:** first cash hour.
- **Evidence:** Dalton gives no statistics. The A evidence is on the overnight horizon and fails after costs (section 5), so it supports the direction, not this trade.
- **Mapping:** needs new data: overnight inventory share (derivable from 1-minute bars and session boundaries).
- **Caution:** GC's "overnight" holds the full London session, which is price discovery, not thin inventory. The rule may not transfer.

### 8. The 80% rule: value-area traversal

- **Source and grade:** Dalton (B), from Dalton Capital's Profile Reports of 1987 to 1991: open outside prior value, re-enter, hold for two consecutive 30-minute periods, and traversal is said to follow 80% of the time. His own "The Perils of Probability" gives no statistic, and the circulated percentages are D (section 4).
- **Mechanism:** re-entry says the open was rejected, and value is where two-sided trade happens.
- **Context:** volume_profile BALANCE; options MEAN_REVERSION.
- **Location:** prior value-area edge.
- **Two agreeing readings:** two 30-minute closes inside prior value (auction); cumulative_delta on the re-entry DIVERGENT from the open's direction, or svi NEUTRAL (flow).
- **Trigger:** the second 30-minute close inside.
- **Side and invalidation:** toward the far edge; invalid on a 30-minute close back outside the entry edge.
- **Timing:** first 90 minutes, then the midday rotation.
- **Evidence:** none audited.
- **Mapping:** available now.
- **Caution:** a touch rule. The test is whether the far edge is reached more often than a stop at the same distance on the other side.

### 9. Narrow IB break with a shallow retest

- **Source and grade:** TradingStats (C) on ES and NQ data. An IB under 0.5x the 14-day ATR breaks on 98.7% of days with a median extension of 74.8%; one over 1.5x breaks on 66.7% with 22.3%. Retests (February 2014 to May 2026, about 3,000 break days each) continue 73% after a narrow IB and 54% after a wide one, 62% after a fast extension and 42% after a slow one, 58% from 10:30 to 12:00 and 23% from 14:00 to 16:00. At 1.2x extension, retests continue 52%, reverse 22%, and run away 26%; at 1.4x, 26%, 27%, and 47%. Crabel (B): narrow-range days precede expansion.
- **Mechanism:** compression, then expansion; the other timeframe hasn't acted yet.
- **Context:** IB narrow against ATR; options MOMENTUM helps.
- **Location:** the broken IB edge.
- **Two agreeing readings:** a narrow IB (auction); cumulative_delta TRENDING with svi TRENDING at the break (flow).
- **Trigger:** the first retest that holds, if the extension before it is under about 1.2x IB.
- **Side and invalidation:** with the break; invalid on a close back inside the IB.
- **Timing:** 10:30 to 12:00 ET; skip afternoon retests.
- **Evidence:** descriptive, in-sample, no costs, no control. "Fast" and "narrow" partly define the outcome they predict.
- **Mapping:** needs new data: IB width over ATR and the extension multiple at the retest (derivable).
- **Caution:** "continues" carries no distance, so nothing here sizes a trade.

### 10. Balance breakout with value migration (break-and-accept, continuation)

- **Source and grade:** Dalton (B): acceptance shows as time and volume building beyond the edge while developing value moves out.
- **Mechanism:** the other timeframe has repriced, and responsive participants are absent.
- **Context:** multi-day balance; options MOMENTUM; svi TRENDING.
- **Location:** the balance edge.
- **Two agreeing readings:** volume_profile CONTINUATION with the developing POC outside prior balance (auction); liquidity BREAKOUT or CONTINUATION with cumulative_delta TRENDING (book and flow).
- **Trigger:** the first pullback to the edge that holds after the developing POC has moved out.
- **Side and invalidation:** with the break; invalid when the developing POC moves back inside.
- **Timing:** none published.
- **Evidence:** none quantified.
- **Mapping:** available now.
- **Caution:** M5 contradicts it directly: our break-and-accept beat its control only when faded. Kurth et al. add that short-term continuation survived after 2009 only on large-tick contracts. Keep it as the control arm for setup 1, not as a trade.

### 11. Gap context: large-gap drive against small-gap fill

- **Source and grade:** TradingStats (C): gaps under 0.3x ATR fill 78% of the time, gaps over 1.2x ATR 8%. Dalton (B): an open outside the prior range is a high-confidence imbalance.
- **Mechanism:** small gaps are noise inside the prior auction; large gaps are repricing.
- **Context and location:** the open, against the prior close.
- **Two agreeing readings:** gap size against ATR (auction); first 30-minute cumulative_delta (flow). A large gap with delta TRENDING in its direction is setup 5; a small gap with delta BALANCED or DIVERGENT is a fade.
- **Trigger:** for the fade, the first 5-minute close back toward the prior close after the opening range forms.
- **Side and invalidation:** for the fade, invalid beyond the opening-range extreme.
- **Timing:** first 60 cash minutes.
- **Evidence:** descriptive, ES and NQ, no control. A small gap fills often because it is small.
- **Mapping:** needs new data: gap over ATR (derivable; the plan names the reference, cash close or settlement).
- **Caution:** GC trades nearly 23 hours and hardly gaps outside weekends, so use its cash close or drop GC.

### 12. Absorption or iceberg with the trend, at the end of a pullback

- **Source and grade:** Jigsaw Trading, Peter Davies, Lesson 11 (B): fade absorption only with "1 or 2 other reasons"; "icebergs against a trend fairly insignificant but icebergs with a trend, ending a pullback more significant"; "don't try to trade reversals"; confirm first and give up a few ticks. Axia Futures (B): absorption levels that ratchet with initiative. Zotikov and Antonov 2021 (*Quantitative Finance*, A): CME iceberg detection, with no returns claim.
- **Mechanism:** a passive participant working a large order in the higher-timeframe direction buys the pullback, and its refills end it.
- **Context:** candles 4h-versus-30m relation trending in the trade direction, or svi DRIFT or TRENDING over the hour.
- **Location:** a pullback into a reference: value-area edge, developing POC, IB edge.
- **Two agreeing readings:** liquidity ABSORPTION_WALL or refill at the level (book); the higher-timeframe trend state (price structure).
- **Trigger:** a 1-minute close beyond the absorption bar's extreme in the trend direction.
- **Side and invalidation:** with the trend; invalid on a trade through the absorbed price with opposing size.
- **Timing:** none published; Jigsaw's examples are from the cash session.
- **Evidence:** anecdotal. M3 (4 in 5 absorption events resolve to nothing) is why the setup conditions on trend and location.
- **Mapping:** available now.
- **Caution:** compare it against unconditioned absorption at the same locations and against the trend filter alone, which may explain everything.

### 13. Failed absorption: trade the break through the wall

- **Source and grade:** Jigsaw (B): trade against absorption that fails when opposing market orders arrive in size, and watch for pulling and stacking. Axia (B): a "personality shift" before a breakout, where passive holders turn initiative and price "flicks".
- **Mechanism:** once the passive side is done or pulls, the absorbed aggressors meet a thin book and the stops behind it.
- **Context:** price pressing a known wall repeatedly.
- **Location:** a level where liquidity reported ABSORPTION_WALL.
- **Two agreeing readings:** liquidity ABSORPTION_WALL, then BREAKOUT (book); cumulative_delta TRENDING into the wall and large_trades CONTINUATION through it (flow).
- **Trigger:** trades through the wall price after its displayed size is gone.
- **Side and invalidation:** with the break; invalid on a trade back through the wall price.
- **Timing:** none published.
- **Evidence:** anecdotal. Conflicts with M4: the entry comes after the break, where M4 found no edge.
- **Mapping:** available now.
- **Caution:** setups 12 and 13 are two outcomes of one event. Measure them together, split by trend.

### 14. Unrewarded aggression fade (effort without result)

- **Source and grade:** mechanism (A): Cont, Kukanov and Stoikov 2014 (*J. Financial Econometrics* 12(1); NYSE TAQ, 50 stocks): over short intervals, price change is linear in order-flow imbalance with a slope inversely proportional to depth. The setup is mine (C).
- **Mechanism:** a large imbalance with no price change means large effective depth, so a hidden or refilling passive participant is absorbing. Van Kervel and Menkveld 2019 (A, Swedish stocks) find fast traders lean against a large order at first, then trade with it.
- **Context:** balance, or the end of an extended move; options MEAN_REVERSION.
- **Location:** a reference or the session extreme.
- **Two agreeing readings:** cumulative_delta UNREWARDED (flow); liquidity ABSORPTION_WALL at that price (book). svi ABSORBING is a check, not a vote.
- **Trigger:** price leaves the level in the passive side's direction by more than the absorption bar's range.
- **Side and invalidation:** with the passive side; invalid on a trade through the level.
- **Timing:** none published.
- **Evidence:** mechanism A on equities; the setup is untested. A gold baseline exists in Ready and Ready 2019 (A): GC 1-minute returns on 1-minute signed dollar imbalance, 2007 to 2014, 07:30 to 16:00 NY, 0.0022% per $1 million (t 99.8), R-squared 0.305. Conflicts with M3.
- **Mapping:** available now.
- **Caution:** gold's price impact is lowest just before the 13:30 ET settlement (Ready and Ready), so "unrewarded" needs a time-of-day baseline or it flags every settlement window.

### 15. Delta divergence at a new extreme

- **Source and grade:** Valtos (C): a new high on a weaker delta high, and "exhaustion prints". Bookmap (C) uses the same idea.
- **Mechanism:** fewer aggressive buyers made the new high.
- **Context:** an extended move; options MEAN_REVERSION.
- **Location:** a reference level.
- **Two agreeing readings:** cumulative_delta DIVERGENT (flow); a candles rejection shape on the 30-minute bar (price structure).
- **Trigger:** the first 5-minute close back below the prior high.
- **Side and invalidation:** fade; invalid on a new extreme with delta confirming.
- **Timing:** none published.
- **Evidence:** none for the setup. Chordia and Subrahmanyam 2004 (A, NYSE): the positive relation between lagged imbalance and returns vanishes, or turns negative, once current imbalance is controlled for. That's weak support for fading past flow. Conflicts with M1.
- **Mapping:** available now.
- **Caution:** fix the divergence lookback in the plan; a divergence picked after the fact always exists.

### 16. Persistent flow as a 1-hour side filter

- **Source and grade:** (A) Chordia and Subrahmanyam 2004 (NYSE): imbalances are autocorrelated because large traders split orders. Tóth, Palit, Lillo and Farmer 2015 (*JEDC* 51; LSE): order-sign autocorrelation lasts tens of thousands of orders and, on horizons under a few hours, comes from splitting rather than herding.
- **Mechanism:** a metaorder keeps adding same-signed flow for hours. Its impact is contemporaneous, but its persistence says more flow is coming.
- **Context:** any; clearest under options MOMENTUM.
- **Location:** none; it gates the side of setups 1, 9, and 12.
- **Two agreeing readings:** cumulative_delta 1h TRENDING (flow); the candles 4h-versus-30m relation in the same direction (price structure).
- **Trigger:** none of its own.
- **Side and invalidation:** with the 1-hour flow; invalid when it flips.
- **Timing:** minutes to hours; no intraday window is published.
- **Evidence:** A for persistence; no futures test of the filter. This is the academic result that fits M1: delta carrying information near 1 hour is what splitting would produce.
- **Mapping:** available now.
- **Caution:** M2 rules out using it as a standalone signal. Test it as a filter that raises another setup's hit rate.

### 17. Post-metaorder relaxation: partial give-back after the flow stops

- **Source and grade:** (A, equities) Tóth et al. 2015 and the work it reviews (Moro et al. 2009, Zarinelli et al. 2015, Bershova and Rakhlin 2013): impact grows roughly with the square root of size and relaxes to about two-thirds of its peak after the order completes. Baule, Schlie and Zhou 2025 (CESA working paper 14; US stocks): intraday reversal is strongest at 15 minutes.
- **Mechanism:** the temporary part of the impact fades when the metaorder stops.
- **Context:** a one-sided flow episode that ends; options MEAN_REVERSION.
- **Location:** the episode extreme.
- **Two agreeing readings:** svi moving from TRENDING to NEUTRAL or CHOPPY (flow); a 5-minute lower high, or developing value that stops migrating (auction).
- **Trigger:** the first lower high after a buying episode (mirror it for selling) once svi has left TRENDING.
- **Side and invalidation:** fade about one-third of the episode's move; invalid on a new extreme with svi TRENDING again.
- **Timing:** 15 to 60 minutes after the episode ends.
- **Evidence:** A on identified equity metaorders; no futures test.
- **Mapping:** needs new data: an episode definition (start, end, net signed volume), derivable from 1-minute bars.
- **Caution:** our tape is anonymous, so a proxy episode mixes participants and will relax less cleanly than the two-thirds average.

### 18. Round-number stop cascade: trade with the break

- **Source and grade:** (A) Osler 2005 (NY Fed Staff Report 150; DEM, JPY and GBP minute quotes, 1996 to 1998, bootstrap): trends run fast when rates reach stop clusters; the reaction is larger and lasts longer than the take-profit reaction; effects are significant for hours, not days. Fett and McPhail 2017 (CFTC OCE; ES, 10-year note and WTI, 2014 to 2016, audit trail): stops are 0.3% to 2% of volume (about 0.9% in ES), rise with the daily range, and "provide significant liquidity in the direction of the move".
- **Mechanism:** buy stops sit just above round numbers. A trade through triggers them, and their market orders reach toward the next cluster.
- **Context:** options MOMENTUM; svi TRENDING.
- **Location:** round numbers. My grid, not measured: GC $10 and $50 multiples, ES 25 and 50 points, NQ 100 points.
- **Two agreeing readings:** a trade a few ticks through the number (location); liquidity BREAKOUT with large_trades CONTINUATION (book and flow).
- **Trigger:** a trade at the number plus two ticks.
- **Side and invalidation:** with the break; invalid on a trade back through the number.
- **Timing:** the share of new orders that are stops peaks right after the close (Fett and McPhail), so name the buckets overnight and first cash hour.
- **Evidence:** A in pre-HFT FX. The CFTC paper confirms the flow direction on ES but has no return test. No gold test. Conflicts with M4.
- **Mapping:** needs new data: a round-number grid per product (configuration, not market data). Resting stops aren't visible in the book.
- **Caution:** CME Velocity Logic can halt a cascade when price moves too far within 1 second (regular hours) or 2 seconds (overnight), and the market can reopen somewhere else.

### 19. Round-number first-touch fade

- **Source and grade:** (A) Osler 2003 (*J. Finance*; FX): take-profits cluster at round numbers, and trends reverse there more often. Osler 2000 (FRBNY *Economic Policy Review*): published support and resistance levels predicted intraday trend interruptions in FX; how well depended on the firm and the currency. Kavajecz and Odders-White 2004 (*RFS*; NYSE): support and resistance coincide with peaks in book depth.
- **Mechanism:** take-profits and resting limit orders at the number meet the first approach.
- **Context:** options MEAN_REVERSION; svi not TRENDING.
- **Location:** a round number, first approach of the session.
- **Two agreeing readings:** liquidity ABSORPTION_WALL at the number (book); cumulative_delta UNREWARDED on the approach (flow).
- **Trigger:** the first 1-minute close back away from the number after a touch.
- **Side and invalidation:** fade; invalid two ticks through, where setup 18 takes over.
- **Timing:** none published.
- **Evidence:** A in FX and on NYSE; no futures test.
- **Mapping:** needs new data: round-number grid.
- **Caution:** setups 18 and 19 are two sides of one level, and Osler finds the cascade side larger.

### 20. Failed velocity burst reverses (stop run)

- **Source and grade:** mechanism (A): SEC Concept Release on Equity Market Structure, January 2010, which defines momentum ignition (rapid order entry and cancellation, with some trades, meant to trigger other algorithms) and order anticipation. Brunnermeier and Pedersen 2005 (*J. Finance* 60(4), theory): predators trade alongside a forced seller, then buy back, and price overshoots. The setup is mine (C).
- **Mechanism:** a burst through a stop level overshoots; when the igniter or predator covers, price returns.
- **Context:** a thin book (overnight, just before news); options MEAN_REVERSION.
- **Location:** just beyond a reference with stops behind it (setup 18's level).
- **Two agreeing readings:** a 1-minute bar with a range several times its time-of-day norm and a long wick back (price structure); large_trades ABSORBED or cumulative_delta BALANCED in the next 5 minutes (flow).
- **Trigger:** a 1-minute close back inside the reference.
- **Side and invalidation:** fade; invalid on a new extreme beyond the burst.
- **Timing:** overnight and scheduled releases; name the buckets first.
- **Evidence:** the mechanism is documented; I found no return study.
- **Mapping:** needs new data: per-second message and cancel counts (derivable only if the full MBO stream is stored; I didn't check).
- **Caution:** setups 18 and 20 read one event at different moments. Whether flow follows within minutes separates them.

### 21. Gamma-conditional momentum into the close

- **Source and grade:** (A) Baltussen, Da, Lammers and Martens 2021 (*JFE* 142; over 60 futures, 1974 to 2020; gold is COMEX GC, 08:20 to 13:30 ET, 1984 to 2020). The rest-of-day return predicts the last half hour. Pooled equity: beta 4.18 (t 7.29), out-of-sample R-squared 2.88%. Pooled commodities: beta 1.21 (t 3.63), out-of-sample R-squared 0.07%. S&P: beta 6.63 (t 4.78) under negative net gamma and 0.82 (t 1.03) otherwise. The effect reverses over the following days, and no transaction costs are charged.
- **Mechanism:** short-gamma dealers and leveraged ETFs rebalance with the day's move near the close.
- **Context:** options MOMENTUM is the gate.
- **Location:** time, not price.
- **Two agreeing readings:** options MOMENTUM (options); the day's cumulative_delta TRENDING in the direction of the day's return (flow).
- **Trigger:** 15:30 ET for ES and NQ; 13:00 ET for GC, ahead of the 13:30 settlement.
- **Side and invalidation:** with the day; exit at the close or settlement.
- **Timing:** last half hour.
- **Evidence:** A, with out-of-sample R-squared on equity futures; near zero in commodities. A blog retest (C) found the effect flat on SPX from 2022 to 2026.
- **Mapping:** available now.
- **Caution:** gold's price impact is lowest just before settlement (Ready and Ready), so the flow half is weakest exactly here. For GC, test only the negative-gamma subset.

### 22. Positive-gamma short-horizon reversal

- **Source and grade:** (A) Baule, Schlie and Zhou 2025 (US stocks): intraday autocorrelation is mostly negative and strongest at 15 minutes; continuation appears sub-minute in large stocks, under stress and in the first half hour; autocorrelation is lower when option market makers are long gamma.
- **Mechanism:** long-gamma dealers sell rallies and buy dips to stay hedged.
- **Context:** options MEAN_REVERSION; not the first 30 minutes; not a stress day.
- **Location:** the developing value-area edge, or a call or put wall.
- **Two agreeing readings:** options MEAN_REVERSION (options); svi CHOPPY with volume_profile BALANCE (flow and auction).
- **Trigger:** a 15-minute move larger than k times its time-of-day standard deviation into the value edge; enter on the first 1-minute close back.
- **Side and invalidation:** fade; invalid on a close outside the value edge with svi TRENDING.
- **Timing:** after the first 30 cash minutes.
- **Evidence:** A on US stocks; no futures test.
- **Mapping:** available now; k is a plan parameter.
- **Caution:** an autocorrelation is not a trade until the gross move per event clears the GC and ES spread.

### 23. Volatility-scaled breakout from the open (noise area, ORB)

- **Source and grade:** Zarattini, Aziz and Barbon 2024, "Beat the Market" (SSRN 4824172, B: two authors run Concretum, a research vendor; Barbon is at St. Gallen). SPY 2007 to 2024: boundaries at the open plus or minus the 14-day average move from the open at that time of day, trailing stops, 19.6% a year net, Sharpe 1.33, in-sample. Crabel (B), "Opening Range Breakout: A Century of Evidence" (his Substack): 84 futures, daily data from 1923 to July 2025, stops at 0.8 times the 10-day range from the open, exit at the next open; Sharpe 1.40 overall, falling by decade to 0.91 in the 2010s; gross of costs. Against it: Holmberg et al. 2013 (A, section 5).
- **Mechanism:** a move beyond expected noise is imbalance, and stops and trend followers extend it.
- **Context:** options MOMENTUM; a narrow prior day.
- **Location:** the open plus or minus the noise band.
- **Two agreeing readings:** price beyond the band (volatility structure); svi TRENDING with cumulative_delta TRENDING (flow).
- **Trigger:** a half-hour check beyond the band.
- **Side and invalidation:** with the break; trailing stop at the band or VWAP; exit at the close.
- **Timing:** the cash session, checked every 30 minutes.
- **Evidence:** in-sample on SPY; Crabel gross of costs and decaying. Holmberg et al., Kurth et al. and Mesfin cut against it.
- **Mapping:** needs new data: a time-of-day noise band (derivable from 14 days of 1-minute bars).
- **Caution:** a retail follow-up tuned the parameters to a Sharpe above 3 (section 4).

### 24. Spoof filter: a displayed wall that never trades is not a level

- **Source and grade:** (A) CFTC order against JPMorgan, September 2020: $920.2 million for spoofing precious-metals futures (COMEX gold and silver) and Treasury futures from 2008 to 2016, by layering orders opposite genuine ones and cancelling them fast. Navinder Sarao was convicted in 2015 over E-mini spoofing. Jigsaw (B): watch pulling and stacking.
- **Mechanism:** size displayed to move other traders and pulled before it trades.
- **Context:** any. It's a veto on the setups that read a wall (1, 12, 13 and 19).
- **Location:** large displayed size near price.
- **Two agreeing readings:** a liquidity wall (book); little traded volume at its price while the size is cancelled on approach (book events).
- **Trigger:** none; the veto strips the wall from the other setups' readings.
- **Side and invalidation:** not applicable.
- **Timing:** any.
- **Evidence:** the enforcement record proves the behaviour in COMEX gold; there's no return study.
- **Mapping:** needs new data: per-level add, cancel, and traded volume (derivable from book events only if the full MBO stream is stored; I didn't check).
- **Caution:** a wall that trades and refills is setup 12's reading, the opposite. Traded volume at the price separates the two.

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

## 4. Excluded sources

Every source below is grade D.

| Source | Reason |
|---|---|
| futureshive.com, "70 to 75% win rate" for stacked imbalances with delta divergence | Unaudited performance claim with no sample, market, or period. |
| quantvps.com and metrotrade blog claims: 80% rule "67% accuracy", "72% POC revisit 2018 to 2024" | No method, no sample definition, no control; vendor pages. |
| tradethatswing, "opening range breakout up 400% this year" | Unaudited performance claim. |
| TradingView invite-only and closed-source order-flow scripts (for example "StructureX Order Flow System") | Closed source; can't be falsified. |
| LuxAlgo, Tradezella, and similar indicator explainers | Definitions without evidence; marketing. |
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
