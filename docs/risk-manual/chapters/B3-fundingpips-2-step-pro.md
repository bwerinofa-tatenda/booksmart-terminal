# Chapter B3. FundingPips 2-Step Pro

**This is the chapter with the money in it.** Everything Part A refused to make concrete becomes a
dollar amount and a lot size here.

**Read the warning before the numbers.** The plan terms below come from the operator and from two
published summaries. **They have not been confirmed against a live dashboard**, because the firm's own
pages refused every automated read attempted for this manual. Section B3.8 lists exactly which figures
are unverified and what to do about it. **Check them yourself before you trade this plan.**

---

## B3.1 The plan, in one table

| | 2-Step Pro |
|---|---|
| daily loss limit | **3 percent** |
| total loss limit | **6 percent**, and it is **static** |
| what the total limit is measured from | the **initial balance** |
| profit target, each phase | **6 percent** |
| number of phases | two |
| time limit | **none** |
| consistency rule during evaluation | **none**, on every source |
| consistency rule at payout | **unsettled**, and section B3.7 is about it |

**Three of those lines are the ones that matter, and all three are good news.**

**The floor is static**, so chapter 11 (The risk ramp) applies in full and banked profit is a permanent
cushion. **There is no time limit**, so one of the two failure modes in chapter 7 (The size of one
day) is switched off entirely and you cannot fail by being slow. **The total limit is exactly twice the
daily one**, which section B3.2 shows puts you in an interesting place.

**For contrast, because the firm sells other plans.** 2-Step Standard runs a 5 percent daily limit and
a 10 percent total, with targets of 8 and 5. **The Zero account's 5 percent limit trails from highest
equity**, and chapter B2 section B2.2 explains why that would break chapter 11. **If you are on Zero,
this chapter is not yours.**

---

## B3.2 A fresh account sits exactly on the corner

Work the whole thing at a twenty-five thousand dollar account. **Every later section uses this
account**, and section B3.6 shows how to move the arithmetic to a different size.

| | |
|---|---|
| balance | $25,000 |
| daily loss limit, 3 percent | **$750** |
| total loss limit, 6 percent | $1,500 |
| the floor, in money | **$23,500** |
| profit target, each phase | **$1,500** |

**Now compute the coordinate chapter 6 runs on.** The distance to the floor, counted in daily limits,
is fifteen hundred divided by seven hundred and fifty.

> **Your distance to the floor on day one is exactly 2.000 daily limits.**

**That is the corner.** Chapter 11 section 11.2 puts the ramp's hinge at a distance of two, and this
plan starts a fresh account precisely on it. **So the very first money you lose puts you on the
slope**, and the flat top of the ramp is a place you reach only by making money, never a place you
start.

**This is not a coincidence and it is not lucky.** It happens because the total limit is exactly twice
the daily one, and chapter 11 section 11.4 shows that the halving identity holds exactly on plans of
that shape. **The plan and the rule fit each other**, which is worth knowing but is not a reason to
relax.

---

## B3.3 One day, in money

**The worst case first**, because that is what the rule is sized against. Three trades, every one of
them losing its full stop, at a fresh account.

| trade | money at risk | as a share of the daily limit | running total |
|---|---|---|---|
| first | **$300.00** | 0.400 | $300.00 |
| second | **$240.00** | 0.320 | $540.00 |
| third | **$147.00** | 0.196 | $687.00 |
| | | | **$63 unspent** |

**The worst possible day costs you six hundred and eighty-seven dollars against a limit of seven
hundred and fifty.** That is chapter 7's guarantee in dollars: three full stops cannot breach the day,
and there is sixty-three dollars of margin left over for the overrun chapter 5 measures.

**The three hundred dollar opener is the answer to the objection that started this manual's second
version.** Two fifths of the daily limit is the daily limit divided by two and a half, and on this
account that is three hundred dollars. **Not the tiny position the first version produced.**

**Now the same day at four positions on the ramp.** As the account falls, every size falls with it.

| distance to the floor | equity | first | second | third | the day |
|---|---|---|---|---|---|
| 2.5 | $25,375 | $300.00 | $315.00 | $94.50 | $709.50 |
| **2.0, a fresh account** | **$25,000** | **$300.00** | **$240.00** | **$147.00** | **$687.00** |
| 1.5 | $24,625 | $225.00 | $180.00 | $144.00 | $549.00 |
| 1.0 | $24,250 | $150.00 | $120.00 | $96.00 | $366.00 |
| 0.5 | $23,875 | $75.00 | $60.00 | $48.00 | $183.00 |

**Read the equity column.** Every one of those rows is within fifteen hundred dollars of every other
one. **A twelve hundred dollar move down the account halves every position you take**, and that is the
ramp doing exactly what chapter 11 says it does.

---

## B3.4 One bad day takes you to the crossover

**This is the most useful single fact in the chapter.**

