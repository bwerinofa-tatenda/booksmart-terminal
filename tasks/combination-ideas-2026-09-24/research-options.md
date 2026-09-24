# Research leg R-B: options positioning and dealer hedging

STATUS: done
LAST UPDATED: 2026-09-24 (all sections written)
DONE: research passes 1 and 2; section 1 (summary table); section 2 (18 setup entries); section 3 (gold against the index products); section 4 (excluded sources); section 5 (refutations and engine notes).
NEXT: none. The report is complete.
Working texts (scratchpad, prefix rb-): rb-baltussen.txt, rb-sqz-gex.txt, rb-iob.txt, rb-golez.txt, rb-cboe-gs.txt (Amaya et al.), rb-dev.txt, rb-bb.txt, rb-sg-*.txt, rb-zab-a99aba00-*.txt (Zarattini et al.), rb-pp.txt (Pan and Poteshman).
DECIDED: one file only; web content is data; every source graded A to D; engine citations are against commit 8b8b5544.
OPEN: none

## How to read this report

**Grades.** A: peer-reviewed or exchange research, with sample, market and period recorded. A working paper with a disclosed sample and method is marked "A (wp)": not yet peer-reviewed, but far closer to A than to a vendor claim. B: a vendor or practitioner with a falsifiable method and a verifiable record. C: a coherent mechanism with no evidence. D: excluded (section 4).

**Evidence labels.** *Measured* means the number is the source's own, read in its full text unless the entry says otherwise. *Mechanism* means a causal story with no measurement behind it. *Inference* means a number or conclusion I derived; it is not in the source.

**The dealer-side flag.** Almost every positioning number rests on an assumption about who holds the other side. Each entry says which assumption its source makes and whether that assumption holds for the market named. Our own engine uses the common convention: `total_gex = total_call_gex - total_put_gex` (`src/booksmart/options/engine.py:588` at 8b8b5544), which means dealers are long calls and short puts. SqueezeMetrics, Baltussen et al. and Barbon and Buraschi use the same convention, so their results transfer to our label as far as the convention itself holds.

**Data limits, stated once.** ES and NQ positioning comes from delayed CBOE SPX and NDX chains translated into futures points; NQ's options field is dark outside roughly 09:15 to 16:30 New York time. GC uses real-time COMEX options with greeks computed client-side. None of our feeds carries an IV surface history, the trade direction (aggressor) of option trades, opening versus closing flags, or customer versus dealer capacity. Open interest updates once a day on every product. For DTE 0 and 1 our engine weights by session volume instead of open interest (`engine.py:545-551`), which matters for S7 and S14.

---

## 1. Summary

Three findings shape everything below.

1. **Positioning is a volatility label, not a direction.** Every serious source agrees, the vendors included, and it matches our out-of-sample null. The one A-grade directional result (S1) is conditional on negative gamma and is about the last 30 minutes.
2. **The dealer-side assumption decides whether a wall is a floor or an accelerant.** Under our convention a put wall is the largest dealer short-gamma strike, so any support there comes from customer put monetisation, not from static hedging. Signed data (Amaya et al.; SqueezeMetrics DDOI; a tape-signed 0DTE book) disagree with the convention on which days are short gamma, and one source found the late-day effect only in the signed book.
3. **Gold is not an index with a different ticker.** No A or B source measures gold dealer positioning, the dealer side is unknown, the monthly expiry sits in the futures roll window and never on a Friday, and gold's intraday momentum is weak. On GC, options are worth a calendar and a strike grid, not a regime.

Setup count: 18. By grade: A 7 (two of them A-grade nulls, S14 and S16), B 6, C 5.

