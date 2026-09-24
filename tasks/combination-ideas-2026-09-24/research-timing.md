# Research leg R-C: time, calendar, events, prior-move context and intermarket

```
STATUS:       done (handed back to the parent session)
LAST UPDATED: 2026-09-24 (all five sections written)
DONE:         section 1 summary table (30 rows); section 2 parts A-E: E1-E10 momentum/open/ORB/gaps;
              E11-E19 gold; E20-E26 ES/NQ flows, expiries, calendar; E27 prior-move context;
              E28-E30 intermarket; section 3 gold against the index products; section 4 twelve
              D exclusions; section 5 refutations R1-R12. Uncommitted: the parent commits.
NEXT:         none for this leg; the parent turns the entries into pre-registered combinations
DECIDED:      grades A/B/C/D as defined in the dispatch brief; New York clock throughout;
              section 1 (summary table) is written last from the finished entries
OPEN:         none
```

Written for the combinations catalog in `tasks/combination-ideas-2026-09-24.md`. Every window is on the New York clock (ET). Every number below was read from the source named with it on 2026-09-24; where only an abstract or a secondary summary could be read, the entry says so.

**Grades.** **A**: peer-reviewed paper, serious working paper with data, or exchange, central-bank or regulator research. **B**: an established practitioner with a verifiable record and a specific, falsifiable method. **C**: a coherent mechanism, or numbers nobody has checked, and no independent evidence. **D**: excluded (section 4). A vendor or blog measurement with its method stated but no review is graded C and used only as a pointer to a test we can run ourselves.

