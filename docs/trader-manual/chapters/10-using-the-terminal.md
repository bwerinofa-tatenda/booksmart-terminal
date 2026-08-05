# Part 10. Using the terminal

The terminal watches more things at once than you can. That is the whole of its advantage. It is not
better than you at deciding, and it does not know what you concluded in Part 6.

This chapter is about how to use it without letting it think for you.

---

## 10.1 What it is for

**It answers questions faster than you could answer them yourself.** Where was business done. What is
resting in the market. How much has traded compared with normal. Where the large trades sat. These
are all things you could work out by hand, slowly, and by the time you finished the situation would
have changed.

**It is not a source of decisions.** Everything it produces is built from the same market you are
looking at. It has no extra information. When it tells you something, it is a faster reading of what
you could have read, not a better one.

That distinction matters most when the two of you disagree. If your analysis says one thing and the
terminal says another, you are not outvoted. You are looking at a second reading of the same evidence,
and the useful response is to find out which of you is looking at something the other missed.

---

## 10.2 Look at things in the order from Part 6

The terminal presents everything at once. That is convenient and it is also the main way it damages
your process, because seeing a signal before you have built context inverts the whole sequence.

Use this order.

**First, where business has been done.** The profile view. This gives you the area from Part 1 and
lets you answer whether price is inside it or outside it.

**Second, the chart, for the obvious prices.** Yesterday's high and low, the overnight extremes, the
opening price, and any level that has held repeatedly. This is your context and your positioning
skeleton.

**Third, options positioning.** The heavy strikes from Part 4, and whether the market is likely to be
in the dampening or amplifying condition.

**Fourth, and only fourth, order flow and signals.** These are confirmation, and Part 6 says
confirmation is a check on an idea you already have.

If you open the terminal and look at signals first, you have skipped to step four, and everything you
find after that will be evidence for whatever the signal suggested.

---

## 10.3 The chart

Price and levels. Use it for the obvious prices in Part 6.3, and for judging the state in Part 2.

Two habits worth building.

**Compare range against net move on every timeframe you look at.** How far it travelled against how
far it got. Part 2.2 explains why this one comparison separates a trend from violent balance, and the
chart is where you make it.

**Check today's movement against the normal figures in Part 3.3.** A chart always fills the screen, so
a quiet day and a violent day look similar until you read the numbers on the side. Knowing that a
typical half hour moves about 15.50 points on ES during New York hours is what turns a chart from a
picture into a measurement.

---

## 10.4 Order flow

What actually traded, and what is resting waiting to trade. This is where Part 5 lives.

The single most valuable thing here is the one described in Part 5.2: **heavy activity in one
direction with no price progress.** That is absorption, it is the hardest thing to see on a plain
chart, and it is the main reason to have this view open at all.

Keep Part 5.13 in mind while reading it. Several displays here are built from the same underlying
record of which side crossed the spread. They will agree with each other, and their agreement is not
three confirmations. What is resting in the market is a genuinely separate reading from what has
already traded, and those two disagreeing is more informative than either one alone.

---

## 10.5 The profile

Where business has been done, over whatever period you choose. This is the most underused view in the
terminal and it answers the first of the three questions in Part 1.9.

Use it for the area, the concentration, and the thin patches. The thin patches matter in the way Part
5.11 describes: they are good targets and bad places to expect a reaction, because there is nothing
there to react.

One caution about the moving centre of the profile. On a balanced day, the price where most business
has been done is a reasonable expectation for where price returns. **On a trending day it moves away
from you continuously**, and using it as a target on a trend day means chasing a number that is
running in the direction you do not want.

---

## 10.6 Options

Positioning, from Part 4. Two things to take from it and no more.

**The heaviest strikes.** Mark the three to five largest. Treat them as places price is likely to
stall and stick rather than as support or resistance in the usual sense.

**Whether hedging is currently dampening moves or amplifying them.** This decides whether breakouts
run or fail today, which is the single largest swing in how Part 5 should be read.

Hold all of it loosely. Part 4.9 explains that dealer positioning is estimated rather than observed,
and the estimate rests on an assumption about who bought and who sold that is usually reasonable and
sometimes wrong.

---

## 10.7 Signals and briefs

The system's own opinion, and the place where the most care is needed.

**A signal is a suggestion, not an instruction.** It was produced by the same information you have,
and it does not know your context.

**A signal's confidence is not evidence.** A system stating something firmly is not the same as the
thing being more likely. Confidence is produced by the process, not measured against outcomes.

**Numbers that arrive with a signal were not necessarily chosen for your trade.** If a stop or target
appears alongside it, it may be a default value rather than a considered level, and nothing marks the
difference. Place your own stop where Part 9.2 says it belongs.

**A check that always passes is not a check.** If some measure of reward against risk comes out at the
same value every time, it is describing how the numbers were built rather than testing the trade.

The right use of signals is narrow and genuinely valuable: **as an attention tool.** Something
happened on a product you were not watching. Go and look. Then run Part 6 from the beginning, in
order, and reach your own conclusion. If your conclusion is that there is no trade, there is no trade,
regardless of what the signal said.

---

## 10.8 The written commentary

Where the system explains its reasoning in words rather than numbers.

Read the reasoning, not the conclusion. The value is in finding out what it noticed, particularly
anything you did not. The conclusion at the end is worth exactly as much as the reasoning that
supports it, and no more.

Be aware that written commentary is persuasive in a way that a number is not. A well-argued paragraph
feels like better evidence than the same claim stated as a figure. It is not.

---

## 10.9 When to distrust the whole thing

**When the feed has been interrupted.** Part 9.5 covers this properly. Every view in this chapter is
computed from a record of what traded, and an incomplete record produces confident, normal-looking,
wrong output across every screen at once.

**When activity looks unusually low for the time of day.** Check it against Part 3.3 before concluding
the market is quiet. Missing data and a quiet market look identical.

**When the wrong contract is being shown.** After a changeover, a chart can look calm while the real
activity has moved elsewhere.

**Around scheduled events.** Every reading in this chapter describes structure, and structure stops
working during releases.

**When it agrees with you too easily.** If everything you open confirms what you already decided,
consider that you are choosing what to open. This is not a fault in the terminal.

---

## 10.10 A session routine

Before the session, in this order: the profile for the area, the chart for the obvious prices, options
for the heavy strikes and the condition, then Part 3 for what kind of hour you are heading into. Write
your context sentence from Part 6.2 before you look at any signal.

During the session: order flow for confirmation at the places you already identified. Signals as an
attention tool for products you are not watching.

After the session: what you expected, what happened, and which step of Part 6 was wrong when you were
wrong. Almost always it is context, and almost always it was written after the signal rather than
before.

---

## What is established and what is convention

**Facts about the system:** the areas described here exist and show what this chapter says they show.
The cautions in 10.7 about default numbers and about a check that always passes come from examining
how the system actually behaves, and both are real rather than hypothetical.

**Convention and reasoning, not measured:** the order of use in 10.2, the routine in 10.10, and the
guidance on how to weigh each view. These follow from the earlier chapters rather than from any
measurement.

**The gap in this chapter.** It describes what each area is for and how to think about it. It does not
give you a tour of the actual screen, because the interface is still changing and a description
written now would be wrong by the time you read it. **That tour should be written against the live
interface, with the operator, once the layout settles.** Until then, this chapter tells you what to
look for rather than where to click.

**A note on what is deliberately absent.** Nothing in this manual explains how the system works
internally, and nothing in it should. If a question can only be answered by describing the machinery,
it is not a question a trader needs answered, and an explanation that depends on it is not ready to be
in this manual.
