# What the literature and the practitioner record actually establish

Leg 4 of 4 of `tasks/mech-calendar-opex-2026-09-07.md`. Brief:
`docs/mech-calendar/2026-09-07/briefs/literature-brief.md`. Written alone, on Opus, no nested
dispatch.

**Commit under review:** `1df2f6e052a3f48abdef7dc00f60de9f50c017e5`. Resolve every repo citation
against that revision with `git show <sha>:<path>`, not against the working copy.

**HEAD moved during this leg, and it does not affect a single citation.** Another session advanced
the tree to `3798ae18d3b7aed359760d448e725297e92fcd67` while this report was being written. The three
intervening commits (`06fc83f3`, `8a277724`, `3798ae18`) touch only `docs/` and `tasks/`.
`git diff --name-only 1df2f6e0 HEAD -- src/booksmart/options
src/booksmart/core/booksmart_data_models.py src/booksmart/ai/prompt_builder.py` returns empty, so
every code citation below resolves identically against either revision. Checked, not assumed.

**Written:** 2026-09-07, Labor Day, US markets closed.

**What this report is, and what it is not.** The three legs before this one established what the
code does, what the exchange calendar says, and what 165 sessions of our own tape support. None of
them decided what is true about the world. This leg does that, and it does it by weighing outside
evidence rather than by collecting it. Where the evidence is thin I say so, because a rule built on
folklore costs more than no rule at all.

**Source class, marked on every claim.** The brief requires it and it does real work here, because
a large part of what is written about expiration effects comes from firms that sell flow analytics
and therefore have a commercial interest in those effects being large. The five classes:

| class | what it means | how much weight |
|---|---|---|
| **peer-reviewed** | published in a refereed journal | highest, subject to the age check below |
| **working paper** | circulated, not yet refereed | good, but the result may not survive review |
| **regulator or exchange** | a rulebook, a settlement procedure, an SEC or BIS study | high for facts about market structure, lower for claims about effects |
| **practitioner with a position** | sell-side desk research, a flow-analytics vendor, an exchange marketing its own product against a rival | evidence of what participants believe, not evidence that it is true |
| **blog or forum** | anything else | not evidence |

**Age, checked on every empirical result.** Several of the well-known expiration results were
established on a market that had floor trading, fractional ticks, no electronic market making and
no options shorter than a month. I state the sample period of every study I lean on, and I say
whether the structure it described still exists.

**Two conventions used throughout.**

- *Established* means I would let a deterministic rule turn on it.
- *Widely repeated, thinly evidenced* means the claim is common, sounds mechanical, and has no
  independent evidence I could find. Saying so is a result, not a failure.

---

## 1. Gamma expiring by tenor, and why days to expiry changes hedging pressure

### 1.1 The mechanism, stated so that it can be argued with

The claim to be defended is narrow: **for a near-the-money option, the amount of underlying a
delta-hedging dealer must trade per unit of price move grows without bound as expiry approaches,
and it does so at a rate that is a function of time alone.** Everything the rest of this report says
about days to expiry rests on this, so it is worth stating exactly.

Take the standard Black-Scholes-Merton frame. For an option on a forward or futures price `F` with
volatility `sigma` and time to expiry `T`, gamma at the money is

```
gamma_ATM  ~  1 / (F * sigma * sqrt(T))
```

up to a discount factor and a constant close to `0.4`. **Source class: peer-reviewed, and it is the
oldest and safest thing in this report.** Black and Scholes (1973, *Journal of Political Economy*)
and Merton (1973, *Bell Journal*) give the pricing function; gamma is its second derivative in the
underlying, and the `sqrt(T)` is not an approximation but the exact scaling of the at-the-money
case. The market-structure question does not arise: this is arithmetic about a function, not a
finding about a market.

Three consequences follow directly, and they are the whole of why a calendar rule can be
mechanical.

**(a) The same notional of open interest is a different hedging force at 30 days and at 1 day.**
Holding strike, spot and implied volatility fixed, the ratio of at-the-money gamma at one day to
at-the-money gamma at thirty days is `sqrt(30/1)`, about **5.5 to 1**. A dealer short 1,000
at-the-money contracts expiring tomorrow has roughly five and a half times the per-point hedging
obligation of a dealer short 1,000 identical contracts expiring in a month. So "how much open
interest expires this week" is the wrong question and "how much gamma expires this week" is the
right one, which is exactly what the operator asked for. **Label: mechanism.**

**(b) The concentration is in strike as well as in time.** The same `sqrt(T)` that makes gamma
large near expiry also makes it narrow. Gamma as a function of strike is a bell whose width scales
with `sigma * sqrt(T)`, so a one-day option's gamma is concentrated within a fraction of a percent
of spot while a thirty-day option's is spread over several percent. The practical form of this: a
near-dated book has almost no hedging obligation until spot reaches the strike cluster, and then a
great deal. This is why "distance to the wall" and "days to expiry" are not two independent facts,
and it is why a rule that reports one without the other is close to useless. **Label: mechanism.**

**(c) At expiry itself, gamma does not peak, it vanishes.** The limit as `T` goes to zero is a
delta that is a step function at the strike and a gamma that is a Dirac spike at the strike and
zero everywhere else. The trading consequence is discontinuous and it is the single most
misunderstood point in the practitioner literature: **once the contract settles, its hedging
obligation is not reduced, it is gone.** A dealer who was short the expiring strike and hedged
holds a futures position that is now naked, and unwinds it. This is why the interesting fact is not
"gamma is high on expiry day" but "gamma disappears at a known instant on expiry day", and it is
why item 4's AM-versus-PM settlement question is not a detail. **Label: mechanism.**

### 1.2 Charm, which is the one a calendar can anticipate

Charm is `d(delta)/d(time)`, the rate at which an option's delta drifts purely because time passes,
with the underlying held still. It is the only greek in this family whose driver is the calendar
itself, and that is why the brief singles it out.

The shape that matters: for an option that is **in the money**, charm pushes delta toward 1 (calls)
or -1 (puts) as expiry approaches; for one that is **out of the money**, charm pushes delta toward
zero. A dealer who is short in-the-money calls and hedged must therefore **buy** more underlying as
the day passes even if price does not move, and one short out-of-the-money calls must **sell** the
hedge back. Charm is largest for options moderately away from the money and it grows as `T` falls,
diverging in the same way gamma does.

**This is the mechanically most attractive fact in this report, and also the one with the weakest
independent evidence.** The greek itself is textbook (peer-reviewed, 1973, unarguable). The claim
that charm-driven rebalancing produces an observable, direction-predictable flow in index futures
on the days before an expiration is, in the sources I could find, made almost entirely by
**practitioners with a position**: sell-side derivatives strategists and flow-analytics vendors,
who publish "charm flows into opex" notes without a testable statistic attached. I found no
peer-reviewed paper that isolates charm from gamma as a driver of index-futures returns.

The one peer-reviewed result that comes closest is **Golez and Jackwerth (2012)**, discussed at
length in sections 2 and 3, which attributes S&P 500 futures pinning explicitly to "market makers'
rebalancing of delta hedges due to the **time-decay** of those hedges" as well as to investors
reselling in-the-money options. Time decay of a delta hedge is charm. So the mechanism has one
refereed empirical anchor, on 1990s and 2000s data, in a specific setting (serial futures-option
expirations), and not a general one. **Label: mechanism, with one peer-reviewed empirical anchor.**

### 1.3 Vanna, and why it is second-order for a calendar rule

Vanna is `d(delta)/d(volatility)`, equivalently `d(vega)/d(spot)`. It matters because dealer delta
hedges move when implied volatility moves even if spot does not, and because implied volatility and
spot are strongly negatively correlated in equity indices. The standard practitioner story is that
a dealer short puts is short vanna, so a fall in spot raises implied volatility, which makes the
short put's delta more negative, which forces more selling: a second amplification channel on top
of gamma.

**For our purpose vanna is the wrong instrument, for a reason of timing rather than of size.** A
calendar module predicts things from the clock. Gamma and charm are functions of time to expiry,
which the calendar knows in advance. Vanna's driver is a *change in implied volatility*, which the
calendar does not know and cannot anticipate. Vanna therefore belongs in a state variable computed
from the live chain, which is what `net_vanna` already is in this repo
(`options/dealer_flow.py:95-99`, `:323-341`), and not in a calendar rule. **Label: mechanism.**

### 1.4 What is established about hedging flows moving the underlying at all

The mechanism above says a dealer *must* trade. It does not by itself say the trade *moves price*.
Three peer-reviewed results establish that it does, and they are the load-bearing citations for
everything downstream.

