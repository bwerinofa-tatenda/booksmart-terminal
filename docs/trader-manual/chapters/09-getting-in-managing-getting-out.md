# Chapter 9. Getting in, managing, getting out

> *Signals always come with noise: trying to separate out the two is what makes the subject
> interesting.*
>
> David Spiegelhalter, *The Art of Statistics* (2019)

Chapter 7 decided whether the idea is any good. This chapter decides whether it is tradeable, which
is a separate question, and the two answers come apart more often than a trader expects. An idea can
be correct and still not be worth taking, because the stop it needs is wider than the distance price
is likely to travel.

That gap is measurable, and measuring it is what this chapter does. The result is a floor underneath
your stop rather than a rule about where to put it: below a certain distance you are no longer
trading your idea, you are trading the ordinary movement of the product, and no amount of being
right about direction rescues a stop placed inside the noise. Where the exit goes above that floor
stays your decision, and the chapter is clear about how little it can tell you there.

This is the most measured chapter in the manual and the measurements are not comfortable. Two exit
rules that feel completely different turn out to be worth almost the same. Section 9.3 carries the
floor. Section 9.5 is the one place the numbers encourage you, and section 9.6 is where they refuse
to.

---

## 9.1 The order

1. Where is the idea wrong? That fixes the stop.
2. How far is that from the entry? That is your risk, in points.
3. Where could price realistically reach? That is your reward.
4. Is three big enough compared with two? If not, there is no trade.
5. Only now, how many contracts.

*Most traders do this backwards*, starting with the number of contracts and finding a stop that
makes the loss tolerable. That produces stops the market reaches by accident.

That distance in step 2 is the unit everything later in the chapter is written in. *One R is the
distance from your entry to your stop*, so a target at 2R is twice that distance away and a cost of
0.03R is three hundredths of it. Writing it this way lets one sentence cover all three products,
because a stop is a different number of points on each.

---

## 9.2 Getting in

Two ways, from chapter 1. Take what is offered now, or place an order and wait.

*Waiting gets a better price and sometimes gets nothing.* Taking what is offered always works and
always costs a little. Neither is right in general.

The useful rule is that **it depends on which way the mistake hurts more.** If the trade depends on
getting in before a move that won't come back, take what is offered. If the trade is a fade at a
level and price is coming to you, wait, because a fade that requires you to chase wasn't a fade.

*In the quiet hours the choice matters more, and it is now measured.* Chapter 3 shows the movement is
genuinely there overnight. What changes overnight is not mainly the spread, which on ES widens by only
about a sixth. It is *how much size sits at the best price*, which falls by roughly four fifths.

So the guidance depends on how big you are:

- *Small size, one or two contracts.* Crossing the spread going in and coming out again costs you
  about 0.03R on ES overnight, and about 0.025R on NQ. That is the round trip, not one side. It's
  small enough that waiting is optional rather than necessary.
- *Larger size.* The overnight book cannot fill you at one price, so taking what is offered means
  paying progressively worse prices for the rest of your order. **Here a patient order stops being a
  preference and starts being the only sensible way in.** Its cost is the trades you miss, and the
  times your order fills only because price was already on its way through you.

**On NQ, prefer to wait at every hour.** It's not a one-tick market. Over two ticks wide in the
afternoon and close to six overnight, so crossing it is expensive whenever you do it.

*Keep that round trip figure in view when you read the rest of this chapter.* Section 9.7 measures
the gap between having an edge and not having one at about 0.16R. Crossing the spread twice takes
roughly a sixth of that, on every trade, before commission.

---

## 9.3 The stop

The stop goes where the idea is wrong. Chapter 10.2 makes that argument and it is not repeated here.

What this chapter adds is the floor. **A stop inside normal movement is not a stop.** Measured
minimum, being the typical half-hour range:

| | New York hours | outside |
|---|---|---|
| ES | 15.50 | 8.50 |
| GC | 11.60 | 11.10 |
| NQ | 100.25 | 63.50 |

**These are floors, not recommendations.** At the typical value, an ordinary half hour still exceeds
your stop about half the time. A trade meant to last hours needs more than a floor.

*They are also not precise, and you should treat them accordingly.* Each comes from about eight
weeks and about thirty usable days, and each of the six carries a range rather than a value:

