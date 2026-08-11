# Chapter 11. The risk ramp

> *When I am trading poorly, I keep reducing my position size. That way, I will be trading my
> smallest position size when my trading is worst.*
>
> Paul Tudor Jones, quoted in Jack D. Schwager, *Market Wizards* (1989)

An instruction to trade smaller as you lose is not worth much on its own, because it names no
quantity. It does not say how much smaller, or smaller measured against what, or on what terms the
size is allowed back. A reduction with none of that settled ends up decided during the drawdown that
provoked it, by the person the drawdown is happening to.

You arrive holding most of the parts. Chapter 6 (The size of one position) built an opener with a
clause that reads your distance to the account's floor, so the size it gives you already depends on
how much room is left below you; chapter 7 (The size of one day) bounds what a whole day of trades
may cost; and chapter 10 (Losing runs and what is normal) says how long the losing stretches that
cross those mornings should be expected to run. Each of the three works at short range, over one
trade, one day or one run. And that floor clause has no trigger on it and nothing to switch on, so
inside any one trade its output is just a figure, and a wrong figure looks exactly like a right one.

Stand back to the length of a whole account and the same clause draws a shape. This chapter follows
one account across its whole life, and what it owns is the shape chapters 6 and 7 were already
drawing there.

What follows locates you on that shape, meets it against a hazard chapter 2 left open, and measures
what having it is worth.

---

## 11.1 The coordinate, restated once

Chapter 6 measures where you stand as your *distance to the floor, counted in daily limits*. Take
the money between your equity and the total loss line, and divide it by today's daily limit. A fresh
account on a plan whose total limit is exactly twice its daily one stands at a distance of two.

That coordinate is the horizontal axis of this whole chapter. It is used rather than a percentage of
your balance because it contains no firm constant, so the shape below is the same shape on every
plan.

---

## 11.2 The shape

The opener is the smaller of two fifths of the daily limit and a fifth of the distance to the floor.
Written as a share of your equity, that is your plan's daily limit percentage multiplied by whichever
of those two is smaller.

| distance to the floor | the opener, as a share of the daily limit | what is deciding it |
|---|---|---|
| three | 0.400 | two fifths |
| two and a half | 0.400 | two fifths |
| **two** | **0.400** | **the two agree exactly** |
| one and a half | 0.300 | the floor |
| one | 0.200 | the floor |
| a half | 0.100 | the floor |
| a quarter | 0.050 | the floor |

The shape is a flat line and then a straight slope, and they meet at a distance of two. Above the
corner the size is a constant share of your equity. Below it the size is proportional to the distance
remaining, so it falls in a straight line towards the floor and reaches nothing exactly when the
distance does. That is the ramp: one corner and two straight pieces.

The lower half is the important half, because a straight line through the origin has a property that
a *staircase*, a rule that cuts your size at fixed thresholds rather than continuously, does not.
Every step down the
ramp is the same proportional step. Losing half your remaining distance always halves your size,
wherever you are. The rule does not become harsher in drawdown and it does not become gentler. It is
the same rule at every point.

---

## 11.3 Where you start on it, and this is the surprise

A fresh account on a doubling plan stands exactly at the corner.

That is not an approximation. The floor cap at the initial balance and the two fifths opener are the
same number by identity when the total limit is twice the daily one, and chapter 6 records the
identity. So the very first money you lose puts you on the slope. There is no flat stretch to
spend.

Plans of other shapes start elsewhere, and the difference is worth knowing before you buy one.

| the plan's total limit, against its daily limit | where a fresh account starts | is there a flat stretch? |
|---|---|---|
| more than twice | above the corner | yes, and the wider the ratio the longer it is |
| **exactly twice, the common shape** | **exactly at the corner** | **no** |
| less than twice | below the corner | no, and the size is already reduced on day one |

**The third row deserves a warning.** On a plan whose total limit is less than twice its daily one,
your opener is smaller than two fifths of the limit before you've taken a single trade, and every
figure in chapters 6 and 7 that assumes a distance of two is too large for you. Section 6.4 has the
scale to use instead.

That third row is also the row where the rest of this chapter stops applying, which section 11.5
returns to.

---

## 11.4 The ramp meets the hazard at exactly one point

Chapter 2 (The two barriers) found a balance where the firm's own daily limit turns lethal. Below it,
a day in which you lose precisely what the firm permits takes you to the floor. Chapter 2 called that
the crossover and promised that this chapter would meet it.

Here is the meeting, and it is cleaner than chapter 2 could state it.

> **The crossover is the balance at which your distance to the floor equals exactly one daily limit.**

That is true on every plan of every shape, with no condition attached, because it is what the crossover
means. One full permitted day is one daily limit, and if that is the whole distance remaining, one
full permitted day reaches the floor.

