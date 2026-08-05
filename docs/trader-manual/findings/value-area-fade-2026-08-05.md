# The value-area fade, measured against the day it was taken: 2026-08-05

**This study exists because of an operator ruling**, and the ruling is more important than the
result. Practitioner literature does not say "fade value-area edges". It says fade them **in
balance**, and warns that the same action in trend is one of the more reliable ways to lose money,
because in trend the excursion outside value is the market repricing rather than overreaching. Both
outcomes come from the same visual pattern.

So the danger was never importing a false belief. It was writing a true belief down with its
condition stripped off, because the stripped version fires most often exactly when it is wrong.

The study set out to find the condition. **It did not find one.** What it found instead is a
cleaner and more useful negative, and one structural fact that explains why the fade looks like a
skill when it is not.

---

## The headline

**The value-area fade does not beat a coin-flip entry taken on the same day.**

| | product-days | trades | excess over the day's own random rate | 95% interval |
|---|---|---|---|---|
| **All** | 62 | 355 | **+5.4 points** | **−3.8 to +14.5** |

"Excess" is the fade's win rate minus what a random entry, same side, same barrier, same three-hour
limit, achieved **on that same product on that same day**. Zero means the fade did no better than
throwing a dart at the session.

Per product and side, day-clustered, every interval covers zero:

| product | side | days | trades | excess | 95% interval |
|---|---|---|---|---|---|
| ES | fade long | 11 | 55 | +9.1 | −15.5 to +33.7 |
| ES | fade short | 10 | 30 | +11.7 | −9.9 to +33.4 |
| GC | fade long | 20 | 97 | +10.6 | −8.6 to +29.8 |
| GC | fade short | 24 | 82 | −6.4 | −23.4 to +10.7 |
| NQ | fade long | 10 | 66 | +15.2 | +0.5 to +29.9 |
| NQ | fade short | 8 | 25 | +22.6 | −3.8 to +48.9 |

One cell excludes zero, by half a point, on ten days, out of six. That is not a finding.

---

## The structural fact, which is the part worth keeping

**The fade's win rate tracks the day's own random rate almost exactly.** Split the sample by what a
dart-throw achieved that day on that side:

| the day | trades | product-days | fade won | a dart won | excess |
|---|---|---|---|---|---|
| favoured this side (base 55+) | 88 | 28 | 67.0% | 69.8% | −2.8 |
| was neutral (45 to 55) | 80 | 13 | 53.8% | 49.5% | +4.3 |
| fought this side (base under 45) | 187 | 38 | 29.4% | 25.5% | +3.9 |

29.4 against 25.5. 53.8 against 49.5. 67.0 against 69.8. **The fade is reproducing the direction of
the day, not adding to it.** On a day going your way it wins two thirds of the time and feels like a
method. On a day going against you it wins under a third and feels like bad luck. Neither feeling is
about the value area.

This is the mechanism behind the operator's concern, stated as a measurement. The visual pattern is
identical in both columns. The outcome is set by which column you are in, and the value-area edge
does not tell you which one that is.

---

## The conditional that was supposed to separate them, and did not

The split had to be knowable **at the time of the trade**, not at the close, or it would be a true
conditional that cannot be traded. The chosen split is where the session opened against the prior
day's value area, known at 09:30 ET.

| session opened | product-days | trades | excess | 95% interval |
|---|---|---|---|---|
| ABOVE prior value | 15 | 70 | +9.2 | −8.7 to +27.1 |
| BELOW prior value | 11 | 71 | +7.5 | −15.4 to +30.4 |
| INSIDE prior value | 36 | 214 | +3.1 | −9.1 to +15.4 |

Opening inside prior value is the closest observable proxy for balance, and it is the **weakest**
cell of the three. If the balance-versus-trend condition is real, this split does not capture it.

---

## The one that nearly survived, and the discipline that killed it

Crossings out of prior value are not rare: **about six per regular-hours session** (ES 6.6, GC 5.8,
NQ 6.5, most in one day 19). So "price left value" is not an event, and the obvious question is
whether the *first* departure differs from the seventh.