| | New York hours | outside |
|---|---|---|
| ES | 13.25 to 18.25 | 7.75 to 9.50 |
| GC | 10.50 to 13.20 | 10.30 to 12.10 |
| NQ | 88.25 to 122.75 | 57.75 to 69.12 |

Those ranges are not all the same width, and the shorthand this manual uses elsewhere, ten to twenty
percent either way, is a rule of thumb rather than a measurement. *NQ during New York hours is the
one to watch.* Its range reaches more than twenty percent above the typical value, further out than
any other cell here. **Round every one of them up rather than down.** A stop set at the low end of
its range is doing the exact thing this section warns against.

*ES and NQ roughly halve* between the two sessions, so a New York sized stop is nearly twice what
the overnight market requires, and an overnight sized stop is half what the day session demands. Using
one number for both on the index products is wrong in both directions.

*Gold is the trap in this table, and the two columns hide it.* Its two session averages are close,
which invites you to use one number around the clock. Do not. Gold runs from about 7 in its deadest
hour to about 21 in its most active, and the table above averages that away. The danger is not that
gold varies more than the index products, because it varies slightly less. *It is that gold's two
session figures are almost the same, so they give you no warning that the hours underneath them are
not.* An 11.60 stop is comfortable in gold's quiet afternoon and is about two thirds of a typical
range in its strongest overnight hours, which is the same geometry as the failed example below.
**Size a gold stop from the hourly figures in chapter 3.3, not from this table.**

*What happens when this is ignored* was measured. On a period of gold signals the average stop was
4.29 points, about a third of a typical half-hour range. Half the positions were gone within thirteen
minutes. Not wrong. Never given room to be either.

---

## 9.4 What price actually does after you get in

Until now every target in this manual was reasoning. Here is measurement.

We took every minute in the record as a hypothetical entry, and followed what price did for the next
three hours, using only periods where the record is essentially complete. Then we asked the question
that matters: *with the stop at the floor above and the first target the same distance away, which
one does price reach first?*

Random entries, New York hours, on the corrected floors. *Both sides, because the two are not the
same and an earlier version of this section printed only one of them:*

| | a long wins | a short wins | still open at 3h |
|---|---|---|---|
| ES | 37.6% | 48.4% | 14.0% |
| GC | 41.5% | 49.8% | 8.7% |
| NQ | 36.2% | 46.5% | 17.3% |

Among trades that finished:

| | long wins | short wins |
|---|---|---|
| ES | **43.7%** | **56.3%** |
| GC | **45.5%** | **54.5%** |
| NQ | **43.8%** | **56.2%** |

A target at 1R needs *50%* to break even before costs.

*The correction that matters more than the numbers.* This section used to say the bar was "about
42%" and applied it to every scenario in chapter 8. **That was the long side only.** Roughly half the
cards in chapter 8 are short cards, and for those the real bar is 54 to 56%. The old figure understated
their bar by about thirteen points, which is enough to make a losing short setup read as a comfortable
edge. If you have been using 42% as a general bar, stop.

### Is that lean real, or is it just the months the record covers?

This is the first question anyone should ask about the tables above, and it is not a small one. The
record covers about six months. If the market drifted downwards across those months, then of course
a short reached its target first more often. You would have measured the period rather than the
market, and next year the number would be the other way round.

*It has been checked, and the answer is different for gold than for the index products.*

The check works like this. Cut the record into weeks. For each week, take how often a random long
won and take how much the market actually moved that week, and see how the first tracks the second.
It tracks it closely, which is expected. Then read off what the long rate would have been in a week
that went nowhere at all. That figure is the lean with the period's own direction taken out of it.

*On gold, a lean survives.* In a week with no drift, a random long wins *46.9%* of the trades
that finish, with a range from 44.6 to 49.2. Seventeen separate weeks sit behind that, and the range
does not reach 50. Widen both the target and the stop to twice the floor and it is 45.8%, from 42.5
to 49.0. *It was then built again from scratch on a different gold contract over a different nine
weeks, and it came back the same.* That second run is what makes this worth printing, because a
result that only exists in the sample it was found in isn't a result.

