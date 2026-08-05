> # ⚠ SUPERSEDED FIRST DRAFT — DO NOT TRADE FROM THIS FILE
>
> This is the **first draft** of the trader manual, kept only as a record of what was believed
> before it was measured. **Parts of it are wrong in ways that could cost money** — the timing
> advice, the killzone windows and the dead-time verdict were all overturned by later measurement.
>
> **The current manual is `docs/trader-manual/chapters/`.** What changed and why is in
> `chapters/archive-v1/README.md`.

---

# Part 4 — Positioning: where is price relative to value

Context told you what kind of day it is. Positioning asks a narrower question:

> **Where is price now, relative to where business has actually been done — and who is offside?**

This is the pillar the manual was built around — and the pillar the 2026-08-04 doctrine review did
the most damage to. Its headline edge is demoted (§4.4), its "wrong value area" section was itself
inverted (§4.2), and two of its five vocabulary entries contradicted the source they cite (§4.1).
All of that is corrected in place below rather than removed.

---

## 4.1 The vocabulary, and what each term is worth

| Term | What it is | What it is worth |
|---|---|---|
| **POC** — point of control | The single price with the most traded volume | The session's fairest price **in balance**. See the correction below — the unconditional "magnet" form is culled folklore. |
| **Value area** — VAH / VAL | The bracket containing ~70% of the session's volume | The boundary between "normal" and "unusual." Almost everything in this chapter is about its edges. |
| **HVN** — high volume node | A shelf where volume built up | **Agreed price.** Expect reaction on a retest — but which reaction depends on which side of it you are. |
| **LVN** — low volume node | A gap the market passed through without agreeing | **Fast traverse — a target, not a fade level.** Price moves through quickly in both directions. |
| **Naked POC** | A prior session's POC that has not been revisited | An untested magnet, **fill rate unverified** in its own source. Useful as a target, not as a trigger. |

### Two corrections to the first draft, both against its own cited source

**"POC is a magnet, the default first target" is culled folklore.** The volume-profile doctrine
lists it as **TRAP-1, "the #1 documented failure"** (`docs/specialists/volume-profile.md:297–301`):
*"'POC is always a magnet' is CULLED folklore — I retain only the balance-conditional form."* On a
trend day the POC **migrates away from price**, so fading toward it is standing in front of the
trend. The retained form is conditional: *in balance*, the POC is the fairest price and price
tends to rotate to it. Outside balance it is not a target, it is a moving object.

That matters because **the POC is the stated first target on five of the twelve cards.** It is not
wrong to use it — it is wrong to use it without checking that the day is balanced first, which is
a Context read (Part 3 §3.1) and not a Positioning one.

**"LVNs are not targets" was a direct inversion.** The same doctrine, T5 (`:342`): *"LVN =
fast-traverse gap … (**target**, not a fade level)."* The reasoning is that price traverses an LVN
quickly, so it is a poor place to *lean on* — a fade there has nothing behind it — and a good place
to aim *through*. What you must not do is place a target **inside** an LVN and expect price to stop
there; you target the structure on the **far side** of it, and you expect the traverse to be fast.

The surviving rule about these, which the first draft had right:

**A level's role comes from where price is now, not from the level.** An HVN is not "support." It
is support if price is above it and resistance if price is below it. Nothing about the level itself
tells you which — that comes only from current position. Any analysis that assigns support/resistance
roles from a ratio computed on the level is inventing information.

> **None of this is measured.** Every entry in the table above is `ASSERTED` third-party doctrine,
> and **no target in this manual has ever been tested** (C-052). Where the first draft and the
> doctrine disagreed, the doctrine wins — but the doctrine is reasoning, not evidence, and
> targets are the subject of a separate research sprint that has not reported.

---

## 4.2 The value area widens through the day — and that is the one you were measured on

