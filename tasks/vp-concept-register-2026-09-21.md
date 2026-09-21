# Volume profile concept register, v1 (2026-09-21)

Deliverable 2 of `tasks/vp-specialist-upgrade-2026-09-21.md`. It is a research record. Nothing in
it is implemented, and nothing here changes `skills/`, `config/`, `src/` or `tests/`.

## What this is

Every distinct concept, rule and heuristic found so far in the practitioner corpus (1,271 posts,
2022-09 to 2026-09), each stated once. The statements are my paraphrase and are written for any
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

## Sentence accounting (contract check 3), as of v1

| class | sentences | share |
|---|---|---|
| Boilerplate (template seen 10+ times) that states a register concept | 14,725 | 33.7% |
| Boilerplate that states none: disclaimers, titles, navigation | 4,861 | 11.1% |
| Other prose that matches at least one register concept | 20,447 | 46.7% |
| Other navigation, titles, contract notices | 1,535 | 3.5% |
| Residual: instance narration, or a concept not yet in the register | 2,191 | 5.0% |
| Total | 43,759 | 100% |

The residual, as a share of non-boilerplate prose by half-year of corpus, is 10.4%, 13.6%, 10.3%,
7.8%, 8.0%, 8.1%, 7.2%, 7.2%, 8.3%. It does not grow with time, which agrees with the vocabulary
curve. The residual sentences are in `D:\vpx-work\unmatched.tsv` and are the input to phase 3c.

