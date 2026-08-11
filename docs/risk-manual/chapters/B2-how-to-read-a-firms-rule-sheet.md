# Chapter B2. How to read a firm's rule sheet

> *Still, that was the only bucket shop that would take my business at all, and I had to accept
> their terms or quit trading.*
>
> Edwin Lefevre, *Reminiscences of a Stock Operator* (1923)

Part A was written so that a change of firm changes one chapter and not the method, and that only
holds if you can tell which facts about a firm are load-bearing. Answer one of them wrongly and the
cost is not a worse trade: it can be a chapter of Part A describing an account you don't have, or a
position size that is too large everywhere.

Everything else that goes into a size, you can go and establish for yourself. A stop distance is a
measurement taken off the market; the share of a limit a position may spend is the end of an
argument printed in full; chapter B1 (The vehicles you trade) establishes what one contract or one
lot moves. The limit those shares are spent against is the exception. It reaches you as prose, in a
document the other party wrote and finished before you arrived, and what a sentence in it means is a
fact about that firm rather than something you can derive. So the only handle you have on it is
which questions you put to it, and when.

The moment is before the money moves. Read early, a term is a reason to buy this plan or a different
one. Read late, it is a condition you already hold, and trading well does not amend it.

This chapter owns the questions. It names no firm and settles none of them for one, because a
question belongs to every rule sheet while an answer belongs to a single plan; chapter B3 (Alpha
Capital Pro 6%) works one plan's set.

Section B2.1 is the list, to be worked with the rule sheet open.

---

## B2.1 The nine questions

Work down this list with the firm's rule sheet open, and write the answers down. Chapter B3 is the
template for what a completed set looks like, and you will need your own the first time something
surprises you.

| # | the question | what it decides |
|---|---|---|
| 1 | What is the **daily loss limit**, as a percentage? | Every position size you ever take |
| 2 | What is the **total loss limit**, as a percentage? | The floor, and the whole risk ramp |
| 3 | Is the total loss limit **static or trailing**? | Whether chapter 11 applies at all |
| 4 | Is the daily limit measured from **balance, equity, or the higher of the two**? | Whether a floating loss is charged to today |
| 5 | Does the firm read **equity or closed balance**, and **on touch or at a snapshot**? | Whether your stop or your worst point ends the account |
| 6 | **When does the day reset**, in your own local time? | Which trades you may open late in a session |
| 7 | What is the **profit target**, per phase? | How long the campaign is, and nothing else |
| 8 | Is there a **time limit**? | Whether a slow, safe account can still fail |
| 9 | Is there a **consistency rule**, what is it a share of, and what carries it: the account, or the payout schedule you chose? | Whether a single very good day costs you |

Questions 1 to 5 change your position size. Questions 6 to 9 change your plan. If you only have
time for half the list, do the first half.

---

## B2.2 The three answers that would rewrite this manual

Most of the answers move a number. Three of them break something structural, and those are the ones
to recognise on sight.

### A trailing total loss limit

Question 3, and it is the most important question on the sheet.

A *static* floor is a fixed amount of money below your starting balance. It never moves, so profit
you bank becomes permanent distance between you and it. That is the mechanism the whole of chapter 11
(The risk ramp) runs on.

A *trailing* floor follows your highest equity upward instead. Banked profit stops being a cushion,
because the floor comes up behind it. You can be substantially in profit and no further from failure
than you were on your first day.

So chapter 11's ramp inverts. Chapter 11 section 11.5's argument that banked profit buys you room is
false, and the crossover identity in section 11.4 does not hold. **On a trailing plan, read chapter 11
as a description of something you do not have.**

How to spot it in the marketing: a trailing floor is often described as a drawdown that "protects
your profits" or that "locks in" at the initial balance once you pass it. The locking clause is the
part that matters. A floor that trails and then freezes at the starting balance behaves like a
trailing floor during the dangerous part and a static one afterwards.

### Equity, on touch

Question 5, and chapter 5 (What the account actually watches) is entirely about it.

If the firm reads *closed balance*, only completed trades count and your stop is your worst case.
If it reads *equity including floating profit and loss*, the deepest point your open position ever
reached counts, whether or not you were watching and whether or not the trade later recovered.

*On touch* means at any instant, for any length of time. Some firms read equity at the end of the
day, which is a very different rule.

Assume the gentle reading and get the harsh one, and every position size in Part A is too large,
because Part A already assumes the harsh reading. **You are safe if you assume equity on touch and are
wrong. You are not safe the other way round**, which is why this manual assumes it everywhere.

### A time limit

Question 8, and it decides whether a slow, safe account can still fail.

A plan with no time limit turns one whole failure mode off. You cannot fail by being slow. The only way
out is a breach or giving up, so every argument in Part A for taking less risk gets cheaper.

A plan with a time limit puts the two failure modes in tension. Trading too small now fails you at
the deadline, and chapter 7 (The size of one day) has to be read with that in mind.

