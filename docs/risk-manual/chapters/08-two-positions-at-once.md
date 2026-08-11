# Chapter 8. Two positions at once

> *The returns from securities are too intercorrelated. Diversification cannot eliminate all
> variance.*
>
> Harry Markowitz, "Portfolio Selection", *The Journal of Finance* (1952)

Open a second position while the first is still live and the rule sizes it without complaint,
because the quantity that degrades when you do it is not the quantity the rule is written in. You
find that out from the day, not from the rule.

Chapter 6 (The size of one position) turned a stop distance into money at risk, and chapter 7 (The
size of one day) put three of those in a row and priced the day. Ask it about a second position
taken while the first is still open and it answers in the same units, and on its own terms the
answer is complete: it subtracts what is already open before it sizes what comes next, so the money
is accounted for.

Money is all that is accounted for. The other quantity you already hold is stops of absorption,
established in chapter 5 (What the account actually watches) and sized against in chapter 6, and it
never belonged to a single position but to everything open at the same moment. No clause of the rule
is written in it, so no clause can report what the second position does to it.

What the rule cannot price, something else must. This chapter prices it: what a pair of positions
costs on the pool they share, and what a third costs after them. One difference between holding two
at once and taking them in turn is not arithmetic at all, and section 8.9 names it without measuring
it. The default is one position at a time, and this chapter prices the exception rather than only
forbidding it.

Section 8.1 begins where the rule still looks right.

---

## 8.1 The rule already covers this, and that's exactly the trap

Read the fourth sentence of the sizing rule again.

> **Headroom left today is the daily loss limit, minus every closed loss at its real size, minus
> every open position at its stop.**

Section 6.1 settles what that sentence leaves out, which is what a closed win does. It adds to your
headroom. The reserve on an open position is unchanged by it, and that is why this chapter's figures
are what they are.

**A position that is still open reserves its full stop.** So the rule never needs a separate
concurrency clause. Open a second position and the first has already taken its share of the
headroom, so the second is sized against what is left, exactly as though the first had closed at a
full loss.

That is elegant, and it is precisely why the danger is invisible. Nothing warns you. No clause
fires. The arithmetic hands you a legal size and you take the trade.

What the arithmetic does not tell you is that absorption has collapsed. Chapter 5 (What the account
actually watches) built the measure and chapter 6 (The size of one position) applied it one trade at
a time. Absorption belongs to your total open exposure, never to any single position, so two
live positions share one pool of stop distances between them.

---

## 8.2 What the second position actually gets

Here is what that sharing costs, at a distance of two, which is a fresh account on a doubling plan,
with the opener live and reserved at its stop.

| | share of the daily limit | absorption of everything open |
|---|---|---|
| the opener alone | 0.400 | **2.50 stops** |
| the opener plus a second position | 0.400 and 0.320 | **1.39 stops** |
| all three at once | 0.400, 0.320 and 0.196 | **1.09 stops** |

In drawdown these sizes are wrong for you, and the direction is safe. At a distance of 1.5 the same
three positions are 0.300, 0.240 and 0.192, and the set absorbs about 1.37 stops rather than 1.09.
Section 6.4 has the scale. **A reader in drawdown who takes 0.320 for their second concurrent
position is oversized**, exactly as they would be taking it sequentially.

Now look at the second row and then the third. The pair absorbs about 1.39 stops. The full set
absorbs about 1.09, which is barely more than one. **A trader holding three positions at once is one
average overrun away from losing the day.**

Notice which clause produced the 0.320. It is the floor clause, not the 70 percent one. Section 8.6
shows what that is worth on the measure this chapter uses, which is the chance of losing one day
with two positions open, and it is the largest gain any single clause produces on that measure.
Section 8.9 explains why it cannot be set beside chapter 6's decay figure, which is scored on a
different measure entirely.

---

## 8.3 The price, simulated over measured draws

Read the label before you read the table. The draw distributions underneath it are measurements on
real trades. Combining two or three of them into one day is a model, so every percentage below is
*simulated over measured inputs* rather than measured. The foot of this chapter states which
inputs are assumed.

*Chance that a single day ends with the daily limit gone.*

| positions open | the S&P index | gold | the Nasdaq index |
|---|---|---|---|
| **one** | 0.00% | 0.14% | 0.00% |
| **two, unrelated products** | 1.74% | 1.02% | 0.42% |
| **two, related products** | 4.01% | 3.15% | 2.52% |
| **three, unrelated** | 6.02% | 6.21% | 4.79% |
| **three, related** | 16.19% | 19.24% | 17.21% |