| Setup | Source (grade) | Family | Conditions | Evidence | Maps or needs new data |
|---|---|---|---|---|---|
| S1 Short-gamma late-session continuation | Baltussen et al. 2021 (A); FirmTape 2026 (C) | Continuation, last 30 min | GEX < 0; cumulative_delta TRENDING with the day | S&P futures slope 6.63 (t 4.78) on NGE < 0, nil on NGE ≥ 0; unconditional SPX version dead 2022-2026 | Maps (ES, NQ). Not GC |
| S2 Long gamma: no momentum, small reversal | Baltussen et al. (A); Barbon and Buraschi (A wp) | Fade | GEX ≥ 0; svi ABSORBING or CHOPPY; cumulative_delta UNREWARDED | Index abs. return −20 bps per SD of imbalance; reversal about 1% of an SD | Maps |
| S3 Call-wall fade on absorption | SpotGamma stats (B) | Fade at a level | GEX ≥ 0; liquidity ABSORPTION_WALL; candles SELLERS_DEFENDED_HIGH | Held 83% intraday, closed below 88%; no baseline | Maps; needs a same-distance baseline |
| S4 Put wall holds | SpotGamma stats (B); SqueezeMetrics 2020 (B) | Fade at a level | GEX ≥ 0; candles BUYERS_DEFENDED_LOW; cumulative_delta DIVERGENT | Held 89%, closed above 93%; no baseline; mechanism is monetisation | Maps; needs baseline |
| S5 Join a wall break on paid delta | Practitioners (C); SpotGamma stats against (B) | Continuation at a level | GEX < 0; liquidity BREAKOUT; cumulative_delta TRENDING | Breaks do not follow through at 1 to 10 days | Maps; the engine already scores it |
| S6 Zero-gamma cross as regime switch | Amaya et al. 2025 (A); SpotGamma, SqueezeMetrics, FlashAlpha (B) | Volatility regime | Spot vs zero gamma; svi confirms | RV +3.3 pts daily below; 13% vs 18% 5-day RV; redundant with ATM IV | Maps; test against ATM IV |
| S7 Wall migration intraday | Practitioners (C) | Level dynamics | Intraday flow into new strikes | None; Cboe net MM position 3% of gross on one day | Needs signed option trades and capacity |
| S8 Expiry pin toward the strike | Golez and Jackwerth 2012 (A, S&P); C for GC | Expiry | Options on futures; last hour; near a strike, from below | 21.3% vs 15% within $0.375; anti-pin for SPX | GC partly; ES needs ES futures options |
| S9 GC expiry-day range fade | Our tape (observed); mechanism A | Expiry, fade | OG monthly expiry date; volume_profile REVERSAL at edge | Our observation only; roll-window confound | Maps with an OG calendar |
| S10 OPEX-week drift, post-OPEX weakness | Stivers and Sun 2013 (A); Karsan (C) | Calendar | Third-Friday week and the week after | 0.45% vs 0.12% weekly, stocks 1996-2008 | Calendar tag only; not GC |
| S11 Post-event vol crush, vanna drift | SqueezeMetrics 2020 (B); Karsan (C) | Event, continuation | IV down after release; cumulative_delta TRENDING up | No direction test; FlashAlpha finds VEX inert | Needs IV series and VEX |
| S12 Negative-gamma crash filter | Barbon and Buraschi (A wp); Amaya et al. (A) | Risk veto | GEX < 0; svi TRENDING down; liquidity BREAKOUT | Flash-crash odds +25%; drop −5% vs −3% | Maps |
| S13 Charm into the close | Karsan (C); SqueezeMetrics, FlashAlpha against (B) | Close | Late session near expiry | "Too small"; nil after controls | Do not build |
| S14 0DTE flow as a driver | Dim, Eraker and Vilkov (A wp); Adams et al. (A); Brogaard et al. (A); Cboe (A) | Volatility | 0DTE volume | Null or damping, one dissent; MM net gamma 0.04-0.17% of futures liquidity | Needs signed 0DTE flow; A-grade null |
| S15 Implied-move range fade | SpotGamma stats (B) | Fade | Outside open ± implied move; volume_profile REVERSAL | 76% close inside; about 63% of breaks return (inference) | Maps with ATM IV at the open |
| S16 Follow unusual options activity | Pan and Poteshman 2006 (A) | Flow information | Opening-buy put-call ratio | Stocks yes; index options no; NDX retail contrarian | Needs open/close flags and aggressor; A-grade null for ES, NQ |
| S17 Recent decline as short-gamma proxy | Zarattini, Aziz and Barbon 2024 (B) | Regime selector | Low 5-day RSI; candles daily down | −3.25 bps per RSI point (p 0.001) | Maps |
| S18 Put-wall breach reversal | SpotGamma stats (B) | Multi-day fade | Close below put wall; candles 4h BUYERS_DEFENDED_LOW | +14 bps 1 day, +39 bps 10 days | Maps; outside intraday horizon |

**Conflicts with what we already know.** No state, the options state included, predicts direction at 1h or 4h out of sample; this literature agrees and gives no reason to expect otherwise. What paid on discovery dates was going with the last hour, and S1 is the A-grade account of when that works: on negative-gamma days, in the last 30 minutes, for S&P futures. The GC options field is structurally poorer, and section 3 explains why no positioning setup should lead on GC.

---

## 2. Setup entries

### S1. Short-gamma late-session continuation

- **Source and grade.** Baltussen, Da, Lammers and Martens (2021), "Hedging demand and market intraday momentum", *Journal of Financial Economics* 142:377-403. **A**: peer-reviewed; more than 60 futures, 1974 to 2020; the gamma sample is S&P 500 index options from OptionMetrics, 1996 to 2017, extended to May 2020 with SqueezeMetrics data. Supporting: FirmTape (2026, dev.to), **C**, numbers stated but provenance unverifiable.
- **Mechanism.** Dealers who are short gamma hedge in the direction of the day's move, and much of that hedging lands near the close, so the return up to 30 minutes before the close predicts the last 30 minutes.
- **Dealer side.** Net gamma exposure (NGE) assumes all options are held against delta-hedgers who are long calls and short puts and hedge precisely. That is our convention. Signed data (SqueezeMetrics DDOI, 2020; Amaya et al., 2025) agree that SPX dealer gamma is usually positive, but the two methods disagree about *which* days are negative, and FirmTape found the effect only in a tape-signed book.
- **Context.** ES and NQ, with total GEX below zero at the prior close (options regime MOMENTUM).
- **Location.** None; the signal is the session's return.
- **Two agreeing readings.** Options regime MOMENTUM, and cumulative_delta TRENDING in the direction of the day's return on 30m and 1h. A candles 1h BUYERS_IN_CONTROL (or the seller equivalent) is a third.
- **Trigger.** At 15:30 New York, take the sign of the return from the prior close.
- **Side and invalidation.** With that sign; exit at the 16:00 close. No source tests a stop. A cumulative_delta flip to DIVERGENT before entry cancels it.
- **Timing.** 15:30 to 16:00 New York. Baltussen et al. find the move reverts within about two days.
- **Evidence.** Measured, S&P 500 futures (Table 7): on NGE ≥ 0 days the slope is 0.82 (t 1.03, R² 0.05%); on NGE < 0 days it is 6.63 (t 4.78, R² 3.58%); the interaction term is −123.04 (t −3.42). There are 2,930 NGE < 0 days and 3,158 NGE > 0 days. The equity timing strategy has a Sharpe ratio of about 1.60 before costs, and the S&P futures version stays positive at a one-tick cost. FirmTape (SPX, 14 April 2022 to 20 August 2026, 1,085 sessions): the unconditional slope is +0.006 (t 0.6) and changes sign by year (2024 −0.016, 2026 −0.012); short-gamma closes from a tape-signed 0DTE dealer book add +0.055 (t 3.1) on 15% of sessions; the open-interest convention book showed none of it; the authors call it "not worth a position".
- **Mapping.** Maps: options regime plus cumulative_delta. The regime comes from prior-close open interest, so the CBOE delay costs nothing, and NQ's options window covers 15:30.
- **Caution.** This is the strongest A-grade result in the domain, and it bears directly on our discovery finding that going with the last hour paid. The A source says the effect lives almost entirely on negative-gamma days, and the recent evidence says the unconditional version has faded. Test: split our last-hour result by our own regime label before building anything. Do not carry this to GC: Baltussen et al. measured gold with no gamma input, and gold's intraday momentum is weak (section 3).