Now put the ramp beside it. At a distance of one the ramp has cut your opener to half of what it was
at the corner. So on any plan that started at or above the corner, the balance where the firm's
limit becomes lethal is the balance where your own size has already halved.

| plan shape | crossover and halving balance | do they coincide? |
|---|---|---|
| more than twice | both at a distance of one | **yes** |
| exactly twice | both at a distance of one | **yes** |
| less than twice | the halving lands **beyond** the crossover | no |

Read the exception rather than skipping it, and read which way it fails. The identity holds whenever
the account had a flat stretch or began at the corner, which covers every plan shape in common use.
It fails on a plan whose total limit is less than twice its daily one.

On such a plan the crossover arrives first and the halving lands deeper. The account starts below the
corner, so its opener was already reduced on the first day, and half of an already-reduced number
sits further down the slope than a distance of one. **So at the moment the firm's daily limit turns
lethal, the rule has not yet halved you.** It has cut you to some fraction above a half, and it
reaches the half only after the crossover has passed. That is the wrong order, and you should know it
applies to you. On every other plan shape the rule gets there first and you never need to watch the
crossover. On this one you do.

Nobody arranged the coincidence. The rule was built from the account's two barriers and the hazard
was found by reading the same two barriers a different way, so the two arithmetics were always going
to meet. It is still worth knowing, because on any plan that starts at or above the corner it means
you never have to watch the crossover. By the time you reach it the rule has already done what you
would have wanted to do.

---

## 11.5 The ramp goes down and it comes back up the same line

There is no ratchet in either direction. Win your way from a distance of one back to a distance of two
and your size returns to exactly what it was, by the same straight line, with no penalty for having
been down there.

And it does not continue upward past the corner. This is the half readers get wrong.

*Why the top is flat.* Your daily limit is a percentage of your balance at the start of the day, so
it grows as your account grows. The opener is two fifths of that limit. So above the corner your
size in money rises with your balance and your size as a share of your balance never moves. You
don't become more aggressive by winning. You become larger in money and identical in fraction.

That is worth stating as a rule you can check. Past the corner, your opener is the same percentage of
equity that it was on your first day. If you ever compute a larger one, you've made an arithmetic
error or you've changed the rule.

The one thing that changes with success is the corner: it recedes. Every unit of profit you keep
raises your
equity while the floor stands still, so your distance to the floor grows and the slope gets further
away. Banked profit does not buy you a bigger fraction. It buys you room. That is the one free
advantage the account structure gives a trader who is ahead, and chapter 12 (The three stages of an
account) is where it matters most.

---

## 11.6 What the ramp is worth, measured

The ramp can be removed and the rest of the rule left intact. Doing that is the control, and it gives
the clearest campaign-level measurement of a single clause in this manual.

*Chance of passing both phases, at a 60 percent win rate and a payoff of twice the risk. Single-phase
breach rate in brackets.*

| | the S&P index | gold | the Nasdaq index |
|---|---|---|---|
| **the rule, with the ramp** | **93.0% (3.6%)** | **93.9% (3.1%)** | **96.9% (1.6%)** |
| the same rule with no ramp | 71.5% (15.5%) | 73.1% (14.5%) | 76.0% (12.8%) |
| **what the ramp is worth** | **21.5 points** | **20.8 points** | **20.9 points** |

The ramp roughly quarters the chance of breaching a phase, from about one attempt in six to about one
in twenty-eight on the S&P index, and by a wider factor still on the Nasdaq index.

Now set it beside the other control, because the comparison is the finding. Chapter 6 measured what
the within-day decay is worth by running a flat position all day. That is worth 14.7 points on the S&P
index, 16.4 on gold and 17.9 on the Nasdaq index.

The ramp is worth more than the decay on all three products. That is not what a reader would
guess. The decay is the clause the rule is usually described by, and the ramp is the clause that
arrived last.

*Why the ramp wins.* The decay forgets everything each morning, because it works on a daily limit
that resets. The ramp does not forget, because it works on a distance to a floor that never moves. A
clause with a memory outperforms a clause without one across a campaign, and a campaign is many
days.

Remove both and the account passes about two attempts in three, at 65.9 percent, 65.7 percent and
66.0 percent. That is less bad than removing them separately and adding the damage up, which tells you
the two clauses overlap. They are partly doing the same job by different routes, so neither figure
above should be read as an independent contribution.

**The label on this table is simulated, and section 0.4's rule applies to it in full.** It may argue
you into a smaller size and never into a larger one. What it is being used for here is narrower and
safer than sizing: it compares the rule against the same rule with one clause deleted, holding every
other input fixed. That is the one comparison a simulation is genuinely good at.