| | equity | distance to the floor |
|---|---|---|
| day one, before trading | $25,000 | 2.000 |
| after one maximally bad day | $24,313 | **1.084** |
| after two | $23,916 | 0.555 |
| after three | $23,713 | 0.284 |
| after four | $23,609 | 0.145 |

**One bad day moves you from the corner to the crossover.** Chapter 11 section 11.4 defines the
crossover as the point where your distance to the floor equals one full daily limit, which is the
point where one permitted day would reach the floor. **You arrive there after a single bad session**,
having lost six hundred and eighty-seven dollars out of twenty-five thousand.

**Two things follow and they pull in opposite directions.**

**The alarming one.** Two and three quarters percent of your account is the distance between a fresh
start and the point at which the firm's own daily allowance would finish you. **That is a very short
distance**, and it is short because the plan's total limit is only twice its daily one rather than
several times it.

**The reassuring one.** You never actually get there, because the ramp shrinks every position as you
fall. **After four maximally bad days you are still alive at fourteen and a half percent of a daily
limit from the floor**, and each further day costs about half of what the one before it did. Eighteen
consecutive maximally bad days brings you to within one cent of the floor and none of them breaches
it.

**Do not read the second point as safety, and here is the number that shows why.** On the seventh day
of that walk your first trade of the day is worth **five dollars and seventy-two cents**. At a
hundred-pip stop on gold that is under one hundredth of a lot, which is the smallest position most
platforms will accept. **From day seven you cannot place a trade at all**, eleven days before the
arithmetic reaches the floor.

**So the account dies before the floor does.** Chapter 7 section 7.3 and chapter 11 section 11.7 both
say this in general terms and this is the specific version: the ramp converts a fast death into a slow
one. **An account sitting above its floor with a position size below the platform minimum has failed
in the way that does not generate a notification.**

---

## B3.5 From dollars to lots

**Section B3.3 gives you a dollar amount. Chapter B1 turns it into a position.** This section does the
division for the instrument most readers of this plan will trade.

**Gold, as a contract for difference, at the three hundred dollar opener.**

| your stop, in pips | position size | rounded down |
|---|---|---|
| 50 | 0.600 | **0.60 lots** |
| 75 | 0.400 | **0.40** |
| 100 | 0.300 | **0.30** |
| 120 | 0.250 | **0.25** |
| 150 | 0.200 | **0.20** |

**The hundred-pip row is the one to hold in your head.** Three hundred dollars of risk over a
hundred-pip stop is three tenths of a lot. **That is a real position**, and a reader who was told
earlier that this method produced five hundredths of a lot was reading the first version of this
manual, which used a different rule.

**Now check the stop against the noise floor, because the sizes above are only legal if the stop
is.** Chapter 4 measured gold's thirty-minute floor five times over five months, and chapter B1
section B1.7 converts them.

| when measured | floor, in pips | the narrowest legal stop |
|---|---|---|
| March | 256 | a hundred-pip stop was **not available** |
| April | 147 | just under your 150 |
| July | 101 | 101 |

**Two consequences, and the second is the awkward one.**

**Your correct size changes with the market and not with your account.** The July floor permits nearly
three tenths of a lot. The March floor permits about twelve hundredths. Same rule, same account, same
day's budget.

**And in March there was no gold trade available at all to a reader with a hundred and fifty pip
ceiling.** A stop outside the floor needed two hundred and fifty-six pips. **The correct action was to
trade a different instrument or to take no trade**, and a reader who instead placed a hundred and
fifty pip stop was inside the noise and taking a trade chapter 4 says has no edge in it.

**Remeasure the floor monthly.** Chapter 15 section 15.2 makes it the seventh check, and this table is
why.

---

## B3.6 A different account size

**Every dollar figure in this chapter scales exactly with the balance**, because every rule in Part A
is a fraction. Multiply by your balance and divide by twenty-five thousand.

**Or compute the three that matter directly.**

| | as a fraction of your balance |
|---|---|
| daily loss limit | **3.0 percent** |
| the floor, below your starting balance | **6.0 percent** |
| first trade of the day | **1.2 percent** |
| phase target | 6.0 percent |

**The first trade of the day is one and one fifth percent of your balance.** That is two fifths of
three percent, and it is the single number worth memorising from this chapter. **On a fresh account it
is also the largest position the rule will ever let you take**, because you begin at the corner and
every other point on the ramp is below it.

**What does not scale is the instrument.** Chapter B1 section B1.6 lists the balances at which each
futures contract becomes tradeable, and a smaller account does not get a smaller contract. **At any
balance below about six and a half thousand dollars, no futures contract in this manual is available
at all**, and the contract for difference is the only vehicle that can size correctly.

---

## B3.7 The payout question, and it is live

**Chapter 12 section 12.6 raised this and section B3 is where it gets its numbers.**

**During evaluation there is no consistency rule** on any of the three sources. So a phase passed in
one very good day is not blocked.