**The first draft of this section was headed "the value area you are looking at is the wrong one"
and it was inverted.** The correction matters, because the original framing told you to distrust
the surface in front of you in favour of one that does not reach your screen at all.

### What is true

The system's own doctrine is emphatic: take the live value read off the **developing** value area —
a rolling recent window — and **never** off the all-session value area. The stated reason is exactly
right (`volume-profile.md` TRAP-2):

> The session value area widens through the day, so by the afternoon nearly every move falls
> "inside value" — which manufactures false balance.

**The developing value area is switched off.** `developing_va_enabled: false` appears in all five
product templates (`es-default`, `es-draft`, `nq-default`, `nq-draft`, `gc-default`) and the code
default is `False`. The specialist's own spec calls the session-VA fallback its *"NORMAL operating
regime, not the edge case"* and downgrades everything read from it to weak evidence.

*(One caveat on the verification: an environment variable would override the templates, and the
container check could not be completed — the Docker engine was down. The file evidence is solid;
re-run the container check before treating this as final.)*

### What the first draft got backwards

Three things, each of which pointed you the wrong way:

1. **The measurement was taken on the session VA — the surface you actually see.** The
   value-area trigger reads `value_area_high` / `value_area_low`, the settled session bracket
   (`value-area-trigger-spec.md:70–83`), and the `developing_*` fields were **null in the sampled
   slot**. So whatever else is wrong with §4.4's result — and a great deal is — *this* is not one of
   the reasons. It was not measured on a surface you cannot see.
2. **Switching to the developing VA is the untested change**, not the fix. There is no measurement
   of anything on the developing VA. The trigger spec warns that a move to it must **fail closed**
   on a null and never silently fall back, "or both the fire rate and the meaning of the trigger
   change".
3. **Turning the flag on would not put it on your screen.** The wire event carries no `developing_*`
   field — `grep -rn "developing_" frontend/src` returns nothing. The flag changes what the
   *specialist* votes on, not what you can read.

### What this means for you, practically

The widening is real and it is the part to act on:

> **"Outside value" is a much stricter test at 15:00 than it is at 10:00.**

Early in the session the value area is narrow, so ordinary movement takes price outside it. Late in
the session the value area has swallowed most of the day's range, so only a genuinely unusual move
gets outside — and correspondingly, most afternoon movement will read as "balanced" whether it is
or not.

Two consequences:

1. **Do not treat an early-session excursion and a late-session excursion as the same event.** The
   late one is rarer and means more; the early one is closer to noise.
2. **Do not trust a "balanced" read in the afternoon.** It is partly an artefact of the widening
   window. This bites hardest at §4.1's POC correction: the balance-conditional POC target needs a
   balance read, and the afternoon balance read is biased toward saying yes.

Whether §4.4's result varies across the session **has not been tested** — it is a flagged hole
(C-038), not a correction. Given that the result does not survive on its own terms anyway, this is
now a second-order question.

---

## 4.3 Acceptance and rejection

Your own definitions:

- **Acceptance** — where price moved to and **was not** immediately reversed or rejected.
- **Rejection** — the level where price moved and **immediately** rejected.

These are the operational core of the pillar, and they carry one unresolved problem: **"immediately"
is not quantified.** Every checklist item that depends on acceptance or rejection depends on that
word, and until it has a number, two traders can look at the same chart and disagree about which
one happened.

The manual will not invent the number, but it will tell you how to make the call consistently:

> Judge acceptance by **what built, not by what bounced.** Acceptance means time *and* volume
> accumulating at the new price — a shelf starting to form. Rejection means price was there and
> left without building anything.

That reformulation is testable in a way "immediately" is not, and it matches the auction logic in
Part 1: what matters is whether business followed price, not how many seconds elapsed.

**Pin your own number and keep it.** Whatever you choose — two 5-minute bars, ten minutes, a
fixed volume threshold — write it down and apply it the same way every time. An inconsistent
definition is worse than a wrong one, because a wrong one at least produces a track record you can
learn from.