*On ES and NQ the question cannot be answered.* Five to seven weeks each, and every range covers
50 with room to spare. That's not a finding of no lean. It's a finding of not enough weeks. **Do not
read the raw tables above as evidence of an ES or NQ lean**, because on those two products the
sample period and the market cannot be told apart.

*What is happening underneath, because the shape is more useful than the number.* Over three
hours, gold's rises are fewer and larger and its falls are more numerous and more moderate. So two
honest measurements of the same market disagree in a way that looks like a contradiction and isn't.
Measure the average distance travelled and it favours the upside. Measure which of two equal
barriers gets touched first and it favours the downside. Both are true. The tables above are the
second kind of measurement, and this manual trades the second kind, because a stop is a barrier and
not an average.

*And it is not about speed.* Among the entries that eventually reached both barriers, the upside
took a median of 48 minutes and the downside 49, and the downside arrived first 49.8% of the time.
The two sides travel at the same rate. The difference is in how often each one arrives at all.

*Three attempts at this failed before one worked, and all three failed the same way*: the thing
built to control for the drift was not controlling for it. One split weeks into rose and fell, which
is too blunt to separate a mild rise from a sharp fall. One pooled two gold contracts together, and
the further-dated contract sits at a higher price for reasons that have nothing to do with anybody's
opinion, which tripped the upper barrier on almost every entry and returned an impossible answer.
And one appeared to confirm a prediction cleanly and turned out to be confirming its own setup. That
history is here because it's the honest reason to believe the fourth attempt, and because it is
what a real check costs.

*What follows is a restriction rather than a permission.*

**This is not a trade and it must not be used as one.** It has no trigger. There's no moment at
which it tells you to do anything, and therefore there is no observation that would tell you it has
stopped applying. Every lean in this manual has to come with something you can see that kills it,
and this one structurally cannot have one. **A shorted gold position taken because of this paragraph
is a position with no invalidation.**

What it does instead is move the bar, on one product:

> **Any gold long idea has to beat 46.9%, not 50%. Any gold short idea has to beat 53.1%.**

A gold short setup winning 52% of the time is not a slightly weak edge. It's worse than doing
nothing, and under the old habit of comparing against 50% it would have read as a small win. On ES
and NQ, use the same-day comparator below and do not substitute a fixed figure at all.

### And a single number cannot be the bar at all

Even corrected, one figure per product per side is not enough, and this is the more useful point.

*The bar moves enormously from one day to the next.* Here is what a random long achieved on
individual days, across the days in the record:

| | worst tenth of days | quarter | typical day | quarter | best tenth of days |
|---|---|---|---|---|---|
| ES | 9% | 29% | 44% | 51% | 82% |
| GC | 17% | 32% | 42% | 58% | 79% |
| NQ | 13% | 30% | 42% | 63% | 75% |

On gold's better days a coin flip won a long trade about four times in five. On its worse days, about
one time in six. **A setup that wins 60% has proved nothing if it only fires on the kind of session
that was going that way anyway**, and most setups do exactly that, because the conditions that
trigger them are produced by the direction the session took.

*What that spread is not.* It's tempting to read it as "some days favour longs and some fight
them", and that reading has been tested here and does not hold up. The anchors overlap heavily:
nineteen of them per day at fifteen-minute spacing, each followed for three hours, which amounts to
about two and a half genuinely separate windows per day. A simulated market with *no day-to-day
differences at all* was run through the same geometry and produced a spread as wide, 13% to 87%
against gold's observed 17% to 79%. So the table measures how much of a single day's outcome is
chance, not how much days differ.

*None of which weakens the bar below.* The reason to score against a coin flip on the same day is
the same whether the spread comes from the day's character or from luck: in both cases a raw win
rate is being compared against the wrong thing. Matching on the day removes the shared component
either way. And the two results that have gone through it did not fail because of an argument about
day effects, they failed by direct comparison.

**So the bar this manual now uses is: what would a coin flip have achieved on the same product, on
the same day, taking the same side?** Everything measured from here is scored that way.

Two things have been through it so far, and both failed:

- *Fading a departure from the previous day's area of business.* Five points better than the coin
  flip, with a range from four points worse to fourteen points better. It looked strong before the day
  was accounted for, and what it was really doing was reproducing the direction the day was already
  going: on days that favoured the side it won 67% of the time, on days that fought the side, 29%.
