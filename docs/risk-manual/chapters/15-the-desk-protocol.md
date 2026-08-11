# Chapter 15. The desk protocol

> *I always say that you could publish trading rules in the newspaper and no one would follow them.
> The key is consistency and discipline.*
>
> Richard Dennis, quoted in Jack D. Schwager, *Market Wizards* (1989)

Everything this manual has settled can be right and still change nothing you do at the screen. An
account is ended by what you did in a session, not by what you had decided before it.

By the time you reach this page the deciding is over. Part A has fixed the stop distance, the money
one position may risk, what a day may spend and when a trade may be ended early; chapter 14
(Operational risk) added what the machinery around a trade can do to any of it. Chapter 13
(Emotional risk) then fixed where decisions like these are best taken, which is anywhere except
inside the session they govern.

What none of that fixes is delivery. A decision taken on a quiet morning has to reach a trade you
are looking at hours later, in whatever state that trade has put you in, and what carries it there
is the one part of the design no earlier chapter had to name. Memory is the usual candidate, and
section 15.1 rules on it.

Beneath the lists that follow sits a question none of their items can ask about itself: whether you
ran them at all. A list says what to do and stops there. This chapter owns the carrier and the
record that answers for it, and it introduces no measurement of its own.

Sections 15.2 to 15.5 run in the order a session does, and they are the pages meant to be open while
one is running.

---

## 15.1 Why a written protocol

You already own all of this. You read the arguments once, and on an ordinary morning you could
recite them without looking. The trouble is that the moment an item matters is never an
ordinary morning. It is the trader from chapter 6 (The size of one position), two losses down and
late in the session, looking at the trade that finally looks like the one.

A habit changes with your state. A written protocol does not. That is the whole argument for putting
one on paper, and it is why the items below are lines to read rather than things to remember.

Chapter 13 (Emotional risk) gives the test that decides what earns a place here. A rule you can
check before the order is a rule. A rule you can only check afterwards is a report. Every item
below is a rule.

An item can feel unnecessary. That feeling is not evidence against it. It shows the day is going
well.

---

## 15.2 Before the session

Six checks first, while nothing on the screen matters yet. Write the first four down, and
allow about five minutes.

| # | do this | from |
|---|---|---|
| 1 | Write your equity. Not your balance. | chapter 1 (The words this manual uses) |
| 2 | Compute today's daily limit from that equity. | chapter 2 (The two barriers) |
| 3 | Subtract the floor from your equity. Write the answer down. | chapter 2 |
| 4 | Divide that answer by today's daily limit. That's your distance. | chapter 6 |
| 5 | Write today's noise floor for each product you trade. | chapter 4 (The stop is a measurement) |
| 6 | Write the reset time. Check the calendar. | chapter 14 (Operational risk) |

**Checks 3 and 4 save the account**, and they are the ones traders skip. Your distance shrinks fastest
on the days you least want to do arithmetic.

**Once a month, add a seventh check.** Measure the noise floor again. Gold's floor moved by a factor
of about two and a half in five months, so a floor from last quarter is not a floor.

---

## 15.3 Before each trade

This is the list that goes between the level and the order, at the point where the entry is obvious
and the ticket is open.

The trader manual has its own list for this moment. Ask its questions 1 and 4 first. Its questions 2
and 3 are replaced by the six below, and so are that manual's sections 9.3 and 9.4. This manual owns your
size and your daily limit.

Then six account questions.

1. **Which trade of the day is this?** If the answer is four, there is no trade.
2. **Do you hold another position?** If you do, close it first. If you can't close it, there is no
   trade.
3. **Recompute your headroom.** Subtract every closed loss. Subtract every open position at its
   stop. Add back every closed win.
4. **Compute three sizes and take the smallest.** They are in the block below.
5. **Is the stop outside the noise floor?** If the stop has to go inside it, there is no trade.
6. **Is the time to the reset or the weekend shorter than your longest recent trade?** If it is,
   there is no trade. Your log holds that number.

*The three sizes, from chapter 6.*

- Two fifths of today's daily limit. This one applies to the first trade of the day only.
- Seventy percent of the headroom left today.
- A fifth of your distance to the floor, in money.

