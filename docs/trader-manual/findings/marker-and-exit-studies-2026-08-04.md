# Two studies: do the markers work, and does scaling out help. 2026-08-04

Pre-registration for study 1 is in `marker-test-PREREGISTRATION-2026-08-04.md`, written and filed
**before** the query ran. Read it first. This document reports what came back, including the part
where the pre-registration itself turned out to be too optimistic.

---

# Study 1: absorption and sweeps against the random baseline

## Verdict: NULL, and the study cannot be rescued by more analysis

The pre-registration named three conditions that would make me report a null. **All three occurred.**

## What was run

Every absorption and sweep event on ESU6, GCQ6 and NQU6, entered at the close of the **first minute
bar after the event**, traded as a **fade of the aggressor**: the direction fixed in advance because
it is what chapters 6 and 8 already teach. Stop and target both at the measured noise floor for that
product and session. Resolved by **which barrier price touched first** over three hours.

The control is not the published 42% baseline. It is a **matched** baseline: for every event, the
random-entry win rate **for the same product, the same hour of the day, and the same direction**,
computed from 22,668 sampled anchors. This matters: the down-excursion asymmetry from C-055 means a
random short wins more than a random long, so an unmatched comparison would credit the marker for
whichever direction it happened to point.

## The first problem: the sample collapsed

| marker | product | events | after the complete-window filter | kept |
|---|---|---|---|---|
| absorption | ES | 91 | **16** | 18% |
| absorption | GC | 470 | **347** | 74% |
| absorption | NQ | 91 | **40** | 44% |
| sweep | ES | 178 | **20** | 11% |
| sweep | GC | 483 | **341** | 71% |
| sweep | NQ | 121 | **71** | 59% |

**ES lost 82 to 89% of its events**, NQ about half, gold only a quarter. The filter requires an
essentially complete three-hour forward record, and ES/NQ history coverage is worse than gold's. Four
of the six cells are now too small to say anything at all, so **only gold was ever going to answer
this.**

## The result, at face value

| marker | product | n | marker win | matched baseline | lift | 2SE |
|---|---|---|---|---|---|---|
| absorption | GC | 347 | 49.9% | 45.7% | **+4.2pp** | ±5.3 |
| sweep | GC | 341 | 48.4% | 45.4% | **+3.0pp** | ±5.4 |
| absorption | NQ | 40 | 55.0% | 39.8% | +15.2pp | ±15.5 |
| sweep | NQ | 71 | 40.8% | 43.3% | −2.5pp | ±11.8 |
| absorption | ES | 16 | 43.8% | 42.2% | +1.6pp | ±24.7 |
| sweep | ES | 20 | 55.0% | 44.5% | +10.5pp | ±22.2 |

Every lift is **inside its own two-standard-error band.** Nothing here crosses.

## The second problem, and it is the one that settles it

**347 events are not 347 observations.**

| marker | events | distinct trading days | median gap between events | consecutive pairs inside one 3h window |
|---|---|---|---|---|
| absorption GC | 347 | **23** | **8.0 min** | 311 of 346 |
| sweep GC | 341 | **23** | **9.5 min** | 305 of 340 |

The events arrive in bursts. Nine out of ten consecutive pairs fall inside a single three-hour
window, which means they are **watching the same move resolve**, not sampling independent moves. Gold
produced 347 absorption events across **twenty-three days.**

Re-running with the trading day as the unit of observation:

| marker | days | mean daily lift | cluster-robust 2SE | worst day | best day | days positive |
|---|---|---|---|---|---|---|
| absorption GC | 23 | **+2.6pp** | **±10.7** | −65.4 | +66.4 | **14 of 23** |
| sweep GC | 23 | **+2.9pp** | **±9.5** | −44.2 | +54.7 | **13 of 23** |

Day-level results swing from **−65 to +66 percentage points.** Fourteen days out of twenty-three came
out positive, which is what a fair coin does. **The honest error band is roughly twice what I
pre-registered**, because the pre-registration computed power from the raw event count and applied
only a vague warning that clustering would widen it. It widened it by a factor of two.

## What this does and does not say

**It does not say absorption and sweeps are worthless.** It says this dataset cannot tell, and it
cannot tell by a wide margin. A real effect of five percentage points would be invisible here, and
five points is roughly the size of effect that would matter.

**It is consistent with how chapter 6 already teaches these markers**: as readings whose meaning
depends on state and positioning, not as standalone entry signals. A marker that means one thing in
balance and the opposite in a trend **should** measure near zero when you pool both. That is an
explanation, not a defence, and it makes a testable prediction: **split the same events by market
state and the two halves should separate.** With 23 days there is no power to run that split, so it
stays a prediction.

**What the manual must not do** is claim these markers beat the baseline. No chapter does, and none
may start.

**What would make this measurable:** more independent days. At the observed day-to-day variability,
resolving a five-point effect needs on the order of **two hundred trading days** of events, against
the twenty-three we have. That is a recording problem, not an analysis problem.

## Exploratory splits: not findings, recorded so they are not rediscovered as news

All of these are subsets of the same 688 gold trades, so they are not independent tests and none
survives its own error band. They are written down only to say they were looked at.

