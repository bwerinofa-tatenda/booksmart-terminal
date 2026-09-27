# Volume profile concept register, v2 (2026-09-22)

Deliverable 2 of `tasks/vp-specialist-upgrade-2026-09-21.md`. It is a research record. Nothing in
it is implemented, and nothing here changes `skills/`, `config/`, `src/` or `tests/`.

## What this is

Every distinct concept, rule and heuristic found in the practitioner corpus (1,271 posts, 2022-09
to 2026-09), each stated once. Version 2 adds 16 rows and one family after the phase 3c harvest
read all 2,191 residual sentences; the "How version 2 was decided" section below records it. The statements are my paraphrase and are written for any
product: GC, ES, and NQ. No price level from the corpus is carried as knowledge. The source posts
are ES plans, so a concept that depends on something ES-specific says so (G8, G9, B7 in part).

**Evidence label for every row: *convention*.** Each row is what one practitioner does. None of it
is *measured* until our own tape tests it, which is phase 5 work.

## How it was built

1. Boilerplate was separated mechanically: a sentence template seen 10 or more times, with numbers
   normalised (`D:\vpx-work\dedup.py`). That is 19,586 of 43,759 sentences.
2. The vocabulary was mined from the rest: 4,254 terms found in 8 or more posts
   (`D:\vpx-work\terms.py`). New terms by first-seen half-year: 2022H2 1,002; 2023H1 1,540;
   2023H2 666; 2024H1 461; 2024H2 244; 2025H1 184; 2025H2 106; 2026H1 46; 2026H2 5. The author's
   vocabulary stopped growing in 2026.
3. A stratified sample of 53 posts (4.2%) was read in full in the main thread, with boilerplate
   removed: three daily plans, two weekly plans and one recap per half-year, plus two extra early
   plans. Eight of the 53 have no prose; their content is in the chart image, so phase 2b covers
   them.
4. Each concept carries a match pattern. `D:\vpx-work\register_count.py` counts posts and sentences
   per concept and picks three example dates, spread over the period, from sentences that explain
   rather than narrate. The patterns live in `D:\vpx-work\register_spec.py`.

## Sentence accounting (contract check 3), as of v2

| class | sentences | share |
|---|---|---|
| Boilerplate (template seen 10+ times) that states a register concept | 14,743 | 33.7% |
| Boilerplate that states none: disclaimers, titles, navigation | 4,843 | 11.1% |
| Other prose that matches at least one register concept | 20,626 | 47.1% |
| Other navigation, titles, contract notices | 1,533 | 3.5% |
| Residual: instance narration, or a concept not yet in the register | 2,014 | 4.6% |
| Total | 43,759 | 100% |

The residual, as a share of non-boilerplate prose by half-year of corpus, is 9.6%, 12.8%, 9.5%,
7.1%, 7.5%, 7.3%, 6.6%, 6.4%, 7.4%. It peaks in the corpus's first full half-year and falls by
half after it, which agrees with the vocabulary curve. The residual sentences are in
`D:\vpx-work\unmatched.tsv`.

**Two limits, stated so they are not read as coverage.** A match says the sentence uses a known
concept's vocabulary; it does not prove the sentence carries nothing else. What tests that is the
phase 3c harvest, which read all 2,191 v1 residual sentences rather than sampling them, and found
80.7% of them to be the register already speaking. The boilerplate that matches no concept was
checked by reading its whole template list.

## What the corpus is mostly made of

The post frame repeats every day: one pivot (G1), a ladder of targets each way (G2), a rule
against chasing beyond the last target (G3), and the volatility index as confirmation (G8). That
frame is 45% of all sentences. The doctrine is in the other half: how the pivot is chosen, what
counts as acceptance, and how structure left by earlier sessions ranks the references.

## Register

Counts are posts and sentences that match the concept's pattern, over all 1,271 posts. Example
dates point at posts under `docs/volumeprofiledocs/text/`.

### Auction framework (`A`)