**Evidence scale** (used in the summary table): *none*; *anecdotal*; *own backtest* (the source's own, in-sample); *independent replication*; *post-publication decay* (someone measured it after publication and it shrank or vanished).

---

## 1. Summary table

Thirty items. By primary grade (the grade of the source that states the setup as a testable claim): **A 24, A-minus 3, B 2, C 1**; twelve sources excluded as D (section 4); twelve refutations (section 5). "Own backtest" means the source's own sample, in-sample or with its own holdout.

| # | Effect or setup | Source (grade) | Window (NY) | Markets | Evidence | How it enters a combination |
|---|---|---|---|---|---|---|
| E1 | First half hour predicts last half hour | Gao et al. 2018 (A) | 16:00(t-1)-10:00, then 15:30-16:00 | ES, NQ | post-publication decay | Only through E2's gamma condition |
| E2 | Rest of day predicts last half hour when dealers are short gamma | Baltussen et al. 2021 (A) | to 15:30, then 15:30-16:00; GC 13:00-13:30 | ES, NQ; GC weak | independent replication (conditional); unconditional decayed | Context: gamma sign and rest-of-day size; trigger 15:30 |
| E3 | Intraday time-series momentum, 16 markets | Li, Sakkas, Urquhart 2022 (A) | first and last half hour | index | own backtest (with holdout) | Context: high-volatility or news days |
| E4 | Overnight drift after a selloff | Boyarchenko et al. 2023; NY Fed 2026 (A) | 02:00-03:00 | ES | post-publication decay | None now (R2) |
| E5 | Overnight versus intraday returns | Lou, Polk, Skouras 2019 (A); vendor GLD test (C) | 16:00-09:30 | GC | own backtest | Session-level prior only |
| E6 | Opening range breakout after contraction | Crabel 1990 (B); Holmberg et al. 2013 (A); Zarattini-Aziz (A-minus) | 09:30-10:00; GC 08:20-08:50 | ES, NQ, GC | post-publication decay (unconditional) | Context: inside day or NR4 plus short gamma; trigger range break |
| E7 | Large opening moves reverse in futures | Grant, Wolf, Yu 2005 (A); Plastun et al. 2020 (A) | 09:30-10:30 | ES, NQ | post-publication decay | Context: gap in ATR units, open inside or outside prior range |
| E8 | U-shaped intraday volatility | Andersen-Bollerslev 1997; Batten et al. 2017 (A) | all day | all | independent replication | The denominator for every threshold |
| E9 | Noise-band breakout with VWAP trail | Zarattini, Aziz, Barbon 2024 (A-minus) | half-hour checks, 10:00-16:00 | ES | own backtest | Context: extension beyond slot-scaled band; trigger band break |
| E10 | Initial balance width | Steidlmayer, Dalton (B) | 09:30-10:30 | ES, NQ | anecdotal (vendor counts) | Context: IB width against its 20-day median |
| E11 | LBMA PM auction move | Caminschi-Heaney 2014; Aspris et al. 2017 (A) | 10:00-10:10 (11:00 in DST gaps) | GC | post-publication decay (leakage) | Trigger at auction end; separate 10:00 data days |
| E12 | COMEX leads gold price discovery | Hauptfleisch et al. 2016; Sobti et al. 2021 (A) | all sessions | GC | independent replication | Weights GC flow as evidence, most on US news |
| E13 | Gold up overnight, down in the day session | Blose et al. 2018 (A) | 08:20-13:30 against the rest | GC | post-publication decay | Context: stricter confirmation for day-session longs |
| E14 | PM fix large down-moves | Abrantes-Metz and Metz (A-minus, contested); Fertig (B) | 10:00-10:10 | GC | anecdotal (contested) | Not a prior; separates data days |
| E15 | 08:30 data in gold | Cai et al. 2001; Elder et al. 2012; Sobti 2024 (A) | 08:30-09:00 | GC | independent replication | Context: surprise sign; trigger 08:35 flow agreement |
| E16 | FOMC in gold, dovish asymmetry | Awartani et al. 2024 (A) | 14:00-15:00 | GC | own backtest | Context: FOMC day; trigger flow after 14:00 |
| E17 | Shanghai auctions and night session | SGE rules; Ma et al. 2025 (A) | 22:15 and 02:15 (21:15, 01:15 in winter) | GC | own backtest | Named event times only |
| E18 | Gold day of week | Lucey-Tully 2006; Blose-Gondhalekar 2013 (A) | daily | GC | post-publication decay | None |
| E19 | Roll, first notice, OG expiry | CME rules; Mou 2010 (A) | roll week, expiry day | GC | own backtest (spreads) | Context flags; shrink thresholds on expiry days |
| E20 | FOMC: pre-drift gone, post-announcement reversal | Lucca-Moench 2015; Kurov et al. 2021 (A); Baglioni-Ribeiro (A-minus) | 14:00-16:00 | ES, NQ | post-publication decay (drift); own backtest (reversal) | Context: run-up sign; trigger 14:00 or 14:30, fade |
| E21 | Closing auction and 15:50 imbalance | Bogousslavsky-Muravyev 2023 (A) | 15:50-16:00 | ES, NQ | own backtest | Trigger 15:50; exit by 16:00 |
| E22 | LETF and option-gamma flows at the close | Cheng-Madhavan; Ivanov-Lenkey (A); Barbon et al. (A-minus) | 15:00-16:00 | ES, NQ | post-publication decay (LETF); gamma persistent | Context: gamma regime; momentum if short, reversal if long |
| E23 | Pinning and anti-pinning at expiry; 0DTE | Ni et al. 2005; Golez-Jackwerth 2012 (A); Dim et al. (A-minus) | expiry-day afternoon | ES, NQ | independent replication | Context: expiry plus largest strike; trigger fade away from strike |
| E24 | Turn of month and month-end rebalancing | Lakonishok-Smidt; McConnell-Xu; Etula et al.; Harvey et al. (A) | last five days; last hour | ES, NQ | post-publication decay | Context: rebalancing direction; trigger last-hour flow |
| E25 | VIX settlement | Griffin-Shams 2018 (A) | Wednesday 09:30-10:00 | ES | own backtest | Flag only |
| E26 | ES and NQ day of week | Schwert 2003 (A) | daily | ES, NQ | post-publication decay | None beyond the named bucket |
| E27 | Extension from VWAP in volatility units; day type | E2, E7, E9; Zarattini-Aziz VWAP (A-minus); Dalton (B) | all day | ES, NQ, GC | own backtest | Context: extension over noise band plus gamma regime |
| E28 | ES against NQ non-confirmation | Hasbrouck 2003 (A) for leadership; idea (C) | all day | ES, NQ | none | Weak; ES and NQ are not independent evidence |
| E29 | Gold against the dollar and real yields | Chicago Fed 2021 (A); Janus Henderson (C) | 08:30, 14:00 | GC | post-publication decay (since 2022) | Needs a feed we lack; use the release as proxy |
| E30 | Flight to gold after extreme ES declines | Baur-Kuck 2020 (A) | any; hold to 18:00 | ES then GC | own backtest | Two-market combination: ES shock plus GC buy flow |

---

## 2. Entries

### Part A. Intraday momentum, the overnight session, the open and the first hour

#### E1. Market intraday momentum: the first half hour predicts the last half hour (ES, NQ)

- **Source.** Lei Gao, Yufeng Han, Sophia Zhengzi Li and Guofu Zhou, "Market intraday momentum", *Journal of Financial Economics* 129 (2018) 394-414. SSRN 2440866 (first posted 2014). <https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2440866>. **Grade A**: top journal, 21 years of data.
- **Mechanism claimed.** Two: infrequent rebalancing (some institutions rebalance at the open, others at the close, in the same direction) and late-informed traders who act in the last half hour. Both rest on the U-shaped volume curve.
- **Conditions.** Predictor: the return from the previous 16:00 close to 10:00 (overnight plus the first half hour, "ONFH"). Target: 15:30 to 16:00. SPY 1993-2013, plus ten other ETFs.
- **Evidence.** Positive and significant slope; stronger on volatile days, high-volume days, recession days and major macro-release days (abstract). The 15:00-15:30 return also predicts 15:30-16:00.
- **After publication.** See E2 (the effect is better described by the whole rest of the day) and R1 (flat 2022-2026 in SPX, one vendor measurement; a 2024 *Risks* paper reports the association "diminished" over 2007-2018).
- **As a combination.** Context = the sign of 16:00(t-1) to 10:00; trigger = 15:30. Candidate: *ONFH up, dealers short gamma, go long 15:30-16:00.*
- **Caution.** For GC the "last half hour" of the equivalent test is 13:00-13:30 (see E2), not 16:30-17:00. Our own tape found that what paid on discovery dates was going with the last hour; this is the published cousin of that finding, and the published evidence says it is conditional on dealer gamma (E2), so the unconditional version should not be expected to hold out of sample.

#### E2. Hedging demand and market intraday momentum: the rest of the day predicts the last half hour, only when dealers are short gamma

- **Source.** Guido Baltussen, Zhi Da, Sten Lammers and Martin Martens, "Hedging demand and market intraday momentum", *Journal of Financial Economics* 142 (2021) 377-403. <https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3760365>; full text read from <https://academicweb.nd.edu/~zda/intramom.pdf>. **Grade A**: top journal, 62 futures, 1974-2020, out-of-sample R-squared reported, mechanism tested with an independent gamma measure.
- **Mechanism claimed.** Anyone net short gamma (option dealers, leveraged-ETF sponsors, variance-swap dealers, vol-targeting funds) must trade in the direction of the day's move, and they concentrate that hedging in the last half hour because liquidity is best then, and because overnight risk, capital charges (BIS capital is computed on closing deltas) and margin all push them flat by the close. Leveraged-ETF rebalancing alone was 16.8% of market-on-close volume on a 1% day and 50.2% on a 5% day (Cheng and Madhavan, cited).
- **Conditions.** Predictor: "rest of day" (ROD) = previous close to 30 minutes before the close. Target: the last 30 minutes (LH). Sessions are the cash hours: ES and NQ 09:30-16:00, so LH = 15:30-16:00; **GC 08:20-13:30, so LH = 13:00-13:30**, the old floor close and the settlement window.
- **Evidence (numbers read from the paper).**
  - Pooled equity index futures: beta(ROD) 4.18 (t 7.29), out-of-sample R-squared 2.88%. ONFH alone: out-of-sample R-squared **negative** (-1.71%) in the equity panel.
  - When ONFH and ROD disagree in sign, ONFH's coefficient turns negative (-3.71, t -2.76) and ROD's stays positive (3.59, t 3.54). The first half hour is not the signal; the whole day is.
  - **S&P 500, conditional on dealer net gamma exposure (NGE), 1996-2020: NGE(t-1) >= 0, beta 0.82 (t 1.03), R-squared 0.05%; NGE(t-1) < 0, beta 6.63 (t 4.78), R-squared 3.58%.** 2,930 negative-NGE days against 3,158 positive.
  - **Gold (GC, 1984-2020, 9,044 days):** beta(ONFH) 1.43 (t 2.98), R-squared 0.23%, out-of-sample 0.18%; beta(ROD) 1.09 (t 2.95), R-squared 0.25%, out-of-sample **0.08%**. Commodities pooled: out-of-sample R-squared 0.07%. The effect exists in gold but is about a thirtieth of its size in equity futures.
  - Timing strategy (long LH if ROD > 0, else short), no costs: equity futures Sharpe 1.73, success rate 0.55; commodities Sharpe 1.42, success 0.56. Positive net Sharpe in ES at one tick of cost.
  - The LH move **reverses over the next three days** (price pressure, not information), and the predictability does **not** extend past 16:00 into the 16:00-16:15 futures session.
  - Stable across 1974-1999 and 2000-2020.
- **After publication.** R1: a vendor measurement finds the unconditional ROD-to-LH slope flat in SPX from April 2022 to August 2026 (t 0.6), but +0.055 (t 3.1) on the 15% of sessions with dealers short gamma. That is the paper's conditional result surviving while the unconditional one does not.
- **As a combination.** Context = dealer gamma sign (our options regime) plus the sign and size of ROD; trigger = 15:30 for ES and NQ. For GC: 13:00, with an expected effect so small that it is a context flag at most.
- **Caution.** The gamma proxy assumes dealers are long all calls and short all puts; ours is built differently, so the sign convention has to be checked before the result is borrowed. The three-day reversal matters for any hold that crosses the close.

#### E3. Intraday time-series momentum across 16 developed markets

- **Source.** Zeming Li, Athanasios Sakkas and Andrew Urquhart, "Intraday time series momentum: Global evidence and links to market characteristics", *Journal of Financial Markets* 57 (2022) 100619. <https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3460965>. **Grade A** (abstract read).
- **Mechanism claimed.** Microstructure plus behaviour (late-informed trading, slow reaction).
- **Evidence.** First-half-hour to last-half-hour momentum is significant in- and out-of-sample in most of 16 markets, and stronger when liquidity is low, volatility high and news discrete.
- **As a combination.** Supports a *volatility-regime* context on E1/E2: the last-half-hour continuation is worth testing only on high-realised-volatility or news days.
- **Caution.** Index-level evidence; no gold.

#### E4. The overnight drift in ES: 02:00-03:00 ET after a selloff, now gone

- **Source.** Nina Boyarchenko, Lars C. Larsen and Paul Whelan, "The Overnight Drift", *Review of Financial Studies* 36(9) (2023) 3502-3547; NY Fed Staff Report 917 (2020). <https://www.newyorkfed.org/research/staff_reports/sr917>. **Grade A**. Follow-up by the same group: "The Disappearing Overnight Drift", *Liberty Street Economics*, July 2026, <https://libertystreeteconomics.newyorkfed.org/2026/07/the-disappearing-overnight-drift/>. **Grade A** (central-bank research).
- **Mechanism claimed.** Dealers absorb the institutional order imbalance at the US close and demand a discount for carrying it overnight; when Europe opens, modest incoming flow moves the thin book and the discount unwinds. Expected overnight return = order imbalance x variance / risk-bearing capacity.
- **Conditions.** ES, 02:00-03:00 ET (Frankfurt and London open). Asymmetric: a **selloff** into the close produces a robust positive reversal in that hour; a rally produces a much weaker one.
- **Evidence.** 1998-2020: the hour earned about 3.7% a year, more than 60% of the contract's 5.9% close-to-close return.
- **After publication.** **January 2021 to December 2025 (1,245 days): the hour averaged close to zero.** The authors trace it to the order-imbalance channel: the dispersion of relative signed volume at the close fell from 6.5% to 2.9%, and the link between closing imbalance and the overnight return broke. Variance and overnight liquidity barely changed. Overnight-capture ETFs launched in June 2022 on this mechanism closed fourteen months later.
- **As a combination.** Historically: context = a down close with heavy sell imbalance; trigger = 02:00. Now: a refutation to register (R2) and a reason not to put the European-open hour in any ES/NQ combination without a fresh discovery test.
- **Caution.** Gold not tested. This is the cleanest case in the whole domain of an effect with a named mechanism, measured by its own authors, disappearing after publication.

#### E5. Overnight versus intraday returns

- **Sources.** Dong Lou, Christopher Polk and Spyros Skouras, "A tug of war: Overnight versus intraday expected returns", *JFE* 134 (2019) 192-213, <https://personal.lse.ac.uk/polk/research/TugOfWar.pdf>. **Grade A.** For gold: Quantified Strategies, "A quantitative look at the gold overnight strategy", <https://quantifiedstrategies.substack.com/p/a-quantitative-look-at-the-gold-overnight>. **Grade C** (vendor backtest, method stated, period not stated).
- **Mechanism claimed.** Different clienteles trade at different times: individuals at the open, institutions through the day and at the close. Momentum profits are earned overnight and reversal profits intraday, in a persistent tug of war.
- **Evidence.** Lou-Polk-Skouras is cross-sectional (individual stocks and factors), 14 strategies; not an index-direction result. The gold claim: GLD close-to-open (16:00 to 09:30) returned about 11.4% a year against 11.8% buy-and-hold, with open-to-close roughly flat; about 0.04% per night; "probably not tradable after costs".
- **As a combination.** Context only: a session-of-day drift for GC (rises outside US hours, flat inside them) is a prior to test on our tape with the timing rule, not a trigger.
- **Caution.** Our own tape says no half-hour slot carries a direction. A 0.04% per-night drift is far below what a 30-minute slot test can see, so the two are not in conflict, but the drift is also far too small to trade intraday. See E14 for the London-fix version of the same claim.

#### E6. Opening range breakout (Crabel) and its replications

- **Sources.**
  - Toby Crabel, *Day Trading with Short Term Price Patterns and Opening Range Breakout* (Traders Press, 1990). **Grade B**: Crabel went on to run Crabel Capital Management, a large systematic fund, and the book states falsifiable rules (a "stretch" above or below the opening range; inside days and four-day narrowing ranges, NR4, as precursors of trend days). Its own S&P test: inside-day ORB entries won 68% of trades, 1982-1987, in-sample.
  - Ulf Holmberg, Carl Lönnbark and Christian Lundström, "Assessing the profitability of intraday opening range breakout strategies", *Finance Research Letters* 10(1) (2013) 27-33. <https://ideas.repec.org/p/hhs/umnees/0845.html>. **Grade A** (abstract read). Crude oil futures, 1983-2011: returns significantly above zero and a success rate above a fair game.
  - Carlo Zarattini and Andrew Aziz, "Can Day Trading Really Be Profitable?" SSRN 4416622 (2023), and Zarattini, Barbon and Aziz, "A Profitable Day Trading Strategy for the U.S. Equity Market", SSRN 4729284 (2024). **Grade A-minus**: working papers with data, written by practitioners who sell trading education and fund services. QQQ 2016-2023: take the direction of the first five-minute bar at 09:35, stop at the other side of that bar, target ten times the risk, exit at the close; assumes no spread and no slippage. The 2024 paper restricts it to "stocks in play" (unusual volume on news), 7,000 stocks, 2016-2023, Sharpe 2.8 in its own backtest.
  - Independent replication: G. Brusco, "zarattini-2023-orb-qqq", <https://github.com/giovannibrusco/zarattini-2023-orb-qqq>. **Grade C** (public code, not reviewed). Reproduces the gross edge of $0.070 a share over about 1,775 trades, but net profit crosses zero at **about 2.2 cents a share of slippage**, inside the spread. Requiring the NQ 09:25 bar to agree lifts the edge to $0.125 a share (t 2.05) **with 76% of that profit from 2022 alone**; a QQQ-only placebo gives t 1.27. The Sharpe bootstrap interval [0.05, 1.41] overlaps buy-and-hold's [-0.03, 1.47].
  - Mathias Mesfin, "Structural Limits of OHLCV-Based Intraday Momentum Signals in MNQ Futures: A Systematic Falsification Study", arXiv 2605.04004 (v3, September 2026). **Grade A-minus** (single-author working paper with a stated walk-forward and permutation protocol). MNQ 2021-2025, 947 days: the long ORB fails (out-of-sample t 0.88, unstable by year).
- **Mechanism claimed.** After a contraction (inside day, NR4), a range expansion is likely; the first move away from the open by more than noise reveals order imbalance that continues.
- **As a combination.** Context = prior-day contraction (inside day or NR4 on the daily bar) plus our options regime (dealers short gamma, which amplifies a breakout); trigger = a break of the 09:30-09:35 or 09:30-10:00 range in ES/NQ, or of the 08:20-08:50 range in GC.
- **Caution.** Every modern test with realistic costs on an index product (QQQ replication, MNQ falsification) finds the unconditional ORB at or below zero. What survives is conditional and regime-bound (2020, 2022). The contraction-then-expansion precondition is the part worth testing, because it is a volatility claim, and our tape does show volatility structure without direction.

#### E7. Large opening moves in index futures reverse; cash-index gaps continue on the day (a conflict)

- **Sources.**
  - James L. Grant, Avner Wolf and Susana Yu, "Intraday price reversals in the US stock index futures market: A 15-year study", *Journal of Banking & Finance* 29(5) (2005) 1311-1327. <https://ideas.repec.org/a/eee/jbfina/v29y2005i5p1311-1327.html>. **Grade A** (abstract read). S&P 500 futures, November 1987 to September 2002: highly significant intraday reversals after large price changes at the open, stronger after large **up** opens; significance falls sharply after a bid-ask cost proxy. Earlier: Fung, Mok and Lam, "Intraday price reversals for index futures in the US and Hong Kong", *JBF* (2000), reversal in the first half hour to hour.
  - Alex Plastun, Xolani Sibande, Rangan Gupta and Mark Wohar, "Price gap anomaly in the US stock market: The whole story", *North American Journal of Economics and Finance* 52 (2020). **Grade A**, full text read. DJI, S&P 500, NASDAQ cash indices 1928-2018: on the gap day prices move **in the direction of the gap**, not on the day after; gaps are filled within five days only about 20% of the time; the effect weakened after the 1990s (S&P gap-direction trade success 99% in 1949-1958, 61-67% since 1989).
  - Vendor gap-fill statistics (tradingstats.net for NQ 2015-2025; Trade That Swing for SPY): **Grade C**. Small gaps fill the same day most of the time, large gaps rarely; one vendor reports a 21% fill rate when a large gap, high volatility and an open outside the prior range coincide.
- **Mechanism claimed.** Reversal: overreaction to overnight news and thin opening liquidity. Continuation: slow incorporation of information.
- **The conflict and why.** Plastun's gaps are measured on the **cash index**, whose historical open was stale (unopened stocks carry yesterday's close), which manufactures "continuation"; its gap threshold was also chosen separately for each decade to give about 100 gaps (0.01% in 1969-1998, 0.34% in 2009-2018). The futures study, which has no stale open, finds reversal. For ES and NQ, the futures evidence is the relevant one.
- **As a combination.** Context = gap size in units of recent overnight range or ATR, and whether the open is inside or outside the prior day's range; trigger = the first 30 to 60 minutes. Candidate: *large gap up, open inside the prior range, dealers long gamma, fade toward the prior close.*
- **Caution.** The reversal lost most of its significance after costs in 2005. Gap definitions are the whole game, so the definition must be frozen in the plan before any number exists.

