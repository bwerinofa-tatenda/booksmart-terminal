# Chapter 12. The three stages of an account

> *Any good strategy involves risk. If you think your strategy is foolproof, the fool may well be
> you.*
>
> Phil Rosenzweig, *The Halo Effect* (2007)

An unwise bet is easiest to argue for when you are behind, and what you are behind does not have to
be a benchmark or a rival. On a prop account it is the fee: money spent before the first trade, and
a loss the next trade appears able to win back. A reader who has not thought past the account in
front of them meets that argument with nothing prepared.

Every rule this manual has built so far is computed inside a single account and finishes with it.
Chapter 11 (The risk ramp) followed one account across its whole life, and that life is the outer
edge: the stop distance, the size of a position, the trades in a day and the shape of the ramp all
sit inside it, and none of them has an opinion about the next one. But an evaluation is bought
rather than granted, and it can end in a breach. What you hold is a run of attempts funded out of
one pocket, and the account in front of you is the current one.

Widening the frame that far settles what no earlier chapter could reach: how many of these accounts
you are prepared to buy, and how you draw money out of one that works. It also brings the fee, the
target and the attempts you have left within reach of a number none of them may touch, which is the
size of the next trade. This chapter owns those decisions and the guard that keeps them off the
size.

Section 12.3 sets a figure this manual computed beside the industry's own base rate, finds the two
agreeing, and then tests the agreement against the manual's own control.

Section 12.1 begins with the stages themselves and what ends each.

---

## 12.1 The three stages, and what ends each

| stage | what you are doing | what ends it |
|---|---|---|
| **evaluation** | reaching a profit target, once or twice depending on the plan | a breach, or you stop paying |
| **funded** | trading the firm's capital | a breach |
| **paid** | withdrawing profit | nothing ends it, but a rule can delay it |

These are not three difficulties of the same game. Chapter 11 (The risk ramp) showed that banked
profit buys room rather than size, so a funded account that has run for a while is a structurally
safer account than a fresh evaluation. The hardest part of the path is the beginning.

Some firms end an account with no loss at all, through a rule about how long you may go without
trading or about which strategies are permitted. Those rules are firm constants and they live in Part
B. **Read your firm's chapter before your first trade**, because a rule of that kind cannot be
survived by good risk management. It can only be known about.

---

## 12.2 The honest base rates

These come from a single secondary source with no published method, reporting on firms that have an
interest in the figures. **Read them as an order of magnitude and nothing more.**

| | reported |
|---|---|
| of traders who buy an evaluation, complete it | about **one in six** |
| of funded traders, receive a payout | about **one in three** |
| so of traders who buy an evaluation, receive a payout | about **one in eighteen** |

One buyer in eighteen ever gets paid. That's the number the industry rests on, and it's the
number your own plan should start from.

Don't adjust these for yourself. Everyone who reads them adjusts them for themselves, which is
precisely why they stay where they are.

---

## 12.3 Why chapter 6 says nine in ten and this chapter says one in six

Chapter 6 (The size of one position) prints a pass probability above ninety percent in its middle
columns. This chapter prints about seventeen percent, which is section 12.2's evaluation row and not
its payout row: chapter 6's grid stops at the end of the evaluation, and being paid is a stage
further on. Both are in the same manual, both are correctly computed, and they are not in conflict.
The distance between them is the most useful thing in this chapter.

Start by finding the cell where they meet, because they do meet.

| chapter 6's grid, at a 40 percent win rate and a payoff of one and a half | the S&P index | gold | the Nasdaq index |
|---|---|---|---|
| chance of passing both phases | 16.5% | 17.0% | 18.4% |
| the industry base rate, for comparison | about 17% | about 17% | about 17% |

That cell is the no-edge cell, and it is worth checking why. At a 40 percent win rate and a payoff of
one and a half times the risk, an average trade returns exactly nothing before costs. The trader in
that column has no edge at all.

So chapter 6's model, granted no edge, lands on the industry base rate. Nobody fitted it to do that.
The simulation was built from the account terms and the measured draws, and the base rate came from a
third party counting traders.

Now resist the obvious conclusion, because the manual's own control refutes it. The tempting reading
is that the base rate measures a population with no edge. Run the same cell with the adaptive part of
the sizing rule deleted and the model says otherwise.