| id | concept | statement | posts | sentences | first seen | last seen | clearest examples |
|---|---|---|---|---|---|---|---|
| A1 | Balance and imbalance alternate | A market agrees on value (balance) or is moving to find it (imbalance). Fading deviations works in balance and stops working once a move away gains acceptance. In imbalance, price shows little interest in the prior day's value area. An imbalance phase is named when it starts, carried while it holds, and closed when it completes or resolves (folded 2026-09-23, plan section 23.3). | 331 | 411 | 2022-10-16 | 2026-09-16 | 2022-10-16, 2024-06-30, 2026-09-16 |
| A10 | Reclaim and negation | A break is negated when the broken level is reclaimed and held. Gaining traction beyond a level, or failing to, is the running test of every reference in the plan. A gap lower that probes below the prior week's low and then holds above it is continuation, not failure. | 844 | 1,923 | 2022-11-09 | 2026-09-20 | 2022-11-13, 2026-01-29, 2026-09-20 |
| A2 | Responsive versus initiating activity | Price is above, within, or below value. Buying below value and selling above it is responsive (expected). Buying above value and selling below it is initiating (unexpected) and is what breaks a balance. | 994 | 1,997 | 2022-10-05 | 2026-09-20 | 2022-11-15, 2024-05-28, 2026-09-14 |
| A3 | Acceptance versus rejection | A new price is accepted when time and volume build there and rejected when price leaves it quickly. Every break is watched for continuation or the lack of it. | 1,003 | 2,611 | 2022-10-05 | 2026-09-20 | 2022-11-13, 2024-08-24, 2026-09-10 |
| A4 | Value follows price, or price returns to value | After a directional move, the test is whether the value area and VPOC migrate with price. Higher or unchanged value confirms an up move; value left behind says the move is likely to retrace. Value matters more than price. | 373 | 536 | 2022-10-24 | 2026-09-17 | 2022-11-27, 2025-08-14, 2026-09-06 |
| A5 | Control of the auction | One side holds short-term control relative to a named reference (a low volume node, a gap, a distribution). Control changes only when that reference is lost with acceptance. | 217 | 245 | 2022-09-23 | 2026-09-10 | 2022-11-14, 2024-01-28, 2026-09-10 |
| A6 | Bias holds until proven otherwise | A consolidation after a breakout keeps the breakout's direction as the default. The default is dropped only on evidence, normally acceptance back inside the prior balance. | 74 | 83 | 2022-11-29 | 2026-08-16 | 2022-11-29, 2025-08-11, 2026-08-12 |
| A7 | Market-generated information | In balance the auction waits for new information. Conflicting reads (for example a weak close with unchanged value) are stated as conflicts and resolved by where value develops next. | 144 | 156 | 2023-03-26 | 2026-09-20 | 2023-03-26, 2025-05-29, 2026-05-31 |
| A8 | What actually shifts the tone | A pullback or a fill of structure is not bearish on its own. The tone shifts only when price is accepted back inside the prior balance or lower distribution. | 214 | 252 | 2022-09-07 | 2026-09-13 | 2022-11-20, 2025-07-29, 2026-09-10 |
| A9 | Effort versus result | Aggressive effort that fails to move price is information for the other side. Selling that cannot shift an uptrend implies continuation; buying that cannot lift price is what a counter-trend trade needs. | 315 | 474 | 2022-11-15 | 2026-09-13 | 2022-11-15, 2025-06-16, 2026-09-13 |
| A11 | The auction runs until it finds the other side | A directional move is expected to continue until price has auctioned far enough to attract a response from the side that has been absent. Continuation is the default; the question is what price level ends it. | 12 | 12 | 2023-01-01 | 2026-05-10 | 2023-01-01, 2023-07-15, 2023-09-24 |
| A12 | No overbought and no oversold | The market does not become overbought or oversold. Extension is read against value and structure, never against a bounded oscillator scale, so a long run is not on its own a reason to fade. | 7 | 7 | 2025-07-27 | 2026-05-31 | 2026-03-22, 2026-04-15, 2026-04-16 |

### Timeframe state: one-time framing and balance (`B`)

| id | concept | statement | posts | sentences | first seen | last seen | clearest examples |
|---|---|---|---|---|---|---|---|
| B1 | One-time framing | One-time framing up is a run of bars with higher lows; down is a run with lower highs. It is tracked on the daily, weekly and monthly bar, and it ends at the prior bar's low (or high). When the context favours one side, the easier trade is the pullback with that side. | 624 | 1,585 | 2022-09-07 | 2026-09-20 | 2022-11-13, 2024-01-21, 2026-09-10 |
| B2 | N-bar balance | When one-time framing ends the timeframe is in balance, counted in bars (a 4-day or 5-week balance) with a stated high and low. Those two prices become the references. | 796 | 2,275 | 2022-09-07 | 2026-09-20 | 2022-11-17, 2024-01-21, 2026-09-20 |
| B3 | Inside bar | An inside day or week does not end one-time framing but signals short-term balance. It is traded with the balance rules, and its own high and low are the edges. | 220 | 485 | 2022-11-16 | 2026-09-06 | 2022-11-16, 2024-03-31, 2026-09-06 |
| B4 | Outside bar | An outside day or week takes both prior extremes and closes toward one side. It marks a failed move one way and initiative the other. | 78 | 91 | 2022-12-18 | 2026-03-15 | 2022-12-18 |
| B5 | Timeframe alignment | One-time framing in the same direction on daily, weekly and monthly bars is strength until a lower timeframe breaks first. A daily break is read for whether it also ends the weekly run. | 204 | 237 | 2022-11-19 | 2026-08-30 | 2022-11-19, 2024-01-21, 2026-03-15 |
| B6 | Nested balances | A shorter balance forms inside a longer one. The inner balance gives the immediate trade; the outer one gives the target and the meaning of a break. | 55 | 71 | 2022-11-13 | 2026-08-04 | 2023-06-04, 2025-08-10, 2026-08-04 |
| B7 | Contract roll distorts the bar structure | Across a roll the unadjusted chart shows a roll gap, so one-time framing and balance counts are skewed for a while. The old contract's settlement is marked because roll gaps tend to fill. | 150 | 561 | 2022-12-11 | 2026-09-20 | 2023-03-12, 2025-03-23, 2026-09-20 |

### Balance rules (`C`)