#### E8. The U-shape of intraday volatility and volume

- **Sources.** Torben Andersen and Tim Bollerslev, "Intraday periodicity and volatility persistence in financial markets", *Journal of Empirical Finance* 4 (1997) 115-158. **Grade A.** Wood, McInish and Ord, *Journal of Finance* (1985); Harris, *JFE* (1986). Baltussen et al. (E2) Fig. 1 shows the same U in volume for equity, bond, commodity and currency futures (2003-2020).
- **Evidence.** Volatility is high after the open and before the close, low at midday, in S&P futures; for FX and 24-hour markets the pattern follows the opening and closing of each region. For precious metals: Batten, Lucey, McGroarty, Peat and Urquhart, "Stylized facts of intraday precious metals", *PLOS One* (2017), gold, silver, platinum, palladium, 5-minute, May 2000 to April 2015: strong periodicity in returns, volatility, volume and spread tied to the opening and closing of world markets, with the tightest spreads while Europe is open. **Grade A** (abstract read).
- **As a combination.** Not a direction signal. It is the denominator: any extension or breakout threshold must be scaled by the slot's own typical range, which is what Zarattini-Aziz-Barbon's "noise area" does (E9).
- **Agreement with our tape.** Our measured seven-fold variation across the 46 Globex half-hour slots, with no slot carrying a direction, is exactly this literature's result.

