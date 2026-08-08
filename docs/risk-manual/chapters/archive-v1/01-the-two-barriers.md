# Chapter 1. The two barriers

Everything in this manual comes from this chapter. It is all arithmetic. You can check every figure
here with a calculator, and you should.

The worked account is a $25,000 FundingPips 2-Step Pro. Section 1.7 tells you how to replace these
numbers with your own.

---

## 1.1 Your account has two lines

**The daily loss limit.** Three percent of the higher of your opening balance and your opening
equity. On $25,000 that is $750. It resets every day.

**The maximum loss limit.** Six percent of the balance your account started with. On $25,000 that is
$1,500, so the floor sits at $23,500. **It never moves.**

Touch either line and the firm closes the account. There is no next trade, and it does not matter
what your analysis was worth.

Most traders read the daily limit as the important one, because it is the one they meet first. It is
the less important one. Section 1.5 shows why.

**A Pro account is tighter than a Standard one in both directions.** Standard gives 5 and 10. Pro
gives 3 and 6. Every dollar figure in this manual is smaller for that reason, and the shape of the
arithmetic does not change at all.

---

## 1.2 The trigger is equity, and it fires the instant price touches

Three words decide everything else in this manual.

**Equity.** Not your balance. Not your closed trades. Your balance plus the profit and loss of every
position you have open right now.

**On touch.** The firm does not wait for you to close. It does not wait for the end of the day. The
moment equity reaches the line, the firm closes the account.

**At any instant.** For any length of time. One tick is enough.

---

## 1.3 So your stop does not protect your account

This follows directly, and it is the sentence most traders never reach.

Your stop controls what a trade **closes** at. The firm measures what your equity **touched**. Those
are different numbers, and they are not close.

> **A trade that reached its target still broke the account, if the worst instant on the way there
> touched the line.**

Read that again. The account can end on a trade you won.

This is not a theoretical worry. Chapter 04 measures it. On winning gold trades the price went
against the trader by a median of 0.28 of the stop distance. One winner in twenty went 0.87 of
the way to the stop before it turned. Losing trades traded **past** the stop, by a median of 0.08
of the stop distance and by 3.05 of it in the worst case measured.

So the quantity that ends your account is not the loss you planned. It is the deepest point the
trade ever showed.

---

## 1.4 The two lines are not the same kind of thing

This is the difference the rest of the chapter turns on.

| | maximum loss limit | daily loss limit |
|---|---|---|
| measured from | the balance you started with | the higher of today's opening balance and opening equity |
| moves? | **never** | every day |
| fixed in | dollars | percent |

The maximum limit is a fixed number of dollars. The daily limit is a percentage of a balance that
falls as you lose.

**So as the account loses, the two lines move toward each other.** The floor stays where it is. The
daily allowance shrinks.

---

## 1.5 The crossover, and it arrives early

Watch what happens as the balance falls.

| balance | today's daily limit | headroom to the floor | full-limit days to breach |
|---|---|---|---|
| 26,000 | 780 | 2,500 | 3.21 |
| 25,000 | 750 | 1,500 | 2.00 |
| 24,500 | 735 | 1,000 | 1.36 |
| **24,226.80** | 726.80 | 726.80 | **1.00. One permitted day breaches** |
| 24,000 | 720 | 500 | 0.69 |

At $25,000 you have two full bad days before the floor. At $24,227 you have one, exactly, and no
more.

**The crossover is at $24,226.80. That is 3.09 percent below where you started.**

Below that balance you can obey the firm's daily limit exactly, to the cent. You can still lose the
account on a single day the firm permitted.

### The general form, which is easier to remember

Call the daily limit $D$ and the maximum limit $M$, both as fractions of your starting balance. The
crossover sits at a drawdown of:

$$(M-D)\,/\,(1-D)$$

On 3 and 6 that is $0.03 / 0.97$, which is 3.09 percent. On a 5 and 10 account it gives 5.26
percent. The formula reproduces both, which is how you know it is the formula and not a coincidence.

Now express the same crossover in units of the daily limit itself. It becomes $(M-D)/D(1-D)$.

