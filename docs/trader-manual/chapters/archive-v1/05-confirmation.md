> # ⚠ SUPERSEDED FIRST DRAFT — DO NOT TRADE FROM THIS FILE
>
> This is the **first draft** of the trader manual, kept only as a record of what was believed
> before it was measured. **Parts of it are wrong in ways that could cost money** — the timing
> advice, the killzone windows and the dead-time verdict were all overturned by later measurement.
>
> **The current manual is `docs/trader-manual/chapters/`.** What changed and why is in
> `chapters/archive-v1/README.md`.

---

# Part 5 — Confirmation: is it happening now

Context told you what kind of day it is. Positioning told you where price is relative to value.
Confirmation answers the last question:

> **Is the thing I expected actually happening, right now, at this level?**

This is the pillar most likely to lose you money, because it is the one that produces the feeling
of certainty. Confirmation tools are seductive: they light up, they agree with each other, and
they arrive exactly when you already want to enter. Two of the four sections below exist to stop
that.

---

## 5.1 Timing is the first confirmation, and it outranks the rest

Your own notes open the Confirmation pillar with: *"This is the most important pillar of
confirmation everything else is secondary."*

The data supports the ordering (Part 2). The spread in participation across the day is roughly
forty to one on ES. A perfect confirmation signature at 01:00 ET is a perfect signature with a
fifth of the depth behind it and nobody to trade against.

Practically, timing is a **gate, not a vote**:

> If the clock is wrong, no amount of confirmation makes the trade right. Check the clock first,
> and if the answer is no, stop reading the other indicators — because you will find a reason.

`OBSERVED` as stated. What is measured is that the market's character changes enormously by time
of day; "most important pillar" as an ordering claim has not been tested against alternatives.

---

## 5.2 Momentum plus delta

Your definition: delta that **supports** momentum — green delta on a green candle, red on red.

This is the base confirmation and the logic is sound. A rising price with buying delta means the
move is being *paid for* — aggressors are crossing the spread to get in. A rising price on selling
delta means something else entirely, and that is §5.4.

`OBSERVED`. It has not been measured directly, and there is a measured result that complicates it,
which is the next section.

---

## 5.3 The delta-thrust result — what it was, and why it does not resolve anything

The first draft presented this as *a genuine conflict in the evidence* between the operator's rule
and a measurement, and then resolved the conflict with a horizon argument. **Both halves of that
have to go.**

- **Your rule (`OBSERVED`):** delta agreeing with momentum is confirmation.
- **The measurement (`MEASURED — NOT ESTABLISHED`, C-022):** a 10-minute delta thrust was followed
  by favourable-exceeds-adverse excursion in **43.9% of firings on NQ (N=187), 45.5% on ES (N=145),
  46.9% on GC (N=143)** — i.e. below 50, which is where "negatively predictive" came from.

### Why it is not an established negative edge

**Every interval includes 50%.** NQ ±7.31 → [36.6, 51.2]; ES ±8.31 → [37.2, 53.8]; GC ±8.36 →
[38.5, 55.3]. That is *before* the same effective-sample correction that finishes off §4.4 — the
same ~10-minute slots, the same 4-hour windows, the same overlapping episodes on the same tapes.

**It is the same paired construction as the value-area fade, and its gap is LARGER on two
products** — NQ +12.2 against +3.4, ES +9.0 against +8.2. The manual billed one of these as its
strongest edge and the other as a problem to be explained away. **They are the same kind of result
at the same strength, and neither is established.**

**It is not reproducible from this repository.** The harness is machine-local and deliberately
uncommitted; `git log -S"delta_thrust"` returns nothing. So whether the trigger required price and
delta to *agree* — which is what would make it a test of your rule at all — **cannot be checked.**
The identification of the measured condition with your condition is unverifiable.

### "Thrust" means p75. It does not mean extreme.

This is the correction most likely to change what you do. The thresholds were **self-calibrated to
each product's own 75th percentile**, and they fired in **19.6% / 15.4% / 17.9% of all slots** —
roughly **one bar in six.** That is the top quartile, not the tail.

The per-product numbers exist and the first draft printed none of them:

| | 10-minute delta threshold (`dr_p75`) |
|---|---|
| **NQ** | 15.9 |
| **ES** | 33.9 |
| **GC** | 6.3 |

**Why this matters more than the demotion.** A reader told "the tail of the distribution" supplies
something like p95 from their own sense of extreme — and then keeps initiating across the whole
p75-to-p95 band, **which is exactly the region where the negative result was measured.** The
paraphrase was not just imprecise; it inverted the rule's coverage.

