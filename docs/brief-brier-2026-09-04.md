# Brier score of the mech brief, first run

**Date:** 2026-09-04
**Instrument:** `scripts/score_directives.py`, at `36e32762`
**Subject:** every row of `booksmart_data.staging_mech_directives` carrying a bias and a
`primary_p`, raced against `public.minute_bars`
**Owner of the question:** item 3 of the three-item sequencing in
`tasks/brief-directive-diagnosis-2026-09-04.md` §7, D504

---

## 1. What was measured, and what these numbers cannot say

The brief publishes three named hypotheses with probabilities. Each is a claim about which of two
price levels the tape reaches first. The scorer resolves that race over the following 60 minutes and
scores the published vector with the multiclass Brier score, `sum_k (f_k - o_k)^2` over
`{UP, DOWN, NEITHER}`, then splits it exactly by Murphy into `BS = REL - RES + UNC`. Skill is
`1 - BS/UNC`: zero means the brief is worth exactly the base rate, negative means it is worth less.

Four properties of the output that the tables cannot state about themselves:

- **The forecast mass sums to 0.95, not 1.0, and is not renormalised.** That is what the brief
  publishes (`mech_directive.py:731-733`), so it is what is scored. §5 measures what the residual
  costs.
- **`AMBIGUOUS` and `UNSCORABLE` are excluded and counted, never folded into `NEITHER`.** A minute
  bar whose high and low straddle both levels does not say which came first, and an open horizon is
  not a measurement. Folding either into `NEITHER` would manufacture a resolved outcome.
- **A cell is an exact forecast bin**, keyed on product, bias, conviction, and alternative ordering.
  Every row in a cell carries the identical published vector, so the Murphy identity holds to
  floating point with no binning approximation.
- **Two distances are run and neither is privileged.** T3 is the research bar (GC 9.00, ES 7.50,
  NQ 56.25 points). ATR is one hourly ATR at the moment of the brief. §6 is a warning about the
  second one and should be read before any ATR figure is quoted.

Window: every directive in the staging table. **The table is live and was written to between the two
passes**, so the T3 pass reads 2,421 rows and the ATR pass 2,424; the last `created_at` at the time
of writing is `2026-09-04 16:00:00Z`. Three rows is not a difference that moves any figure here, but
it is the reason two totals appear, and a future run will read a larger table.

**Gates.** 34 arms in `tests/scripts/test_score_directives.py`, 26 mutants applied to the driver and
26 killed, plus 8 applied to `first_touch_race` in
`tests/research/test_episode_outcome_scorer.py` and 8 killed. `ruff check --no-cache` clean.

---

## 2. Headline

**The brief scores worse than its own base rate.** Overall skill is **-0.021** on the T3 bar over
2,309 scored rows. It is negative on three of the four contracts and marginally positive on one.

| group | n | brier | rel | res | unc | skill |
|---|---|---|---|---|---|---|
| ALL | 2309 | 0.6806 | 0.0283 | 0.0151 | 0.6663 | **-0.021** |
| ESU6:CME | 783 | 0.6904 | 0.0301 | 0.0062 | 0.6651 | -0.038 |
| ESU6:CME OVERNIGHT | 528 | 0.6896 | 0.0647 | 0.0070 | 0.6307 | -0.093 |
| ESU6:CME RTH | 255 | 0.6920 | 0.1166 | 0.0149 | 0.5883 | **-0.176** |
| GCQ6:COMEX | 156 | 0.6585 | 0.0216 | 0.0314 | 0.6667 | **+0.012** |
| GCQ6:COMEX OVERNIGHT | 105 | 0.6590 | 0.0397 | 0.0484 | 0.6661 | +0.011 |
| GCQ6:COMEX RTH | 51 | 0.6575 | 0.0411 | 0.0479 | 0.6644 | +0.010 |
| GCZ6:COMEX | 580 | 0.6619 | 0.0173 | 0.0105 | 0.6545 | -0.011 |
| GCZ6:COMEX OVERNIGHT | 390 | 0.6656 | 0.0178 | 0.0103 | 0.6567 | -0.013 |
| GCZ6:COMEX RTH | 190 | 0.6544 | 0.0566 | 0.0443 | 0.6395 | -0.023 |
| NQU6:CME | 790 | 0.6888 | 0.0360 | 0.0059 | 0.6579 | -0.047 |
| NQU6:CME OVERNIGHT | 535 | 0.6897 | 0.0784 | 0.0073 | 0.6196 | **-0.113** |
| NQU6:CME RTH | 255 | 0.6870 | 0.0612 | 0.0079 | 0.6336 | -0.084 |