| id | concept | statement | posts | sentences | first seen | last seen | clearest examples |
|---|---|---|---|---|---|---|---|
| C1 | Go with the break of balance | The default trade out of balance is with the break, then monitor for acceptance. Inside the balance the expectation is two-sided, responsive trade. | 218 | 298 | 2022-11-16 | 2026-09-20 | 2023-02-12, 2024-04-07, 2026-08-12 |
| C2 | Look above or below and fail | A break that does not continue is a failed breakout. It targets the opposite side of the balance, often a full traverse, and traps the inventory that went with the break. A failed return may stop at the balance midpoint rather than run the full width. | 517 | 794 | 2022-11-14 | 2026-09-20 | 2022-12-09, 2024-10-12, 2026-08-23 |
| C3 | Balance edges are support and resistance | The top of a balance is resistance and the bottom is support until proven otherwise. Opening at an edge needs initiative to break it; without initiative the responsive side takes price back. | 597 | 1,092 | 2022-09-23 | 2026-09-20 | 2022-11-14, 2024-01-10, 2026-09-20 |
| C4 | Balance range extension targets | After a clean break the targets are 50% and 100% of the balance range projected from the broken edge. A value area's range is projected the same way from either of its edges. | 87 | 111 | 2022-12-04 | 2026-08-15 | 2023-01-04, 2024-01-25, 2025-10-05 |
| C5 | Breakout quality | A breakout that follows consolidation at the edge is stronger than one that arrives after a long run with shallow pullbacks. A lacklustre breakout that leaves a poor extreme is suspect. | 48 | 53 | 2022-12-13 | 2026-09-15 | 2024-01-10, 2026-03-23, 2026-04-08 |
| C6 | What the losing side would prefer | The side against the trend wants an immediate continuation that fails, because a failed break gives a strong counter-move. An immediate pullback without a failed break tends to meet reloading trend traders. | 95 | 106 | 2022-11-20 | 2026-07-20 | 2022-12-18, 2023-10-21, 2025-12-08 |
| C7 | Trapped inventory | A break out of a balance leaves everyone who traded inside it on the wrong side. The size of that trapped inventory (days or weeks of it) is part of the case for continuation, or for the squeeze if the break fails. | 202 | 254 | 2022-11-17 | 2026-09-17 | 2022-11-24, 2025-07-30, 2026-09-13 |
| C8 | Value area traverse | Acceptance back inside a value area (a day's, a week's, a composite's, the year's) targets the other side of that value area. | 201 | 239 | 2022-11-16 | 2026-08-30 | 2022-12-29, 2024-02-20, 2026-07-14 |
| C9 | Moves start from high volume | Directional moves are often launched from a high volume node, the centre of a balance. Regaining or losing that node is each side's first objective. | 72 | 84 | 2022-12-27 | 2026-05-20 | 2022-12-27, 2024-06-30, 2026-05-20 |
| C10 | Balance that holds fills structure | A market holding in balance without breaking out is more likely to fill its poor structure than to break. Inside the balance the first guideline stays fading the extremes. | 22 | 22 | 2023-01-29 | 2026-08-30 | 2023-06-28, 2026-07-16 |
| C11 | No conviction, no holding time | When the market shows no directional conviction, a position is not held. Take what the rotation offers and leave, rather than waiting for a move the context does not support. | 31 | 34 | 2022-11-15 | 2026-01-21 | 2023-09-05, 2025-02-09, 2025-08-06 |

### Profile structure (`D`)

| id | concept | statement | posts | sentences | first seen | last seen | clearest examples |
|---|---|---|---|---|---|---|---|
| D1 | VPOC as fair price and magnet | The volume point of control is the most traded price and the fairest price of the period. With no initiative in the market it attracts price, and price tends to consolidate once it is tagged. | 493 | 680 | 2022-11-13 | 2026-09-20 | 2022-11-13, 2024-06-26, 2026-07-06 |
| D2 | Short, medium and long-term value | The 5-day, 20-day and 90-day VPOC stand for short, medium and long-term value. A shift of the 5-day VPOC toward a move confirms it. A price far from both is overextended and is not chased. Value acts as a magnet once a directional move away from it fails. | 373 | 467 | 2023-01-30 | 2026-09-20 | 2023-04-02, 2024-07-16, 2026-05-27 |
| D3 | Naked and stacked VPOCs | A prior VPOC that was never revisited stays a target. Several weekly VPOCs stacked at one price make a stronger reference than one. | 116 | 140 | 2022-11-13 | 2026-09-20 | 2022-11-13, 2023-10-25, 2025-12-14 |
| D4 | High and low volume nodes | A high volume node attracts price and marks balance. A low volume node separates two distributions, acts as support or resistance, and defines who is in control. A low volume area tends to fill to the next high volume area. | 463 | 785 | 2022-11-13 | 2026-09-20 | 2022-11-13, 2025-10-06, 2026-09-14 |
| D5 | Single prints | Single prints mark the period where initiative entered and separate distributions. A strong market does not fill them; filling them is a technical fill. The period that made them is where change took place. A single print functions as a gap does. | 456 | 790 | 2022-11-14 | 2026-09-20 | 2022-11-17, 2023-12-07, 2026-09-05 |
| D6 | Distributions and trend days | A trend day builds two or more distributions split by single prints. Holding the newest distribution is strength; acceptance back into the older one is weakness. A quiet day after a trend day is digestion, not failure. | 710 | 1,883 | 2022-10-03 | 2026-09-20 | 2022-11-20, 2025-05-04, 2026-08-25 |
| D7 | Poor structure and its clean-up | Fast, emotional moves leave poor structure. The stronger the trend the less likely it is revisited soon, so it matters only once weakness shows. Failure to fill it is a sign of strength, and a partial fill measures how weak the pullback was. Repair generally counts only in the regular session, though an overnight fill carries some weight, and a reference being cleaned up gives opportunity in either session. | 497 | 823 | 2022-11-13 | 2026-09-08 | 2022-11-14, 2023-11-11, 2026-09-08 |
| D8 | Poor or weak high and low | An extreme with no excess (several bars or days ending at nearly the same price) is unfinished and likely to be revisited. Repeated poor lows in an uptrend say the sellers are weak-handed. Several daily lows close together mark resting liquidity below, which makes the area weak rather than supportive. | 287 | 438 | 2022-11-13 | 2026-09-20 | 2022-11-13, 2023-09-28, 2026-09-20 |
| D9 | Excess | A tail of fast rejection at an extreme signals the end of one auction and the possible start of another. It stands until price is accepted back through it, which negates it. Its midpoint is a reference. A change in conditions preferably waits until a well-auctioned extreme has formed. | 395 | 625 | 2022-10-16 | 2026-09-20 | 2022-10-16, 2024-06-10, 2026-09-05 |
| D10 | Unfinished business carried forward | An extreme without excess, or an overnight high or low never tested in regular hours, is carried forward as a reference until cleaned up. In a strong trend an overnight test can be sufficient cleanup. | 272 | 384 | 2022-11-13 | 2026-09-05 | 2022-11-14, 2023-11-16, 2026-05-07 |
| D11 | Profile shape | A P-shape is short covering (or, in an uptrend with no excess, an auction not yet finished), and is read as a bullish imbalance until proven otherwise (folded 2026-09-23: 11 of 84 posts; no b-shape post calls it an imbalance). A b-shape is long liquidation. The question after either is whether stronger hands replaced the ones flushed out. | 286 | 441 | 2022-11-13 | 2026-09-15 | 2022-11-29, 2024-05-28, 2026-08-25 |
| D12 | Closing spike and spike base | A late move away from the day's value is a spike. The next session accepts it by holding beyond the spike base, or rejects it by trading back through the base. | 314 | 724 | 2022-11-13 | 2026-08-20 | 2022-11-13, 2024-03-26, 2026-08-02 |
| D13 | Composite profiles | Profiles are composed over the current balance, N days or weeks, the year to date, or from a major high. Their value area edges and nodes are used as pivots and targets. | 178 | 247 | 2022-11-13 | 2026-09-20 | 2022-11-20, 2024-01-07, 2026-09-14 |
| D14 | Prior period value references | The prior day's and week's value area high, value area low and VPOC are standing references. Opening and building value inside or outside them frames the day. Analysing the prior day's auction sets the expectation and shows where to adjust when it proves wrong. | 257 | 434 | 2022-11-13 | 2026-09-20 | 2023-01-17, 2025-10-21, 2026-09-09 |
| D15 | Resting liquidity is not a level | Resting size in the book does not by itself establish support or resistance, though it can confirm that a level already matters. Thin liquidity is a reason to reduce activity, not a reason to trade. | 10 | 13 | 2023-05-17 | 2026-05-31 |  |

