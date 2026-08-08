# Chapter 10. The desk protocol

This chapter turns the rest of the manual into a routine you can run.

**Use it during a session.** Chapter 00 said this is the one chapter written to be open on the desk
rather than read once. Everything in it is a check you can perform before the thing it governs
happens.

Nothing here is new. Every line points at the chapter that argues for it.

---

## 10.1 Why a written protocol and not a habit

A habit runs on the state you are in. A protocol runs the same way in every state.

Chapter 08 gave the test. **A rule you can check before the order is a rule. A rule you can only
check afterwards is a report.** Every item below is in the first group.

If an item ever feels unnecessary, that is not evidence it is unnecessary. It is evidence the day is
going well.

---

## 10.2 Before the session

Six checks. They take about five minutes and four of them are numbers you write down.

| # | check | from |
|---|---|---|
| 1 | **Equity**, not balance. Write it | ch 04 |
| 2 | **Headroom** = equity minus the static floor. Write it | ch 04 |
| 3 | **R** = the smaller of headroom over 30 and equity over 500 | ch 07 |
| 4 | **Today's budget** = 3R. Compute it once, from the morning R | ch 05 |
| 5 | **The current noise floor** for your product, in points | ch 03 |
| 6 | **Reset time today**, and what is on the calendar | ch 09 |

**Check 2 is the one people skip and it is the one that saves the account.** Headroom is what sets
R, and it shrinks fastest exactly when you least feel like doing arithmetic.

**A seventh check, once a month.** Re-measure the noise floor. Gold's halved in four months, so a
floor from last quarter is not a floor.

---

## 10.3 Before each trade

**Part 9 of the trader manual owns the trade questions.** Ask those first. They are about the trade.

Then five account questions. They are about the account and they are this manual's.

1. **Which trade of the day is this?** If the answer is four, there is no trade.
2. **Do you have another position open?** If yes, there is no trade.
3. **Is R still correct?** Equity moved during the session, so headroom moved. Recompute R.
4. **Is the stop outside the current noise floor?** If it has to go inside, there is no trade.
5. **Will this be open at the reset or over the weekend?** If yes, there is no trade.

**Then compute the size and round down.** R, divided by the stop in points, divided by 100.

**If the size is below your minimum tradable amount, there is no trade.** Chapter 02.

---

## 10.4 During the trade

Three rules and nothing else.

- **The stop does not move against you.** Ever. A widened stop doubles R after the fact.
- **A drawdown to three quarters of the stop is an ordinary winner.** Chapter 06 measured it. Leave
  it alone.
- **Nothing about this trade changes because of the trades before it.**

---

## 10.5 After the session

Five minutes. Four of them are the log.

1. **Closing equity.** Write it.
2. **Did anything move equity that was not a trade?** Financing, fees, corrections. Chapter 09.
3. **Did I break a rule?** If yes, name it in one sentence. **Write that sentence before the next
   session starts.** Chapter 08.
4. **Fill in the log.**

---

## 10.6 The log

One row per trade, plus one row per day. Keep it in whatever you already use.

**Per trade.**

| field | why it exists |
|---|---|
| date and time in | Lets you find the trade later |
| product and direction | The short side is a separate question. Chapter 06 |
| trade number today | The only field that enforces the daily stop |
| equity at entry | R is a fraction of this, so it is the audit trail for size |
| R in money | The one number every rule is written in |
| stop in points | Lets you check the stop against the floor after the fact |
| size in lots | Should equal R divided by stop divided by 100 |
| result in R | Not in money. R is comparable across months and money is not |
| **worst point in R** | **The number the firm reads. See below** |
| rule broken, if any | Chapter 08's cheapest control |

**Per day.**

| field | why |
|---|---|
| opening and closing equity | The daily limit is computed from the first one |
| headroom at open | Feeds tomorrow's cap |
| trades taken | Three or fewer, always |
| worst equity of the day, in R | The only figure that shows how close you came |
| non-trade movements | Financing and fees, from chapter 09 |

### The one field you will want to skip

**Worst point in R.** It is the hardest field to fill and it is the only one that measures the thing
that actually ends accounts.

Chapter 04 gave the worked case. One closed loss of 1R, then a winner that first drew 0.9R. Your
book shows plus 0.67R. **Your worst equity was minus 1.9R.** A log without this field would show you
a green day and hide how close it came.

Record it from the platform's own low-water mark if it has one. If it does not, record your estimate
and mark it as an estimate.

---

## 10.7 The weekly review

Once a week, twenty minutes, with no position open.

1. **Count the days you took a fourth trade.** The target is zero. This is the single best predictor
   of whether the account survives.
2. **Compare each trade's size against R divided by stop divided by 100.** Any mismatch is either an
   arithmetic slip or a decision you made without noticing.
3. **Compare the worst-point column against chapter 06's distribution.** Winners drawing past 0.72
   of the stop should be about one in ten. Many more than that means your stops are too tight for
   the current floor.
4. **Re-read your rule-break sentences.** One a month is a person. One a week is a system problem.
5. **Recompute headroom, and find yourself against the crossover.** Chapter 07. You never have to
   act on it, because R already fell to 0.100 percent by the time you arrive. Know where you are.

**What the review is not for.** It is not for judging whether your method works. Chapter 06 states
that no number available to you can answer that inside an evaluation. The review checks whether you
ran the rules, which is a question you can actually answer.

---

## What is established and what is not

**Reasoned, carrying no numbers of its own:** the protocol itself. Every routine above is
constructed so that each item is checkable before the event it governs, which is chapter 08's test.

**Borrowed numbers, each with its own source.** The size formula comes from chapters 04 and 07.
Three trades come from chapter 05, and its two day forms from chapter 07 section 7.5. The noise
floor comes from chapter 03. The 0.72 draw figure comes from chapter 06, and the crossover from
chapter 01.

**Not measured:** whether keeping this log improves anything. **No data in this project describes a
trader**, so the manual cannot show that a protocol changes behaviour. The log rests on a weaker and
honest basis. It records the quantities that the rules use, so a rule break becomes visible instead
of remembered.

**Not measured:** what the protocol costs you. Rule 5 in section 10.3 declines trades that could
win, and the weekly review costs time. Nobody quantified either cost.