### On the surfaces — and a token that means the opposite of its name

**`VALUE_ACCEPT` is not an acceptance detector.** This is the single most dangerous naming error in
the system and the first draft of this manual repeated it. `_eval_value_accept`
(`bias_tracker.py:606–625`) evaluates exactly one thing:

> `price > value_area_high` (ABOVE), or `price < value_area_low` (BELOW).

**No time. No volume. No shelf.** It is not a detector at all — it is a directive *activation
token*, described in its own source as a "documentary alias" (`mech_directive.py:909–938`).

Read that against Card 1 and the problem is immediate:

| | Card 1 says | `VALUE_ACCEPT:ABOVE@VAH` fires when |
|---|---|---|
| **Entry** | price is outside value and **not** building there — fade it | price is outside value |
| **Invalidation** | price is outside value and **is** building there — leave | price is outside value |

**The same observable, carrying opposite meanings.** A trader who sees the token and reads its name
takes the invalidation for the entry, or abandons a good fade the moment it becomes available. Use
the token as what it is — *price is currently outside the value area* — and supply the acceptance
judgement yourself, every time.

**`VALUE_REJECT` cannot fire** — its enable flag is unset in all three containers, and the
mechanical synthesizer never emits the token in any case (`mech_inputs.py:80–82`). **You must read
rejection off the profile yourself.** See Part 9.

Note what these two facts amount to together: **the system has no acceptance test and no rejection
test.** C-009's unquantified "immediately" is not a gap the tool fills in for you. It is entirely
yours, on both cards where it is the deciding observation.

---

## 4.4 The value-area edge fade — what it was, and why it is not an edge

**`MEASURED — NOT ESTABLISHED`** (C-021). This section was the manual's anchor. It does not hold.

Here is what was measured — the numbers are real, and they are printed in full because a demotion
that hides its own evidence is not a demotion:

| | fade | continue | "edge" as first printed |
|---|---|---|---|
| **GC** | 57.5% (N=294) | 42.5% | +15.0 |
| **ES** | 53.9% (N=451) | 45.7% | +8.2 |
| **NQ** | 51.7% (N=408) | 48.3% | +3.4 |

### Why that table cannot be read as an edge

**1. The effect was double-counted.** The "fade" and "continue" columns are **the same firings**
scored from opposite sides — 294 / 451 / 408 events each, and the two percentages sum to 100.0 /
99.6 / 100.0. They are complementary by construction. So "+15.0" is 57.5 minus *its own
complement*, not minus a null. Against a coin flip the effect above chance is **half of each:
+7.5 / +3.9 / +1.7 percentage points.**

**2. Two of three fail this manual's own significance test.** Binomial two-standard-error bands:

| | edge | N | 2SE | interval |
|---|---|---|---|---|
| GC | 57.5% | 294 | ±5.83 | [51.7, 63.3] — excludes 50, barely |
| ES | 53.9% | 451 | ±4.71 | **[49.2, 58.6] — includes 50** |
| NQ | 51.7% | 408 | ±4.95 | **[46.8, 56.6] — includes 50** |

This is the identical test on which this manual **kills** the open-as-a-trap claim (C-036), where
58.4% with an interval touching 50 was refused. The same test has to reach the same verdict here.

**3. The third fails once the source's own caveat is applied.** The research document flags, in
bold, that it is *"load-bearing enough to restate the headline"*: the events are ~10 minutes apart
against 4-hour horizons — roughly **24× window overlap** — and cluster into a few dozen distinct
excursion episodes, so **"the *effective* n per product is in the tens, not the hundreds"**, and
ES and NQ are near-duplicate equity-index tapes, so "all three products" is closer to **two**
independent sign observations. At an effective n in the tens, 2SE is roughly **±18 points**, not
±5.8. **GC's 57.5% ± 18 includes 50 as well.**

