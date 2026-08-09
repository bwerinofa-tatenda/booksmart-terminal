# Chapter 6. The size of one position

This is the chapter the rest of the manual exists to support, and it is the only one that tells you
what to do rather than what is true.

Chapter 5 (What the account actually watches) built one tool: **stops of absorption**, which is how
far past its stop a position can travel before your room for the day is gone. That chapter
deliberately refused to say what level of absorption is enough. **This chapter sets the fractions
that produce it**, and then shows you, against measured data, what each of them costs.

**Read the whole chapter before you use any part of it.** Three of its sections give you a number
and the fourth tells you what that number is not. A reader who takes the fractions and skips section
6.6 will convert a fraction of a limit into a lot size incorrectly, and the error is large.

---

## 6.1 The rule

> **The first position of the day risks two fifths of the daily loss limit.**
>
> **Every position after that risks 70 percent of the headroom left today.**
>
> **No position ever risks more than one fifth of the distance to the floor.**
>
> **Headroom left today is the daily loss limit, minus every closed loss at its real size, minus
> every open position at its stop.**
>
> **Three trades a day. Taken, not lost.**

**One thing the rule does not say, and this manual has to say it.** The fourth sentence lists three
things that take headroom away and says nothing about a win. A win puts money back between where you
are and where the day ends you, and the firm reads that gap against your equity at every instant. So
the manual reads the fourth sentence with one term added:

> **Headroom left today is the daily loss limit, minus every closed loss at its real size, minus
> every open position at its stop, plus every closed win.**

**The reserve on an open position stays exactly where it was.** The addition is the win and only the
win. Every table in this manual uses that reading, and section 6.8 shows what it produces on a
winning day.

**That a closed win is added back is a ruling and not a guess.** The operator settled it on 2026-08-09
and this is the reading the whole manual runs on.

**One condition sits under the ruling and you have to check it yourself.** The addition works because
your daily limit is measured from the balance you started the day on, so a profit taken today
genuinely widens the gap to today's line. Chapter 2 (The two barriers) lists the alternative, which is
a daily limit measured from your highest equity of the day. **On that reading a closed win widens
nothing and section 6.8 does not hold for you.** Chapter 2 says how to find out which one your firm
uses. **The published summaries of the operator's own plan say it is the first one**, which is the
reading the ruling assumes, and no page of the firm's has been read to confirm it.

**The three clauses are not alternatives and you do not choose between them.** Work out all three
before every position and **take the smallest answer**. That instruction is the rule. Everything
else in this chapter explains why each clause is there and what it costs when it binds.

**Two words in the fourth sentence do the heavy lifting.**

**"At its real size."** A closed loss counts what it actually cost, not what you planned for it to
cost. Chapter 5 measured how far past a stop price travels, and the median loss on all three
products overruns its stop by less than a tenth while one loser in twenty overruns by about half
again. Your headroom is spent by the second number, not the first.

**"At its stop."** An open position reserves its full planned loss the moment you open it, even
though it has not lost anything yet. You are not predicting that it will fail. You are refusing to
count room you have already promised to a live trade.

**That reserve is the operator's ruling and it has a known cost.** The account does not breach on
your stop. It breaches on the trough, which chapter 5 showed is always at least as deep and
sometimes far deeper. So reserving at the stop understates what an open position can take from you.
Chapter 8 (Two positions at once) prices the understatement rather than hiding it.

---

## 6.2 The opener, and what two fifths buys

**The first position of the day risks two fifths of the daily loss limit.** Divide one by two fifths,
and you get **2.50 stops of absorption**. Price would have to travel two and a half times your stop
distance, in one position, before the day is gone.

**Now lay that against the measurement.** Chapter 5's table records the deepest point of every
losing trade as a multiple of its stop distance. At 2.50 stops:

| | the S&P index | gold | the Nasdaq index |
|---|---|---|---|
| losing trades that travelled further | none in 215 | 3 in 751 | none in 219 |

**That is the emptiest part of the distribution.** Gold's three are the extreme tail that chapter 5
warned about, including the single trade that reached just over four stop distances. The two index
products produced nothing at all at this level in the samples available.

