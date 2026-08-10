# Chapter B3. Alpha Capital Pro 6%

> *Beliefs are hypotheses to be tested, not treasures to be guarded.*
>
> Philip E. Tetlock and Dan Gardner, *Superforecasting: The Art and Science of Prediction* (2015)

Part A left every rule as a fraction of a limit, and a fraction is not a sum of money until you know
what the limit is worth. Until that conversion is made the rule cannot produce a position size; once
it is made, every figure is exactly as reliable as the plan term it was computed from.

Four things have to be fixed before a fraction becomes a position, and each leaves the next one
open:

1. **The method.** Part A fixes the share of the daily limit a position may spend. It is built to
   survive a change of firm, so it names no limit and leaves the money open.
2. **The plan's terms.** Its limits, its floor and its targets fix what that share is worth. Chapter
   B2 (How to read a firm's rule sheet) says which of them are load-bearing, and it names no firm.
3. **Your balance.** This turns the terms into sums of money. It is the layer two readers on the
   same plan do not share.
4. **The instrument and your stop.** These turn the money into a number of lots, by the one division
   chapter B1 (The vehicles you trade) sets out.

This chapter is the second layer written out for one plan, and the third and fourth worked on top of
it.

Section B3.8 takes those terms one at a time, gives the standing of each and names the check that
would settle it; read it with your dashboard open, and before the dollars rather than after. The
balance the arithmetic runs on was chosen rather than found, and yours may differ; section B3.6
moves the arithmetic to a different size.

Section B3.1 answers chapter B2's nine questions for this plan, and everything computed after it
rests on those answers.

---

## B3.1 The plan, in one table

Chapter B2 (How to read a firm's rule sheet) gives you nine questions to ask before any money changes
hands. Here they are, answered.

| | Pro 6% |
|---|---|
| daily loss limit | **3 percent** |
| what the daily limit is measured from | the **higher of the day's opening balance and its opening equity**, fixed at the reset |
| total loss limit | **6 percent**, and it is **static** |
| what the total limit is measured from | the **initial balance** |
| what the firm reads, and when | **assumed:** equity including floating profit and loss, on touch, at any instant. Section B3.8 says how to close it |
| the day resets at | 00:00 platform time, GMT+3. **See the warning below** |
| profit target, each phase | **6 percent** |
| number of phases | two |
| time limit | **not settled.** Section B3.8 says how to close it |
| activity required | **3 trading days per phase** |
| consistency rule during evaluation | the published rule is scoped to **on-demand performance fees**, which are a way of taking money out rather than a way of passing |
| consistency rule at payout | **40 percent**, and section B3.7 is about it |

Start with the line that decides whether most of this manual applies to you. **The floor is static**,
so chapter 11 (The risk ramp) applies in full and banked profit is a permanent cushion. Chapter B2
section B2.2 calls that the most important question on the sheet, and on this plan the answer is the
one you want. **It's also the answer with the most riding on being wrong, which is why section B3.8
lists it as unverified.** The total limit is exactly twice the daily one, which section B3.2 shows
puts you in an interesting place.

**Now the row with no answer in it.** A plan with no deadline turns a whole failure mode off: you
can't fail by being slow, and every argument in Part A for taking less risk gets cheaper. Chapter 6
(The size of one position) section 6.7 leans on that too, because the honest floor of its grid is
mostly a statement about time and it reads differently against a deadline. Whether this plan carries
one hasn't been read off the plan page. Chapter B2 section B2.2 works both cases, so once you have
the answer you can read it straight into your campaign. Either way, a deadline isn't the slow failure
section B3.4 describes, and this plan does have that one.

**The activity row is a condition on the phase, not a clause about your balance.** Three trading days
per phase. Where it shows up is the good day rather than the quiet one: clear the phase target in a
single session and the phase still wants its three trading days, which is section B3.7's arithmetic
meeting the rule sheet. Chapter 12 (The three stages of an account) section 12.1 names the class of
rule that does end an account for something other than losing money, and says a rule of that kind
can't be survived by good risk management and can only be known about. Nothing about this firm's
version of that class was sourced for this chapter.

**And the row that is unresolved.** The reset is 00:00 platform time at GMT plus three. **What is
unresolved is whether the platform holds that offset fixed or shifts it to follow New York.** A fixed
offset puts the reset at 17:00 New York under daylight saving and 16:00 under standard time, so a
fixed offset cannot track the futures maintenance break through both. Chapter 14 (Operational risk)
section 14.1 works both cases. **Re-check your own reset at every clock change**, because the two
readings differ by an hour twice a year and an hour is enough to put a trade in the wrong day.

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

Now compute the coordinate chapter 6 runs on. The distance to the floor, counted in daily limits, is
fifteen hundred divided by seven hundred and fifty.

> **Your distance to the floor on day one is exactly 2.000 daily limits.**

**That is the corner.** Chapter 11 section 11.2 puts the ramp's hinge at a distance of two, and this
plan starts a fresh account precisely on it. So the very first money you lose puts you on the slope,
and the flat top of the ramp is a place you reach only by making money, never a place you start.

It isn't luck. The total limit is exactly twice the daily one, and chapter 11 section 11.4 shows that
the halving identity holds on any plan whose total limit is **at least** twice its daily one. This
plan sits on the boundary of that condition. Every Pro variant is built to the same ratio, so the
corner isn't a quirk of the one worked here, and every example in Part A lands on this plan without a
single adjustment. **The plan and the rule fit each other**, which is worth knowing and is not a
reason to relax.

---

## B3.3 One day, in money

**The worst case first**, because that's what the rule is sized against. Three trades, every one of
them losing its full stop, at a fresh account.

| trade | money at risk | as a share of the daily limit | running total |
|---|---|---|---|
| first | **$300.00** | 0.400 | $300.00 |
| second | **$240.00** | 0.320 | $540.00 |
| third | **$147.00** | 0.196 | $687.00 |
| | | | **$63 unspent** |

**The worst possible day costs you six hundred and eighty-seven dollars against a limit of seven
hundred and fifty.** That's the guarantee chapter 7 (The size of one day) makes, in dollars: three
full stops cannot breach the day.

Now read the proviso as carefully as the guarantee, because chapter 7 section 7.2 says to. The
sixty-three dollars left over is nine percent of the six hundred and eighty-seven you staked. Chapter
5 (What the account actually watches) measures the median overrun past the stop at about eight
percent, so the margin covers the middle of the distribution and nothing above it. **If the overrun
lands on the third trade alone it takes forty-three percent to breach the day**, and chapter 6
section 6.3 puts a loser that bad at about one in eleven on the S&P index, one in fourteen on gold
and one in eighteen on the Nasdaq index.

**So $63 isn't slack.** It's the whole of your protection against the one thing chapter 5 section 5.5
says doesn't give you a bad day but closes the account.

Three hundred dollars is two fifths of the daily limit, which is the daily limit divided by two and a
half. On this account that's a real position, and section B3.5 turns it into lots.

Now the same day at four other equity levels. The daily limit is three percent of the balance you
started the day with, so it moves too: chapter 2 (The two barriers) section 2.4 and chapter 11
section 11.5 both say so, and the table below recomputes it for every row rather than holding it at
$750.

| equity at the day's start | that day's limit | distance to the floor | first | second | third | the day |
|---|---|---|---|---|---|---|
| $25,375 | $761.25 | 2.463 | $304.50 | $314.10 | $99.85 | $718.45 |
| **$25,000, a fresh account** | **$750.00** | **2.000** | **$300.00** | **$240.00** | **$147.00** | **$687.00** |
| $24,625 | $738.75 | 1.523 | $225.00 | $180.00 | $144.00 | $549.00 |
| $24,250 | $727.50 | 1.031 | $150.00 | $120.00 | $96.00 | $366.00 |
| $23,875 | $716.25 | 0.524 | $75.00 | $60.00 | $48.00 | $183.00 |

**Below a fresh account, all three trades are set by the floor clause and not by the daily limit at
all.** That's why the bottom three rows are exact round numbers: one fifth of the distance to the
floor has no daily limit in it. The clause that binds changes as you fall, which is chapter 6's
handover happening in dollars.

Read the equity column and then the sizes. From $24,250 down to $23,875 is a fall of three hundred
and seventy-five dollars, and every one of the three positions is exactly halved by it. **A one and a
half percent move down this account halves everything you are permitted to do**, and that's the ramp
doing exactly what chapter 11 says it does.

---

## B3.4 One bad day almost takes you to the crossover

You've had the day section B3.3 describes. Three trades, three full stops, six hundred and
eighty-seven dollars gone. Tomorrow morning the daily limit refills and the floor doesn't, so the
question worth asking is how much closer to the end of the account that day has put you. **This is
the most useful single fact in the chapter.**

First, where the crossover actually sits. Chapter 2 section 2.5 gives the formula and promises that
this chapter will do the arithmetic for it. The crossover is the equity at which your distance to the
floor equals one full daily limit, which is the point at which one permitted day would reach the
floor. On this plan that is:

> **$24,226.80**, which is **3.09 percent** below your starting balance. At that equity the daily
> limit is $726.80 and the distance to the floor is $726.80.

Now the walk, with each day taking three full stops and nothing going right.

| | equity | distance to the floor |
|---|---|---|
| day one, before trading | $25,000 | 2.000 |
| after one maximally bad day | $24,313 | **1.115** |
| after two | $23,916 | 0.580 |
| after three | $23,713 | 0.300 |
| after four | $23,609 | 0.154 |

**One bad day takes you almost all the way to the crossover and the second day crosses it.** You lose
six hundred and eighty-seven dollars out of twenty-five thousand and land eighty-six dollars short of
the point at which a single permitted day would finish you.

Two things follow and they pull in opposite directions.

The alarming one. Three percent of your account is the distance between a fresh start and the point
at which the firm's own daily allowance would finish you. **That is a very short distance**, and it's
short because the plan's total limit is only twice its daily one rather than several times it.

The reassuring one. You never actually get there, because the ramp shrinks every position as you
fall. **After four maximally bad days you are still alive at fourteen and a half percent of a daily
limit from the floor**, and each further day costs about half of what the one before it did. Eighteen
consecutive maximally bad days brings you to within one cent of the floor and none of them breaches
it.

**Don't read the second point as safety, and here's the number that shows why.** On the sixth day of
that walk your first trade of the day is worth **eleven dollars and seventeen cents**. At a
hundred-and-fifty-pip stop on gold, one hundredth of a lot costs fifteen dollars, and one hundredth of
a lot is the smallest position most platforms accept. **From day six you cannot place a trade at
all**, twelve days before the arithmetic reaches the floor.

The exact day depends on your stop and on your platform's minimum, so treat six as this example
rather than as a constant. A narrower stop pushes it out by a day, a coarser minimum pulls it in.

**So the account dies before the floor does.** Chapter 7 section 7.3 and chapter 11 section 11.7 both
say this in general terms and this is the specific version: the ramp converts a fast death into a slow
one. **An account sitting above its floor with a position size below the platform minimum has failed
in the way that doesn't generate a notification.**

---

## B3.5 From dollars to lots

Three hundred dollars is still not a number the platform will take. Section B3.3 gives you the money
and chapter B1 (The vehicles you trade) turns it into a position, so this section does the division
for the instrument most readers of this plan will trade.

Gold, as a contract for difference, at the three hundred dollar opener.

| your stop, in pips | position size | rounded down |
|---|---|---|
| 50 | 0.600 | **0.60 lots** |
| 75 | 0.400 | **0.40** |
| 100 | 0.300 | **0.30** |
| 120 | 0.250 | **0.25** |
| 150 | 0.200 | **0.20** |

**The hundred-and-fifty-pip row is the one to hold in your head, and it isn't the one you would
pick.** Three hundred dollars of risk over a hundred and fifty pips is two tenths of a lot. **That is
a real position**, and a reader who was told earlier that this method produced five hundredths of a
lot was reading the first version of this manual, which used a different rule.

The reason it isn't the hundred-pip row is the next table. Gold's noise floor was never measured
below a hundred and one pips in any of the five months, so a hundred-pip stop was illegal in every
one of them. **The top three rows of the table above are printed for the arithmetic and not for use.**

Now check the stop against the noise floor, because the sizes above are only legal if the stop is.
Chapter 4 (The stop is a measurement) measured gold's thirty-minute floor five times over five
months, and chapter B1 section B1.7 converts them.

| when measured | floor, in pips | the narrowest legal stop |
|---|---|---|
| March | 256 | a hundred-pip stop was **not available** |
| April | 147 | just under your 150 |
| July | 101 | 101 |

Two consequences, and the second is the awkward one.

**Your correct size changes with the market and not with your account.** The July floor permits nearly
three tenths of a lot. The March floor permits about twelve hundredths. Same rule, same account, same
day's budget.

And in March there was no gold trade available at all to a reader with a hundred and fifty pip
ceiling. A stop outside the floor needed two hundred and fifty-six pips. **The correct action was to
trade a different instrument or to take no trade**, and a reader who instead placed a hundred and
fifty pip stop was inside the noise and taking a trade chapter 4 says has no edge in it.

**Remeasure the floor monthly.** Chapter 15 (The desk protocol) section 15.2 makes it the seventh
check, and this table is why.

---

## B3.6 A different account size

Your account is probably not twenty-five thousand dollars. **Every dollar figure in this chapter
scales with the balance**, because every rule in Part A is a fraction. Multiply by your balance and
divide by twenty-five thousand.

**One thing does not scale, and it is section B3.4's headline.** The platform's minimum lot is a fixed
quantity of money, not a fraction of anything, so the day at which your opener falls below it moves.
Chapter 7 section 7.4 makes this point in general. On a hundred thousand dollar account the wall
arrives on day eight instead of day six; on a ten thousand dollar account, on day five. **A bigger
account does not remove the wall. It buys you a day or two.**

Or compute the three that matter directly.

| | as a fraction of your balance |
|---|---|
| daily loss limit | **3.0 percent** |
| the floor, below your starting balance | **6.0 percent** |
| first trade of the day | **1.2 percent** |
| phase target | 6.0 percent |

**The first trade of the day is one and one fifth percent of your balance.** That's two fifths of
three percent, and it's the single number worth memorising from this chapter. **On a fresh account it
is also the largest opener the rule will ever let you take**, because you begin at the corner and
every other point on the ramp is below it.

The largest opener is not the largest position. Later trades on a good day are bigger: section B3.7's
winning day reaches $420 on the second trade and $588 on the third, which are 1.68 and 2.35 percent
of the same balance. **The ramp restrains your first trade hardest and your last trade least**, and
chapter 6 section 6.4 explains why that's the right way round.

What doesn't scale is the instrument. Chapter B1 section B1.6 lists the balances at which each futures
contract becomes tradeable, and a smaller account doesn't get a smaller contract. **At any balance
below about six and a half thousand dollars, no futures contract in this manual is available at all**,
and the contract for difference is the only vehicle that can size correctly.

---

## B3.7 The payout question, and it is live

Three winners in a session, the phase target cleared before the close, and the best day of your
trading life sitting on the dashboard. That's the day this section is about, and the question it
raises is about your money rather than your account. Chapter 12 section 12.6 raised it and left the
numbers here.

Take the rule as published first. **This plan carries a consistency requirement of 40 percent, and it
is scoped to on-demand performance fees.** That scope is most of the good news. On-demand fees are a
way of taking money out, so the threshold is a question about a withdrawal rather than about whether
a phase counts.

Now the number that makes it matter. Three winning trades in one day, at a payoff of twice the risk,
from a fresh twenty-five thousand dollar account:

| trade | risk | won | equity after |
|---|---|---|---|
| first | $300 | $600 | $25,600 |
| second | $420 | $840 | $26,440 |
| third | $588 | $1,176 | **$27,616** |

**That day banks two thousand six hundred and sixteen dollars, which is a hundred and seventy-four
percent of the phase target.** The money side of the phase is finished in one session, with about
seventy-four percent more profit than it needed. **The phase itself isn't finished**, because section
B3.1's activity row wants three trading days out of it, so the target arrives long before the phase
does.

Those three sizes credit closed wins back into the day's headroom, which chapter 6 section 6.1
records as a ruling. They're right only if your daily limit is measured from the balance you started
the day on, which is the condition section 6.1 sets. The firm's side of that is where the doubt sits,
and the firm's own help centre says two things that point different ways. It fixes the daily limit to the balance and equity
at the start of the trading day, which is exactly the reading these three sizes need. The same page
also summarises that realised gains don't increase your capacity, which doesn't follow from a
baseline fixed at the open. **Nobody has watched a dashboard to see which sentence the platform
enforces.** On the second reading the third trade is $525, the day banks $2,490 and the target is
cleared at a hundred and sixty-six percent. **The point of this section survives either way**, because
both readings clear a whole phase target in a session.

So your best single day would be a hundred percent of your profit, against a published threshold of
**40 percent**. A reader who clears a phase target in one session and then asks for a performance fee
on demand is the reader that threshold is aimed at. It's published, so it's a planning problem you
can see coming rather than a surprise on the day you ask for the money.

Get the consequence right before you worry about it. Chapter B2 section B2.3 says a consistency rule
usually delays a payout rather than failing an account, and chapter 12 section 12.6 takes the same
line. Neither is a statement about this firm. If they hold here, the cost of being wrong is time and
irritation rather than the account. **That is the one category of
risk this manual is willing to leave open.**

**The word "usually" is doing real work there and it is not verified for this plan.** The threshold is
published; what a breach of it actually costs you was never sourced. **If this firm's rule can do more
than delay a fee, the whole section is the wrong shape** and you should settle that before you trade
rather than after.

What to do about it. Look at your dashboard and find out whether you're taking performance fees on
demand, because that's the fact that decides whether the threshold reaches you at all. **And if you
want to spread profit over more days deliberately, chapter 0 (How to read this manual) section 0.4's
ratchet rule permits it**, because trading less on a day you're already far ahead is an argument in
the direction the manual always allows.

---

## B3.8 What has been verified and what has not

Chapter B2 section B2.4 says to write down which answers are confirmed and which are assumed, rather
than presenting a clean sheet a chapter can't support. This is that list, and the right way to use it
is with the dashboard open beside it.

| | status | how to close it |
|---|---|---|
| the plan is Alpha Capital Pro 6% | **settled.** It is the plan this manual is built around, chosen rather than found | done |
| 3 percent daily, 6 percent total | **unverified.** They come from the plan comparison this manual was rebuilt against, not from a firm page and not from a dashboard read | read both figures off your dashboard |
| the total limit is **static** | **unverified. This is the one that decides whether chapter 11 applies to you** | watch whether the floor figure moves after a winning week |
| what the daily limit is measured from | **partly resolved.** The firm's help centre fixes the limit to the balance and equity at the start of the trading day, so the baseline is the day's open. **Which of the two it takes was not sourced, and the same page contradicts itself about whether a closed win widens the day** | compare the dashboard's limit against your own opening balance on a day you are up, and read the funded rules as well |
| 6 percent phase target, both phases | **unverified** | read it off your dashboard |
| whether there is a time limit | **unsettled.** Nothing here has read the plan page, and chapter 6 section 6.7 and chapter B2 both assume there is none | read the plan page, and read the funded rules as well as the evaluation ones |
| the three-trading-day activity rule | **unverified** | ask support in writing and keep the reply |
| the reset hour, and whether the offset is fixed | **unresolved.** The two readings differ by an hour twice a year | note the reset time on your dashboard, then note it again after the next clock change |
| equity including floating profit and loss, on touch | **unverified for this plan.** Part A assumes it everywhere, which is the harsher of the two readings and the safe one to be wrong about | ask support in writing, or read the rule page |
| the consistency rule | **40 percent**, scoped to on-demand performance fees. **What a breach of it costs was never sourced** | ask support what a breach delays, and check on your dashboard whether you take fees on demand |
| whether a closed win widens today's headroom | **unverified**, and section B3.7 prints both readings. One page of the firm's own carries a sentence for each | ask support, or take a small win early and watch the dashboard |
| the $25,000 account size | the account this manual works in. **Yours may differ**, and section B3.6 rescales | your own dashboard |

**Two of those close in a minute and the rest do not.** Reading the daily limit and the total limit off
your own dashboard settles the two figures every dollar in this chapter is computed from, and **a
figure the platform shows about your account is the figure being enforced on it**, which is the top of
chapter B2's order of authority. It settles nothing about whether the floor is static, whether there
is a deadline, whether a closed win widens the day, or when the day resets, and chapter B2 section
B2.5 says not to buy an account until you can answer the static question.

**If your dashboard disagrees with section B3.1, your dashboard is right and this chapter is wrong.**
If the disagreement is about your *balance*, section B3.6 rescales everything. **If it is about a
percentage, section B3.6 is wrong too** and the whole chapter needs recomputing from your figures.

---

## What is established and what is not

**A ruling:** the plan itself. Alpha Capital Pro 6% at twenty-five thousand dollars is the account
this manual works in. It was chosen, and no measurement produced the choice.

**External, unverified, and load-bearing:** every plan term in section B3.1. **Most of that table has
no firm source at all, and none of it has been read off a live dashboard.** The limits, the drawdown
type, the phase targets, the reset, the activity rule and the consistency rule come from the plan
comparison this manual was rebuilt against. Two rows carry over from the plan this chapter used to
work and have not been re-sourced for this firm: what the daily limit is measured from, and what the
firm reads and when. The manual says all of that rather than implying a source it doesn't have. Section B3.8 is the honest form of this warning and it's placed before you act rather than
after. That includes the reading every position size in Part A rests on, which is that the firm reads
equity including floating profit and loss, on touch, at any instant. Part A assumes it everywhere
because it's the harsher of the two readings, and chapter B2 section B2.2 explains why that is the
direction to be wrong in.

**External, and part of it is sourced:** the baseline the daily limit is measured from. The firm's own
help centre fixes the limit to the balance and equity at the start of the trading day, which is the
reading section B3.7's winning day needs. The same page also summarises that realised gains don't
increase your capacity. **Section B3.7 prints both sentences rather than choosing between them.**

**External, and unsettled:** whether this plan carries a time limit, and whether a closed win widens
the rest of the day. Each is a dashboard read nobody has made, each has its own row in section B3.8,
and each is load-bearing somewhere else: chapter 6 section 6.7 and chapter B2 assume there is no
deadline, and chapter 6 section 6.8 assumes the win is credited back.

**Arithmetic:** every dollar figure in sections B3.2 through B3.6, and the winning day in section
B3.7. Each is Part A's rule applied to the terms in section B3.1, computed rather than estimated.
**They are exactly as reliable as those terms**, which is the point of section B3.8.

**Arithmetic, and it corrects two earlier drafts of this chapter.** The drawdown walk in section B3.4
runs eighteen days to the floor, not the forty-two the first draft printed. **The number that matters
is neither of them.** It's day six, where the first trade of the day falls below the smallest position
the platform will accept, and that's the day the account stops working. The second draft put that day
at seven because it used a hundred-pip stop, which section B3.5 shows was below gold's measured floor
in all five months.

**Measured:** the gold noise floors in section B3.5, which are chapter 4's five monthly measurements.
**March rests on seven trading days** and is the weakest of them.

**Convention, and checked:** the gold contract for difference at a hundred ounces to a lot and ten
dollars to a pip. Chapter B1 checked it against a worked example from a live trading platform.

**Not measured, and it matters:** the payoff of two times the risk used in section B3.7. It's a target
and not a measurement, so that table shows what the rule permits rather than what you'll achieve.
**Section 0.4's ratchet rule binds it**, which is why the section uses it to warn about a payout
threshold and never to argue for a larger position.

**Not measured, and it matters:** your own spread, commission and financing on this plan. Chapter B1
section B1.8 lists them. **Every dollar figure in this chapter is gross**, and the margin of
sixty-three dollars at the foot of section B3.3 is the first thing your costs will eat into.

**What this chapter leaves out, and why.** The prohibited-strategy list, the restrictions around
scheduled news, the payout schedule, the profit split and the ladder of account sizes. Chapter 12
section 12.1 names the class the first two would belong to: rules that end an account for something
other than losing money, which can't be survived by good risk management and can only be known about.
None of them was sourced closely enough for this firm to print, **and a half-remembered prohibition
is worse than a stated gap.**