- *Entering with a large ten-minute order-flow imbalance.* No better than the coin flip at any
  threshold. Its raw numbers looked asymmetric, 42% for the buy version against 53% for the sell
  version, which reads as "this works better short" and is entirely the products' own asymmetry
  showing through.

*"You held it for the wrong length of time" has been ruled out on the first of those*, which is
worth knowing because it's the objection any trader raises first. The fade was scored at four
different limits and the answer does not move: *half a point better than the coin flip at thirty
minutes, four and a half at one hour, five and a half at two, five and a half at three*, every one
of them with a range covering zero. The four are not quite the same sample, since a shorter limit
leaves more trades unfinished, and the shortest of them finishes only 57% of trades against 92% at
three hours. But there's no horizon at which this works and no sign of one just outside the window.

*One thing was not excluded, and it is recorded here once rather than sold to you.* Buying below
the previous day's area of business, as opposed to selling above it, held at about *eleven points
better than the coin flip* at two and three hours, and it was the most persistent number the whole
exercise produced. It still covered zero, though only just. It also sits on the side that a falling
market flatters, and the sample was a falling market.

*On 8 August that number stopped being one number.* An area of business can be drawn in more than
one way, and this manual's way isn't the classic one. A later study tried all four drawings on the
same sessions. The most defensible one turns eleven points better than the coin flip into about
*six points worse*. Every drawing still covers zero, so none of them is a finding. *The result
follows the drawing of the level rather than the market.* That is worse news for the idea than a
plain null.

**Treat it as a question somebody should test properly, decided in advance, and not as something to
trade.** That question now exists in writing, fixed in advance, and it needs data that doesn't
exist yet. The difference between a locked question and a number to trade is the whole reason the
rest of this section reads the way it does.

*Both of those are close relatives of cards in chapter 8*, and in both cases the apparent finding was
the day underneath. That is the strongest reason to treat chapter 8 as recognition rather than as a set
of edges.

There is a harder version of the same fact, and as of 5 August it is unsettled. This manual used to
say that in New York hours the median favourable excursion over three hours was clearly smaller than
the floor stop, so a typical entry did not reach 1R at all. That was measured against the older,
wider floors. *Against the corrected floors the two are almost equal*: ES 15.25 against 15.50, GC
10.80 against 11.60, NQ 99.00 against 100.25.

Almost equal is a different statement from clearly smaller, and the excursion figures still need
rebuilding on the same corrected data. *So the honest position today is that a typical New York
entry reaches roughly 1R within three hours, and the measurement cannot yet say which side of it.*
**Do not build a target rule on this number until it is re-measured.** What does survive is the
baseline table above, because that is a race between two symmetric barriers and resizing both
barriers together barely moves it: the tables above were rebuilt on the corrected floors and the
long side moved by under two points on every product. *Outside New York hours the comparison is more
favourable*, which is what the next section is about.

---

## 9.5 The one place the numbers are encouraging

Compare the three-hour favourable excursion against the stop the same session requires.

| | New York hours | outside | the gap |
|---|---|---|---|
| ES | 0.98R | **1.29R** | 0.31R |
| GC | 0.93R | **1.06R** | 0.13R |
| NQ | 0.99R | **1.18R** | 0.19R |

> **These are provisional, updated 5 August.** They put the corrected stop floors underneath
> excursion figures that were measured on the older data and have not yet been rebuilt. The
> direction of the difference is solid. The exact numbers will move.

*Outside New York hours the typical favourable excursion exceeds the stop it needs. During New York
hours it roughly matches it.* True on all three products.

*The size of the gap is the point, not the level.* Whether the New York figure is 0.93 or 1.00
changes little, because either way you are being paid about one stop for three hours of risk. The
overnight session pays between a tenth and a third more for the same three hours, and that
difference is what the rest of this section is about.

The reason is arithmetic. Going from the day session to the overnight session, the noise band shrinks
faster than the three-hour travel does. You need a smaller stop and price still goes about as far.