**So the opener is a large position with a small chance of ending the account on its own.** Both
halves of that sentence are true and traders usually believe only one of them. Two fifths of a daily
limit feels aggressive. Against the measured behaviour of a single trade it is not, and the reason
is that the daily limit is much wider than one stop.

**Why not larger.** Push the opener to half the limit, and absorption falls to 2.00 stops, which is
still thin in the data but leaves nothing for a second trade under the clause that follows. Push it
to two thirds, and you have a one-trade day.

**Why not smaller.** **The operator chose two fifths and no measurement chose it for him.** A smaller
opener would buy absorption at a level where the measured tables are already almost empty, and it
would surrender the size that makes the account move. That is the trade he made and this manual reports
it rather than defending it.

**One thing this section will not do is use the measurement to resist a shrink.** Chapter 0 (How to
read this manual) rules that evidence may argue you into a smaller size and never into a larger one.

**Whether a measurement may argue you out of a smaller size was settled on 2026-08-09, and the answer
has a condition on it.** It may, but only when the argument it retires was itself a simulation, so
that the second result corrects the first rather than outranking it. **A simulation may never retire a
measured reason for caution.** That is the case the whole ratchet exists for, and nothing here weakens
it.

**Two fifths is outside all of that.** It is a decision the operator made, not a finding, so no
simulation argues it up and none argues it down. Section 6.2 leaves the choice with you and prints
what each level costs.

---

## 6.3 What follows, and why it decays

**Every position after the first risks 70 percent of the headroom left today.** Not 70 percent of
the daily limit. Seventy percent of what remains of it.

**So the rule spends a fixed share of a shrinking number**, and that is the whole design. Each loss
makes the next position smaller, automatically, with no decision from you on the worst day of your
month. A trader who has just lost twice is the worst possible judge of how big his third trade
should be, so the rule takes the judgement away from him.

**A position sized by this clause alone carries about 1.43 stops of absorption**, because one divided
by seven tenths is about 1.43. That is a much thinner position than the opener and the measurement
says so plainly. **The clause is not always the one that decides**, and where the floor clause decides
instead, the position is smaller and its absorption is better. Section 6.4 shows when each one wins.

| absorption | the S&P index | gold | the Nasdaq index |
|---|---|---|---|
| 2.50 stops, the opener | 0.00% | 0.40% | 0.00% |
| 1.43 stops, a 70 percent position | **9.30%** | **7.06%** | **5.48%** |

Read those as the share of losing trades that travelled far enough to end the day. **About one
losing trade in eleven on the S&P index, one in fourteen on gold and one in eighteen on the Nasdaq
index.** Chapter 5 explained why a forty percent change in the divisor produces a change of this
size: you have moved out of the empty tail and into the body of the distribution.

**On the one measure it was scored against, the decay is worth more than any other choice in this
rule.** That measure is the chance of passing an evaluation, over many days. The same opening size with no
decay, taken flat three times a day, scores about fifteen to eighteen points lower on passing an
evaluation and breaches between three and seven times as often. **The rule does not make any one
position safer. It makes the sequence fit inside the barrier.**

**Seventy percent was chosen over one half, and the manual prints the price.** In the one
configuration where the two were scored side by side, halving cost nothing. It bought back 4.1 points
of pass on the S&P index, 3.6 on gold and 3.1 on the Nasdaq index, along with most of the breach
rate. The operator chose 70 percent because the larger later positions are what let a bad
day be recovered rather than merely survived. **That is a real trade and you are entitled to see
both sides of it.** If you do not need to recover a day inside the day, halve instead. Chapter 0's
rule permits that direction and forbids the other.

---

## 6.4 The floor clause, and it changes behaviour as you grow

**No position ever risks more than one fifth of the distance to the floor.**

The floor is the total loss line, which chapter 2 (The two barriers) describes as the one that ends
the account rather than the day. The distance to it is measured **after** you reserve every open
position at its stop, which is the same reserve section 6.1 defined.

**Five stop distances of room, at all times, against the line that cannot be recovered from.** That
is what the clause guarantees. It is the only clause in the rule that knows how much trouble you are
already in, because the other two reset every morning while this one does not.

**Now the part that surprised the research, and it must be printed rather than buried.** The floor
clause does not behave the same way throughout the life of an account. **It binds harder the further
behind you are, and it stops binding once you are far enough ahead.**