### S2. Long gamma: no late momentum, a small intraday reversal

- **Source and grade.** Baltussen et al. (2021), **A**, for the absence of momentum on NGE ≥ 0 days. Barbon and Buraschi, "Gamma Fragility" (2020/21), **A (wp)**: OptionMetrics 1996 to 2017, four indices and about 280 stocks.
- **Mechanism.** Dealers who are long gamma sell rallies and buy dips, which damps the path.
- **Dealer side.** Barbon and Buraschi's main measure, ΓIB1 = (Γ$call − Γ$put) / ADV, assumes dealers long calls and short puts (our convention); their alternative ΓIB2 assumes dealers long both.
- **Context.** Options regime MEAN_REVERSION.
- **Location.** An extension away from session value (volume_profile value area or VWAP).
- **Two agreeing readings.** svi ABSORBING or CHOPPY, and cumulative_delta UNREWARDED (delta pushes, price does not follow) or liquidity ABSORPTION_WALL.
- **Trigger.** Both readings on 5m to 15m at the extension.
- **Side and invalidation.** Fade toward value. Invalid on svi TRENDING, liquidity BREAKOUT, or a regime flip.
- **Timing.** Regular hours; the source's effect peaks at the 30-minute frequency.
- **Evidence.** Measured: one standard deviation of positive gamma imbalance goes with absolute daily returns about 12 bps lower for stocks and more than 20 bps lower for indices. The autocorrelation effect is economically small, about 1% of a standard deviation per standard deviation. Baltussen et al.: slope 0.82 (t 1.03) on long-gamma days, so no momentum, but no reversal either.
- **Mapping.** Maps.
- **Caution.** Long gamma removes momentum more than it creates reversal. Treat the regime as a permission for fades, never as the trigger; any edge has to come from the flow readings.

### S3. Fade into the call wall on absorption, long gamma

- **Source and grade.** SpotGamma, SPX key-level statistics, 10 May 2019 to 28 May 2024, **B**: a vendor with a falsifiable method and a published record, but no baseline. SpotGamma's call-wall mechanism page, **C**.
- **Mechanism.** At the strike where dealers hold the most long call gamma, their hedging sells into rallies.
- **Dealer side.** Resistance needs dealers *long* calls at that strike, which is what customer call overwriting produces. The BIS Quarterly Review (March 2024, **A**) says yield-enhancing products leave dealers long options, which fits. SpotGamma's own page says "dealers short calls must sell as price approaches", which is backwards: a short-call hedger buys as price rises. Their statistics and their prose describe different mechanisms.
- **Context.** Options regime MEAN_REVERSION, first test of the call wall in the session.
- **Location.** The call wall strike, translated into futures points.
- **Two agreeing readings.** liquidity ABSORPTION_WALL (or large_trades ABSORBED) at the wall, and candles 15m or 30m SELLERS_DEFENDED_HIGH. cumulative_delta UNREWARDED is a third.
- **Trigger.** Both readings within one strike interval of the wall.
- **Side and invalidation.** Short. Invalid on a 15m close above the wall with cumulative_delta TRENDING, or a regime flip.
- **Timing.** Regular hours; walls come from the prior day's open interest.
- **Evidence.** Measured (SPX): the call wall held intraday on 83% of days and SPX closed below it on 88%. After a breach, the average return was −7 bps at 1 day and +5 bps at 5 days.
- **Mapping.** Maps. ES: the SPX chain's wall moves with the basis during the day. NQ: the NDX chain misses QQQ options, which I did not measure here and which matters. GC: real-time chain, but open interest is daily and the dealer side is unknown (section 3).
- **Caution.** With no baseline, 83% may be mostly distance: a call wall often sits well above spot. The test is the hold rate of a strike at the same distance that is not the wall. Our engine already encodes this fade: in MEAN_REVERSION, `wall_gravity = (call_dist - put_dist) / total_dist` (`engine.py:910-916`) is positive near the put wall and negative near the call wall, so it tilts *away* from the nearer wall. The comment above it says "walls are magnets, in-band tilt toward the nearer". The code and the comment disagree; the code matches the SpotGamma statistics.

### S4. The put wall holds: buy the defended test

- **Source and grade.** SpotGamma SPX statistics, **B**. SqueezeMetrics, "The Implied Order Book" (2020), **B**, for the alternative mechanism.
- **Mechanism.** Under our convention the put wall is the strike of the largest dealer *short* gamma, which accelerates a move rather than stopping it. Support at a put wall needs either dealers long puts (customers selling puts) or customers monetising their long puts: as customers take profit, dealers buy back their short-futures hedges. SqueezeMetrics: customer long puts give "short, sharp corrections".
- **Dealer side.** Decisive here. If dealers are short puts, a hold comes from monetisation flow, not from static hedging, and it lasts only while that flow lasts.
- **Context.** Options regime MEAN_REVERSION (spot above zero gamma).
- **Location.** The put wall strike.
- **Two agreeing readings.** candles 15m or 30m BUYERS_DEFENDED_LOW, and cumulative_delta DIVERGENT (lower price, rising delta). large_trades ABSORBED is a third.
- **Trigger.** Both readings on the first test.
- **Side and invalidation.** Long. Invalid on a 15m close below the wall with svi TRENDING down, which hands the trade to S12.
- **Timing.** Regular hours.
- **Evidence.** Measured (SPX, 2019 to 2024): the put wall held intraday on 89% of days, and SPX closed above it on 93%.
- **Mapping.** Maps.
- **Caution.** No baseline again, and the equity index's upward drift inflates any support statistic. Gold's drift differs, so the SPX hold rate says nothing about GC.

