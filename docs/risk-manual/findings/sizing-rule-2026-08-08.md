# The v2 sizing rule, scored

**Date:** 2026-08-08. **Script:** `harness/rule_sim.py`. **Claims:** RM-033 to RM-036.

> **Revised the same day, after review.** The first version of this document described the rule with
> its third clause left out, because the operator's worked example left it out. Review found that
> the clause binds from the second trade of day one, and the operator ruled that all three clauses
> bind. The tables in sections 1, 2 and 3 always applied it and did not move. Section 4 and the
> paragraph on the second trade did move, and both are restated below.

```
python rule_sim.py
```

Runs in about two minutes and needs no database. The six input files are committed beside the
script, because the history plant deletes expired contracts and the measurements behind them cannot
be rebuilt after the contract has gone.

---

## What this document is, and what it is not

**This is not a hypothesis test and it carries no pre-registration.** The operator set the sizing
rule on 2026-08-08 from the account terms. This document scores that rule. It does not choose it.

That distinction is the ruling in chapter 0 of the manual: the size comes from the account terms,
and a simulation holds a veto and nothing else. A veto is a real power. Section 3 below could have
found that the rule dies at the operator's own assumed skill, and it does not.

**Two of the four sections need no simulation at all.** Section 1 is a direct measurement on real
losing trades. Section 4 samples measured distributions without modelling a career. Only sections 2
and 3 assume a win rate and a payoff, and those two sections carry the **simulated** label.

---

## The rule

> The first position of the day risks **two fifths of the daily loss limit**.
>
> Every position after that risks **70 percent of the headroom left today**.
>
> No position ever risks more than **one fifth of the distance to the floor**.
>
> Headroom left today is the daily loss limit, minus every closed loss at its real size, minus every
> open position at its stop.
>
> **Three trades a day. Taken, not lost.**

On FundingPips 2-Step Pro, where the daily limit is 3 percent and the maximum loss limit is 6
percent and static, the opener works out at 1.20 percent of the day's opening balance. Part B of the
manual carries that arithmetic. Nothing in this document depends on it, because every figure here is
expressed as a fraction of the limit.

**One consequence the operator should see in print, and it is not the one his worked example
suggests.** Seventy percent of the headroom left after a full first loss is 0.42 of the limit, and
the opener is 0.40, so on the first two clauses alone the second trade of a losing day would be
slightly larger than the first. **The third clause stops that, and it stops it immediately.** At the
starting balance, a fifth of the distance to the floor and two fifths of the daily limit are the
same number, because the plan sets the maximum limit at exactly twice the daily one. So the floor
clause is already touching the opener before a single trade is taken, and from the second trade of
day one it is the clause that decides the size.

A losing day at a fresh account therefore runs like this. Every figure is a fraction of the daily
limit.

| trade | 70 percent of what is left | a fifth of the distance to the floor | the opener | what binds | size |
|---|---|---|---|---|---|
| 1 | 0.700 | **0.400** | **0.400** | the opener and the floor, equally | **0.400** |
| 2 | 0.420 | **0.320** | - | **the floor** | **0.320** |
| 3 | 0.196 | 0.256 | - | **70 percent** | **0.196** |

**A different clause binds on each of the three trades.** That is worth saying plainly, because a
reader who learns the rule as "70 percent of what is left" will predict the wrong size on two trades
out of three.

**Three full losses cost 91.60 percent of the daily limit.** Without the floor clause the same day
costs 94.60 percent. The operator ruled on 2026-08-08 that all three clauses bind, and that the
distance to the floor is measured after an open position is reserved at its stop.

---

## 1. Stops of absorption. Measured, and the most important table here

**The idea.** A position sized at one Nth of the remaining budget can travel N stop distances
against you before the budget is gone. Call N the position's **stops of absorption**. It is the
reciprocal of the fraction, so a rule that risks 70 percent of what is left buys 1.43 stops, and a
rule that risks two fifths of the limit buys 2.50.

**Why this matters more than anything else in the document.** The account does not close on your
loss. It closes on the deepest price the position ever printed, and that is past the stop on every
losing trade. So the question is never "can I afford this loss". It is "how far past the stop can
price go before the day is gone", and that question has a measured answer.