**One measurement tells you which case you are in, and it is the only coordinate this section uses.**

> **Count your distance to the floor in daily limits.** Take the money between your equity and the
> total loss line. Divide it by the size of today's daily limit. Call the answer your **distance**.

**That number is portable and a percentage of your balance is not.** Distance works on any firm, any
plan and any account size. Every figure in the rest of this section is a function of your distance
and of nothing else, so you can use them whatever your firm's two limits are.

**Two landmarks sit on that scale and both of them are exact.**

**At a distance of two and a half the floor clause hands over.** Above it the clause never speaks.
At it or below it, the clause decides at least your second trade of the day. This is not an
approximation. Set the floor clause and the 70 percent clause equal for the second trade, and two
and a half falls straight out.

**At a distance of two the floor clause reaches the opener.** Below that your first trade is smaller
than two fifths of the limit, and from there down, the floor clause decides the whole day.

**Where a fresh account sits on that scale is a fact about your firm.** A plan whose total loss limit
is exactly twice its daily one starts you at a distance of two. That is the operator's plan and it is
the reason the earlier chapters could speak about a starting balance at all. **A plan whose total
limit is three times its daily one starts you at three, above the handover, where the floor clause
never speaks until you are well behind.** Chapter 2 (The two barriers) is where you read both limits
off a rule sheet, and chapter B3 (FundingPips 2-Step Pro) writes them down for the plan the operator
starts on.

**So the second trade of a losing day has two regimes.**

| the second trade of a losing day | at a distance of two | above a distance of two and a half |
|---|---|---|
| which clause decides | the floor clause | the 70 percent clause |
| size, as a share of the daily limit | 0.320 | 0.420 |
| compared with the opener at 0.400 | **smaller** | **larger** |
| stops of absorption | 1.88 | 1.43 |
| losing trades that exceed it, S&P index | 2.79% | 9.30% |
| losing trades that exceed it, gold | 1.07% | 7.06% |
| losing trades that exceed it, Nasdaq index | 0.00% | 5.48% |

As the account grows, the distance to the floor grows with it while the daily limit stays a share of
a number that is no longer moving as fast. So your distance rises, and once it passes two and a half
the floor clause goes quiet.

---

**Now the part the first draft of this chapter left out, and it is the one with a consequence.**

Both columns above are at a distance of two or better. **Below that the floor clause caps the opener
too**, and once it does, it caps all three trades. It stops being a clause that trims your second
trade. It becomes the clause that decides your whole day.

| your distance to the floor | first | second | third | the day |
|---|---|---|---|---|
| 2.5 and above, past the handover | 0.400 | 0.420 | 0.126 | 0.946 |
| **2.0, a fresh account on a doubling plan** | **0.400** | **0.320** | **0.196** | **0.916** |
| 1.5 | 0.300 | 0.240 | 0.192 | 0.732 |
| 1.0 | 0.200 | 0.160 | 0.128 | 0.488 |
| 0.5 | 0.100 | 0.080 | 0.064 | 0.244 |

Every figure is a share of that day's daily limit, and the daily limit itself shrinks with your
balance, so the money falls further than the table does.

**Four readings, and the first one is the reason this table exists.**

**A reader in drawdown who takes 0.320 for his second trade is taking many times what the rule
permits him.** At a distance of half a daily limit the rule permits 0.048 for the second trade. That
is the single most expensive mistake this chapter can cause, and it is caused by reading a table with
the wrong distance in mind.

**Below a distance of two you do not need the table.** Your opener is your distance divided by five,
and every position after it is four fifths of the one before. A whole losing day costs a little under
half your distance, which is the last column divided by the first one.

**That four fifths is not a new clause.** It is what one fifth of a distance does when you take one
fifth of it, then one fifth of what is left, then one fifth of what is left again.

**And the absorption goes up, not down.** At a distance of 1.5 the opener carries about 3.33 stops
rather than 2.50, the second about 2.92 rather than 1.88, and the third about 2.40 rather than 1.43.
**The rule gets safer per trade exactly as it gets smaller**, which is what the floor clause is for.

**Read the honest consequence of the whole section.** On a doubling plan you start at two, and the
distance you must add to reach two and a half is a small part of what a phase asks you to make. So
you will cross the handover early and spend most of the account's life above it. **The rule is at its
most careful when you are behind and at its loosest when you are ahead.** That is the right direction
for a rule to lean, and it is not the same claim as being careful throughout.

