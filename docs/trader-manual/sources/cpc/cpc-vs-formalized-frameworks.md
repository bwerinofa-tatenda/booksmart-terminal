# What CPC resembles, and where it is actually different

**Written:** 2026-08-05, before the CPC interview, at the operator's request. He invented CPC
independently and suspected a formalized version exists.

**Provenance:** THIRD-PARTY (web research, practitioner sources). **Evidence class: not applicable** -
this document makes no claim about the market. It is a map of prior art, used to decide which
interview questions are worth the operator's time.

---

## 1. The closest structural match: Adam Grimes. Context / Setup / Trigger

| CPC | Grimes | Match |
|---|---|---|
| Context | Context | Near-identical |
| Positioning | Setup | Partial: see below |
| Confirmation | Trigger | Near-identical |

Grimes' Context is a read of market state and structure, plus the imbalance between buying and
selling pressure, producing a directional bias. Setup is the strategic condition being traded.
Trigger is the tactical signal that executes it.

**His central claim is the useful one:** if the context read is right, almost any reasonable trigger
works: most of the edge sits in the first two layers, not the entry. This is a testable statement
and it argues against spending manual space on entry precision.

**Where CPC differs:** Grimes' Setup is a *pattern* (a condition on the chart). CPC's Positioning is
a *population* (who is holding what, and where it hurts). Those are not the same object. Grimes'
framework has no equivalent of "where are the participants trapped."

Sources: [adamhgrimes.com](https://adamhgrimes.com/three-steps-never-miss-that-move/),
[topstep.com](https://www.topstep.com/blog/going-deep-on-adam-grimes-approach),
[timelessmarkettheory.com](https://timelessmarkettheory.com/technicals/)

---

## 2. The oldest match, and the closest to the operator's own stated first principle: Wyckoff

Wyckoff's three laws:

1. **Supply and demand**: price rises when demand exceeds supply, falls when supply exceeds demand.
2. **Cause and effect**: the size of the accumulation or distribution determines the size of the
   move that follows it.
3. **Effort and result**: volume is effort, price movement is result; a divergence between them is
   information.

Law 1 is almost verbatim the operator's own instruction that "demand, supply and equilibrium are the
main governing laws above all." That instruction is already chapter 1 of the manual.

**The composite operator**. Wyckoff's single imagined actor representing the largest participants -
maps directly to CPC's Positioning pillar. It is the same idea: infer the intent of the size, and
position with it rather than against it.

**Law 3 is worth stealing.** Effort and result is a general form of several things the manual already
teaches piecemeal (absorption, failed thrusts, volume without range). It is a cleaner organising idea
than the marker list.

Sources: [stockcharts.com](https://articles.stockcharts.com/article/articles-wyckoff-2015-12-the-laws-of-wyckoff/),
[priceactionninja.com](https://priceactionninja.com/wyckoffs-3-laws-the-foundation-of-smart-money-trading/),
[ftmo.com](https://ftmo.com/en/blog/the-wyckoff-theory-and-its-application-in-trading/)

---

## 3. The one that has the concept CPC's Positioning needs: Dalton / Steidlmayer. Auction Market Theory

Auction Market Theory treats the market as a two-way auction with two jobs: facilitate trade, and
discover value. Dalton's addition over Steidlmayer is **inventory across timeframes**: the idea that
different classes of participant hold different amounts, at different prices, on different horizons,
and that the imbalance between them is what produces movement.

**That is Positioning, for futures, without options.** BookSmart's Positioning pillar is currently
carried almost entirely by options data. Dalton's inventory concept says the same question can be
asked of the futures book alone: who is long from where, and what would force them out.

Sources: [topstep.com](https://www.topstep.com/blog/intro-to-auction-market-theory-and-market-profile),
[quantvue.io](https://www.quantvue.io/post/what-is-the-auction-market-theory),
[jimdaltontrading.com](https://jimdaltontrading.com/books/)

---

## 4. The modern practitioner version of Positioning: dealer gamma

The options-positioning practitioners (SpotGamma and the platform vendors that copy it) formalise one
half of CPC's Positioning: dealers who sell options must hedge in the underlying, and that hedging
flows into futures.

The organising idea is the **gamma flip**: the price at which aggregate dealer gamma changes sign.
Above it, dealers trade against every move, which dampens; below it, dealers trade with every move,
which amplifies. Same market, opposite character, decided by a level.

**This is the single most important structural idea for the manual**, because it is a clean example
of the operator's own rule that a marker must be taught with the state it sits in. The same
observation means opposite things on either side of that line.

**Caution:** this is a *mechanism*, not a *measurement*. None of it has been tested on BookSmart data,
and vendor material about it is marketing. It enters the manual as mechanism, marked as such.

Sources: [spotgamma.com](https://spotgamma.com/gamma-exposure-gex/),
[bookmap.com](https://bookmap.com/blog/how-dealers-use-futures-to-hedge-options-and-why-it-moves-the-market),
[quantower.com](https://www.quantower.com/blog/gamma-exposure-futures-trading-how-options-data-drives-price-action)

---

## 5. The retail version, and why it is the weakest: SMC / ICT top-down

The retail "smart money" formalization is bias → point of interest → entry confirmation. Structurally
it is CPC again, and it is the most widely taught of all of these.

It is also the weakest, for a specific reason worth naming: **its middle layer is a chart location,
not a population.** A "point of interest" is a rectangle drawn on a chart. It is asserted to be where
institutions are positioned, but nothing in the method measures whether they are. The entire pillar
rests on an inference from price shape.

CPC's Positioning is better than this *only because BookSmart has the data*: options open interest,
large trades, sweeps, the book. Take that data away and CPC's middle layer degrades into exactly this.

Sources: [ttrades.com](https://ttrades.com/a-simple-3-step-trading-model-full-breakdown/),
[fxnx.com](https://fxnx.com/en/blog/smc-ict-glossary-40-terms-decoded-traders)

---

## 6. What this means for the manual

**CPC is a genuine independent re-derivation of a shape that four separate traditions arrived at.**
That is a point in its favour, not against it. When Wyckoff (1930s), Steidlmayer (1980s), Dalton
(1990s), Grimes (2010s) and the retail SMC tradition all converge on three layers of the same shape,
the shape is probably load-bearing.

**Three things the formalized versions have that CPC as written does not:**

1. **Grimes' claim about where the edge sits**: in context and setup, not the trigger. If true, the
   manual is currently over-invested in Confirmation.
2. **Dalton's inventory-across-timeframes**. Positioning asked of the futures book, not only the
   options book. BookSmart has the data for this and does not use it this way.
3. **Wyckoff's effort-and-result**: a single principle that generalises several separate markers.

**One thing CPC has that none of them do:** an actual measured population. Wyckoff's composite
operator is imagined. The SMC point of interest is drawn. Dalton's inventory is inferred from profile
shape. CPC's Positioning is read from options open interest, sweeps and large trades: which are
records of transactions that really happened. **That is the pillar worth defending, and it is the one
the manual can currently say least about.**

**One thing all of them share, including CPC:** none of these frameworks has an established
directional edge in this manual's own data. Convergence of five traditions is evidence that the shape
is natural, not that it is profitable.
