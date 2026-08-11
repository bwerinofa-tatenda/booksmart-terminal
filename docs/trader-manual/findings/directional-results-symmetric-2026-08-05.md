# Every directional result, re-reported symmetrically: 2026-08-05

Step 5 of the directional sprint. Two jobs. Re-measure the delta thrust as a **trade** rather than a
path shape, because it is the last directional claim still resting on "favourable excursion exceeds
adverse over four hours with no stop". And put every directional result the manual has on one page
in the same units, so they can be compared instead of quoted.

---

## Part 1. The delta thrust, re-measured (C-022 → C-089)

**Why it needed redoing, in the register's own words.** C-022 scores favourable-exceeds-adverse over
a four-hour window. That is a path descriptor, not a trade: there is no stop, so a firing that went
thirty points against you before going thirty-one points your way counts as a win. Its harness is
machine-local and uncommitted, so the trigger definition cannot be checked. And "thrust" means p75,
about one bar in six, not the tail a reader would supply.

**What was rebuilt.** Delta is `ask_volume - bid_volume` per minute bar, available on 279,607 of
292,682 history bars. The thrust is that summed over the trailing ten minutes including the anchor.
Direction is its sign. Enter with the thrust, target and stop both at the C-053 regular-hours noise
floor, three-hour limit, first barrier touched wins. Anchors on a fifteen-minute grid so they match
the baseline exactly, front-month only, complete windows only, full ten-minute lookback required.

**Two things stated because they are approximations, not results.** The firing threshold is each
product's own quantile of `|thrust|` computed over the whole sample, which is in-sample selection;
the fix is a trailing-window threshold and it is a follow-up, not done here. And this does not
reproduce C-022's trigger, which cannot be recovered, so it replaces the question rather than
refuting the answer.

### The chance-survivor expectation, written before the query was run

Nine product-by-quantile cells plus three pooled. At 30 days for ES and NQ and 85 for gold, the
day-clustered standard error runs 8 to 15 points, so a cell needs a 20 to 30 point excess to clear
zero, and roughly 0.5 of nine cells clears by chance. Pre-registered as counting: **the pooled result
clearing zero**, or **the same sign and size on all three products**, or **a monotone rise from p75
to p95**. Anything else is a null however large the largest cell.

### The result

Excess is over a random entry on the **same product on the same day**, same side, same barrier, same
horizon.

| threshold | product-days | trades | thrust win | excess | 95% interval |
|---|---|---|---|---|---|
| p75 | 124 | 554 | 47.4% | **−0.9** | −5.7 to +3.9 |
| p90 | 100 | 221 | 49.1% | **+2.5** | −5.3 to +10.2 |
| p95 | 66 | 114 | 52.8% | **+6.5** | −3.8 to +16.8 |

Per product, every interval covers zero:

| threshold | ES | GC | NQ |
|---|---|---|---|
| p75 | −4.8 (−15.9 to 6.3) | −1.4 (−7.7 to 5.0) | +4.2 (−5.1 to 13.5) |
| p90 | −8.1 (−28.2 to 12.0) | +6.3 (−3.5 to 16.2) | −0.5 (−15.9 to 14.8) |
| p95 | +0.3 (−25.3 to 25.9) | +8.8 (−5.0 to 22.6) | +4.7 (−15.2 to 24.7) |

**Verdict: null.** And the fade of the thrust is its exact mirror at −2.5 (−10.2 to +5.3), printed so
nobody rediscovers it as an edge later.

### One pre-registered criterion was met, and the criterion was badly written

The monotone rise from p75 to p95 is there: −0.9, +2.5, +6.5. I registered that as counting, and it
counts, so it is recorded. **But the criterion was weak and I should not have written it that way.**
The three quantiles are nested subsets of one another, p95 inside p90 inside p75, so monotonicity
across them is far less surprising than across independent bins. And it is one product: gold runs
−1.4, +6.3, +8.8 while ES runs −4.8, −8.1, +0.3 and NQ runs +4.2, −0.5, +4.7. Gold's p95 cell is
+8.8 ± 6.9 on 40 days and covers zero.

So the honest position is: null, with **one thing not excluded**, that very large delta thrusts on
gold specifically carry something. That is a hypothesis with a pre-registration owed, not a finding.
It is recorded here rather than dropped, because dropping a criterion after the data meets it is the
same error as inventing one after the data misses it.

### The direction split, which repeats the structural lesson

| thrust | product-days | trades | raw win rate | excess |
|---|---|---|---|---|
| buy thrust | 116 | 313 | **42.5%** | −1.2 (−7.7 to 5.3) |
| sell thrust | 105 | 241 | **53.0%** | −1.7 (−8.4 to 5.1) |