**At a distance of two the second trade of a losing day is smaller than the first. Above two and a
half it is larger. Below two they shrink together.** All three of those are the rule working
correctly. An earlier version of this manual stated one of them as if it were the whole story.

---

## 6.5 What a full day of losses costs

Three trades, all of them losing, all of them closing at exactly their stop, at a distance to the
floor of two.

| trade | share of the daily limit | which clause decided it | stops of absorption |
|---|---|---|---|
| first | 0.400 | the opener | 2.50 |
| second | 0.320 | the floor clause | 1.88 |
| third | 0.196 | the 70 percent clause | 1.43 |
| **the day** | **0.916** | | |

**A different clause binds on each of the three trades.** That is a coincidence of this one distance
rather than a design, and it is worth seeing once because it shows the three clauses working as one
rule rather than as three competing ones. Move along the scale, and the pattern changes: past the
handover the floor clause never speaks at all, and below a distance of two it speaks on every trade.

**Past the handover the same day looks like this**: 0.400, then 0.420, then 0.126, for a total of
0.946 of the daily limit. The second trade is the largest of the three and the third is much the
smallest.

**Below a distance of two the whole day shrinks and the shape stays fixed**, at 0.300, 0.240 and
0.192 at a distance of 1.5, and at 0.100, 0.080 and 0.064 at a distance of half. Section 6.4 has the
full table and it is the one to read if you are in drawdown.

**Either way the day ends inside the limit by construction.** You cannot lose your daily limit in
three trades under this rule, provided every one of them closes at its stop. **That proviso is
carrying real weight and section 6.9 comes back to it.**

**What the day does not protect you from.** The three-trade arithmetic assumes each position closes
where you told it to. Chapter 5 measured how often price goes further. At the third trade of a
losing day, where absorption is thinnest, about one loser in eleven to one in eighteen travels far
enough to spend the rest of the day on its own.

---

## 6.6 A fraction of a limit is not a size

**Everything above is a share of a daily loss limit. None of it is a position size, a percentage of
your account, or a lot.** Three conversions stand between the number in a table above and the number
you type into a platform, and each one is a place where readers go wrong.

**Conversion one: from a share of the limit to money.** Two fifths of the daily loss limit is not two
fifths of your account. The daily limit is itself a small share of the account, so the opener risks a
fraction of a fraction, and how small depends entirely on your firm's daily limit. **Chapter B3 (FundingPips 2-Step Pro) does this arithmetic in real money for
the plan the operator starts on**, and any other firm chapter does it for that firm.

**Conversion two: from money to a position size.** Chapter 4 (The stop is a measurement) owns this
one. Position size is the money at risk divided by the stop distance, in the units of the instrument.
The stop distance came from the market this month, so **the same fraction of the same limit is a
different position size in a different month.** That is the rule working, and chapter 4 showed gold's
floor moving by a factor of about two and a half across five months.

**Conversion three: from a position size to a lot the platform accepts.** Every instrument has a
smallest tradeable size and a step between sizes. The arithmetic will sometimes produce a number
below the smallest one, and chapter 3 (One unit, every vehicle) says what happens then: there is no
trade. **Not a smaller stop. No trade.**

**The one error this section exists to prevent.** A reader who reads "two fifths" and puts two fifths
of his account into one trade has misread the rule by the ratio between his account and his daily
limit, which on any plan you will meet is a factor of tens. That sounds like an
error nobody would make. It is the most common error in prop trading and it is why Part A of this
manual contains no lot size anywhere.

---

## 6.7 What the rule scores, and the only direction that score may move you

A model ran this rule across two evaluation phases, on all three products, at a range of win rates
and payoffs. **Read the label before the numbers.**

**Nobody measured the win rate. Nobody measured the payoff.** Those are the model's two most
important inputs and both of them are targets from the operator's experience rather than findings.
Every figure below is therefore a statement about the rule given an assumed skill, and not a
statement about you.

**Chance of passing both phases**, at three payoffs and four win rates. The payoff is written as a
multiple of the risk you took.

**The S&P index**

