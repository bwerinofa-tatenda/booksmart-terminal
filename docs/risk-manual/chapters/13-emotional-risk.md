# Chapter 13. Emotional risk

Every rule in this manual can be computed correctly and then not followed. **This chapter is about the
gap between the two**, and it is the only chapter with nothing measured in it at all.

**Say that clearly at the start.** No data in this project describes a trader. The manual can measure
how far price travels against a position and it cannot measure what you do while it happens. So
everything here is either arithmetic about the rule or an argument, and the foot block marks which is
which.

---

## 13.1 What a prop account adds

Trading your own money is hard. A funded account is harder, and the reasons are structural rather
than personal.

**Three pressures exist here that do not exist on your own account.**

**The fee is already gone.** You paid for the attempt before it started, so every day carries a loss
you have already taken and cannot recover by trading. Chapter 12 (The three stages of an account)
gives the rule about it. The rule is easy to state and hard to hold, because the fee is the one loss
that feels like it should be recoverable.

**The target is visible.** Your own account has no target. An evaluation shows you a number and a
distance to it, on the screen, every day. **A visible target converts patience into a cost**, because
every day you do not trade is a day the number did not move.

**The account watches your equity, not your results.** Chapter 5 (What the account actually watches)
established that the firm reads your equity including open positions, on touch, at any instant. **So
you have a live reason to watch a position that you would otherwise leave alone**, and watching is
what produces intervention.

**None of those three is a weakness in you.** They are properties of the account, and they would apply
to anybody sitting in your chair.

---

## 13.2 Decide when nothing is at stake

The one principle this chapter has.

> **A decision made with no position open is a different decision from the same one made with a
> position open, and only the first kind is yours.**

**The test that follows from it.** A rule you can check before the order is a rule. A rule you can only
check afterwards is a report.

"Never risk more than a fifth of the distance to the floor" is a rule. You compute it before you
click. "Do not overtrade" is a report. You find out at the end of the day whether you obeyed it.

**Every item in chapter 15 (The desk protocol) is in the first group**, and that is the whole design
of that chapter rather than an accident of how it is written.

---

## 13.3 After two losses the day cannot be saved, and this is arithmetic

The strongest thing this chapter has is not an argument. It is a table.

The rule shrinks each position, so the third trade of a losing day is much smaller than the two that
came before it. **Ask what payoff that third trade would need in order to bring the day back to flat.**

| distance to the floor | lost on the first two trades | the third trade risks | payoff it needs to flatten the day |
|---|---|---|---|
| past the handover | 0.820 of the daily limit | 0.126 | **six and a half times its risk** |
| two, a fresh account | 0.720 | 0.196 | **three and two thirds** |
| one and a half | 0.540 | 0.192 | **two and four fifths** |
| one | 0.360 | 0.128 | **two and four fifths** |

**The lowest number in that column is above the highest payoff chapter 6 models.** Chapter 6's grid
stops at two and a half times the risk. **So at no point on the whole scale can the third trade make a
two-loss day green.**

**Read what that removes.** The thought that produces a fourth trade is almost always "one more and I
am flat". The arithmetic says you were not going to be flat after the third one either, so the fourth
is not the moment the day was lost. **The day was lost at the second stop and the rule already knew.**

**Now the contrast, because it is sharp and it is where the danger actually sits.**

| after one loss | the second trade needs a payoff of |
|---|---|
| past the handover | about **its own risk**, and slightly under |
| two, a fresh account | **one and a quarter times** |
| one and a half, or below | **one and a quarter times** |

**One loss needs a payoff the grid models. Two need one it does not.** **There is a cliff between the
two and it is worth memorising**, because a trader who feels the same about both will take the same
action after both, and only one of those actions is supported.

**The label on this table.** It is arithmetic over an assumed payoff, so section 6.7's rule binds it.
It may argue you into doing less and never into doing more. Read it as a reason to stop, which is what
it is, and never as a reason to reach for a larger third trade.

---

## 13.4 Inoculation, using chapter 10