Percentage of **losing** trades whose equity trough travels past each divisor.

| stops of absorption | what carries it | ES | GC | NQ |
|---|---|---|---|---|
| 15.00 | v1's flat 0.20 percent | 0.00% | 0.00% | 0.00% |
| **2.50** | **the opener under the rule** | **0.00%** | **0.40%** | **0.00%** |
| 2.00 | a 50 percent decay, for comparison | 2.33% | 0.80% | 0.00% |
| **1.88** | **trade two, the floor clause binding** | **2.79%** | **1.07%** | **0.00%** |
| **1.43** | **trade three, the 70 percent clause** | **9.30%** | **7.06%** | **5.48%** |
| 1.09 | three positions open at once | 40.47% | 47.54% | 43.38% |

**Sample:** ES 215 losing trades, GC 751, NQ 219. Drawn from `research.mae` and described in
`adverse-excursion-2026-08-07.md`, which holds the method and the limits.

**Six things this table says.**

**The opener is safe on the two index products and carries a tail on gold.** Nothing in 215 ES
trades or 219 NQ trades travelled 2.5 stops. Three gold trades in 751 did, which is one loser in
250. Gold's worst was 4.05 stops, and no sizing rule derived from a median survives that. Only a
small enough absolute size does.

**The divisor moves the answer far faster than it looks.** Going from 2.50 stops to 1.43 multiplies
the gold figure by about eighteen and takes ES from nothing at all to nearly one loser in ten. A
divisor is not a linear dial.

**The floor clause buys most of the way back, and this is what it is for.** Trade two under the rule
sits at 1.88 stops rather than at the 1.43 the 70 percent clause alone would have given it. On gold
that is 1.07 percent of losing trades instead of 7.06, and on NQ it is nothing at all instead of
5.48. The clause the operator added last does more work on the second trade of the day than either
of the other two.

**ES is the dangerous product in the body of the distribution and gold is dangerous only in the
extreme.** At 1.43 stops ES is the worst of the three. At 2.50 stops ES is clean and gold is not.
These are different risks and a trader who knows only one of them will be surprised by the other.

**v1's size was outside the observed range entirely.** At 15 stops of absorption nothing in the
1,185 losing trades came close. That is why v1 was safe, and it is also why v1 was too small to reach
a target.

**Three positions open at once is not a variation on the rule. It is a different rule.** At 1.09
stops the day ends on about four losing trades in ten on ES and about five in ten on gold. Section 4
and
`concurrent-positions-2026-08-08.md` carry that case.

---

## 2. Pass probability. Simulated, and a stop sign

**Read the label first.** A model produced these numbers, and its two most important inputs are the
win rate and the payoff. **Nobody measured either one on this system.** The operator states 60 to 70
percent and 2R as targets from experience. The 40 and 50 percent columns are in the table so that a
reader can price being wrong, and they are the columns to read if you do not know.

Both phases must pass, so every figure is the product of two phase probabilities. The breach rate of
a single phase is in brackets.

**ES**

| payoff | 40% win | 50% | **60%** | 70% |
|---|---|---|---|---|
| 1.5R | 16.5 (13.1) | 79.4 (10.9) | 90.7 (4.8) | 96.3 (1.9) |
| **2.0R** | 63.7 (15.2) | 85.4 (7.7) | **93.0 (3.6)** | 97.1 (1.5) |
| 2.5R | 79.2 (11.0) | 89.4 (5.4) | 95.2 (2.5) | 98.0 (1.0) |

**GC**

| payoff | 40% win | 50% | **60%** | 70% |
|---|---|---|---|---|
| 1.5R | 17.0 (10.8) | 82.1 (9.3) | 91.9 (4.2) | 96.4 (1.8) |
| **2.0R** | 67.3 (12.8) | 87.3 (6.4) | **93.9 (3.1)** | 97.1 (1.5) |
| 2.5R | 82.5 (9.0) | 91.1 (4.5) | 95.7 (2.1) | 98.1 (1.0) |

**NQ**

