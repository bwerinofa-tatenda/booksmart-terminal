# What a second and a third open position cost

**Date:** 2026-08-08. **Script:** `harness/rule_sim.py`, section 4. **Claims:** RM-037 to RM-040.

The companion document `sizing-rule-2026-08-08.md` scores the rule when the trader closes one
position before opening the next. This one prices the case where he does not.

**No career is modelled here.** Section 4 samples the measured draw distributions directly and asks
one question: what fraction of days end with the daily limit gone. There is no horizon, no
compounding and no evaluation. The only assumed input is the win rate, and it is assumed only
because a win and a loss draw from different distributions.

---

## The rule being priced

The operator's rule reserves an open position **at its stop**.

> Headroom left today is the daily loss limit, minus every closed loss at its real size, minus every
> open position **at its stop**.

So the first position takes two fifths of the limit. A second opened beside it takes 70 percent of
what is left, which is 0.420 of the limit. A third takes 0.126. The three together reserve 0.946 of
the limit, and the rule is arithmetically consistent: it never reserves more than the limit allows.

**The consistency is the problem.** The reserve is what the position costs *if it stops out*. The
account closes on something larger.

---

## The measured cost

Chance that a single day ends with the daily limit gone, at a 60 percent win rate.

| positions open | sizes, times the limit | stops of absorption | ES ind | ES cor | GC ind | GC cor | NQ ind | NQ cor |
|---|---|---|---|---|---|---|---|---|
| 1 | 0.400 | 2.50 | 0.00% | 0.00% | 0.13% | 0.17% | 0.00% | 0.00% |
| 2 | 0.400, 0.420 | 1.22 | 3.86% | 5.49% | 3.62% | 5.33% | 2.46% | 3.62% |
| 3 | 0.400, 0.420, 0.126 | 1.06 | 8.82% | 11.00% | 9.48% | 11.81% | 7.90% | 10.23% |

**ind** lets each position draw its own percentile. **cor** forces every position in the set to take
the same percentile, which is what two trades in one product look like, and what ES and NQ look like
on most days.

**A consistency check that passes.** Row 1 for gold reads 0.13 percent here and section 1 of the
companion document reads 0.40 percent for the same position. They agree. Section 1 counts losing
trades only, and at a 60 percent win rate a losing trade happens on 40 percent of trades. Forty
percent of 0.40 is 0.16, which is the two figures inside their sampling error.

---

## Four readings

**The second position costs about thirty times more than the first.** Not thirty percent more.
Thirty times. Gold moves from 0.13 to 3.62 and ES from nothing measurable to 3.86. The reason is
visible in the stops column: the pair absorbs 1.22 stops where the opener alone absorbed 2.50, and
section 1 of the companion document shows how fast the draw distribution fills up in that range.

**The third position is small and it is not cheap.** It carries 0.126 of the limit, which is under a
third of the opener. It still roughly doubles the chance of losing the day, from about 4 percent to
about 9. A position that looks negligible on the size line is not negligible on the barrier, because
what it removes is the last of the absorption rather than a share of the money.

**Correlation adds one and a half to two and a half points and it is not the main effect.** Compare
the ind and cor columns on any row. The penalty is real, and it is much smaller than the penalty for
opening the position at all. **A trader who avoids concurrency only when the two products are
related has solved the smaller half of the problem.** ES and NQ together are the worst case, because
the trader manual measured them resolving the same way about 80 percent of the time. Gold against an
index is closer to the ind column. Neither is safe.

**The three products rank the same way they do everywhere else.** NQ is best, ES and GC are close
behind, and the spread is about one and a half points. Nothing here changes the ranking that section
1 of the companion document established.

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

**What a trough-sized reserve would have done.** Reserving each open position at 1.5 stops instead
of 1.0 would take the second position from 0.420 of the limit down to 0.267, and the pair's
absorption from 1.22 stops back to 1.87. That was the recommendation. The operator heard it and
chose otherwise, and this document exists so that the choice is visible rather than buried.

---

## What would make two positions as safe as one

This is arithmetic, not a rule, and it is here because it falls straight out of the table.

Two positions absorb as many stops as the opener does when they **together** risk two fifths of the
limit, which means **each of them risks a fifth**. Three positions do it at a fifteenth each. The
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
account. Putting the 3.1 percent from one beside the 5.33 percent from the other would be a
mistake.

**What can be said, and it is qualitative.** Sequential trades under the rule give the second one
1.43 stops of absorption against what is left, and the concurrent pair gives 1.22 against the whole
limit. That gap is small. The real difference is not in the arithmetic at all. It is that a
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
  point together, which the cor column makes explicit and the ind column partially relaxes. The
  truth is between them, and closer to cor on ES against NQ.
- **The draws are futures and regular hours only.** As in the companion document.
- **No costs, and no financing.** On a contract for difference held across a session boundary, the
  financing debits the same equity that breaches.
- **The samples are 215 losing ES trades, 751 gold and 219 NQ.** A one-in-a-thousand joint event is
  outside what these samples can resolve.