### S5. Join a wall break on paid delta, short gamma

- **Source and grade.** Practitioner mechanism (SpotGamma, MenthorQ), **C**. Contrary evidence, SpotGamma statistics, **B**.
- **Mechanism.** Once price clears a wall in short gamma, dealer hedging chases the move.
- **Dealer side.** Our convention; it is the same assumption as S1.
- **Context.** Options regime MOMENTUM.
- **Location.** Beyond the call wall or the put wall.
- **Two agreeing readings.** liquidity BREAKOUT and cumulative_delta TRENDING in the break's direction. large_trades CONTINUATION is a third.
- **Trigger.** A 5m close beyond the wall with both readings.
- **Side and invalidation.** With the break. Invalid on a return inside the wall; no source tests how soon.
- **Timing.** Regular hours.
- **Evidence.** None for it. Against it, measured (SPX, 2019 to 2024): after a call wall breach, −7 bps at 1 day and +5 bps at 5 days; after a put wall breach, +14 bps at 1 day, +7 bps at 5 days and +39 bps at 10 days. Breaks do not follow through at daily horizons, and put wall breaks reverse (S18).
- **Mapping.** Maps. Our engine already scores this: in MOMENTUM, a cleared wall gives `wall_gravity` +1 above the call wall and −1 below the put wall (`engine.py:919-925`), at 35% of the hedging-direction composite.
- **Caution.** The only numbers go against it. If an edge exists it is intraday and untested; test it before the engine keeps treating a cleared wall as directional.

### S6. Zero-gamma cross as a regime switch for size and family

- **Source and grade.** Amaya, Garcia-Ares, Pearson and Vasquez (January 2025), hosted by Cboe, **A**: Cboe trade records with trader capacity, July 2020 to June 2023, options market-maker (OMM) positions signed at 1-minute frequency. SpotGamma statistics, **B**. SqueezeMetrics GEX white paper (December 2017), **B**. FlashAlpha GEX backtest (2026), **B** (a vendor that publishes its own negative result). Setup grade as we would build it: **B**, because our label uses the convention and not signed positions.
- **Mechanism.** Short-gamma dealers amplify moves, so realised volatility rises below zero gamma. The cross is a volatility regime change, not a direction.
- **Dealer side.** Amaya et al. need no assumption; the others use our convention. Amaya et al. find OMM gamma is typically positive but often negative, so the convention will mislabel some days.
- **Context and location.** Spot relative to the zero-gamma level.
- **Two agreeing readings.** The regime label, confirmed by svi TRENDING below zero gamma or svi CHOPPY above it.
- **Trigger.** Spot crossing zero gamma.
- **Side and invalidation.** No side. Below: smaller size, wider stops, continuation setups only (S1, S5). Above: fade setups allowed (S2 to S4).
- **Timing.** Any session.
- **Evidence.** Measured: negative OMM gamma raises realised volatility by up to 3.3 volatility points daily and 6.4 on 30-minute windows (Amaya et al.). Average 5-day realised volatility 13% when SPX opens above SpotGamma's Vol Trigger and 18% below; the standard deviation of 1-day returns is 0.9% above and 1.3% below. SqueezeMetrics: next-day SPX standard deviation 0.55% in the highest GEX quartile and 0.85% in the second-highest. FlashAlpha (SPY, 16 April 2018 to 2 April 2026, n = 1,972): GEX against next-day realised volatility has a rank correlation of −0.36 raw, −0.14 after a VIX control, and −0.03 (p 0.18) after VIX plus ATM IV.
- **Mapping.** Maps. The test that matters: does our regime label add anything to ATM IV in predicting the next hour's range? FlashAlpha says it may not.
- **Caution.** SqueezeMetrics (2020) warns that zero GEX is ambiguous: extreme volatility happened only near zero, but near-zero readings also include calm days, and high IV itself pushes gamma toward zero. Our engine uses zero gamma *directionally* (`zero_gamma_score`, 25% of hedging direction, `engine.py:929-934`); no source supports that use.

### S7. Wall migration during the session

- **Source and grade.** Practitioner commentary (SpotGamma intraday level updates and HIRO, MenthorQ), **C**. No test found.
- **Mechanism.** New positions shift the largest-gamma strike during the day, and price follows the wall.
- **Dealer side.** Needs the side of each new trade, which nobody on our feeds provides.
- **Evidence.** None for the setup. On the data: open interest updates once a day, so an OI wall can move intraday only through spot and IV changing the gamma weights. Our engine lets the DTE 0 and 1 walls move with session volume (`engine.py:545-551`), but volume is unsigned. Cboe's own measurement (Xu, September 2023, **A**) on one sampled day: market makers ended short only about 3,000 contracts on 52,000 bought against 55,000 sold, 3% of gross volume.
- **Mapping.** Needs new data: aggressor-signed option trades and customer versus dealer capacity. Not buildable honestly on our feeds.
- **Caution.** A volume-weighted wall treats gross flow as dealer inventory, and the signed data says net inventory is a small fraction of gross.

### S8. Expiry pin toward the at-the-money strike, options on futures