> **When the maximum limit is exactly twice the daily limit, the answer is always just over one.**
> On 3 and 6 it is 1.03 daily limits. On 5 and 10 it is 1.05.

Both FundingPips plans have that shape. So does most of this industry.

### One crossover, not two

Chapter 07 shrinks your size as the account falls. It reaches **half** its starting fraction at a
balance of its own. That balance is $24,226.80, and it is the same balance as the one above.

**The two are the same whenever the maximum limit is twice the daily limit.** That is arithmetic and
you can check it. Set the maximum to 10 and the daily to 4, and the two part company at once, which
is how you know the doubling is what does the work.

So the point where the firm's own limit turns lethal is the point where your size has already
halved. **The rule meets the hazard exactly, and nobody arranged that.** It falls out of the shape
of the plan.

---

## 1.6 What the crossover proves

**The firm's daily limit is a boundary. It is never a budget.**

It tells you the point at which the firm stops tolerating you. It says nothing at all about how much
you should risk. Past the crossover it does worse than that. It permits an amount of loss that ends
the account.

A limit you can obey and that still ends you does not protect you.

So you need a daily limit of your own, and it has to be a real one. **Chapter 05 sets it at three
trades of 0.20 percent, which is 0.60 percent, or 20 percent of the firm's line.** Do not take your
daily budget from this chapter. Take it from chapter 05.

### The maximally bad day, in three steps

Start at 100. Take the full permitted loss three days running.

| day | opens at | firm permits | closes at |
|---|---|---|---|
| 1 | 100.00 | 3.00 | 97.00 |
| 2 | 97.00 | 2.91 | 94.09 |
| 3 | 94.09 | 2.82 | **breaches at 94.00** |

On day three the firm permits 2.82 and the account can only survive 0.09. **Your real limit on day
three is 0.096 percent of the balance, and the firm will happily let you lose thirty-one times
that.**

The same sequence on a Standard account reaches the floor on day three as well, and it permits
eighteen times the survivable loss. **Pro is the harsher of the two**, because a tighter maximum
limit and a tighter daily limit do not shrink at the same speed.

---

## 1.7 Three numbers to read off your own dashboard

Do not inherit these from this manual. Read them, write them down, and check them again after any
change to your account.

**1. Is your maximum loss limit static or trailing?** Static means it holds at a level set by your
starting balance. Trailing means it follows your highest equity. **If it trails, chapter 07 is wrong
for you**, because banked profit stops being permanent protection. Chapter 01's crossover also
changes shape.

**2. What is the daily limit measured from?** The balance you opened with, the higher of opening
balance and opening equity, or your peak equity during the session. **If it tracks peak equity, then
giving back profit can breach you**, which is a much nastier rule than the one this manual
describes.

**3. When does the day reset, in your own time zone?** Chapter 09 explains why the answer matters
more than it looks.

**Here is what this manual expects those answers to be, so that you can compare.** The maximum limit
is static. The daily limit is measured from the higher of the opening balance and the opening
equity, so giving back an intraday profit does not breach you. The reset is 00:00 platform time,
which is midnight where the operator sits.

**Two published sources agree on all three and neither of them is your dashboard.** The firm's own
help pages refused every automated read attempted for this manual. So the check above is still
yours, and it costs a minute.

---

## What is established and what is not

**Arithmetic, and you can check all of it:** the crossover at 3.09 percent, the general formula, the
identity between the two crossovers, the three-day sequence, and the 0.096 percent real limit on day
three.

**Facts about how the account operates:** the two limits, the equity trigger, and the reset. Two
published summaries of the Pro plan agree on them and the operator confirmed the plan and the
trigger. **Section 1.7 is the check you perform yourself.**

**Measured here:** the excursion figures quoted in section 1.3. Chapter 04 gives them properly, with
their samples and their limits.

**Reasoned:** section 1.6. The claim that a boundary is not a budget is an argument, not a
measurement. It carries no number of its own, and the numbers around it are arithmetic.

**Not measured, and it matters:** whether your firm applies the rules the way the published pages
describe them. Section 1.7 exists because nobody can close that gap for you.