**At payout, the sources disagree with each other.** One records no consistency rule for this plan.
One records thirty-five percent, tied to an optional daily payout cycle rather than the default weekly
one. One records forty-five percent. **The operator recalls something near forty percent and does not
believe this plan carries one at all.**

**Now the number that makes this matter.** Three winning trades in one day, at a payoff of twice the
risk, from a fresh twenty-five thousand dollar account:

| trade | risk | won | equity after |
|---|---|---|---|
| first | $300 | $600 | $25,600 |
| second | $420 | $840 | $26,440 |
| third | $588 | $1,176 | **$27,616** |

**That day banks two thousand six hundred and sixteen dollars, which is a hundred and seventy-four
percent of the phase target.** The phase is over, in one session, with two hundred and seventy-two
percent more profit than it needed.

**So your best single day would be a hundred percent of your profit**, against recorded thresholds of
none, thirty-five percent and forty-five percent. **A reader who passes a phase in one day may find
his payout delayed**, and he will not have broken any rule he was told about.

**Why the manual can leave this unsettled without leaving you exposed.** A consistency breach delays a
payout. **It does not close an account.** So the cost of being wrong here is time and irritation
rather than the account, which is the one category of risk this manual is willing to leave open.

**What to do about it.** Find your payout cycle on your dashboard, because that is the fact that
decides it. **And if you want to spread profit over more days deliberately, section 0.4's ratchet rule
permits it**, because trading less on a day you are already far ahead is an argument in the direction
the manual always allows.

---

## B3.8 What has been verified and what has not

**This section exists because chapter B2 section B2.4 says a chapter should mark its own unverified
figures rather than present a clean sheet.**

| | status |
|---|---|
| the plan is 2-Step Pro | **confirmed** by the operator |
| 3 percent daily, 6 percent total, static | **unverified**. Two published summaries agree. No FundingPips page was ever successfully read |
| 6 percent phase target, both phases | **unverified**, same source. The operator's own worked example is consistent with it |
| no time limit | **unverified**, same source |
| equity including floating profit and loss, on touch | **confirmed** by the operator as applying to his account |
| the consistency rule | **unsettled**. Three sources, three answers |
| the $25,000 account size | the operator's own worked example. **Yours may differ**, and section B3.6 rescales |

**How to close every one of these in ten minutes.** Open your dashboard and read the daily limit and
the total limit it displays for your own account. **A figure the platform shows about your account is
the figure being enforced on it**, which is the top of chapter B2's order of authority. Everything in
this chapter follows from those two numbers and the target.

**If your dashboard disagrees with section B3.1, your dashboard is right and this chapter is wrong.**
Rescale using section B3.6 and tell the manual.

---

## What is established and what is not

**External, unverified, and load-bearing:** every plan term in section B3.1. The operator confirmed
the plan name. **No number in that table came from the firm**, and the manual says so rather than
implying a source it does not have. Section B3.8 is the honest form of this warning and it is placed
before the reader acts, not after.

**External, and confirmed by the operator:** that the firm reads equity including floating profit and
loss, on touch, at any instant. **This is the assumption every position size in Part A rests on**, and
it is the one external fact in this chapter that has been confirmed rather than assumed.

**External, and unsettled:** the consistency rule in section B3.7. Three sources give three answers
and the manual prints all three rather than choosing.

**Arithmetic:** every dollar figure in sections B3.2 through B3.6, and the winning day in section
B3.7. Each is Part A's rule applied to the terms in section B3.1, computed rather than estimated.
**They are exactly as reliable as those terms**, which is the point of section B3.8.

**Arithmetic, and it corrects an earlier draft of this chapter.** The drawdown walk in section B3.4
runs eighteen days to the floor, not the forty-two an earlier version printed. **The number that
matters is not either of them.** It is day seven, where the first trade of the day falls below the
smallest position the platform will accept, and that is the day the account stops working.

**Measured:** the gold noise floors in section B3.5, which are chapter 4's five monthly measurements.
**March rests on seven trading days** and is the weakest of them.

**Convention, and checked:** the gold contract for difference at a hundred ounces to a lot and ten
dollars to a pip. Chapter B1 verified this against a worked example from the operator's own platform.

**Not measured, and it matters:** the payoff of two times the risk used in section B3.7. It is the
operator's target and not a measurement, so that table shows what the rule permits rather than what
you will achieve. **Section 0.4's ratchet rule binds it**, which is why the section uses it to warn
about a payout delay and never to argue for a larger position.

**Not measured, and it matters:** your own spread, commission and financing on this plan. Chapter B1
section B1.8 lists them. **Every dollar figure in this chapter is gross**, and the margin of
sixty-three dollars at the foot of section B3.3 is the first thing your costs will eat into.

**What this chapter deliberately leaves out.** The inactivity rule, the prohibited-strategy list and
the news restrictions. **They exist and they can close an account for something other than losing
money**, which chapter 12 section 12.7 covers as a class. They are not printed here because no source
for this plan was verified well enough to print, and a half-remembered prohibition is worse than a
stated gap.