| finding | source | class | sample | what it establishes |
|---|---|---|---|---|
| Delta-hedge rebalancing by option market makers accounts for on the order of **13%** of the daily absolute return of optioned stocks, and the effect is not confined to expiration week | Ni, Pearson, Poteshman and White, "Does Option Trading Have a Pervasive Impact on Underlying Stock Prices?", *Review of Financial Studies* 34(4), 2021, 1952-1986 | **peer-reviewed** | US equity options, roughly 1990s-2000s CBOE market-maker position data | Hedging flow is a first-order, non-informational driver of underlying volatility, not a curiosity |
| Stock prices cluster at option strikes on expiration dates, and the clustering is caused by hedge rebalancing | Ni, Pearson and Poteshman, "Stock price clustering on option expiration dates", *Journal of Financial Economics* 78, 2005 | **peer-reviewed** | US equity options 1996-2002 | Pinning is real in single stocks and has an identified cause |
| The last 30 minutes of the day are positively predicted by the rest of the day, across 60+ futures markets, and the predictability is explained by **net gamma exposure** of option and leveraged-ETF hedgers | Baltussen, Da, Lammers and Martens, "Hedging demand and market intraday momentum", *Journal of Financial Economics* 142(1), 2021 | **peer-reviewed** | 60+ global futures, **1974-2020** | Net dealer gamma has measurable, signed intraday consequences in *futures*, which is our instrument, and the effect is not US-equity-specific |

The Baltussen result is the most useful of the three for this project, because it is measured on
futures rather than on cash equities, it covers 46 years, and its mechanism is the sign of net
gamma, which our engine already computes (`engine.py:798-946`, `hedging["regime"]` is the sign of
net GEX). It is also the one that most directly warns against a naive rule: the effect it documents
is *conditional on the sign of gamma*, so a calendar rule that fires on a date without reading the
gamma sign is discarding the variable that carries the prediction.

### 1.5 What this section does not establish

- **Nothing about the size of a charm flow in index futures.** Direction, yes, from the greek.
  Magnitude, no, in any source I could find that is not selling a subscription.
- **Nothing that lets "gamma expiring today" be converted into a number of futures contracts.**
  The conversion needs dealer positioning sign per strike, which nobody outside the clearing houses
  observes. Every vendor GEX number, including the one this repo computes, assumes dealers are long
  calls and short puts, or some fixed variant of that. **That assumption is the single largest
  source of error in every gamma-exposure number in this industry, ours included**, and it is
  almost never stated. It is stated here.

---

## 2. The index chain or the futures chain: which pool actually drives ES and NQ

This is the item the brief most wants answered, so it gets the most space and it ends with a
position rather than a survey.

### 2.1 The question, stated exactly

BookSmart's ES and NQ options data is the CBOE **SPX** and **NDX** index chain, delayed, translated
into futures points (`products/es.py:87` is `delayed_quotes/options/_SPX.json`, `products/nq.py:85`
the `_NDX` equivalent). It is not the CME chain of options on the ES and NQ futures themselves.
Every "gamma expiring today" figure this project will compute for ES and NQ therefore describes the
index pool.

There are actually **three** questions hiding in one, and they have different answers. Separating
them is most of the work.

1. **Which pool is bigger**, so which one carries more dealer hedging obligation?
2. **Which calendar dates our data**, so which expiration rule the module should implement?
3. **Does the substitution change the sign of any claim**, or only its magnitude?

### 2.2 Relative size, which is the obvious first cut and is decisive

| figure | value | period | source | class |
|---|---|---|---|---|
| Combined notional ADV of SPX index options, SPY ETF options and E-mini S&P 500 (ES) options on futures | **$3.3 trillion per day**, up from $0.5 trillion five years earlier | 2025 vs 2020 | Cboe, "A Tale of Two Markets: SPX Options' Expanding Lead vs. Eminis" | **exchange with a position** |
| SPX share of that notional | **74%**, up from 58% | 2025 vs 2020 | same | same |
| SPY share | **15%** | 2025 | same | same |
| **ES options share** | **11%** | 2025 | same | same |
| SPX share of S&P-500-linked **0DTE** ADV | **77%**, against "just under 8%" for ES options | 2025 | same | same |
| SPX options total contracts and ADV | 970.6 million contracts, **ADV 3.9 million** | 2025 | Cboe full-year volume report | **exchange with a position** |
| SPX 0DTE ADV | **2.3 million contracts, 59% of SPX volume** | 2025 | same | same |
| E-mini S&P 500 options ADV | **1.3 million contracts**, up 87% from 673,000 in 2020 | 2025 | CME Group product articles | **exchange with a position** |

**The two exchanges disagree about nothing here, which is why the number is usable.** Cboe is
marketing SPX against CME's ES options, so its 74-to-11 framing is exactly the kind of figure to
distrust. It survives an independent cross-check built from the other side's own contract counts.
An SPX contract is `$100` per index point; a CME E-mini option delivers an ES future at `$50` per
index point, so one SPX contract is two ES-option contracts of notional. Cboe's 3.9 million SPX
contracts are therefore 7.8 million ES-equivalents against CME's own 1.3 million, a ratio of
**6.0 to 1**. Cboe's 74-to-11 share ratio is **6.7 to 1**. Two routes from two competing sources
land within 12% of each other. **Label: measured, from two independent exchange sources that have
opposite incentives.**

So on size the answer is not close. **The index chain is roughly six to seven times the futures
chain by traded notional, and the gap has widened sharply over five years.** On the 0DTE segment,
which is where near-dated gamma now lives, it is closer to ten to one.

Two honest qualifications on that number, both of which cut against reading it too hard.

- **These are volume figures, and gamma exposure is an open-interest quantity.** A market whose
  volume is 59% same-day expiries turns over positions that never reach an open-interest snapshot,
  so volume overstates SPX's standing gamma pool relative to a longer-dated pool. It does not
  overstate its *intraday* hedging flow, which is what actually moves the futures. I could not find
  a public open-interest comparison of the two complexes; that is a genuine gap in this section.
- **The pool is incomplete on both readings.** SPY options are 15% of the notional and are also
  delta-hedged into ES futures. Using SPX alone captures about three quarters of the flow that
  reaches ES; using the CME chain alone would capture about a ninth.

### 2.3 The mechanism, and how well it is sourced

The size figure only matters if SPX hedging actually lands in ES futures. Two independent kinds of
support, and they are very different in weight.

**Practitioner, with a position, and unanimous.** Every flow-analytics vendor found (SpotGamma,
MenthorQ, GEXBoard, Traderade, and others) states that dealers hedge SPX delta primarily in ES
futures, because ES is the cheapest, deepest and nearly 24-hour delta instrument for the index.
This is unanimous and it is also exactly what these firms sell, so on its own it is evidence of
what participants believe rather than evidence that it is true. **Class: practitioner with a
position.**

**Peer-reviewed, and it is the anchor.** Golez and Jackwerth, "Pinning in the S&P 500 futures",
*Journal of Financial Economics* 106(3), 2012, 566-585, find that S&P 500 **futures** are pushed
away from the cost-of-carry adjusted at-the-money strike right before the expiration of options on
the S&P 500 **index**. That result is only possible if index-option hedging reaches the futures
market. The channel is therefore established in a refereed journal, not merely asserted by vendors.
They put the associated shift in notional futures value at **at least $115 million per expiration
day**. **Class: peer-reviewed.**

### 2.4 The argument against the index chain, which is stronger than it first looks

The same paper is the best argument on the other side, and it is the reason this section does not
end with "SPX is bigger, use SPX".

Golez and Jackwerth's abstract, verbatim: *"S&P 500 futures are pulled toward the at-the-money
strike price on days when serial options on the S&P 500 futures expire (pinning) and are pushed
away from the cost-of-carry adjusted at-the-money strike price right before the expiration of
options on the S&P 500 index (anti-cross-pinning)."*

Read that twice. **The two chains have opposite signs on the futures.** Expiring gamma in the CME
futures-option chain pulls the future toward the strike. Expiring gamma in the index chain pushes
it away. They attribute both to the same cause, market makers rebalancing delta hedges as those
hedges decay in time and as retail resells and early-exercises in-the-money options, and the
difference in sign comes from the difference in what is being hedged into what.

The consequence for us is specific and it is not a matter of degree:

> A rule of the form "large gamma expires at strike K today, so expect the future to gravitate to
> K" is, on the best peer-reviewed evidence available, **correct when K is a CME futures-option
> strike and backwards when K is an SPX index strike**. Our K is an SPX index strike.

Three qualifications, and they matter because they decide how hard this binds.

