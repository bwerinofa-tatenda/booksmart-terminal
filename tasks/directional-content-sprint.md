# Directional content sprint

**Opened:** 2026-08-05
**Why:** The operator's ruling. "I want this manual to also give a directional edge. I want it to be
something someone can read and be able to make long and short trades based on the information in it."
Plus his correction that the manual has been applying a significance bar nothing can clear, and
reporting positive point estimates as "nothing".

**Standing constraint:** this makes the manual encourage more trades than it does today. Per the
operator's own no-shadow-launch rule, that is flagged, and the safety of it rests on every lean
carrying its band and its sizing consequence, not on the lean alone.

---

## Operator ruling 2026-08-05: the condition, not the provenance

Supersedes the register's old admission gate. Binding on every directional statement in the manual.

**The failure being guarded against.** Practitioner knowledge does not say "fade value area edges".
It says fade them **in balance**, and warns that the same action **in trend** is among the more
reliable ways to lose money, because there the excursion outside value is the market repricing, not
overreaching. Both outcomes come from the same picture on the screen. So the danger is not importing
a false belief. It is a true belief written down with its condition stripped off, and the stripped
version is worse than no guidance because it fires most often exactly when it is wrong. Trend days
are when the edge is touched repeatedly and every touch looks like an invitation.

**Rule 1. A lean that cannot be voided is not a lean.** The discipline is not "must be locally
measured". It is "must be stated so you can tell when it is wrong". Every directional statement
carries two things or it does not ship: the market state that switches it **on**, and the
observation that **kills** it. No killer, no entry in the manual.

**Rule 2. A reasoned lean never carries a number.** Absolute, at the level of the no-em-dash rule.
Not a hedged percentage, not a rounded one, not "roughly". Where a lean comes from practitioner
knowledge or from reasoning, it says so plainly in its own words and gets no statistic. The failure
mode this exists to stop is a manual that **reads as measured when it is argued**, and a number is
the cheapest way to sound rigorous without being it.

**Rule 3. Scope.** Value area was an example, not the subject. Every valid route to a direction or
an entry belongs in the manual, each with its state and its killer.

**Consequence for structure.** The directional chapter is organised by market condition, which the
operator approved. That is now structural rather than stylistic: built as balance, trend, transition,
a reader cannot reach a lean without first having answered the state question. The condition stops
being a warning attached to a rule and becomes the address of the rule.

---

## What is already established, and what it changes

**Confirmed 2026-08-05.** The marker study used a correctly matched baseline (45.7% / 45.4%), not
50%, so that null was NOT mis-specified. My claim that it was is withdrawn. But the value-area and
delta-thrust claims use "favourable exceeds adverse over 4h", whose correct null IS 50%, and there
the reporting was asymmetric: a positive result got the full clustering correction and a negative one
was reported as "below 50" without it.

**The reporting defect, which is real and costs nothing to fix.** Positive point estimates exist and
are being described as absence:

| result | best estimate | naive band | clustered band |
|---|---|---|---|
| value-area fade, GC | 57.5% vs 50% | +/- 5.8, excludes 50 | +/- 18, includes 50 |
| absorption, GC | +4.2pp vs matched | +/- 5.3 | +/- 10.7 |
| sweep, GC | +3.0pp vs matched | +/- 5.4 | +/- 9.5 |

**The new measurement, run first because everything else depends on it.** The path asymmetry:

| product | dn/up, weeks that FELL | dn/up, weeks that ROSE | weeks dn bigger |
|---|---|---|---|
| ES | 1.246 | 0.976 | 5 of 7 |
| GC | 1.261 | 0.998 | 8 of 10 |
| NQ | 1.356 | **1.103** | **7 of 7** |

Drift explains ES and gold's *magnitude*. It does not explain NQ, and it does not explain gold's
*frequency*: a random long's favourable excursion beat its adverse only **44.2%** of the time in
rising weeks, identical to falling weeks. Gold rises through a minority of large upward excursions
while spending most of its time travelling further down.

**The catch, and it is the same catch that demoted the value-area claim.** "Favourable exceeds
adverse" ignores which came FIRST and assumes no stop. It is a path-shape descriptor, not a trading
result. Resolving it needs first touch with a real stop at the real horizon.

---

## Plan

1. **Build the first-touch resolver.** Front-month anchors, complete 3h windows, sampled at 30-minute
   spacing to cut overlap. For each: which barrier is touched first, target and stop both set at the
   product and session noise floor from C-053. Long and short scored separately.
   *Verify:* a symmetric random walk control returns roughly 50/50; the totals reconcile with
   `research.forward_paths` on the unambiguous cases (up only, or down only).

