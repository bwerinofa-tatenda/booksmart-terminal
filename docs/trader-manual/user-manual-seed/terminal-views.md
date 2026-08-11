# Seed for the user manual: the terminal views

**Status:** seed, not a chapter. Extracted from trader-manual chapter 11 on 2026-08-05.
**Why it moved:** chapter 11 was organised by terminal view, which is a user-manual organisation. The
trader manual is meant to be tool-agnostic: it teaches what to look for, not where to click. The
operator approved the split on 2026-08-05.

**What was kept in the trader manual and deliberately not moved here:** what machine information is
for, the order in which to consult information, how much weight to give a machine's output, when to
distrust all of it, and the session routine. Those are trader doctrine that happen to be about a
tool, not a tour of a tool.

**Before this becomes a chapter, three things must be done.**

1. **Rewrite it against the live interface.** This describes what each area is *for*. It does not say
   where anything is, because the layout is still changing. That tour is written with the operator
   once the layout settles, and not before.
2. **Repoint every cross-reference.** Everything below cites the trader manual by part number. In a
   user manual those become either links out to the trader manual or short restatements. They cannot
   stay as bare part numbers.
3. **Re-check the doctrine that travelled with it.** Some paragraphs below are trader judgement
   rather than description. Each one that survives into the user manual must still carry the
   condition that switches it on and the observation that voids it, per the 2026-08-05 ruling. A
   user manual is not a licence to state a lean without its condition.

**One duplicate was checked before the move.** The caution that the profile's centre is a reasonable
target in balance and runs away from you in trend already lives in trader-manual chapter 9.5, so moving
it here loses nothing.

---

## The chart

Price and levels. Use it for the obvious prices in chapter 7.3, and for judging the state in chapter 2.

Two habits worth building.

**Compare range against net move on every timeframe you look at.** How far it travelled against how
far it got. chapter 2.2 explains why this one comparison separates a trend from violent balance, and the
chart is where you make it.

**Check today's movement against the normal figures in chapter 3.3.** A chart always fills the screen, so
a quiet day and a violent day look similar until you read the numbers on the side. Knowing that a
typical half hour moves about 15.50 points on ES during New York hours is what turns a chart from a
picture into a measurement.

---

## Order flow

What actually traded, and what is resting waiting to trade. This is where chapter 6 lives.

The single most valuable thing here is the one described in chapter 6.2: **heavy activity in one
direction with no price progress.** That is absorption, it is the hardest thing to see on a plain
chart, and it is the main reason to have this view open at all.

Keep chapter 6.13 in mind while reading it. Several displays here are built from the same underlying
record of which side crossed the spread. They will agree with each other, and their agreement is not
three confirmations. What is resting in the market is a genuinely separate reading from what has
already traded, and those two disagreeing is more informative than either one alone.

---

## The profile

Where business has been done, over whatever period you choose. This is the most underused view in the
terminal and it answers the first of the three questions in chapter 1.9.

Use it for the area, the concentration, and the thin patches. The thin patches matter in the way
chapter 6.11 describes: they are good targets and bad places to expect a reaction, because there is nothing
there to react.

One caution about the moving centre of the profile. On a balanced day, the price where most business
has been done is a reasonable expectation for where price returns. **On a trending day it moves away
from you continuously**, and using it as a target on a trend day means chasing a number that is
running in the direction you do not want.

---

## Options

Positioning, from chapter 5. Two things to take from it and no more.

**The heaviest strikes.** Mark the three to five largest. Treat them as places price is likely to
stall and stick rather than as support or resistance in the usual sense.

**Whether hedging is currently dampening moves or amplifying them.** This decides whether breakouts
run or fail today, which is the single largest swing in how chapter 6 should be read.

Hold all of it loosely. chapter 5.9 explains that dealer positioning is estimated rather than observed,
and the estimate rests on an assumption about who bought and who sold that is usually reasonable and
sometimes wrong.

---

## What is still missing from this seed

**The screen tour itself.** Where each view lives, what the controls do, how to change the period on
the profile, how to add a level to the chart. None of that is here, because none of it was in the
trader manual. It has to be written against the live interface.

**Everything that is not a view.** Setup, configuration, alerts, the Telegram threads, what arrives
where. A user manual covers all of that and chapter 11 never touched any of it.
