# Chapter B3. FundingPips 2-Step Pro

**This is the chapter with the money in it.** Everything Part A refused to make concrete becomes a
dollar amount and a lot size here.

**Read the warning before the numbers.** The plan terms below come from the operator and from two
published summaries. **They have not been confirmed against a live dashboard**, because the firm's own
pages refused every automated read attempted for this manual. Section B3.8 lists exactly which figures
are unverified and what to do about it. **Check them yourself before you trade this plan.**

---

## B3.1 The plan, in one table

This is chapter B2's nine questions, answered.

| | 2-Step Pro |
|---|---|
| daily loss limit | **3 percent** |
| what the daily limit is measured from | the **higher of the day's opening balance and its opening equity**, fixed at the reset |
| total loss limit | **6 percent**, and it is **static** |
| what the total limit is measured from | the **initial balance** |
| what the firm reads, and when | **equity including floating profit and loss, on touch, at any instant** |
| the day resets at | 00:00 platform time, UTC+3. **See the warning below** |
| profit target, each phase | **6 percent** |
| number of phases | two |
| time limit | **none** |
| activity required | **one profitable trading day per phase**, and a closed trade at least once every **30 calendar days** |
| consistency rule during evaluation | **none**, on every source |
| consistency rule at payout | **unsettled**, and section B3.7 is about it |

**Three of those lines are good news and three of them need action.**

**The floor is static**, so chapter 11 (The risk ramp) applies in full and banked profit is a permanent
cushion. **There is no deadline**, so you cannot fail by running out of time. That is a real failure
mode on plans that have one, and it is not the slow failure section B3.4 describes, which this plan
does have. **The total limit is exactly twice the daily one**, which section B3.2 shows puts you in an
interesting place.

**Now the row that can end the account with no loss at all.** A closed trade at least once every
thirty calendar days. **Chapter 12 section 12.1 says a rule of that kind cannot be survived by good
risk management and can only be known about**, which is why it is printed here rather than left in the
terms of service. Thirty calendar days is roughly twenty-two trading days, and the method produces
plenty of days with no trade in them, so it is unlikely to bite. **The cost of watching it is one line
in your weekly review.** Chapter 15 section 15.4 is where that line goes.

**And the row that is not settled.** The reset is 00:00 platform time at UTC plus three, and the
operator states that is midnight where he sits. **What is unresolved is whether the platform holds
that offset fixed or shifts it to follow New York.** A fixed offset puts the reset at 17:00 New York
under daylight saving and 16:00 under standard time, so a fixed offset cannot track the futures
maintenance break through both. Chapter 14 section 14.1 works both cases. **Re-check your own reset at
every clock change**, because the two readings differ by an hour twice a year and an hour is enough to
put a trade in the wrong day.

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
the daily one, and chapter 11 section 11.4 shows that the halving identity holds on any plan whose
total limit is **at least** twice its daily one. This plan sits on the boundary of that condition.
**The plan and the rule fit each other**, which is worth knowing but is not a reason to relax.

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
hundred and fifty.** That is chapter 7's guarantee in dollars: three full stops cannot breach the day.

**Now read the proviso as carefully as the guarantee, because chapter 7 section 7.2 says to.** The
sixty-three dollars left over is nine percent of the six hundred and eighty-seven you staked. Chapter
5 measures the median overrun past the stop at about eight percent, so the margin covers the middle of
the distribution and nothing above it. **If the overrun lands on the third trade alone it takes
forty-three percent to breach the day**, and chapter 6 section 6.3 puts a loser that bad at about one
in eleven on the S&P, one in fourteen on gold and one in eighteen on the Nasdaq.

**So $63 is not slack.** It is the whole of your protection against the one thing chapter 5 section
5.5 says does not give you a bad day but closes the account.

**The three hundred dollar opener is the answer to the objection that started this manual's second
version.** Two fifths of the daily limit is the daily limit divided by two and a half, and on this
account that is three hundred dollars. **Not the tiny position the first version produced.**

**Now the same day at four other equity levels.** Remember that the daily limit is three percent of
the balance you started the day with, so it moves too: chapter 2 section 2.4 and chapter 11 section
11.5 both say so, and the table below recomputes it for every row rather than holding it at $750.

| equity at the day's start | that day's limit | distance to the floor | first | second | third | the day |
|---|---|---|---|---|---|---|
| $25,375 | $761.25 | 2.463 | $304.50 | $314.10 | $99.85 | $718.45 |
| **$25,000, a fresh account** | **$750.00** | **2.000** | **$300.00** | **$240.00** | **$147.00** | **$687.00** |
| $24,625 | $738.75 | 1.523 | $225.00 | $180.00 | $144.00 | $549.00 |
| $24,250 | $727.50 | 1.031 | $150.00 | $120.00 | $96.00 | $366.00 |
| $23,875 | $716.25 | 0.524 | $75.00 | $60.00 | $48.00 | $183.00 |

