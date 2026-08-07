# Chapter 7. The risk ramp

The account structure gives you exactly one free advantage. This chapter is about spending it
correctly, and about the two ways to spend it wrong.

**The maximum loss limit is static.** On a $25,000 account the floor sits at $22,500 and it never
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
> **One three-hundredth of your equity**, which is 0.333 percent.
>
> On a fresh $25,000 account both give **$83.33**. Chapter 04 gave you that starting value. This
> chapter gives you the rule underneath it.

**The two halves do different jobs and only one of them ever moves.**

The headroom half **ramps you down** as you lose. It needs no decision from you at any point.

The cap **holds the fraction where it started**. It is not a ceiling you climb toward. It binds the
moment you are in profit, and it never lets go.

---

## 7.2 The cap binds at exactly your starting balance

This is not a rounded figure. It is an identity, and it holds because the floor sits 10 percent
below the initial balance and the divisor is thirty.

Solve `headroom / 30 = equity / 300`. Multiply out. `10 x (E - 22,500) = E`, so `9E = 225,000`, so
**E = $25,000**.

| equity | headroom over 30 | equity over 300 | **R** | as percent of equity |
|---|---|---|---|---|
| 23,000 | $16.67 | $76.67 | **$16.67** | 0.072% |
| 24,000 | $50.00 | $80.00 | **$50.00** | 0.208% |
| **25,000** | **$83.33** | **$83.33** | **$83.33** | **0.333%. The two meet here** |
| 27,000 | $150.00 | $90.00 | **$90.00** | 0.333% |
| 30,000 | $250.00 | $100.00 | **$100.00** | 0.333% |
| 45,000 | $750.00 | $150.00 | **$150.00** | 0.333% |
| 90,000 | $2,250.00 | $300.00 | **$300.00** | 0.333% |

**Read the two right-hand columns together.** R keeps growing in money, because a third of a percent
of a larger account is more money. At $45,000 you risk $150 a trade, which is nearly twice where you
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

**Two. No tested horizon prefers a larger fraction.** Chapter 04 tested 0.33 against 0.50 twice.

| risk per trade | 200-day deadline | 1000-day deadline | worst column |
|---|---|---|---|
| **0.33%** | **73.4%** | **86.9%** | **73.5%** |
| 0.50% | 72.4% | 74.0% | 72.8% |

**0.33 wins all three and 0.50 wins none.** At the 200-day horizon the gap sits inside the noise,
which is why chapter 04 calls the result a band. At the 1000-day horizon it is 12.9 points, which
does not. **Your account has no deadline**, so the longer horizon is the closer analogue of your
situation.

**Three. Nobody simulated a ramp.** Chapter 04's script runs a fixed percentage of current equity
between 0.90 and 1.08 of a phase's opening balance. It never ran a growing fraction and it never ran
a funded account. Holding the fraction still keeps you on the row the script executed, and it is the
best-scoring row it executed.

**Say the honest version of the cost.** Holding the fraction still gives up compounding speed. At
$45,000 you risk $150 a trade rather than the $225 a larger fraction would allow. **Nobody measured
what that costs you**, and nobody measured what the alternative costs you either. The choice went to
the side the manual's own rules and its own table both point at.

> **Your fraction never rises above where it started. Every larger fraction the simulation tested
> scored worse, at every horizon it tested.**

**One earlier version of this chapter capped the ramp at 0.50 percent instead.** It reasoned that
0.50 sits inside the tested band, so a climb to it stays on tested ground. That reasoning fails in
two ways. A fraction that climbs from 0.33 to 0.50 passes through 0.42 and 0.45, which are not rows
of the table. And the fact that two rows were both tested does not defend a rule that ends on the
worse one.

---

## 7.4 The ramp going down, which is the same rule

You do not need a second rule for a drawdown. Headroom shrinks, so R shrinks. It is continuous and
it needs no trigger.

| equity | headroom | R | as percent of equity |
|---|---|---|---|
| 25,000 | 2,500 | $83.33 | 0.333% |
| 24,000 | 1,500 | $50.00 | 0.208% |
| **23,684** | 1,184 | **$39.47** | **0.167%** |
| 23,500 | 1,000 | $33.33 | 0.142% |
| 23,000 | 500 | $16.67 | 0.072% |

**Look at the middle row.** $23,684 is chapter 01's crossover, the balance where the firm's daily
limit stops protecting you. At that exact balance the headroom rule already puts you at **0.167
percent**, which is the step down this manual prescribes.

**So the deliberate step down is not a separate rule.** It is what the ramp already does, at
approximately the balance where it should. Part 9.3 of the trader manual asks for a trigger, a
reduced fraction and a way back, and names the trigger as the hard part. **The ramp answers all
three and removes the question.** The way back is the same formula, run upward.

**Two honest notes on that alignment.** The exact identity is that R falls to **half** its starting
fraction at the crossover. That half holds on any account whose maximum limit is twice its daily
limit, and it does not depend on the account size. **A coincidence of rounding** puts half of 0.333
on 0.167, which is the figure chapter 04 named for other reasons. Do not read more into the match
than that. The rule stands on the identity, not on the match.

You still need to know the crossover exists. Chapter 01 explains why, and chapter 10 puts it in the
weekly review. **But you never have to act on it**, because the arithmetic acts first.

---

## 7.5 What your day costs, above and below the start

Chapter 05 sets the day at three trades. That has two clean forms. Use whichever side of the
starting balance you are on.

**Below your starting balance, your day is one tenth of your headroom.** Three trades of headroom
over thirty, exactly, at every balance.

**At or above it, your day is one percent of your equity.** Three trades of a third of a percent.
That is **one fifth of the firm's daily line**, at every balance, forever.