2. **Answer the long/short question properly.** Win rate by side, per product, with session-clustered
   bootstrap bands and week-level counts, conditioned on the direction of the containing week so
   drift is visibly separated.
   *Verify:* the drift decomposition is reported, not assumed away.

3. **Re-run the value-area fade at the manual's horizon with a stop.** Value areas computed from
   minute bars (the `volume_profile_snapshots` table holds only 11 to 26 days and cannot carry it).
   State the approximation.
   *Verify:* report at 30m, 1h, 2h and 3h, not only 4h, and against 50% with both bands.

4. **Rebuild the evidence taxonomy on two axes, not one.** The old single ladder mixed up where a
   claim came from with how confident it is, which is what let a conditional truth ship without its
   condition. Replace with:
   - **Axis A, provenance.** `MEASURED` carries a point estimate, a clustered band and a sample
     count. `REASONED` carries practitioner knowledge or logic and **never carries a number**.
     A statement is one or the other. It is never both, and a REASONED lean is not upgraded by
     finding a number that agrees with it.
   - **Axis B, condition.** Every entry names the state that switches it on and the observation that
     voids it. Entries failing this are cut, not softened.
   *Verify:* grep the finished chapter for a percentage within a REASONED block; expect zero hits.

5. **Re-report the existing directional results symmetrically.** Every one gets point estimate, naive
   band, clustered band, and what would move it. The delta thrust gets the same clustering treatment
   the value-area fade got, instead of "below 50 on all three".

6. **Write the directional chapter, organised by market condition.** Balance, trend, transition. Each
   state gets its long routes and its short routes, each route with entry, stop, horizon, what must
   agree, and what voids it. Scope is every valid route, not only the measured ones: the measured
   ones carry their bands, the reasoned ones carry no number and say plainly that they are reasoned.

7. **Split Part 10.** Sections 10.3 to 10.8 are a tool tour and move to a user-manual seed. What
   stays is tool-agnostic: how much weight machine information deserves, when to distrust it, and the
   session routine. Approved by the operator 2026-08-05.

---

## Rules for this sprint

- **No lean ships without its band.** A point estimate printed alone is the defect this sprint exists
  to fix, and printing one would recreate it in the opposite direction.
- **Drift is separated before any directional claim is made.** The weekly conditioning above is the
  minimum, and it already killed two thirds of the raw asymmetry.
- **First touch, with a stop, at 30 minutes to 3 hours.** Any result on "favourable exceeds adverse
  over 4 hours with no stop" is a path descriptor and is labelled as one.
- **Count weeks, not anchors.** 100,000 overlapping anchors are 7 to 10 independent weeks.
- **Never remove drift with a binary rose/fell split.** It treats a +0.4% week and a +3.2% week as
  the same condition, and on a wide barrier it does the opposite of what it claims: selecting weeks
  that travelled far up biases wide up-barriers upward, and the bias grows with the barrier. Use the
  week-level regression and read the intercept at zero return. This cost one confirmed claim on
  2026-08-05, recorded below.
- **Score a setup against the day it was taken, not against a global baseline.** A setup that fires
  more often on trending days inherits the trend's win rate and reads as skill. The comparator is a
  random entry on the *same product on the same day*, same side, same barrier, same horizon, same
  completeness gate, and the matched baseline is checked against an independently built one before
  it is trusted. Added 2026-08-05: this turned a 26-point monotone result into nothing.
- **Compute the chance-survivor expectation before reading the output, not after.** Count the cells
  the query will produce, take each cell's standard error from its day count, and write down how
  large a cell has to be to mean anything and how many that size noise will hand you. Doing this
  afterwards is rationalising. Violated on 2026-08-05 in step 3, recorded rather than fixed quietly.

---

## Results, steps 1 and 2 (complete)

**Method.** Front-month anchors every 30 clock minutes, complete 3h forward windows (n180 >= 170),
target and stop both at the product and session C-053 noise floor, first barrier touched wins.
Gold covers two contracts: GCQ6 from `research.forward_paths`, and GCM6 built directly from minute
bars as an out-of-sample replication over a separate nine-week period.

**Three things I got wrong and corrected in-flight, all in the same direction: a control that was
not controlling.**

1. **The binary drift split.** It reported gold at 44.5% long in rising weeks against 44.8% in
   falling ones, and I read that as drift-independent. GCM6 refused to replicate it: 47.5% against
   GCQ6's 44.7%, with weekly long rates tracking weekly returns almost monotonically (56.3% in a
   +3.10% week, 34.5% in a -1.41% week). The split was too coarse. Replaced by regression.