*The obvious objection has now been checked, and the advantage survived it.* The worry was that
fills are worse overnight, so the extra cost would eat the extra edge. Measuring the quoted spread by
hour says it does not. Crossing the spread twice costs about *0.018R more* overnight on ES,
*0.020R* on NQ and *0.004R* on gold, against advantages of 0.31R, 0.19R and 0.13R. *At worst the
cost is about a tenth of the edge, and on gold it is nearer a thirtieth.*

*But a second objection replaced it, and it is the one that should change what you do.* The spread
is what you pay for the first contract. What collapses overnight is not the spread, it is *how much
size is available at that price.* On ES, about 44 contracts sit at the best price in the New York
afternoon and about *9* sit there overnight. Everything beyond what is showing gets a worse price,
and how much worse has never been measured.

So the rule is about size, not about staying away:

- *One or two contracts: the numbers above are a floor on your cost*, not a measure of it. They are
  the quoted spread. What you actually get filled at has never been measured on these products. At
  this size the overnight advantage looks intact.
- *Ten or twenty contracts on ES: the overnight book cannot fill you at the touch*, your true cost
  is unmeasured and larger, and you should assume it is enough to matter.

*NQ is a separate warning.* It is not a one-tick market at any hour. It averages two and a half
ticks wide in the afternoon and over six overnight, and only about 2 contracts sit at the best price
around the clock. **If your feel for spreads comes from ES, NQ will cost you several times what you
expect.**

*Three things hold this back from being settled, and they matter.* It is one six-month period. The
spread figures are a floor on cost rather than a measure of it, so the objection was weakened and not
closed. And the two measurements being divided by each other were taken over slightly different
definitions of New York hours, one running 09:00 to 16:00 and the other 09:30 to 16:00, in the
direction that makes the overnight advantage look larger than it is.

So this is the most encouraging thing in the manual and it is **not yet a reason to move your trading
hours.** It's a reason to stop assuming the overnight session is the worse place to work.

---

## 9.6 Targets

*No target in this manual has been measured against a specific setup.* What we have is the shape of
the distribution, which is enough to reason about honestly.

The distribution is *skewed*, meaning most entries go almost nowhere and a small number go a long
way. You can see it in the one figure that has been recorded: from a random New York entry on ES the
typical three-hour favourable travel is 15.25 points, and the typical adverse travel is 21.50, so the
middle of the distribution is worse than one to one while the whole thing still has to average out.
The difference is in the tail.

*An earlier version of this section quoted specific figures for that tail. They have been removed,
because the measurement behind them was never recorded and could not be found.* How long the tail
actually is on each product is unmeasured, and it belongs on the research list. What follows uses only
the shape, which is not in doubt.

That shape decides the arithmetic. Breakeven needs 50% at 1R, 33% at 2R, and 25% at 3R. Since a
random long wins 44 to 46% at 1R and a random short 54 to 56%, **a strategy of taking 1R repeatedly
is fighting the distribution on the long side**, and on the short side it is close to a coin flip
before costs rather than an edge. The money in a skewed distribution is in the tail, and a target at
1R sells the tail away.

*Where to put a target, in the absence of measurement.* At a structure, not at a multiple. The
other side of the range. The level that was taken. The thin area price travels through quickly, from
chapter 6.11. The unfinished extreme from chapter 6.12, the end of a move that stopped abruptly rather than
tailing off, **provided it is from today or last night and not from a day already closed**. Then check
the multiple that structure implies, and if it's under 1R the trade is not worth taking regardless of
how good the idea is.

Two target statements in earlier versions of this manual were wrong and are corrected here. *The
centre of the profile is not a reliable default target*, because on a trending day it moves away
from you. And *a thin area is a target rather than somewhere to avoid*, because price travels
through empty space quickly.

---

## 9.7 Unloading the position

Scaling out means taking part of the position off and keeping the rest.

*This has now been measured*, and the result is not what the usual advice says.

Two rules were compared on the same 22,668 random entries: take the whole position off at 1R, against
take half off at 1R, move the stop to your entry, and let the rest run to 2R.

*A note on what was compared.* Both rules take profit at a multiple of the stop, because a multiple
is the only thing you can apply automatically to twenty-two thousand random entries. That is a
research convenience, not a recommendation, and it does not overturn 9.6. *Where you put the target
is a structural question. This section is only about whether you take it all at once.*

