> # ⚠ SUPERSEDED FIRST DRAFT — DO NOT TRADE FROM THIS FILE
>
> This is the **first draft** of the trader manual, kept only as a record of what was believed
> before it was measured. **Parts of it are wrong in ways that could cost money** — the timing
> advice, the killzone windows and the dead-time verdict were all overturned by later measurement.
>
> **The current manual is `docs/trader-manual/chapters/`.** What changed and why is in
> `chapters/archive-v1/README.md`.

---

# Part 6 — Scenarios

Twelve cards. Each one commits to a direction or explicitly refuses to, and every card carries the
observation that would prove it wrong.

**Why some cards have no trade in them.** Four of the twelve tell you to stand aside. Those are
not filler. The most expensive trades you will take are the ones where a real, recognisable
signature appeared in a situation that could not support it — and a card that names the signature
and says *not this one* is doing more for your account than a card that manufactures an entry.

**On the two-card rule.** Where a signature flips direction depending on context, it appears as
two separate cards rather than one card with branches (absorption held / absorption broken; fade /
migration). Two cards that each commit are more useful than one card that hedges. The context
variable that decides between them sits in each card's preconditions.

**Every stop below is stated as a rule, never a number.** That is not vagueness. Part 8 §8.1 has
the reason: the study that looked for an optimal stop distance failed, and a stop inside the noise
band was measured taking out 115 of 115 signals at a median of 12.7 minutes.

> ### Two things to read before the first card
>
> **1. No card in this chapter has a measured direction.** The value-area fade was written up as
> the one that did; the 2026-08-04 doctrine review demoted it to `MEASURED — NOT ESTABLISHED`
> (§4.4), and the delta thrust with it. Three cards have measured *timing* or *volatility*. **None
> has a measured outcome.** The coverage note at the end of the chapter states the ratio; it is not
> buried and it should drive your sizing.
>
> **2. No "First target" line in this chapter has ever been measured** (C-052). Every one of them
> is *structural reasoning* — the POC is the fairest price, so price should return to it; the far
> side of an LVN is where the traverse ends. That reasoning is worth something and it is not
> evidence. Two of the target statements in the first draft were contradicted by their own cited
> source and have been corrected (POC-as-unconditional-magnet is culled folklore outside balance;
> the LVN is a target rather than a place to avoid — Part 4 §4.1). Take-profit doctrine is a
> separate research sprint and it has not reported. **Until it does, the target's only job in these
> cards is to answer the geometry test in Part 8 §8.4 — and the geometry test is a reason to skip a
> trade, never a reason to take one.**

---

# Card 1 — Value-area edge fade

**Horizon** — expected duration: 30 min – 3 h | thesis timeframe: 30 m / 1 h | entry-timing
timeframe: 1–5 m
**Evidence** — **`MEASURED — NOT ESTABLISHED`** (C-021, demoted 2026-08-04); context conditions
OBSERVED (C-009)

### Signature
Price has travelled outside the **session** value area — beyond VAH or below VAL — and is not
continuing. Volume into the excursion is not expanding, and no cluster of time or volume is
building at the new prices.

*(The first draft said "developing value area". The developing VA is switched off, carries no field
on the wire, and was **not** what the study measured — the study read the settled session VA, which
is what you see. Part 4 §4.2.)*

### Context preconditions
- The session is **balanced**, not trending. In a trend, value migrates and the edge is not an
  edge — that is Card 2.