Read the bottom row as one day in five. Three related positions open together lose the day about
once a week for a trader who does it every day.

Two readings matter here, and the first is the one that will cost you soonest.

The second position is where the money is. On gold, the only product whose opener produced a
measurable figure at all, a second position multiplies the chance of losing the day by about seven
if the two products are unrelated, and by more than twenty if they are not. The step from one
position to two is the most expensive single decision in this manual.

The third position is small, and it is not cheap. It carries 0.196 of the limit, which is under
half the opener. It still multiplies the chance of losing the day again, by between three and a half
and eleven times depending on the product and the relationship. A position that looks small on the
size line is not small on the barrier, because what it removes is the last of the absorption rather
than a share of the money.

---

## 8.4 Relatedness, and where it stops being a detail

*Related* here means the two products tend to resolve the same way on the same day. The trader
manual measured the two index products doing that about eighty percent of the time. Gold against
either index sits much nearer the unrelated column. Neither of them is safe, and the difference
between them changes with the number of positions.

At two positions, relatedness adds about two points. That multiplies the figure by about two and a
third on the S&P index, three on gold and six on the Nasdaq index, which is serious, but the
underlying number is still small on all three.

At three positions, relatedness adds ten to thirteen points. On gold it moves the day from about one
in sixteen to about one in five.

So a trader who avoids concurrency only when the two products are related has solved the smaller
half of the problem at two positions and most of it at three. The order of those two facts is the
whole point. Relatedness is a secondary effect at two positions and the main effect at three, and a
reader who learns the rule at two and applies it at three has learned it in the wrong regime.

---

## 8.5 The three products don't keep one ranking

Chapter 5 taught you that the S&P index owns the body of the draw distribution and gold owns the
extreme. Concurrency turns that into a ranking that changes as you add positions.

| | worst product | best product |
|---|---|---|
| two positions | the S&P index | the Nasdaq index |
| three, unrelated | gold | the Nasdaq index |
| three, related | gold | **the S&P index** |

The S&P index goes from worst to best. That is not a rounding artefact and it has a cause. Adding
positions moves the deciding region of the distribution from the body toward the tail. The index has
the fattest body and gold has the fattest tail, so the product that suffers most changes as you move
along.

The practical instruction is short. **Don't carry a ranking from one chapter into another.** Every
table in this manual reports all three products for exactly this reason.

---

## 8.6 What the floor clause is worth, measured here

The rule was first written without the floor clause, and it sized the second position at 0.420.
Running both versions gives the clearest measurement of a single clause anywhere in this manual.

| two positions open | second at 0.420 | second at 0.320 | what the clause removes |
|---|---|---|---|
| absorption of the pair | 1.22 stops | 1.39 stops | |
| the S&P index, unrelated | 3.85% | **1.74%** | 55% |
| the S&P index, related | 6.50% | **4.01%** | 38% |
| gold, unrelated | 3.68% | **1.02%** | 72% |
| gold, related | 8.33% | **3.15%** | 62% |
| the Nasdaq index, unrelated | 2.61% | **0.42%** | 84% |
| the Nasdaq index, related | 5.70% | **2.52%** | 56% |

The floor clause removes between about two fifths and about five sixths of the chance of losing the
day at two positions, depending on the product and on whether the two are related. At three
positions it removes between about a quarter and about two fifths. It costs 0.100 of the daily limit
on the second trade.

That is the best trade the rule makes on this measure, and it is worth knowing why it works. The
clause is the only one that looks at how far you are from the line that ends the account rather than
at how much of today you have spent. Concurrency is precisely the situation where those two
measurements come apart.

---

## 8.7 What would have made two positions as safe as one

This is arithmetic and it is not the rule. It is here because it falls straight out of chapter 5's
definition, and you deserve to see the alternative you are not following.

Two positions absorb as many stops as the opener does when they together risk two fifths of the
limit, which means a fifth each. Three positions do it at two fifteenths each. The opener's 2.50
stops is not a property of the opener. It is a property of the total open exposure, and it survives
being split.

The rule does not do this. It shares your remaining headroom rather than your absorption, and it
accepts the first position's full stop before the second is sized. Under the rule, two positions
give you 1.39 stops between them. Under the alternative they would give you 2.50.

