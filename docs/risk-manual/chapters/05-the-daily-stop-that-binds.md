# Chapter 5. The daily stop that actually binds

Chapter 04 gave you the size of one trade. This chapter gives you the size of one day.

They are different questions. A trader who sizes every trade correctly and then takes eleven of them
has not followed chapter 04. He has taken eleven correct positions in one direction, which is one
large incorrect position.

---

## 5.1 The firm's daily limit is not a daily stop

Chapter 01 established this and it is worth one line here.

**Below 5.26 percent down, you can obey the firm's daily limit exactly and still lose the account on
a single permitted day.** So the firm's number cannot be your number. You need one of your own, and
it has to sit far inside theirs.

---

## 5.2 Your day is three trades

> **Three trades. One R each. Then the day is over, win or lose.**
>
> At 0.33 percent per trade that is **0.99 percent of the account**. Call it one percent. The firm
> will let you lose five.

You stop at **20 percent of the firm's line**. Their 5 percent is 15.2R at this size. Yours is 3R.

**This is not a new choice and it is not caution for its own sake.** Three trades a day is what the
simulation in chapter 04 modelled. The 73.5 percent in that table is the score of a three-trade day.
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
fourth trade is how a one percent day becomes a five percent day.**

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
touched 0.26 of its stop and nearly one in ten touched 0.72 or more.

**So a day of three winners still spent three R of exposure.** That is why the day ends at three
trades regardless of the result.

---

## 5.6 The day at the account level

Three full-loss days in a row, on a fresh $25,000 account.

| after | balance | down from start | firm's daily limit that day | you used |
|---|---|---|---|---|
| day 1 | 24,753 | 0.99% | $1,250 | $247 |
| day 2 | 24,508 | 1.97% | $1,238 | $245 |
| day 3 | 24,266 | 2.93% | $1,225 | $242 |

Compare this against chapter 01's maximally bad day, where a trader who used the firm's whole limit
breached on day three.

**At one percent a day it takes eleven consecutive full-loss days to reach the floor.** Not three.
And an eleven-day losing streak of that shape is not something the account will hand you quietly.
Chapter 06 tells you what a normal bad run looks like, so you can tell the two apart.

---

## 5.7 Your daily stop must sit inside your headroom

One correction to section 5.2, and it only bites when the account is already hurt.

Three trades of 0.33 percent is one percent **of equity**. As equity falls the dollar figure falls
with it, which is correct. But the floor does not move, so late in a drawdown you should check the
day against headroom rather than against equity.

| balance | headroom to the floor | a 3-day cushion | a 4-day cushion | a 5-day cushion |
|---|---|---|---|---|
| 25,000 | 2,500 | $833 | $625 | $500 |
| 24,000 | 1,500 | $500 | $375 | $300 |
| 23,500 | 1,000 | $333 | $250 | $200 |
| 23,000 | 500 | $167 | $125 | $100 |

**The rule: your day never costs more than a fifth of your remaining headroom.** At a fresh account
that is $500, and your three trades cost $247, so it does not bind. At $23,500 it caps the day at
$200 while three trades at 0.33 percent would cost $233. There it binds, and it wins.

**A trader who obeys this rule cannot breach the maximum limit.** The firm's rule does not have that
property. That is the whole reason this chapter exists.

Chapter 07 handles the same account from the other side, once there is profit in it.

---

## 5.8 The day in five lines

1. **Three trades. Then stop.** Taken, not lost.
2. **One R each.** No trade is larger than another because of what came before it.
3. **Two losses close the day.** The third trade is still normal. There is no fourth.
4. **A winner spends its R too.** Count exposure, not results.
5. **Late in a drawdown, cap the day at a fifth of headroom.**

---

## What is established and what is not

**Arithmetic, and you can check all of it:** the recovery table in 5.4, the three-day account table
in 5.6, the eleven-day figure, and the headroom table in 5.7.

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