*Result one: the difference is tiny.* Taking half off came out *0.006R worse* per trade on
average across long entries. In every product, session and direction the gap stayed under *0.05R*,
against a spread of outcomes of about *1.0R*. On short entries the small advantage runs the other
way, which is the downward skew of these markets showing through rather than anything about scaling
out. Either way the two rules are, for practical purposes, the same rule.

*Result two, and this one corrects an earlier version of this chapter: scaling out did not reduce
how much your account moves. It increased it, in every case measured.*

The reason is mechanical. *Scaling out does not touch your losses.* If price reaches your stop
first, the partial never happened. You were carrying the full position and you lose the full 1R,
exactly as you would have. So the only thing the rule changes is the winning side, and there it
replaces one certain +1R with a range running from about +0.5R to about +1.5R, at roughly the same
average. Taking a fixed outcome and spreading it out while leaving its average alone makes results
more variable, never less.

Be careful with the general version of that argument, because it isn't true in general. Cutting your
wins while leaving your losses alone can perfectly well reduce variance, if it brings the wins closer
to the losses. That is not what happens here. Here the wins are not cut, they are *spread*, and a
spread at a constant average always adds variability. The calming effect people expect comes from
reducing size *before* the loss happens, which is a different rule.

*So the honest case for scaling out is psychological, not statistical.* Banking something on a
winner is easier to live with, and it is long-standing practice to treat judgement as degrading after
a run of losses. Nobody has measured that here, so the benefit is a real one by convention rather
than by measurement. But it will not make your equity curve smoother, and anyone who tells you
it will is selling arithmetic that does not work.

**If that is the reason you are doing it, take the reason seriously and read chapter 12.8**, which is
about what to do after a win and is mostly about doing less than you want to. A rule adopted to make
trading easier to live with is a legitimate rule. It just has to be chosen on that basis, in advance,
rather than reached for in the middle of a trade that is working, which is a different thing wearing
the same clothes.

*What it costs is still real.* It sells the tail. Section 9.6 shows the value is concentrated in the
few trades that travel a long way, and half your position is no longer in them.

*The odds on the runner, once 1R is reached:* it goes on to 2R about *four times in ten* (ES 37%,
GC 41%, NQ 36%) and comes all the way back to your entry about *four times in ten.* Close enough to
a coin flip that it explains why the two rules finish level.

*What to do.* **Pick one rule and use it on every trade.** Changing the rule per trade means you
take profits early on the winners that felt uncertain and hold the losers that felt convincing,
which is the worst possible selection. And since the rules are worth the same, *the only thing your
choice can affect is your consistency.*

**Then stop working on this.** *The gap between these two exit rules is about 0.006R. The gap
between having an edge and not having one is worth roughly 0.16R.* Improving which trades you take
is worth more than twenty times improving how you exit them.

---

## 9.8 Loading the position

Adding to a position you already hold. This is the most dangerous section in the chapter.

**Never add to a losing position.** The reason is not discipline, it is arithmetic. Your stop was
placed where the idea is wrong. Adding as price moves towards it either increases the loss you take
at that stop, or forces you to move the stop, which means abandoning the level that defined the idea.
Both convert a bounded loss into an unbounded one, and both reward you for having been wrong.

*Adding to a winner is defensible, with one condition.* After adding, the total loss if the stop is
hit must be no larger than the risk you accepted at the start. In practice that means the stop on the
whole position must move up as you add, and the added size must be small enough that the combined
risk does not grow.

If moving the stop up to make that work puts it inside normal movement from 9.3, **you cannot add.**
The position you have is the position the market will let you carry.

**Plan the whole thing before you enter.** Decide in advance whether this is a one-part trade or a
two-part trade and what has to happen for the second part. Deciding to add while in a position is
almost always a reaction to the position feeling good, and how a position feels carries no
information about what price will do next.

---

## 9.9 Getting out on time

Depending on the product and the session, between 3 and 19% of entries reach neither the target nor
the stop within three hours. Those positions are not working and not failing.

**Close them.** The idea was that something would happen within the horizon you trade. It did not.
Holding on turns a trade with a defined thesis into a position you own for no stated reason, and the
stop is now protecting an idea that has already expired.

A time-based exit costs you the occasional trade that would have worked later. It saves you from the
much larger category of positions held past the point where you could say why.