- **Age, and this is the serious one.** The paper is 2012. Its sample predates SPX weekly and daily
  expirations at anything like current scale, predates 0DTE entirely, and predates the growth that
  took the combined complex from $0.5 trillion to $3.3 trillion of daily notional. The
  anti-cross-pinning mechanism it identifies leans on **retail reselling and early exercise of
  in-the-money American options into a monthly expiration**, which is a much smaller share of the
  modern flow. So the finding is well identified on a market that has changed a great deal.
  I found no out-of-sample replication on post-2015 data. **It is the best evidence available and it
  is old.**
- **It is a claim about a narrow window**, "right before the expiration", not about the whole
  expiration week.
- **It concerns the cost-of-carry adjusted strike.** Basis translation is not optional here; a rule
  that compares raw SPX strikes to raw ES prices is measuring the wrong distance regardless of sign.

### 2.5 Which calendar dates our data, which is the easy half and settles leg 2's open question

Leg 2 left this open at `exchange-calendars.md` section 3.4 and named leg 4 as the decider. It is
not close.

**The calendar that governs our numbers is the CBOE one, because it is the calendar of the
contracts in our own chain.** The relevant asymmetry, sourced by leg 2 from cboe.com and
cmegroup.com respectively:

| | CME ES and NQ options | CBOE SPX and NDX options |
|---|---|---|
| standard monthly, third Friday | **AM-settled in the 4 quarterly months only**; PM-settled (serial) in the other 8 | **AM-settled in all 12 months**, last trade the Thursday before |
| weeklies and dailies | PM-settled, close-based fixing | PM-settled (SPXW-style series), trade to the close |

Using the CME rule on CBOE data would mark eight months a year as PM-settled when our own contracts
settle at the open. That is not a modelling choice, it is a straightforward defect, and it would be
wrong on exactly the days a calendar rule most wants to fire.

**This also promotes leg 2's `cboe_feed.py:372-374` finding from an observation to a live problem.**
`_is_weekly` separates monthly from weekly by date alone, so on the third Friday the AM-settled
standard monthly and the PM-settled third-Friday weekly collapse into one pool. Under the CBOE rule
those two have opposite intraday gamma profiles: the standard monthly's gamma is gone at the
opening print, the weekly's runs to the close. Pooling them makes "gamma expiring today" wrong in a
way that changes sign through the day, twelve times a year rather than four. The root prefix that
separates them is already in the symbol we receive and is dropped by the regexes at
`cboe_feed.py:56-57`. **Label: mechanism, resting on leg 2's sourced settlement facts and leg 1's
code reading. I have not measured how large the error is; that needs the parser change first.**

### 2.6 The Nasdaq side is not the S&P side, and I could not measure it

Everything above is about ES. **The evidence does not carry to NQ, and I want to be blunt that this
is an evidence gap and not a conclusion.**

- I could not find a public NDX-versus-NQ-options-versus-QQQ notional comparison. Cboe publishes the
  SPX/SPY/ES split and does not publish the Nasdaq analogue. CME's own volume and daily bulletin
  pages timed out or refused connection on every attempt from this host, the same tooling failure
  leg 2 recorded. **Not found, not measured, and I am not substituting the S&P ratio for it.**
- The structural reason to expect a different answer: the Nasdaq-100 ETF pool is proportionally
  much larger. QQQ options run on the order of 1.5 million contracts a day against a per-contract
  notional roughly one fortieth of NDX's, so QQQ is a serious fraction of the Nasdaq gamma pool in a
  way that has no clean S&P counterpart of similar relative weight. Whatever share NDX holds of
  NQ-relevant hedging flow, there is no reason to assume it is the 74% that SPX holds. **Label:
  observed, from the QQQ contract count and the two multipliers, with the NDX side missing.**
- One measured asymmetry already in the repo compounds this: NQ's CBOE feed is `rth_only=True`
  (`products/nq.py:86`), so NQ's options dimension is dark overnight and all weekend, while ES's is
  not. An ES calendar fact and an NQ calendar fact are not available at the same times of day.

### 2.7 The position

**For ES, the index chain is the right pool, and it is better rather than merely different, with
one named exception where it is worse.**

1. **On magnitude and regime, better.** SPX is six to seven times the ES-option pool by notional and
   about ten times on the 0DTE segment. A net-gamma sign, a wall location and a "how much gamma
   expires this week" figure computed on SPX describe most of the hedging obligation that reaches ES
   futures. The same figures computed on the CME chain would describe about a ninth of it. Given a
   choice of one pool, this is the one to have.
2. **On the calendar, right rather than better.** Our contracts are CBOE contracts and must be dated
   by the CBOE rule. This is not a judgement call.
3. **On a strike-level pin claim on an index-option expiration, worse, and possibly sign-inverted.**
   Golez and Jackwerth is the only peer-reviewed evidence directly on this question and it says the
   futures are pushed away from the index chain's at-the-money strike, not pulled toward it. **So a
   pin rule must not be written on SPX expiring gamma on this evidence.** The claim needs either a
   post-2015 replication, which I could not find, or our own measurement, which leg 3 says we cannot
   yet make.
4. **On completeness, incomplete either way and knowably so.** SPX misses SPY (15%) and the CME
   chain (11%). Nothing available to us fixes that, and a rule should not be phrased as if the SPX
   number were the whole dealer book.

**For NQ, I do not have the evidence to take the same position, and I decline to assume it.** The
NDX chain is what we have, so it is what a rule must use, but the claim "this is the dominant pool"
is unverified for Nasdaq and the QQQ arithmetic gives a reason to doubt it. An NQ rule should be
written more weakly than the corresponding ES rule until somebody measures the NDX, NQ-option and
QQQ notional split.

### 2.8 "It depends on" and whether we can observe it

The brief allows "it depends" only with the dependency named and its observability stated. The
dependency is: **what share of ES delta-hedging flow originates in each chain**, and the answer to
whether we can observe it is *no directly, partly indirectly*.

- **Directly: no, and this is structural.** Dealer inventory by strike is visible only to clearing
  members and the clearing house. Every gamma-exposure number in this industry, ours included,
  substitutes an assumption about the sign of dealer positioning for a measurement of it.
- **Indirectly: yes, with more history, and the discriminator is a settlement one.** CME's quarterly
  ES options are AM-settled and gone at the opening print; CBOE's third-Friday SPXW is PM-settled
  and lives to the close. So **any pinning or gamma behaviour observable in the ES afternoon on a
  quarterly expiration Friday cannot be CME quarterly gamma**, because that contract has been dark
  for over five hours. That is a clean, observable, sign-free test of whose gamma is doing the work,
  and it costs nothing but sessions. Leg 3 measured that we currently hold **one** quarterly
  expiration date for ES and NQ, so the test is not runnable today. Backfilling 2025 would give
  four.

---

## 3. Monthly and quarterly expiration effects on index futures

The brief asks what is genuinely established as against widely repeated, and asks me to be blunt
about publication bias and about the age of the studies. I will start with the age problem, because
it decides how to read everything else in this section.

### 3.1 The age problem, stated first because it governs the rest

The four results people cite about expiration effects were established on four different markets,
and none of those markets is the one we trade today.

| Result | Established on | Sample | What that market lacked |
| --- | --- | --- | --- |
| Klemkosky, expiration-week weakness | Individual optionable stocks | 14 expirations, 1975 to 1976 | No index options existed at all. No index futures. Fixed fractional pricing. |
| Stoll and Whaley, expiration-day volume and reversal | S&P 500 cash index and CME futures | Mid-1980s | Open outcry, close settlement until June 1987, no electronic market making. |
| Ni, Pearson and Poteshman, strike clustering | Individual optionable stocks | 1996 to 2002 | Decimalisation lands inside the sample (2001). No weekly options. |
| Golez and Jackwerth, pinning in S&P 500 futures | S&P 500 futures | 1990 to 2008 | No weeklies until 2005, negligible until later. No 0DTE. |

The honest reading is that the **mechanisms** in these papers survive, because they are arithmetic
about hedging, and the **magnitudes** do not transfer. A rule that says "the record shows a 16.5
basis point effect, therefore expect 16.5 basis points" is misusing a 2005 paper written on a market
with no weekly options. A rule that says "hedging demand concentrates into a settlement print, and
here is today's settlement print" is using the same paper correctly.

There is one result in the group that is more than a magnitude, and it is the most useful single fact
in this section. I give it its own subsection.

### 3.2 The Stoll and Whaley settlement result, and why it is the most useful thing here

**Class: peer-reviewed.** Stoll, H. and Whaley, R., "Expiration-Day Effects: What Has Changed?",
*Financial Analysts Journal* 47(1), 1991, 58 to 72; with the earlier pair of papers from 1986 and
1987. Publisher record confirmed at the CFA Institute and Semantic Scholar this session; the article
body was not opened.