| equity | headroom | your day costs | which is |
|---|---|---|---|
| 23,000 | 500 | $50 | a tenth of headroom |
| 23,500 | 1,000 | $100 | a tenth of headroom |
| **25,000** | 2,500 | **$250** | both. The two forms meet |
| 30,000 | 7,500 | $300 | 1 percent of equity |
| 45,000 | 22,500 | $450 | 1 percent of equity |

**Do not carry the tenth-of-headroom form above your starting balance.** It grows much faster than
the rule does. At $45,000 a tenth of headroom is $2,250, which is the firm's entire daily limit. The
figure is correct arithmetic about headroom and it is the wrong number for your day.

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
| 1 | 24,750.00 | 2,250.00 | 1.00% |
| 5 | 23,976.22 | 1,476.22 | 4.10% |
| 10 | 23,371.70 | 871.70 | 6.51% |
| 14 | 23,071.92 | 571.92 | 7.71% |

**Fourteen consecutive maximally bad days leave you 7.71 percent down with $572 still in hand.**
Chapter 06 gives the odds of that sequence, and they are not odds you will meet.

**Chapter 05 and chapter 06 price the same thing at a flat 0.33 percent instead.** That gives eleven
days to the floor and 31 losses to the floor. Those are the shorthand figures and they are **more
pessimistic than the rule**. Both chapters say so where they print them. The rule's own answer is
that neither number exists.

**What this does not protect you from.** One instant, one broken rule, one gap, or one operational
failure. Those are chapters 08 and 09, and they are where the account actually ends.

---

## 7.7 What one trade can do to the firm's day

The cap sets a constant here, and the constant works in your favour.

**A single trade needs a 15-stop draw to consume the firm's whole daily limit.** At every balance,
at every account size, forever. Chapter 06 measured gold's p95 draw at 1.49 stops and its worst
single trade at 4.05.

That constant follows from holding the fraction still. Three trades are a fifth of the firm's line,
so one trade is a fifteenth of it. **An upward ramp erodes it.** At 0.50 percent the same threshold
falls to 10 stops. With no cap at all it reaches 3 stops at $45,000, which is **inside the measured
record**.

---

## 7.8 Two things this manual does not know

**Ask the firm. Do not infer either one.**

### Does a withdrawal move the floor?

The firm computes the floor from the initial balance. Suppose you bank $3,000 and withdraw it. Your
equity returns to $25,000. **Does the floor stay at $22,500, or does the firm lower it by the $3,000
you took?**

- **If the floor stays put**, the withdrawal cuts your headroom by the amount you took. Your R does
  not change, because at $25,000 the cap binds anyway.
- **If the firm lowers the floor**, your headroom survives and the cap still binds.

**This manual does not know which, and nothing in its sources answers it.** Ask before your first
withdrawal and write the answer and the date in your log. Chapter 11 puts the question in the
pre-launch check.

**The cap turns this into a small question rather than a large one.** Above your starting balance R
depends on equity alone, so a moving floor cannot change your size. An upward ramp makes this
unknown load-bearing.

### The two barriers diverge upward too

Chapter 01 showed the barriers converging as you lose. They diverge as you win, because the floor
stands still while the firm's daily limit is a percentage of a growing balance.

The ramp anchors to the barrier that stands still, and then it stops. **A rule that kept following
the static floor upward would eventually collide with the one that moves.** Ten losses of headroom
reaches the firm's entire daily limit at $45,000, which is only 1.8 times the starting balance.

---

## 7.9 If your floor trails, none of this applies

**Everything above depends on the floor being static.**

On the FundingPips Zero account the 5 percent limit **trails your highest equity**. A trailing floor
follows you up, so banked profit stops being permanent protection and headroom never grows.

**If you are on a trailing account, this chapter is wrong for you and you must not use it.** So is
chapter 04's arithmetic route, and so is chapter 05's day. Under a trailing floor the headroom form
stops shrinking during a drawdown, which inverts the one property this manual relies on.

Chapter 11's pre-launch check asks this question first, for exactly this reason.

---

## 7.10 The chapter in five lines

1. **R is the smaller of headroom over thirty and equity over three hundred.**
2. **The cap binds at exactly your starting balance.** Above it your fraction never changes.
3. **Your day is a tenth of headroom below the start, and one percent of equity at or above it.**
4. **The rule cannot reach the floor by losing.** Only an instant, a gap or a broken rule can.
5. **Check that your floor is static before you use any of this.**

---

## What is established and what is not

**Arithmetic, and you can check every figure by division:** all four tables. Also the $25,000
identity, the 15-stop threshold, the $45,000 collision point, and the 0.167 percent at the
crossover.

**A decision, and the chapter says so:** the choice to stop the ramp rather than climb. It
originates no number. 0.333 percent is chapter 04's starting fraction, held still. **The evidence
points one way and the decision follows it.** That makes this a weaker result than arithmetic and a
stronger one than the version it replaced.

**Not simulated, and this is the honest limit of the chapter:** **nobody simulated a fraction that
moves at all, and nobody simulated a funded account.** Chapter 04's script runs a fixed percentage of
equity between 0.90 and 1.08 of a phase's opening balance. The downward ramp is arithmetic reasoning
about a form nobody tested. It errs in the safe direction, which is why it stands.

**Not measured:** what a still fraction costs you in compounding. Nobody quantified it.

**External and unverified, and it can void the chapter:** whether your maximum loss limit is static.
Section 7.9 states the consequence and chapter 11 puts the check first.

**Unknown, and the cap keeps it small:** whether a withdrawal moves the floor. Section 7.8 gives the
question to ask rather than an answer to trust.
