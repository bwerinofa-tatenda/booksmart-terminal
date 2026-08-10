# Chapter 15. The desk protocol

> *The volume and complexity of what we know has exceeded our individual ability to deliver its
> benefits correctly, safely, or reliably.*
>
> Atul Gawande, *The Checklist Manifesto: How to Get Things Right* (2009)

Every rule in Part A was settled while nothing was at stake, and every one of them is applied later,
under conditions nothing like the ones that settled it. The gap between the two is where a rule that
is correct stops being a rule you follow.

Between a rule you accept and an action you take stand four layers, each settling one thing and
leaving the rest to the one below:

1. Every other chapter in Part A argues its case and fixes what the right decision is. It fixes
   nothing about the moment you take it.
2. Chapter 13 (Emotional risk) fixes the moment: in advance, with nothing open and nothing at stake.
   It leaves open how a decision taken then reaches the session it governs.
3. Memory is the usual carrier, and it is the one that moves, because a habit changes with your state
   and a written line does not. Paper leaves open which items earn a place on it, and chapter 13
   gives the test: an item you can check before the order rather than only after.
4. Under all of it lies the question no item asks, which is whether you ran the items at all. Only a
   record answers that.

The third layer and the fourth are this chapter's. It carries no numbers of its own; every figure in
it belongs to an earlier chapter.

Read the other chapters once; sections 15.2 to 15.5 run in the order a session does, and they are
meant to be read while one is running.

---

## 15.1 Why a written protocol

You already own all of this. You read the arguments once, and on an ordinary morning you could
recite them without looking. The trouble is that the moment an item matters is never an
ordinary morning. It's the trader from chapter 6 (The size of one position), two losses down and
late in the session, looking at the trade that finally looks like the one.

A habit changes with your state. A written protocol doesn't. That's the whole argument for putting
one on paper, and it's why the items below are lines to read rather than things to remember.

Chapter 13 (Emotional risk) gives the test that decides what earns a place here. A rule you can
check before the order is a rule. A rule you can only check afterwards is a report. **Every item
below is a rule.**

An item can feel unnecessary. That feeling isn't evidence against it. It shows the day is going
well.

---

## 15.2 Before the session

The screen is on and nothing on it matters yet. Six checks first. Write the first four down, and
allow about five minutes.

| # | do this | from |
|---|---|---|
| 1 | Write your equity. Not your balance. | chapter 1 (The words this manual uses) |
| 2 | Compute today's daily limit from that equity. | chapter 2 (The two barriers) |
| 3 | Subtract the floor from your equity. Write the answer down. | chapter 2 |
| 4 | Divide that answer by today's daily limit. That's your distance. | chapter 6 |
| 5 | Write today's noise floor for each product you trade. | chapter 4 (The stop is a measurement) |
| 6 | Write the reset time. Check the calendar. | chapter 14 (Operational risk) |

**Checks 3 and 4 save the account**, and they're the ones traders skip. Your distance shrinks fastest
on the days you least want to do arithmetic.

**Once a month, add a seventh check.** Measure the noise floor again. Gold's floor moved by a factor
of about two and a half in five months, so a floor from last quarter isn't a floor.

---

## 15.3 Before each trade

The level is there, the entry is obvious, and your hand is already moving towards the order ticket.
This is the list that goes in between.

The trader manual has its own list for this moment. Ask its questions 1 and 4 first. Its questions 2
and 3 are replaced by the six below, and so are that manual's sections 9.3 and 9.4. **This manual owns your
size and your daily limit.**

Then six account questions.

1. **Which trade of the day is this?** If the answer is four, there's no trade.
2. **Do you hold another position?** If you do, close it first. If you can't close it, there's no
   trade.
3. **Recompute your headroom.** Subtract every closed loss. Subtract every open position at its
   stop. Add back every closed win.
4. **Compute three sizes and take the smallest.** They're in the block below.
5. **Is the stop outside the noise floor?** If the stop has to go inside it, there's no trade.
6. **Is the time to the reset or the weekend shorter than your longest recent trade?** If it is,
   there's no trade. Your log holds that number.

**The three sizes, from chapter 6.**

- Two fifths of today's daily limit. This one applies to the first trade of the day only.
- Seventy percent of the headroom left today.
- A fifth of your distance to the floor, in money.

Then convert. Divide the money at risk by the stop distance, and round the size down.

**If the size falls below your platform's minimum, there's no trade.** Chapter 3 (One unit, every
vehicle) explains that wall.

---

## 15.4 During the trade

The order is filled and your job has changed. You were reading the market up to the click; now
you're watching a position that's already sized and already stopped. Four rules, and nothing else
belongs in here.

1. **Don't move the stop against yourself.** Not once.
2. **Don't cut at a quarter of the stop.** Chapter 9 (Getting out before the stop) measured what
   that costs.