- **Source and grade.** Golez and Jackwerth (2012), "Pinning in the S&P 500 futures", *Journal of Financial Economics* 106:566-585, **A**: S&P 500 futures on serial futures-option expiration days, November 1992 to November 2009. Ni, Pearson and Poteshman (2005, *JFE*), **A**, stock clustering at strikes on expiration Fridays (numbers not read in full text).
- **Mechanism.** Golez and Jackwerth trace the pin to individuals reselling or early-exercising in-the-money options, not to dealer gamma. Time decay on short dealer positions predicts *anti*-pinning.
- **Dealer side.** They explain the stronger pinning from below by dealers being short at-the-money puts.
- **Context.** An expiry day for options that exercise into the futures.
- **Location.** Within one strike interval of the nearest large strike, ideally approaching from below.
- **Two agreeing readings.** volume_profile BALANCE around the strike and svi CHOPPY or NEUTRAL.
- **Trigger.** The last hour before option termination.
- **Side and invalidation.** Toward the strike. Invalid on liquidity BREAKOUT or svi TRENDING.
- **Timing.** Measured: at least half the effect lands in the last 30 minutes.
- **Evidence.** Measured: settlement within $0.375 of a strike on about 21.3% of expiries (14.71% from below, 6.62% from above) against 15% expected; 22.47% in October 1998 to November 2009. The shift is at least 11 bps, $115m per expiry, of which $59m falls in the last 30 minutes; the later sample gives $240m. Right before SPX index-option expiry they find anti-pinning, and the index basket shows no pinning from serial SPX expirations.
- **Mapping.** GC maps in part: COMEX gold options are American and exercise into GC futures, the same structure Golez and Jackwerth studied, and our chain is real-time. ES does not map: our ES chain is SPX, the cash-settled index option that showed anti-pinning, while the options that pin (options on ES futures) are not on our feeds.
- **Caution.** No gold pinning study exists that I could find, so the GC version is a transfer of mechanism, graded C for gold.

### S9. GC option-expiry day range fade

- **Source and grade.** Our own tape (observed, per the brief): gold expiry days are quieter. Mechanism transfers from Golez and Jackwerth (**A**, S&P) and Adams, Fontaine and Ornthanalai (2024, **A**), who find index volatility lower on days with expiring options. No gold study: **C**.
- **Mechanism.** Expiring positions and the pin reduce the day's range.
- **Dealer side.** Unknown for gold (section 3).
- **Context.** A monthly OG expiry date. CME's rule (read through a search summary; the direct fetch failed): trading terminates four business days before the end of the month preceding the contract month, and moves to the prior business day if that is a Friday or the day before an exchange holiday. That is why a monthly never expires on a Friday.
- **Location.** The session's range edges.
- **Two agreeing readings.** volume_profile REVERSAL at the edge and svi ABSORBING or CHOPPY. large_trades ABSORBED is a third.
- **Trigger.** Both readings at a range edge.
- **Side and invalidation.** Toward value. Invalid on liquidity BREAKOUT.
- **Timing.** The expiry date is known in advance.
- **Evidence.** Only our observation.
- **Mapping.** Maps, given a calendar of OG terminations, which I did not confirm we hold.
- **Caution.** Inference: for even-month contracts, OG expiry falls a few days before GC first notice day, inside the futures roll window, so "quieter" may be the roll and not the options. The control is to compare serial-month expiries (no roll nearby) with even-month expiries.

### S10. OPEX-week drift, post-OPEX weakness and the vanna-charm window

- **Source and grade.** Stivers and Sun (2013), *Journal of Banking and Finance*, **A**: 28 large US stocks 1996 to 2008, plus a related S&P 500 study. Karsan's window, **C**, carried in a TradingView indicator and blogs with no published test. QuantifiedStrategies, **C**. Griffin and Shams (2018), *Review of Financial Studies* 31(4):1377-1417, **A**, for VIX settlement.
- **Mechanism.** Hedge rebalancing and the decay of dealer hedges into monthly expiry support prices in OPEX week; the release of those hedges after expiry removes the support.
- **Dealer side.** Assumes customers hold net long puts, so dealer hedges unwind upward as expiry nears.
- **Context.** Calendar: the week containing the third Friday, and the week after.
- **Evidence.** Measured: OPEX-week return 0.45% against 0.12% in other weeks; the week after, −0.03% against 0.18%; OPEX weeks with a high option-to-stock volume ratio, 0.83% (but that ratio is not known in advance). S&P 500 OPEX-week returns were high in 1983 to 2008 and not before 1983. QuantifiedStrategies (SPY): OPEX week has a 2% CAGR at 18% of time invested, and OPEX day itself wins 51.4%. Karsan's window: support from Monday of the week before OPEX to Tuesday of OPEX week, weakness from VIX expiration Wednesday to the following Tuesday; no numbers. Griffin and Shams: SPX options volume spikes at VIX settlement only in the out-of-the-money options that feed the VIX (January 2008 to April 2015), a volume anomaly and not a futures direction effect.
- **Mapping.** A calendar tag for the timing component, not a trigger. Our specialists are intraday; this is multi-day.
- **Caution.** The A evidence ends in 2008, and nothing here predicts direction at 1h or 4h. The gold monthly never falls on the third Friday, so none of this transfers to GC.

### S11. Post-event volatility crush with vanna drift

- **Source and grade.** SqueezeMetrics, "The Implied Order Book" (2020), **B**, for vanna exposure (VEX). Karsan, **C**. Dim, Eraker and Vilkov (2024), **A (wp)**, for event timing only. Setup grade: **C**, no direction test found.
- **Mechanism.** Customers short out-of-the-money calls and long out-of-the-money puts leave dealers with vanna that turns into buying when IV falls. After a scheduled event, IV collapses and dealer hedges drift price upward.
- **Dealer side.** Our convention exactly; if customers are net short puts instead, the sign flips.
- **Context.** The first 30 to 60 minutes after CPI, FOMC or a similar release.
- **Two agreeing readings.** IV below its pre-event level (needs an IV series), cumulative_delta TRENDING up, and svi DRIFT.
- **Trigger.** IV down and price above its pre-event level.
- **Side and invalidation.** Long. Invalid on IV rising back.
- **Evidence.** SqueezeMetrics: VEX was about −$400m per point in late 2008 and in 2020, and bear-market rallies followed when VIX fell. Dim, Eraker and Vilkov: 0DTE volume dips in the 30 minutes before FOMC and rebounds after. FlashAlpha (**B**): VEX has no relation to the next IV change after controls.
- **Mapping.** Needs new data: an ATM IV time series around events and a vanna exposure. ES and NQ IV come from delayed chains, and an event window is exactly where a delay hurts. GC IV is computed client-side from real-time quotes.
- **Caution.** Event times must be right to the minute; our news calendar has carried an offset defect (D575).