#### E9. Noise-area intraday momentum on SPY (volatility-scaled breakout)

- **Source.** Carlo Zarattini, Andrew Aziz and Andrea Barbon, "Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)", SSRN 4824172 (May 2024, revised April 2025); Swiss Finance Institute RP 24-97. **Grade A-minus** (working paper; the practitioner authors run Concretum Group). Review: Quant Macro, "Paper Review: An Effective Intraday Momentum Strategy", <https://quantmacro.substack.com/p/paper-review-an-effective-intraday>.
- **Mechanism claimed.** Demand-supply imbalance that pushes price outside its time-of-day noise band continues, amplified by gamma hedging.
- **Conditions.** A band around the open whose width at each minute is the average absolute move from the open to that minute over the previous 14 days; enter on a break of the band, checked on the half-hour; trailing stop at the band or VWAP; flat at the close; volatility-targeted size.
- **Evidence.** Own backtest 2007 to early 2024: 19.6% a year net, Sharpe 1.33; hit rate about 43% (convex payoff); better when VIX is above 20. The reviewer flags missing execution assumptions and no error bars.
- **As a combination.** This is a direct template for the "extension in volatility units" context: *price outside the slot-scaled noise band, dealers short gamma, VIX regime high, go with it, trail at VWAP.*
- **Caution.** Own backtest only; no out-of-sample by an independent party found. The same authors' ORB result did not survive realistic slippage (E6).

#### E10. Initial balance (the first hour, 09:30-10:30)

- **Sources.** J. Peter Steidlmayer's Market Profile (CBOT, 1980s) and James Dalton, *Mind Over Markets*. **Grade B** for the framework (named practitioners, a specific vocabulary), **C** for its statistics. Vendor statistics: tradingstats.net, "Initial Balance Breakout Statistics: ES & NQ Futures 2015-2025". **Grade C.**
- **Evidence.** 97.8% of ES days and 96.2% of NQ days break the IB at least once; narrow-IB days break 98.7% of the time, very wide ones 67-77%.
- **Caution.** An IB break rate near 98% is close to a tautology (any one-hour range is usually exceeded in the remaining five and a half hours); it is not an edge. The testable content is the *narrow IB* versus *wide IB* conditioning (again volatility contraction then expansion, as in E6), and the direction of the first extension.
- **As a combination.** Context = IB width relative to the 20-day median IB; trigger = the first extension beyond the IB. Pairs with E6.

### Part B. Gold (GC)

**Clock note for every London-timed item.** The LBMA auctions run at 10:30 and 15:00 London, which is 05:30 and 10:00 ET for most of the year but **06:30 and 11:00 ET** in the two windows when the US and UK daylight-time switches disagree (second Sunday of March to last Sunday of March; last Sunday of October to first Sunday of November). A slot test on the exchange clock that ignores this blurs the auction across two slots for about three weeks a year.

#### E11. The LBMA PM auction (10:00 ET): leakage before 2015, a public imbalance after

- **Sources.** Andrew Caminschi and Richard Heaney, "Fixing a leaky fixing: Short-term market reactions to the London PM gold price fixing", *Journal of Futures Markets* 34(11) (2014) 1003-1039, SSRN 2515582. **Grade A** (abstract and secondary accounts read): during the old telephone fix, GC and GLD moved in the direction of the eventual fix price before it was published. Angelo Aspris, Sean Foley, Fergus Gratton and Peter O'Neill, "Transparency in commodities markets", EFMA 2017 working paper, <https://www.efmaefm.org/> (full text read). **Grade A.**
- **Mechanism.** Before 20 March 2015 the fix was a private call among member banks, so the order imbalance was known to a few before the price was published. The ICE electronic auction that replaced it runs 45-second rounds and publishes the aggregate imbalance live.
- **Evidence (Aspris et al.).** GC, GLD, SI, PL, PA at five-second frequency, 14 February 2012 to 30 April 2015. Leakage in the old regime of 4-10 basis points across the metals. For gold, the direction-adjusted cumulative return at the end of the auction was 9.08 bp before and 6.70 bp after the reform, a difference that is **not** significant; spreads narrowed and depth rose significantly. Most price discovery is complete within minutes of the start; gold's auction almost always ends within ten minutes.
- **After publication.** Gold's post-reform sample in this paper is **six weeks** (20 March to 30 April 2015). No later intraday study of the ICE auction was found.
- **As a combination.** The move in the fix direction during the auction survived the reform because the imbalance is now public information. Candidate: *GC flow during 10:00-10:10 ET agreeing with the auction's published imbalance; trigger = the auction's end.* We do not have the ICE imbalance feed, so the testable version with our tape is only "does GC flow in 10:00-10:15 carry direction into 10:15-11:00".
- **Caution.** 10:00 ET is also the release time for ISM, consumer sentiment, JOLTS and new home sales. A 10:00 finding in GC cannot be attributed to the auction unless data days are separated.

#### E12. Where gold price discovery happens: COMEX leads, in every time zone

- **Sources.** Martin Hauptfleisch, Tālis Putniņš and Brian Lucey, "Who sets the price of gold? London or New York", *Journal of Futures Markets* 36(6) (2016) 564-586, SSRN 2606587 (full text read). **Grade A.** Neharika Sobti, Sanjay Sehgal and Balakrishnan Ilango, "How do macroeconomic news surprises affect round-the-clock price discovery of gold?", *International Review of Financial Analysis* 78 (2021), <https://ideas.repec.org/a/eee/finana/v78y2021ics1057521921002209.html> (abstract read). **Grade A.**
- **Evidence.** One-second midquotes, 1997-2014: COMEX futures carry about 7.7% of global gold turnover against London OTC's 78%, yet their information leadership share is about 66% (above 80% in 2002-2007). Before COMEX's 2006 electronic upgrade the futures' share was 6 points higher in US and UK hours; afterwards only 1-2 points, so the time-zone pattern largely vanished. Around the AM fix the London market gains speed. Sobti et al. (one-minute, New York, London, Shanghai): New York futures lead with a 56% information share; the London-New York overlap carries 51% of sequential price discovery; US news surprises raise New York's leadership, Chinese news has negligible effect.
- **As a combination.** A reason to trust GC flow as an information-bearing reading in all sessions, strongest on US news. It also offers a mechanism for our measurement that the London morning is the weakest block: the AM fix window is where London, not COMEX, gains speed, so a COMEX flow reading there is the least likely to lead.

#### E13. Gold rises overnight and falls in the COMEX day session