| payoff | 40 percent win | 50 percent | **60 percent** | 70 percent |
|---|---|---|---|---|
| one and a half times | 16.5 | 79.4 | 90.7 | 96.3 |
| **twice** | 63.7 | 85.4 | **93.0** | 97.1 |
| two and a half times | 79.2 | 89.4 | 95.2 | 98.0 |

**Gold**

| payoff | 40 percent win | 50 percent | **60 percent** | 70 percent |
|---|---|---|---|---|
| one and a half times | 17.0 | 82.1 | 91.9 | 96.4 |
| **twice** | 67.3 | 87.3 | **93.9** | 97.1 |
| two and a half times | 82.5 | 91.1 | 95.7 | 98.1 |

**The Nasdaq index**

| payoff | 40 percent win | 50 percent | **60 percent** | 70 percent |
|---|---|---|---|---|
| one and a half times | 18.4 | 89.8 | 95.6 | 98.5 |
| **twice** | 75.5 | 92.7 | **96.9** | 98.7 |
| two and a half times | 89.1 | 94.7 | 97.7 | 99.1 |

**The honest floor of the whole grid is the top left cell of each table.** At a payoff of one and a
half times the risk, a 40 percent win rate earns nothing per trade before costs. That combination
scores 16.5, 17.0 and 18.4 percent. **So a rule with no edge at all passes about one evaluation in
six.** Every other cell assumes some edge, and this manual has never measured the edge.

**One thing that cell does not say, and it matters more there than anywhere else in the grid.** The
model gives each evaluation a fixed number of trading days and then stops. In the top left cell most
of the failures are not breaches at all. They are accounts still alive and still short of the target
when the clock ran out. **So the floor of the grid is mostly a statement about
time, not about the barriers**, and a trader with no edge and no time limit fails differently.

**Read the cost line and do not let any chapter soften it.** At the operator's assumed skill, about
one evaluation in fourteen ends on a breach on the S&P index, one in sixteen on gold and one in
thirty-one on the Nasdaq index. That is not a trading loss. **It is the account closing**, and the
first of those three is the one to plan around.

**One structural reading worth having.** Below a 50 percent win rate the payoff changes the answer
more than the win rate does. Above it, the reverse. A trader who cannot raise his win rate can still
change his account by widening his target. A trader already near 70 percent gains very little by
widening it further.

**Now the rule that governs the whole table, and it is not optional.** Chapter 0 sets it out.

> **A simulated result may argue you into a smaller size. It may never argue you into a larger
> one.**

The reason is asymmetry of consequence. If the model is optimistic and it made you smaller, you gave
up profit. If the model is optimistic and it made you larger, you lost an account. The table above is
the most persuasive thing in this manual and it is also the weakest evidence in it. **Those two facts
belong in the same sentence every time it is quoted.**

**The rule reaches one step further than the word simulated, and the manual says so here once.** A
figure that is plain arithmetic but rests on an assumed win rate or an assumed payoff carries the
same restriction. It may argue you smaller. It may not argue you larger. **Chapter 7 (The size of one
day) leans on this extension by name**, because the most flattering number in that chapter is
arithmetic over an assumed payoff rather than a simulation.

---

## 6.8 A winning day is not the mirror of a losing one

The rule shrinks after a loss. **It grows after a win, and it grows faster than most readers expect.**

A win does not spend headroom. It adds to the distance between your equity and both barriers, so the
next position sized against that distance is larger. **From the second trade of a winning day onward
the floor clause is the one that decides**, and each success widens the distance it measures. On the
opener the floor clause and the two fifths clause happen to give the same answer at a starting
balance, so the two agree rather than one of them winning.

Three winning trades at the target payoff, from a distance of two:

| trade | share of the daily limit | which clause decided it |
|---|---|---|
| first | 0.400 | the opener and the floor clause agree |
| second | 0.560 | the floor clause |
| third | 0.784 | the floor clause |
| **the day, as risk taken** | **1.744** | |

**Compare that with the losing day's 0.916 and read the asymmetry.** A winning day risks almost
double what a losing day does, because each win widens the distance the third clause measures before
the next trade is sized.

**Three winning trades at the target payoff bank more than a whole phase target.** Not most of it.
More than all of it, by about three quarters again.

**One winning opener alone banks about two fifths of a phase target.**