*Where three hours comes from, honestly.* It's not a measured number. It's the longest horizon the
study behind this chapter looked at, and it became the rule by being the edge of the data. Treat it as
a stand-in for a limit you set yourself before you enter, which item 7 of the checklist in 9.11
already asks you to do. Whatever limit you choose, do not let it fall between 17:00 and 18:00 ET. The
market is closed then and you can't act on it.

### One narrow exception, and it is about your position, not about the day

There's a real cost to closing at the clock. On the minority of days that run in one direction from
start to finish, a position moving with that direction may still be early at three hours, and the
clock takes you out of it.

The exception is narrow. **It applies only if both of these are true when your limit expires.** The
position is in profit. And it is moving in the same direction the day has been moving.

**If the position is flat or losing when the limit expires, close it, and do not read the day at
all.** This matters more than it looks, and it's the opposite of what most versions of this rule say.
On a day that really is running in one direction, a position still open after three hours and not in
profit is usually open because it is on the wrong side of that day. That day will keep running against
it. Reading the day correctly doesn't help you there. It makes it worse, because a correct trend read
is exactly what would talk you into holding.

*And the exception does not mean hold.* It means changing what ends the trade, from the clock to a
stop. Move the stop up behind price, never closer than the floor in 9.3 for that product and that
session, and let the stop end the trade. If price gives back more than the risk you originally took,
measured from its best point, you're out. That keeps the trade bounded. Trailing by feel does not.

*A first look has now been taken, and it was too small to settle anything.* It followed trades that
were still open at three hours for another three hours, on about forty days per product. Two things
came back, and both are weak. Holding on rather than closing gained nothing that could be told apart
from zero, on any type of day, whether the position was winning or losing. And the type of day added
nothing once the position had been checked: trades pointed with the day did no better than trades
pointed against it, in every group. Forty days is roughly a fifth of what is needed to see an effect
of the size that would matter here, so read this as the question still being open, not as an answer.

What it does support is the shape of the rule above. The thing worth checking at the limit is your
position, not the day. *Until a larger study runs, this exception is one trader's practice with an
argument behind it and one small look that did not contradict it.*

---

## 9.10 A number that arrives with a signal

If the platform supplies a stop or a target, treat it as information rather than instruction.

Chapter 10.7 gives the reason and it is worth repeating here. **A supplied number may be a default
rather than a considered level, and nothing marks the difference.** A stop that appears alongside a
signal looks identical whether somebody chose it for this situation or whether it was filled in
because the field had to contain something.

And a check that always passes isn't a check. If a measure of reward against risk comes out at the
same value on every signal, it is describing how the numbers were built rather than testing the
trade. Passing it tells you nothing.

Place the stop where 9.3 says. Use the supplied numbers to see what the system was looking at.

---

## 9.11 The test before you enter

1. **Where is the idea wrong, and is that beyond normal movement for this product and session?** If
   not, widen it. If widening it makes the trade impossible, there is no trade.
2. **Where could price realistically reach, named as a structure rather than a multiple?**
3. **How far is that target, measured in stops?** Then work out what win rate it needs to break even.
   *At 1R that is 50%, and it is the only fixed number in this step.* Below 1R the required rate
   climbs fast, to 67% at half a stop, and nothing here has measured whether you can reach it. **A
   close target is not automatically wrong, but it is a much higher bar than it looks.**
4. **And what would a coin flip have done here?** Breaking even is not the same as beating nothing,
   and this is the question 9.4 exists to answer. There is no single figure to put in this step,
   which is the point of it: the bar is what a random entry achieved on this product, on this day,
   on this side. The one thing that is fixed is on gold, where a long has to clear *46.9%* and a
   short has to clear *53.1%* before it has done anything at all. If you can't say what the coin
   flip was doing today, you don't know whether the setup is adding anything, and you should size
   as though it is not.
5. **How many contracts make step 1 an acceptable loss?** If fewer than one, no trade.
6. **Is this a one-part or two-part trade, and if two, what triggers the second?** Decide now.
7. **What is your time limit, and what do you do when it expires?** Set it so it does not fall
   inside the 17:00 to 18:00 ET break, when you cannot act on it.
