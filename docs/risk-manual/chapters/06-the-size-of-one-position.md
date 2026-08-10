# Chapter 6. The size of one position

> *The essence of investment management is the management of risks, not the management of returns.*
>
> Benjamin Graham, *The Intelligent Investor* (1949)

Position size is perhaps the most consequential decision a trader makes, because it has such a
profound effect: not only on what a single trade costs, but on how many trades you get to take at
all.

Most of what a trader controls is layered, and size is the layer where all of it meets. For each
layer, the question is what it fixes and what it leaves open to the layer below. For example:

1. The market sets the price and the spread. You take these as given.
2. Your method finds a level, and a place where you are wrong. This fixes the geometry of the trade,
   an entry and a stop and therefore the distance between them. It knows nothing about your account.
3. Your firm sets a daily loss limit and a floor. These fix what a day and an account can cost
   before either one ends.
4. You set the size. This is the only layer that sees all three above it, and it is where a distance
   in price becomes an amount of money at risk.

Each layer hides the one below it. A method that found good levels on a demonstration account will
find them on a funded one, because the geometry does not change; what changes is the fourth layer,
and a rule for the fourth layer is what this chapter builds.

There are many ways to size a position, and every one of them embodies an assumption about what you
are protecting.

A word on how to read what follows. Sections 6.2 to 6.5 work in shares of your daily loss limit
rather than in money, because a share travels to any firm and any account size while a dollar figure
belongs to one. Section 6.6 is where a share turns into a lot, and it is the one section to have
read before you size anything live, because that is where the error can be a factor of tens rather
than a few percent. Section 6.7 shows what the whole thing scores in a simulation, and it is the
most convincing passage in the chapter and the weakest evidence in it. Part B does all of it again
in real money for a real plan.

---

## 6.1 What you're actually deciding

Before the rule, the shape of the problem. Once you can see the shape you won't need to memorise
anything, because there's really only one sensible answer and you can derive it at the desk.

Every position you open spends from two budgets at the same time.

The first is **today**. Your firm gives you a daily loss limit and the day ends when you reach it.
Tomorrow morning it's full again.

The second is **the account**. Somewhere below you is the total loss line, and touching that ends
everything. It never refills. Every loss walks you permanently closer to it and only profit walks
you back.

One position spends from both, in the same instant, at the same rate. That's the entire problem, and
it's why no single fraction can solve it. A number that's sensible against today can be reckless
against the account, and you only find out which when it's too late to change it.

There's one unit that connects a size to either budget, and chapter 5 (What the account actually
watches) built it. **Stops of absorption** is how many times its own stop distance a position can
travel before it's spent whatever you're measuring. Risk a fifth of a limit and price has to go five
stop distances to eat that limit. Risk half and two stop distances do it. That's the useful move,
because chapter 5 measured how far price actually goes past a stop on all three products, so once
you can say a size in stops of absorption you can look up how often the market has gone that far.

Now ask three questions in order.

**How much of a fresh day should the first trade claim?** Nothing has happened yet. There's nothing
to condition the answer on, so it has to be a fixed fraction and the only argument is about which
one.

**How much of what's left should each later trade claim?** Now something has happened, and the
answer ought to know about it. Make it a share of what *remains* rather than of the limit, and the
sizing shrinks by itself, with no judgement required from you on the day your judgement is worst.

**How much of everything the account has left, ever, should any one trade claim?** This question
doesn't reset in the morning. It's the only one that knows how much trouble you're already in.

Three questions, three clauses.

> **The first position of the day risks two fifths of the daily loss limit.**
>
> **Every position after that risks 70 percent of the headroom left today.**
>
> **No position ever risks more than one fifth of the distance to the floor.**
>
> **Headroom left today is the daily loss limit, minus every closed loss at its real size, minus
> every open position at its stop, plus every closed win.**
>
> **Three trades a day. Taken, not lost.**