What they measured: a large rise in trading volume in index constituent stocks in the final period of
trading on quarterly expiration days for the CME S&P 500 futures contract, with a small index
reversal shortly after. The figure carried in the secondary literature is that the last half hour of
the two-day expiration window held about **20.8 percent** of that window's volume before the
settlement change and about **8.5 percent** after it. I could not open a primary source for those two
numbers this session and mark them accordingly.

What makes it load-bearing is not the size. It is what happened in June 1987, when the CME moved
S&P 500 futures settlement from the Friday close to the Friday opening print. **The expiration-day
effect did not disappear. It moved to the open.** The effect was attached to the settlement
procedure, not to the calendar date.

That is the single most transferable finding in the expiration literature, and it is the one that
most directly serves this task:

- It is a **mechanism** claim, not a magnitude claim, so it does not decay with market structure the
  way a return premium does.
- It is confirmed by an experiment that the market actually ran, rather than by a regression.
- Stoll and Whaley then replicated the same finding on a different exchange in a different decade,
  on the All Ordinaries Share Price Index futures (*Australian Journal of Management* 22(2), 1997),
  which is an out-of-sample test of the settlement mechanism rather than of a return pattern.
- Chung and Hseu (2008) rank the three settlement procedures in the same direction: average-price
  settlement produces the smallest distortion, opening settlement next, closing settlement the worst.

**And this is the finding that makes item 4 worth answering at all.** If the effect follows the
settlement procedure, then knowing *which* settlement procedure applies to the contracts expiring
today is worth more than knowing that today is the third Friday. Section 4 takes that up.

### 3.3 Pinning, which is the best-evidenced effect and the least usable one

**Class: peer-reviewed, replicated, with a mechanism.** Ni, S., Pearson, N. and Poteshman, A.,
"Stock price clustering on option expiration dates", *Journal of Financial Economics* 78(1), October
2005, 49 to 87. On expiration dates the closing prices of optionable stocks cluster at strike prices.
The reported magnitude is that returns of optionable stocks are altered by an average of at least
**16.5 basis points** on each expiration date, an aggregate market capitalisation shift of the order
of **9 billion dollars**. The paper attributes the clustering to two causes, and it is worth naming
both because only one of them generalises: hedge rebalancing by option market makers, and stock price
manipulation by firm proprietary traders. The follow-up work by Pearson, Poteshman and White extends
the hedging half to a general claim that option market maker rebalancing reduces underlying
volatility.

This is the strongest result in the whole section on the evidence, and it is close to unusable for us,
for three separate reasons:

1. **It is about single stocks, and we trade futures.** Pinning a 40 dollar stock to a 40 dollar
   strike is a different problem from pinning a 6,000 point index. Section 2 covered the one paper
   that carries it to S&P 500 futures, and that paper says the pin is toward the **futures-option**
   strike and **away** from the index-option strike. Our chain is the index chain. So the best
   evidenced pin result and the only futures-level pin result point at a pool we do not have.
2. **Our own tape does not confirm a pin, and cannot yet refute one.** Leg 3 measured `pin_own` at
   0.486 for ES, 0.525 for GC and 0.641 for NQ against a baseline near 0.25, with 8 of 10 expiry
   dates below their own weekday mean and a sign test at p = 0.055. That looks supportive and it is
   not, for two reasons. The sample is 4 GC and 3 equity-index independent dates. And the statistic
   is not the same statistic: `pin_own` measures how close the close sits to **the day's own range
   midpoint**, which is a measure of a quiet, mean-reverting day. Pinning in the literature means
   closeness to **a strike**. A day can finish exactly on its own midpoint and nowhere near a strike.
   These two must not be conflated, and I flag it because the numbers invite it.
3. **The manipulation half of the mechanism does not exist in index futures.** A proprietary desk can
   move one mid-cap stock into a strike in the last twenty minutes. It cannot move the S&P 500. So
   an unknown share of the best-evidenced effect is a mechanism that cannot operate on our
   instruments at all.

### 3.4 Opex-week returns and the week after, which is the weakest claim here

**Class: peer-reviewed, but of the class that decays.** Stivers, C. and Sun, L., *Journal of Banking
and Finance*, 2013. Over 1996 to 2008 on 28 large-capitalisation stocks, average returns of about
**0.45 percent** in option expiration week against about **0.12 percent** in other weeks, and about
**minus 0.03 percent** in the week after. At index level the pattern is reported as present from 1983
to 2008 and absent before 1983. The earlier ancestor is Klemkosky (1978) on 14 expirations in 1975 to
1976, finding negative returns in the expiration week and positive after, which is the **opposite**
sign to Stivers and Sun.

Two independent reasons to hold this weakly, and they compound.

**First, it is a return-direction claim, which is the exact class that does not survive publication.**
McLean, R. and Pontiff, J., "Does Academic Research Destroy Stock Return Predictability?", *Journal
of Finance* 71(1), 2016. Across 97 published predictors, out-of-sample returns are about **26 percent**
lower and post-publication returns about **58 percent** lower than in-sample. Applied to a 33 basis
point weekly edge published in 2013, a 58 percent haircut leaves about 14 basis points before costs,
on an instrument where a single ES tick is 12.50 dollars. This is not a tradeable residue and it is
certainly not a fact a mechanical brief should assert to a trader.

**Second, calendar effects specifically are the textbook case of data snooping.** Sullivan, R.,
Timmermann, A. and White, H., "Dangers of data-mining: the case of calendar effects in stock
returns", *Journal of Econometrics* 105(1), 2001, 249 to 286. Their point is that once you account
for the full universe of calendar rules that were searched in order to find the reported ones, the
significance of the survivors largely goes away. Expiration-week returns are a calendar rule of
exactly that shape.

**And the two signs disagree.** Klemkosky says expiration week is weak and the following week
strong; Stivers and Sun say the reverse. Both are peer-reviewed. When two peer-reviewed papers on the
same question have opposite signs on different samples, the correct summary is that the direction is
not established, not that the more recent one wins.

**Verdict: widely repeated, thinly evidenced, and the two published signs disagree. No rule.**

### 3.5 What our own tape says about the folklore around expiry day

Leg 3 tested the two claims that get repeated most, on the sample we have, and both failed.

- **"Expiry day is a high-volume, high-range day."** Refuted on GC: volume ratio 0.86, range ratio
  0.74, closing band 0.77, all below the ordinary day. Expiration day in our tape is a **quieter**
  day, not a busier one.
- **"Friday range runs 60 to 80 percent of Wednesday."** Refuted on GC at 0.92 full session and 1.03
  RTH. Section 6 takes this up against the outside record.

Neither refutation is conclusive on 89 GC and about 38 equity-index sessions. But note the direction:
both refutations run against the folklore rather than with it, and a small sample that contradicts a
claimed large effect is more informative than a small sample that agrees with a claimed small one.

### 3.6 What section 3 licenses

A mechanical rule may state, deterministically:

- That today is an expiration date, and which families expire on it.
- Which settlement procedure each expiring family uses, and therefore when its gamma goes dark.
- The count and notional of open interest expiring, per expiration, from our own chain.

A mechanical rule may **not** state:

- That expiration week is strong or weak. The two published signs disagree.
- That the week after expiration is weak. Same paper, same decay problem, and no out-of-sample
  confirmation.
- That price will pin to a strike. The only futures-level pin paper points at a chain we do not have,
  and it points the opposite way for the chain we do have.
- That expiry day is a high-volume or high-range day. Our own tape says it is the reverse.

---

## 4. The settlement distinction, and it is recoverable more cheaply than the brief assumes

The brief asks how much of the third-Friday effect is attributable to AM-settled and to PM-settled
contracts, and says this decides whether it is worth recovering the distinction from data we already
receive. I answer the second question first, because I checked the code and the answer changes the
shape of the first.

### 4.1 The mechanism, which is not symmetric and not subtle

An AM-settled option and a PM-settled option that both carry the third Friday as their expiration
date do not merely resolve at different hours. Their gamma runs in opposite directions through that
day.

- **AM-settled.** Settlement is against the Special Opening Quotation, built from the opening prints
  of the constituents. Trading in the option ceases before that: the CME quarterly ES and NQ options
  stop at 8:30 a.m. Central, and the CBOE standard SPX and NDX monthlies stop at **the Thursday
  close**. So a dealer's hedge against AM-settled gamma must be unwound at or into the opening print,
  and after that print the position does not exist. **By the time the cash session is an hour old,
  AM-settled gamma is not small. It is zero.** The hedging demand is a single concentrated event at
  the open followed by nothing.