Chapter 10 (Losing runs and what is normal) exists partly for this chapter.

**A run you expected is an inconvenience and a run you did not expect is evidence.** The difference is
entirely in what you wrote down beforehand, and it changes what you do.

**So write the run down before you start.** At a 50 percent win rate, over ninety-nine trades, the
longest losing run you should expect is about six. Two maximally bad days in a row arrive in more than
a third of thirty-three-day stretches at that win rate. **Both figures grow if you trade for longer**,
so take the number for the horizon you are actually planning.

**When the run arrives, the correct response is to notice that it is on schedule.** That sentence
sounds glib and it is the operative content of this section. You cannot talk yourself out of the
feeling. You can arrange in advance for the feeling to arrive with a label already attached.

**And chapter 10 section 10.7 removes the other half of the pressure.** A losing run is not evidence
that your method broke, because the sample is far too small to carry that conclusion. **You are not
being told to ignore information. You are being told there is no information there.**

---

## 13.5 Six pre-commitments

These are steps rather than argument, so they are written as steps. Write them where you can see them
during a session.

1. **Take three trades a day at most.** Count trades taken, not losses.
2. **Close a position before you open another one.**
3. **Do not move a stop against yourself. Not once.**
4. **Compute the size before the order, and round down.**
5. **Stop for the day when the count is reached, whatever the result.**
6. **Write one sentence when you break a rule, before the next session starts.**

**Every one of those is checkable before the order.** That is the only property they share and it is
the reason all six are on the list.

---

## 13.6 The cheapest control in the manual

**Item six is the one that does the work and it is the one you will skip.**

When you break a rule, write one sentence naming which rule and what happened. Write it before the
next session starts, not later. **The sentence costs about a minute and it is the only mechanism in
this manual that makes a pattern visible.**

**Why a sentence and not a resolution.** A resolution is a promise about the future and you cannot
check it. A sentence is a record of the past and you can count them. Chapter 15 puts the count in the
weekly review, where **a rule break now and then is a person and rule breaks every session are a
system problem.**

**The most valuable thing the log will ever tell you is how many days you took a fourth trade.** Not
your win rate, not your best day. The fourth trade is the single behaviour that turns a rule-following
account into an unsized one, and it is the only one that leaves a clean trace.

---

## 13.7 What this chapter will not do

**It will not tell you to be disciplined.** That instruction has no content. Every trader who broke a
rule intended to follow it.

**It will not give you a rule you can only check afterwards**, for the reason in section 13.2.

**And it will not claim that any of this works.** No measurement in this project shows that writing a
sentence, or listing six pre-commitments, or expecting a losing run changes what a trader does. **The
argument for all of it is that each item is checkable before the event it governs**, which is a
property of the rule rather than evidence about the reader.

---

## What is established and what is not

**Arithmetic, over an assumed payoff:** both tables in section 13.3. The sizes follow from the rule
with nothing added, and the payoff each trade would need is division. **The assumed payoff is the only
input**, and section 6.7's ratchet rule binds the result, so it may argue you smaller and never larger.

**Arithmetic:** the run figures quoted in section 13.4, which come from chapter 10 and carry that
chapter's swept win rate and its declared understatement.

**Reasoned, carrying no numbers:** the three pressures in section 13.1, the principle and the test in
section 13.2, and the argument for the sentence in section 13.6. Judge them as arguments.

**Not measured, and it is the whole chapter:** whether any of this changes behaviour. **No data in this
project describes a trader.** The manual cannot show that a pre-commitment is kept, that a log is
filled, or that expectation blunts a losing run. Section 13.7 says so in the chapter itself rather than
only here.

**Not measured, and it matters separately:** what the six pre-commitments cost. Item one declines
trades that would have won and item two declines opportunities that arrive while a position is live.
Chapter 8 (Two positions at once) priced the second of those on one measure. Nobody priced the first.

**What this chapter deliberately leaves out.** Every money amount, every lot size and every firm
constant. It also leaves out any claim about what kind of person succeeds at this, because nothing in
this project measures people.
