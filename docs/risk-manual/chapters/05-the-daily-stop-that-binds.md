# Chapter 5. The daily stop that actually binds

Chapter 04 gave you the size of one trade. This chapter gives you the size of one day.

They are different questions. A trader who sizes every trade correctly and then takes eleven of them
has not followed chapter 04. He has taken eleven correct positions in one direction, which is one
large incorrect position.

---

## 5.1 The firm's daily limit is not a daily stop

Chapter 01 established this and it is worth one line here.

**Below 3.09 percent down, you can obey the firm's daily limit exactly and still lose the account on
a single permitted day.** So the firm's number cannot be your number. You need one of your own, and
it has to sit far inside theirs.

---

## 5.2 Your day is three trades

> **Three trades. One R each. Then the day is over, win or lose.**
>
> At 0.20 percent per trade that is **0.60 percent of the account**. The firm will let you lose
> three.

You stop at **20 percent of the firm's line**. Their 3 percent is exactly 15R at this size. Yours is
3R.

**This is not a new choice and it is not caution for its own sake.** Three trades a day is what the
simulation in chapter 04 modelled. The 57.5 percent in that table is the score of a three-trade day.
A trader who takes chapter 04's fraction and then trades six times a day does not run the tested
rule. He does not know what he runs.

**The count is the rule. Not the money.** Count trades, because you can count trades before you take
them. Money is only knowable afterwards.

---

## 5.3 Why the day ends on the count and not on the loss

There are three ways to close a day and only one of them works.

| rule | why it fails |
|---|---|
| Stop after losing X dollars | You cannot know you have lost X until you have. The stop arrives late |
| Stop when you feel done | Feeling done and being done are unrelated. Chapter 08 covers this |
| **Stop after three trades** | **Known in advance. Countable. Nothing to judge** |

A rule you can check before the order is a rule. A rule you can only check afterwards is a report.

**Three trades taken, not three trades lost.** A day of three winners is also over. This surprises
people and it is deliberate. The trade count is your exposure budget, and a winner used exposure
just as a loser did. Section 5.5 makes that precise.

---

## 5.4 After the second loss, the day is arithmetically closed

At a payoff of 1.67R, here is what each state costs to repair.

| after | you are down | wins needed to reach flat | trades left in the day |
|---|---|---|---|
| 1 loss | 1R | 0.60 | 2 |
| **2 losses** | **2R** | **1.20** | **1** |
| 3 losses | 3R | 1.80 | 0 |

Read the second row. After two losses you need 1.2 winning trades and you have one trade left. **One
win takes you to minus 0.33R, not to flat.**

**So you cannot make a two-loss day green.** The arithmetic closed it before you did.

This matters because it is the exact moment a trader reaches for a fourth trade. He is not greedy.
He wants to get back to flat, and that feels responsible. **He cannot reach that number, and the
fourth trade is how a 0.60 percent day becomes a 3 percent day.**

Print this row somewhere you can see it.

**Note what this does not say.** It does not say to stop after two losses. Your third trade is a
normal trade at a normal size and you should take it if the setup is there. It says that the *day*
is already decided, so nothing about that third trade should change because of the two before it.

---

## 5.5 You spend R when the trade opens

Chapter 04 stated this and the day-count depends on it.

**A winning trade does not refund its R.** The account carried that R for the whole life of the
position. The firm reads equity at every instant of it.

**Worked.** You lose 1R. Then you win a trade that first drew 0.9R against you. Your book says plus
0.67R. Your worst equity that day was **minus 1.9R**, and that is the number the firm read.

The measured draws in chapter 06 say 0.9R against you on a winner is not unusual. The median winner
touched 0.28 of its stop and nearly one in ten touched 0.72 or more.

**So a day of three winners still spent three R of exposure.** That is why the day ends at three
trades regardless of the result.

---

## 5.6 The day at the account level

Three full-loss days in a row, on a fresh $25,000 account.

| after | balance | down from start | firm's daily limit that day | you used |
|---|---|---|---|---|
| day 1 | 24,850.00 | 0.60% | $750.00 | $150.00 |
| day 2 | 24,715.00 | 1.14% | $745.50 | $135.00 |
| day 3 | 24,593.50 | 1.63% | $741.45 | $121.50 |