2. **A pooled-contract barrier scan.** The 2x-stop control returned 77.8% long, which is impossible.
   The view had dropped the instrument column, so the scan saw GCM6 and GCQ6 bars together and a
   deferred contract's contango premium tripped the up barrier almost every time. Fixed: 44.6%.
3. **The barrier-width crossover.** Predicted from the excursion shape, apparently confirmed
   (49.4 -> 50.2 -> 51.7 -> 57.8 as the barrier widened), then **refuted** once the drift adjustment
   was done by regression instead of by subset. Flat at 46 to 47 across every width with enough
   weeks. The confirmation was an artefact of my own conditioning.

**What survives.** Drift-adjusted long rate, intercept of the weekly long rate on the weekly return
read at zero, exact t multiplier per cell:

| product | barrier | weeks | long % at zero drift | 95% interval | verdict |
|---|---|---|---|---|---|
| GC | 1x floor | 17 | 46.9 | 44.6 to 49.2 | short favoured |
| GC | 2x | 17 | 45.8 | 42.5 to 49.0 | short favoured |
| GC | 3x | 15 | 46.1 | 42.2 to 50.1 | covers 50 |
| ES | 1x to 3x | 5 | ~45 | covers 50 at every width | cannot say |
| NQ | 1x to 3x | 4 to 7 | ~43 | covers 50 at every width | cannot say |

Drift explains 40% of gold's week-to-week variation in the long rate, 32% of ES's, 19% of NQ's.
Resolution inside 3h: 94% at 1x, 60% at 2x, 32% at 3x, so only 1x and 2x describe a real trade.

**The shape behind it,** and the reason mean excursion and first touch disagree. In weeks that rose,
gold's 3h excursion is further **down** at the median (16.0 against 15.4) and further **up** at p75
and p90 (30.6 against 28.9, 50.8 against 44.6). Gold rises in fewer, larger moves and falls in more
numerous, moderate ones. Speed is not the mechanism: among anchors touching both barriers, median
time to the up barrier is 48.0 minutes against 49.0 down, and down arrives first 49.8% of the time.

**How it may be used.** As a **baseline recalibration only**. It changes the bar a gold signal must
clear and it authorises no trade on its own, because it has no trigger and therefore, under the
operator ruling above, no voiding condition. ES and NQ get no directional baseline at this sample.

**Tables left behind:** `research.ft_ls`, `research.ft_gcm6`, `research.wk_ret`, `research.wk_ls`,
`research.ladder`, `research.ladder_long`, `research.ladder_wk`.

---

## Results, step 3: the value-area fade (complete, and it is a null)

Full write-up in `docs/trader-manual/findings/value-area-fade-2026-08-05.md`. Registered as **C-087**
(the measured null) and **C-088** (the lean, `REASONED`, carrying no number).

**The headline.** The fade does not beat a coin-flip entry taken on the same day: excess **+5.4
points (−3.8 to +14.5)** over 62 product-days and 355 trades. Every per-product and per-side cell
covers zero. The balance proxy, sessions opening inside prior value, is the weakest of the three
opening states at +3.1 (−9.1 to +15.4).

**The structural fact, which is worth more than the null.** The fade's win rate tracks the day's own
random rate: 67.0% against a dart's 69.8% on days that favoured the side, 53.8 against 49.5 on
neutral days, 29.4 against 25.5 on days that fought it. **The fade reproduces the direction of the
day rather than adding to it**, and the visual pattern is identical in all three rows. That is the
operator's balance-versus-trend concern as a measurement, and it is why C-088 keeps its condition.

**The fourth control that was not controlling, and this one is the sprint's most instructive.** The
crossing ordinal looked like the best result here: raw pooled fade win rate by which departure of the
day it was ran **63.9 / 56.9 / 47.1 / 39.8 / 24.4**, monotone across five bins, a 40-point spread,
and it survived a time-of-day control (first crossing in the morning 63.3% against 41.6% for later
morning ones). Against each day's own matched rate it collapses to **+16.2 / +5.0 / +0.8 / +0.3** and
is gone by the second bin. What remains sits in ES and NQ cells of seven and eight days, while gold,
holding fifteen days on the same cell, gives +19.9 ± 15.0 and a paired within-day test of 13 to 6
(p ≈ 0.17). The pooled paired test looks strong at 26 to 10 (p ≈ 0.012) and does not decompose.