**Work out all three, take the smallest.** Each one is a ceiling, so a legal size has to fit under
all of them, and only the lowest one is doing anything. You're not picking between the clauses.
You're finding out which one is in charge today. Being able to call that before you calculate is
most of what this chapter is worth, and section 6.4 gives you the one number that tells you.

Four words in the fourth sentence carry more than the rest of it.

**"Plus every closed win."** Take money off the table and it sits between you and where the day ends
you, and the firm is reading that gap against your equity every second. The room is real, so the
rule lets you spend it. The reserve on an open position doesn't move; it's the win that gets added
back, and nothing else. Every table in this manual is built on that reading and section 6.8 shows
where it leads on a good day.

There's a condition underneath it that's yours to check, and it takes about a minute. The win term
works because your daily limit is pinned to the balance you started the day on, so the line stays
still while your equity climbs; the gap genuinely widens. Chapter 2 (The two barriers) describes the
other shape, where the limit trails the highest equity you reach during the day. **Under that
version a closed win widens nothing and section 6.8 isn't describing your account.** Chapter 2 tells
you where to look. The plan comparison this manual was rebuilt against describes the first version,
which is the one this manual runs on. **The firm's own help centre carries a sentence for each
version**, so it settles nothing, and chapter B3 section B3.8 leaves the question open.

**"At its real size."** A closed loss counts what it actually cost you, not what you'd planned for
it to cost. Chapter 5 measured the gap: across all three products the median loss overruns its stop
by less than a tenth, but one loser in twenty overruns by about half again. It's the second number
that spends your headroom, and it's the one traders never budget for.

**"At its stop."** An open position reserves its whole planned loss the moment it's open, before
it's lost anything. You're not predicting it'll fail. You're refusing to count room you've already
promised to a live trade, which is a different thing and a much easier habit to keep.

That reserve has a cost and it's worth knowing now rather than discovering later. The account
doesn't breach at your stop. It breaches at the trough, and chapter 5 showed the trough is always at
least as deep and sometimes a lot deeper, so reserving at the stop understates what an open position
can take from you. Chapter 8 (Two positions at once) puts a number on the understatement instead of
leaving it in the dark.

---

## 6.2 The opener, and what two fifths buys

**The first position of the day risks two fifths of the daily loss limit.** One divided by two
fifths is **2.50 stops of absorption**. Price has to travel two and a half times your stop distance,
in that one position, before the day is gone.

Now go and look at what the market actually did. Chapter 5's table records the deepest point of
every losing trade as a multiple of its own stop distance. At 2.50 stops:

| | the S&P index | gold | the Nasdaq index |
|---|---|---|---|
| losing trades that travelled further | none in 215 | 3 in 751 | none in 219 |

That's about as empty as the distribution gets. Gold's three are the tail chapter 5 warned you
about, and one of them reached just over four stop distances. The two index products didn't produce
a single one at this level in the samples available.

So the opener is a big position with a small chance of ending the account by itself. Both halves of
that are true and most traders only ever believe one. Two fifths of a daily limit *feels* like a
lot. Measured against what one trade actually does, it isn't, and the reason is simply that a daily
limit is much wider than a stop.

**Why not bigger.** Take the opener to half the limit and absorption drops to 2.00 stops, still thin
in the data, but there's nothing left for a second trade once the next clause takes its share. Take
it to two thirds and you've bought yourself a one-trade day.

**Why not smaller.** Two fifths is a choice. No measurement produced it, so the honest thing this
section can do is show you the price of every level and let you see what you're buying. A smaller
opener buys absorption in a region where the measured distribution is already almost empty, and it
gives up the size that makes the account actually move. That's the trade. It's the one number in the
rule that came from judgement rather than from data, and it's marked as such at the end of the
chapter.

**Which way evidence is allowed to push you.** Chapter 0 (How to read this manual) sets the rule
everything here obeys: evidence can argue you into a smaller size and never into a larger one.

One refinement, because this is where it first bites. A simulated result can retire an argument for
a smaller size, but only where the argument it's retiring was itself a simulation, so the second
result is correcting the first rather than outranking it. **A simulation never retires a measured
reason for caution.** That's the case the whole ratchet exists to handle, and nothing in this chapter
softens it.