Read the reliability column against the resolution column, because that is where the diagnosis is.
On ES and NQ, reliability is five to ten times resolution: the brief separates outcomes barely at
all and states probabilities that are well away from what follows. GCQ6 is the one group where
resolution exceeds reliability, which is the shape a forecast needs in order to earn anything, and
its skill is correspondingly the only positive number in the table.

**The magnitudes are small in absolute terms.** A skill of -0.021 is not a catastrophe; it means the
brief is worth about two per cent less than saying nothing. What makes it worth acting on is that it
is negative rather than small: a stated probability that is worse than the base rate is a number a
trader should not be shown, whatever its size.

---

## 3. Where the mass is: the stand-aside cells

Eight cells hold 2,181 of the 2,309 scored rows, and all eight are `NEUTRAL WAIT`. The `observed`
column is the rate at which neither bar was reached, which is what the `NEUTRAL` forecast claims.

| cell | n | forecast | observed | brier |
|---|---|---|---|---|
| NQU6:CME NEUTRAL WAIT LONG | 633 | 0.30 | **0.428** | 0.6880 |
| ESU6:CME NEUTRAL WAIT LONG | 589 | 0.30 | **0.379** | 0.6874 |
| GCZ6:COMEX NEUTRAL WAIT LONG | 423 | 0.30 | 0.253 | 0.6640 |
| ESU6:CME NEUTRAL WAIT SHORT | 162 | 0.30 | 0.340 | 0.6887 |
| NQU6:CME NEUTRAL WAIT SHORT | 118 | 0.30 | 0.314 | 0.6730 |
| GCZ6:COMEX NEUTRAL WAIT SHORT | 107 | 0.30 | 0.262 | 0.6600 |
| GCQ6:COMEX NEUTRAL WAIT LONG | 102 | 0.30 | 0.314 | 0.6614 |
| GCQ6:COMEX NEUTRAL WAIT SHORT | 47 | 0.30 | 0.383 | 0.6484 |

The constant 0.30 is **under-confident on ES and NQ** and roughly right on GC. NQ stands aside and
is right 42.8% of the time while claiming 30%; ES 37.9% against 30%. The direction matters: the
brief is not overstating the case for standing aside, it is understating it, so the number is wrong
in the direction that makes the correct call look weaker than it is. D504 already took that constant
off the stand-aside line; this run says the replacement should be a measured per-product rate rather
than a different constant, and §5 carries that to DE-54.

---

## 4. The directional cells: real resolution, bad calibration

128 rows carry a directional primary. Split from the stand-aside arm, per product:

| group | n | rel | res | skill | P(NEITHER) |
|---|---|---|---|---|---|
| ESU6:CME DIRECTIONAL | 32 | 0.1769 | **0.0943** | -0.164 | 0.250 |
| ESU6:CME STAND-ASIDE | 751 | 0.0238 | 0.0011 | -0.035 | 0.370 |
| GCQ6:COMEX DIRECTIONAL | 7 | 0.3882 | **0.3673** | -0.048 | 0.286 |
| GCQ6:COMEX STAND-ASIDE | 149 | 0.0044 | 0.0149 | +0.014 | 0.336 |
| GCZ6:COMEX DIRECTIONAL | 50 | 0.1045 | **0.0776** | -0.053 | 0.180 |
| GCZ6:COMEX STAND-ASIDE | 530 | 0.0090 | 0.0026 | -0.010 | 0.255 |
| NQU6:CME DIRECTIONAL | 39 | 0.1378 | **0.0649** | -0.135 | 0.385 |
| NQU6:CME STAND-ASIDE | 751 | 0.0307 | 0.0026 | -0.043 | 0.410 |