### Gaps, opens, and the overnight session (`E`)

| id | concept | statement | posts | sentences | first seen | last seen | clearest examples |
|---|---|---|---|---|---|---|---|
| E1 | True gap | A true gap is a regular-hours open completely outside the prior day's range. An open outside value but inside range is not one. | 409 | 709 | 2022-11-15 | 2026-09-17 | 2022-11-15, 2024-10-29, 2026-09-09 |
| E2 | Gap rules | A strong side does not let its gap fill. A prompt fill is the first sign of weakness, failure to regain the open is the second, and acceptance back inside the prior range is the worst outcome for the gap's side. A gap that holds and goes keeps that side in control. A large gap tends to produce slow early trade while the market processes the overnight move. | 377 | 621 | 2022-11-15 | 2026-09-05 | 2022-11-22, 2024-05-29, 2026-08-05 |
| E3 | Unfilled gaps | An unfilled gap stays a target and a reference, named by direction. Consecutive gaps in one direction raise the odds of a correction. | 365 | 573 | 2022-11-13 | 2026-09-20 | 2022-11-13, 2024-02-02, 2026-09-10 |
| E4 | Inventory correction | Overnight positioning that is one-sided into the open tends to correct early. The correction is not a reversal unless price is accepted back inside the prior day's range. After a notable overnight move, expectations are managed with extra caution. | 178 | 253 | 2022-11-17 | 2026-09-17 | 2022-11-17, 2025-04-14, 2026-09-05 |
| E5 | Open location | The open is read against the prior day's range and value, the week's range, the balance, and the nearest distribution. The same level means different things depending on which side of it the market opens. An open inside the prior value area argues for a choppy session. | 389 | 507 | 2022-11-14 | 2026-09-20 | 2022-11-14, 2025-02-23, 2026-07-23 |
| E6 | Overnight references | The overnight high and low, and all-time highs printed overnight, are references for the regular session. A holiday session is treated as overnight. | 748 | 1,374 | 2022-09-23 | 2026-09-15 | 2022-11-17, 2024-07-02, 2026-07-23 |
| E7 | Initial balance | The first hour's range is the initial balance. A narrow one, a failure to gain traction outside it, or an extension beyond it, characterises the day. Its high and low are used as pivots. A very wide initial balance sets up rotational activity for the rest of the session. | 386 | 531 | 2022-11-15 | 2026-09-20 | 2022-11-28, 2025-07-21, 2026-09-20 |
| E8 | Where the day's work gets done | The overnight session can complete the day's targets before the regular session opens, and a large overnight move often leaves a quiet regular session with little follow-through. Reading only regular hours misses those days. | 53 | 56 | 2022-11-24 | 2026-09-13 | 2023-11-13 |

### Intraday behaviour and setups (`F`)