Compare this against chapter 01's maximally bad day, where a trader who used the firm's whole limit
breached on day three.

**At 0.60 percent a day it takes eleven consecutive full-loss days to reach the floor.** Not three.
And an eleven-day losing streak of that shape is not something the account will hand you quietly.
Chapter 06 tells you what a normal bad run looks like, so you can tell the two apart.

---

## 5.7 What your day costs, in a drawdown and in profit

Section 5.2 gave the day as three trades of 0.20 percent, which is 0.60 percent of equity. That is
the figure at a fresh account. The rule underneath it is better than the figure, and it splits into
two forms at your starting balance.

Chapter 04's rule sets R at one thirtieth of your headroom, up to a cap of one five-hundredth of
equity. Below your starting balance the headroom half binds, and **three of those is exactly one
tenth of your headroom**.

| equity | headroom to the floor | your day costs | that is |
|---|---|---|---|
| **25,000** | 1,500 | **$150** | 0.60% of equity. Both forms meet here |
| 24,500 | 1,000 | $100 | 0.41% |
| 24,000 | 500 | $50 | 0.21% |
| 23,800 | 300 | $30 | 0.13% |

**So ten maximally bad days always stand between you and the floor.** A tenth of something never
reaches zero, so **a trader who obeys this cannot breach the maximum limit at all**. The firm's own
rule does not have that property past the crossover. That is the whole reason this chapter exists.

**Above your starting balance the tenth-of-headroom form stops being true.** The cap binds there and
your day becomes a flat 0.60 percent of equity, which is one fifth of the firm's line. Do not carry
the tenth upward. At $33,571 a tenth of headroom already equals the firm's entire daily limit, and
that is only 1.34 times your starting balance. **Chapter 07 section 7.5 owns both forms** and you
should read it before your account first goes into profit.

---

## 5.8 The day in five lines

1. **Three trades. Then stop.** Taken, not lost.
2. **One R each.** No trade is larger than another because of what came before it.
3. **Two losses close the day.** The third trade is still normal. There is no fourth.
4. **A winner spends its R too.** Count exposure, not results.
5. **Below your starting balance the day is a tenth of your headroom.** At or above it, 0.60
   percent of equity. Chapter 07 section 7.5.

---

## What is established and what is not

**Arithmetic, and you can check all of it:** the recovery table in 5.4, the three-day account table
in 5.6, the eleven-day figure, and the headroom table in 5.7.

**Corrected twice on 2026-08-07, the day of the first draft.** Section 5.7 first capped the day at
one fifth of headroom, which under the actual rule can never bind. The replacement then dropped the
limit off the tenth-of-headroom form. That form is **false above your starting balance**, where it
grows to the firm's whole daily limit by $33,571. Both errors came from pricing the day against a
shorthand instead of against the rule. The section now carries both forms and chapter 07 section 7.5
is the reference.

**Rebuilt the same day for 2-Step Pro.** Every dollar figure in this chapter previously priced a
2-Step Standard account at 5 and 10. **The eleven-day count did not change**, because the rule and
the floor shrink together.

**The eleven-day figure in 5.6 is the shorthand, and it is the pessimistic side.** Under the rule
each full-loss day costs a tenth of what remains, so the floor stays untouched. Fourteen such days
leave you 4.63 percent down with $343 in hand. Chapter 07 section 7.6 gives the table. The
eleven-day number stays here because it is easier to hold in your head.

**A modelling parameter, promoted to a rule:** three trades a day. It is what the chapter 04
simulation assumed, so chapter 04's number is only true inside it. **Nobody tested whether three is
the best number.** The simulation tests it as an input, not as an answer.

**Reasoned, carrying no number:** section 5.5. It follows from the account reading equity on touch.

**An assumed input:** the 1.67R payoff in 5.4. It comes from the operator's worked example of a
200-pip target against a 120-pip stop, and nobody measured it on this system. A different payoff
moves the row where the day closes.

**Not measured, and it matters:** whether stopping at three trades costs you the fourth trade's
profit. It might. Nothing here measures the value of the trades a daily stop prevents, and the
manual is honest that this rule buys survival with opportunity.