Raw, it looked like the best result in the sprint. Pooled fade win rate by which crossing of the day
it was: **63.9, 56.9, 47.1, 39.8, 24.4.** Perfectly monotone across five bins, a 40-point spread, and
it survived a time-of-day control (within the morning alone, first crossing 63.3% against 41.6% for
later ones).

**Then the day-character control removed almost all of it.** On excess over the same day's own rate:

| | product-days | trades | excess | 95% interval |
|---|---|---|---|---|
| first crossing | 61 | 61 | +16.2 | +2.7 to +29.7 |
| second or third | 58 | 109 | +5.0 | −6.3 to +16.3 |
| fourth to sixth | 46 | 103 | +0.8 | −10.7 to +12.3 |
| seventh or later | 23 | 82 | +0.3 | −15.3 to +16.0 |

A 26-point raw collapse becomes a 16-point one that is gone by the second bin. Most of what looked
like "late crossings are bad" was "late crossings happen on trending days, and fades lose on
trending days".

What is left is concentrated in one corner, and the corner does not hold up:

| product | side | days | excess |
|---|---|---|---|
| ES | fade long, first crossing | 7 | +38.5 |
| NQ | fade long, first crossing | 8 | +49.1 |
| **GC** | **fade long, first crossing** | **15** | **+19.9 ± 15.0** |

**The product with the most days shows the least effect.** Gold's paired within-day test, early
crossings against late ones on the same day, is 13 better against 6 worse (p ≈ 0.17). The pooled
version of that test looks strong at 26 against 10 (p ≈ 0.012), but it does not decompose: it is
carried by ES and NQ cells holding seven and eight days.

**The chance-survivor count, which should have been computed before the output was read and was
not.** Roughly thirty cells were inspected across this study. Cells holding six to eighteen days
carry standard errors of ten to fifteen points, so a cell must show a twenty to thirty point excess
to look significant. Two such cells among thirty is the expected yield of noise. Recording the order
of operations because getting it backwards is the error, not the conclusion.

---

## What this means for the manual

**The value-area fade enters as `REASONED` and carries no number.** The operator's rule applies
directly: a lean that comes from practitioner knowledge says so plainly and does not get a fake
percentage. This study did not produce a percentage worth attaching, and attaching one anyway would
make an argued belief read as a measured one.

**Its `Voided by:` field is now measured rather than argued**, which is the useful output. The
voiding observation is not "the market is trending", which you can only be sure of afterwards. It is
the day's own behaviour against the side you want: on a day that has been running against your fade,
the fade wins under a third of the time, and the value-area edge gives you no warning of that. The
crossing count is the cheapest real-time proxy available, and it is offered as a proxy, not as a
measurement, because gold refused to confirm it.

**The measured null is registerable and the fade is not.** "The fade does not beat the day" rests on
355 trades over 62 product-days with a clustered interval. "Fade the first crossing" rests on two
cells of seven and eight days.

---

## Method, stated so the approximations are visible

**Value areas** are computed from minute bars, because `volume_profile_snapshots` holds only 11 to
26 days and cannot carry the study. **This is an approximation and it is stated because it must be:**
the value area here is the price band between the 15th and 85th percentile of volume walking price
upward, rather than the classic contiguous band grown outward from the point of control. For a
single-peaked session the two agree closely; for a double distribution the classic method can produce
a narrower band. Volume is assigned to each minute's typical price, `(high + low + close) / 3`,
rounded to the tick. 127 sessions, gate `rth_bars >= 300`.

The point-of-control column was computed and then **abandoned unused**: it fell outside its own value
area on 19% of gold days and 36% of NQ days, which is tick-granularity bucketing noise, one large
minute deciding the modal bucket, not a market property. The percentile edges are cumulative-volume
based and unaffected by it.

**Anchors are crossings**, inside to outside, not every bar spent outside. A trend day that leaves
value once and never returns contributes one anchor; a rotational day that probes six times
contributes six. That is what the trader actually faces. 490 crossings, 387 with complete windows.