*(Stated as an inference, not a quotation: that caveat is written about a neighbouring table in the
same document, not about this trigger literally. It transfers because both are built on ~10-minute
slots with 4-hour forward windows on the same three tapes, so the overlap arithmetic is identical.
Treat the transfer as the reason, not as the source's own words.)*

**4. It was measured with no stop, over the wrong horizon.** `edge` means *favourable excursion
exceeded adverse excursion at some point over four hours* — it ignores magnitude and it ignores
stop placement entirely. Part 8 then wraps this condition in a **mandatory stop rule**, and your
trade horizon is **30 minutes to 3 hours**, not four. Imposing a stop on this condition is untested
and can invert it. Neither the stop nor the horizon you will actually trade was part of the
measurement.

**5. The source said so, and the first draft did not carry it.** Verbatim, in bold, in the research
document and repeated in the trigger spec: **"~53% is not by itself a tradeable edge … it is not a
licence to trade the raw condition."**

**6. It does not even find the trades.** Coverage was at or below its own null on all three
products (7/18, 8/15, 6/17 against nulls of 7.4, 9.8, 8.0). The source's summary: *"The trigger
does not find the operator's marks."*

### What is left

The **auction reasoning** in Part 1 §1.1, unmeasured, exactly as it was before anyone ran the
study. Card 1 remains in the manual as a structured hypothesis with a clear invalidation, which is
worth having. What it may no longer do is claim a measured direction, or be sized as though it had
one.

**The geometry finding survives and it is worth more than the demoted edge.** The same study ran a
stop-placement grid to find the best distance and **the grid failed**: one cell survived out of
180, against **2.81 expected to survive by chance alone.** The winner was noise. That is a real
result — it is why Part 8 gives you a rule about the noise band rather than a number, and why every
card states its stop as a rule. Do not go looking for the optimal stop distance in this manual; it
does not exist, and the study that looked for it is the reason.

---

## 4.5 Large trades — the correction

Your Positioning notes ask two questions about large trades: *which session did they go off in*,
and *when there are large trades both ways, which direction is more prevalent*. Both are good
questions and answerable from the tracker.

But there is a finding here that inverts the naive reading, and it is well-sourced:

> **A single large print is a footprint, not a conviction.**

The academic record on stealth trading is that informed size **hides in medium, sliced orders**
rather than in large visible ones — Barclay & Warner found medium trades drove 92.8% of
pre-announcement price change; Chakravarty replicated it. An institution that wants a position does
not announce it with a 200-lot. It slices.

The system's own designers are explicit that this makes the fixed-size single-print trigger *the
weakest part of the signal*, and the **cluster** — the burst of same-side prints and how
concentrated it is — the strongest.

> **Before you act on that: the cluster does not reach your screen.** The meta-order / cluster
> fields exist inside the system and are used by the specialist that is currently dark. A
> repository-wide search of the frontend returns **no file** containing them. The wire event that
> reaches you carries **price, volume, side, threshold and trade id** — the lone print, and nothing
> about how it clustered.
>
> So "lead with the cluster, not the individual print" is correct doctrine that you **cannot
> currently execute**. What you can do is the weaker, honest version: *treat the lone print as
> evidence that something happened at a price, and not as evidence of anyone's view* — and watch
> the tape yourself for whether more arrive on the same side.

### Four traps in the large-trade surface — and they are per-product

These come from the system's own specification. **The first draft printed gold's numbers as though
they were the system's**; every one of them differs by product:

| | GC | ES | NQ |
|---|---|---|---|
| burst window | 5 s | 5 s | 5 s |
| price tolerance | **0.20** | **0.50** | **1.00** |
| directional-volume floor | **50** | **400** | **150** |

1. **Slow accumulation is invisible.** The clusterer only links same-side prints inside the burst
   window and price tolerance above. A genuine institutional scale-in spread over minutes, or
   across a wider price range, **fragments into many tiny bursts and reads LOW**. The very thing the
   literature says to hunt for is partly undetectable by this tool. A low cluster reading is *not*
   evidence of no accumulation.

2. **A concentration of 1.00 can mean nothing.** Concentration is measured across bursts, and a
   window containing only one burst scores 1.00 automatically. That is sparsity, not commitment.
   High concentration is meaningful only when there were *several* bursts and one dominated.

3. **A concentration of 0.00 means "not applicable," not "diffuse."** It is returned when
   directional volume in the window is below the floor. The first draft said this bites "in thin
   Asian hours" — true for gold at 50. **On ES the floor is 400, eight times larger, and it bites
   well into normal trading hours.** Do not read a 0.00 on ES as a quiet tape.

4. **Both sides can burst at once.** Buy and sell bursts run independently, so you can see high
   concentration on both simultaneously. That is contestation, not a one-way commitment.

And one more, which applies to every flow surface in the system: **the aggressor side is a
footprint, not a direction, and it inverts completely if upstream tagging is wrong — which the
tool cannot self-detect.**

### What to actually do

- Ask your two questions — *which session, and which side is more prevalent* — of the **tape you
  can see**. The cluster read is the right one and it is not on your screen; do not write a rule
  around a field you cannot check.
- Weight a burst that is **still extending** more heavily than one that has closed and gone quiet.
  A completed burst's price displacement is largely transient and starts reverting once the child
  orders stop.
- Treat a lone large print in thin hours as close to no information.
- **Check which product's floor you are reading against** before concluding a window was quiet.

---

## 4.6 Delta as positioning, not as confirmation

Your notes ask three questions of delta, and they are all *positioning* questions rather than
trigger questions:

1. **Who was in control at the highs or the lows?**
2. **Are there trapped traders?**
3. **Was the action aggressive, or passive?**

This is the right use of delta and it is different from the use in Part 5. Here you are reading a
**record of what already happened at a level** — who was buying at the top, who is now offside.
In Part 5 you will be reading delta as a live confirmation, which is a much more dangerous
activity for reasons that chapter explains.

The three questions in practice:

- **Control at the extreme.** If the high was made on heavy buying and price is now well below it,
  those buyers are the trapped population. The high becomes the level they will try to exit at.
- **Trapped traders.** See Part 1 §1.4. This is the single most useful idea in your notes.
- **Aggressive or passive.** Aggressive means someone crossed the spread to get filled — they
  wanted it now. Passive means they sat and were filled. Aggressive size that fails to move price
  is the more informative of the two, because it means the other side absorbed it (Part 5).

**Remember the collinearity rule — and its corrected membership.** Whatever delta tells you here,
**SVI** is telling you the same thing in different clothes: one dimension, one vote. The **buy/sell
program indicator is not part of that pair** — it reads order-flow imbalance at the top of book,
not executed aggression — so it is a *separate* dimension rather than a third copy of this one
(Part 1 §1.5, C-048).

---

## What this chapter does not tell you

- **"Immediately" is still unquantified**, and every acceptance/rejection judgement inherits that.
  The system does not help: there is no acceptance test and no rejection test in the code (§4.3).
- **No stop geometry exists for the value-area fade**, and the study that looked for one failed.
- **No target in this chapter has ever been measured** (C-052). The POC and the naked POC are
  doctrine — one of them balance-conditional, the other with an explicitly unverified fill rate.
- **The cluster read is unavailable to you**, so §4.5's central instruction cannot be executed as
  written.
- **The volume thresholds you have are gold-only.** "1000+ on a 5-minute candle" is XAU-specific;
  no ES or NQ equivalent has been derived, and this manual does not invent one.
- **Nothing in this chapter is measured. There is no exception.** The value-area fade was the
  exception in the first draft and it is now `MEASURED — NOT ESTABLISHED`. Everything else is your
  own framework plus the system's design doctrine, which is reasoning, not evidence.