Here is what the control keeps and what it removes. It keeps the three-trade day and a fixed position
of two fifths of the daily limit on every trade. It removes both of the parts that respond to your
situation: the decay that shrinks each later trade within a day, and the ramp that shrinks everything
as you approach the floor. So the control is a trader with a constant size and no adaptation, not a
trader with no discipline at all.

| at the no-edge cell | the S&P index | gold | the Nasdaq index |
|---|---|---|---|
| passes both phases, with the rule | 16.5% | 17.0% | 18.4% |
| passes both phases, **with a fixed size** | 6.6% | 6.5% | 6.8% |
| breaches, with the rule | 13.1% | 10.9% | 6.5% |
| breaches, **with a fixed size** | 74.4% | 74.6% | 74.0% |

The population behind the base rate does not mostly have a risk rule at all. If it had no edge and
only a fixed size, the model puts it near seven percent rather than near seventeen, and a population
with less discipline than that would be lower still. So seven percent is the generous reading of the
base-rate population and it is not seventeen. The agreement in the first table is between two things
that are not the same population, and it cannot be read as the model confirming the base rate or the
base rate confirming the model.

Read the breach rows before you move on. A fixed size at this cell breaches about three quarters of
the time. That's the clearest single statement in this manual of what the adaptive clauses are
for, and it is the same measurement chapter 11 section 11.6 makes across the whole grid.

Take the agreement as a coincidence worth printing and not as evidence. The manual prints it because
leaving it out would look like hiding it, and because the two numbers will be compared by any reader
who has both.

Now read the rest of chapter 6's grid correctly. The high cells are what happens if you have an edge,
and four differences separate them from reality. Three run in the model's favour and one runs the
other way, which is the part this chapter's first draft got wrong.

One, and it favours the model. The model grants an edge and the base rate does not. Every column
above 40 percent hands the trader a positive expectancy for free. No measurement in either manual
shows that anybody has one.

Two, and it favours the model. The model assumes perfect adherence. Every path takes at most
three trades a day at exactly the computed size and never widens a stop. Chapters 13 and 15 exist
because traders don't do that.

Three, and it favours the model. The model is gross. No costs, and it treats trades as
independent when chapter 10 (Losing runs and what is normal) says they cluster.

Four, and it runs the other way. The model grants a perfect and adaptive risk rule, and the
base-rate population does not have one. The table above prices the adaptive part at about ten
points at this very cell. So the simplifications do not all push the same way, and no honest
arithmetic exists that nets them against each other.

**So the pass table is not your chance of passing.** It is the score of one sizing rule against
another, holding everything else equal. That comparison is what a simulation can do, and chapters 6
and 11 use it for exactly that.

What you may take from the comparison is less than you want. You're reading a risk manual, so on the
question of having a rule you are not in the middle of the base-rate population. That's a reason to
expect the rule to do what section 11.6 measures it doing. It is not a measured statement about your
own chance of passing, and section 0.4's ratchet rule is why this chapter will not turn it into one.
The question of whether you have an edge stays open, and chapter 10 explains why you won't settle it
in time.

---

## 12.4 Budget the campaign, not the attempt

The fee buys one attempt. Plan for more than one, because the base rate above says you should.

Two rules, and neither of them is about size.

**Decide how many attempts you will fund before you buy the first one.** Write the number down. A
campaign budget decided in advance is a decision. A campaign budget decided after a failure is a
reaction, and it will be larger.

**The fee never enters a trading decision.** Once paid it is the same amount whatever you do next, so
it cannot change what you should do next. **The wish to size up and make the fee back is the single
most expensive thought available to you**, because it converts a fixed and survivable loss into an
open-ended one.

Read that second rule as an instance of a wider one. Nothing behind you belongs in the size of the
trade in front of you. Chapter 13 (Emotional risk) applies the same reasoning to the losses of the
morning.

---

## 12.5 What changes when you get funded

Three things change and two of them make the account safer.

The target disappears. There is nothing left to reach, so the pressure that pushes size upward
goes with it. This is the largest improvement on the whole path, and it is psychological rather
than arithmetic.

Profit becomes permanent room. Chapter 11 owns this. A total loss line that stands still turns
every unit of kept profit into distance you never have to earn again, and distance is the coordinate
the whole rule runs on.

A payout cycle appears, and the next section is about it.

One thing does not change, and it is the size. The same three clauses, computed the same way, for the
same reasons. **Funding does not improve your edge.** The account got safer and you didn't get better,
and only one of those two is an argument about size.