Two fifths sits outside all of that, because it's a choice and not a finding. No simulation argues
it up and none argues it down. What you get from this section is the price of each level, so the
choice stays in front of you every time you look.

---

## 6.3 Why it gets smaller, and why that's the point

**Every position after the first risks 70 percent of the headroom left today.** Not 70 percent of
the daily limit. Seventy percent of whatever's left of it.

So you're always spending a fixed share of a shrinking number, and that's the whole design. Each
loss makes the next position smaller on its own, without you deciding anything, on the day you're
least fit to decide. Go back to that trader with two losses and forty minutes left. He is the worst
available judge of how big his third trade should be, and he's also the only person in the room. The
rule takes the decision off him and hands him a division instead.

A position sized by this clause alone carries about **1.43 stops of absorption**, because one over
seven tenths is about 1.43. That's a much thinner position than the opener, and the data doesn't
pretend otherwise. This clause isn't always the one that decides, either; where the floor clause
gets there first the position is smaller and the absorption is better. Section 6.4 shows you when
each one wins.

| absorption | the S&P index | gold | the Nasdaq index |
|---|---|---|---|
| 2.50 stops, the opener | 0.00% | 0.40% | 0.00% |
| 1.43 stops, a 70 percent position | **9.30%** | **7.06%** | **5.48%** |

Read those as the share of losing trades that went far enough to end the day: about **one loser in
eleven on the S&P index, one in fourteen on gold, one in eighteen on the Nasdaq index**. Chapter 5
explains why a forty percent change in the divisor moves the number that much. You've stepped out of
the empty tail and into the body of the distribution, and the body is crowded.

Here's the part that surprised me. On the one measure the rule was scored against, this decay is
worth more than any other choice in it. That measure is the chance of passing an evaluation over
many days. Take the same opening size, keep it flat for all three trades, and you score about
fifteen to eighteen points lower on passing and you breach between three and seven times as often.
Which means the decay isn't protecting any individual trade at all: each position is exactly as
exposed as its own absorption says it is. What it protects is **the sequence**, and the sequence is
what has to fit inside the barrier.

**Seventy percent won over one half, and you should see the bill.** In the one configuration where
the two were scored side by side, halving cost nothing. It bought back 4.1 points of pass on the S&P
index, 3.6 on gold and 3.1 on the Nasdaq index, plus most of the breach rate. Seventy percent wins
on a different argument: the bigger later positions are what let a bad day get recovered rather than
just survived. That's a genuine trade-off and you're entitled to both sides of it. If recovering a
day inside the day isn't something you need, halve instead. Chapter 0's rule allows that direction
and closes the other.

---

## 6.4 The clause that knows how much trouble you're in

**No position ever risks more than one fifth of the distance to the floor.**

The floor is the total loss line, the one chapter 2 describes as ending the account rather than the
day. You measure the distance to it **after** reserving every open position at its stop, which is
the same reserve from section 6.1.

Five stop distances of room, at all times, against the line you can't come back from. That's what
this clause buys. It's the only one of the three that knows how much trouble you're already in,
because the other two forget everything overnight and this one doesn't.

Now something that isn't obvious from the wording, and it changes how you use the rule. This clause
doesn't behave the same way through the life of an account. **It grips harder the further behind you
are, and it lets go completely once you're far enough ahead.**

There's one number that tells you which of those you're living in, and it's the only coordinate this
section uses.

> **Count your distance to the floor in daily limits.** Take the money between your equity and the
> total loss line. Divide it by the size of today's daily limit. That answer is your **distance**.

Get in the habit of knowing it. Distance travels in a way that a percentage of your balance never
does: it works on any firm, any plan, any account size. Every figure in the rest of this section is
a function of your distance and nothing else, so all of them are yours to use whatever your firm's
two limits happen to be.

Two landmarks sit on that scale and both are exact.

