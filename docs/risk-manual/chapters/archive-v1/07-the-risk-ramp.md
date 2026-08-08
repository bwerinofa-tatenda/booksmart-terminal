# Chapter 7. The risk ramp

The account structure gives you exactly one free advantage. This chapter is about spending it
correctly, and about the two ways to spend it wrong.

**The maximum loss limit is static.** On a $25,000 Pro account the floor sits at $23,500 and it never
moves, up or down. So every dollar you bank increases the distance between you and the end of the
account, permanently.

**That is unusual and it is worth money.** Most risk rules have to assume the floor follows you up.
This one does not.

**It is also worth less than it looks.** The obvious way to spend it is to bet a larger share of the
account as the cushion grows. Section 7.3 shows that no evidence in this manual supports that, and
that chapter 00 forbids it outright.

---

## 7.1 The rule, stated once

> **R is the smaller of two numbers.**
>
> **One thirtieth of your headroom.** Headroom is equity minus the static floor.
> **One five-hundredth of your equity**, which is 0.200 percent.
>
> On a fresh $25,000 Pro account both give **$50.00**. Chapter 04 gave you that starting value. This
> chapter gives you the rule underneath it.

**The two halves do different jobs and only one of them ever moves.**

The headroom half **ramps you down** as you lose. It needs no decision from you at any point.

The cap **holds the fraction where it started**. It is not a ceiling you climb toward. It binds the
moment you are in profit, and it never lets go.

---

## 7.2 The cap binds at exactly your starting balance

This is not a rounded figure. It is an identity.

Solve `headroom / 30 = equity / 500`. Multiply out. `500 x (E - 23,500) = 30E`, so `470E =
11,750,000`, so **E = $25,000**.

**The identity holds on any plan, and the divisor is what makes it hold.** Set the cap divisor to
thirty divided by your maximum loss fraction. On a 6 percent maximum that is 500. On a 10 percent
maximum it is 300. **Choose any other divisor and the two halves meet somewhere arbitrary**, which
puts a seam in the middle of your rule for no reason.

| equity | headroom over 30 | equity over 500 | **R** | as percent of equity |
|---|---|---|---|---|
| 23,800 | $10.00 | $47.60 | **$10.00** | 0.042% |
| 24,000 | $16.67 | $48.00 | **$16.67** | 0.069% |
| 24,500 | $33.33 | $49.00 | **$33.33** | 0.136% |
| **25,000** | **$50.00** | **$50.00** | **$50.00** | **0.200%. The two meet here** |
| 27,000 | $116.67 | $54.00 | **$54.00** | 0.200% |
| 30,000 | $216.67 | $60.00 | **$60.00** | 0.200% |
| 45,000 | $716.67 | $90.00 | **$90.00** | 0.200% |
| 90,000 | $2,216.67 | $180.00 | **$180.00** | 0.200% |

**Read the two right-hand columns together.** R keeps growing in money, because a fifth of a percent
of a larger account is more money. At $45,000 you risk $90 a trade, which is nearly twice where you
started. **What never grows is the fraction.**

**So the ramp only ramps one way.** Below your starting balance it takes size off you. At or above
it, it holds you still. That is the whole chapter and section 7.3 is why.

---

## 7.3 Why there is no upward ramp

Three reasons. The first is a rule this manual already published, and it settles the question on its
own.

**One. Chapter 00 forbids it.** The ratchet rule says a simulated number may never justify a larger
size than you already take. It can only argue you smaller.

**Every argument for climbing to a larger fraction runs through chapter 04's simulation.** There is
no other source for it. So an upward ramp would be the one thing in this manual that used a
simulated number in the forbidden direction.

**Two. One horizon does prefer a larger fraction, and it is a horizon your plan does not impose.**
Chapter 04 tested each size at two deadlines.

| risk per trade | 200-day deadline | 1000-day deadline |
|---|---|---|
| **0.20%** | 57.9% | **84.3%** |
| 0.25% | **64.9%** | 75.9% |
| 0.33% | 63.2% | 65.6% |
| 0.50% | 50.6% | 50.3% |

**Say the awkward part plainly.** At a 200-day deadline, 0.25 percent beats the rule by seven points.
On a Standard account no tested horizon preferred a larger fraction, and an earlier version of this
chapter said so. **On a Pro account that sentence is false and this one replaces it.**

Two things answer it. **FundingPips sets no time limit**, so the 200-day column models a pressure the
plan does not apply. And the ratchet rule bars the move whatever the column says, because the source
of the seven points is a simulation with two unmeasured inputs.

**Three. Nobody simulated a ramp.** Chapter 04's script runs a fixed percentage of current equity
between 0.94 and 1.06 of a phase's opening balance. It never ran a growing fraction and it never ran
a funded account. Holding the fraction still keeps you on a row the script executed.

