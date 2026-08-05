# Trader manual: structure, card template, and worked samples

> ## ⚠ FIRST-DRAFT DOCUMENT: partly superseded
>
> This records the structural decisions taken for the **first draft**, whose chapters now live in
> `chapters/archive-v1/`. **Its chapter numbering is the old numbering** and its "Part N" references
> mean the old Part N.
>
> **The current manual's structure and its reasons are in `PLAN-v2-restructure.md`**, which
> supersedes Decision 1 and the whole chapter layout below. What still holds here is the reasoning
> behind the scenario-card template and the evidence-class scheme.
>
> Kept because the reasons are worth being able to trace, not because the layout is current.

**Date:** 2026-08-04
**Status:** decisions taken under standing autonomy. Each is reversible; each records its reason
so it can be overturned cheaply.

---

## Decision 1: scenario format

Four formats were on the table: (a) bullish/bearish lists, (b) a scenario with bullish and
bearish branches, (c) a scenario that is already directional, carrying confirmation / caution /
invalidation, (d) a mix.

**Chosen: (c), with one structural rule that replaces what (b) was for.**

A scenario with bullish *and* bearish branches is not a scenario: it is a chart pattern. It
describes the market without telling you what to do, which puts the decision back on the reader
at exactly the moment the manual should be carrying it. The decision-useful unit is: *a signature
you can recognise*, *what it means directionally*, and *what would prove you wrong*.

The obvious objection is that some signatures genuinely mean opposite things depending on
context: absorption that holds is a reversal, absorption that breaks is continuation. The rule
that handles this **without** reintroducing branches:

> When a signature flips direction on a context variable, it becomes **two cards**, not one card
> with two branches. The context variable moves into each card's preconditions.

Two cards that each commit are more useful than one card that hedges. The reader who has
correctly identified which regime they are in gets an answer; the reader who has not is told
which observation would settle it. Format (a) is rejected outright: an undifferentiated list of
bullish and bearish signs invites tallying signals, which the house doctrine on flow
collinearity (C-025) specifically warns against.

## Decision 2: organise on CPC

The manual is organised on Context → Positioning → Confirmation, because the operator already
thinks in it *and* because the system is substantially an implementation of it (each Positioning
and Confirmation pillar names something BookSmart computes). Organising any other way would
force a translation layer between the framework and the tool.

## Decision 3: evidence classes are printed, not hidden

Every claim carries its class where it is not `TESTED`. This is unusual for a trading manual and
it is deliberate: the source documents this replaces failed precisely because plausible,
unsourced numbers were indistinguishable from measured ones. A reader must be able to tell, at a
glance, the difference between "we measured this over 143 days" and "this seemed true from
screen-time."

## Decision 4: per-product, not one clock for all three

Measured (C-034): GC peaks an hour later than ES/NQ, reacts to the 08:30 ET release where ES
does not, and carries a 21:00 ET bump they lack. Any chapter giving a window gives it per
product.

---

## Skeleton

| Part | Title | Purpose | Primary sources |
|---|---|---|---|
| 0 | How to read this manual | Evidence classes; what the system can and cannot currently do | claims register |
| 1 | The market you are trading | Demand/supply, auction, why price returns to value | directional_frameworks, volume-profile |
| 2 | **Timing** | When to be at the screen, per product | timing-study (measured) |
| 3 | **Context**: what kind of day is this | Regime, daily/4h structure, key levels | CPC Context, regime ladder |
| 4 | **Positioning**: where is price relative to value | HVN/LVN, POC, acceptance/rejection, prior large trades | CPC Positioning, volume-profile |
| 5 | **Confirmation**: is it happening now | Momentum, delta, large volume, absorption, imbalance | CPC Confirmation, specialists |
| 6 | **Scenarios** | The cards | all of the above |
| 7 | **Checklists** | Pre-entry, direction, equilibrium | derived from 3–6 |
| 8 | **Risk** | Size, stop policy, daily loss limit | C-023, emission-decision |
| 9 | What the system is actually doing today | Mech mode, dark specialists, known gaps | code + memory |

Part 9 is not an appendix. The system is mid-transition: specialists are dark under the
mechanical switch-off, `VALUE_REJECT` is unproducible because its enable flag is unset in all
three containers, and the ATR stop placeholder's reachability on the mech path is unverified. A
trader acting on surfaces that are not currently live would be trading on nothing. That belongs
in the manual, stated plainly.