- **Sources.** Laurence Blose, Vijay Gondhalekar and Alan Kort, "Overnight versus day returns in gold and gold related assets", *Journal of Economics and Finance* 42(3) (2018) 526-549, <https://link.springer.com/article/10.1007/s12197-017-9403-0> (abstract read). **Grade A.** Blose and Gondhalekar, *Applied Economics Letters* 21(18) (2014), 1985-2012 (abstract read). **Grade A.**
- **Evidence.** "Overnight returns are significantly positive while day returns are significantly negative" in front-month COMEX gold, the London fix, mining stocks, and gold funds and ETFs; the pattern holds in bull and bear markets and survives costs (2018). The 2014 paper: the asymmetry "has weakened substantially over the years, but it is still present". The day session is the old floor session, 08:20-13:30.
- **Conflict with our tape.** Our 46-slot test found no slot carrying a direction. The two are compatible if the drift is spread thinly across many slots, which is the case the slot test is weakest at; a session-level test (08:20-13:30 against 13:30-08:20) is a different question and must be named in its own plan.
- **As a combination.** Context only: a GC long taken inside 08:20-13:30 carries a small historical headwind and a short a small tailwind, so the flow confirmation needed for a long there should be stricter.

#### E14. The PM fix "down-move" claim and its rebuttal

- **Sources.** Rosa Abrantes-Metz and Albert Metz, unpublished draft research paper screening spot gold 2001-2013 around the PM fix, reported by Bloomberg on 28 February 2014, <https://www.bloomberg.com/news/articles/2014-02-28/gold-fix-study-shows-signs-of-decade-of-bank-manipulation>. **Grade A-minus, contested** (the draft was not read; numbers are as quoted in the rebuttal). Rebuttal: Peter Fertig, "Has there been a decade of London PM gold fixing manipulation?", *LBMA Alchemist* 73, <https://www.lbma.org.uk/alchemist/issue-73/has-there-been-a-decade-of-london-pm-gold-fixing-manipulation>. **Grade B** (an industry analyst, specific counter-mechanisms). The retail "gold is sold down between the AM and PM fix" genre (05:30-10:00 ET) is **grade C**: no method, no sample.
- **Evidence.** Large moves during the PM fix were downward "at least two-thirds of the time in six different years between 2004 and 2013", and 92% of the time in 2010; not seen at the AM fix. Fertig's counter-explanations: 10:00 ET US data, institutional entry into US equities around 10:00, better afternoon liquidity for North American producers, and a seller-heavy mix of central banks and miners in those years.
- **Conflict with our tape.** None directly: the claim is about large moves inside a few minutes, pre-2015, conditioned on the move being large. It does not predict a direction for a 30-minute slot today, and our London-morning-weakest result concerns 03:00-08:00 ET, not the PM window.
- **As a combination.** Excluded as a direction prior. It survives only as a reason to separate 10:00 data days from non-data days in any 10:00-10:30 test (E11).

#### E15. 08:30 US data in gold

- **Sources.** Jun Cai, Yan-Leung Cheung and Michael Wong, "What moves the gold market?", *Journal of Futures Markets* 21(3) (2001) 257-278. **Grade A** (abstract read). John Elder, Hong Miao and Sanjay Ramchander, "Impact of macroeconomic news on metal futures", *Journal of Banking & Finance* 36(1) (2012) 51-65, <https://econpapers.repec.org/RePEc:eee:jbfina:v:36:y:2012:i:1:p:51-65>. **Grade A** (abstract read).
- **Evidence.** Cai et al., five-minute COMEX gold 1994-1997: the employment report, GDP, CPI and personal income move gold most. Elder et al., intraday 2002-2008: the response is "swift and significant", the 08:30 releases (non-farm payrolls, durable goods) have the largest impact, and a better-than-expected economy pushes gold **down** (copper up). Neharika Sobti, "What causes intraday price jumps and co-jumps in gold?", EFMA 2024 working paper (full text read, **grade A-minus**): COMEX gold and GLD, 07:30-16:00 ET, January 2010 to March 2018; 17% of intraday jumps fall in 08:00-09:00, 16% in 14:00-15:00 (FOMC) and 13% in 09:00-10:00; negative jumps slightly outnumber positive (562 against 539); **order imbalance, illiquidity and trading activity predict jumps**, and positive jumps are preceded by larger trade size and volume, negative ones by thinner liquidity.
- **As a combination.** Context = a scheduled 08:30 release and the sign of its surprise; trigger = GC flow in 08:35-09:00 that agrees with the surprise-implied direction. Without consensus data, the usable version is "flow agreement with the first five-minute move after 08:30".
- **Caution.** The response takes minutes, not half-hours; a 30-minute slot test will read 08:30 as a volatility slot (as ours does) and see no direction, because the surprise sign alternates. Our calendar times carry a known ET-offset defect (D575), which must be fixed or corrected before any release-time test.

#### E16. FOMC at 14:00 in gold

- **Source.** Basel Awartani, Syed Mujahid Hussain and Nader Virk, "How do the gold intra-day returns and volatility react to monetary policy shocks?", *International Review of Financial Analysis* 95 (2024), <https://ideas.repec.org/a/eee/finana/v95y2024ipbs1057521924004186.html> (abstract and search summary read). **Grade A.**
- **Evidence.** Five-minute GC, 2 January 2007 to 31 December 2020, 1,244,448 returns. Gold's return and volatility five minutes after the shock respond more to **looser** than to tighter surprises; the adjustment continues past five minutes; implied volatility falls from five minutes before to 25 and 55 minutes after.
- **As a combination.** Context = FOMC day and the options regime (implied volatility collapses after the statement). Trigger = GC flow in the direction of the 14:00-14:05 move, with a stronger prior on dovish surprises. The press conference at 14:30 is a second event inside the same slot.
- **Caution.** Surprise must be measured from fed funds or SOFR futures, which we do not carry.

#### E17. Shanghai and the Asian session

- **Sources.** Shanghai Gold Exchange benchmark auctions at 10:15 and 14:15 Beijing time (exchange rule; 22:15 and 02:15 ET while the US is on daylight time, 21:15 and 01:15 ET in winter). **Grade A** for the times. Gaoping Ma, Elie Bouri, Yahua Xu and Z. Ivy Zhou, "The 'night effect' of intraday trading: Evidence from Chinese gold and silver futures markets", *Global Finance Journal* 64 (2025), <https://ideas.repec.org/a/eee/glofin/v64y2025ics1044028325000110.html>. **Grade A** (abstract read). Jiang et al., "Night trading and market quality: Evidence from Chinese and US precious metal futures markets", *Journal of Futures Markets* (2020). **Grade A** (abstract read).
- **Evidence.** After SHFE opened its night session (21:00-02:30 Beijing, which overlaps the COMEX day), the first half hour of the **night** session became the predictor of Chinese gold futures' later returns, because domestic traders react to US news there; volatility spillovers from COMEX to Shanghai rose. Chinese news has negligible effect on global price discovery (E12).
- **As a combination.** The evidence runs from New York to Shanghai, not the reverse, so the Asian session is a weak context for a GC flow reading. The two SGE auction times are candidates for a named-in-advance event test, not priors.

#### E18. Day of week and the weekend in gold

- **Sources.** Brian Lucey and Edel Tully, "Seasonality, risk and return in daily COMEX gold and silver data 1982-2002", *Applied Financial Economics* (2006). **Grade A** (abstract read). Blose and Gondhalekar, "Weekend gold returns in bull and bear markets", *Accounting & Finance* 53(3) (2013) 609-622, <https://ideas.repec.org/a/bla/acctfi/v53y2013i3p609-622.html>. **Grade A** (abstract read).
- **Evidence.** Negative Monday returns in COMEX gold, 1982-2002. The weekend effect appears only in bear markets.
- **Relation to our tape.** Our Friday finding is about activity (quiet overnight and into the close), not return, so there is no conflict. Both papers end before electronic trading dominated, and the second makes the effect regime-dependent.
- **As a combination.** Not recommended as a direction prior. Day of week is already one of our named timing buckets, so it gets tested anyway.

#### E19. The gold calendar: roll, first notice, option expiry and month end