**Say the honest version of the cost.** Holding the fraction still gives up compounding speed. At
$45,000 you risk $90 a trade rather than the $135 a larger fraction would allow. **Nobody measured
what that costs you**, and nobody measured what the alternative costs you either. The choice went to
the side the manual's own rules point at.

> **Your fraction never rises above where it started.**

**Two earlier versions of this chapter got this wrong in opposite directions.** The first capped the
ramp at 0.50 percent, reasoning that 0.50 sat inside a tested band. A climb from one tested row to
another passes through rows nobody tested, so that reasoning fails. The second stated that no
horizon prefers a larger fraction, which was true on Standard terms and is not true on yours.

---

## 7.4 The ramp going down, which is the same rule

You do not need a second rule for a drawdown. Headroom shrinks, so R shrinks. It is continuous and
it needs no trigger.

| equity | headroom | R | as percent of equity |
|---|---|---|---|
| 25,000 | 1,500 | $50.00 | 0.200% |
| 24,500 | 1,000 | $33.33 | 0.136% |
| **24,226.80** | 726.80 | **$24.23** | **0.100%** |
| 24,000 | 500 | $16.67 | 0.069% |
| 23,800 | 300 | $10.00 | 0.042% |

**Look at the middle row.** $24,226.80 is chapter 01's crossover, the balance where the firm's daily
limit stops protecting you. At that exact balance the headroom rule already puts you at **0.100
percent**, which is exactly half your starting fraction.

**The match is an identity and not a coincidence.** Chapter 01 section 1.5 proves it. On any account
whose maximum limit is twice its daily limit, the balance where the firm's limit turns lethal is the
balance where your size has halved. Change the plan to a maximum of 10 with a daily of 4 and the two
part company at once.

**So the deliberate step down is not a separate rule.** It is what the ramp already does, at exactly
the balance where it should. Part 9.3 of the trader manual asks for a trigger, a reduced fraction
and a way back, and names the trigger as the hard part. **The ramp answers all three and removes the
question.** The way back is the same formula, run upward.

You still need to know the crossover exists. Chapter 01 explains why, and chapter 10 puts it in the
weekly review. **But you never have to act on it**, because the arithmetic acts first.

---

## 7.5 What your day costs, above and below the start

Chapter 05 sets the day at three trades. That has two clean forms. Use whichever side of the
starting balance you are on.

**Below your starting balance, your day is one tenth of your headroom.** Three trades of headroom
over thirty, exactly, at every balance.

**At or above it, your day is 0.60 percent of your equity.** Three trades of a fifth of a percent.
That is **one fifth of the firm's daily line**, at every balance, forever.

| equity | headroom | your day costs | which is |
|---|---|---|---|
| 23,800 | 300 | $30 | a tenth of headroom |
| 24,000 | 500 | $50 | a tenth of headroom |
| 24,226.80 | 726.80 | $72.68 | a tenth of headroom |
| **25,000** | 1,500 | **$150** | both. The two forms meet |
| 30,000 | 6,500 | $180 | 0.60 percent of equity |
| 45,000 | 21,500 | $270 | 0.60 percent of equity |

**Do not carry the tenth-of-headroom form above your starting balance.** It grows much faster than
the rule does. **At $33,571 a tenth of headroom equals the firm's entire daily limit**, and that is
only 1.34 times your starting balance. At $45,000 it reaches $2,150 against a firm limit of $1,350,
so the wrong form would breach you on a day the rule calls normal.

**This trap is nearer on Pro than on Standard.** The same collision sits at $45,000 on a 5 and 10
account, which is 1.8 times the start. Here it is 1.34.

> **Correction to chapter 05, section 5.7.** An earlier version of that section capped the day at
> one fifth of headroom. A later one stated the tenth-of-headroom form with no limit on it. **The
> tenth is true at or below your starting balance and false above it.** Chapter 05 now carries both
> forms and this section is the reference.

---

## 7.6 Under this rule the account cannot die of attrition

This is the strongest property the chapter has and it needs no simulation.

**Each full-loss day costs a tenth of your remaining headroom.** A tenth of something never reaches
zero. So the drawdown decays geometrically and the floor stays untouched.

| consecutive full-loss days | equity | headroom left | down |
|---|---|---|---|
| 1 | 24,850.00 | 1,350.00 | 0.60% |
| 5 | 24,385.74 | 885.74 | 2.46% |
| 10 | 24,023.02 | 523.02 | 3.91% |
| 14 | 23,843.15 | 343.15 | 4.63% |

**Fourteen consecutive maximally bad days leave you 4.63 percent down with $343 still in hand.**
Chapter 06 gives the odds of that sequence, and they are not odds you will meet.

**Something else stops you before the floor does, and it is not a failure.** Chapter 04 section 4.7
shows the broker's minimum lot binding at 4.8 percent down on gold's July floor. **The rule runs out
of tradeable size before it runs out of account.** That is the design working. A rule that could
still place an order at the floor would be the broken one.