Then convert. Divide the money at risk by the stop distance, and round the size down.

**If the size falls below your platform's minimum, there is no trade.** Chapter 3 (One unit, every
vehicle) explains that wall.

---

## 15.4 During the trade

Your job changes when the order fills. Up to that point you were reading the market; now
you are watching a position that is already sized and already stopped. Four rules, and nothing else
belongs in here.

1. **Don't move the stop against yourself.** Not once.
2. **Don't cut at a quarter of the stop.** Chapter 9 (Getting out before the stop) measured what
   that costs.
3. **Past half and up to nine tenths, you may cut.** Chapter 9 gives the two reasons.
4. **Past nine tenths, hold.** Chapter 9 rules on it.

A winner sometimes draws deep. About one winner in eleven passes three quarters of its stop.

Rule 3 is the only permitted early exit; rules 2 and 4 close the bands on either side of it, and
chapter 9 carries the measurement behind all of them.

One thing is not a rule here, because item 4 of section 15.3 already enforces it by arithmetic: an
earlier trade must not change this one.

---

## 15.5 After the session

Four steps once the last position is closed, and allow five
minutes.

1. **Write your closing equity.**
2. **Compare it against your opening equity.** Name every movement that wasn't a trade.
3. **Did you break a rule?** If you did, write one sentence now, before the next session.
4. **Fill in the log.**

---

## 15.6 The log

One row for each trade and one row for each day. Use whatever you already have.

*For each trade.*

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

*For each day.*

| field | why it exists |
|---|---|
| opening and closing equity | today's daily limit comes from the first of them |
| distance to the floor at open | your position on the ramp. Chapter 11 |
| trades taken | three or fewer, always |
| worst equity of the day, as a share of the daily limit | it shows how close you came |
| movements that were not trades | Chapter 14 |

### The field you will skip

*Worst point, in units of risk.* It is the hardest field to fill, and it is the only one that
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
3. **Compare your worst-point column against chapter 9 section 9.6.** About one winner in eleven
   passes three quarters of its stop. A higher rate can mean your stops are too tight.
4. **Read your rule-break sentences again.** A break now and then is a person. A break every session
   is a system problem.
5. **Write your distance to the floor.** Chapter 11 (The risk ramp) tells you what that number
   means.

One caution on the third item. The one-in-eleven figure was measured on trades whose stop sat on the
noise floor, so a wider stop should show a lower rate for that reason alone. How the rate scales with
stop width is unmeasured.

This review does not judge your method. Chapter 10 (Losing runs and what is normal) shows that no
number available to you can. What it checks is whether you ran the rules, and that is a question you
can answer.

---

## What is established and what is not

*Reasoned, carrying no numbers of its own:* the protocol itself. Every item above can be checked
before the event it governs, which is chapter 13's test and the only argument this chapter makes.

*Borrowed figures, each with its own source.* The three sizes come from chapter 6. The three-trade
count comes from chapter 7 (The size of one day). The noise floor and its factor of about two and a
half over five months come from chapter 4. The one-winner-in-eleven figure comes from chapter 9,
measured at a stop sitting on the noise floor. The four during-trade rules are chapter 9's three
bands, and section 9.3 states which of them the data actually establishes.

*One correction this chapter carries.* An earlier draft said a winner "often" reaches three
quarters of its stop. It is about one in eleven, which is the figure the weekly review already used,
and "often" pointed the reader towards holding at exactly the depth where chapter 9's section 9.2
measures the trade as nearly finished.

*Not measured:* whether keeping this log improves anything. No data in this project describes a
trader, so the manual has no way to show that a protocol changes behaviour. The log rests on a
weaker and honest basis. It records the quantities the rules use, so a rule break becomes visible
instead of remembered.

*Not measured:* what the protocol costs you. Question 6 in section 15.3 declines trades that could
win, and the weekly review costs time every week. Neither cost is quantified.

*What this chapter deliberately leaves out.* Every money amount, every lot size and every firm
constant, including the reset hour. The hour belongs to your firm rather than to the method, so
section 15.2 tells you to write it down and this chapter does not print it.