---

## 11.7 What the ramp does not do

It does not stop you. Chapter 7 section 7.4 showed that the account ends at the smallest tradeable
size rather than at the floor, and that this rule reaches that wall much closer to the floor than the
manual's first version did. The ramp is the reason. A rule that keeps cutting your size can keep
producing legal sizes a long way down.

So the ramp protects the account and not the campaign. It makes a breach much less likely and it
makes a slow death somewhat more likely, and chapter 7 argues that the second of those is not a
consolation.

It does not make a losing method profitable. Every figure in section 11.6 assumes a win rate that
the sweep in chapter 6 shows to be doing most of the work. The ramp improves a good position and it
also improves a hopeless one, and neither improvement is an edge.

---

## 11.8 A withdrawal does not move you down the ramp

Once you're paid, you take money out, and taking money out lowers your equity. On the face of it that
walks you down the slope.

It does not, because the floor moves with it. The firm lowers the total loss line by the amount you
withdraw, so the money between your equity and the floor is unchanged and a withdrawal never walks
you down the slope.

One refinement is needed, because this chapter measures the distance in daily limits rather than in
money. The daily limit is a share of your balance, and a withdrawal lowers your balance, so the same money
distance divided by a smaller daily limit is a slightly larger distance. A withdrawal therefore
moves you a little way up the ramp, while your position in money gets slightly smaller because
the daily limit it is a share of got smaller. Both effects are small and both are in the safe
direction.

**Read the source before you rely on it.** This is a stated answer rather than a published page. It
describes how the firm behaves, and no page of this firm's has been read on the question at all.
**Confirm it on your dashboard before your first withdrawal**, and chapter B2 (How to read a firm's
rule sheet) tells you what to look for.

The answer matters here because the whole coordinate of this chapter is the distance to the floor. A
firm that lowered your equity and left the floor where it was would move you down the ramp by the
full amount of every withdrawal, and taking regular payouts would ratchet your own size downward for
no reason connected to your trading.

---

## 11.9 A trailing floor voids this chapter entirely

Everything above assumes the total loss line stands still once it is set.

Some accounts don't work that way. On a trailing arrangement the floor follows your highest equity
upward, so profit does not buy room and the distance to the floor is capped at whatever the trailing
rule allows.

**On such an account the ramp has no flat top, the corner does not exist where this chapter puts it,
and section 11.4's identity is meaningless**, because the crossover is not a fixed balance. Chapter 0
warned that chapters 6, 7 and 11 are wrong for you in that case and that the error is not small. This
is the chapter where it is largest.

**This is the first thing to check about any new firm**, before the limits, before the targets and
before the fee.

---

## What is established and what is not

*Arithmetic:* the shape in section 11.2, the starting positions in section 11.3, the identity
in section 11.4, and in section 11.5 both the constant fraction above the corner and the receding
corner that follows from it. Each follows from the rule and the account terms with nothing added,
and none of them needs a firm constant.

*Where chapter 2 hands this over.* Chapter 2 section 2.5 states the identity between the halving
balance and the crossover, with the condition that the account starts at or above the corner, which
means a total limit at least twice the daily one. Section 11.4 is where that condition is worked,
and it prints the exception chapter 2 points at. The counter-example that broke the same identity
under the manual's first rule no longer breaks it under this one, so the result is stronger than it
was, in a narrower form.

*Simulated:* every figure in section 11.6. Two assumed inputs, neither measured on this system,
which are the win rate and the payoff. The draw distributions underneath are measured. **This is the
same evidence class as chapter 6's pass table and it carries the same veto rule**, so it may argue
you smaller and never larger.

*Why the simulated comparison is nonetheless worth printing.* It holds every input fixed and
deletes one clause. That is a paired comparison rather than an absolute claim, and the absolute levels
matter much less than the gap between the rows.

*Asserted, and not confirmed against the firm:* the withdrawal answer in section 11.8. Section 11.8
says why it has not been confirmed.

*Reasoned, carrying no numbers:* the argument in section 11.6 that a clause with a memory
outperforms one without across a campaign, and the argument in section 11.7 that the ramp trades a
breach for a slow death. Judge both as arguments.

*Not measured, and it matters:* whether a continuous ramp is easier or harder to follow than a
staircase. This chapter claims the absence of a trigger is an advantage, because there is no moment at
which you argue with the rule. No data in this project describes a trader, so that claim rests on
reasoning alone.

*What this chapter deliberately leaves out.* Every money amount, every lot size and every firm
constant. The two plan shapes in sections 11.3 and 11.4 are written as ratios between a plan's own
two limits, so they name no firm.