Two earlier faults recurred and were caught: `research.ladder` is a sampled table at ~9 RTH anchors
per day, so an `n_base >= 30` gate silently emptied the first control join and returned four blank
result sets rather than an error. The replacement baseline was rebuilt to match the anchors exactly
and checked against the ladder before use: pooled ES 44.0 / GC 45.5 / NQ 44.0 against 44.5 / 45.7 /
43.9.

**Not run, and the step's own verify condition is therefore not fully met:** the 30-minute, one-hour
and two-hour horizons. Everything above is the three-hour result. They are a read off
`research.va_fade` and do not need a rebuild.

**Tables left behind:** `research.value_areas`, `research.va_fade`, `research.va_ord`,
`research.day_base`, view `research.va_x`.

---

## Results, steps 5 and 6 (complete)

Full write-up in `docs/trader-manual/findings/directional-results-symmetric-2026-08-05.md`.
Registered as **C-089** (the re-measured delta thrust), **C-090** (the Part 7 footer defect),
**C-091** (the three new scenarios), **C-092** (state decides whether a pattern helps or hurts),
**C-093** (the day-matched comparator as the manual's evidence standard).

**Step 5.** The delta thrust was the last directional claim resting on a path descriptor. Rebuilt as
a trade and scored against the day: excess **-0.9 (-5.7 to +3.9)** at p75 over 554 trades, every
per-product cell covering zero, the fade its exact mirror. C-022 stands as the record of the older
measurement and now points at C-089 for anything a trader would act on.

**The direction split repeated C-087's lesson on a different marker**, which is why the day-matched
comparator became a sprint rule rather than a preference: raw win rates of 42.5% for a buy thrust
against 53.0% for a sell thrust read as "delta works better short" and are entirely the products'
baseline asymmetry, since the excesses are -1.2 and -1.7.

**Reported against myself: one pre-registered criterion was met and the criterion was badly written.**
A monotone rise from p75 to p95 was registered in advance as counting, and it is there (-0.9, +2.5,
+6.5). But the three quantiles are nested subsets of one another, so monotonicity across them means
far less than across independent bins, and it is gold alone. Recorded rather than dropped, because
dropping a criterion once the data meets it is the same error as inventing one after it misses.

All eleven directional results are now on one page in the same units with the correct bar for each.
**Nothing in that table is an edge.** One baseline is established, the rest are nulls or underpowered,
and two of the underpowered rows carry bands wide enough to have missed an effect worth having.

**Step 6.** Part 7 reworked rather than replaced, per the operator's direction. Three changes.

1. **Every scenario now states its side**, long and short written out separately where a pattern works
   from both edges. That was the omission that made the chapter unusable for its stated purpose.
2. **The chapter is grouped by state**, with Sections A and B each opening with a state test that
   voids every card underneath it. That section-level test does more work than any individual
   invalidation, and it is C-092.
3. **Three trend-continuation scenarios added** (9 the open drive, 10 the failed fade, 11 value moving
   day to day), closing a lopsidedness the chapter had flagged against itself. Numbering of 1 to 8 is
   unchanged so existing cross-references still resolve.

The evidence footer was rewritten on both axes and the C-090 defect fixed in both places it appeared,
Part 7 and Part 8.4. Part 8.4 now prints both sides and the day-to-day spread of the bar, which is
the vivid form of the argument: on gold's better days a coin flip won a long about four times in
five, on its worse days about one in six.

**Register gap recorded, not matched:** scenarios 1 to 8 were never individually registered and still
are not. They are covered only by the chapter footer declaring the set convention, which is weaker
than this register's own rule requires. It predates this sprint.

**Verify condition for step 4, checked here:** zero percentages appear inside a REASONED block in
Part 7. Every number in the chapter sits in the evidence footer or in scenario 8's measured timing
figures.

**Tables left behind:** `research.thrust`.

---

## Still open on this sprint

1. **DONE.** The horizon breakdown for the value-area fade. Excess +0.6 at 30 minutes, +4.5 at one
   hour, +5.6 at two, +5.4 at three, every interval covering zero, so step 3's verify condition is
   met and the answer is unchanged. Harness at `findings/harness/va_fade_horizons.sql`.
   **One cell is not excluded and owes a pre-registration:** the fade-LONG side at two to three hours
   holds about +11 points against the day with a lower bound just under zero, the most persistent
   non-zero result in this sprint. It is on the side a market that fell 22.6% would flatter.
2. **A trailing-window firing threshold for the delta thrust**, replacing the in-sample quantile.
3. **A pre-registered gold-only test of the thrust at p95 and above**, which is the one thing C-089
   does not exclude.
4. **The state split on the Part 7 markers**, which is the measurement that would actually settle the
   chapter and which needs more days than the history plant can hold on ES and NQ.