**At a distance of two and a half, the floor clause hands over.** Above that it never speaks. At it
or below it, it decides at least your second trade of the day. This isn't a rule of thumb. Set the
floor clause and the 70 percent clause equal for the second trade and two and a half falls straight
out of the algebra.

**At a distance of two, the floor clause reaches the opener.** Below that your first trade is
already smaller than two fifths of the limit, and from there down the floor clause is running your
whole day.

Where a fresh account starts on that scale is a fact about your firm, not about you. A plan whose
total loss limit is exactly twice its daily one starts you at a distance of two. That's the plan
Part B works out in money, and it's why the earlier chapters could talk about a starting balance at
all.
A plan whose total limit is three times its daily one starts you at three, comfortably above the
handover, where the floor clause stays quiet until you're well behind. Chapter 2 is where you read
both limits off a rule sheet; chapter B3 writes them down for the plan this manual is built around.

So the second trade of a losing day has two different lives.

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
a number that isn't moving nearly as fast. Your distance climbs, and once it clears two and a half
the floor clause stops speaking.

---

Both of those columns are at a distance of two or better. Go below two and the clause caps the
opener as well, and the moment it caps the opener it caps all three trades. It stops being the thing
that trims your second trade and becomes the thing that runs your day.

| your distance to the floor | first | second | third | the day |
|---|---|---|---|---|
| 2.5 and above, past the handover | 0.400 | 0.420 | 0.126 | 0.946 |
| **2.0, a fresh account on a doubling plan** | **0.400** | **0.320** | **0.196** | **0.916** |
| 1.5 | 0.300 | 0.240 | 0.192 | 0.732 |
| 1.0 | 0.200 | 0.160 | 0.128 | 0.488 |
| 0.5 | 0.100 | 0.080 | 0.064 | 0.244 |

Every figure is a share of that day's daily limit, and the daily limit shrinks along with your
balance, so the money falls further than the table does.

Four things to take from it, and the first is why it's here at all.

**A trader in drawdown who takes 0.320 for his second trade is taking many times what the rule
allows him.** That's the most expensive mistake this chapter is capable of causing, and it happens by reading the right table with the wrong
distance in your head. Know your distance before you open the table, not after.

**Below a distance of two you don't need the table.** Your opener is your distance divided by five,
and every position after it is four fifths of the one before. A whole losing day costs you a little
under half your distance, which is the last column divided by the first. Two steps of arithmetic
instead of five rows, and worth memorising precisely because they apply on the days you won't feel
like looking anything up.

That four fifths isn't a new clause, by the way. It's just what one fifth of a distance does when
you take a fifth, then a fifth of what's left, then a fifth of what's left again.

**And the absorption goes up, not down.** At a distance of 1.5 the opener carries about 3.33 stops
instead of 2.50, the second about 2.92 instead of 1.88, the third about 2.40 instead of 1.43. The
rule gets safer per trade at exactly the rate it gets smaller. That's the floor clause doing its job,
and it's the one piece of good news available to a trader in drawdown.

**Now the consequence, said plainly.** On a doubling plan you start at two, and the distance you
need to add to reach two and a half is a small slice of what a phase asks you to make. You'll cross
the handover early and spend most of the account's life above it. **This rule is at its most careful
when you're behind and at its loosest when you're ahead.** That's the right way round for a rule to
lean, and it is not the same claim as being careful throughout. Don't let it become the same claim
in your head.

One last thing to hold all at once. At a distance of two, the second trade of a losing day is
smaller than the first. Above two and a half it's larger. Below two they shrink together. All three
are the rule working correctly, and keeping all three in mind is what stops you promoting one of
them into the whole story.

---

## 6.5 What a bad day actually costs

Three trades, all losing, all closing exactly at their stop, at a distance to the floor of two.

| trade | share of the daily limit | which clause decided it | stops of absorption |
|---|---|---|---|
| first | 0.400 | the opener | 2.50 |
| second | 0.320 | the floor clause | 1.88 |
| third | 0.196 | the 70 percent clause | 1.43 |
| **the day** | **0.916** | | |