**Resolution on the directional cells is one to two orders of magnitude above the stand-aside arm on
every product.** Those cells genuinely separate outcomes. Their skill is negative anyway, because
reliability is larger still: the brief knows something and states it at the wrong number.

The conviction ladder is the clearest evidence, aggregated over all directional cells:

| conviction | n | stated | realised | gap |
|---|---|---|---|---|
| WEAK | 92 | 0.409 | 0.250 | -0.159 |
| MODERATE | 30 | 0.578 | 0.433 | -0.145 |
| STRONG | 6 | 0.708 | 0.333 | -0.375 |

WEAK to MODERATE is **correctly ordered**: raising conviction raises the realised rate by 18 points.
That is the ladder doing its job. Both tiers are over-confident by about 15 points. STRONG carries
six rows and says nothing; do not quote its gap.

**So the finding is a calibration finding, not a discrimination finding.** Subtracting roughly 0.15
from the directional probabilities would move these cells from negative to positive skill without
changing a single decision the brief makes about direction. That is a much smaller change than
moving the neutral quantile, and it is the one this run supports.

---

## 5. Deferred-evaluation sweep

The four rows gated on this report. Each one is struck here, or carried forward with its reason.

### DE-52, does the SVI neutral quantile move? **Carried forward, and the case has changed.**

The row's own criterion was *"whether the directional cells' Brier resolution is positive at the
current quantile"*. It is, on all four contracts, and by a wide margin over the stand-aside arm
(§4). By the row's stated test this is a candidate.

**It is nevertheless not the change to make first, and this run is why.** The directional cells lose
to climatology on reliability, not on resolution, and lowering the quantile admits *more* rows into
exactly the arm whose stated numbers are 15 points too high. Fixing the probabilities first is
strictly cheaper, costs no coverage, and would make a later quantile move measurable against a
calibrated baseline rather than against a miscalibrated one.

⚠️ **One thing this run does not settle, and it is the thing the row actually turns on.** These 128
rows are the cells that pass the *current* quantile. Their resolution says nothing about the cells
that a lower quantile would admit, which are by construction the weaker reads. A measurement over
admitted rows cannot bound the behaviour of rows that were never admitted. The honest instrument is
a counterfactual: recompute the SVI classification at a candidate quantile over stored history, then
score the cycles that change classification. That is a new probe, not a re-read of this one.

**Gate, revised:** the directional probabilities recalibrated and one month of tape scored under
them, plus a counterfactual classification pass at a candidate quantile. Not the next run of this
script on its own.

### DE-53, is the 0.05 of unassigned mass intended? **Struck, with a result that inverts the premise.**

| distance | brier as published | renormalised to 1.0 | cost of the residual |
|---|---|---|---|
| T3 | 0.6806 | 0.6812 | **-0.0006** |
| ATR | 0.6958 | 0.6973 | **-0.0014** |

**The residual does not cost anything. It earns 0.0006 to 0.0014 of Brier on both distances.**
Shrinking the vector toward zero moves it closer to the observed one-hot on the two classes that did
not happen, and that gain slightly exceeds the loss on the class that did. It is an accidental
shrinkage, and given how over-confident §4 shows the brief to be, shrinkage is the direction that
helps.

So the question stops being a scoring question. Closing the 0.05 as a rounding artefact would make
the score marginally *worse*, and naming it as a fourth outcome would be naming an outcome that
takes 5% of the mass for reasons unrelated to any market state. **The recommendation is to leave it
and record why**, which is what this row now says. The effect is a thousandth of a Brier point and
is not a reason to keep it on purpose either; it is a reason not to spend a change on it.

### DE-54, restore a measured probability to the stand-aside line? **Carried forward. Half answered.**

The measured P(NEITHER) per product, over every scored row, T3 bar, 60-minute horizon:

| product | n | P(NEITHER), this run | P(NEITHER), the §3.4 probe |
|---|---|---|---|
| ESU6:CME | 783 | 0.365 | 0.435 |
| GCQ6:COMEX | 156 | 0.334 | 0.267 (GC, both contracts) |
| GCZ6:COMEX | 580 | 0.249 | 0.267 (GC, both contracts) |
| NQU6:CME | 790 | 0.409 | 0.515 |

The rates exist and are computable, which is what the row asked for first. **The stability half is
answered in the unwelcome direction.** The §3.4 probe measured the same quantity over a narrower
window (762 rows, starting 2026-08-21) and disagrees by 7 points on ES and 11 on NQ. Some of that is the
different population and some may be real drift; this run cannot separate the two, because it is one
window.

**A rate that moves 10 points between two measurements weeks apart is not safe to publish as a
constant refreshed on a slow cadence.** Two contracts of the same product differ by 8.5 points here
(GCQ6 0.334 against GCZ6 0.249), which is a second reason for caution: a per-product number would
average across contracts that do not agree.

**Gate, unchanged in kind and sharpened:** a second full run at least four weeks after this one, and
the decision rule stated in advance. If the per-product rate moves by more than about 5 points, the
answer to DE-54 is that no publishable constant exists and the stand-aside line stays without a
probability.

### DE-55, may the price trend carry a regime? **Blocked. The gate I wrote cannot be met by this instrument.**

The row's gate reads: *"whether cycles with a directional `trend_1h` and a non-directional flow read
resolve their trend's side first at better than the product's base rate"*.

📏 **`staging_mech_directives` has no `trend_1h` column.** Measured 2026-09-04 against
`information_schema.columns`: 31 columns, none of them the price trend. The nearest proxy is
`rules_fired`, and it is too narrow and too confounded to substitute. `"R6 chop / rotation inside
value"` fires only when the price trend is `None`, which is the *opposite* population to the one the
row wants, and `"R8 suspended (price trend carries the excursion)"` does imply a directional trend
but appears on **8 rows out of 2,421** and only in combination with an overextension.

⚠️ **This is my error and it is worth naming precisely, because it is the failure the
recommendations rule exists to catch.** I wrote that gate in this same session, naming an instrument
as the answer without checking that the instrument carried the field the question turns on. The
recommendation was ratified on the strength of reasoning I claimed to have done.

**Gate, corrected:** persist `trend_1h` on the staging row, which is one column on the write path
item 2 already built, then one further run of this script. Until that column exists there is no
measurement here, and DE-55's prose fix stands alone as the whole of what shipped.

---

## 6. The ATR distance, and why it is a weaker reading rather than a second opinion

| group | n | brier | rel | res | unc | skill |
|---|---|---|---|---|---|---|
| ALL | 766 | 0.6958 | 0.1536 | 0.0389 | 0.5791 | -0.201 |
| ESU6:CME | 254 | 0.6967 | 0.0891 | 0.0258 | 0.6357 | -0.096 |
| GCQ6:COMEX | 38 | 0.6864 | 0.2106 | 0.0325 | 0.5083 | -0.350 |
| GCZ6:COMEX | 213 | 0.6963 | 0.2977 | 0.0216 | 0.4221 | -0.650 |
| NQU6:CME | 261 | 0.6960 | 0.0905 | 0.0135 | 0.6094 | -0.142 |

**The two distances agree on the sign and disagree on everything else**, and the disagreement is not
evidence about the brief.

⚠️ **The ATR pass scores 766 of 2,424 rows, and the 1,658 it drops are not dropped at random.** An
hourly ATR needs about 15 contiguous, well-filled hours of tape before the brief. `public.trades`
and therefore `minute_bars` carry permanent holes, worst overnight, so the rows that survive are the
rows sitting behind unusually complete tape. The skew is visible in the split: ES scores 242 RTH
rows against **12** overnight, NQ 243 against 18, and GCQ6 has **no** overnight rows at all. On the
T3 bar the same products are majority overnight (ES 528 of 783). These are different populations,
so the two skill numbers are not two readings of one thing.