- **Sources.** CME rules: GC first notice day is the last business day of the month before the delivery month; the active months are February, April, June, August, October and December; monthly gold options (OG) expire four business days before the end of the month preceding the contract month. **Grade A** (exchange). Yiqun Mou, "Limits to arbitrage and commodity index investment: front-running the Goldman roll" (Columbia working paper, 2010, SSRN 1716841). **Grade A.**
- **Evidence.** Mou: the GSCI rolls from the fifth to the ninth business day of the month, and front-running that roll in calendar spreads earned Sharpe ratios up to 4.39 over 2000-2010 across the index's commodities. That is a **spread** effect, not a direction effect in the outright. For option expiry, the only studies found are pricing studies (Bailey, *Journal of Finance*, 1987); the pinning literature is on equities (E23). No intraday study of gold month end was found.
- **Agreement with our tape.** Our finding that gold option expiry days are quieter agrees in sign with the pinning mechanism (dealers long gamma near a large strike damp the move).
- **As a combination.** Context flags, not triggers: roll week (volume migrating before first notice), OG expiry day (expect lower range, so shrink any extension threshold), and the index-roll window. Roll week is also a data-hygiene flag, because our minute-bar history holds one contract per product and the roll contaminates any pool that spans it.

### Part C. ES and NQ: scheduled flows, expiries and the calendar

#### E20. FOMC day: the pre-announcement drift (gone) and the post-announcement reversal

- **Sources.** David Lucca and Emanuel Moench, "The pre-FOMC announcement drift", *Journal of Finance* 70(1) (2015) 329-371; NY Fed Staff Report 512. **Grade A.** Alexander Kurov, Marketa Wolfe and Thomas Gilbert, "The disappearing pre-FOMC announcement drift", *Finance Research Letters* 40 (2021) 101781, <https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3134546>. **Grade A** (abstract read). Tommaso Baglioni and Ruy Ribeiro, "The FOMC announcement reversal", SSRN 4182628 (2022). **Grade A-minus** (working paper, abstract read). Oliver Boguth, Adlai Fisher, Vincent Grégoire and Charles Martineau, "Noisy FOMC returns? Information, price pressure, and post-announcement reversals", SSRN 4131740. **Grade A-minus** (abstract level).
- **Evidence.** Lucca-Moench, S&P 500, September 1994 to March 2011: +49 bp on average in the 24 hours before scheduled announcements, about 80% of annual realised excess returns, not reversed afterwards. Kurov et al., extended to December 2019: the drift "essentially disappeared after 2015", with and without press conferences. Baglioni-Ribeiro, 180 scheduled announcements, 1997-2020: the return after the announcement is strongly **negatively** related to the pre-announcement return; buying (selling) ES just before 14:00 after a negative (positive) run-up and exiting at the close gave a Sharpe more than 2.5 times the pre-FOMC drift's. A vendor rerun over 1990-2026 reports Sharpe 0.47 (paperswithbacktest.com, grade C). Boguth et al.: announcement-day returns partially mean-revert, consistent with price pressure.
- **As a combination.** Context = scheduled FOMC day plus the sign and size of the move from the open (or from 14:00 the day before) to 13:55; trigger = 14:00, or the 14:30 press conference, with our flow turning against the run-up. This is a **reversal** combination on a named day, the opposite of the last-hour continuation our discovery dates paid for; FOMC days must be a pre-named exception in any last-hour test rather than a surprise inside it.
- **Caution.** The pre-announcement drift is a registered refutation (R6). The reversal has one working paper and a weak vendor rerun behind it.

#### E21. The close: the 15:50 imbalance and the closing auction

- **Source.** Vincent Bogousslavsky and Dmitriy Muravyev, "Who trades at the close? Implications for price discovery and liquidity", *Journal of Financial Markets* 66 (2023), SSRN 3485840 (abstract and summaries read). **Grade A.** Imbalance publication times are exchange rules: NYSE publishes closing imbalances from 15:50 ET each second (NYSE closing-auction fact sheet), and Nasdaq's net order imbalance indicator runs from 15:50, every ten seconds to 15:55 and every second after (Nasdaq Closing Cross FAQ). **Grade A** for the timing.
- **Evidence.** The closing auction was 7.5% of daily US stock volume in 2018, up from 3.1% in 2010, driven by indexing and ETFs. Closing prices often deviate from the closing midquote; the deviation **reverts by half shortly after the close and fully overnight**. As volume migrates to the close, liquidity at the open deteriorates.
- **As a combination.** Context = the day's rest-of-day move and dealer gamma (E2); trigger = 15:50. ES and NQ flow in 15:50-16:00 that agrees with the rest-of-day sign on a short-gamma day is the testable form with our tape (we do not carry the imbalance feed).
- **Caution.** Every piece of evidence here says the closing move is price pressure that gives back overnight, so the hold ends at 16:00. The E2 three-day reversal says the same.

#### E22. Leveraged-ETF and option-hedging flows into the close

- **Sources.** Minder Cheng and Ananth Madhavan, "The dynamics of leveraged and inverse exchange-traded funds", *Journal of Investment Management* (2009). **Grade A.** Ivan Ivanov and Stephen Lenkey, "Do leveraged ETFs really amplify late-day returns and volatility?", *Journal of Financial Markets* 41 (2018) 36-56, SSRN 2504012. **Grade A** (abstract read). Andrea Barbon, Heiner Beckmeyer, Andrea Buraschi and Mathis Moerke, "Liquidity provision to leveraged ETFs and equity options rebalancing flows: Evidence from end-of-day stock prices", Swiss Finance Institute RP 22-40, SSRN 3925725. **Grade A-minus** (abstract read).
- **Mechanism.** A fund with leverage x must buy (x² - x) times its assets times the day's return near the close, in the direction of the day. Option dealers short gamma must do the same.
- **Evidence.** Cheng-Madhavan (via E2): LETF rebalancing was 16.8% of market-on-close volume on a 1% day and 50.2% on a 5% day. Ivanov-Lenkey, US equity ETFs 2006-2014: investor capital flows largely offset the rebalancing, and after controlling for them the effect on late-day returns and volatility is "economically insignificant". Barbon et al.: a large negative aggregate gamma imbalance produces end-of-day momentum, a positive one end-of-day reversal; both revert at the next open; the **option-gamma effect is persistent while the LETF effect is decreasing over time**.
- **As a combination.** This is the flow behind E2, and it argues for using the options-gamma regime, not an LETF estimate, as the context. Candidate: *short-gamma regime and a large rest-of-day move; last-half-hour flow agreeing; exit at 16:00.* A long-gamma regime with a large move is the mirror candidate for end-of-day reversal.
- **Caution.** Evidence is on single stocks and US equity ETFs; ES and NQ are where the hedges are placed, so the sign should carry, but the size is unmeasured for futures.

#### E23. Expiry: pinning, anti-pinning, quarterly settlement and 0DTE

- **Sources.** Sophie Ni, Neil Pearson and Allen Poteshman, "Stock price clustering on option expiration dates", *Journal of Financial Economics* 78 (2005). **Grade A.** Benjamin Golez and Jens Jackwerth, "Pinning in the S&P 500 futures", *Journal of Financial Economics* 106(3) (2012) 566-585, <https://ideas.repec.org/a/eee/jfinec/v106y2012i3p566-585.html> (abstract read). **Grade A.** Chukwuma Dim, Bjørn Eraker and Grigory Vilkov, "0DTEs: Trading, gamma risk and volatility propagation", SSRN 4692190 (2023-2024). **Grade A-minus** (abstract and summaries read).
- **Evidence.** Optionable stocks close near a strike on expiry Fridays, from delta-hedge rebalancing (and some manipulation). S&P 500 futures are **pulled toward** the at-the-money strike on days when serial options on the futures expire, and **pushed away** from it just before SPX index options expire ("anti-cross-pinning"); the driver is market makers rebalancing hedges as time decay changes their deltas, plus retail reselling and early exercise of in-the-money options. 0DTE: high 0DTE open-interest gamma does **not** propagate past volatility, and 0DTE presence dampens volatility through market makers' hedging needs, mostly via longer-dated options that have become 0DTE.
- **As a combination.** Context = expiry day (monthly third Friday, the quarterly settlement, and daily 0DTE) plus our options regime (distance to the largest open-interest strike, dealer gamma sign). Trigger = our flow fading a move away from that strike in the afternoon while dealers are long gamma. The anti-pinning result is a named exception: before SPX index expiry the pull reverses.
- **Agreement with our tape.** Gold option expiry days being quieter is the same mechanism (E19).