- **PM-settled.** Gamma rises through the day as time to expiry falls, exactly as section 1.1
  describes, and resolves into the closing print. The hedging demand is smallest in the morning and
  largest in the last hour.

Two contracts with the same expiration date therefore produce a morning event that then vanishes, and
an afternoon event that builds. A number that adds them together and calls the sum "gamma expiring
today" is adding a quantity that is already gone to a quantity that has not happened yet.

### 4.2 What the record says about attribution, and it says less than you would hope

**The strongest evidence is the Stoll and Whaley natural experiment, already given in section 3.2.**
When the CME moved S&P 500 futures settlement from the close to the open in June 1987, the
expiration-day effect moved with it. That is a direct attribution result: the effect belongs to the
settlement procedure. Class: peer-reviewed.

**The strongest evidence on the size of the modern PM effect points the other way, and it is a
regulator's.** The SEC Division of Economic and Risk Analysis memorandum on the PM cash-settled index
option pilots, 2 February 2021, examined the pilot programmes that allowed PM-settled index options.
The largest PM settlement in its sample, about **100.4 billion dollars** of notional on 2017-12-29,
was associated with a move in the futures of roughly **0.02 percent**. Class: regulator, which for
this purpose is the best class available, because DERA has the position-level data that the rest of
the literature has to infer. Primary PDF could not be parsed this session; the figures come from
search-result extracts of that memorandum and are marked accordingly.

**Chung and Hseu (2008)** rank the three settlement procedures consistently with Stoll and Whaley:
average-price settlement distorts least, opening settlement next, closing settlement worst. Class:
peer-reviewed, non-US market.

Put together, the record supports this and only this:

- The distinction is real and it is the settlement procedure that carries the effect, not the date.
  **Established.**
- In modern, deep US index markets the price distortion attributable to a PM index-option settlement
  is **small**, of the order of a couple of basis points even at very large notional. **Established,
  regulator class, one sample.**
- No source I found apportions the third-Friday effect between AM and PM classes as a percentage
  split. **Not established, and I do not think the number exists in public.**

So the honest attribution answer is: **the AM class owns the opening print and the PM class owns the
closing print, and neither owns a large price move.** The value of the distinction is not that it
predicts a move. It is that it tells you **when a given block of gamma stops existing**, which is a
deterministic fact of exactly the kind this task wants to state.

### 4.3 What our contracts actually are, from leg 2

Leg 2 settled the rules and I am not re-deriving them. The part that matters here:

| Family | Settlement | Last trade | Live in our chain? |
| --- | --- | --- | --- |
| CME quarterly ES and NQ options | AM, SOQ | Friday 8:30 a.m. CT | No. We do not carry the CME chain. |
| CME serial monthly and weekly ES and NQ options | PM | Expiry day close | No. |
| CBOE standard SPX and NDX monthly, all twelve months | AM | **Thursday close** | Yes, if present in the payload. |
| CBOE SPXW and NDXP weeklies and dailies | PM | Expiry day close | Yes. Leg 1 measured a 0DTE expiration on every weekday for ES and NQ. |

The row that matters is the third one. Leg 2 established, and explicitly deferred to this leg, that
the **CBOE standard monthly is AM-settled in all twelve months** and stops trading on the Thursday.
That is not an edge case for us. It is the largest single open interest block in the SPX chain, and
on the third Friday it is **already dead before our session opens**.

### 4.4 The finding: the distinction is in the data we already receive, and we throw it away

I checked this rather than assuming it, and the result is better than the brief expects.

At CBOE the two classes are **different root symbols in the same chain**: `SPX` against `SPXW`, `NDX`
against `NDXP`. The delayed-quote endpoint we read
(`.../delayed_quotes/options/{ticker}.json`, `cboe_feed.py:4`) returns OSI-style symbols of the form
root, then `YYMMDD`, then `C` or `P`, then an eight-digit strike. The root is the first field and it
is the settlement flag.

Three facts from the code, each read this session:

1. **The raw symbol arrives and is kept in memory.** `cboe_feed.py:320` takes
   `entry.get("option") or entry.get("symbol")`, and `:277` passes it through as
   `symbol=leg["symbol"]` into the strike object. `OptionStrike.symbol` is a declared field
   (`options/types.py:29`). So every strike we hold in memory carries its root.
2. **The parser discards the root deliberately.** `_EXPIRY_RE` is `(\d{6})([CP])` and `_STRIKE_RE` is
   `\d[A-Z](\d+)\d\d\d` (`cboe_feed.py:56-57`, ported verbatim from gflows). Neither captures the
   prefix. `SPX260918C06000000` and `SPXW260918C06000000` parse to an identical
   (expiration, type, strike) triple. Everything downstream that keys on that triple treats an
   AM-settled and a PM-settled contract as the same thing.
3. **The persistence layer has no column for it.** `booksmart_data.options_strike_data`
   (`core/booksmart_data_models.py:459-487`) has `strike`, `expiration`, `option_type`, the quote
   fields, the greeks and the two GEX columns. **There is no `symbol` column.** The root is dropped
   at the write boundary and cannot be recovered from history.

### 4.5 Verdict on item 4: yes, recover it, and the two halves cost very different amounts

**Live: cheap, and I would do it.** The root is already on `OptionStrike.symbol`. Deriving a
settlement flag is a prefix test on a string we already hold, with no feed change, no vendor change
and no schema change. It buys a fact the system currently cannot state and that is deterministic
rather than predictive: *the AM-settled block expiring today stopped trading yesterday and its gamma
is gone*, or *the block expiring today settles into the close and its gamma is live all session*.

**Historical: a schema change, and forward-only.** Adding the root, or a derived settlement flag, to
`options_strike_data` would make future backfills possible. It would not recover the past, and leg 3
already established that our ES and NQ history starts at session date 2026-06-15, so there is little
past to recover. **This is the cheap half to skip if the plan needs to be smaller.**

**One check I could not run and it should be run before either.** I have shown the parser is
root-agnostic and the endpoint returns OSI symbols. I have **not** confirmed that the payload actually
contains both roots, that is, that the AM-settled standard monthly appears alongside the weeklies. Leg
1's measurement that a 0DTE expiration exists on every weekday proves the SPXW-class series are there.
The standard monthly is a one-query check against a live snapshot: group a third-Friday snapshot's
strikes by the symbol prefix and see whether two roots appear. **If only one root is present, most of
section 4 becomes moot and the plan should know that before it is written, not after.** I mark it as
an open input in the closing table rather than assuming it either way.

---

## 5. 0DTE, and why it weakens the third Friday rather than strengthening it

### 5.1 The size of the change, which is not disputed by anybody

**Class: central bank research, and this is the cleanest number in the report.** Bank for
International Settlements, *BIS Quarterly Review*, March 2024. Monthly volume in zero-days-to-expiry
index options went from about **0.08 million contracts in January 2011** to about **34.4 million
contracts in August 2023**, reaching roughly **48 percent of all index option trading**.

Nobody disputes this. The exchange, the regulators and both sides of the academic argument agree on
the growth. What they disagree about is whether it matters, and the disagreement is genuine.

### 5.2 Does it destabilise the market? Contested, and I am not resolving it

| Source | Class | Finding |
| --- | --- | --- |
| Cboe, "Evaluating the Market Impact of SPX 0DTE Options" | **Exchange with a direct commercial position.** Cboe lists SPX 0DTE and earns the volume. | Market-maker net gamma runs **170 million to 670 million dollars** through the day, which is **0.04 to 0.17 percent** of daily S&P futures liquidity. Extremes of **minus 5 billion to plus 7.7 billion dollars** are **1.3 to 1.9 percent** of S&P futures daily notional volume. The year-to-date average spread of 2.7 volatility points equals the ten-year average, and there is no uptick in intraday gap moves. Conclusion: "no discernible market impact". Sample roughly August 2022 to August 2023. |
| Dim, Eraker and Vilkov, SSRN 4692190 | **Working paper.** | 0DTE options do not destabilise the underlying market. |
| Brogaard, Han and Won, SSRN 4426358 | **Working paper.** | One standard deviation more 0DTE trading raises volatility by **9.10 percent relative to its mean**. |

Two working papers reach opposite conclusions on the same instrument in roughly the same period, and
the only non-working-paper voice in the group is the exchange that sells the product. Read the Cboe
study as what it is: competent, transparent about its method, and produced by a firm whose revenue
depends on the answer. Its arithmetic is checkable and I have no reason to think it is wrong. It is
still not peer review.

**Verdict: the destabilisation question is open. A mechanical rule must not take a side on it.** But
note that the two figures which are *not* contested, Cboe's own 0.04 to 0.17 percent of liquidity and
the 1.3 to 1.9 percent at the extremes, both argue that same-day dealer gamma is **small relative to
futures liquidity** even on its worst day. If the party with the incentive to inflate the number
reports it as small, the true number is probably not larger.