The manual's simulations do impose a deadline, and it is not a firm's rule. They run each account to a
fixed horizon of about four hundred trading days and then stop. That is what to hold in mind reading
chapter 6 section 6.7, which points out that in the most cautious cell of its grid most of the
failures are not breaches at all: they are accounts still alive, still solvent and still short of the
target when the model's clock ran out. On a plan with no time limit those are not failures. On a
plan with one, they are.

---

## B2.3 The traps

These are the places where a rule sheet is accurate and still misleads. **Each one has cost somebody
an account.**

A loss limit is a percentage of something. Of the initial balance, of the current balance, or of
the day's opening balance? On a static plan they diverge as soon as you make money, so question 1
is not answered until you know the base.

"Daily drawdown" can mean two different things. It can mean the loss you are permitted from today's
start, or it can mean a floor that sits at a fixed distance below your equity and moves up with it.
The second is a trailing daily limit, and it behaves very differently late in a good day.

The reset hour belongs to the firm's platform, and it need not match either your local clock or the
exchange's session. Chapter 14 (Operational risk) section 14.1 works through the two daylight-saving
cases and shows that a trader whose own region has no clock change is still exposed to one of them.

A consistency rule usually delays a payout rather than failing an account. That is a real
difference, and it makes a consistency rule a planning problem rather than a safety one. Two further
things decide whether it reaches you at all, and question 9 asks for both. A rule of this kind may
be carried by the payout schedule you elected rather than by the account, in which case a different
schedule is a way out of it that costs you nothing. And it is always a share of something, so find
out what: your profit since the account opened reads very differently from your profit inside the
one withdrawal window you are asking about. Don't assume you are naturally under the threshold,
though: chapter 12 (The three stages of an account) section 12.6 shows that this manual's own rule
can produce a single day worth more than a whole phase target.

The evaluation rules and the funded rules are often different documents. The consistency rule, the
payout cycle and sometimes the loss limits change when you pass. Read both before you start.

And a rule that is not on the sheet may still be enforced. Inactivity clauses, prohibited strategies
and restrictions around scheduled news are frequently in the terms of service rather than the plan
page. Chapter 12 section 12.1 names this class: some firms end an account with no loss at all. It says
a rule of that kind cannot be survived by good risk management. It can only be known about.

---

## B2.4 What to do when the sources disagree

They will disagree. Firms change terms, secondary sites go stale, and support staff answer from
memory. So carry an order of authority, best first.

1. *Your own dashboard*, showing your own account. A figure the platform displays about your account
   is the figure being enforced on your account.
2. *The firm's own current rule page*, read today.
3. *The firm's support*, in writing, with the reply kept.
4. *Anything else*, which includes review sites, comparison tables and this manual.

> **When two sources disagree and you cannot settle it, take the harsher one and size from that.**

Sizing from the harsher reading costs you some profit if you are wrong. Sizing from the gentler one
costs you the account. That is section 0.4's ratchet rule applied to a firm's paperwork, and it is the
only defensible way to act on an unsettled fact.

Write down which answers are confirmed and which are assumed. Chapter B3 does exactly this, and it
marks its own unverified figures rather than presenting a clean sheet it cannot support.

---

## B2.5 Before you buy

Five things to do, in order, before any money changes hands.

1. **Answer questions 1 to 5.** If you cannot answer question 3 or question 5, don't buy yet.
2. **Check whether the total loss limit is at least twice the daily one.** Chapter 11 section 11.4
   shows that the risk ramp behaves differently below that ratio, and the difference is not in your
   favour.
3. **Work one day of the sizing rule in money**, the way chapter B3 does. If the first position comes
   out below the smallest size your instrument permits, the account is too small for that instrument.
4. **Find the reset hour in your own local time**, and find out which of the two daylight-saving cases
   you are in.
5. **Read the funded rules as well as the evaluation rules.**

One question worth asking sits on no rule sheet. Ask what happens to an open position when the
account breaches. Some firms close it, some don't, and the answer decides whether a breach costs you
exactly the limit or somewhat more.

---

## What is established and what is not

*Reasoned:* the whole chapter. It prints no figure belonging to any firm, which is deliberate: a
firm-neutral chapter carrying a firm's numbers would be a firm-specific chapter wearing the wrong
title. The few numbers it does print are counts and ratios that belong to the manual: nine questions,
a total limit of at least twice the daily one, the model's four hundred day horizon.

*The nine questions are derived rather than surveyed.* Each one is on the list because a different
answer changes something specific in Part A, and the "what it decides" column names what. Nobody
surveyed a set of firms to check that these nine are the ones that vary in practice, so treat the
list as complete with respect to this manual rather than complete with respect to the industry.

The three structural answers in section B2.2 are traced to their chapters: the trailing floor against
chapter 11, equity on touch against chapter 5, the time limit against chapter 7. Those dependencies
are real and stated in those chapters, so this section reports them rather than asserting anything
new.

*Convention:* the order of authority in section B2.4. It is a ruling about how to act under
uncertainty rather than a measurement, and it follows from section 0.4's ratchet rule rather than
from anything observed.

*Not measured, and it matters:* how often firms actually change these terms. The advice to read the
current page rather than a remembered one assumes terms move. That assumption is untested here,
though the manual's own experience of three sources disagreeing about one firm's consistency rule is
consistent with it.