**The trade** is: above prior VAH sell, below prior VAL buy, target and stop both at the C-053
regular-hours noise floor (ES 15.50, GC 11.60, NQ 100.25), three-hour limit, resolved by **which
barrier price touched first**. Front-month only, via `research.front_month`. Completeness gate
`n180 >= 170`, which also excludes anchors whose window crosses the exchange break, so anchors after
roughly 14:00 ET are largely absent by construction.

**The baseline** is built to match the anchors exactly: same front-month instrument, same
regular-hours window, same barrier, same three-hour limit, same completeness gate, same first-touch
resolution, sampled every fifteen minutes so each day carries twelve to sixteen of them. Its pooled
values land at ES 44.0, GC 45.5, NQ 44.0 against the independently built ladder's 44.5, 45.7, 43.9,
which is the check that it is measuring the same thing.

**Bands cluster by day** throughout. Crossings on one day share that day's character completely, so
the unit is one product-day, and the interval is the standard error of the mean of daily rates. The
trade-weighted and day-weighted point estimates differ materially: gold's fade short is 39.0
trade-weighted against 46.5 day-weighted.

---

## The four horizons, which is the rest of the step's verify condition

Run after the above, and it does not change the answer. First touch within 180 minutes restricted to
the first N is first touch within N, so the fade side is a pure read; only the baseline was rebuilt
to keep its times. The anchor set is held fixed at the three-hour completeness gate for every
horizon, so the time limit is the only thing changing by construction.

**Resolution, which decides whether a horizon is usable at all:** 57.4% at 30 minutes, 72.1% at one
hour, 84.0% at two, 91.7% at three.

| horizon | product-days | trades | fade win | excess | 95% interval |
|---|---|---|---|---|---|
| 30 min | 35 | 162 | 47.9% | +0.6 | −11.2 to +12.3 |
| 1 hour | 54 | 264 | 50.3% | +4.5 | −5.4 to +14.3 |
| 2 hours | 61 | 325 | 50.9% | +5.6 | −3.7 to +14.9 |
| 3 hours | 62 | 355 | 49.0% | +5.4 | −3.7 to +14.5 |

Split by side, the fade-long column is the only thing in this study that stays positive everywhere:

| horizon | fade long | fade short |
|---|---|---|
| 30 min | +2.0 (−13.1 to 17.1) | +2.3 (−15.1 to 19.8) |
| 1 hour | +8.6 (−3.3 to 20.5) | +3.2 (−10.8 to 17.2) |
| 2 hours | **+11.6 (−0.5 to 23.7)** | +4.2 (−8.2 to 16.7) |
| 3 hours | **+11.4 (−0.4 to 23.1)** | +3.5 (−9.0 to 15.9) |

**Verdict: null at every horizon.** The pre-registered criterion was a monotone trend across the four
horizons in the same direction on both sides. Both sides do rise from 30 minutes to two hours, but
neither is monotone, both dip at three hours, and **the four horizons are not the same sample**: day
counts run 35, 54, 61, 62 because a shorter limit resolves fewer trades, so part of the rise is the
sample filling in rather than the horizon helping.

**What is not excluded, stated once and not repeated as a finding.** Buying below the previous day's
value area, held two to three hours, is the single most persistent non-zero cell in this sprint at
about +11 points against the day. Its lower bound sits just under zero at both horizons, and it is
the same cell C-087 already reports per product at GC +10.6, ES +9.1, NQ +15.2, all covering zero. It
is one hypothesis owed a pre-registration, not a result, and it is on the side that a market falling
22.6% over the sample would flatter.

---

## What is still open on this surface

1. **The classic contiguous value area** would settle whether the percentile approximation matters.
   It changes the anchors, not the method.
2. **A pre-registered test of the fade-long cell at two to three hours**, which is the one thing the
   horizon breakdown did not exclude, and which must be specified before it is run rather than after.
3. **Sample.** Settling any fade cell to plus or minus five points needs 49 to 83 days per cell
   against the 8 to 24 held now, so between 3.4 and 7.6 times the current history. On ES and NQ that
   is bounded by contract life, not by patience: expired contracts are deleted from the history
   plant, so the window cannot be extended backward.