- The excursion is into thin structure (an LVN or the profile's tail), not into a fresh HVN, which
  would give price a reason to stay.
- You are inside a window where the product actually trades. For ES and NQ that means the New York
  block.
- **Prefer earlier in the session.** Part 4 §4.2 — the value area you see is the session-to-date
  area, which widens through the day, so a late excursion is a rarer and different event from an
  early one. Whether the edge is uniform across the session is untested.

### Direction and why
**Fade the excursion, back toward the POC.** Price left the area where business was being done,
failed to attract business at the new level, and has no reason to stay. Sellers who pushed below
VAL without follow-through are not distributing to anyone — they are the last sellers, and they
have to buy back.

**That is auction reasoning, and it is all this card has.** The measurement that used to sit here —
GC +15.0, ES +8.2, NQ +3.4 — was **double-counted** (fade and break are the same firings scored
from opposite sides, so each number is minus its own complement, halving the effect), **two of
three intervals include 50%**, the third does too once the source's effective-sample caveat is
applied, and it was measured **without a stop over a 4-hour window** while this card runs 30 minutes
to 3 hours with a mandatory stop. The source's own words: *"~53% is not by itself a tradeable edge …
it is not a licence to trade the raw condition."* The full account is Part 4 §4.4.

**What that changes for you:** this is a well-argued hypothesis with a clean invalidation, not a
measured edge, and there is **no measured product ordering** either — do not size GC above NQ on the
strength of a demoted number.

### Trade ladder
- **Trigger:** price re-enters the value area and holds — one *closed* bar back inside on your
  entry timeframe, not a wick.
- **Entry:** on the re-entry close, or on a retest of the edge from the inside.
- **Stop:** outside the noise band, beyond the excursion extreme. Measure the recent range on your
  entry timeframe and place it beyond. **If that kills the reward, skip — do not shrink the stop.**
- **First target:** the POC — **valid here only because this card requires a balanced session.**
  Outside balance the POC migrates away and is not a target at all (Part 4 §4.1). `ASSERTED`;
  never measured.

### What the system shows you
- **Volume profile** — VAH, VAL, POC. Live, but **session-to-date only** (developing VA disabled).
- **`VALUE_ACCEPT`** — live, and **it does not mean what it is called.** It fires on
  `price > VAH` or `price < VAL` and nothing else — no time, no volume, no shelf. That is **this
  card's entry condition**, not its invalidation. Do not read the token as acceptance (Part 4 §4.3).
- **`VALUE_REJECT`** — **NOT live.** Read rejection off the profile yourself.

### Invalidation
**Acceptance outside the area.** Price builds time and volume at the excursion prices instead of
returning. The moment a value area starts *developing* around the new level, this was migration,
not an excursion — you are on the wrong side of a trend.

> ⚠ **This invalidation is not executable as a gate, and you should know that before you rely on
> it.** "Acceptance" has no number (C-009), the system has no acceptance test (C-051), and the
> claim that the shelf becomes visible *before* your stop is reached is unmeasured (C-043). In
> practice, invalidation and stop can be the same observation arriving at the same time. Treat it
> as *"watch for building, and if you see it, leave early"* — not as a second line of defence you
> can count on.

### Track record
**None for direction.** The measurement that existed does not establish one. **The geometry finding
does survive and is the useful part** — the accompanying stop-placement grid had one survivor of
180 against 2.81 expected by chance, which is why the stop above is a rule and not a number.

---

# Card 2 — Value migration (acceptance beyond the edge)

**Horizon** — expected duration: 1 – 4 h | thesis timeframe: 1 h | entry-timing timeframe: 5–15 m
**Evidence** — **ASSERTED** (auction logic, house doctrine). The inverse of a tested claim is not
itself tested.

### Signature
Price has moved outside the value area and **is building there**: time accumulating, volume
accumulating, the developing POC migrating toward the break, a fresh shelf forming at the new
level.

### Context preconditions
- Context is trending or transitioning, not balanced (Part 3 §3.1: `DRIFT` or `TRENDING`
  displacement).
- The move is into open structure, not into a heavy prior HVN that would cap it.
- **This card and Card 1 are mutually exclusive.** If you are unsure which you are in, you are in
  neither — wait for the shelf to form or fail.
- **Check the clock against the halt.** A 1–4 hour horizon entered from ~13:00 ET runs into the
  17:00–18:00 ET CME maintenance break, and you cannot manage or fill through it (Part 2 §2.7).

### Direction and why
**Go with the break.** Acceptance is the auction agreeing on a new area of business. The old value
area is now behind price and becomes the level to lean on. The traders positioned for the fade
(Card 1) are the trapped population and their exits are fuel.

### Trade ladder
- **Trigger:** a shelf visibly building beyond the edge — volume accumulating at the new prices
  over consecutive bars, not one impulse.
- **Entry:** on the pullback to the broken edge, which should now hold.
- **Stop:** back inside the old value area, beyond the noise band. If price is accepted back
  inside, the migration failed.
- **First target:** the next structural level — a prior HVN, a naked POC. **`ASSERTED`, never
  measured**, and the naked POC's fill rate is explicitly unverified in its own source. If the LVN
  sits between you and it, expect the traverse to be fast and do **not** place the target inside
  the LVN (Part 4 §4.1).

### What the system shows you
Volume profile (session-to-date), and `VALUE_ACCEPT` — which is **not an acceptance detector**; it
fires on price being outside the value area and nothing more (Part 4 §4.3). The developing-POC
migration read — the most direct version of this signal — is **latent behind a disabled flag, and
carries no field on the wire even if enabled.** Read it off the profile yourself.

### Invalidation
Price returns inside the old value area and holds. That was a failed breakout, and the population
that chased the break is now trapped in your direction.

> ⚠ **Not executable as a separate gate.** "Holds" is the same unquantified word as "accepts", and
> the price at which it becomes visible is the same price as the stop. On this card, **invalidation
> and stop are one observation**; do not plan as though you get two chances.

### Track record
**None.** This is the auction-theory complement of Card 1 and it has not been measured. Card 1's
result does not transfer — knowing that fades beat continuations *on average* says nothing about
the subset where acceptance is visibly building.

---

# Card 3 — Absorption HELD → reversal

**Horizon** — expected duration: 30 min – 2 h | thesis timeframe: 30 m | entry-timing
timeframe: 1–5 m
**Evidence** — **ASSERTED** (house doctrine, C-030); the underlying observation OPERATOR/OBSERVED
(C-007)

### Signature
Aggressive flow arrives at an identifiable level and **price does not move.** Delta runs hard one
way while price stands still. Then the flow gives up: the aggressors stop, and the level is still
there.

### Context preconditions
- **There must be a level.** This is the whole discriminator (Part 5 §5.5). The same delta/price
  disagreement in open air is noise, not absorption.
- Price did not travel while the size was consumed. **Volume that blows through a level is
  momentum, not absorption.**
- A level that gets refilled repeatedly is stronger evidence than one hit once.

### Direction and why
**Trade away from the absorbed side.** A defender sat at a price and ate everything the aggressors
had, and the aggressors ran out first. That defender has a position and an incentive to see it
work; the aggressors who failed are trapped and must exit in the defender's direction.

### Trade ladder
- **Trigger:** the aggressive flow *stops* while the level holds. **Stage 1 is not an entry** —
  seeing absorption is not knowing how it resolves.
- **Entry:** on the first move away from the level after flow gives up.
- **Stop:** beyond the level, outside the noise band. If the level goes, you were in Card 4.
- **First target:** the opposite edge of the recent range — or the POC **only if the session is
  balanced**; outside balance the POC is not a magnet (Part 4 §4.1). `ASSERTED`, never measured.

### What the system shows you
The absorption specialist would produce `HELD` / `BROKEN` and a refill ratio — **but the
specialists are dark, and the verdict field has never been populated in any case.**
`level_outcome` is `UNKNOWN` on **100%** of stored rows (Part 5 §5.5). Read it from cumulative
delta against price at your level, by eye.

### Invalidation
The level breaks. Not "price wicks through" — a break with acceptance beyond it. At that moment
this card is void and Card 4 is live in the other direction.

> ⚠ **Not executable as a separate gate.** "Acceptance beyond it" has no number, the system has no
> acceptance test, and the level's failure is where your stop already is — **invalidation and stop
> are the same observation on this card.**

### Track record
**None**, and worse than none: HELD/BROKEN has never been produced by the system even once, so
there is no stored history from which it could be measured retrospectively either.

---

# Card 4 — Absorption BROKEN → continuation

**Horizon** — expected duration: 30 min – 3 h | thesis timeframe: 30 m / 1 h | entry-timing
timeframe: 1–5 m
**Evidence** — **ASSERTED** (C-030)

### Signature
The same setup as Card 3 — heavy flow into a level, price initially holding — and then **the level
fails.** Price accepts beyond it.

### Context preconditions
- Same as Card 3: a real level, size genuinely being consumed before the break.
- The break has **acceptance**, not just a wick through.

### Direction and why
**Go with the break.** The defender was overrun. They now hold a losing position at a known price
and must exit *in the direction of the break*, which adds fuel to the move. This is the
trapped-trader mechanism (Part 1 §1.4) with an identifiable victim and an identifiable price.

### Trade ladder
- **Trigger:** acceptance beyond the level — a closed bar and volume building past it.
- **Entry:** on the break's retest, which should now hold from the other side.
- **Stop:** back inside the level, outside the noise band. A reclaim means the break failed.
- **First target:** the next structure — **LVNs traverse quickly, so target beyond them, not
  inside.** `ASSERTED`, never measured.

### What the system shows you
Same as Card 3, and the same two caveats: the specialists are dark, and the HELD/BROKEN verdict has
never been produced at all.

### Invalidation
Price reclaims the level and holds. The defender was not overrun after all, and you are now the
trapped population.

> ⚠ **Not executable as a separate gate.** "Reclaims and holds" is the stop's price. Invalidation
> and stop coincide here.

### Track record
**None.**

---

# Card 5 — The cash open, ES and NQ

**Horizon** — expected duration: 30 min – 2 h | thesis timeframe: 30 m | entry-timing
timeframe: 1–5 m
**Evidence** — volatility **TESTED** (C-032, C-033); **direction NOT ESTABLISHED** (C-036)

### Signature
The minute 09:30:00–09:30:59 ET and the ten minutes following, on ES or NQ.

### Context preconditions
None beyond the clock and a normal session — this is a scheduled event, not a discovered pattern.
Suspend on a half-day, on an expiry date, or when a macro release lands inside the window.

### Direction and why
**There is no directional call here and the manual will not invent one.**

What is measured is the size of the event: **6.55× normal volume and 3.01× normal range on ES;
7.16× and 3.59× on NQ.** The most extreme minute of the day, by a distance.

The intuition that the first move is a trap that reverses was tested on a single pre-registered
window pair. **ES 58.4% (N=89), NQ 55.7% (N=88), two-standard-error band ±10.4 points — both
intervals include 50%.** Both lean toward reversal, which justifies re-testing on more data and
nothing else.

**Treat this as an execution problem, not a prediction problem.**

### Trade ladder
- **Trigger:** do **not** act inside the first minute.
- **Entry:** let the first five minutes establish a range, then trade the break or the failure of
  that range.
- **Stop:** outside the opening range. The noise band here is roughly **three times** normal — a
  stop sized for a typical bar is not a stop.
- **First target:** measured off the opening range, not a fixed distance.

### What the system shows you
**Nothing specific.** The killzone grid has a twenty-minute hole over the open. The boxes are fixed
in UTC, so which pair straddles the open depends on the season: **today (EDT) NY3 ends 09:30 and
NY4 begins 09:50**; in winter (EST) it is NY4 ending 09:20 and NY5 beginning 09:40. Either way the
most extreme minute of the day falls between the boxes — that fact survives both conversions
(C-029).

### Invalidation
No range establishes — price simply trends away from the open. Then there is no level to trade
against and no trade.

### Track record
Volatility measured over 143 days, robust under two normalisations. Direction: one pre-registered
test, null.

---

# Card 6 — Liquidity grab fade

**Horizon** — expected duration: 30 min – 2 h | thesis timeframe: 30 m | entry-timing
timeframe: 1–5 m
**Evidence** — **ASSERTED** (C-019, model-authored; needs operator confirmation)

### Signature
A quick, aggressive, one-sided push — **15 to 30 minutes at most** — that spikes volume, takes out
an obvious level, and reverses sharply. It does not build anything at the new prices.

### Context preconditions
- **Duration is the discriminator.** If it is still unresolved after thirty minutes it was not a
  grab — it is Card 7, and fading it will be punished.
- There is an obvious pool of stops it went for: a prior high or low, an overnight extreme, a
  round number.
- Balanced context. In a trend this is just the trend.

### Direction and why
**Fade it, back through the level it took.** The move existed to trigger resting orders, not to
find value. Once those orders are filled the fuel is gone — forced flow with a finite supply
(Part 1 §1.3). The aggressors who chased the break are the trapped population.

### Trade ladder
- **Trigger:** price reclaims the level it broke, on a closed bar.
- **Entry:** on the reclaim, or its retest from the other side.
- **Stop:** beyond the grab's extreme, outside the noise band.
- **First target:** the opposite side of the range it was sitting in — or the POC, but this card
  already requires balanced context, which is the only condition under which the POC is a target at
  all (Part 4 §4.1). `ASSERTED`, never measured.

### What the system shows you
No dedicated surface. Read it from volume profile plus the clock — the duration test is the
signal, and it is one you time yourself.

### Invalidation
**Thirty minutes elapse without resolution**, or price builds at the new level. Either way this
was not a grab. Leave — do not wait for the stop.

### Track record
**None.** Model-authored and unconfirmed. The distinction from Card 7 is decision-relevant enough
to include, and it needs your confirmation that it matches what you actually see.

---

# Card 7 — Failed auction → stand aside

**Horizon** — n/a — **this card has no trade in it**
**Evidence** — **ASSERTED** (C-019); the regime framing from the system's own design notes

### Signature
Wide movement over **hours** with genuine two-sided trade and no resolution. In the two-axis
framing of Part 3 §3.1: **`EXPANDED` range with `BALANCED` price.** Big swings, nothing achieved.

### Context preconditions
The tell is that it keeps going. A grab (Card 6) resolves in under thirty minutes. This does not.

### Direction and why
**No direction. Do not trade this.**

This is the environment that punishes everything. Breakouts fail, so trend-following is stopped
out repeatedly while being directionally right. Fades work until they do not, because the range
keeps expanding. Every confirmation signature you know appears and then fails, which makes it the
most expensive environment available.

The correct output is a decision not to trade, and writing that down is the skill.

### Trade ladder
None. If you are already in a position, the range expansion is a reason to reduce, because your
stop was sized for a different market.

### What the system shows you
The `EXPANDED` + `BALANCED` combination — **but both regime classifiers default to disabled and
their live state could not be verified.** Read the axes yourself: range is high-to-low,
displacement is open-to-close, over the same window.

### Invalidation
Not applicable — but note the exit condition. The auction eventually resolves, and the resolution
is tradeable (Card 2 or Card 4). Waiting for it is the point.

### Track record
**None.**

---

# Card 8 — Delta thrust → do not initiate

**Horizon** — n/a — **management card, not an entry**
**Evidence** — **`MEASURED — NOT ESTABLISHED`** (C-022, demoted 2026-08-04); the mechanism is a
hypothesis

### Signature
A **top-quartile** 10-minute delta reading in the direction of price. **Not "extreme" — p75.**

The first draft called this "the tail of the distribution", and that phrasing inverts the card's
coverage: a reader supplies something like p95 from their own sense of extreme and then keeps
initiating across the whole p75-to-p95 band, **which is exactly where the negative result was
measured.** The thresholds were self-calibrated to each product's own p75 and fired in **19.6% /
15.4% / 17.9% of all slots — roughly one bar in six.**

| | 10-minute delta threshold (`dr_p75`) |
|---|---|
| **NQ** | 15.9 |
| **ES** | 33.9 |
| **GC** | 6.3 |

### Context preconditions
Magnitude is the whole signature, and the magnitude is **the top quartile of this product's own
10-minute delta**, measured on the numbers above — not a feeling about what counts as extreme.

### Direction and why
**Do not initiate in the direction of the thrust.**

What was measured: forward favourable-exceeds-adverse excursion in **43.9% of firings on NQ
(N=187), 45.5% on ES (N=145), 46.9% on GC (N=143)** over a **4-hour** window. Below 50 on all
three — and **every interval includes 50** (NQ ±7.31, ES ±8.31, GC ±8.36), before the same
effective-sample correction that finishes off Card 1's number. This is the same paired construction
as Card 1 and **its gap is larger on two products.** It is not an established negative edge. Part 5
§5.3 has the full account, including the fact that the harness is uncommitted, so whether the
trigger even required price/delta *agreement* cannot be checked.

The mechanism the manual adopts — and it is a hypothesis on top of an unestablished result — is
that everyone who was going to chase has chased. What remains is a position rather than a flow, and
positions have to be exited.

**Keep the card anyway, and here is the honest reason:** *do not initiate into a large one-way
delta run* is prudent under the operator's own rule, under the measurement, and under the
measurement's failure. A defensive rule that is correct in all three states is worth keeping even
when the evidence that motivated it does not hold. **This is a caution, not a signal.**

### Trade ladder
- **If flat:** do not enter. Wait for the thrust to decay, then reassess.
- **If already long the move and profitable:** this is where you manage rather than add. Tighten
  toward structure, take partial, or reduce.
- **Do not use this as a reversal entry.** The measurement did not establish that the thrust is
  negatively predictive — it failed to establish anything, in either direction. Fading strong flow
  on an unestablished result plus a hypothesis is how a good defensive rule becomes an expensive
  offensive one.

### What the system shows you
Cumulative delta and SVI — remembering they are **one** measurement (Part 1 §1.5). Neither carries
the `dr_p75` threshold on the wire; you have to hold the three numbers above yourself.

### Invalidation
The thrust decays without a reversal and the trend simply continues. That happens, and on the
measured numbers it happens **slightly more than half the time**.

### Track record
`MEASURED — NOT ESTABLISHED`. The point estimate sits below 50% on all three products and every
confidence interval covers 50%. The *mechanism* is inferred on top of that. The card survives as a
caution, not as an edge.

---

# Card 9 — The closing auction → not a flow signal

**Horizon** — n/a — **anti-card**
**Evidence** — volume and range **TESTED** (C-033, C-040), **on ES**; no direction claimed

### Signature
16:00 ET. On **ES** this is the largest volume bar of the day (5.90×). On **NQ it is not** — NQ's
close runs **3.34×** against its own 09:30 open at **3.67×**. The card still applies to NQ; the
superlative does not.

### Context preconditions
Every weekday. More extreme at month-end, quarter-end and expiry.

### Direction and why
**None. Do not read this volume as information.**

**All four numbers in this card are ES.** On ES, 16:00 ET is **5.90× normal volume and only 1.55×
range** — **0.26× a normal bar's movement per unit of volume**, against **0.53×** at the 09:30 open
(3.72× volume, 1.99× range). So the close delivers **half** the movement-per-lot of the open, not
"roughly half the movement." It is the closing auction: index funds, ETF rebalancing and
market-on-close orders crossing enormous size at a benchmark price that is being deliberately held
still.

That is **obligated flow** (Part 1 §1.3) — a category the trader cannot observe directly; nothing
in BookSmart tags a print by the participant's obligation, and the inference runs from clock time
and size alone. Those participants trade regardless of price. Reading their delta as bullish or
bearish is reading a mandate as an opinion.

This card exists because any heuristic of the form *"trade where the volume is"* points directly
here — at the worst value on the board, fifteen minutes before it evaporates to 0.63× (ES).

### Trade ladder
None. If you specifically want the close, know that you are trading volume without movement.

### What the system shows you
Every flow indicator will light up. **All of them are wrong here**, in the sense that they are
measuring something real that carries no directional information.

### Invalidation
n/a.

### Track record
The volume and range ratios are measured over 143 days — **on ES**. The NQ close was measured too
(3.34×) and is a different, weaker case. GC has no cash close and this card does not apply to it.

---

# Card 10 — GC macro release, 08:30 ET

**Horizon** — expected duration: 30 min – 2 h | thesis timeframe: 30 m | entry-timing
timeframe: 1–5 m
**Evidence** — the **timing** is TESTED (C-034); the trade is ASSERTED

### Signature
A scheduled US macro release at 08:30 ET, trading gold.

### Context preconditions
- **Gold only.** GC runs **1.94×** at 08:30 while ES manages **0.64×**. This is a genuine
  per-product difference, measured. A gold trader needs the economic calendar in a way an ES
  trader mostly does not.
- Know the release is coming. This card is worthless discovered in hindsight.

### Direction and why
**No directional call from the release itself.** You will not read the number faster than the
market and that is not an edge available to you.

What this card gives you is a **timing anchor**: gold's participation roughly doubles at a known
clock time, and it runs into GC's genuine peak an hour later at 10:00 ET (2.64×). The release
often sets the level structure that the 09:00–11:00 ET window then trades against.

### Trade ladder
- **Trigger:** do not trade the release itself. Let the initial reaction establish a range.
- **Entry:** trade the *structure the release leaves behind* — usually via Card 1 or Card 4 —
  during GC's 09:00–11:00 ET window.
- **Stop:** outside the post-release range, which will be wider than normal.
- **First target:** the level the release rejected. The POC only if the post-release session
  balances — a release is precisely the event that breaks balance, so do not reach for it by
  default (Part 4 §4.1). `ASSERTED`, never measured.

### What the system shows you
News delivery per product — **not verified in the current pass** (Part 9 §9.5). Check the calendar
independently.

### Invalidation
No range establishes; price trends straight out of the release. Stand aside.

### Track record
The volume response is measured. **What to do with it is not.**

---

# Card 11 — Contested daily candle → decision day

**Horizon** — n/a — **this card produces a decision not to predict**
**Evidence** — **OBSERVED** (C-013, operator, sixteen worked examples)

### Signature
Yesterday's daily candle shows both sides visibly showing up and neither closing decisively —
strong opposing interest that was defended, a large wick against a small body, at a level that
matters.

### Context preconditions
The candle must be read *inside the trend*, never alone. The same shape at all-time highs and after
a sustained decline mean different things.

### Direction and why
**Do not predict it. Wait, and trade the resolution.**

Your own note on such a day says it exactly: if the sellers can take control this becomes a
reversal and a downtrend may start; if the bulls hold, price consolidates or pushes up again. That
sentence contains no trade, and writing it down honestly is what stops you inventing one.

What this card *does* give you is a **prepared** day: you know today decides, you know which two
outcomes are live, and you know which level separates them. That is worth more than a guess.

### Trade ladder
- **Trigger:** the level resolves — acceptance one side of it. **"Acceptance" has no number and no
  detector** (C-009, C-051); you are making a judgement call, so make it explicitly rather than
  believing you applied a rule.
- **Entry:** via Card 2 or Card 4 once the resolution is established.
- **Stop:** the other side of the contested level.
- **First target:** the next structure in the direction of the resolution. `ASSERTED`, never
  measured.

### What the system shows you
Nothing automated. This is a manual read off the daily chart, then the four-hour, then the
fifteen-minute construction (Part 3 §3.3).

### Invalidation
The day resolves and immediately reverses — the resolution was itself a liquidity grab (Card 6).

### Track record
**None.** Sixteen worked examples is a rich basis for a hypothesis and no basis for a hit rate.
Formalising and testing the candle taxonomy is the largest open piece of work in this manual.

---

# Card 12 — Trapped-trader retest

**Horizon** — expected duration: 30 min – 3 h | thesis timeframe: 30 m / 1 h | entry-timing
timeframe: 1–5 m
**Evidence** — **ASSERTED** (mechanism, Part 1 §1.4); the underlying delta read OBSERVED (C-010)

### Signature
An identifiable price where a large population entered recently and is now offside — a high made
on heavy buying that price is now well below, or a break that failed after size chased it. Price is
returning to that level.

### Context preconditions
- You can point at **where** they entered and **that it was in size.** If you are inferring the
  trapped population from price shape alone, this card does not apply.
- The move against them was real — they are offside, not merely flat.
- Prefer clusters over lone prints when identifying the entry (Part 4 §4.5).

### Direction and why
**Trade the rejection of the level, away from the trapped side.** Traders returning to break-even
sell there if they are trapped long. That produces genuine supply at a known price, which is the
most reliable kind of level: not a line on a chart, but a population with a reason.

### Trade ladder
- **Trigger:** price reaches the level and **fails to go through** — rejection, not acceptance.
- **Entry:** on the rejection.
- **Stop:** beyond the level, outside the noise band. Acceptance through it means they got out
  without having to press, and the premise is gone.
- **First target:** the origin of the move — or the POC **only in a balanced session** (Part 4
  §4.1). `ASSERTED`, never measured.

### What the system shows you
Cumulative delta at the extreme, the large-trade cluster history, volume profile. **All specialist
commentary is dark** — read the indicators directly. And note the cluster threshold: a "size"
entry that never crossed your product's large-print floor (GC 0.20/50, ES 0.50/400, NQ 1.00/150 —
Part 4 §4.5) does not reach your screen at all, so the population you are pointing at may simply be
invisible rather than absent.