**Don't read this section as permission to open a second position at a fifth of the limit.** It
describes a different rule, not a concession inside this one. What it does is tell you the price of
the rule you're following, in the same units the rule is written in.

---

## 8.8 The cost of reserving at the stop

Section 8.1 quoted the reserve. **An open position reserves one stop distance.** The reasoning is
that once a position is open the full stop is already accepted, so pretending to a tighter control
is pretending.

The account does not agree with that, and the disagreement is measured. The firm reads equity on
touch at any instant, so what closes the account is the trough and not the stop. Chapter 5's table
puts the median losing trough a little above one stop on all three products, by between six and nine
hundredths of a stop, and the ninety-fifth percentile between about one and a half and one and seven
tenths. **So a one-stop reserve is short by about a twelfth at the median and by half again at the
tail, on every open position, at the same time.**

The alternative was priced. Reserving each position at one and a half stops costs the opener 0.600
of the limit on its own. Seventy percent of what is left is a risk of 0.280, but a 0.280 risk
reserves 0.420, which is more than the 0.400 remaining. So the second position is capped by the
reserve itself at 0.267, and there is no third position at all. The pair absorbs 1.50 stops rather
than 1.39.

Read the size of that gain honestly. It is small. The alternative buys about one tenth of a stop
distance on the pair and forbids a third concurrent position outright. The measurement was made and
the reserve stayed at the stop. This section exists so the choice is visible rather than buried.

---

## 8.9 Concurrent against sequential, and why there's no single number

You'll want to know whether trading two at once is worse than trading two in a row, and you'll want
it as one figure. This manual can't give you that figure. Don't build one out of these pages either,
because it would be wrong, and the reason is worth having.

Chapter 6's pass table reports a breach rate across a whole evaluation, which is many days. This
chapter reports the chance of losing a single day. Those are different events in different units,
and losing a day is not the same thing as closing an account. Two numbers from the two chapters that
happen to look alike are a coincidence, not a finding.

Here is what can be said, and it is qualitative rather than measured. Both figures below are at a
distance of two. Taken in sequence, the second trade of a day gets 1.88 stops of absorption against
what is left, which is chapter 6's figure. Taken concurrently, the pair gets 1.39 against the whole
limit, which is section 8.1's. That gap is real and it is modest.

The real difference is not in the arithmetic at all. A sequential second trade is taken after the
first has resolved, so you know something before you commit. **A concurrent second trade commits
before you know anything.** No table in this manual measures that, and it is the largest part of the
answer.

---

## 8.10 The rule, in four lines

These are steps rather than argument, so they are written as steps.

1. **Close the first position before you open a second.** This is the default and it needs no reason.
2. **If you must hold two, reserve the first at its stop.** Then size the second on what is left.
3. **Never hold two positions in related products.** The two index products count as related.
4. **Never hold three.** The chance of losing the day is about one in five when they are related.

---

## What is established and what is not

*A ruling:* close one position before opening another, and reserve an open position at its stop
rather than at its trough. Both are decisions. No measurement produced either, and section 8.8
prices the second one.

*Arithmetic:* the sizes and the absorption levels in section 8.2, and the alternative in section
8.7. Each follows from the rule with nothing added.

*Simulated, over measured inputs:* every percentage in sections 8.3, 8.4 and 8.6. The harness
samples the measured draw distributions directly, so the distributions are measurements and the
combination of them is a model. The one assumed input is the win rate at 60 percent, and it is
assumed only because a winning trade and a losing trade draw from different distributions. **A lower
win rate makes every figure worse**, because the losing distribution is much the fatter of the two.

One thing these tables are free of, and it is worth noting. No table in this chapter carries a
payoff. This chapter asks only whether the day is lost, and where you place your target does not
change how deep the trade goes. So the assumption that dominates chapter 6 is absent here.

*Measured:* the eighty percent figure for the two index products resolving together, which comes
from the trader manual.

*Not measured, and it matters:* what a second position costs when it is opened after the first is
already in profit. Every figure in this chapter assumes both positions open at the same moment and
run together. A trader who waits is in a better position than the table shows, and nobody measured
how much better.

*Not measured, and it also matters:* the joint behaviour of two positions in the tail. The two
columns are the two extremes, with the truth between them and never outside them. A
one-in-a-thousand joint event is outside what these samples can resolve.

*What this chapter deliberately leaves out.* Every money amount and every lot size. It also leaves
out financing costs, which fall on the same equity that breaches when a contract for difference is
held across a session boundary.
