# Cutting a failed trade before the stop

**Date:** 2026-08-08. **Script:** `harness/rule_sim.py`, section 5. **Claims:** RM-045 to RM-048.

The operator asked for a chapter on early exits and on the move to breakeven. This document is the
evidence behind it. **One of the two questions is answerable from the data already collected and the
other is not**, and the difference is the most important thing here.

**What is measured.** Take every trade in the adverse-excursion study. Ask which of them reached a
given distance against the trader, and count how many of those went on to win. Every losing trade
reaches every distance below one stop by construction, because the loss file records the trough of a
trade that closed at its stop. So the denominator is the winners still alive at that distance plus
all of the losers.

**What is not modelled.** No career, no horizon, no compounding, no sizing rule. Sections 1 and 2 are
counting. Section 3 adds exactly one assumption, which is the payoff.

---

## 1. What a trade is worth once it has gone against you

Chance the trade still wins, given that it has already travelled this far against the trader.

| distance travelled against, in stop distances | ES | GC | NQ |
|---|---|---|---|
| unconditional, every trade | 44.0% | 45.5% | 45.5% |
| 0.25 | 28.8% | 31.9% | 29.8% |
| 0.50 | 16.7% | 17.7% | 18.0% |
| 0.60 | 12.6% | 14.0% | 14.8% |
| 0.75 | 6.9% | 7.2% | 6.8% |
| 0.90 | 3.6% | 3.0% | 2.2% |

**Sample:** 384 trades on ES, 1,379 on GC, 402 on NQ. Regular trading hours, front-month, and the
same study that produced the draw distributions in `adverse-excursion-2026-08-07.md`.

**The three products agree closely and they are three different markets.** ES has the fattest body in
its loss distribution and gold has the fattest tail, and neither difference shows up here. A finding
that reproduces on three samples of very different sizes is worth more than a larger effect on one.

**The fall is steep and it is early.** A quarter of the stop costs about a third of the trade's
starting chance. Halfway costs about six tenths of it. **There is no plateau**, so no distance exists
at which a trader can tell himself the trade has stopped deteriorating.

---

## 2. What a stop tightened from the start would have cost

The same winners, read the other way. A stop set closer than the one actually used kills every
winner whose worst moment fell outside it.

| stop set at this share of the original | ES | GC | NQ |
|---|---|---|---|
| 0.75 | 9.5% | 9.2% | 8.7% |
| 0.50 | 25.4% | 25.8% | 26.2% |
| 0.25 | 51.5% | 55.9% | 50.8% |

**Half of all winners spent time past a quarter of their stop.** That is the number to carry into any
discussion about moving a stop toward the entry.

---

## 3. Cut now, or hold to the stop

Both choices priced as a cost in units of R. Cutting costs exactly the distance travelled. Holding
costs `1 - p(k+1)` at payoff `k`, where `p` is the conditional chance from section 1.

**At a payoff of 2R. Lower is better.**

| distance | cut | hold, ES | hold, GC | hold, NQ |
|---|---|---|---|---|
| 0.25 | 0.25 | 0.136 | **0.044** | 0.106 |
| 0.50 | 0.50 | 0.500 | 0.468 | 0.461 |
| 0.60 | 0.60 | 0.622 | 0.581 | 0.556 |
| 0.75 | 0.75 | 0.792 | 0.785 | 0.796 |
| 0.90 | 0.90 | 0.892 | 0.911 | 0.933 |

**The first row is the finding and the rest of the table is not.** At a quarter of the stop, holding
is better by 0.114 on ES, 0.206 on gold and 0.144 on NQ.

**Read the error before reading the margin.** The standard error on the cost of holding is `(k+1)`
times the standard error on `p`, which at 2R is three times it. That gives 0.078 on ES, 0.042 on gold
and 0.078 on NQ at the 0.25 row.

- **Gold: 0.206 against 0.042, which is about five standard errors.** Decisive, on the sample more
  than three times the size of the other two.
- **ES: 0.114 against 0.078, about 1.5 standard errors.** Agreement, not confirmation.
- **NQ: 0.144 against 0.078, about 1.9 standard errors.** The same.

**So one product establishes the first row and two products agree with it.** The manual states it
that way rather than claiming three confirmations.

**Every gap in the other four rows is inside about one standard error.** The largest is 0.046 and the
smallest is 0.000. **Cutting and holding are worth the same amount from halfway onward and this study
cannot separate them.** That is a result rather than a failure, and the manual declines to invent a
tiebreak.

**The answer past halfway moves with the payoff, which is the assumed input.** At 1.5R cutting at
halfway is better by between 0.05 and 0.08. At 2.5R holding is better by between 0.08 and 0.13. **The
one place the decision is genuinely open is also the place it depends most on the number nobody
measured.**

---

## 4. What an early exit hands back, under the rule

Arithmetic, not measurement. The opener risks 0.400 of the daily limit. Close it early and the
closed loss counts at its real size rather than at its stop, so the second trade of the day is sized
against more headroom and against a shorter distance already taken off the floor.

| the opener ended at | second trade, times the limit | its absorption |
|---|---|---|
| 1.00, the full stop | 0.320 | 1.88 |
| 0.75 | 0.340 | 2.06 |
| 0.50 | 0.360 | 2.22 |
| 0.25 | 0.380 | 2.37 |

**Size and absorption rise together**, which they normally do not. The reason is that the reader has
released reserved room rather than accepted more risk. The floor clause decides every row in this
table.

**And the trough is capped by the exit.** A position closed at half its stop cannot produce a trough
past half its stop, which removes the mechanism behind every figure in
`concurrent-positions-2026-08-08.md`.

**Those two, and not expectancy, are the reasons to cut past halfway.**

---

## 5. The move to breakeven, which this document cannot price

**A tightened stop and a breakeven move are different actions and only the first one is measurable
here.**

A tightened stop is set before the trade begins, so section 2 prices it directly. A breakeven move
happens after price has gone the trader's way, so pricing it needs the distribution of what a trade
does **after** its favourable excursion. **That was never measured.** The study records one adverse
excursion per trade with no time ordering inside it, so a winner whose worst moment fell before its
favourable move cannot be told apart from one whose worst moment fell after.

**This is a declared gap and section 2 is not a substitute for it.** What section 2 supports is the
direction and the steepness: both actions shorten the distance a trade may breathe, and the winners'
distribution says that distance is in use. It does not support any specific trigger.

**The measurement that would close it** is the same query with the favourable excursion and the time
of each extreme recorded alongside the adverse one. That is a change to the study, not a new study.

---

## Limits of this document, stated

- **The payoff is assumed at 2R** in section 3 and nowhere else. Sections 1, 2 and 4 are free of it.
- **The trades in the sample had their stops at the measured 30-minute noise floor.** A trader with a
  wider stop sits at a different point on every curve, and the direction is probably in his favour.
- **Every trade at a given distance is treated as identical.** A trader who can separate the ones
  worth cutting from the ones worth holding makes the whole table an understatement. **Nobody
  measured whether he can, and this is the most likely reason the chapter is wrong.**
- **Slippage is not in the cut column.** Cutting at 0.50 is priced at exactly 0.50, and a real exit
  fills somewhere. The effect is small at these distances and it is against cutting.
- **The samples on the two index products are about a third of gold's.** That is why gold carries the
  first row on its own.
- **Regular trading hours and futures only**, as in every other document in this folder.