A different clause binds on each of the three trades. That's a coincidence of this one distance
rather than a design, but it's worth seeing once, because it's the clearest picture of the three
clauses behaving as one rule instead of three competing ones. Move along the scale and the pattern
changes: past the handover the floor clause never speaks, and below a distance of two it speaks on
every trade.

Past the handover the same day runs 0.400, then 0.420, then 0.126, for 0.946 of the daily limit. The
second trade is the biggest of the three and the third is much the smallest.

Below a distance of two the whole day shrinks and the shape holds: 0.300, 0.240 and 0.192 at a
distance of 1.5, and 0.100, 0.080 and 0.064 at a distance of half. Section 6.4 has the full table
and that's the one to read when you're in drawdown.

Either way the day finishes inside the limit by construction. You can't lose your daily limit in
three trades under this rule, as long as every one of them closes at its stop. **That last clause is
carrying real weight, and section 6.9 comes back for it.**

What the arithmetic doesn't protect you from is the overrun. It assumes each position closes where
you told it to, and chapter 5 measured how often price keeps going. On the third trade of a losing
day, where absorption is at its thinnest, about one loser in eleven to one in eighteen travels far
enough to spend the rest of the day by itself.

---

## 6.6 From a fraction to a lot

Everything above is a share of a daily loss limit. Three conversions stand between that share and
the number you type into the platform, and each one is somewhere readers reliably go wrong.

**Conversion one: from a share of the limit to money.** Two fifths of the daily loss limit is not
two fifths of your account. The daily limit is itself a small slice of the account, so the opener is
risking a fraction of a fraction, and how small that ends up depends entirely on your firm's daily
limit. Chapter B3 does this arithmetic in real money for the plan this manual is built around, and
any other firm chapter does it for that firm.

**Conversion two: from money to a position size.** Chapter 4 (The stop is a measurement) owns this
one. Position size is the money at risk divided by the stop distance, in the units of the
instrument.

Where a trade arrives with an entry and a stop already on it, the difference between them is that
stop distance and you can use it straight away. Chapter 4 is still what decides whether the distance
is wide enough to survive this month's noise, and what to do when it isn't.

The stop distance comes from the market this month, which means the same fraction of the same limit
is a different position size in a different month. That's the rule working, not the rule breaking.
Chapter 4 showed gold's floor moving by a factor of about two and a half across five months, so this
is not a small effect.

**Conversion three: from a position size to a lot the platform will accept.** Every instrument has a
smallest tradeable size and a step between sizes. Sooner or later the arithmetic hands you a number
below the smallest one, and chapter 3 (One unit, every vehicle) says what happens then: there's no
trade. Not a smaller stop. No trade.

**The one error this section exists to stop.** Read "two fifths", put two fifths of your account
into one trade, and you've misread the rule by the ratio between your account and your daily limit,
which on any plan you'll meet is a factor of tens. It sounds like a mistake nobody would make. It's
the most common mistake in prop trading, and avoiding it is the reason Part A of this manual doesn't
print a single lot size anywhere.

**And when something outside the rule asks for less, give it less.** A platform, a session, a level
you don't quite trust, your own read of the day: any of them can put a lower ceiling on a trade than
the three clauses do. Add it to the list and take the smallest number on the table. Anything that
only ever argues downwards fits alongside this rule instead of fighting it, and chapter 0's ratchet
always lets that argument through.

---

## 6.7 What the rule scores, and the one direction that score can move you

A model ran this rule across two evaluation phases, on all three products, at a range of win rates
and payoffs. Read the label before you read the numbers.

**The win rate and the payoff are assumptions.** They're the two most important inputs the model
has, and both are targets taken from experience rather than findings taken from data. So every
figure below is a statement about the rule given an assumed level of skill. None of them is a
statement about you.