### And the resolution the first draft adopted does not survive

That resolution — *"agreement confirms, extreme agreement exhausts; the variable is magnitude and
duration"* — rested on the two claims living at **different horizons**: your bar-scale rule versus
a ten-minute measurement. **They do not.** Ten minutes is the *lookback*; the measured **forward
horizon is four hours**, the same as §4.4's. There is no horizon separation to hang the
reconciliation on.

### What you are left with, honestly

| What you see | Reading |
|---|---|
| Delta agrees with price, ordinary magnitude | **Your rule, `OBSERVED`.** Unmeasured, and it is yours. |
| Delta agrees with price, in the **top quartile** sustained over ~10 minutes | **A caution, not a signal.** A measurement pointing below 50 whose interval includes 50. It is a reason not to add, not a reason to fade. |
| Delta disagrees with price | Absorption or divergence — see §5.5 |

**The practical safe version, and it is the only line worth keeping:** *do not initiate into a
large one-way delta run.* That is prudent under the operator's rule, under the measurement, and
under the measurement's failure — which is precisely why it is the one that stays.

---

## 5.4 Momentum plus large volume

Your definition: momentum supported by large volume — **in the number bars, not the large-trade
indicator**. That distinction is yours and it matters; Part 4 §4.5 explains why the large-trade
indicator is the weaker of the two.

Your thresholds, `OBSERVED` and `XAU-only`:

| | 5-minute bar |
|---|---|
| **Large volume** | 1000+ contracts |
| **Big volume** | 500+ |

**There is no ES or NQ equivalent and this manual will not invent one.** Deriving them is cheap —
the bar-volume distribution over available history, checking where 500 and 1000 actually sit for
gold and finding the matching percentiles for the index futures — and it has not been done. Until
it is, applying gold's numbers to ES would be applying an absolute contract count across
instruments with completely different tick sizes and typical bar volumes.

**Interim rule for ES and NQ:** judge volume *relative to the recent bars on the same day*, not
against an absolute number. And remember Part 2 §2.3 — volume alone is not opportunity. **ES's**
16:00 ET closing auction produces the day's largest bar volume at about **a quarter** of a normal
bar's movement per unit of it (half the *open's*). NQ's 16:00 is not even its largest volume bar.

---

## 5.5 Absorption — and the trap next to it

Your definition: momentum **against** delta — green candles on red delta, or the reverse — is
absorption.

The house doctrine says something that sounds like a flat contradiction:

> **Delta divergence is a risk flag, never an entry.** Called "the #1 trap."

Both are in this manual, and the manual is going to resolve them rather than print both and leave
you to guess.

### The discriminator is location

> **Absorption happens at a level. Divergence happens in open air. Only the first one is
> tradeable.**

Price rising on selling delta *at a level someone is defending* is absorption: a seller is sitting
there, filling every buyer, and holding the price. That is a real participant with a real position,
and their success or failure is a tradeable event.

The same picture in the middle of a range, with no level, is just noise in the flow measurement.
There is nobody to be right or wrong. Trading it is trading an artefact.

This resolves the conflict without discarding either statement: your absorption read is correct
*because you look at it at levels*, which the house doctrine's "divergence" case does not assume.

### Reading the outcome

Absorption is a **two-stage** signal and the second stage is where the trade is:

| Stage | What happens | Reading |
|---|---|---|
| 1 | Aggressive flow arrives at a level and price does **not** move | Someone is absorbing. Note it. **No trade yet.** |
| 2a | **HELD** — the level survives, flow gives up | **Reversal.** The defender won. |
| 2b | **BROKEN** — the level fails | **Continuation.** The defender was overrun, and they are now trapped. |

`ASSERTED` — house doctrine, well-argued, not measured.

> **And it cannot be resolved from the system at all.** The field that would carry this verdict,
> `level_outcome`, is **`UNKNOWN` on 100% of stored rows** — 35 GC, 5 ES, 9 NQ — never `HELD`,
> never `BROKEN`. Absorption rows appear in only **34 of 861** GC slots, **4 of 1002** ES and
> **9 of 1015** NQ. So the table above is not merely unmeasured; **the system has never once
> produced the distinction it turns on**, and there is no stored history from which anyone could
> measure it retrospectively.
>
> The whole two-stage read is therefore **yours to make by eye**, on a very small number of
> occasions, with no track record on either branch. Cards 3 and 4 rest entirely on it.

**The discriminator against fake absorption:** volume that *blows through* a level is momentum,
not absorption. Absorption requires that price stayed put while size was consumed. If price moved,
nothing was absorbed. And a defended level that keeps getting refilled is stronger evidence than
one that is hit once.