#### E24. Turn of the month and month-end rebalancing

- **Sources.** Josef Lakonishok and Seymour Smidt, "Are seasonal anomalies real? A ninety-year perspective", *Review of Financial Studies* 1(4) (1988). **Grade A.** John McConnell and Wei Xu, "Equity returns at the turn of the month", *Financial Analysts Journal* 64(2) (2008). **Grade A.** Erkko Etula, Kalle Rinne, Matti Suominen and Lauri Vaittinen, "Dash for cash: Monthly market impact of institutional liquidity needs", *Review of Financial Studies* 33(1) (2020) 75-111. **Grade A.** Campbell Harvey, Michele Mazzoleni and Alessandro Melone, "The unintended consequences of rebalancing", NBER w33554 (2025), <https://www.nber.org/papers/w33554>. **Grade A.** Post-publication check: Quantseeker, "Turn-of-the-month strategies: do they still work?", <https://www.quantseeker.com/p/turn-of-the-month-strategies-do-they>. **Grade C.**
- **Evidence.** Lakonishok-Smidt: about 12 bp a day over the last trading day and the first three of the next month. Etula et al.: month-end payments force institutions to sell; with three-day settlement the selling had to be done by T-4, so equity prices are depressed around T-4 and recover at the turn. Harvey et al., 1997-2023: when equities are overweight against a 60/40 target, a one-standard-deviation signal predicts **-17 bp in equities the next day**; the calendar signal works from about five days before month end; the trade is S&P 500 futures against 10-year Treasury futures. A blog rerun of Harvey et al. gets Sharpe 0.94. Quantseeker: the classic [0, +3] window is no longer significant in US indices on recent data, and the [-3, +3] window shows 5-12 bp "with a consistent downtrend over the last decade".
- **As a combination.** Context = the last five trading days of a month or quarter plus the month-to-date equity-versus-bond return (the rebalancing direction); trigger = last-hour flow in ES agreeing with the rebalancing direction.
- **Caution.** US settlement moved to T+1 in May 2024, so the T-4 date in Etula et al. has moved by construction; the mechanism predicts a later window now. These are daily effects; intraday they are context flags.

#### E25. VIX expiration (Wednesday 09:30)

- **Source.** John Griffin and Amin Shams, "Manipulation in the VIX?", *Review of Financial Studies* 31(4) (2018) 1377-1417. **Grade A** (abstract read).
- **Evidence.** At the VIX settlement (the special opening quotation built from SPX options at the 09:30 open on settlement Wednesday), volume in out-of-the-money SPX options spikes exactly as the settlement formula rewards; the VIX settles about 31 bp high on the most conservative measure. The abstract reports nothing about the index level or futures direction.
- **As a combination.** A context flag for the 09:30-10:00 slot on VIX settlement days (options-regime readings may be distorted in the first minutes). Not a direction candidate.

#### E26. Day of week in ES and NQ

- **Source.** G. William Schwert, "Anomalies and market efficiency", *Handbook of the Economics of Finance* (2003). **Grade A.**
- **Evidence.** The weekend (Monday) effect, the size effect and several calendar anomalies weakened or vanished after they were published. No recent peer-reviewed day-of-week direction result for ES or NQ was found.
- **Relation to our tape.** Our Friday result is about activity, not direction. Day of week stays one of the named timing buckets and is tested anyway; no direction prior should be attached to it.

### Part D. Prior-move context

#### E27. Extension from VWAP or the open in volatility units; trend day against range day

- **Sources.** The volatility-scaled noise band (E9); rest-of-day size under short gamma (E2); large-open reversals (E7); contraction then expansion (E6, E10). Carlo Zarattini and Andrew Aziz, "Volume Weighted Average Price (VWAP): The holy grail for day trading systems", SSRN 4631351 (2023). **Grade A-minus** (working paper by trading educators): long above VWAP, short below, QQQ 2018-2023, Sharpe 2.1 net of commissions only. Day types (trend, normal, balance) from Dalton's Market Profile: **grade B** framework, no published statistics.
- **What is robust.** Only two things. (1) **Scaling**: extension must be measured against the typical move at that time of day, because intraday volatility is U-shaped and varies about seven-fold across our slots (E8). (2) **Regime dependence**: an extension continues when dealers are short gamma and reverts when they are long (E2, E22), and large opening extensions revert on average (E7). No unconditional "extended from VWAP, so fade" or "extended, so follow" result survives in the evidence found.
- **As a combination.** Context = |price - VWAP| divided by the slot-scaled noise band, plus the gamma regime, plus day type read from IB width and whether the open was inside the prior range. Candidates: *extended beyond the band in a short-gamma regime, flow agreeing, follow with a VWAP stop*; *extended beyond the band in a long-gamma regime, flow diverging (absorption against the move), fade toward VWAP*.
- **Caution.** Both candidates are built from grade-A parts, but nobody has tested the joint rule; each is a new hypothesis and needs its own holdout.

### Part E. Intermarket at intraday horizons

#### E28. ES against NQ: leadership and non-confirmation

- **Sources.** Joel Hasbrouck, "Intraday price formation in U.S. equity index markets", *Journal of Finance* 58(6) (2003). **Grade A.** Brusco's QQQ replication (E6). **Grade C.**
- **Evidence.** The E-mini futures dominate price discovery for their own indices, against the ETFs and the cash markets. No peer-reviewed study was found that tests ES-NQ disagreement ("non-confirmation") as a directional signal. The only quantitative test found of cross-index confirmation is Brusco's: requiring the NQ 09:25 bar to agree lifted the QQQ ORB edge to t 2.05, but 76% of that came from 2022 and a placebo gave t 1.27.
- **As a combination.** Weak. ES and NQ are highly correlated intraday, so two agreeing readings from ES and NQ are **not** two independent kinds of evidence in the sense the combination logic needs. Disagreement (one makes a new session high, the other does not) is a grade-C hypothesis worth one pre-registered test at most.

#### E29. Gold against the dollar and real yields

- **Sources.** Robert Barsky, Craig Epstein, Adrian Lafont-Mueller and Younggeun Yoo, "What drives gold prices?", *Chicago Fed Letter* 464 (November 2021) (full text read). **Grade A.** Janus Henderson, "What's behind the divergence between gold and real Treasury yields?", <https://www.janushenderson.com/en-us/advisor/article/chart-to-watch-whats-behind-the-divergence-between-gold-and-real-treasury-yields/>. **Grade C** (pointer).
- **Evidence.** Gold falls when long-term real rates rise, in annual levels, quarterly innovations and daily changes. Daily, January 2003 to February 2021: change in log gold on the change in the TIPS yield -0.011, on the break-even rate +0.027, **R-squared 0.012**. Since 2022, heavy central-bank buying has pulled gold away from real yields; one bank quotes an R-squared of about 3% for 2022-2023 (secondary, unverified). No peer-reviewed intraday gold-dollar study was found; the -0.5 to -0.8 correlations quoted by brokers are daily and unsourced.
- **As a combination.** We have no dollar, yield or TIPS tape, so this cannot enter a combination without a new feed. On 08:30 and FOMC days the dollar and yields move with gold's surprise response (E15, E16), so the release itself is the usable proxy.

#### E30. Equity risk-off and gold: the intraday flight to gold