### 5.3 The part that actually bears on this task, and it is a structural point rather than a
volatility one

Three consequences, and the third is the one that should change the plan.

**First, 0DTE breaks the open-interest assumption underneath every GEX number, including ours.** Open
interest is a prior-night static snapshot. A 0DTE position that is opened and closed inside the same
session never appears in the open interest for the day it was live. Section 1.5 already noted that
every gamma-exposure figure substitutes an assumption for unobservable dealer positioning; on 0DTE the
input is not merely assumption-laden, it is **structurally absent**. Our schema carries both `gex_oi`
and `gex_vol` (`booksmart_data_models.py:478-479`), and for a 0DTE bucket the volume-based column is
the only one with any claim to be measuring the live book. **A rule that reads `gex_oi` on a 0DTE
bucket is reading a number about yesterday.**

**Second, it makes the older research less transferable in magnitude and no less transferable in
mechanism.** The hedging arithmetic in section 1 is unchanged by 0DTE; short-dated gamma being large
is the same fact the 1990s papers relied on. What changed is the base rate. Klemkosky, Stoll and
Whaley, and Ni, Pearson and Poteshman all worked on markets where expiring gamma arrived in a monthly
pulse. Any magnitude taken from them is a magnitude measured against a background of zero on all the
other days.

**Third, and this is the one that matters: expiring gamma is now a daily condition, so "today is an
expiration day" carries almost no information for ES and NQ.** Leg 1 measured that our ES and NQ
chains carry a 0DTE expiration **on every weekday**. A rule that fires on "options expire today" would
fire five days a week, every week. A brief that says "options expire today" every day is not stating a
deterministic fact that helps a trader; it is adding a constant to every message, and a constant is
noise.

This inverts the naive reading of the older literature. The third Friday is not special because
options expire on it. Options expire every day. **The third Friday is special, if it is special at
all, because of a size difference and a settlement difference, both of which we can compute.** The
rule must therefore be comparative rather than binary: not *does something expire today*, but *how
does today's expiring notional compare with a recent typical day, and does any of it settle at the
open*.

**GC is different and the plan should not treat the three products alike.** Leg 1 measured 11 distinct
expirations in one GC snapshot, and the GC weekly roots do not produce a same-day expiration on every
weekday the way SPXW dailies do. For GC, "something expires today" is still discriminating. For ES and
NQ it is not. One rule written for all three products will be either useless on two of them or wrong
on the third.

---

## 6. Day of week and month end

### 6.1 Day of week: the outside record agrees with our tape, and agrees that it is gone

This is the one place in the report where the literature and leg 3 point the same way, and the
literature does so in an unusually clean form: the effect is established as having **existed**, and
separately established as having **disappeared**.

| Source | Class | Finding |
| --- | --- | --- |
| French (1980), *Journal of Financial Economics* | Peer-reviewed, the original | Negative average Monday returns in US equities, 1953 to 1977. Citation not opened this session. |
| Kohers, Kohers, Pandey and Kohers (2004), *Applied Economics Letters* 11(3), 167 to 171 | Peer-reviewed | "The disappearing day-of-the-week effect in the world's largest equity markets". Over 22 years: clearly evident in the vast majority of developed markets **during the 1980s**, and it "appears to have faded away in the 1990s". |
| Sullivan, Timmermann and White (2001), *Journal of Econometrics* 105(1), 249 to 286 | Peer-reviewed | Once the full universe of searched calendar rules is accounted for, the statistical significance of the surviving calendar effects largely disappears. Day-of-week is their headline example. |
| McLean and Pontiff (2016), *Journal of Finance* 71(1) | Peer-reviewed | 26 percent lower out of sample, 58 percent lower post-publication, across 97 predictors. |

**Verdict on the return effect: established, and established as extinct.** A rule asserting a
day-of-week return tendency in ES, NQ or GC would be built on a 1980s result that its own literature
has already retired.

**Three things the record does not settle, and our tape is the better instrument for all three.**

1. **Range and volatility are not returns.** The course claim leg 3 tested, "Friday range runs 60 to
   80 percent of Wednesday", is a dispersion claim, not a return claim. The peer-reviewed
   day-of-week volatility work I found is mostly non-US or commodity-specific and does not establish
   a US index or COMEX gold result. **I could not find a peer-reviewed source for a US index or gold
   day-of-week range pattern.** Class of everything I did find on that specific claim: blog and
   vendor.
2. **Leg 3 refuted the specific number on our own tape.** GC Friday against Wednesday came out at
   **0.92 full session** and **1.03 RTH**, against a claimed 0.60 to 0.80. That is not a small miss.
   The claim is not merely unsupported outside; it fails on our own instrument.
3. **Leg 3's decomposition is a genuine improvement on the literature and should be kept.** It found
   the equity-index Friday deficit to be **entirely overnight**, not in the cash session. Almost all
   the published day-of-week work uses daily closes, which fuses the overnight and cash sessions into
   one bar and therefore cannot make this split at all. A deficit that lives entirely in the
   overnight session has a participation explanation (thinner Asian and European books ahead of a
   weekend) and carries **no implication at all** for a trader working the US cash session. Anyone
   reading "Friday is quiet" off a daily chart and applying it to the RTH is making exactly this
   error.

**The one supportable day-of-week fact we have is our own, and it is small.** Leg 3 measured a GC
Friday intraday tilt of **plus 0.34 volume and plus 0.24 range**, t = 2.6. Class: our own measurement,
89 sessions, one product, and it is the opposite sign to the folklore. It is strong enough to
describe and too small and too narrow to trade.

### 6.2 Month end: one good paper, a real mechanism, and a date that has moved

**Class: peer-reviewed, top-tier, with an explicit mechanism.** Etula, E., Rinne, K., Suominen, M. and
Vaittinen, L., "Dash for Cash: Monthly Market Impact of Institutional Liquidity Needs", *Review of
Financial Studies* 33(1), 2020, 75 to 111. The monthly payment cycle induces systematic patterns
across liquid markets globally: temporary increases in the cost of debt and equity capital coincide
with month-end cash needs, and there are **strong reversals in stock index returns around the last
monthly trading day that guarantees cash settlement before month end**.

This is much better evidenced than the opex-week material in section 3. It is in the *Review of
Financial Studies*, it is international rather than a single market, and its mechanism is an
institutional cash-flow constraint rather than a fitted seasonal.

**And it carries an age caveat with the same shape as Stoll and Whaley's, which is what makes it worth
stating carefully.** The pivot day is not the last business day of the month. It is **the last trading
day whose settlement completes before month end**, which is defined by the settlement cycle, not by
the calendar. US equity settlement moved to **T+1 in May 2024**. The paper's sample sits under T+2 and
T+3. So the pivot day the paper identified has **moved one to two business days later** since
publication, in exactly the way the S&P 500 expiration effect moved from the close to the open in
1987. The mechanism survives the change; the date does not.

That has a direct consequence for a mechanical rule. **A rule that hardcodes "the last business day"
or "three days before month end" is encoding a settlement cycle that no longer applies.** If the rule
is written at all, it must be written as *the last trading day that settles before month end under the
current cycle*, which is computable from an exchange calendar plus a settlement-cycle constant.

**Our own tape found no month-end effect**, and that is neither confirmation nor refutation: leg 3's
sample is about 89 GC and 38 equity-index sessions, which is roughly four and two month-ends
respectively. A null on two observations is silence, not evidence. This is the case the operator's own
rule covers directly: a zero from anything is never evidence of absence.

### 6.3 Quarter end: the flow is real, and its sign is not computable by us

Quarter-end rebalancing is the best-attested calendar flow after month end, and it is the clearest
example in this report of a fact we can date but cannot use.

| Source | Class | Finding |
| --- | --- | --- |
| CFA Institute, "Rebalancing's Hidden Cost" (2025) | Professional body, practitioner-facing, not peer review | Pension rebalancing policies are published and therefore predictable, which exposes large funds to front-running at a cost stated in billions per year. |
| "Monetary transmission and portfolio rebalancing", *Journal of Financial Economics* (2026) | Peer-reviewed | Cross-sectional sensitivity to monetary shocks is about **1.55 times larger** for shocks arriving at **quarter-end FOMC meetings** than the full-sample average. First evidence that rebalancing timing affects asset prices. |
| Reported figure carried in several of the above | Secondary, primary not opened | Pension funds rebalance about **39 percent of excess equity returns** each quarter. |
| Sell-side quarter-end rebalancing estimates (bank research desks) | **Practitioner with a position, published in order to be traded against** | Point estimates of quarter-end equity buying or selling in dollar terms. |