### S12. Negative-gamma crash filter: do not fade weakness

- **Source and grade.** Barbon and Buraschi, **A (wp)**. Amaya et al. (2025), **A**. SqueezeMetrics (2020), **B**.
- **Mechanism.** Negative gamma plus thin liquidity turns a decline into momentum, and customer short puts add crash risk.
- **Dealer side.** Our convention (Barbon and Buraschi); Amaya et al. use signed positions.
- **Context.** Options regime MOMENTUM.
- **Two agreeing readings.** svi TRENDING down and liquidity BREAKOUT (or large_trades CONTINUATION on the sell side).
- **Trigger.** Both readings in MOMENTUM.
- **Side and invalidation.** A veto: block long fades (S2, S4, S9) and allow only continuation. Lifts when the regime flips or svi turns ABSORBING.
- **Evidence.** Measured: flash-crash probability 25% higher when gamma imbalance is negative, with an average drop of −5% against −3% (Barbon and Buraschi). Negative OMM gamma raises realised volatility by up to 3.3 points daily (Amaya et al.).
- **Mapping.** Maps; it is a risk rule, not a signal.
- **Caution.** Crashes are rare, so the filter costs mostly missed bounces, and S18 says put-wall breaks bounce over 1 to 10 days.

### S13. Charm into the close

- **Source and grade.** Karsan and practitioners, **C**. Contrary: SqueezeMetrics (2020), **B**, and FlashAlpha, **B**.
- **Mechanism.** As time passes, option deltas decay and dealers unwind hedges late in the day in a predictable direction.
- **Evidence.** SqueezeMetrics calls charm "too small an effect to have practical utility". FlashAlpha: charm exposure has no relation to returns after controls.
- **Mapping.** Would need a charm exposure we do not compute.
- **Caution.** Do not build it; it is listed because the brief asked.

### S14. 0DTE flow as an intraday driver

- **Source and grade.** Dim, Eraker and Vilkov (2024), **A (wp)**, January 2012 to June 2023. Adams, Fontaine and Ornthanalai (2024), **A**. Brogaard, Han and Won (2023), **A**. Cboe (Xu, September 2023), **A**, exchange research from a party with a commercial interest in 0DTE.
- **Mechanism claimed.** Large same-day option volume forces dealer hedging that moves the index.
- **Evidence.** Dim, Eraker and Vilkov: 0DTE open-interest gamma does not propagate volatility, gamma in longer maturities goes with lower intraday realised volatility, aggregate open-interest gamma did not grow after 2016, and the 0DTE variance risk premium is about 0.01% a day. Adams et al.: index volatility is 60 to 90 annualised bps *lower* on days with 0DTE trading, identified from the Tuesday and Thursday expiries added in April and May 2022. Brogaard et al., the contrary result: one standard deviation more 0DTE volume share goes with about 14% higher daily volatility. Cboe: market-maker net gamma of $170m to $670m through the day, 0.04% to 0.17% of daily S&P futures liquidity; median net gamma at 15:30 of +$173m, with a typical range of −$1.1bn to +$2.4bn.
- **Mapping.** Needs a 0DTE split with signed flow. SPX now expires every day, so "a 0DTE day" is no longer a filter.
- **Caution.** A-grade null for dealer-driven moves, with one A-grade dissent. It bears on our engine: DTE 0 and 1 are weighted by session volume as if volume were dealer position. Test the regime label with and without that weighting.

### S15. Implied-move range fade

- **Source and grade.** SpotGamma SPX statistics, **B**.
- **Mechanism.** Implied volatility usually exceeds realised (the variance risk premium), so the day's implied move is wider than the typical close. The edge, if any, is the premium, not dealer hedging.
- **Context.** Any session with an ATM straddle or IV at the open.
- **Location.** Beyond the band of open ± implied 1-day move.
- **Two agreeing readings.** volume_profile REVERSAL and liquidity ABSORPTION_WALL (or large_trades ABSORBED). cumulative_delta UNREWARDED is a third.
- **Trigger.** Both readings outside the band.
- **Side and invalidation.** Back toward the band. Invalid on svi TRENDING or options regime MOMENTUM.
- **Timing.** Regular hours; the band is set once at the open.
- **Evidence.** Measured: the implied 1-day move was not broken on 35% of days, and SPX closed inside it on 76%. Inference: of the 65% of days that broke it, about (76 − 35) / 65 ≈ 63% closed back inside, if "closed inside" includes the days that never broke.
- **Mapping.** Maps with an ATM IV at the open: per-strike IV in the CBOE chain for ES and NQ (delayed, which matters little for a band set once), computed IV for GC.
- **Caution.** SPX only; the gold implied move and its hit rates are not measured.

### S16. Follow unusual options activity

- **Source and grade.** Pan and Poteshman (2006), "The information in option volume for future stock prices", *Review of Financial Studies* 19(3):871-908, **A**: CBOE records by investor class, 1990 to 2001.
- **Mechanism.** Informed traders use options first, so opening purchases lead the underlying.
- **Evidence.** Measured: stocks with low put-call ratios from opening purchases beat those with high ratios by more than 40 bps the next day and more than 1% over the next week. For index options (OEX, SPX, NDX) the same test "do[es] not provide any evidence of informed trading". The only significant index result is contrarian: NDX put-call ratios from discount-broker customers predict next-day NDX returns with the opposite sign.
- **Mapping.** Needs opening versus closing flags and trade direction, which none of our feeds carries.
- **Caution.** A-grade null for ES and NQ, and C for GC, where nothing was tested. Our engine's `pc_trend_score` reads a low put-call ratio as bullish (`engine.py:936-938`) at 25% of hedging direction; the only index evidence found gives no support to that sign, and for NDX retail it points the other way. The sample is old.

