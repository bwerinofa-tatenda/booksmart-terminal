# What a second and a third open position cost

**Date:** 2026-08-08. **Script:** `harness/rule_sim.py`, sections 4a and 4b. **Claims:** RM-037 to
RM-040.

> **Revised the same day, after review.** Two corrections. The position sizes were computed without
> the rule's floor clause, which the operator then ruled binds. The correlated arm shared only the
> percentile and not the win-or-loss outcome, which understated it by more than half at three
> positions. Every figure in this document is new. The superseded table is kept below as the
> control.

The companion document `sizing-rule-2026-08-08.md` scores the rule when the trader closes one
position before opening the next. This one prices the case where he does not.

**No career is modelled here.** The harness samples the measured draw distributions directly and asks
one question: what fraction of days end with the daily limit gone. There is no horizon, no
compounding and no evaluation. The only assumed input is the win rate, and it is assumed only
because a win and a loss draw from different distributions.

---

## The rule being priced

The operator's rule reserves an open position **at its stop**.

> Headroom left today is the daily loss limit, minus every closed loss at its real size, minus every
> open position **at its stop**.

**A third clause decides two of the three sizes, and it was nearly missed.** No position may risk
more than a fifth of the distance to the floor. At the starting balance that fifth and the opener
are the same number, because the plan sets the maximum limit at exactly twice the daily one, so the
floor clause is already touching the opener before anything is open. The operator ruled on
2026-08-08 that all three clauses bind, and that the distance to the floor is measured after the
open position is reserved at its stop.

So the first position takes two fifths of the limit. A second opened beside it is held to 0.320 by
the floor clause rather than to the 0.420 the 70 percent clause alone would allow. A third takes
0.196. The three together reserve 0.916 of the limit, and the rule never reserves more than the
limit allows.

**The consistency is the problem.** The reserve is what the position costs *if it stops out*. The
account closes on something larger.

---

## The cost, simulated over measured draws

Chance that a single day ends with the daily limit gone, at a 60 percent win rate.

| positions open | sizes, times the limit | stops of absorption | ES ind | ES same | GC ind | GC same | NQ ind | NQ same |
|---|---|---|---|---|---|---|---|---|
| 1 | 0.400 | 2.50 | 0.00% | 0.00% | 0.14% | 0.14% | 0.00% | 0.00% |
| 2 | 0.400, 0.320 | 1.39 | 1.74% | 4.01% | 1.02% | 3.15% | 0.42% | 2.52% |
| 3 | 0.400, 0.320, 0.196 | 1.09 | 6.02% | 16.19% | 6.21% | 19.24% | 4.79% | 17.21% |

**ind** lets each position draw independently. **same** forces every position in the set to take the
same percentile **and** the same outcome, win or lose. That is what two trades in one product look
like, and what ES and NQ approach on most days.

**Why the outcome has to be shared and not only the percentile.** An earlier version of this table
shared the percentile alone and drew a fresh win-or-loss coin for each position, so a set described
as correlated could hold one winner and one loser. The outcome is the dominant term, because the
losing distribution is far fatter than the winning one, and that version understated the correlated
case by more than half at three positions. The figures above are the corrected ones.

**Two consistency checks that pass.** Row 1 for gold reads 0.14 percent here, and section 1 of the
companion document reads 0.40 percent for the same position. They agree, because section 1 counts
losing trades only and at a 60 percent win rate a losing trade happens on 40 percent of trades.
Forty percent of 0.40 is 0.16. The same arithmetic works on the bottom row: section 1 reads 47.54
percent of losing gold trades at 1.09 stops, forty percent of that is 19.02, and the measured figure
in the same column is 19.24.

---

## Four readings

**The second position costs between seven and twenty-three times more than the first.** Gold is the
only product whose opener produced a measurable figure, and it moves from 0.14 to 1.02 on the
independent reading and to 3.15 on the correlated one, which is 7.3 and 22.5 times. ES moves from
nothing measurable to 1.74 and 4.01, which has no ratio. The reason is visible in the stops column: the pair absorbs
1.39 stops where the opener alone absorbed 2.50, and section 1 of the companion document shows how
fast the draw distribution fills up in that range.

**The third position is small and it is not cheap.** It carries 0.196 of the limit, which is under
half the opener. It still multiplies the chance of losing the day by between 3.5 and 11.4 times. **CORRECTED
2026-08-08.** This sentence first read "between four and six", which is the gold row alone. The full
range is ES 3.5 and 4.0, gold 6.1 and 6.1, NQ 11.4 and 6.8, and NQ on the independent reading is the
largest step in the table. A
position that looks small on the size line is not small on the barrier, because what it removes is
the last of the absorption rather than a share of the money.

**Correlation is a secondary effect at two positions and the main effect at three.** At two
positions it adds about two points, which roughly triples the independent figure. At three it adds
ten points on ES, twelve on NQ and thirteen on gold, and it takes gold from about one day in sixteen
to about one day in five. **So a trader who avoids concurrency only when the two products are
related has solved the smaller half of the problem at two positions and most of it at three.** ES
and NQ together are the worst case, because the trader manual measured them resolving the same way
about 80 percent of the time. Gold against an index sits nearer the independent column. Neither is
safe.

**The three products do not keep one ranking, and this is the row where the usual order breaks.** NQ
is the safest product at two positions and ES is the worst. At three positions gold becomes the
worst on both readings, and on the correlated reading ES becomes the **best** of the three. Do not
carry the ranking from section 1 of the companion document into this table. The reason for the swap
is that ES has the fattest body in its draw distribution and gold has the fattest tail, and adding
positions moves the deciding region from the body toward the tail.