The last row deserves a plain statement. Bank quarter-end rebalancing estimates are published, widely
quoted, and produced by desks that trade the flow they are forecasting. They are not worthless and
they are not evidence. A mechanical rule must not cite one.

**The disqualifying problem is the sign, and it is structural rather than a data gap we could close
cheaply.** Rebalancing flow is state-dependent: a fund that must return to a fixed equity weight
**sells** equities after a quarter in which equities outperformed bonds, and **buys** after a quarter
in which they underperformed. So the direction of the flow is a function of the equity-versus-bond
return spread over the quarter. We do not carry a bond return series. **We can compute the date with
certainty and the sign not at all**, and a calendar fact with no sign is a fact that cannot become a
directional rule. It can at most support a *caution*, which is what the existing `mech_directive`
calendar seam already provides.

Leg 3 could not measure quarter end at all, n = 1.

### 6.4 The gold month-end central-bank claim: widely repeated, thinly evidenced, rejected

The operator's course material carries a claim that central bank activity produces a month-end pattern
in gold. The task premises already mark it as a course document rather than a measurement. I went
looking for outside support and found none of a usable class.

**What I found.**

- **Annual seasonality, not within-month.** Vendor and blog sources report gold strongest in January
  and December (about plus 1.6 and plus 1.5 percent long-run monthly averages) and weakest from June
  into early July. That is a month-of-year pattern. It is a different claim, and it does not support a
  within-month, month-end pattern. Class: vendor and blog throughout.
- **Central bank buying is large and has a yearly rhythm.** Reported as more than double the 2015 to
  2019 average since 2022, and about 25 percent of global demand by 2024, slowing in summer and
  re-accelerating from September. Class: industry body and vendor. This is again a month-of-year
  observation.
- **Nothing at all for the within-month claim.** I found **no peer-reviewed, working-paper, regulator
  or exchange source** for a month-end central-bank gold buying pattern.

**And the mechanism argues against it.** Central banks execute reserve purchases over extended
periods, frequently over the counter through the BIS or bullion banks, specifically to avoid market
impact. A sovereign buyer that produced an identifiable month-end footprint would be defeating its own
execution objective. Separately, the reporting date to the IMF is not the trade date, so a monthly
reporting rhythm in the published data does not imply a monthly rhythm in the trading.

**There is a real month-end mechanism in gold, and it is not central banks.** COMEX gold futures roll
around First Notice Day at the end of the month preceding the delivery month, and the GC options
expire several business days before that. Roll and expiry produce genuine month-end volume and spread
behaviour in GC. This matters practically as well as rhetorically: this repo already records that
contract roll contaminates history pools, so anyone who measured a month-end gold effect on a naive
history pool would find one, and it would be the roll. **A folk observation with a plausible wrong
cause attached is the hardest kind to dislodge, and this is one.**

**Verdict: widely repeated, thinly evidenced. Reject as a rule basis.** Leg 3's null on GC month end
is consistent with rejecting it, though as noted in 6.2 that null is underpowered and is not itself
the reason.

---

## Fact to candidate rule

The last column is checked against leg 1's code map, leg 2's calendar and leg 3's tape, or against
code I read myself this session. It is not assumed anywhere. `YES` means the input exists today.
`PARTIAL` means some of it exists and the note says which part is missing. `NO` means it does not
exist and the note says what it would cost.