| id | concept | statement | posts | sentences | first seen | last seen | clearest examples |
|---|---|---|---|---|---|---|---|
| F1 | Afternoon pullback low and rally high | When one side controls the day (a gap that held, initial balance and overnight extreme taken, value clearly moved), the afternoon counter-move is an inventory correction that offers a with-trend entry, best with VWAP confluence. The level is then a reference for following days. In a strong trend the pullback level may not be reached at all, but it pays well when it is. | 217 | 319 | 2022-11-28 | 2026-09-09 | 2022-11-28, 2023-10-21, 2026-08-06 |
| F2 | Liquidation breaks | Sharp long-liquidation drops in a bullish context are normally bought, so they are not chased unless they take out support. Profits on them are booked early. The mirror holds for short-covering rallies in a bearish context. | 375 | 588 | 2022-11-13 | 2026-09-20 | 2022-11-14, 2024-01-09, 2026-07-19 |
| F3 | Absorption sequence | Aggressive orders repeatedly absorbed by passive limit orders at a level precede a move the other way. The tell is effort without result at a level that already matters. | 258 | 351 | 2022-11-15 | 2026-09-13 | 2022-11-24, 2023-08-14, 2026-09-13 |
| F4 | Trend day cautions | On a trend day, consolidation at the extreme tends to resolve with the trend. A market that has moved too far too fast slows down, and fading it is as poor as chasing it. | 28 | 32 | 2022-11-21 | 2026-08-12 | 2023-09-19, 2026-04-08, 2026-08-09 |
| F5 | Periods of the session | The regular session is read in lettered 30-minute periods. The period where change took place, and the last period's behaviour, are named references. | 732 | 1,779 | 2022-11-06 | 2026-09-16 | 2022-11-06, 2023-09-21, 2026-08-11 |
| F6 | Closing strength or weakness | The close relative to the day's value and to the final target is information for the next day. A first close beyond a final target after a long run without one is a change in dynamics. | 167 | 223 | 2022-11-14 | 2026-08-30 | 2023-12-07, 2024-07-02, 2026-06-28 |
| F7 | Trade location | Resistance is where longs take profit, not where they start. Entering at the extremes of an emotional move is how traders get trapped. The faster price reaches a level, the more caution for late entries. Do not short in the hole, even when sellers are holding the gap. | 1,010 | 2,520 | 2022-11-13 | 2026-09-20 | 2022-11-13, 2023-10-30, 2026-08-27 |
| F8 | Counter-trend discipline | Fading a trend is allowed only on evidence of failure by the trending side, not on price alone. | 214 | 263 | 2022-11-13 | 2026-09-20 | 2022-11-15, 2024-08-22, 2026-07-23 |
| F9 | VWAP references | The full-session VWAP is a reliable pullback reference on a directional day. Weekly and monthly VWAP, and VWAP anchored at a major high or low, are swing references. | 219 | 280 | 2022-11-28 | 2026-09-05 | 2022-12-28, 2024-02-14, 2026-03-11 |
| F10 | Scheduled events | Data releases and central bank days raise the odds of moves beyond the intraday targets. The plan stays valid but size and patience change. Positions are flattened around half an hour before a scheduled release, the market's response is read rather than the number itself, and option expiry sets up erratic action. | 382 | 660 | 2022-09-25 | 2026-09-20 | 2022-12-11, 2023-10-31, 2026-09-13 |
| F11 | Repeated tests and pace | A level weakens each time it is tested. When it gives way, a jump in pace shows stops being run, and a move that lacks pace shows no initiative behind it. | 143 | 161 | 2022-11-16 | 2026-09-17 | 2022-11-16, 2023-01-15, 2026-03-04 |
| F12 | Level polarity follows the trend | In an uptrend the setups worth taking are longs at intraday bearish levels, and in a downtrend shorts at intraday bullish levels. The level ladder is filtered by the prevailing direction before it is traded. | 35 | 36 | 2023-06-24 | 2026-08-16 | 2023-06-24, 2025-08-24, 2026-06-03 |

### The plan frame: pivot, targets, extremes (`G`)