**Two limits, stated so they are not read as coverage.** A match says the sentence uses a known
concept's vocabulary; it does not prove the sentence carries nothing else. The residual harvest
and a second full-read sample (to reach the contract's 5%) are what test that, in phases 3c and
3d. The boilerplate that matches no concept was checked by reading its whole template list.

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
| A1 | Balance and imbalance alternate | A market agrees on value (balance) or is moving to find it (imbalance). Fading deviations works in balance and stops working once a move away gains acceptance. | 331 | 411 | 2022-10-16 | 2026-09-16 | 2022-10-16, 2024-06-30, 2026-09-16 |
| A10 | Reclaim and negation | A break is negated when the broken level is reclaimed and held. Gaining traction beyond a level, or failing to, is the running test of every reference in the plan. | 844 | 1,923 | 2022-11-09 | 2026-09-20 | 2022-11-13, 2026-01-29, 2026-09-20 |
| A2 | Responsive versus initiating activity | Price is above, within, or below value. Buying below value and selling above it is responsive (expected). Buying above value and selling below it is initiating (unexpected) and is what breaks a balance. | 994 | 1,997 | 2022-10-05 | 2026-09-20 | 2022-11-15, 2024-05-28, 2026-09-14 |
| A3 | Acceptance versus rejection | A new price is accepted when time and volume build there and rejected when price leaves it quickly. Every break is watched for continuation or the lack of it. | 1,003 | 2,611 | 2022-10-05 | 2026-09-20 | 2022-11-13, 2024-08-24, 2026-09-10 |
| A4 | Value follows price, or price returns to value | After a directional move, the test is whether the value area and VPOC migrate with price. Higher or unchanged value confirms an up move; value left behind says the move is likely to retrace. | 373 | 536 | 2022-10-24 | 2026-09-17 | 2022-11-27, 2025-08-14, 2026-09-06 |
| A5 | Control of the auction | One side holds short-term control relative to a named reference (a low volume node, a gap, a distribution). Control changes only when that reference is lost with acceptance. | 217 | 245 | 2022-09-23 | 2026-09-10 | 2022-11-14, 2024-01-28, 2026-09-10 |
| A6 | Bias holds until proven otherwise | A consolidation after a breakout keeps the breakout's direction as the default. The default is dropped only on evidence, normally acceptance back inside the prior balance. | 74 | 83 | 2022-11-29 | 2026-08-16 | 2022-11-29, 2025-08-11, 2026-08-12 |
| A7 | Market-generated information | In balance the auction waits for new information. Conflicting reads (for example a weak close with unchanged value) are stated as conflicts and resolved by where value develops next. | 144 | 156 | 2023-03-26 | 2026-09-20 | 2023-03-26, 2025-05-29, 2026-05-31 |
| A8 | What actually shifts the tone | A pullback or a fill of structure is not bearish on its own. The tone shifts only when price is accepted back inside the prior balance or lower distribution. | 214 | 252 | 2022-09-07 | 2026-09-13 | 2022-11-20, 2025-07-29, 2026-09-10 |
| A9 | Effort versus result | Aggressive effort that fails to move price is information for the other side. Selling that cannot shift an uptrend implies continuation; buying that cannot lift price is what a counter-trend trade needs. | 315 | 474 | 2022-11-15 | 2026-09-13 | 2022-11-15, 2025-06-16, 2026-09-13 |

### Timeframe state: one-time framing and balance (`B`)

| id | concept | statement | posts | sentences | first seen | last seen | clearest examples |
|---|---|---|---|---|---|---|---|
| B1 | One-time framing | One-time framing up is a run of bars with higher lows; down is a run with lower highs. It is tracked on the daily, weekly and monthly bar, and it ends at the prior bar's low (or high). | 624 | 1,585 | 2022-09-07 | 2026-09-20 | 2022-11-13, 2024-01-21, 2026-09-10 |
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
| C2 | Look above or below and fail | A break that does not continue is a failed breakout. It targets the opposite side of the balance, often a full traverse, and traps the inventory that went with the break. | 517 | 794 | 2022-11-14 | 2026-09-20 | 2022-12-09, 2024-10-12, 2026-08-23 |
| C3 | Balance edges are support and resistance | The top of a balance is resistance and the bottom is support until proven otherwise. Opening at an edge needs initiative to break it; without initiative the responsive side takes price back. | 597 | 1,092 | 2022-09-23 | 2026-09-20 | 2022-11-14, 2024-01-10, 2026-09-20 |
| C4 | Balance range extension targets | After a clean break the targets are 50% and 100% of the balance range projected from the broken edge. | 87 | 111 | 2022-12-04 | 2026-08-15 | 2023-01-04, 2024-01-25, 2025-10-05 |
| C5 | Breakout quality | A breakout that follows consolidation at the edge is stronger than one that arrives after a long run with shallow pullbacks. A lacklustre breakout that leaves a poor extreme is suspect. | 48 | 53 | 2022-12-13 | 2026-09-15 | 2024-01-10, 2026-03-23, 2026-04-08 |
| C6 | What the losing side would prefer | The side against the trend wants an immediate continuation that fails, because a failed break gives a strong counter-move. An immediate pullback without a failed break tends to meet reloading trend traders. | 95 | 106 | 2022-11-20 | 2026-07-20 | 2022-12-18, 2023-10-21, 2025-12-08 |
| C7 | Trapped inventory | A break out of a balance leaves everyone who traded inside it on the wrong side. The size of that trapped inventory (days or weeks of it) is part of the case for continuation, or for the squeeze if the break fails. | 202 | 254 | 2022-11-17 | 2026-09-17 | 2022-11-24, 2025-07-30, 2026-09-13 |
| C8 | Value area traverse | Acceptance back inside a value area (a day's, a week's, a composite's, the year's) targets the other side of that value area. | 201 | 239 | 2022-11-16 | 2026-08-30 | 2022-12-29, 2024-02-20, 2026-07-14 |
| C9 | Moves start from high volume | Directional moves are often launched from a high volume node, the centre of a balance. Regaining or losing that node is each side's first objective. | 72 | 84 | 2022-12-27 | 2026-05-20 | 2022-12-27, 2024-06-30, 2026-05-20 |

### Profile structure (`D`)

| id | concept | statement | posts | sentences | first seen | last seen | clearest examples |
|---|---|---|---|---|---|---|---|
| D1 | VPOC as fair price and magnet | The volume point of control is the most traded price and the fairest price of the period. With no initiative in the market it attracts price, and price tends to consolidate once it is tagged. | 493 | 680 | 2022-11-13 | 2026-09-20 | 2022-11-13, 2024-06-26, 2026-07-06 |
| D2 | Short, medium and long-term value | The 5-day, 20-day and 90-day VPOC stand for short, medium and long-term value. A shift of the 5-day VPOC toward a move confirms it. A price far from both is overextended and is not chased. | 373 | 467 | 2023-01-30 | 2026-09-20 | 2023-04-02, 2024-07-16, 2026-05-27 |
| D3 | Naked and stacked VPOCs | A prior VPOC that was never revisited stays a target. Several weekly VPOCs stacked at one price make a stronger reference than one. | 116 | 140 | 2022-11-13 | 2026-09-20 | 2022-11-13, 2023-10-25, 2025-12-14 |
| D4 | High and low volume nodes | A high volume node attracts price and marks balance. A low volume node separates two distributions, acts as support or resistance, and defines who is in control. A low volume area tends to fill to the next high volume area. | 463 | 785 | 2022-11-13 | 2026-09-20 | 2022-11-13, 2025-10-06, 2026-09-14 |
| D5 | Single prints | Single prints mark the period where initiative entered and separate distributions. A strong market does not fill them; filling them is a technical fill. The period that made them is where change took place. | 456 | 790 | 2022-11-14 | 2026-09-20 | 2022-11-17, 2023-12-07, 2026-09-05 |
| D6 | Distributions and trend days | A trend day builds two or more distributions split by single prints. Holding the newest distribution is strength; acceptance back into the older one is weakness. A quiet day after a trend day is digestion, not failure. | 710 | 1,883 | 2022-10-03 | 2026-09-20 | 2022-11-20, 2025-05-04, 2026-08-25 |
| D7 | Poor structure and its clean-up | Fast, emotional moves leave poor structure. The stronger the trend the less likely it is revisited soon, so it matters only once weakness shows. Failure to fill it is a sign of strength, and a partial fill measures how weak the pullback was. | 497 | 823 | 2022-11-13 | 2026-09-08 | 2022-11-14, 2023-11-11, 2026-09-08 |
| D8 | Poor or weak high and low | An extreme with no excess (several bars or days ending at nearly the same price) is unfinished and likely to be revisited. Repeated poor lows in an uptrend say the sellers are weak-handed. | 287 | 438 | 2022-11-13 | 2026-09-20 | 2022-11-13, 2023-09-28, 2026-09-20 |
| D9 | Excess | A tail of fast rejection at an extreme signals the end of one auction and the possible start of another. It stands until price is accepted back through it, which negates it. Its midpoint is a reference. | 395 | 625 | 2022-10-16 | 2026-09-20 | 2022-10-16, 2024-06-10, 2026-09-05 |
| D10 | Unfinished business carried forward | An extreme without excess, or an overnight high or low never tested in regular hours, is carried forward as a reference until cleaned up. | 272 | 384 | 2022-11-13 | 2026-09-05 | 2022-11-14, 2023-11-16, 2026-05-07 |
| D11 | Profile shape | A P-shape is short covering (or, in an uptrend with no excess, an auction not yet finished). A b-shape is long liquidation. The question after either is whether stronger hands replaced the ones flushed out. | 286 | 441 | 2022-11-13 | 2026-09-15 | 2022-11-29, 2024-05-28, 2026-08-25 |
| D12 | Closing spike and spike base | A late move away from the day's value is a spike. The next session accepts it by holding beyond the spike base, or rejects it by trading back through the base. | 314 | 724 | 2022-11-13 | 2026-08-20 | 2022-11-13, 2024-03-26, 2026-08-02 |
| D13 | Composite profiles | Profiles are composed over the current balance, N days or weeks, the year to date, or from a major high. Their value area edges and nodes are used as pivots and targets. | 178 | 247 | 2022-11-13 | 2026-09-20 | 2022-11-20, 2024-01-07, 2026-09-14 |
| D14 | Prior period value references | The prior day's and week's value area high, value area low and VPOC are standing references. Opening and building value inside or outside them frames the day. | 257 | 434 | 2022-11-13 | 2026-09-20 | 2023-01-17, 2025-10-21, 2026-09-09 |

### Gaps, opens, and the overnight session (`E`)

| id | concept | statement | posts | sentences | first seen | last seen | clearest examples |
|---|---|---|---|---|---|---|---|
| E1 | True gap | A true gap is a regular-hours open completely outside the prior day's range. An open outside value but inside range is not one. | 409 | 709 | 2022-11-15 | 2026-09-17 | 2022-11-15, 2024-10-29, 2026-09-09 |
| E2 | Gap rules | A strong side does not let its gap fill. A prompt fill is the first sign of weakness, failure to regain the open is the second, and acceptance back inside the prior range is the worst outcome for the gap's side. A gap that holds and goes keeps that side in control. | 377 | 621 | 2022-11-15 | 2026-09-05 | 2022-11-22, 2024-05-29, 2026-08-05 |
| E3 | Unfilled gaps | An unfilled gap stays a target and a reference, named by direction. Consecutive gaps in one direction raise the odds of a correction. | 365 | 573 | 2022-11-13 | 2026-09-20 | 2022-11-13, 2024-02-02, 2026-09-10 |
| E4 | Inventory correction | Overnight positioning that is one-sided into the open tends to correct early. The correction is not a reversal unless price is accepted back inside the prior day's range. | 178 | 253 | 2022-11-17 | 2026-09-17 | 2022-11-17, 2025-04-14, 2026-09-05 |
| E5 | Open location | The open is read against the prior day's range and value, the week's range, the balance, and the nearest distribution. The same level means different things depending on which side of it the market opens. | 389 | 507 | 2022-11-14 | 2026-09-20 | 2022-11-14, 2025-02-23, 2026-07-23 |
| E6 | Overnight references | The overnight high and low, and all-time highs printed overnight, are references for the regular session. A holiday session is treated as overnight. | 748 | 1,374 | 2022-09-23 | 2026-09-15 | 2022-11-17, 2024-07-02, 2026-07-23 |
| E7 | Initial balance | The first hour's range is the initial balance. A narrow one, a failure to gain traction outside it, or an extension beyond it, characterises the day. Its high and low are used as pivots. | 386 | 531 | 2022-11-15 | 2026-09-20 | 2022-11-28, 2025-07-21, 2026-09-20 |

### Intraday behaviour and setups (`F`)

| id | concept | statement | posts | sentences | first seen | last seen | clearest examples |
|---|---|---|---|---|---|---|---|
| F1 | Afternoon pullback low and rally high | When one side controls the day (a gap that held, initial balance and overnight extreme taken, value clearly moved), the afternoon counter-move is an inventory correction that offers a with-trend entry, best with VWAP confluence. The level is then a reference for following days. | 217 | 319 | 2022-11-28 | 2026-09-09 | 2022-11-28, 2023-10-21, 2026-08-06 |
| F2 | Liquidation breaks | Sharp long-liquidation drops in a bullish context are normally bought, so they are not chased unless they take out support. Profits on them are booked early. The mirror holds for short-covering rallies in a bearish context. | 375 | 588 | 2022-11-13 | 2026-09-20 | 2022-11-14, 2024-01-09, 2026-07-19 |
| F3 | Absorption sequence | Aggressive orders repeatedly absorbed by passive limit orders at a level precede a move the other way. The tell is effort without result at a level that already matters. | 258 | 351 | 2022-11-15 | 2026-09-13 | 2022-11-24, 2023-08-14, 2026-09-13 |
| F4 | Trend day cautions | On a trend day, consolidation at the extreme tends to resolve with the trend. A market that has moved too far too fast slows down, and fading it is as poor as chasing it. | 28 | 32 | 2022-11-21 | 2026-08-12 | 2023-09-19, 2026-04-08, 2026-08-09 |
| F5 | Periods of the session | The regular session is read in lettered 30-minute periods. The period where change took place, and the last period's behaviour, are named references. | 732 | 1,779 | 2022-11-06 | 2026-09-16 | 2022-11-06, 2023-09-21, 2026-08-11 |
| F6 | Closing strength or weakness | The close relative to the day's value and to the final target is information for the next day. A first close beyond a final target after a long run without one is a change in dynamics. | 167 | 223 | 2022-11-14 | 2026-08-30 | 2023-12-07, 2024-07-02, 2026-06-28 |
| F7 | Trade location | Resistance is where longs take profit, not where they start. Entering at the extremes of an emotional move is how traders get trapped. The faster price reaches a level, the more caution for late entries. | 1,010 | 2,520 | 2022-11-13 | 2026-09-20 | 2022-11-13, 2023-10-30, 2026-08-27 |
| F8 | Counter-trend discipline | Fading a trend is allowed only on evidence of failure by the trending side, not on price alone. | 214 | 263 | 2022-11-13 | 2026-09-20 | 2022-11-15, 2024-08-22, 2026-07-23 |
| F9 | VWAP references | The full-session VWAP is a reliable pullback reference on a directional day. Weekly and monthly VWAP, and VWAP anchored at a major high or low, are swing references. | 219 | 280 | 2022-11-28 | 2026-09-05 | 2022-12-28, 2024-02-14, 2026-03-11 |
| F10 | Scheduled events | Data releases and central bank days raise the odds of moves beyond the intraday targets. The plan stays valid but size and patience change. | 382 | 660 | 2022-09-25 | 2026-09-20 | 2022-12-11, 2023-10-31, 2026-09-13 |
| F11 | Repeated tests and pace | A level weakens each time it is tested. When it gives way, a jump in pace shows stops being run, and a move that lacks pace shows no initiative behind it. | 143 | 161 | 2022-11-16 | 2026-09-17 | 2022-11-16, 2023-01-15, 2026-03-04 |

### The plan frame: pivot, targets, extremes (`G`)

| id | concept | statement | posts | sentences | first seen | last seen | clearest examples |
|---|---|---|---|---|---|---|---|
| G1 | The pivot | Each day and week has one pivot, taken from a structural reference (a spike base, a low volume node, an initial balance edge, an afternoon pullback low, the prior week's high or low, a VPOC, a value area edge, a gap). Above it favours strength, below it weakness. | 1,167 | 3,679 | 2022-09-07 | 2026-09-20 | 2022-11-13, 2023-08-13, 2026-08-25 |
| G2 | Target ladder | From the pivot, two or three targets are given each way, each reached by breaking and holding, or gaining acceptance beyond, the one before. The last is reached only under sustained pressure. | 1,160 | 9,426 | 2022-11-13 | 2026-09-20 | 2022-11-15, 2024-01-21, 2026-09-20 |
| G3 | No chasing beyond the final target | Beyond the final target the move is not chased and profits are booked. This holds even if the move continues. | 956 | 4,674 | 2022-11-13 | 2026-09-20 | 2022-11-15, 2023-09-18, 2026-06-08 |
| G4 | Weekly, monthly, and yearly extremes | Model-derived extremes bound the expected range. Reached early in the period they argue against chasing. A change in the bigger picture needs acceptance beyond one, preferably a close of that period beyond it. | 548 | 1,557 | 2022-09-04 | 2026-09-20 | 2022-11-13, 2024-04-14, 2026-09-05 |
| G5 | Support and resistance areas | Zones, not lines, usually ending at an extreme, where responsive activity is expected. Each is crucial for one side to defend. | 636 | 1,568 | 2022-11-13 | 2026-09-20 | 2022-11-13, 2024-03-11, 2026-09-05 |
| G6 | Confluence | A level gains weight when independent references coincide: moving averages, retracements, percentage correction levels, round numbers, prior all-time highs, VWAPs. | 556 | 925 | 2022-11-13 | 2026-09-20 | 2022-11-13, 2025-02-11, 2026-08-02 |
| G7 | What counts as a hold | A level is broken by 30-minute closes and by value building beyond it, not by tails through it. | 174 | 190 | 2022-11-15 | 2026-09-14 | 2023-01-02, 2025-03-12, 2026-03-30 |
| G8 | Cross-market confirmation (VIX) | A break is confirmed or doubted by the volatility index holding beyond its own level. Deferred for BookSmart, D577. | 965 | 5,674 | 2022-11-15 | 2026-09-20 | 2022-11-15, 2023-10-27, 2026-09-13 |
| G9 | Cross-index comparison | Related indices are compared at matching references. One index failing to confirm another's break, or lagging inside its own balance, is relative weakness and a warning on the leader's break. | 217 | 257 | 2022-10-10 | 2026-09-20 | 2023-05-15, 2025-04-20 |

### Reading the participants (`H`)

| id | concept | statement | posts | sentences | first seen | last seen | clearest examples |
|---|---|---|---|---|---|---|---|
| H1 | Weak hands and strong hands | Moves driven by short covering or by weak-handed short-term traders do not shift value and do not last. A flush can strengthen a market by replacing weak holders with strong ones at better prices. | 311 | 477 | 2022-11-13 | 2026-09-17 | 2022-11-19, 2024-08-06, 2026-09-01 |
| H2 | Strength read from what was allowed | A side's strength is inferred from what it failed to prevent: a gap filled, a level lost, structure left unfilled. A stronger side would not have allowed it. | 658 | 939 | 2022-11-13 | 2026-09-20 | 2022-11-17, 2024-07-08, 2026-08-15 |
| H3 | Both sides' objectives | Each plan states what buyers need and what sellers need around one line in the sand, so either outcome is prepared for. | 448 | 638 | 2022-10-17 | 2026-09-20 | 2022-11-13, 2023-03-12, 2025-11-06 |
| H4 | Delta and footprint as evidence | Aggressive buying or selling seen in delta or the footprint is weighed by its result. Heavy aggression that goes nowhere becomes fuel for the other side. | 424 | 745 | 2022-11-06 | 2026-09-17 | 2022-11-06, 2024-09-30, 2026-09-13 |
| H5 | Standing aside | An uneventful day with unchanged context needs no trade and no new analysis. In emotional conditions stepping back is a position. | 484 | 589 | 2022-11-14 | 2026-09-20 | 2022-11-15, 2024-05-22, 2026-08-05 |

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

`D:\vpx-work\pivot_census.py` reads the first sentence in each post that gives the pivot a type.
734 posts type it in text. 272 posts have no pivot sentence (mostly early posts whose plan is in
the chart image), 89 give a price with no type, and 176 only narrate what happened at the level.
When a description names two types, the first row below that matches wins, so a spike base that
is also a prior low counts as a spike base.

| reference type the pivot is taken from | posts | share of 734 |
|---|---|---|
| Prior day or week high, low, close, or settlement | 156 | 21.3% |
| Spike base | 98 | 13.4% |
| Edge of a distribution | 75 | 10.2% |
| Edge of a balance | 67 | 9.1% |
| Afternoon pullback low or rally high | 52 | 7.1% |
| Value area high or low | 47 | 6.4% |
| Low volume node | 41 | 5.6% |
| Higher-timeframe or other named level | 40 | 5.4% |
| Initial balance or a single period's extreme | 40 | 5.4% |
| High volume node or VPOC | 27 | 3.7% |
| Single prints | 20 | 2.7% |
| All-time high | 18 | 2.5% |
| Gap | 16 | 2.2% |
| Weekly, monthly, or yearly extreme | 13 | 1.8% |
| Where change took place (origin of a break) | 11 | 1.5% |
| Opening level, excess, VWAP | 13 | 1.8% |

The three static profile levels (VPOC, value area high, value area low) supply 10.1% of the
pivots. Structure from the prior session supplies most of the rest: its extremes, its spike base,
the edges of its distributions and balances, and its afternoon correction. Low volume nodes grew
from 5 posts in 2025 to 21 in 2026, and value area edges from 10 to 19. This is a count of what
one practitioner chooses, so its label is *convention*. It says nothing yet about which type
works on our tape.

## Open, for v2

- Phase 3c harvest of the 2,191 residual sentences, tagged to an id, or NEW, or INSTANCE.
- Phase 2b image callouts may add chart-only concepts; the saturation curve is reported at 25%.
  The captures also carry the pivot type for the 272 posts that do not state it in text.
- Rows G8 (volatility index) and G9 (cross-index) are ES-specific as written. D577 defers G8.
  Whether G9 has a GC analogue is a phase 5 question.

### Provisional adjudication for v2 (harvest at 3 of 15 batches)

The harvest has labelled 450 of the 2,191 residual sentences: 195 are instances of a rule with
no rule stated, 179 carry an existing id, 56 are frame text, and 28 need a decision (20 NEW and
8 NUANCE). `D:\vpx-work\harvest\adjudicate.tsv` holds the 28 with their sentences. Nothing below
is in the tables yet. Version 2 is written once, when the other 12 batches are in, and these
calls are provisional until then.

| proposed | statement | evidence so far |
|---|---|---|
| C10, new row | A balance that holds without breaking is more likely to fill its poor structure than to break out | 2 harvest rows (2023-06). Sits with the second-read nuance that the first guideline inside a balance is to fade the extremes |
| G10, new row | The target expectation is set by context. A slow grind or a counter-trend trade gets modest targets, and a favourable context is the case for leaving runners | 3 harvest rows (2023-02, 2023-03, 2023-06) |
| H6, new row | Graded responses. For one event, rank the reactions open to one side from strongest to weakest. The one that happens measures that side | 60 posts, found through the image callouts. Next to H2 |
| H7, new row | Footprint imbalance levels are intraday references, read by how price reacts on the return | 1 harvest row, 19 posts, 19 of 353 captures |
| Family `I`, new | Practice and discipline: preserve capital first; adapt, because the fade that worked for two days fails on the third; there is always another session; review the mistake and do not dwell on it | 12 harvest rows. No market input, so no rule can be built on them. They are for the manuals and for the tone of a brief |
| H5, fold | No interest in longs is not a reason to look for shorts. Standing aside misses some rallies and avoids more trouble | 3 harvest rows. The second full read found the same point on its own |
| D8, fold | Several daily lows close together mark resting liquidity below, which makes the area weak and not supportive | 1 harvest row. The second full read found the same cluster on its own |
| F7, fold | Do not short in the hole, even when sellers hold the gap. A lack of confirmation warns of a reversal as well | 2 harvest rows |
| G6, fold | No single input decides. A level, or a correlation, is one piece of information | 2 harvest rows |
| B1, fold | When the context favours one side, the easier trade is the pullback with that side | 1 harvest row |

The H5 point and the D8 point were each reached twice, by routes that did not share a reader:
once in the main thread's second read, and once in the Muse harvest. That is the best evidence
so far that the harvest labels can be trusted for v2.