**Chance of passing both phases**, at three payoffs and four win rates. The payoff is a multiple of
the risk you took.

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
half times risk, a 40 percent win rate earns nothing per trade before costs. That combination scores
16.5, 17.0 and 18.4 percent, so a rule with no edge behind it still passes about one evaluation in
six. Every other cell in the grid assumes some edge, and nobody here has measured the edge.

There's something that cell doesn't say, and it matters more there than anywhere else on the grid.
The model gives each evaluation a fixed number of trading days and then stops. In the top left cell
most of the failures aren't breaches at all: they're accounts still alive and still short of target
when the clock ran out. **So the floor of the grid is mostly a statement about time**, and a trader
with no edge and no time limit fails in a different way and on a different schedule.

**Read the cost line and don't let any chapter soften it.** At the skill the model assumes, about
one evaluation in fourteen ends on a breach on the S&P index, one in sixteen on gold, one in
thirty-one on the Nasdaq index. That isn't a trading loss. **That's the account closing.** The first
of the three is the one to plan around.

One structural reading is worth carrying away from the grid. Below a 50 percent win rate the payoff
moves the answer more than the win rate does; above it, the reverse. So a trader who can't raise his
win rate can still change his account by widening his target, and a trader already near 70 percent
gets very little from widening it further.

And now the rule that governs the whole table. Chapter 0 sets it out.

> **A simulated result may argue you into a smaller size. It may never argue you into a larger
> one.**

The reason is the asymmetry of what happens when the model is wrong. If it's optimistic and it made
you smaller, you gave up some profit. If it's optimistic and it made you larger, you lost an
account. The table above is the most persuasive thing in this manual and it's also the weakest
evidence in it. **Those two facts belong in the same sentence every single time it gets quoted.**

The rule stretches one step past the word "simulated", and here's the one place the manual says so.
A figure that's plain arithmetic but rests on an assumed win rate or an assumed payoff carries the
same restriction: smaller yes, larger no. Chapter 7 (The size of one day) leans on that extension by
name, because the most flattering number in that chapter is arithmetic over an assumed payoff rather
than a simulation.

---

## 6.8 What a good day does

The rule shrinks after a loss. It grows after a win, and it grows faster than almost anyone expects
the first time they work it through.

A win doesn't spend headroom. It adds to the gap between your equity and both barriers, so the next
position sized against that gap is bigger. **From the second trade of a winning day onward, the
floor clause is the one deciding**, and every win widens the distance it's measuring. On the opener
the floor clause and the two fifths clause happen to give the same answer at a starting balance, so
they agree rather than one of them winning.

Three winning trades at the target payoff, starting from a distance of two:

| trade | share of the daily limit | which clause decided it |
|---|---|---|
| first | 0.400 | the opener and the floor clause agree |
| second | 0.560 | the floor clause |
| third | 0.784 | the floor clause |
| **the day, as risk taken** | **1.744** | |

Set that next to the losing day's 0.916 and read the asymmetry. A winning day risks nearly double
what a losing day does, because each win widens the distance the third clause measures before the
next trade gets sized.

**Three winning trades at the target payoff bank more than a whole phase target.** Not most of it.
More than all of it, by about three quarters again. **One winning opener on its own banks about two
fifths of a phase target.**

Read that twice, because it changes what an evaluation is. You are not grinding towards a target
across dozens of trades. Under this rule a single good day can finish a phase.

Then read the label on it. Those figures are arithmetic over an assumed payoff, which section 6.7
has just ruled can argue you smaller and never larger. **They describe what this size does when
three trades in a row go your way, and how often that happens has never been measured.**

And now the cost of it, which is a payout problem rather than an account problem.

Plenty of firms cap how much of your total profit is allowed to come from your single best day, and
a phase passed in one day has a best-day share of everything. The plan this manual is built around
publishes a threshold of that kind, and scopes it to the way you take money out rather than to
whether a phase counts. Chapter B3 prints the figure and the scope, and tells you where on your own
dashboard the deciding fact sits.