8. **What else are you already holding?** Chapter 10.4 sets a cap on your total open risk, and ES
   and NQ count as one position for that purpose.

*Most setups will fail this test.* That is the correct outcome given everything measured above, and
a chapter that let more through would be lying to you.

---

## What is established and what is convention

*Measured on our own data:* the stop floors in 9.3, the gold example and its thirteen-minute median,
the random-entry baseline in 9.4, and the spread and depth figures in 9.2 and 9.5. The baseline was
resolved by which barrier price touched first, not by which excursion was larger, because excursion
size alone cannot tell you the order. In 9.3 the thirteen-minute median is measured over the positions
that were stopped, not over all of them.

*Also measured on our own data, and it is the only directional result in this manual:* gold's lean
in 9.4, after the drift of each week has been removed. Seventeen independent weeks, rebuilt from
scratch on a second gold contract over a separate nine weeks, and the range does not reach 50%.
**Read what class it is in carefully, because it is easy to promote by accident.** It is a measured
*baseline*, which means it describes what happens from a random moment. It is not a setup, it has no
trigger, and because it has no trigger there's nothing you could observe that would tell you it had
stopped being true. **Every other lean in this manual has to name what kills it, and this one cannot,
so it is not permitted to be traded.** Its only use is the one 9.4 puts it to: raising the number a
gold idea has to beat. *On ES and NQ there is no equivalent and there is not enough record to build
one*, so the raw split between longs and shorts on those two products cannot be separated from the
direction the sample period happened to take.

*Measured, but not established: the session comparison in 9.5.* Two measured numbers were divided by
each other, over slightly different definitions of New York hours, and the result is before costs that
have only been floored and not measured. It's strong enough to describe and not strong enough to move
your working hours on.

*Four limits on all of it.* One six-month period and one volatility regime. Overlapping windows mean
the true independent sample is a few hundred episodes rather than the tens of thousands of
measurements, so treat differences of a few percent as noise. *The measurement drops any entry whose
three hours would run into the daily break*, which removes roughly a quarter of the New York
entries, including the last hour of that session. And **every number here is before commission and
before worse-than-quoted fills.** The one cost that has been measured is the quoted spread, and a
quoted spread is a floor on cost rather than a measure of it.

*Arithmetic, not opinion:* the breakeven rates in 9.6, and the risk argument against adding to
losers in 9.8.

*Also measured on our own data:* the exit-rule comparison in 9.7, including the variance result,
which corrected an earlier version of that section.

*Convention, not measured here:* the entry guidance in 9.2, the rules for adding in 9.8, and the
time exit in 9.9.

*The three hour limit itself is not measured, and it is not even convention.* It's the edge of the
data that produced the numbers in 9.4, and it became a rule by sitting there. That is why 9.9 asks you
to set your own limit instead.

*The exception in 9.9 is one trader's practice with an argument behind it.* Nothing about it has
been measured, and an earlier version of this section was more dangerous than the rule it modified. It
told you to read the kind of day you were in, and to stop closing positions on a day that looked like
it was running. The mistake was not the day read. It was that the day is one thing and your position
is another. On a day genuinely running in one direction, a position still open after three hours and
not in profit is usually open because it is on the losing side of that day, so a correct read of the
day was exactly what would have kept you in it. The version above only lets a position that is already
working stay open, and replaces the clock with a stop rather than with judgement.

*Measuring it is not a re-run of 9.7.* The data stops at three hours, and the question is what
happens after three hours.

*Tested and found nothing:* absorption and sweep events were tested with the direction fixed in
advance and the comparison matched for product, hour and direction, against a baseline of 45.7% and
45.4%. *Not against the 42% figure*, which is a separate measurement and would have been the wrong
comparator here. *No result survived.* Gold, the only product with enough events, came out about
three percentage points above baseline against an honest error band of about ten. **That is not
evidence the markers fail.** It's evidence that 23 trading days of events cannot resolve an effect
of the size that would matter, and chapter 6 already teaches these markers as readings that depend
on state rather than as signals.

**So the position of this chapter is unchanged: this manual still cannot tell you that any setup in
it makes money.** One candidate has now been tested and did not establish anything. That's worth
more than not having looked, and it's worth less than a finding. Chapter 9 is the chapter where that
has to be said plainly rather than softened.