- **Source.** Dirk Baur and Konstantin Kuck, "The timing of the flight to gold: An intra-day analysis of gold and the S&P500", *Finance Research Letters* 33 (2020) 101187, SSRN 3243111 (abstract read). **Grade A.**
- **Evidence.** Five-minute S&P 500 and gold spot and futures, 2007-2018: extreme negative five-minute S&P returns are followed by a **positive** gold reaction; on days of extreme equity declines gold **keeps rising after US stock hours**; extreme daily equity losses build slowly, over several hours.
- **As a combination.** The one intermarket item our tape can test directly, and it uses two different markets as the two kinds of evidence. Candidate: *ES in an extreme five-minute decline (beyond a slot-scaled threshold named in advance), GC buy flow agreeing; hold GC into 16:00-18:00.*
- **Caution.** A 2007-2018 sample; whether gold's haven response weakened after 2022 is untested here. A risk-off that is driven by a rates shock (yields up) can push gold down with equities, so the release type matters.

---

## 3. Gold against the index products: what transfers

| Finding | ES and NQ | GC | Why it does or does not transfer |
|---|---|---|---|
| U-shaped volatility (E8) | yes | yes, measured for metals | Tied to each region's open and close; the slot-scaled denominator transfers directly. |
| Late-day continuation under short gamma (E2, E22) | strong: out-of-sample R-squared 2.88% pooled, 3.58% on negative-gamma days | exists but about a thirtieth of the size (0.08%) | Needs a hedger who must be flat by the close. GC's equivalent window is **13:00-13:30** (old floor close and settlement), not 16:30-17:00. |
| Overnight drift at the European open (E4) | gone since 2021 | not tested | Mechanism is the US equity closing imbalance, which gold does not have. |
| Closing auction, MOC imbalance, LETF flows (E21, E22) | yes | no | Equity-only mechanisms. |
| Pinning at expiry (E23) | yes, S&P futures | not studied; our tape shows quieter OG expiry days | Same mechanism (dealer delta rebalancing near a large strike), different calendar (E19). |
| Turn of month, pension rebalancing (E24) | yes, decaying | no evidence | Driven by equity-bond allocation flows. |
| Pre-FOMC drift (E20) | gone after 2015 | not studied | Equity risk-premium result. |
| Macro releases (E15, E16) | yes, not covered here | yes: good US data pushes gold **down**; dovish FOMC surprises move gold more than hawkish ones | The sign is the opposite of the equity reaction to good growth news, which is why gold and ES disagreeing at 08:30 is expected, not a signal. |
| Session-of-day drift (E5, E13) | stock-level evidence only | overnight up, day session down, weakened | Gold-specific; a session-level test, not a slot test. |
| Price discovery location (E12) | E-minis lead their indices | COMEX leads London and Shanghai | Both support trusting our futures flow as information-bearing. |
| Flight to quality (E30) | the trigger | the response | The one cross-market item we can test on our own tape. |

**Our own measurements against the literature.** The seven-fold slot range with no slot carrying direction is what the U-shape literature predicts. The London morning being gold's weakest block fits the price-discovery evidence (London, not COMEX, gains speed around the AM fix). Quieter gold option expiry days fit the pinning mechanism. The discovery-date finding that going with the last hour paid is the published intraday-momentum effect, but the published evidence says it survives only when dealers are short gamma, and for GC the window that corresponds is 13:00-13:30, where the effect is small.

---

## 4. Excluded sources (grade D)

- **ICT "killzones" and "SMT divergence"** (YouTube and course material): session times and ES-NQ non-confirmation relabelled, with no published falsifiable test.
- **Medium, FXM Brand, "smart money trades gold in Asian hours"**: no data; the price-discovery evidence (E12, E17) runs the other way.
- **nordfx, quantvps and similar "best time to trade gold" pages**: volatility tables with no source or method; restate E8.
- **Sacred Traders and other ORB course resellers**: sales pages with unverifiable equity curves.
- **Mesfin's surviving "London Session Signal B"** (arXiv 2605.04004): one survivor from a sweep of many candidate signals, so the selection risk is the size of the result; the paper's falsifications are used, its survivor is not.
- **tradingstats.net "setup" and "edge" pages**: used only for the IB break rates in E10; the setups carry no method.
- **Chart Spots premium reports**: paywalled, no method visible.
- **Yinhong Zhao, "Preying on leveraged ETFs"** (arXiv 2608.03703, 2026): nine weeks of Korean single stocks; does not transfer to ES or NQ.
- **Broker DXY-gold correlation pages** (forex.com, FXNX, Phillip Nova): unsourced daily correlations, nothing intraday.
- **Ito and Yamada, NBER w23327** ("Did the reform fix the London fix problem?"): about the WM/Reuters FX fix, not gold; cited for gold in some summaries by mistake.
- **Sprott Money, "Looming COMEX gold option expiration"**: expiry-raid narrative, no data.
- **Vendor GC gamma dashboards** (CrossVol, FlashAlpha): product pages; the mechanism is covered by E19 and E23 and belongs to the options leg.

---

## 5. Refutations

- **R1. Unconditional intraday momentum has decayed (E1, E2).** FirmTape, "Intraday momentum is dead in the 0DTE era: we measured it on 1,085 SPX sessions", <https://dev.to/firmtape/intraday-momentum-is-dead-in-the-0dte-era-we-measured-it-on-1085-spx-sessions-43g0> (**grade C**, method stated): April 2022 to August 2026, rest-of-day to last-half-hour slope +0.006 ± 0.009 (t 0.6), flat in each year; on the 15% of sessions with dealers short gamma, +0.055 (t 3.1). "Market predictability before the closing bell rings", *Risks* 12(11) (2024) 180, <https://doi.org/10.3390/risks12110180> (**grade A**, abstract read): overnight effects and intraday momentum "diminished over time"; data to 2024. Baltussen et al. already found the first-half-hour predictor negative out of sample in equity futures. **Verdict:** the unconditional last-half-hour rule is dead in ES; the gamma-conditional one has one grade-C confirmation after publication.
- **R2. The overnight drift disappeared (E4).** 02:00-03:00 ET averaged about zero over 2021-2025, measured by the authors, and the ETFs built on it closed.
- **R3. Unconditional ORB fails after realistic costs on index products (E6).** The QQQ replication breaks even at about 2.2 cents a share of slippage; MNQ 2021-2025 out-of-sample t 0.88.
- **R4. Opening gaps and reversals weaken after costs and over time (E7).** Futures reversals lost most significance after a spread proxy (2005); cash-index gap trades fell from 99% success (1949-1958) to 61-67% (since 1989), with thresholds chosen per decade.
- **R5. Fix leakage as an edge is gone (E11).** After the March 2015 auction reform the in-auction move is driven by the published imbalance; gold's post sample is six weeks, so this is a weak refutation, but nothing supports a pre-auction edge today.
- **R6. The pre-FOMC drift disappeared after 2015 (E20).**
- **R7. The turn-of-month effect has decayed in US indices (E24).** The classic window is no longer significant on recent data (grade C rerun), and the T+1 settlement change in May 2024 moved the mechanism's dates.
- **R8. Leveraged-ETF late-day amplification is small or shrinking (E22).** Economically insignificant after investor capital flows (2006-2014); the LETF component declines over time while the option-gamma component persists.
- **R9. Gold's overnight-up, day-down asymmetry has weakened (E13).** Its own authors say so; our slot test finds no directional slot.
- **R10. Day-of-week and weekend effects (E18, E26).** Gold's Monday effect is from 1982-2002 data and appears only in bear markets; equity calendar anomalies weakened after publication.
- **R11. Same-slot-yesterday seasonality does not reach index futures.** Heston, Korajczyk and Sadka's cross-sectional result (a stock's return in a half hour predicts the same half hour on later days) does not aggregate: in equity index futures the coefficient on yesterday's last half hour is **negative and significant** (Baltussen et al., Table 4). A "same slot as yesterday" rule for ES or NQ is refuted before testing.
- **R12. Gold's link to real yields has loosened since 2022 (E29).** Grade C only (a fund manager's chart and a bank's quoted R-squared); even before 2022 the daily R-squared was 1.2%.