**Why this is a warning and not an alarm.** A rule of that kind usually delays a payout rather than
closing an account, so on the ordinary reading it bites when you ask for money rather than during
an evaluation. **So the risk is to your money and not to your account**, which is why this manual
can leave the question open and still leave you safe. **What a breach costs on this particular plan
was never sourced**, and chapter B3 section B3.8 says so. Chapter 12 (The three stages of an
account) is where it turns into a decision.

---

## 6.9 Three trades, taken and not lost

**Three trades a day is a ceiling on how many you take.** It isn't a quota to fill and it isn't a
budget of three losses.

The distinction matters because the arithmetic back in section 6.5 quietly assumed the worst version
of it. Three losses is what the rule is built to survive. It isn't what the rule expects.

**Stop at three whatever happened.** Three wins is a finished day. Three losses is a finished day.
Two wins and a loss is a finished day. The rule counts trades taken, so a good day ends in exactly
the same place a bad one does, and that symmetry is most of what makes it stickable.

Why a ceiling at all: because the fourth trade of a day is sized by nothing worth having. At a
distance of two, the first three trades of a losing day have already spent more than nine tenths of
the daily limit, so a fourth is sized against about a twelfth of it and the 70 percent clause hands
you about 0.059. Above the handover the first three spend more still and the fourth comes out around
0.038. Neither number is worth the commission. **In both cases the rule has finished talking, and
what's left in the room is you wanting another trade.**

Nothing in the arithmetic will stop you opening it. Chapter 13 (Emotional risk) and chapter 15 (The
desk protocol) are where the ceiling stops being a number and turns into a routine.

---

## What this looks like when you've got it

You know your distance to the floor without working it out, because you checked it this morning and
nothing since has moved it far.

You can call which clause will bind on your next trade before you do any arithmetic, and you're
usually right.

You can turn a share of a limit into a lot in three steps, and you never skip the middle one.

You can say what the size you just took actually costs: how far price has to run past your stop
before the day is gone, and roughly how often chapter 5's data says it runs that far.

And when a table in this chapter flatters you, you can name the assumption holding it up before you
act on it.

---

## What is established and what is not

**A ruling:** the rule itself. All three clauses, the 70 percent fraction, the two fifths opener,
the one fifth floor term, the reserve at the stop rather than at the trough, and the three-trade
ceiling. Each one is a decision, made deliberately and held fixed. No measurement produced them and
none of them appears here as a finding. What the research did was price them.

**Arithmetic:** the stops of absorption in sections 6.2 to 6.5, the day traces, the distance scale
in section 6.4 and the handover at two and a half. Each follows from the rule with nothing added.
The distance scale needs no firm constant at all, which is why this chapter uses it instead of a
percentage of your balance.

**Arithmetic, over an assumed input:** the winning-day figures in section 6.8. Those sizes only
exist because each win paid twice its risk, so they inherit the payoff assumption and the ratchet
extension in section 6.7 applies to them. They are the most flattering numbers in Part A and they
are barred from arguing you into a larger size.

**Measured, on this manual's own data:** every exceedance percentage in this chapter. About 215
losing trades on the S&P index, 751 on gold and 219 on the Nasdaq index, in regular trading hours on
front-month data. Those trades had their stops at the measured 30-minute noise floor, and chapter 5
explains what that means for a reader who trades a wider one.

**Simulated:** the pass table in section 6.7 and the value of the decay in section 6.3. Two assumed
inputs, neither of them measured on this system: the win rate and the payoff. This is the weakest
evidence in the manual and the most quotable, which is exactly why the ratchet rule exists.

**Not measured, and it matters:** the win rate and the payoff. Everything in section 6.7 is
conditional on them. This is the largest declared gap in either manual and no chapter closes it.

**Not measured, and it also matters:** what level of absorption is enough. Chapter 5 set no
threshold and this chapter doesn't set one either. What both do instead is show you what each level
costs against a measured distribution, and leave the choice where you can see it.

**Where the money lives.** Every money amount, every lot size and every firm constant sits in Part
B. Section 6.6 explains the three conversions and names the chapter that does each one.