---

## What the ruling costs, stated once

The operator ruled that an open position reserves **at its stop**. His reasoning is that once a
position is open the full stop is already accepted, so treating it as anything larger is pretending
to a control the trader has already given up.

**The account does not agree, and the disagreement is measured.** The firm reads equity including
floating profit and loss, on touch, at any instant. So the number that closes the account is the
trough, not the stop. On a losing gold trade the trough runs to 1.09 stops at the median and 1.49
stops at the 95th percentile, which is `adverse-excursion-2026-08-07.md`. A reserve of 1.0 stops is
therefore short by about a twelfth at the median and by between a half and seven tenths at the tail,
on every open position, at the same time.

**And the worst tail belongs to ES, not to gold.** The 95th percentile of the total draw runs 1.697
on ES, 1.487 on gold and 1.447 on NQ. Gold owns the extreme, at 4.05 stops, but in the range where a
reserve rule actually operates ES is the product that overruns it furthest.

**The table above is what that costs.** It is not an argument against the ruling. It is the price of
it, priced.

**What a trough-sized reserve would have done, repriced.** Reserving each open position at 1.5
stops rather than at 1.0 costs the opener 0.600 of the limit on its own, which leaves 0.400. Seventy
percent of that is a risk of 0.280, but a 0.280 risk reserves 0.420, which is more than the 0.400
left. So the second position is capped by the reserve itself at 0.267, and there is no third
position at all. The pair then absorbs 1.50 stops rather than the 1.39 the rule gives it.

**That is a smaller gain than the 1.87 this document first published, and the 1.87 does not
reproduce.** The correction matters in both directions. The alternative buys less than was claimed,
and it also forbids a third concurrent position outright, which the rule does not. The operator
heard the recommendation and chose otherwise. This document exists so that the choice is visible
rather than buried.

---

## The reading this table replaced

The operator's own worked example sized the second position at 0.420 and the third at 0.126, which
is the rule with the floor clause left out. That reading was published here on 2026-08-08 and it is
superseded. It is kept below because it is the control: it shows what the floor clause is worth.

| positions open | sizes, times the limit | stops | ES ind | ES same | GC ind | GC same | NQ ind | NQ same |
|---|---|---|---|---|---|---|---|---|
| 2 | 0.400, 0.420 | 1.22 | 3.85% | 6.50% | 3.68% | 8.33% | 2.61% | 5.70% |
| 3 | 0.400, 0.420, 0.126 | 1.06 | 8.86% | 21.31% | 9.23% | 25.47% | 7.71% | 23.64% |

**The floor clause roughly halves the chance of losing the day at two positions and takes about a
quarter off it at three.** On gold at two positions it moves 3.68 to 1.02 on the independent reading
and 8.33 to 3.15 on the correlated one. That is the largest single safety gain anywhere in either
document, and it comes from a clause that costs 0.100 of the limit on the second trade.

---

## What would make two positions as safe as one

This is arithmetic, not a rule, and it is here because it falls straight out of the table.

Two positions absorb as many stops as the opener does when they **together** risk two fifths of the
limit, which means **each of them risks a fifth**. Three positions do it at **two fifteenths** each. The
opener's 2.50 stops is not a property of the opener. It is a property of the total open exposure,
and it survives splitting.

**The operator's rule does not do this**, because it treats headroom rather than absorption as the
thing being shared, and because he accepts the first position's full stop before the second is
sized. The rule stated in the manual is his. This paragraph tells the reader what the alternative
would have been, so that he can see which one he is following.

---

## The comparison this document does not make

**It does not compare concurrent trades against sequential ones on a single scale, and no reader
should construct that comparison from the two documents.** The companion document reports a breach
rate over a whole evaluation phase, which is many days. This one reports the chance of losing one
day. Those are different units and different events, because losing a day is not breaching an
account. Putting the 3.1 percent from one beside the 3.15 percent from the other would be a
mistake, and the fact that those two numbers are almost equal is a coincidence rather than a
finding.

**What can be said, and it is qualitative.** Sequential trades under the rule give the second one
1.88 stops of absorption against what is left, and the concurrent pair gives 1.39 against the whole
limit. That gap is real but modest. The real difference is not in the arithmetic at all. It is that a
sequential second trade is only taken after the first has resolved, so the trader knows something
before he commits, and the concurrent second trade commits before he knows anything.

---

## Limits of this document, stated

- **The win rate is assumed at 60 percent.** It is not measured on this system. A lower win rate
  makes every figure in the table worse, because a loser's draw distribution is much fatter than a
  winner's.
- **The payoff does not appear at all.** This section asks only whether the day is lost, and a
  target does not change the trough. That makes it free of the assumption that dominates the
  companion document.
- **Positions are assumed to open at the same moment and to be live together.** A trader who opens
  the second one after the first is already in profit is in a better position than this table shows.
  Nobody measured how much better.
- **The trough of two live positions is added.** Adding two troughs assumes both reach their worst
  point together, which the same column makes explicit and the ind column relaxes completely. The
  truth is between the two columns and never outside them, and it sits closer to the same column on
  ES against NQ.
- **The draws are futures and regular hours only.** As in the companion document.
- **No costs, and no financing.** On a contract for difference held across a session boundary, the
  financing debits the same equity that breaches.
- **The samples are 215 losing ES trades, 751 gold and 219 NQ.** A one-in-a-thousand joint event is
  outside what these samples can resolve.
