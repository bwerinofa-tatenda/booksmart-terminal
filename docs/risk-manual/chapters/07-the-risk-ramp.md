# Chapter 7. The risk ramp

The account structure gives you exactly one free advantage. This chapter is about spending it
correctly.

**The maximum loss limit is static.** On a $25,000 account the floor sits at $22,500 and it never
moves, up or down. So every dollar you bank increases the distance between you and the end of the
account, permanently.

**That is unusual and it is worth money.** Most risk rules have to assume the floor follows you up.
This one does not.

---

## 7.1 The rule, stated once

> **R is the smaller of two numbers.**
>
> **One thirtieth of your headroom.** Headroom is equity minus the static floor.
> **0.50 percent of your equity.**
>
> On a fresh $25,000 account both give about $83, which is 0.33 percent. Chapter 04 gave you that
> starting value. This chapter gives you the rule underneath it.

**The two halves do different jobs.**

The headroom half **ramps you up** as you bank profit, and **ramps you down** as you lose. It needs
no decision from you at any point.

The cap **stops the ramp** at the top of the band chapter 04 tested.

---

## 7.2 What the ramp does going up

| equity | headroom | one thirtieth | R | as percent of equity |
|---|---|---|---|---|
| 25,000 | 2,500 | $83 | **$83** | 0.333% |
| 26,000 | 3,500 | $117 | **$117** | 0.449% |
| **26,471** | 3,971 | $132 | **$132** | **0.500%. The cap takes over here** |
| 27,000 | 4,500 | $150 | **$135** | 0.500% |
| 30,000 | 7,500 | $250 | **$150** | 0.500% |
| 45,000 | 22,500 | $750 | **$225** | 0.500% |

**Read the two right-hand columns together.** R keeps growing after the cap takes over, because 0.50
percent of a larger account is more money. What stops growing is the **fraction**. At $45,000 you
risk $225 a trade, which is nearly three times where you started.

**The cap arrives sooner than you would guess.** It binds at $26,471, which is 5.88 percent of
profit. **That is inside phase 1**, whose target is 8 percent. So this is not a funded-account rule.
It binds before you finish the evaluation.

---

## 7.3 Why the ramp has to stop

Three reasons and the third one is decisive.

**One. The uncapped ramp converges on the rule this manual rejects.** As the account grows, one
thirtieth of headroom tends toward one thirtieth of equity, which is **3.33 percent per trade**. It
passes 2.50 percent at $90,000. **2.50 percent is the old rule that scored 17.5 percent in chapter
04's worst column.** A rule whose destination is the rule the manual spent two sections refuting
cannot run free.

**Two. It would quietly expire chapter 06.** Chapter 06 tells you that six losses in a row costs
about 2 percent of the account. That is true at a fresh account. Under an uncapped ramp the same run
costs about 9 percent of equity at $45,000, and nothing warns you that the lesson changed.
**Under the cap, six losses cost at most 3 percent at any account size, forever.**

**Three, and this is the real reason. Nobody simulated a ramp.** Chapter 04's script runs a fixed
percentage of current equity and nothing else. It never ran a growing fraction and it never ran a
funded account.

**The cap keeps you inside the form that was actually tested.** Between 0.33 and 0.50 percent you
are always on a row of chapter 04's table. Above 0.50 percent you are on no row at all.

**Say the honest version of that.** The cap is a **decision**, not a measurement. It takes a boundary
the manual already had rather than inventing a new one. **Nobody computed a pass probability for a
ramping account, capped or free.** A flat 0.33 percent forever is smaller everywhere and therefore
safer everywhere. The ramp buys size inside a band the evidence cannot resolve, because the standard
error is 0.3 points and the two rows differ by 0.7.

> **Your ramp stops at 0.50 percent of equity. The simulation tested four larger fractions and all
> four scored worse.**

---

## 7.4 The ramp going down, which is the same rule

You do not need a second rule for a drawdown. Headroom shrinks, so R shrinks. It is continuous and
it needs no trigger.

| equity | headroom | R | as percent of equity |
|---|---|---|---|
| 25,000 | 2,500 | $83 | 0.333% |
| **23,684** | 1,184 | **$39** | **0.167%** |
| 23,500 | 1,000 | $33 | 0.142% |
| 23,000 | 500 | $17 | 0.072% |

**Look at the middle row.** $23,684 is chapter 01's crossover, the balance where the firm's daily
limit stops protecting you. At that exact balance the headroom rule already puts you at **0.167
percent**, which is the step down this manual prescribes.

**So the deliberate step down is not a separate rule.** It is what the ramp already does, at exactly
the balance where it should. Part 9.3 of the trader manual asks for a trigger, a reduced fraction
and a way back, and names the trigger as the hard part. **The ramp answers all three and removes the
question.** The way back is the same formula, run upward.