### Invalidation
Price accepts through the level. The trapped population absorbed it or was smaller than you
thought.

> ⚠ **Not executable as a separate gate.** "Accepts through the level" has no number and the system
> has no acceptance test — `VALUE_ACCEPT` is an entry trigger, not an acceptance detector (Part 4
> §4.3). Acceptance through the level is also where your stop already sits, so **invalidation and
> stop are the same observation on this card.**

### Track record
**None measured.** The mechanism is sound and widely relied on; that is not the same as evidence.

---

## Coverage note

**No card in this chapter has a measured direction.** Seven have no track record at all, two were
measured for direction and failed to establish one, and three are measured for *when* or *how
violently* but never for *outcome*. That ratio is the honest state of the evidence, and it is
stated here rather than buried so you can size accordingly:

| Card | Evidence |
|---|---|
| 1 — Value-area fade | **`MEASURED — NOT ESTABLISHED`** — direction tested, interval covers 50% |
| 8 — Delta thrust | **`MEASURED — NOT ESTABLISHED`** — below 50% on all three, every interval covers 50%; kept as a caution |
| 5 — Cash open | **TESTED** for volatility only; the direction test ran and was **null** |
| 9 — Closing auction | **TESTED** for volume and range, ES; NQ measured and weaker; no direction claimed, and none wanted |
| 10 — GC macro release | timing TESTED, trade ASSERTED |
| 2, 3, 4, 6, 7, 11, 12 | **no track record** |

Three of these cards were previously listed as `TESTED` on their direction or their headline claim.
That was the first draft's central error and the 2026-08-04 review removed it. What survives is
**measured timing** (Cards 5, 9, 10), **measured risk geometry** (Part 8, C-023), and a short list
of claims the measurement **killed** — which is worth having, because a killed claim stops you
taking a trade you would otherwise have taken.

So: **there is no card here to trade because the evidence says so.** Trade these as structured
hypotheses that happen to be well argued, size them as hypotheses, and let the timing cards decide
*when* rather than *whether*.