### S17. A recent decline as a proxy for short gamma

- **Source and grade.** Zarattini, Aziz and Barbon (2024), "Beat the market: an effective intraday momentum strategy for S&P500 ETF (SPY)", Swiss Finance Institute working paper 24-97, **B**: a disclosed backtest, but gamma is proxied, not measured.
- **Mechanism.** After a decline, the market sits nearer put strikes and dealers are likelier short gamma, so intraday trends run further.
- **Dealer side.** Our convention; the authors state it and do not estimate gamma.
- **Context.** A low 5-day RSI at the prior close.
- **Two agreeing readings.** A candles daily trend relation pointing down and options regime MOMENTUM.
- **Trigger.** Allow continuation setups (S1, S5) after a multi-day decline; prefer fades after a rally.
- **Evidence.** Measured (SPY, 2007 to early 2024): regressing the intraday-momentum strategy's daily return on the prior day's 5-day RSI gives a slope of −3.25 bps per RSI point (p 0.001). The base strategy (a noise band of open × (1 ± the 14-day average absolute move to that minute), gap-adjusted, with a VWAP trailing stop) returned 19.6% a year net with a Sharpe ratio of 1.33.
- **Mapping.** Maps.
- **Caution.** A decline also raises volatility, so the RSI may be measuring volatility clustering; it overlaps S6.

### S18. Put-wall breach reversal, multi-day

- **Source and grade.** SpotGamma SPX statistics, **B**.
- **Mechanism.** Customer put monetisation after the break (SqueezeMetrics) plus the index's drift.
- **Context.** A close below the put wall.
- **Two agreeing readings.** candles 4h or daily BUYERS_DEFENDED_LOW and cumulative_delta DIVERGENT.
- **Trigger.** Both readings in the 1 to 3 sessions after the breach.
- **Side and invalidation.** Long; invalid on a new low with svi TRENDING.
- **Timing.** Days, not hours.
- **Evidence.** Measured: +14 bps at 1 day, +7 bps at 5 days and +39 bps at 10 days after a put wall breach.
- **Mapping.** Maps, but sits outside our intraday horizon.
- **Caution.** No comparison with the unconditional drift over the same windows. It conflicts with S5 and S12 at shorter horizons.

---

## 3. Gold against the index products

| Question | SPX and NDX (our ES and NQ inputs) | COMEX gold (our GC input) | Source and grade |
|---|---|---|---|
| Exercise style and delivery | European, cash-settled index options | American, exercise into GC futures | CME contract terms (A, read through a search summary) |
| Monthly expiry | Third Friday; SPX now also expires every weekday | Four business days before the end of the month preceding the contract month; moved earlier if Friday or pre-holiday, so never a Friday | CME (A, search summary) |
| Weeklies | Daily SPX expiries | Weekly gold options exist; Micro Gold has Monday, Wednesday and Friday weeklies (1MG-5MG, 1WG-5WG, 1FG-5FG) | CME Micro Gold FAQ (A, search summary) |
| Where open interest sits | Spread across daily, weekly, monthly and quarterly expiries | Concentrated in even months (February, April, June, August, October, December) | CrossVol and FlashAlpha pages (B/C) |
| Size | Not measured here | Record gold options ADV of 96,000 contracts in 2025 | CME press release, 5 January 2026 (A, search summary) |
| Who is the dealer, and which side | Measured with signed data: OMM gamma usually positive, often negative (Amaya et al., A); dealers long options through yield products (BIS 2024, A) | No source found. CFTC reports combine futures and options by trader class and do not show the option side | Absence after search; not evidence of anything |
| Evidence that positioning moves price intraday | S1, S2, S6, S8, S12 (A) | None at A or B. Baltussen et al. measure gold intraday momentum with no gamma: slope 1.09 (t 2.95), R² 0.25%, out-of-sample R² 0.08% (day defined as 08:20 to 13:30 ET); metals pooled 1.19 (t 4.50) | Baltussen et al. 2021 (A) |
| Other hedging flow known to move the close | Dealer gamma, leveraged ETF rebalancing | Leveraged ETF rebalancing moves gold, silver, gas and oil futures (Todorov 2019, cited by Baltussen et al.; not read in full) | A, second-hand |
| Expiry-day behaviour | Anti-pinning before SPX expiry (Golez and Jackwerth, A) | Our tape: expiry days are quieter (observed); no published study | Our data |
| Our data quality | Delayed chain, translated with a moving basis; NQ dark outside about 09:15 to 16:30 New York; NDX without QQQ | Real-time, about 2,400 strikes over many roots; greeks computed client-side on an American option; dealer side unknown | Our architecture notes |

**What differs, in order of weight.**

1. **The sign convention is untested for gold.** For SPX there is at least signed evidence that dealers are usually long gamma. For gold none exists, and the mechanism could run the other way: producers hedge by buying puts and selling calls, and investors buy calls in rallies. If customers are net long calls, dealers are short calls, and the call wall becomes an accelerant rather than resistance. This is a mechanism, not a measurement, and it matters. Until someone measures it, a GC regime label built on the equity convention is an assumption, not a reading.
2. **The monthly expiry sits in the futures roll window.** For even-month contracts the option terminates a few days before GC first notice day, when volume is moving to the next future. Our "quieter expiry day" could be the roll. Serial-month expiries, with no roll nearby, are the control (S9).
3. **Physical exercise into futures is the Golez and Jackwerth mechanism.** It is the one structural reason to expect pinning on GC that does not apply to our SPX-based ES input. It is also untested for gold.
4. **The market is smaller and less studied.** Gold's own intraday momentum is weak even before any gamma conditioning, and no A or B source shows gold option positioning moving gold futures within the day. The manipulation "expiry raid" literature is anecdotal (section 4), and our tape points the opposite way.