- **Regular hours looked better than overnight** (absorption +5.4 vs +2.9, sweep +6.4 vs 0.0).
- **Fading a seller looked better than fading a buyer.** Going long after a SELL-aggressor event:
  +5.9pp absorption, +5.0pp sweep. Going short after a BUY-aggressor event: +2.0 and +0.7.
- All four gold sub-cells were positive, which sounds like consistency and is not: they are the same
  data cut four ways.

---

# Study 2: half off at 1R, or all out at 1R?

Section 8.7 said "what is measured: nothing." This measures it.

## What was run

22,668 random entries sampled every five minutes, complete three-hour windows only, both directions,
both sessions. Two rules compared on the same entries:

- **All out at 1R.** Outcome is +1R, −1R, or marked at the three-hour close.
- **Half at 1R, stop to entry, runner targets 2R.** Outcome is −1R if stopped first; otherwise 0.5R
  banked plus a runner worth +1.0R if it reaches 2R, 0 if price comes back to entry, or marked at the
  close.

## Result: the difference is real, tiny, and points the opposite way to the usual advice

Pooled over every long entry: **all out −0.0936R, partial −0.0995R, difference −0.0059R ± 0.0038.**

Scaling out was **slightly worse**, and the difference is statistically distinguishable from zero.
But look at the size. **The gap is under one hundredth of R, against a standard deviation of about
1.0R.** In every one of the twelve product-session-direction cells the gap stayed under 0.05R.

| | | | difference (partial − all out) |
|---|---|---|---|
| ES | RTH | long / short | −0.0101 / +0.0256 |
| ES | outside | long / short | −0.0090 / −0.0163 |
| GC | RTH | long / short | −0.0073 / **+0.0435** |
| GC | outside | long / short | +0.0001 / +0.0187 |
| NQ | RTH | long / short | −0.0112 / +0.0194 |
| NQ | outside | long / short | −0.0068 / +0.0064 |

**Scaling out helped shorts and hurt longs**, in nine of the twelve cells by sign. That is not a fact
about scaling out. It is the down-excursion asymmetry from C-055 showing through: declines travel
further and faster, so a runner catches more of them.

## The finding that actually changes the chapter

**Scaling out did not reduce variance. It increased it, in every single cell.**

| | all out | partial |
|---|---|---|
| ES RTH long | 0.923 | **0.946** |
| GC RTH long | 0.947 | **0.982** |
| GC outside long | 0.962 | **1.007** |
| NQ outside long | 0.967 | **1.003** |

chapter 9.7 currently says scaling out "reduces how much your account moves day to day." **For this
rule, that is false**, and the reason is mechanical rather than statistical.

The variance reduction people expect comes from **reducing exposure before the loss happens.** This
rule does not do that. If price hits the stop first, you are still carrying the full position and you
still lose exactly 1R and the partial never triggered. All the rule changes is the **winning** side,
where a single certain +1R becomes a spread between +0.5R and +1.5R.

> **Corrected 2026-08-05.** The original ended here with "splitting the wins and leaving the losses
> untouched adds variance; it cannot remove any." **That is a non-sequitur and it was wrong.**
> Cutting your wins while leaving your losses alone can perfectly well reduce total variance, by
> pulling the winning outcomes in towards the mean of the whole distribution. The reason it fails
> *here* is specific to this rule: the wins are not **cut**, they are **spread**. A certain +1R
> becomes a range from +0.5R to +1.5R. An outcome that was fixed has become uncertain, and that adds
> dispersion on the only side of the distribution the rule touches. The measured result agrees: the
> table above shows variance rising in **every** cell. The claim is now resting on that measurement
> rather than on the bad argument.

**So the psychological argument for scaling out survives and the statistical one does not.** Banking
something on a winner is easier to live with, and chapter 10 is right that judgement degrades after
losses. But it does not smooth your equity curve, and a chapter that says it does is selling a
benefit the arithmetic does not deliver.

## The runner's odds, once 1R is reached

| | reached 2R | came back to entry |
|---|---|---|
| ES | 36.9% | 39.9% |
| GC | **41.4%** | 39.7% |
| NQ | 36.0% | 38.7% |

After a random entry reaches 1R, the runner reaches 2R about **four times in ten** and gives the
whole move back about **four times in ten.** Close to a coin flip, which is why the two rules land so
close together.

## What to tell the trader

**The choice of exit rule is not where the money is.** The measured gap between two reasonable rules
is under 0.05R per trade. The gap between having an edge and not having one is 8 percentage points of
win rate, worth roughly 0.16R per trade: **an order of magnitude larger.** A trader optimising the
exit rule before establishing an edge is polishing the smallest term in the equation.

Pick one rule, apply it to every trade, and spend the effort on entry selection instead.

---

# Limits on both studies

**One six-month period, one volatility regime.** Gold fell 22.6% across it while ES and NQ rose.

**Costs are assumed zero** (C-057), and no fill history exists to check that. Study 2's differences
are smaller than a single tick on all three products, so **transaction costs alone could reverse its
sign.** Study 1's null is safe from this: costs would only push a marker further below the baseline.

**The marker events come from detectors whose configuration was not audited here.** A null on these
events is a null on these detectors as configured, not on the concept of absorption.

**Every result is a barrier race, not a profit and loss statement**, and 3 to 19% of entries were
still open at three hours.