Three of the overnight groups print `unc 0.0000` and `skill n/a`. That is honest and not a bug: on
12, 32 and 18 rows every race resolved the same way, so there is no climatology to beat. The scorer
returns `None` rather than a number, per the guard `skill_score` carries.

**What the ATR pass is still good for** is the direction of the calibration error, which it confirms
independently: at the wider bar, P(NEITHER) reaches 0.488 at its lowest and 0.755 at its highest, against a stated 0.30, so the
stand-aside constant is under-confident by even more. **What it must not be used for** is any
per-product or per-session comparison, and no ATR figure should be quoted without the selection
effect stated beside it.

---

## 7. The registered predictions, as a verdict

Registered before the run, in `tasks/brief-directive-diagnosis-2026-09-04.md:566-568`.

| prediction | verdict | evidence |
|---|---|---|
| ES and NQ WAIT cells have negative skill against climatology | **CONFIRMED** | ES stand-aside -0.035, NQ -0.043; negative on both distances and in both sessions |
| GC's WAIT cells near zero with positive resolution from the alt ordering | **MIXED** | GCQ6 +0.014 with res 0.0149 > rel 0.0044, as predicted. GCZ6 -0.010 with res 0.0026 < rel 0.0090, which is the prediction failing on the larger of the two GC contracts |
| directional cells resolve the named side first at about 28% | **CONFIRMED** | 0.297 over 128 rows |

The GC split is the one to keep in view. The prediction was made about "GC" and the two GC contracts
do not behave alike: GCQ6 has the resolution the prediction claimed and GCZ6 does not, on a sample
3.7 times larger. Treating GC as one product hid that, and DE-54's contract disagreement above is
the same effect.

---

## 8. What this changes

1. **The directional probabilities are about 15 points too high and the ladder ordering them is
   sound.** That is the cheapest available improvement to the brief's score and it costs no
   coverage. It is a change to `mech_directive.py`'s base `p` table, so it is emission-path work and
   comes back to the operator rather than being taken here.
2. **The stand-aside rate is under-confident on ES and NQ and roughly right on GC**, and it is not
   yet stable enough to publish as a number (DE-54).
3. **The neutral quantile stays where it is** for now, on a stronger reason than the one D504
   recorded: the directional arm's problem is calibration, and admitting more rows into a
   miscalibrated arm makes it worse before it makes it better (DE-52).
4. **`trend_1h` should be persisted on the staging row.** It is one column, it unblocks DE-55, and
   nothing else can answer that question.
5. **The residual 0.05 stays** and DE-53 is struck.

Item 3 of the D504 sequencing is complete. This script touches no runtime path, but `scripts/` is
inside the Docker image, so it joins the deploy set held by the operator's ruling of 2026-09-04.

---

## 9. What recalibration would buy, and the correction to section 8

Added the same day, against `e12f85b3`. Section 8 item 1 told the operator to take about 15 points
off the directional probabilities and called it the cheapest available improvement. That is a
finding with no price on it, and it cannot be ruled on as it stands: a recalibration sprint could be
worth a great deal or worth nothing and none of the tables above say which. **This section prices
it, and the price withdraws item 1 as written.**

### The two numbers, and why they bound the question

**Ceiling.** Replace every cell's forecast with that cell's own observed rate. Reliability goes to
zero by construction, and neither resolution nor uncertainty moves, because the cells and the
outcomes are untouched. So the Brier falls to `UNC - RES` and the skill becomes exactly `RES / UNC`.
**No recalibration of any form can beat that**, because recalibration changes the numbers attached
to cells and never changes which rows share a cell. It is fitted on the rows it scores, so it is an
upper bound and not a forecast anybody could have published.

**Leave-one-out.** Each row is forecast from the rest of its own cell, so the fit never sees the
outcome it is scored on. This says whether the ceiling transfers.

**Predicted before running, in `tasks/brief-directive-diagnosis-2026-09-04.md`:** ALL lands near
**+0.023**, so a flawless recalibration still scores about zero and the answer changes from
*recalibrate* to *recalibration is not worth a sprint*. Measured: **+0.023**.