| id | concept | statement | posts | sentences | first seen | last seen | clearest examples |
|---|---|---|---|---|---|---|---|
| G1 | The pivot | Each day and week has one pivot, taken from a structural reference (a spike base, a low volume node, an initial balance edge, an afternoon pullback low, the prior week's high or low, a VPOC, a value area edge, a gap). Above it favours strength, below it weakness. | 1,167 | 3,679 | 2022-09-07 | 2026-09-20 | 2022-11-13, 2023-08-13, 2026-08-25 |
| G2 | Target ladder | From the pivot, two or three targets are given each way, each reached by breaking and holding, or gaining acceptance beyond, the one before. The last is reached only under sustained pressure. In difficult conditions the ladder is worked level to level rather than held for the far target. | 1,160 | 9,426 | 2022-11-13 | 2026-09-20 | 2022-11-15, 2024-01-21, 2026-09-20 |
| G3 | No chasing beyond the final target | Beyond the final target the move is not chased and profits are booked. This holds even if the move continues. | 956 | 4,674 | 2022-11-13 | 2026-09-20 | 2022-11-15, 2023-09-18, 2026-06-08 |
| G4 | Weekly, monthly, and yearly extremes | Model-derived extremes bound the expected range. Reached early in the period they argue against chasing. A change in the bigger picture needs acceptance beyond one, preferably a close of that period beyond it. An extreme is where the emotional cost of being wrong is smallest, whatever the timeframe. | 548 | 1,557 | 2022-09-04 | 2026-09-20 | 2022-11-13, 2024-04-14, 2026-09-05 |
| G5 | Support and resistance areas | Zones, not lines, usually ending at an extreme, where responsive activity is expected. Each is crucial for one side to defend. | 636 | 1,568 | 2022-11-13 | 2026-09-20 | 2022-11-13, 2024-03-11, 2026-09-05 |
| G6 | Confluence | A level gains weight when independent references coincide: moving averages, retracements, percentage correction levels, round numbers, prior all-time highs, VWAPs. No single input decides. A level, or a correlation, is one piece of information. | 556 | 925 | 2022-11-13 | 2026-09-20 | 2022-11-13, 2025-02-11, 2026-08-02 |
| G7 | What counts as a hold | A level is broken by 30-minute closes and by value building beyond it, not by tails through it. | 174 | 190 | 2022-11-15 | 2026-09-14 | 2023-01-02, 2025-03-12, 2026-03-30 |
| G8 | Cross-market confirmation (VIX) | A break is confirmed or doubted by the volatility index holding beyond its own level. Deferred for BookSmart, D577. | 965 | 5,674 | 2022-11-15 | 2026-09-20 | 2022-11-15, 2023-10-27, 2026-09-13 |
| G9 | Cross-index comparison | Related indices are compared at matching references. One index failing to confirm another's break, or lagging inside its own balance, is relative weakness and a warning on the leader's break. | 217 | 257 | 2022-10-10 | 2026-09-20 | 2023-05-15, 2025-04-20 |
| G10 | Targets scale to conditions | The target expectation is set by context. A slow grind or a counter-trend trade gets modest targets; a favourable context is the case for leaving runners. | 22 | 24 | 2023-02-06 | 2026-09-17 | 2023-02-06, 2023-03-07, 2026-04-09 |
| G11 | Levels are the invalidation frame | A level's first job is to say where a scenario is wrong. Levels also gauge the state of the market and where the auction resolves next. They are marked before the session and are the primary frame, though new ones form intraday, and engagement is limited to them. | 116 | 124 | 2022-12-01 | 2026-08-05 | 2022-12-09, 2024-05-06, 2026-06-29 |

### Reading the participants (`H`)

| id | concept | statement | posts | sentences | first seen | last seen | clearest examples |
|---|---|---|---|---|---|---|---|
| H1 | Weak hands and strong hands | Moves driven by short covering or by weak-handed short-term traders do not shift value and do not last. A flush can strengthen a market by replacing weak holders with strong ones at better prices. In a downtrend a rally weakens the market further by consuming the buying interest that was left. | 311 | 477 | 2022-11-13 | 2026-09-17 | 2022-11-19, 2024-08-06, 2026-09-01 |
| H2 | Strength read from what was allowed | A side's strength is inferred from what it failed to prevent: a gap filled, a level lost, structure left unfilled. A stronger side would not have allowed it. | 658 | 939 | 2022-11-13 | 2026-09-20 | 2022-11-17, 2024-07-08, 2026-08-15 |
| H3 | Both sides' objectives | Each plan states what buyers need and what sellers need around one line in the sand, so either outcome is prepared for. When neither side reaches its objective the market chops, and a scenario is abandoned the moment it is invalidated. | 448 | 638 | 2022-10-17 | 2026-09-20 | 2022-11-13, 2023-03-12, 2025-11-06 |
| H4 | Delta and footprint as evidence | Aggressive buying or selling seen in delta or the footprint is weighed by its result. Heavy aggression that goes nowhere becomes fuel for the other side. | 424 | 745 | 2022-11-06 | 2026-09-17 | 2022-11-06, 2024-09-30, 2026-09-13 |
| H5 | Standing aside | An uneventful day with unchanged context needs no trade and no new analysis. In emotional conditions stepping back is a position. No interest in longs is not a reason to look for shorts. Thin liquidity is a reason to stand aside, and reducing size is the least of the answers. | 484 | 589 | 2022-11-14 | 2026-09-20 | 2022-11-15, 2024-05-22, 2026-08-05 |
| H6 | Graded responses | For one event, the reactions open to a side are ranked from strongest to weakest before it happens. Which one occurs is the measurement of that side. | 60 | 78 | 2023-11-29 | 2025-11-11 | 2024-02-23, 2024-05-29, 2024-09-11 |
| H7 | Footprint imbalance levels | Stacked imbalances in the footprint mark intraday references. They are read by how price reacts when it returns to them, not by their size when they printed. | 2 | 2 | 2022-11-15 | 2022-11-24 | 2022-11-15 |

### Practice and discipline (`I`)

| id | concept | statement | posts | sentences | first seen | last seen | clearest examples |
|---|---|---|---|---|---|---|---|
| I1 | Capital preservation comes first | The first job is to still be trading tomorrow. Size and exposure are set by what survives a wrong read, not by what a right read would earn. | 3 | 4 | 2022-12-11 | 2023-01-11 |  |
| I2 | Adapt, because the edge decays | The fade that worked for two days fails on the third. Conditions change faster than a rule, so the approach is revised against what the market is doing now. | 43 | 49 | 2022-11-29 | 2026-03-22 | 2022-11-29, 2023-05-15, 2026-02-09 |
| I3 | Navigate day by day | The session is navigated as it develops rather than predicted in advance. A plan states conditions and responses, not a forecast. | 94 | 105 | 2023-03-26 | 2026-09-20 | 2023-03-27, 2025-01-15, 2026-09-20 |
| I4 | Context before setup | Contextual awareness is the single largest factor in the result. A setup read without the context that frames it is a coin toss with extra steps. | 12 | 12 | 2022-12-19 | 2026-05-11 | 2023-06-20 |
| I5 | Process after the session | The mistake is reviewed and then left alone. There is always another session, and dwelling on the last one is what costs the next. | 22 | 22 | 2022-12-14 | 2026-06-11 | 2022-12-14, 2023-05-11 |

## Shape of the method, for phase 4

Read together, the rows are one procedure and not a list of indicators:

1. State each timeframe: one-time framing or an N-bar balance, with the price that ends it (B1 to B6).
2. Rank the references that earlier sessions left behind: distributions and the nodes between
   them, single prints, poor and excess extremes, gaps, spike bases, carried-forward business,
   prior value (D1 to D14, E1 to E7).
3. Choose one pivot from those references (G1) and ladder the targets either side (G2 to G5),
   weighting a level by confluence (G6).
4. At each level, test acceptance against rejection (A3, A10, G7). Read the test through effort and
   result (A9, F3, H4), and through what each side allowed (H2).
5. Apply the conditional rules: balance rules (C1 to C9), gap rules (E2), spike rules (D12),
   afternoon correction (F1), liquidation breaks (F2), no chasing past the last target (G3, F7).

The static profile levels (VPOC and the value area) are one input to step 2. Most of the method's
weight is in the structure left behind by prior sessions and in the acceptance test.

## Where the pivot comes from (G1 census)

⚠️ **Superseded 2026-09-23 by a read of every description, plan section 23.1.** The census the
read supports is 666 typed posts, with the spike base first at 108 (16.2%) and the prior day second
at 94 (14.1%). 272 posts have no pivot sentence, 111 give the level with no description, and 222
only narrate. The classifier's first version, below, took "below" and "flow" for a prior-day
extreme and a period named as a time for the initial balance, and had no row for a level named
for what order flow did there (32 posts). The doctrine's section 3 carries the read's table, split
by year. **The reason this section gave for the 272 is half wrong:** they are early posts (250 of
the 272 are from 2022 and 2023), but their plan isn't in the chart image, since only 59 of them
carry an image and none of the 111 from 2022 does. The table and text below are kept as the record
of the first census.

`D:\vpx-work\pivot_census.py` reads the first sentence in each post that gives the pivot a type.
734 posts type it in text. 272 posts have no pivot sentence, 89 give a price with no type, and 176
only narrate what happened at the level.
When a description names two types, the first type in the script's `TYPES` list that matches
wins, so a spike base that is also a prior low counts as a spike base. The table below is sorted
by count, which is not that order.

⚠️ **Corrected 2026-09-22: the first version of this table carried two precedence defects in the
script, found while checking the doctrine against it.** `balance` matched every "initial balance",
so 29 initial balance pivots were counted as balance edges; and the prior-day row's bare
`high|low` sat ahead of `poor (high|low)`, so 12 poor or excess extremes were counted as prior-day
extremes. The fix is a lookbehind on `balance` and moving the excess row ahead of the prior-day
row. Nothing else moved, and the total is still 734. Before, for the record: prior day 156
(21.3%), balance edge 67 (9.1%), initial balance 40 (5.4%), excess 4 inside a merged row of 13.

| reference type the pivot is taken from | posts | share of 734 |
|---|---|---|
| Prior day or week high, low, close, or settlement | 144 | 19.6% |
| Spike base | 98 | 13.4% |
| Edge of a distribution | 75 | 10.2% |
| Initial balance or a single period's extreme | 69 | 9.4% |
| Afternoon pullback low or rally high | 52 | 7.1% |
| Value area high or low | 47 | 6.4% |
| Low volume node | 41 | 5.6% |
| Higher-timeframe or other named level | 40 | 5.4% |
| Edge of a balance | 38 | 5.2% |
| High volume node or VPOC | 27 | 3.7% |
| Single prints | 20 | 2.7% |
| All-time high | 18 | 2.5% |
| Excess or a poor extreme | 16 | 2.2% |
| Gap | 16 | 2.2% |
| Weekly, monthly, or yearly extreme | 13 | 1.8% |
| Where change took place (origin of a break) | 11 | 1.5% |
| Opening level | 7 | 1.0% |
| VWAP | 2 | 0.3% |

The three static profile levels (VPOC, value area high, value area low) supply 10.1% of the
pivots. Session structure supplies most of the rest: prior extremes, spike bases, distribution
edges, the initial balance and period extremes, and the afternoon correction. Low volume nodes grew
from 5 posts in 2025 to 21 in 2026, and value area edges from 10 to 19. This is a count of what
one practitioner chooses, so its label is *convention*. It says nothing yet about which type
works on our tape.

## How version 2 was decided

Version 1 held 72 concepts in 8 families and left 2,191 sentences matching no concept. Phase 3c
sent all 2,191 through the harvest in 15 batches and labelled every one. The result:

| label | sentences | share | what it means |
|---|---|---|---|
| INSTANCE | 945 | 43.1% | One day's application of a rule the register already holds, with the rule never restated |
| ID | 824 | 37.6% | Carries an existing concept in wording the v1 regex missed |
| FRAME | 221 | 10.1% | Greeting, sign-off, or housekeeping |
| NEW | 166 | 7.6% | A claim with no home in v1 |
| NUANCE | 35 | 1.6% | Sharpens an existing row |

So 80.7% of the residual was the register already speaking, in words its regexes did not catch.
That is the saturation evidence: after 43,759 sentences the corpus is repeating itself, and the
201 rows needing a decision are 0.5% of it.

Adjudicating those 201 produced 16 new rows and 26 folds. Residual fell to 2,014.

### The 16 new rows

| id | why it could not fold into an existing row | evidence |
|---|---|---|
| A11 | A3 tests acceptance at a level and G3 says not to chase past the last target. Neither states the auction's own stopping condition, which is the response it eventually attracts | 12 posts |
| A12 | An explicit refusal of a framing, repeated verbatim as a standing reminder. It rules out a whole class of indicator language in a brief | 7 posts, 2026 |
| C10 | C1 says go with the break and C2 covers the break that fails. This is the balance that never breaks at all, which is the commonest case and had no row | 22 posts |
| C11 | Holding time, not direction. The largest single cluster in the sheet, and it has a market input (the balance state), so it is not family I | 31 posts, 16 sheet rows |
| D15 | The negative rule for an instrument we ship. Resting size is not a level, though it can confirm one, and thin liquidity argues for less activity | 10 posts |
| E8 | E6 names the overnight references. This is the session-weight claim: the work can be finished before the regular session opens, and a large overnight move tends to leave a quiet one | 53 posts |
| F12 | F8 governs whether to fade. This governs which levels to take setups at once the trend is known, which is a filter on the ladder rather than on the entry | 35 posts |
| G10 | Target size as a function of context, which G2's ladder does not carry | 22 posts |
| G11 | The second largest cluster. A level's first job is to say where a scenario is wrong; levels also gauge state, are marked before the session, and bound where engagement happens | 116 posts |
| H6 | Ranking the responses open to a side before the event, so the one that happens is a measurement. Next to H2, which reads strength after the fact | 60 posts |
| H7 | Footprint imbalances as standing intraday references | 2 posts in text. The "19 in the image captures" given here has no instrument that reproduces it; the images give one level (plan section 23.3) |
| I1 to I5 | Practice and discipline, with no market input: capital first, adapt, navigate day by day, context before setup, and the process after the session | 174 posts across the five |

Family `I` was provisionally scoped at 12 harvest rows. The full harvest puts more than half the
166 NEW sentences there, which settles it as a family rather than a footnote. No rule can be built
on these rows. They are for the manuals and for the tone of a brief.

### The 26 folds

A1, A4, A10, B1, C2, C4, D2, D5, D7, D8, D9, D10, D14, E2, E4, E5, E7, F1, F7, F10, G2, G4, G6,
H1, H3, and H5 each gained a sentence. `D:\vpx-work\register_v2_patch.py` holds the exact text and
applies it by anchoring on the tail of each existing statement, so a fold that does not match
exactly once aborts the run.

Three are worth naming because they cross families or contradict something:

- **D5 gained "a single print functions as a gap does."** That is a definitional link between
  families D and E, and it means the gap rules in E2 are available to single prints.
- **D7 gained the session restriction**, that repair generally counts only in the regular session
  though an overnight fill carries some weight. One sheet row says instead that a reference being
  cleaned up gives opportunity in either session. Both are in the statement, and the tension is
  deliberate rather than resolved. Four posts support the restriction, one the exception.
- **D15 and the D8 fold disagree in tone and not in substance.** Several daily lows close together
  mark resting liquidity, which makes an area weak. Resting liquidity does not by itself make a
  level. Together they say what the book is good for, which is confirming a level that already
  matters rather than creating one.

One sheet row was rejected. Row 53 compares two reference types by how readily they fill, and
names neither, so the claim cannot be recovered from the sentence.

### What the two readers agreed on

The H5 point and the D8 point were each reached twice, by routes that did not share a reader: once
in the main thread's second full read, and once in the Muse harvest. On batch 01 the GLM and Muse
labels agree on 80% by class and 75% exactly. That is the evidence the harvest labels can carry
version 2.

## Open, after version 2

- Phase 2b image callouts are now CLOSED against 628 captures, which is 38% of the images. The
  novelty rate falls to 4.0% and the last 50 images add one repeating uncovered phrase, and each
  chart term that looked like a gap turns out to be stated by a row already. So the captures are
  not expected to add a concept.
  ⚠️ **The rest of this item said the captures also carry the pivot type for the 272 posts that do
  not state it in text, so the G1 census would be rerun when they were in. That is REFUTED.** The
  chart labels the pivot with a price and not with the reference it is taken from, and 431 of the
  496 captures giving it a legible price have no second label at that price, so the type cannot be
  matched out of the chart. The G1 census below is final: the 272 are posts where the type is not
  recorded anywhere. Measured 2026-09-22, in section 18.3 of
  `tasks/vp-specialist-upgrade-2026-09-21.md`.
- ~~H7 scores 2 posts in text against 19 in the captures. It is the one row whose weight rests on
  the image pass rather than the prose.~~ **Refuted 2026-09-23 (plan section 23.3).** No
  instrument reproduces the 19, and H7's own pattern matches no capture line. Of the 183 captures
  naming an imbalance, 180 use the auction sense, which A1's lifecycle fold now carries; one prints
  per-price delta, evidence for H4 and F3; and two label one order flow level in February 2023. H7
  rests on its 2 posts of text.
- Rows G8 (volatility index) and G9 (cross-index) are ES-specific as written. D577 defers G8.
  Whether G9 has a GC analogue is a phase 5 question.
- The 945 INSTANCE sentences are the untouched resource here. Each is a dated application of a
  named rule, which is what a backtest needs and what no other part of this corpus supplies.