| # | Fact | Source class | Strength | Candidate mechanical rule | Inputs the rule needs | Do we have those inputs |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Near-ATM gamma per unit of underlying scales as 1/sqrt(T); 1 day against 30 days is about 5.5 to 1 | Textbook, derivable | Strong (arithmetic) | State days to expiry per expiration bucket and weight expiring notional by tenor rather than summing it flat | Expiration per strike, strike, spot, IV | **YES** (n1) |
| 2 | Gamma vanishes at settlement rather than peaking; hedging demand ends there | Mechanism | Strong | Zero a bucket at its settlement moment; never describe settled gamma as live | Settlement **time**, not just date | **PARTIAL** (n2) |
| 3 | Expiration effects follow the settlement **procedure**, not the calendar date (June 1987 natural experiment, replicated on ASX 1997) | Peer-reviewed | Strong, and a mechanism claim so it does not decay | Key every calendar statement on settlement time; say whether today's expiring block settles at the open or the close | Settlement flag per expiration | **PARTIAL** (n3) |
| 4 | CBOE standard SPX and NDX monthlies are AM-settled in all twelve months, last trade the Thursday before | Exchange rulebook (leg 2) | Strong | On the third Friday, exclude the standard monthly block from "gamma live today" and state that it stopped trading yesterday | Root prefix per strike, plus leg 2's calendar | **PARTIAL** (n3, n4) |
| 5 | SPX option notional is roughly 6 to 7 times the ES option pool, about 10 times on 0DTE | Exchange with a position, cross-checked against a competing exchange's contract counts | Moderate to strong (two independent sources within 12 percent) | Treat the SPX chain as the correct pool for an ES magnitude or regime statement | None beyond what we hold | **YES** |
| 6 | S&P 500 futures pin toward the **futures-option** ATM strike and are pushed **away** from the index-option ATM strike | Peer-reviewed, one paper, 1990 to 2008 | Moderate, and it inverts the sign for our chain | **None.** Suppress any pin-to-strike statement for ES and NQ derived from the SPX or NDX chain | CME ES and NQ option chain, to ever revisit | **NO** (n5) |
| 7 | No NDX against NQ-option against QQQ notional split found after four search attempts | Evidence gap | n/a | Write every NQ calendar statement more weakly than the matching ES one | The measurement itself | **NO** (n6) |
| 8 | A modern PM index-option settlement of about 100 billion dollars notional moved futures by about 0.02 percent | Regulator (SEC DERA, 2021) | Moderate (one sample; primary PDF not parsed) | Assert settlement **timing** only. Never assert a price move from a settlement | None; this is a restraint | **YES** |
| 9 | Opex-week and week-after return patterns: two peer-reviewed papers with **opposite signs**, on a claim class that loses 58 percent post-publication, in the textbook data-snooping category | Peer-reviewed but contradictory | Weak, rejected | **None.** No directional or volatility expectation from expiration week | n/a | n/a |
| 10 | Strike clustering on expiration dates, about 16.5 basis points, single optionable stocks | Peer-reviewed, replicated, with mechanism | Strong for stocks, does not transfer to index futures | **None.** Half its mechanism (single-name manipulation) cannot operate on an index | n/a | n/a |
| 11 | Expiry day is a high-volume, high-range day | Folklore | **Refuted on our own tape** (GC 0.86 volume, 0.74 range, 0.77 closing band) | **None**, and the synthesizer should be prevented from asserting it | n/a | n/a |
| 12 | 0DTE is about 48 percent of index option volume; monthly volume went from 0.08M contracts (2011) to 34.4M (2023) | Central bank research (BIS) | Strong | On a 0DTE bucket prefer `gex_vol` to `gex_oi`, and label any OI-derived 0DTE figure as prior-night | `gex_vol` and `gex_oi` per strike, plus bucket DTE | **YES** (n7) |
| 13 | Whether 0DTE destabilises the underlying | Two working papers with opposite conclusions, plus an exchange with a direct commercial position | Contested | **None.** Take no side | n/a | n/a |
| 14 | ES and NQ carry a 0DTE expiration on **every weekday** | Our own measurement (leg 1) | Strong | "Options expire today" must be **comparative** for ES and NQ (today's expiring notional against a trailing typical day), never binary | Per-expiration notional aggregated over a trailing window | **PARTIAL** (n8) |
| 15 | GC carries 11 distinct expirations and no same-day expiry every weekday | Our own measurement (leg 1) | Strong | For GC, "something expires today" is still discriminating. Write GC and ES/NQ calendar rules separately | Expiration set per product | **YES** |
| 16 | Dealer positioning sign is visible only to clearing members; every GEX number substitutes an assumption for it | Mechanism, industry-wide | Strong | Never state a GEX-derived regime as an observed fact. State it as a computed quantity under a named assumption | None; this is a restraint | **YES** |
| 17 | Day-of-week **return** effect: clearly present in developed markets in the 1980s, faded in the 1990s, and largely dissolves under a data-snooping correction | Peer-reviewed in both directions | Strong that it is extinct | **None.** No day-of-week return tendency | n/a | n/a |
| 18 | "Friday range runs 60 to 80 percent of Wednesday" | Course material, blog class outside | **Refuted on GC** (0.92 full, 1.03 RTH); no peer-reviewed US-index or gold source found | **None**, and it is worth an explicit contradiction so the prose model does not reach for it | n/a | n/a |
| 19 | GC Friday intraday tilt, plus 0.34 volume and plus 0.24 range, t = 2.6 | Our own measurement, 89 sessions, one product | Moderate, GC only, opposite sign to the folklore | At most a descriptive GC-only line. Not a directional rule | `day_of_week` plus product | **YES** (n9) |
| 20 | The equity-index Friday deficit is **entirely overnight**, not in the cash session | Our own measurement (leg 3) | Moderate, and better than the published work, which fuses the two sessions | Every day-of-week statement must be scoped to a named session; never carry a daily-bar observation into an RTH claim | RTH boundaries available as data | **NO** (n10) |
| 21 | Month end: the institutional payment cycle produces index-return reversals around the last trading day that settles before month end | Peer-reviewed, top-tier, with a mechanism | Moderate to strong, but the **pivot date moved** when US equity settlement went to T+1 in May 2024 | At most flag the pivot day. No direction. Compute it from the current settlement cycle, never as a hardcoded offset | Exchange calendar plus the current settlement-cycle constant | **PARTIAL** (n11) |
| 22 | Quarter-end pension rebalancing is real, large and predictable | Professional body plus adjacent peer-reviewed work; point estimates are practitioner-with-a-position | Moderate for existence, **none for sign** | Date and caution only. No direction | Quarter-end date (have) plus the quarter's equity-against-bond return spread (do not have) | **NO** (n12) |
| 23 | Gold month-end central-bank buying | **Vendor and blog only** for the within-month claim; nothing above that class exists | Rejected | **None.** The plausible real GC month-end mechanism is the contract roll, not central banks | Roll-adjusted GC history, to test it properly | **PARTIAL and contaminated** (n13) |
| 24 | Quad-witch dates including the June shift (2026-06-18 for Juneteenth, 2027-06-17) | Exchange calendar (leg 2) | Strong | Identify quad-witch deterministically | Holiday table covering the year being asked about | **NO for 2027** (n14) |
| 25 | Charm is the greek a calendar rule can most directly anticipate, because its driver is the passage of time | Textbook mechanism; the claim that charm flow is **observable in index futures** is almost entirely practitioner-with-a-position | Mechanism strong, magnitude unevidenced | A charm statement is possible for ES and NQ only, and only chain-level | Per-expiration charm | **NO** (n15) |
| 26 | GC's third-Friday expiration fallback is wrong by about a week and is live-reachable | Our own code, read by leg 1 | Strong | Not a rule. A defect that any calendar rule would silently inherit | n/a | Fix before a calendar rule reads it (n16) |

### Notes on the last column

- **n1.** `booksmart_data.options_strike_data` carries `expiration`, `strike` and `iv` per strike
  (`core/booksmart_data_models.py:459-487`), and `_compute_buckets` (`options/engine.py:995-1052`)
  already builds five overlapping DTE views off `_bucket_dte` (`:978-988`). The tenor weighting is new
  arithmetic over inputs that all exist.
- **n2.** The expiration **date** is persisted. The settlement **time** is not derivable from it,
  because AM-settled and PM-settled contracts share a date. It depends entirely on n3.
- **n3.** **This is the cheapest high-value gap in the report.** The root symbol distinguishes `SPX`
  from `SPXW` and `NDX` from `NDXP`, it arrives in the payload, and it survives into memory on
  `OptionStrike.symbol` (`options/types.py:29`, populated at `options/feeds/cboe_feed.py:277`). It is
  then discarded twice: the parser regexes capture only date, type and strike
  (`cboe_feed.py:56-57`), and `options_strike_data` has **no `symbol` column**. So the flag is
  **available live for a string-prefix test with no feed, vendor or schema change**, and is
  **unrecoverable from history** without a new column. Live is worth doing; history probably is not,
  since leg 3 established ES and NQ history only begins at session date 2026-06-15.
- **n4.** One check I could not run and that should precede any work here: confirm that the payload
  actually contains **both** roots on a third Friday, rather than the weeklies alone. Leg 1's
  every-weekday 0DTE finding proves the SPXW class is present; the standard monthly is unconfirmed.
  Group one third-Friday snapshot's strikes by symbol prefix. If only one root appears, most of
  section 4 is moot.
- **n5.** We do not subscribe to the CME ES or NQ option chain and adding it is a feed change, not a
  code change. The rule this fact supports is a **suppression**, which costs nothing.
- **n6.** Four distinct searches failed to find the Nasdaq-side notional split. The S&P ratio must not
  be substituted for it.
- **n7.** Both `gex_oi` and `gex_vol` exist as columns (`booksmart_data_models.py:478-479`). The rule
  is a selection between two columns we already write.
- **n8.** The raw rows exist (`expiration`, `open_interest`, `strike` per snapshot), but leg 1
  established that **no per-expiration GEX or notional total is exposed anywhere in the codebase**;
  it would be a new `GROUP BY expiration` aggregate. The trailing baseline is also short: ES and NQ
  history starts 2026-06-15, so a 20-session comparison is available and a seasonal one is not.
- **n9.** `context["derived"]["day_of_week"]` already exists and is rendered at
  `prompt_builder.py:1995` and `:2007`. Leg 1 established that **mech never reads it**. This is
  wiring, not new computation.
- **n10.** Leg 1 established that `MarketHoursSpec` carries **no cash-session RTH field and no
  minutes-to-close method**, and that RTH is hardcoded in at least three separate places
  (`options/feeds/cboe_feed.py:63-64` at 09:30 to 16:15, `research/signal_capture.py:34-35` at 09:30
  to 16:00, and as prose at `prompt_builder.py:134` and `:142`). Note the two hardcodes **disagree
  with each other** by fifteen minutes. Any session-scoped rule needs one authoritative RTH source
  first.
- **n11.** Leg 1 established that the holiday table is `CME_HOLIDAYS_2026` and covers **2026 only**.
  A second caveat is conceptual rather than missing data: the Etula mechanism is about **equity cash**
  settlement, and our instruments are futures, so transferring the pivot day to a futures rule is
  itself an assumption and should be labelled as one.
- **n12.** The sign requires an equity-against-bond quarterly return spread. We carry no bond series.
  This is not a small gap that could be closed inside this task. The date is computable; only a
  caution can be built on it.
- **n13.** This repo already records that contract roll contaminates history pools. Anyone measuring a
  month-end gold effect on a naive pool will find one and it will be the roll. Testing the claim
  properly needs roll-adjusted history, which is a separate piece of work, and the claim does not
  merit it.
- **n14.** `CME_HOLIDAYS_2026` covers 2026 only, so any calendar rule that computes a date silently
  becomes wrong on 2027-01-01. This is a **dated failure with no error**, which is the worst shape.
  It should be a blocker on any calendar work, not a follow-up.
- **n15.** `net_charm`, `net_vanna` and `zero_delta` are carried through only when the snapshot
  produced them (`options/engine.py:938-944`, the WP7c guard). The GC and Rithmic snapshot never
  carries these keys, so **GC has no charm at all**, and for ES and NQ the value is **chain-level**
  (call minus put at spot), not per-expiration. A per-expiration charm number does not exist.
- **n16.** `resolve_option_expiration` (`options/feeds/config.py:128-135`) is wrong by about a week
  and is reachable from live code at `config.py:204` and `options/uoa/adv_fetcher.py:458`. A calendar
  feature that trusts it will inherit the error and present it as a deterministic fact, which is
  worse than the current state where nothing states a date at all.

### The four rules I would actually write

Ordered by evidence strength against implementation cost, and every one of them states a fact rather
than a prediction.

1. **Tenor-weighted expiring notional, stated comparatively.** Facts 1, 12 and 14. Weight by
   1/sqrt(T), prefer `gex_vol` on the 0DTE bucket, and express the result against a trailing typical
   day rather than as a binary "expiration today". Needs a per-expiration aggregate that does not yet
   exist but whose raw rows do.
2. **The settlement flag, live only.** Facts 2, 3 and 4. A string-prefix test on
   `OptionStrike.symbol`. This is the highest evidence-to-cost ratio in the report, it is the only
   thing that lets the system say *this block's gamma is already gone*, and it is gated on the one
   payload check in n4.
3. **The suppressions.** Facts 6, 9, 10, 11, 13, 17 and 18. These cost nothing, and on this evidence
   they protect more than the positive rules add: the two published opex-week signs disagree, the only
   futures pin result points away from our chain, and two of the folk claims are refuted on our own
   tape.
4. **A GC-only day-of-week descriptive line.** Fact 19, wiring an existing field. Small, honest, and
   explicitly not a directional claim.

Facts 21, 22 and 23 do not become rules. Fact 24 and fact 26 are blockers to clear before any of the
four ships.