| payoff | 40% win | 50% | **60%** | 70% |
|---|---|---|---|---|
| 1.5R | 18.4 (6.5) | 89.8 (5.3) | 95.6 (2.2) | 98.5 (0.8) |
| **2.0R** | 75.5 (7.5) | 92.7 (3.7) | **96.9 (1.6)** | 98.7 (0.7) |
| 2.5R | 89.1 (5.6) | 94.7 (2.7) | 97.7 (1.2) | 99.1 (0.5) |

**The 40 percent and 1.5R cell is exactly breakeven and it should be read that way.** At a 1.5R
payoff a 40 percent win rate earns nothing per trade before costs. The 17 percent in that cell is
what a rule with no edge at all scores against these barriers, and it is the honest floor of the
whole table. Every other cell in the grid assumes some edge.

**Below a 50 percent win rate the payoff matters more than the win rate. Above it, the reverse.**
Compare the 40 percent column, which runs from 17 to 82 as the payoff moves, against the 70 percent
column, which runs from 96 to 98. A trader who cannot raise his win rate can still change his
account by widening his target, and a trader already at 70 percent gains almost nothing by doing so.

**The three products differ by more than the noise.** NQ scores three to six points above ES
everywhere, and the reason is section 1: ES has the fattest body in its draw distribution. At the
operator's assumed skill the spread is 93.0 to 96.9.

**About one evaluation in sixteen ends on a breach at the operator's assumed skill on gold.** A 3.1
percent single-phase breach, applied across two phases, is 6.1 percent. That is the honest cost line
of this rule and it should not be softened. It is not a trading loss. It is the account closing.

---

## 3. What the decay is worth, and why v1 got this wrong

**v1's simulation ran a constant fraction of equity.** Its own limits section said so, in these
words: the script runs a constant fraction, the manual's rule is not constant, and no table there
scores the rule the reader is given. That limit was not a footnote. It was hiding the answer.

Same rule, same products, at a 60 percent win rate and a 2R payoff. Pass for both phases, with the
single-phase breach rate in brackets.

| what is modelled | ES | GC | NQ |
|---|---|---|---|
| no decay, a flat opener-sized position every trade | 78.3 (11.6) | 77.5 (11.9) | 79.0 (11.1) |
| **the rule, 70 percent of what is left** | **93.0 (3.6)** | **93.9 (3.1)** | **96.9 (1.6)** |
| the same rule at 50 percent | 97.1 (1.4) | 97.5 (1.2) | 100.0 (0.0) |

**The decay is worth about fifteen points of pass probability and it divides the breach rate by
between three and seven.** That is the whole gap between a size that looks reckless and the same
opening size with a rule attached to it.

**Why the decay does so much.** A flat fraction lets three full-sized losses spend far more than the
daily limit allows, so the third one breaches. Under the rule a three-loss day costs 91.60 percent
of the limit by construction and never reaches it. The rule does not make any single
position safer. It makes the *sequence* of positions fit inside the barrier.

**So v1's headline objection to a large size does not survive.** v1 scored a flat 1.00 percent at
10.8 percent pass and used that to argue the reader down to 0.20 percent. The flat model was wrong
about the rule and the 40 percent win rate was the floor of a sweep rather than a target. Neither
error was hidden. Both were declared in v1's own limits section and neither was acted on.

**The 50 percent row is the road not taken, and it is cheaper.** Halving instead of taking 70
percent costs nothing in this table and buys back 4.1 points of pass on ES, 3.6 on gold and 3.1 on
NQ, along with most of the breach rate. The operator heard this and chose 70 percent, because the larger later positions are what let
a bad day be recovered. That is a real trade and the manual prints the price.

**Read the NQ figure of 100.0 as "no failures in 50,000 paths", not as certainty.** A simulation
cannot produce a probability of one. The true figure is above 99.9 percent and this model cannot
resolve it further.

---

## 3b. What the ramp is worth, added 2026-08-09 for chapter 11

**The floor clause can be removed and the rest of the rule left intact.** Section 3 above deletes the
decay. This one deletes the third clause, which is the risk ramp, and it was not run until chapter 11
(The risk ramp) asked the question at the campaign level rather than inside one day.

Same configuration as section 3: a 60 percent win rate, a 2R payoff, pass for both phases, with the
single-phase breach rate in brackets.