**Below a fresh account, all three trades are set by the floor clause and not by the daily limit at
all.** That is why the bottom three rows are exact round numbers: one fifth of the distance to the
floor has no daily limit in it. The clause that binds changes as you fall, which is chapter 6's
handover happening in dollars.

**Read the equity column and then the sizes.** From $24,250 down to $23,875 is a fall of three hundred
and seventy-five dollars, and every one of the three positions is exactly halved by it. **A one and a
half percent move down this account halves everything you are permitted to do**, and that is the ramp
doing exactly what chapter 11 says it does.

---

## B3.4 One bad day almost takes you to the crossover

**This is the most useful single fact in the chapter.**

**First, where the crossover actually sits.** Chapter 2 section 2.5 gives the formula and promises
that this chapter will do the arithmetic for it. The crossover is the equity at which your distance to
the floor equals one full daily limit, which is the point at which one permitted day would reach the
floor. On this plan that is:

> **$24,226.80**, which is **3.09 percent** below your starting balance. At that equity the daily
> limit is $726.80 and the distance to the floor is $726.80.

**Now the walk**, with each day taking three full stops and nothing going right.

| | equity | distance to the floor |
|---|---|---|
| day one, before trading | $25,000 | 2.000 |
| after one maximally bad day | $24,313 | **1.115** |
| after two | $23,916 | 0.580 |
| after three | $23,713 | 0.300 |
| after four | $23,609 | 0.154 |

**One bad day takes you almost all the way to the crossover and the second day crosses it.** You lose
six hundred and eighty-seven dollars out of twenty-five thousand and land seventy dollars short of the
point at which a single permitted day would finish you.

**Two things follow and they pull in opposite directions.**

**The alarming one.** Three percent of your account is the distance between a fresh start and the
point at which the firm's own daily allowance would finish you. **That is a very short distance**, and
it is short because the plan's total limit is only twice its daily one rather than several times it.

**The reassuring one.** You never actually get there, because the ramp shrinks every position as you
fall. **After four maximally bad days you are still alive at fourteen and a half percent of a daily
limit from the floor**, and each further day costs about half of what the one before it did. Eighteen
consecutive maximally bad days brings you to within one cent of the floor and none of them breaches
it.

**Do not read the second point as safety, and here is the number that shows why.** On the sixth day of
that walk your first trade of the day is worth **eleven dollars and seventeen cents**. At a
hundred-and-fifty-pip stop on gold, one hundredth of a lot costs fifteen dollars, and one hundredth of
a lot is the smallest position most platforms accept. **From day six you cannot place a trade at
all**, twelve days before the arithmetic reaches the floor.

**The exact day depends on your stop and on your platform's minimum**, so treat six as this example
rather than as a constant. A narrower stop pushes it out by a day, a coarser minimum pulls it in.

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

**The hundred-and-fifty-pip row is the one to hold in your head, and it is not the one you would
pick.** Three hundred dollars of risk over a hundred and fifty pips is two tenths of a lot. **That is
a real position**, and a reader who was told earlier that this method produced five hundredths of a
lot was reading the first version of this manual, which used a different rule.

**The reason it is not the hundred-pip row is the next table.** Gold's noise floor was never measured
below a hundred and one pips in any of the five months, so a hundred-pip stop was illegal in every
one of them. **The top three rows of the table above are printed for the arithmetic and not for use.**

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

**Every dollar figure in this chapter scales with the balance**, because every rule in Part A is a
fraction. Multiply by your balance and divide by twenty-five thousand.

**One thing does not scale, and it is section B3.4's headline.** The platform's minimum lot is a fixed
quantity of money, not a fraction of anything, so the day at which your opener falls below it moves.
Chapter 7 section 7.4 makes this point in general. On a hundred thousand dollar account the wall
arrives on day eight instead of day six; on a ten thousand dollar account, on day five. **A bigger
account does not remove the wall. It buys you a day or two.**

**Or compute the three that matter directly.**

| | as a fraction of your balance |
|---|---|
| daily loss limit | **3.0 percent** |
| the floor, below your starting balance | **6.0 percent** |
| first trade of the day | **1.2 percent** |
| phase target | 6.0 percent |

**The first trade of the day is one and one fifth percent of your balance.** That is two fifths of
three percent, and it is the single number worth memorising from this chapter. **On a fresh account it
is also the largest opener the rule will ever let you take**, because you begin at the corner and
every other point on the ramp is below it.

**The largest opener is not the largest position.** Later trades on a good day are bigger: section
B3.7's winning day reaches $420 on the second trade and $588 on the third, which are 1.68 and 2.35
percent of the same balance. **The ramp restrains your first trade hardest and your last trade
least**, and chapter 6 section 6.4 explains why that is the right way round.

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
percent of the phase target.** The phase is over, in one session, with about seventy-four percent more
profit than it needed.