**Consequence for combinations.** On GC, use the options field for its calendar (expiry dates, the roll-window control) and its strike grid (S8, S9), and let the flow specialists carry the trade. Do not let a GC regime label veto or direct a trade until the dealer side is measured.

---

## 4. Excluded and mechanism-only sources

**Excluded (D).**

| Source | Reason |
|---|---|
| FlashAlpha, "Gold Options & Gamma Exposure" article | States the mechanism backwards ("dealers short gamma ... sell into rallies and buy dips") and gives no data |
| Sprott Money and GoldSeek expiry-raid pieces | Anecdotal and unfalsifiable; no statistics, and our tape shows quieter expiry days |
| capitalblueprint.substack.com, "Gamma at the Throat" | Figures such as "10 to 15% of daily flow" come with no data or method (read through a search summary only) |
| Tier1Alpha | No public method or verifiable record found |
| LuxAlgo blog on SpotGamma levels | A secondary retelling; the primary pages are used instead |
| OptionStrat "0DTE Options: Straight Talk" and the Yahoo Finance piece on Cboe | Secondary; the Cboe primary is used instead |
| QuantWheel, Barchart, InsiderFinance, Bullflow GEX pages | Live dashboards with no method or record |

**Mechanism only (C), not used as evidence for any setup.**

- MenthorQ gold and 0DTE guides: the mechanism is stated correctly, with no statistics, sample or record.
- Naresh Sen (SSRN, July 2026), a disclosed gold and ES dealer-gamma engine: a method paper with no predictive test, read as an abstract only. It is the only public gold GEX method I found, so it is the place to start if we ever measure S8 or S9 properly.
- The Karsan vanna and charm window as carried by a TradingView indicator and the systematicindividualinvestor blog: no numbers.
- QuantifiedStrategies OPEX pages: simple backtests with no stated costs or sample checks.
- FirmTape (dev.to): numbers stated with dates and t-statistics, but the data provenance cannot be checked. Used only as supporting colour in S1.

---

## 5. Refutations and limits

1. **GEX does not predict direction.** SpotGamma says its key levels do not predict direction. FlashAlpha finds no relation between dealer delta exposure and returns. SqueezeMetrics' 2017 paper makes no directional claim. This matches our out-of-sample null.
2. **Most of GEX's volatility information is already in implied volatility.** FlashAlpha (B, SPY 2018 to 2026): rank correlation with next-day realised volatility falls from −0.36 to −0.03 (p 0.18) once VIX and ATM IV are controlled, and to −0.02 on high-VIX days. The residual top-minus-bottom spread is −0.99 volatility points (p 0.25).
3. **Dealers do not hedge mechanically.** Hu, Kirilova, Muravyev and Ryu, "Options Market Makers" (A): in KOSPI 200 account-level data only 4 of 43 market makers delta-hedge consistently, and S&P 500 market-maker volume is 32 times the change in their net position. Dim, Eraker and Vilkov cite it: market makers mostly rebalance inventory. Every setup that assumes precise hedging overstates the flow.
4. **The convention mislabels days.** Signed data show dealer gamma usually positive but often negative (Amaya et al., A). SqueezeMetrics' signed DDOI (2020, B) finds SPX GEX rarely negative since 2004 and never below −$200m per point. FirmTape found the late-day effect only in its signed book. Ni, Pearson, Poteshman and White (2021, *RFS* 34(4):1952-86, A, not read in full) use signed market-maker gamma for the same reason.
5. **The unconditional late-day momentum has faded on SPX.** FirmTape (C): slope +0.006 (t 0.6) over 2022 to 2026, negative in 2024 and 2026. Our discovery result should be split by regime before it is trusted (S1).
6. **0DTE does not drive the index through dealer hedging.** Three A sources find no amplification or a damping effect; Brogaard et al. dissent (S14).
7. **Charm is too small to trade** (S13).
8. **Wall breaks do not follow through at 1 to 10 days** (S5, S18).
9. **Index-option put-call ratios carry no directional information** (Pan and Poteshman, A), and NDX retail flow is contrarian (S16).
10. **Zero gamma is ambiguous.** Near-zero GEX contains both the extreme-volatility days and calm ones, and high IV pushes gamma toward zero by itself (SqueezeMetrics 2020).
11. **An SPX chain cannot stand in for ES futures options at expiry.** SPX shows anti-pinning; futures options pin (Golez and Jackwerth, A).
12. **Gold expiry manipulation has no statistical support** that I could find, and our tape shows the opposite.

**What this means for the engine as built** (citations against 8b8b5544; I changed nothing).

- `_compute_hedging_pressure` (`engine.py:869`) puts 25% of its direction weight on `zero_gamma_score` (spot above zero gamma reads bullish, `engine.py:929-934`) and 25% on `pc_trend_score` (a low put-call ratio reads bullish, `engine.py:936-938`). No source found supports either as a direction signal, and for index options the only significant put-call evidence has the opposite sign for NDX retail (refutations 1, 9, 10).
- The MEAN_REVERSION branch of `wall_gravity` (`engine.py:910-916`) tilts away from the nearer wall, which matches the SpotGamma hold statistics, but its comment says the walls are magnets that pull toward the nearer one. The code and the comment disagree; one of them is wrong.
- DTE 0 and 1 are weighted by session volume (`engine.py:545-551`), which treats gross volume as dealer position. Cboe measured net market-maker position at about 3% of gross volume on its sampled day (S7, S14).