Raw, the sell thrust looks ten points better than the buy thrust and it would be easy to write that
down as "delta works better short". It is not the thrust. It is the products' own baseline asymmetry,
and it disappears entirely on excess. **This is the same failure as the value-area fade in C-087, on
a different marker**, which is why the day-matched comparator is now a sprint rule rather than a
preference.

---

## Part 2. Every directional result in the same units

Each row is: what was claimed, the point estimate, the honest band, and what would move it. Read the
**bar** column first, because five of these were originally scored against 50% and none of them
should have been.

| result | what it claims | estimate | band | the correct bar | verdict |
|---|---|---|---|---|---|
| **C-086** gold baseline | long side from a random gold moment, drift removed | 46.9% | 44.6 to 49.2, 17 weeks | 50% by construction | **established, and it is a baseline not a lean** |
| **C-087** value-area fade | fading a departure from prior value | +5.4 excess | −3.8 to +14.5, 62 product-days | the same day's own rate | **null** |
| **C-089** delta thrust | entering with a 10-minute delta thrust | −0.9 excess at p75 | −5.7 to +3.9, 124 product-days | the same day's own rate | **null** |
| **C-021** value-area trigger | the built trigger's hit rate | ~53% | coverage at or below its null on all three | its own coverage null | **null, and the source said so** |
| absorption fade, GC | fading absorption | +4.2pp | ±5.3, 347 events | matched on product, hour, direction | **null** |
| sweep fade, GC | fading a sweep | +3.0pp | ±5.4, 341 events | matched on product, hour, direction | **null** |
| absorption fade, NQ | as above | +15.2pp | ±15.5, 40 events | matched | **unmeasured, not absent** |
| absorption fade, ES | as above | +1.6pp | ±24.7, 16 events | matched | **unmeasured, not absent** |
| overnight continuation, ES | New York follows the overnight direction | 56.1% | ±11, 82 days | 51.9% accidental agreement | **null** |
| overnight continuation, GC | as above | 39.0% | ±11, 82 days | 49.3% accidental agreement | **null, and negative** |
| overnight continuation, NQ | as above | 52.6% | ±11, 76 days | 51.6% accidental agreement | **null** |

**Nothing in this table is a directional edge.** One baseline is established. Everything else is a
null or is underpowered, and the two underpowered rows are underpowered by a wide margin: ES
absorption has sixteen events and a band ±24.7 points wide, which would have missed an effect worth
having.

### What each null would need to change

- **C-087, the value-area fade.** 49 to 83 product-days per cell for a ±5 point band, against the 8
  to 24 held now. On ES and NQ that is bounded by contract life rather than by patience, because
  expired contracts are deleted from the history plant.
- **C-089, the delta thrust.** A trailing-window firing threshold instead of the in-sample one, and a
  pre-registered gold-only test at p95 and above.
- **The marker fades on ES and NQ.** Events, not days. Sixteen and ninety-one against gold's four
  hundred and seventy. Nothing else will fix these.
- **Overnight continuation.** This one is answered, not underpowered. The correct baseline is
  accidental agreement, and against it the effect is gone on all three.

### The two mistakes that produced most of this table

**Scoring against 50%.** A symmetric barrier race is not a coin flip. On these products the long side
of a random entry wins 44.0 to 45.5% in regular hours, so a short setup at 55% has found nothing and
a long setup at 46% is not a failure. Five results in the table were originally read against 50%.

**Scoring against a global baseline instead of the day.** A setup that fires more often on trending
days inherits the trend's win rate. C-087 and C-089 both showed double-digit raw effects that vanished
against the day. The comparator has to be a random entry on the same product on the same day.

---

## Part 3. The defect this step was also meant to fix

chapter 8's evidence footer says a random entry "wins about **42%** of the time" and applies that as the
bar to all eight scenarios. **42% is the long side.** The short side of the same race is 55 to 58%.
chapter 8 contains short scenarios, so for those the footer understates the bar by about fifteen points,
which is the largest single mis-statement of evidence left in the manual: it would let a short setup
winning 50% read as an eight-point edge when it is a five-point deficit.

The figure is also stale. It came from the 30-minute floors (ES 17.75, GC 11.80, NQ 119.50) before
C-053 was rebuilt on front-month data. On the current floors the regular-hours long rate is ES 44.0,
GC 45.5, NQ 44.0, cross-checked against an independently built ladder at 44.5, 45.7, 43.9.

**The replacement is not a better number, it is a different comparator.** Fixed in the chapter 8 rework.

---

## Reproducing this

`harness/delta_thrust.sql`, which depends on `research.front_month` and `research.day_base`. Build
`day_base` first via `harness/day_base.sql`. Tables left behind: `research.thrust`.