---

## The scenario card template

Nine fields. Seven describe the trade; two exist to stop the card lying.

```
## <Card name>

**Horizon**: expected duration: <…> | thesis timeframe: <…> | entry-timing timeframe: <…>
**Evidence**: <TESTED | OBSERVED | ASSERTED>, <claim IDs>

### Signature
What you are looking at. Concrete and recognisable, no interpretation yet.

### Context preconditions
What must already be true for this card to apply. If any fails, this is a different card.

### Direction and why
The directional call, argued from participant behaviour rather than from pattern shape.

### Trade ladder
Trigger → entry → stop → first target. Stop stated as a rule, never a fixed number.

### What the system shows you
The named surfaces that display this, and whether each is live today.

### Invalidation
The observation that kills the thesis: distinct from the stop, which is where you exit.

### Track record
What we measured, or an explicit statement that we have not.
```

Two of these need justifying.

**The horizon line is mandatory** because the governing rule of the manual is *describe at the
timeframe where the phenomenon lives; decide at the timeframe where the trade lives.* A card may
legitimately point at a 1-minute observation while the trade runs for hours. Without three
declared timeframes the reader cannot tell which is which, and the most common way to lose money
with a good observation is to trade it on the wrong clock.

**Invalidation is separate from the stop** because they answer different questions. The stop is
where the position exits. Invalidation is where *the reason for the trade* stops being true -
often earlier, and often at a price that has not been reached. Conflating them is what produces
the "I was right but got stopped out" complaint, and per C-023 that complaint was literally
measured on this system: stops sat inside the noise band, so 115 of 115 invalidated GC signals
were closed by ordinary oscillation rather than by the thesis failing.

---

# Sample card 1. Value-area edge fade

> **This is a sample of the card *template*, kept as drafted so the format is visible. Its evidence
> claims are superseded.** The 2026-08-04 doctrine review demoted C-021 to
> `MEASURED. NOT ESTABLISHED` and corrected several statements below (the value area is
> session-to-date, not developing; the POC is not an unconditional magnet). **Read the live version
> in `chapters/archive-v1/06-scenarios.md`, Card 1: not this one.**