3. **Past half and up to nine tenths, you may cut.** Chapter 9 gives the two reasons.
4. **Past nine tenths, hold.** Chapter 9 rules on it.

A winner sometimes draws deep. About one winner in eleven passes three quarters of its stop.

Rules 3 and 4 are the only permitted early exits, and chapter 9 carries the measurement.

One thing isn't a rule here, because item 4 of section 15.3 already enforces it by arithmetic: an
earlier trade must not change this one.

---

## 15.5 After the session

The last position is closed and you want to be away from the desk. Four steps, and allow five
minutes.

1. **Write your closing equity.**
2. **Compare it against your opening equity.** Name every movement that wasn't a trade.
3. **Did you break a rule?** If you did, write one sentence now, before the next session.
4. **Fill in the log.**

---

## 15.6 The log

One row for each trade and one row for each day. Use whatever you already have.

**For each trade.**

| field | why it exists |
|---|---|
| date and time opened | so you can find the trade again |
| time closed | it gives you your longest recent trade, which question 6 needs |
| product and direction | the short side is a separate question |
| trade number today | this is the field that enforces the three-trade count |
| equity at entry | the audit trail for your size |
| distance to the floor at entry | the coordinate the rule runs on. Chapter 11 |
| money at risk | the number every rule is written in |
| stop distance | so you can check the stop against the noise floor |
| size | it has to equal the money at risk divided by the stop distance |
| result, in units of risk | this compares across months. Money doesn't |
| **worst point, in units of risk** | **the number the firm reads. See below** |
| rule broken, if any | the cheapest control in the manual. Chapter 13 |

**For each day.**

| field | why it exists |
|---|---|
| opening and closing equity | today's daily limit comes from the first of them |
| distance to the floor at open | your position on the ramp. Chapter 11 |
| trades taken | three or fewer, always |
| worst equity of the day, as a share of the daily limit | it shows how close you came |
| movements that were not trades | Chapter 14 |

### The field you will skip

**Worst point, in units of risk.** It's the hardest field to fill, and it's the only one that
measures what ends accounts.

Chapter 5 (What the account actually watches) makes the case with a day that looks fine. You close
one loss of one unit. Then a winner first draws nine tenths of a unit against you before it works.
Your book shows a profit for the day.

**Your worst equity was nearly two units down.** A log without this field shows you a green day, and
hides how close you came.

Record the platform's own low-water mark where there is one. Where there isn't, record your estimate
and mark it as an estimate.

---

## 15.7 The weekly review

Once a week, twenty minutes, with no position open.

1. **Count the days you took a fourth trade.** The target is zero.
2. **Check each size against the rule.** A mismatch is an arithmetic error or a silent decision.
3. **Compare your worst-point column against chapter 5.** About one winner in eleven passes three
   quarters of its stop. A higher rate can mean your stops are too tight.
4. **Read your rule-break sentences again.** A break now and then is a person. A break every session
   is a system problem.
5. **Write your distance to the floor.** Chapter 11 (The risk ramp) tells you what that number
   means.

One caution on the third item. The one-in-eleven figure was measured on trades whose stop sat on the
noise floor, so a wider stop should show a lower rate for that reason alone. How the rate scales with
stop width is unmeasured.

This review doesn't judge your method. Chapter 10 (Losing runs and what is normal) shows that no
number available to you can. What it checks is whether you ran the rules, and that's a question you
can answer.

---

## What is established and what is not

**Reasoned, carrying no numbers of its own:** the protocol itself. Every item above can be checked
before the event it governs, which is chapter 13's test and the only argument this chapter makes.

**Borrowed figures, each with its own source.** The three sizes come from chapter 6. The three-trade
count comes from chapter 7 (The size of one day). The noise floor and its factor of about two and a
half over five months come from chapter 4. The one-winner-in-eleven figure comes from chapter 9,
measured at a stop sitting on the noise floor. The four during-trade rules are chapter 9's three
bands, and section 9.3 states which of them the data actually establishes.

**One correction this chapter carries.** An earlier draft said a winner "often" reaches three
quarters of its stop. It's about one in eleven, which is the figure the weekly review already used,
and "often" pointed the reader towards holding at exactly the depth where chapter 9's section 9.2
measures the trade as nearly finished.

**Not measured:** whether keeping this log improves anything. **No data in this project describes a
trader**, so the manual has no way to show that a protocol changes behaviour. The log rests on a
weaker and honest basis. It records the quantities the rules use, so a rule break becomes visible
instead of remembered.

**Not measured:** what the protocol costs you. Question 6 in section 15.3 declines trades that could
win, and the weekly review costs time every week. Neither cost is quantified.

**What this chapter deliberately leaves out.** Every money amount, every lot size and every firm
constant, including the reset hour. The hour belongs to your firm rather than to the method, so
section 15.2 tells you to write it down and this chapter doesn't print it.