**Chapter 05 and chapter 06 price the same thing at a flat 0.20 percent instead.** That gives eleven
days to the floor and 31 losses to the floor. Those are the shorthand figures and they are **more
pessimistic than the rule**. Both chapters say so where they print them. The rule's own answer is
that neither number exists.

**Those two counts do not change with your plan.** Eleven days and 31 losses come out the same on
Standard, because the rule and the floor shrink together. Only the percentages differ.

**What this does not protect you from.** One instant, one broken rule, one gap, or one operational
failure. Those are chapters 08 and 09, and they are where the account actually ends.

---

## 7.7 What one trade can do to the firm's day

The cap sets a constant here, and the constant works in your favour.

**A single trade needs a 15-stop draw to consume the firm's whole daily limit.** At every balance,
at every account size, forever. Chapter 06 measured gold's p95 draw at 1.49 stops and its worst
single trade at 4.05.

That constant follows from holding the fraction still. Three trades are a fifth of the firm's line,
so one trade is a fifteenth of it. **An upward ramp erodes it fast.** At 0.33 percent the threshold
falls to 9 stops and at 0.50 percent to 6. With no cap at all it reaches 3 stops at $33,571 and 1.88
stops at $45,000. **Both of those are inside the measured record**, where the worst single trade
drew 4.05 stops.

---

## 7.8 One thing this manual now knows, and one it does not

### Does a withdrawal move the floor? Yes

The firm computes the floor from the initial balance. Suppose you bank $3,000 and withdraw it. Your
equity returns to $25,000.

**The operator confirmed on 2026-08-07 that the firm lowers the floor by the amount you take.** So
your headroom survives the withdrawal and your R does not change.

**That is the benign answer of the two.** Had the floor stayed put, a withdrawal would have cut your
headroom by the full amount, and the rule would have sized you as though you had lost the money.

**Two limits on that answer.** It is the operator's statement and not a published page, so it carries
his name rather than a citation. And **the cap makes it a small question either way**, because above
your starting balance R depends on equity alone. Confirm it once at your first withdrawal, write the
date in your log, and move on.

### The two barriers diverge upward too

Chapter 01 showed the barriers converging as you lose. They diverge as you win, because the floor
stands still while the firm's daily limit is a percentage of a growing balance.

The ramp anchors to the barrier that stands still, and then it stops. **A rule that kept following
the static floor upward would eventually collide with the one that moves.** Section 7.5 puts that
collision at $33,571, which is only 1.34 times the starting balance.

---

## 7.9 If your floor trails, none of this applies

**Everything above depends on the floor being static.**

On the FundingPips Zero account the limit **trails your highest equity**. A trailing floor follows
you up, so banked profit stops being permanent protection and headroom never grows.

**If you are on a trailing account, this chapter is wrong for you and you must not use it.** So is
chapter 04's arithmetic route, and so is chapter 05's day. Under a trailing floor the headroom form
stops shrinking during a drawdown, which inverts the one property this manual relies on.

**2-Step Pro is not Zero and its maximum limit is static.** Two published summaries say so and the
operator confirmed the plan. Chapter 11's pre-launch check still asks the question first, because
nobody read it off your dashboard.

---

## 7.10 The chapter in five lines

1. **R is the smaller of headroom over thirty and equity over five hundred.**
2. **The cap binds at exactly your starting balance.** Above it your fraction never changes.
3. **Your day is a tenth of headroom below the start, and 0.60 percent of equity at or above it.**
4. **The rule cannot reach the floor by losing.** Only an instant, a gap or a broken rule can.
5. **Check that your floor is static before you use any of this.**

---

## What is established and what is not

**Arithmetic, and you can check every figure by division:** all four tables. Also the $25,000
identity, the 15-stop threshold, the $33,571 collision point, and the exact halving at the
crossover.

**A decision, and the chapter says so:** the choice to stop the ramp rather than climb. It
originates no number. 0.200 percent is chapter 04's starting fraction, held still. **One tested
horizon argues against that choice and the chapter prints it.** The ratchet rule decides it, not the
table.

**Not simulated, and this is the honest limit of the chapter:** **nobody simulated a fraction that
moves at all, and nobody simulated a funded account.** Chapter 04's script runs a fixed percentage of
equity between 0.94 and 1.06 of a phase's opening balance. The downward ramp is arithmetic reasoning
about a form nobody tested. It errs in the safe direction, which is why it stands.

**Not measured:** what a still fraction costs you in compounding. Nobody quantified it.

**External and unverified, and it can void the chapter:** whether your maximum loss limit is static.
Section 7.9 states the consequence and chapter 11 puts the check first.

**Answered by the operator, not by a document:** whether a withdrawal moves the floor. Section 7.8
records his answer and the cap keeps the question small.

**Rebuilt on 2026-08-07 for 2-Step Pro.** Every figure in this chapter previously priced a 2-Step
Standard account at 5 and 10. Where the text compares the two plans it says so.