| what is modelled | ES | GC | NQ |
|---|---|---|---|
| **the rule, all three clauses** | **93.0 (3.6)** | **93.9 (3.1)** | **96.9 (1.6)** |
| the rule with no floor clause, so no ramp | 71.5 (15.5) | 73.1 (14.5) | 76.0 (12.8) |
| no ramp and no decay, both controls at once | 65.9 (18.8) | 65.7 (19.0) | 66.0 (18.8) |
| **what the ramp is worth** | **21.5 points** | **20.8 points** | **20.9 points** |

**The ramp is worth more than the decay on all three products.** 21.5 against 14.7 on ES, 20.8
against 16.4 on gold, and 20.9 against 17.9 on NQ. **That is not what the rule's own description
suggests**, because the decay is the clause the rule is usually named by and the floor clause is the
one the operator added last.

**The mechanism is memory.** The decay works on a daily limit that resets every morning, so it
forgets. The floor clause works on a distance to a line that never moves, so it does not. Across a
campaign of many days, the clause that remembers does more.

**The two clauses overlap and the third row proves it.** Removing both costs 27.1, 28.2 and 30.9
points, which is well short of the 36.2, 37.2 and 38.8 that adding the two separate effects would
predict. **So neither figure is an independent contribution** and the manual does not present them
that way.

**This is the campaign analogue of section 8.6 of the manual**, which measured the same clause on a
different question, being the chance of losing one day with two positions open. The two agree in
direction and they are not comparable in size, because they score different events.

**Reproduce it with:**

```
python rule_sim.py     # section 3 of the output
```

**One implementation note that matters for reproducibility.** The new arm appends to the seed key
rather than extending it for every cell. Extending the key for every configuration would have
reseeded every published figure in this folder and in the chapters. Every number in sections 1 to 4
prints exactly as it did before the arm was added, and that was verified rather than assumed.

---

## 4. Concurrency, in one line

A second position opened beside a live one takes the pair from 2.50 stops of absorption to 1.39, and
the chance of losing the day from about a tenth of a percent to between 0.4 and 4.0 percent. A third
takes it to 1.09 stops, and to between 4.8 and 19.2 percent. The width of each of those ranges is
correlation, and at three positions correlation stops being a secondary effect. The full table is in
`concurrent-positions-2026-08-08.md`.

---

## Limits of this document, stated

- **The win rate and the payoff are assumed and they dominate the result.** Nobody measured either
  one on this system. This is the largest limit by a wide margin.
- **Section 1 is free of that limit.** It is a direct count over real losing trades and it assumes
  no skill at all. Where sections 2 and 3 disagree with section 1, section 1 wins.
- **Trades are independent in the model.** Real trades cluster, and the trader manual measured ES
  and NQ resolving the same way about 80 percent of the time. Clustering makes every figure in
  sections 2 and 3 optimistic.
- **Three trades a day, always taken when the budget allows.** The trader manual says a day with no
  trade is the normal outcome, so the model trades more than the method it serves.
- **The draws are regular hours only, and they are futures.** Nobody measured overnight excursion,
  and the trading vehicle may be a contract for difference. Chapter 3 of the manual argues why a
  measurement in units of the stop transfers between the two, and marks the spread and the financing
  as not measured.
- **No costs.** Every figure is gross. On an account that breaches on equity, cost debits the number
  that breaches.
- **One stop per trade. No scaling in, no partial exits, no move to breakeven.** Chapter 9 of the
  manual describes trades this model does not represent, and it makes the model pessimistic in a way
  the other limits do not.
- **The horizon is 400 trading days and the plan sets no deadline.** At the operator's assumed skill
  no path times out, so the horizon does not bind. It binds hard at 40 percent.
- **Every cell is generated from its own coordinates.** v1 carried a shared-generator artefact that
  made a figure depend on how many tables preceded it. That is fixed here, and the same
  configuration now prints the same number in section 2 and section 3.

**Almost every limit above points the same way. The real numbers are worse than the table.** The
exception is the missing exit management in chapter 9. None of this changes which rule is better
than which, because comparison is what a simulation is for.