### The table

| group | n | skill as published | ceiling | leave-one-out |
|---|---:|---:|---:|---:|
| ALL | 2315 | -0.022 | **0.023** | **-0.002** |
| ESU6:CME STAND-ASIDE | 754 | -0.035 | 0.002 | -0.003 |
| NQU6:CME STAND-ASIDE | 752 | -0.042 | 0.004 | -0.001 |
| GCZ6:COMEX STAND-ASIDE | 531 | -0.010 | 0.004 | -0.004 |
| GCQ6:COMEX STAND-ASIDE | 149 | 0.014 | 0.022 | -0.004 |
| ESU6:CME DIRECTIONAL | 32 | -0.164 | 0.145 | -0.154 |
| GCZ6:COMEX DIRECTIONAL | 50 | -0.053 | 0.126 | -0.149 |
| NQU6:CME DIRECTIONAL | 40 | -0.146 | 0.103 | -0.067 |
| GCQ6:COMEX DIRECTIONAL | 7 | -0.048 | 0.562 | -1.358 |

### What it says

**Recalibration is worth doing to stop losing, not to start winning.** On the stand-aside arm the
held-out fit takes ES from -0.035 to -0.003 and NQ from -0.042 to -0.001, so it removes roughly nine
tenths of the measured loss and lands the brief level with its own base rate. It does not go past
it: those arms' ceilings are 0.002 and 0.004, which is the resolution simply not being there.

**The directional arm's resolution does not survive holding out a single row.** Section 4 is headed
*real resolution, bad calibration*, and the first half of that heading now has a caveat it did not
have when it was written. Every directional group's held-out skill sits far below its ceiling and
below zero: ES 0.145 against -0.154, GCZ6 0.126 against -0.149, NQ 0.103 against -0.067.

⚠️ **Read that as thin evidence rather than as a refutation, because leave-one-out is structurally
pessimistic here and the smaller the cell the worse it gets.** Removing a row moves its cell's rate
away from the class that actually happened, by about `(1 - p) / (k - 1)` for a cell of `k` rows. On
the 634-row and 591-row stand-aside cells that is about a thousandth and the estimate is honest. On
a 7-row cell it is over a tenth, which is most of what the number is measuring. The directional arm
is 129 rows spread across 20 cells and **12 of those cells hold 5 rows or fewer**, so the correct
statement is not that the directional resolution is fake. It is that 129 rows cannot settle it in
either direction, and the resolution reported in section 4 is what a fit sees when it is allowed to
look at its own answers.

**GCZ6 RTH is the one group whose held-out skill is positive**, 0.040 against a 0.068 ceiling on 191
rows. Nothing else in the table clears zero.

### The correction

1. **Section 8 item 1 is withdrawn as written.** "About 15 points too high" is a direction measured
   on 129 rows over cells that mostly hold single figures. The direction is probably right. The
   magnitude is not measurable on this sample, and shipping a specific subtraction derived from it
   would be fitting the emission path to noise. **Nothing about the directional probabilities should
   change until DE-54's second run has more rows behind it.**
2. **The change actually worth making is the stand-aside constant**, and it is the opposite of what
   item 1 pointed at. It sits on 2,186 rows, which is 94 per cent of everything scored; its
   recalibration is the only one in this report that transfers; and it recovers essentially the whole
   loss. It also moves **up** on two products rather than down: the brief prints 0.30 where NQ
   realises 0.427 and ES 0.379, so a corrected constant makes the brief *more* willing to say stand
   aside, not less.
3. **That change is still gated on DE-54 and is not unblocked by this section.** What is measured
   here is that the fix transfers across rows. What DE-54 asks is whether the constant is stable
   across *time*, and one window cannot answer that whatever is done to it.
4. **The ceiling belongs beside every future score of this brief.** A skill of -0.022 against a
   ceiling of +0.023 says the whole calibration question is worth about four and a half points of
   Brier skill, and no amount of work on the probabilities reaches past it. Improving this brief
   means giving it something new to separate outcomes with, not better numbers on what it already
   separates.