**Those three sizes credit closed wins back into the day's headroom**, which chapter 6 section 6.1
records as a ruling. **What is still unverified is the firm's side of it**: the crediting reading is
right only if your daily limit is measured from the balance you started the day on, and no page of the
firm's has been read to confirm that. On the other reading the third trade is $525, the day banks
$2,490 and the phase passes at a hundred and sixty-six percent of target. **The point of this section
survives either way**, because both readings clear a whole phase target in a session.

**So your best single day would be a hundred percent of your profit**, against recorded thresholds of
none, thirty-five percent and forty-five percent. **A reader who passes a phase in one day may find
his payout delayed**, and he will not have broken any rule he was told about.

**Why the manual can leave this unsettled without leaving you exposed.** A consistency breach usually
delays a payout rather than closing an account, so the cost of being wrong is time and irritation
rather than the account. **That is the one category of risk this manual is willing to leave open.**

**The word "usually" is doing real work there and it is not verified for this plan.** It comes from
the same two secondary summaries that supply the rest of section B3.1, and no page of the firm's was
ever read. **If your firm's consistency rule can fail an account rather than delay a payout, this
whole section is the wrong shape** and you should settle the threshold before you trade rather than
after.

**What to do about it.** Find your payout cycle on your dashboard, because that is the fact that
decides it. **And if you want to spread profit over more days deliberately, section 0.4's ratchet rule
permits it**, because trading less on a day you are already far ahead is an argument in the direction
the manual always allows.

---

## B3.8 What has been verified and what has not

**This section exists because chapter B2 section B2.4 says a chapter should mark its own unverified
figures rather than present a clean sheet.**

| | status | how to close it |
|---|---|---|
| the plan is 2-Step Pro | **confirmed** by the operator | done |
| 3 percent daily, 6 percent total | **unverified**. Two published summaries agree. No FundingPips page was ever successfully read | read both figures off your dashboard |
| the total limit is **static** | **unverified**, same source. **This is the one that decides whether chapter 11 applies to you** | watch whether the floor figure moves after a winning week |
| what the daily limit is measured from | **resolved** to the higher of the day's opening balance and its opening equity, from the same two summaries | compare the dashboard's limit against your own opening balance on a day you are up |
| 6 percent phase target, both phases | **unverified**, same source. The operator's own worked example is consistent with it | read it off your dashboard |
| no time limit | **unverified**, same source | read the plan page |
| the 30-day activity rule | **unverified**, two summaries plus the operator's own uncertain recollection | ask support in writing and keep the reply |
| the reset hour, and whether the offset is fixed | **unresolved.** The two readings differ by an hour twice a year | note the reset time on your dashboard, then note it again after the next clock change |
| equity including floating profit and loss, on touch | **confirmed** by the operator as applying to his account | done |
| the consistency rule | **unsettled**. Three sources, three answers | find your payout cycle, then ask support |
| whether a closed win widens today's headroom | **unverified**, and section B3.7 prints both readings | ask support, or take a small win early and watch the dashboard |
| the $25,000 account size | the operator's own worked example. **Yours may differ**, and section B3.6 rescales | your own dashboard |

**Two of those close in a minute and the rest do not.** Reading the daily limit and the total limit off
your own dashboard settles the two figures every dollar in this chapter is computed from, and **a
figure the platform shows about your account is the figure being enforced on it**, which is the top of
chapter B2's order of authority. **But it settles nothing about whether the floor is static, whether
there is a deadline, what the consistency rule is, or when the day resets**, and chapter B2 section
B2.5 says not to buy an account until you can answer the static question.

**If your dashboard disagrees with section B3.1, your dashboard is right and this chapter is wrong.**
If the disagreement is about your *balance*, section B3.6 rescales everything. **If it is about a
percentage, section B3.6 is wrong too** and the whole chapter needs recomputing from your figures.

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

**Arithmetic, and it corrects two earlier drafts of this chapter.** The drawdown walk in section B3.4
runs eighteen days to the floor, not the forty-two the first draft printed. **The number that matters
is neither of them.** It is day six, where the first trade of the day falls below the smallest
position the platform will accept, and that is the day the account stops working. The second draft put
that day at seven because it used a hundred-pip stop, which section B3.5 now shows was below gold's
measured floor in all five months.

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

**What this chapter deliberately leaves out, and it is now a short list.** The prohibited-strategy
list and the restrictions around scheduled news. **They exist and they can close an account for
something other than losing money**, which chapter 12 section 12.1 names as a class and says can only
be known about. They are not printed here because no source for them was read closely enough to print,
and a half-remembered prohibition is worse than a stated gap.

**The activity rule is no longer on that list.** An earlier draft omitted it on the same reasoning,
which was wrong: it rests on exactly the sources that supply every other row of section B3.1, plus the
operator's own recollection. **It is the only rule in this chapter that can end an account with no
loss at all**, so it belongs in the table with its status marked rather than in a paragraph explaining
its absence.