**Horizon**: expected duration: 30 min – 3 h | thesis timeframe: 30 m / 1 h | entry-timing
timeframe: 1–5 m
**Evidence** (~~**TESTED**~~ **`MEASURED) NOT ESTABLISHED`** (C-021), context conditions
OBSERVED (C-009)

### Signature
Price has travelled outside the developing value area (beyond VAH or below VAL) and is not
continuing. Volume into the excursion is not expanding, and the excursion is not being followed
by acceptance: no cluster of time or volume is building at the new prices.

### Context preconditions
- The session is **balanced**, not trending. In a trend, value migrates and the edge is not an
  edge: that is a different card.
- The excursion is into thin structure (an LVN or the tail of the profile), not into a fresh
  HVN, which would offer a reason for price to stay.
- You are inside a window where the product actually trades. For ES and NQ that means the
  New York block; London and Asia measure 0.17–0.52× normal volume (C-031) and a fade there is
  a fade into no participation.

### Direction and why
Fade the excursion: back toward the POC. The auction logic is that price left the area where
business was being done, failed to attract business at the new level, and therefore has no
reason to stay. Sellers who pushed below VAL without follow-through are not distributing to
anyone; they are the last sellers, and they have to buy back.

~~This is the manual's **strongest measured claim.**~~ **Superseded 2026-08-04: the manual has no
established directional edge.** Fading the excursion beat going with it on all three products:
**GC +15.0, ES +8.2, NQ +3.4** percentage points: but every confidence interval covers 50% and the
triggers were paired, so the gap is not established. See `chapters/archive-v1/04-positioning.md` §4.4. Note
the size ordering -
this is a much better trade on gold than on the Nasdaq, and the card should be sized accordingly
rather than treated as one edge.

### Trade ladder
- **Trigger:** price re-enters the value area and holds. One closed bar back inside on your
  entry timeframe, not a wick.
- **Entry:** on the re-entry close, or on a retest of the edge from the inside.
- **Stop:** **outside the noise band, beyond the excursion extreme.** Measure the recent range on
  your entry timeframe and place the stop beyond it. If that distance makes the risk-to-reward
  unacceptable, **skip the trade: do not shrink the stop.** This is not a preference: C-023
  measured stops placed inside the median 5-minute range being taken out by ordinary
  oscillation, at a median of 12.7 minutes, on 115 of 115 signals.
- **First target:** the POC.

### What the system shows you
- **Volume profile**. VAH, VAL, POC, and the developing area. Live.
- **`VALUE_ACCEPT`**: the acceptance/rejection read. Live.
- **`VALUE_REJECT`**. **NOT live.** Its enable flag is unset in all three containers, so it
  cannot fire. Do not wait for it; read rejection off the profile yourself.
- **Cumulative delta**: for the absorption check below.

### Invalidation
Acceptance outside the area: price builds time and volume at the excursion prices instead of
returning. The moment a value area starts *developing* around the new level, the excursion was
not an excursion: it was migration, and you are on the wrong side of a trend. This usually
shows before your stop is reached.

### Track record
Measured, WP5-d, on all three products. **Caveat that matters:** the underlying study produced
no recommendable stop distance: the placement grid had one survivor out of 180 cells against
2.81 expected by chance, so the "winning" cell was noise. The *direction* of this edge is
measured; the *geometry* is not. That is why the stop above is a rule about the noise band
rather than a number.

---

# Sample card 2. The cash open, ES and NQ

**Horizon**: expected duration: 30 min – 2 h | thesis timeframe: 30 m | entry-timing timeframe:
1–5 m
**Evidence**: volatility **TESTED** (C-032, C-033); **direction NOT ESTABLISHED** (C-036)

This card is included partly to show how the format handles a case where we know a great deal
about *when* and almost nothing about *which way*.

### Signature
The minute 09:30:00–09:30:59 ET, and the ten minutes following, on ES or NQ.

### Context preconditions
None beyond the clock and a normal session: this is a scheduled event, not a discovered
pattern. Suspend the card on a half-day, or when a macro release lands inside the window.

### Direction and why
**There is no directional call here, and the manual will not invent one.**

What is measured is the size of the event. That single minute is the most extreme of the entire
ES and NQ day: **6.55× normal volume and 3.01× normal range on ES; 7.16× and 3.59× on NQ.** No
other minute comes close.

The intuition that the first move is a trap which reverses before the real move was tested
directly, on a single pre-registered window pair to avoid fishing for a result. ES reversed 58.4%
of the time (N=89) and NQ 55.7% (N=88), with a two-standard-error band of ±10.4 points. **Both
intervals include 50%.** Both lean the same way, which is worth re-testing on roughly four times
the data, but as it stands this is not evidence and must not be traded as though it were.

The defensible reading: this window has by far the most movement available and no established
direction. Treat it as an execution problem, not a prediction problem.

### Trade ladder
- **Trigger:** do not act inside the first minute. Volatility is 3× normal and any stop sized for
  a normal bar will be taken out by the bar itself.
- **Entry:** wait for the range of the first five minutes to be established, then trade the break
  or the failure of that range on your entry timeframe.
- **Stop:** outside the opening range, not inside it. In this window the noise band is roughly
  three times its usual width: a stop sized for a typical bar is not a stop here.
- **First target:** measured by the opening range, not by a fixed distance.

### What the system shows you
Nothing specific to this window. **The killzone grid does not cover it**. NY4 ends at 09:20 and
NY5 begins at 09:40, so the most extreme minute of the day falls in a twenty-minute hole
(C-032). If you rely on killzone boxes to tell you when to be at the screen, they will not tell
you about this. That is a defect in the tool, documented in `findings/timing-provenance.md`, not
a reason to ignore the window.

### Invalidation
The opening range fails to establish: price simply trends away from the open without building a
range. Then there is no level to trade against and no trade.

### Track record
Volatility: measured over 143 days, robust under two independent normalisations. Direction: one
pre-registered test, null. We know when to look and we do not know which way to lean.

---

## What the drafting agents are told

Each chapter is drafted against this template with seven standing rules: never invent a market
claim; never assign an evidence class; print the class wherever it is not `TESTED`; make every
checklist item answerable against a named surface or something plainly visible on a chart;
describe at the phenomenon's timeframe but decide at the trade's; give every card the
three-field horizon line; and anchor every time to the exchange, with CAT as a courtesy
translation only.