---

## 12.6 The payout question chapter 6 left open

Chapter 6 section 6.8 found that three winning trades at the target payoff bank more than a whole
phase target, so a phase can end in a single day. It then noted the cost and deferred the decision
here.

The cost is a payout rule rather than an account rule. Many firms cap how much of your total profit
may come from your best single day, and a phase passed in one day has a best-day share of everything.

Get the consequence right before you worry about it. A cap of that kind usually delays a payout. It
does not close an account, and the threshold on the plan this manual is built around is scoped to
the way you take money out rather than to whether a phase counts. So the exposure is to your money
and not to your account, and that is why the manual can leave the rest of it open without leaving you
exposed. Chapter B3 prints the published figure, says what about it is still unsettled, and tells you
where the deciding fact sits on your own dashboard.

Now the decision, which is yours. You can pass a phase in a day, or you can spread the same profit
across several days. The first is faster. The second is the one that satisfies a cap.

**The manual's position is that spreading is permitted and concentrating is not recommended**, and
the reasoning is the manual's own machinery rather than a preference. Section 6.7 rules that a figure
resting on an assumed payoff may argue you into a smaller size and never into a larger one. The
one-day phase is exactly such a figure. So it may not be used as a reason to press, and choosing to
take less on a running day is an argument in the permitted direction.

How to spread, in one sentence. Take fewer trades on a day that's already winning, rather than
smaller ones, because the count is the thing chapter 7 (The size of one day) made you responsible for
and the size is the thing the rule computes for you.

And a limit on all of the above. No measurement anywhere in this manual says that a spread profit
distribution is worth what it costs in time. This is a judgement about a rule you have not yet read
in your own contract, so treat section 12.6 as a question to answer rather than an answer to apply.

---

## 12.7 What no stage changes

Read this section as the chapter's own guard against itself.

**Not the size.** The size comes from the account terms, which chapter 0 section 0.4 made the
standing rule of the manual. Neither the stage you're in, nor the fee you paid, nor the number of
attempts you have left is an input to it.

**Not the three-trade count.** A funded account and a first-day evaluation get the same ceiling.

**Not the floor clause.** The ramp measures the distance to a line, and the line does not know which
stage you're in.

**The one thing the campaign view is allowed to change is how many attempts you fund and when you
take your profit.** Both of those are decisions you make with no position open, which is the test
chapter 13 sets for every decision worth trusting.

---

## What is established and what is not

*Not measured here, and taken from a single outside source:* every figure in section 12.2. One
secondary source, no published method, and publishers with an interest in the result. The manual
prints them because a reader planning a campaign needs an order of magnitude, and it prints the
provenance in the same breath.

*Simulated:* the pass figures quoted in section 12.3 and both control rows in its second table,
with all of chapter 6's limits attached, including the two inputs nobody measured.

*Reasoned, carrying no numbers:* the campaign rules in section 12.4 and the guard in section 12.7.

*One agreement that turned out to be worth nothing.* The no-edge cell of the simulation and the
industry base rate land within about a point of each other. An earlier draft of this chapter read
that as the base rate measuring a population with no edge. The manual's own control refutes it. A
population with no edge and a merely fixed position size passes at about seven percent in the same
model, so the two numbers describe different populations and neither confirms the other. The
coincidence is printed in section 12.3 with the control beside it, and it establishes nothing.

*A correction this chapter carries in the open.* The list of simplifications in section 12.3 was
written as though all of them favoured the model. One does not. The model grants a perfect and
adaptive risk rule that the base-rate population lacks, and section 11.6 prices the ramp alone at
about twenty points across the grid. The direction of the combined error is therefore unknown,
where the earlier draft claimed to know it.

*Not measured, and it matters:* whether the advantage this manual is written around produces an
edge. It rests on experience, and the register carries it as an asserted claim so you can weigh it
knowing what it rests on. It carries no number. **A reader three losing days into an evaluation
would use a number there as permission to size up**, which is why it does not get one.

*Not measured, and it also matters:* whether spreading profit across days costs anything. Section
12.6 recommends a direction and prices nothing.

*What this chapter deliberately leaves out.* Every money amount, every lot size and every firm
constant. The inactivity rule, the consistency thresholds, the prohibited strategies and the
dashboard check are all firm-specific, and they live in Part B with the firm they belong to.