**The trap, stated as a rule:** stage 1 is not an entry. The single most common way to lose money
with this signal is to enter on seeing absorption and be right about the absorption and wrong about
which way it resolved. Wait for stage 2.

---

## 5.6 Imbalance

Your rule: *confirmations that come at an imbalance level are more powerful.*

`ASSERTED` and one of the cleanest conditional claims in the whole corpus — the same confirmation
event, split by whether an imbalance level is present, is a straightforward test that nobody has
run. It should be near the front of the queue.

It is also consistent with §5.5's resolution: an imbalance level is a *level*, and the whole
argument above is that confirmation at a level is worth more than the same signature in open air.
Two independently-arrived-at pieces of your framework agreeing is a reason to take it seriously,
not a reason to call it measured.

---

## 5.7 The best setup — and how to count it honestly

Your notes name the A+ setup in five words: **Momentum + Large Volume + Delta.**

That is a good setup and there is a specific way to get it wrong.

**Momentum and delta are not fully independent, and delta and SVI are the same measurement twice.**
If you count "delta agrees" plus "SVI agrees" as two confirmations on top of momentum, you have one
dimension wearing two hats and you will size as though you had two.

### The count the first draft printed — and why it was wrong

| Component | Claimed dimension | Vote |
|---|---|---|
| Momentum | "price / displacement" | 1 |
| Large volume | "participation" | 1 |
| Delta (+ SVI + program) | flow | 1 |
| **Total claimed** | | **3 dimensions** |

**Two of those three dimensions do not exist.** The framework this manual claims to be applying has
exactly five votable dimensions — FLOW, BOOK-LIQUIDITY (absorption already inside it), OPTIONS /
GAMMA, LARGE-PRINTS, VOLUME-PROFILE (Part 1 §1.5, C-048). There is no "price / displacement"
dimension and no "participation" dimension. They were invented here, and inventing dimensions is
the exact error the section exists to prevent — committed by the section itself.

### The honest count

**Under the framework as it actually stands, the A+ setup is N = 1 (Flow), observed on one bar.**
Momentum is *price*, which is what the dimensions are being counted **about**, not a vote in the
tally. Large volume is *the size of the bar the flow arrived in* — a property of the same
observation, not an independent read of the market.

That is not a demolition of your setup. Momentum + large volume + delta is a coherent and
recognisable signature and it is your `OBSERVED` A+ read (C-002). What it is not is *three
independent confirmations*, and the difference is a sizing decision.

**To make it genuinely stronger, add a real second dimension:** a book-liquidity read (which is
where absorption-at-a-level lives), an options / gamma read, a large-print cluster, or a
volume-profile position. Any one of those is a second dimension. Another flow panel is not, and
neither is a bigger bar.

### The full stack, in order

1. **Timing** — is this a window where the product actually trades? (Part 2. Gate, not vote.)
2. **Context** — does the day support this kind of trade? (Part 3.)
3. **Positioning** — is price somewhere meaningful relative to value? (Part 4.)
4. **Confirmation** — is it happening now, at a level, on more than one dimension? (This chapter.)
5. **Geometry** — does the stop fit outside the noise with acceptable reward? (Part 8.)

Steps 1 and 5 are gates: fail either and there is no trade regardless of how good 2 to 4 look.
That ordering is deliberate. The two gates are the ones you can check without an opinion, and
they are the two that a trader who wants to be in a trade will skip.

---

## What this chapter does not tell you

- **The C-006 / C-022 conflict is not resolved at all.** The first draft resolved it by horizon;
  the two claims share a horizon, so that resolution is gone and nothing replaces it. The delta
  thrust result is itself `MEASURED — NOT ESTABLISHED`, so what remains is an unmeasured operator
  rule alongside an unestablished measurement, with no way to tell whether they are even about the
  same condition (§5.3).
- **Absorption HELD/BROKEN is worse than unmeasured** — the system has produced the verdict zero
  times, on 100% of rows, so there is nothing to measure retrospectively either. The imbalance
  conditional (§5.6) is genuinely cheap to test and nobody has.
- **No volume thresholds exist for ES or NQ.**
- **The dimension count was wrong here until 2026-08-04**, and it was wrong in the direction of
  over-counting. If you have been sizing off "three dimensions," you have been sizing off one.
- **Nothing here has an outcome measure attached.** Every rule in this chapter is about
  *recognition*. None of them says what happened next, because that has not been measured.
- **The specialists that would show you most of this are dark.** Absorption, delta, SVI,
  large-trades and volume-profile commentary are not being produced. You are reading the underlying
  indicators yourself. See Part 9.