You still need to know the crossover exists. Chapter 01 explains why, and chapter 10 puts it in the
weekly review. **But you never have to act on it**, because the arithmetic acts first.

---

## 7.5 The day under the ramp

Chapter 05 sets the day at three trades. Under the ramp that has a very clean form.

**Three trades of one thirtieth of headroom is exactly one tenth of your headroom.** At every
balance, in every state, with no separate check.

| equity | headroom | your day costs |
|---|---|---|
| 23,500 | 1,000 | $100 |
| 25,000 | 2,500 | $250 |
| 30,000 | 7,500 | $500. The cap binds, so it is 1.5 percent of equity |

**So ten maximally bad days stand between you and the floor, always.** That property holds at every
account size and it holds during a drawdown, which is when you need it.

Above $26,471 the cap binds and the day becomes a flat 1.5 percent of equity, which is 30 percent of
the firm's line. Still far inside.

> **Correction to chapter 05, section 5.7.** That section caps the day at one fifth of headroom.
> Under the ramp the day already costs one tenth, so that cap can never bind at any balance. It was
> written against the fixed-percentage shorthand rather than against the rule. **The tenth replaces
> the fifth, and there is no separate cap to check.**

---

## 7.6 Two things this manual does not know

**Ask the firm. Do not infer either one.**

### Does a withdrawal move the floor?

The firm computes the floor from the initial balance. Suppose you bank $3,000 and withdraw it. Your equity
returns to $25,000. **Does the floor stay at $22,500, or does the firm lower it by the $3,000 you
took?**

- **If the floor stays put**, the withdrawal cuts your headroom by the amount you took, and your R
  falls with it. That is the rule working correctly.
- **If the firm lowers the floor**, your headroom survives and your R does not fall.

**This manual does not know which, and nothing in its sources answers it.** Ask before your first
withdrawal and write the answer and the date in your log.

**One thing reduces the stakes.** Under the cap, R has a ceiling either way. The uncapped ramp would
make this unknown load-bearing, which is a further reason for the cap.

### The two barriers diverge upward too

Chapter 01 showed the barriers converging as you lose. They diverge as you win, because the floor
stands still while the firm's daily limit is a percentage of a growing balance.

The ramp anchors to the barrier that stands still. **An uncapped ramp would eventually collide with
the one that moves.** Three uncapped trades would reach the firm's whole daily limit at $45,000. A
single trade would do it on a draw of 3 stops, which is inside the measured record. Chapter 06
recorded a worst gold loss at 4.05 stops.

**Under the cap that collision never happens.** A single trade needs a **10-stop draw** to breach
the firm's day, at every balance, forever. The measured p95 is 1.49 stops.

---

## 7.7 If your floor trails, none of this applies

**Everything above depends on the floor being static.**

On the FundingPips Zero account the 5 percent limit **trails your highest equity**. A trailing floor
follows you up, so banked profit stops being permanent protection and headroom never grows.

**If you are on a trailing account, this chapter is wrong for you and you must not use it.** Chapter
04's arithmetic route needs redoing on your terms, and the ramp inverts rather than shrinking.

Chapter 11's pre-launch check asks this question first, for exactly this reason.

---

## 7.8 The chapter in four lines

1. **R is the smaller of headroom over thirty and 0.50 percent of equity.**
2. **The cap binds at $26,471 on a $25,000 account**, which is inside phase 1.
3. **Your day is a tenth of your headroom.** There is no separate daily cap to check.
4. **Check that your floor is static before you use any of this.**

---

## What is established and what is not

**Arithmetic, and you can check every figure by division:** the two tables, the $26,471 crossing,
and the 3.33 percent asymptote. Also the $90,000 point, the tenth-of-headroom day, the 10-stop
threshold, and the 0.167 percent at the crossover.

**A decision, and the chapter says so:** the cap itself. It originates no number. 0.50 percent comes
from chapter 04, where three routes put it. The choice to stop the ramp at a boundary the manual
already had rests on reasoning, not on measurement.

**Not simulated, and this is the honest limit of the chapter:** **nobody simulated a fraction that
grows, and nobody simulated a funded account at all.** Chapter 04's script runs a fixed percentage
of equity between 0.90 and 1.08 of a phase's opening balance. Everything above that range is
arithmetic reasoning about an untested form. The cap exists to keep the fraction on a tested row.

**Not measured:** what the cap costs you. It bounds the fraction, not R, so size still nearly triples
by $45,000. **Nobody quantified the forgone compounding.**

**External and unverified, and it can void the chapter:** whether your maximum loss limit is static.
Section 7.7 states the consequence and chapter 11 puts the check first.

**Unknown, and blocking:** whether a withdrawal moves the floor. Section 7.6 gives the question to
ask rather than an answer to trust.