**Read that twice, because it changes what an evaluation is.** You are not grinding towards a target
across dozens of trades. Under this rule a single good day can end a phase.

**And then read the label on it.** Those figures are arithmetic over an assumed payoff, which section
6.7 has just ruled may argue you smaller and never larger. **This is not evidence that the size is
right.** It is a description of what the size the operator chose does when three trades in a row go
your way, and nobody measured how often that happens.

**And now the cost of it, which is a payout problem rather than an account problem.**

Many firms cap how much of your total profit may come from your best single day. **A phase passed in
one day has a best-day share of everything.** The sources for the operator's own plan disagree about
whether such a cap applies to it at all, and where they do record one they record different
thresholds. Chapter B3 prints all three answers and tells you where on your own dashboard the
deciding fact sits.

**Why this is a warning and not an alarm.** A consistency breach delays a payout. It does not close
an account, and on every reading of the sources it does not apply during evaluation. **So the risk
is to your money and not to your account**, which is why this manual can leave the question open
without leaving you exposed. Chapter 12 (The three stages of an account) is where it becomes a
decision.

---

## 6.9 Three trades, taken and not lost

**Three trades a day is a ceiling on how many you take, not a quota to be filled and not a budget of
three losses.**

The distinction matters because the arithmetic in section 6.5 quietly assumed the worst version of
it. Three losses is what the rule is built to survive. It is not what the rule expects.

**Stop at three whatever happened.** Three wins is a finished day. Three losses is a finished day.
Two wins and one loss is a finished day. The rule counts trades taken, so a winning day ends at the
same place a losing one does.

**Why a ceiling at all.** The fourth trade of a day is not sized by anything. At a distance of two
the first three trades of a losing day have already spent more than nine tenths of the daily limit,
so a fourth is sized against about a twelfth of it and the 70 percent clause produces about 0.059.
Above the handover the first three spend more still and the fourth comes out at about 0.038.
**Neither number is worth the commission, and in both cases the rule has finished talking. What
remains is you wanting another trade.**

**The one thing this section cannot enforce.** Nothing in the arithmetic stops you opening a fourth
position. Chapter 13 (Emotional risk) and chapter 15 (The desk protocol) are where the ceiling stops
being a number and becomes a routine.

---

## What is established and what is not

**A ruling:** the rule itself. All three clauses, the 70 percent fraction, the two fifths opener, the
one fifth floor term, the reserve at the stop rather than at the trough, and the three-trade ceiling.
**The operator set every one of those.** No measurement produced them and none of them is presented
here as a finding. What the research did was price them.

**Arithmetic:** the stops of absorption in sections 6.2 to 6.5, the day traces, the distance scale in
section 6.4 and the handover at a distance of two and a half. Each follows from the rule with nothing
added. **The distance scale needs no firm constant at all**, which is why this chapter uses it in
place of a percentage of your balance.

**Arithmetic, over an assumed input:** the winning-day figures in section 6.8. Those sizes exist only
because each win paid twice its risk, so they inherit the payoff assumption and the ratchet extension
in section 6.7 applies to them. **They are the most flattering numbers in Part A and they are barred
from arguing you into a larger size.**

**Measured, on this manual's own data:** every exceedance percentage in this chapter. About 215
losing trades on the S&P index, 751 on gold and 219 on the Nasdaq index, in regular trading hours on
front-month data. **Those trades had their stops at the measured 30-minute noise floor**, and chapter
5 explains why that matters for a reader who trades a wider one.

**Simulated:** the pass table in section 6.7 and the value of the decay in section 6.3.
Two assumed inputs, neither measured on this system: the win rate and the payoff. **This is the
weakest evidence in the manual and it is the most quotable, which is why the ratchet rule exists.**

**Not measured, and it matters:** the win rate and the payoff. Everything in section 6.7 is
conditional on them. This is the largest declared gap in either manual and no chapter closes it.

**Not measured, and it also matters:** what level of absorption is enough. Chapter 5 declined to set
a threshold and this chapter does not set one either. What it does instead is show you what each
level of absorption costs against a measured distribution, and let the choice stay visible.

**What this chapter deliberately leaves out.** Every money amount, every lot size and every firm
constant. Section 6.6 explains the three conversions and names the chapter that performs each one.
