# Chapter 7. The size of one day

> *Never cross a river if it is, on average, four feet deep.*
>
> Nassim Nicholas Taleb, *The Black Swan* (2007)

Chapter 6 (The size of one position) sized one trade. That leaves a question it could not answer,
and the question matters more than it sounds: a rule that is safe on every trade taken one at a
time can still be unsafe over the day those trades fall on. Nothing in a per-position rule knows
how many positions there are going to be.

A day is worth treating as a unit for one reason, and the reason is not discipline. The firm resets
its most dangerous line once every twenty-four hours, and nothing else in your account works on
that clock. So what you are protecting is bounded in four places, and the four are not equally
visible:

1. A trade is bounded by its stop, which chapter 4 (The stop is a measurement) treats as a
   measurement rather than a preference.
2. A day is bounded by the daily loss limit. The firm sets it, and it comes back in the morning.
3. The account is bounded by the floor. The firm sets that one too, and it never comes back.
4. Below all three sits a boundary no rule sets: the platform will not accept a position smaller
   than some minimum. Chapter 3 (One unit, every vehicle) introduced it as a unit of trading.

The first three are the ones a trader thinks about. The fourth is the one that ends the account
under this rule, and working that out is most of what this chapter is for.

Sections 7.2 and 7.3 price a bad day and then a run of them, and each arrives at a sentence that
sounds like a guarantee. Section 7.3 takes its own guarantee apart in the same breath, and section
7.4 says what ends the account instead. If you read one section, read that one.

---

## 7.1 The day is a unit because the firm made it one

Your daily loss limit is measured from where your equity stood when the trading day began, and it's
released the moment the next one begins. Chapter 2 (The two barriers) has both barriers and the
clock each of them runs on.

**So the day isn't a habit or a discipline. It's a container with a wall.** Everything chapter 6
does inside a day is spending against that wall, and the wall moves every twenty-four hours.

Two things follow immediately.

Take a loss before the reset, then take an identical one after it. Those two aren't the same loss.
They cost the same money and they spend different budgets, because the second one is drawn on a
fresh limit.

The floor doesn't reset and the daily limit does. That single difference is the whole reason chapter
6 has a third clause. Two of the three forget everything every morning; one of them remembers.

---

## 7.2 What a full bad day costs

Three trades, all losing, all closing at their stop. That's the day to price first, because it's the
one the rule in chapter 6 is built to survive.

Chapter 6 counts where you stand as your **distance to the floor, in daily limits**, and this chapter
uses the same scale. A doubling plan puts a fresh account at a distance of two, and the **handover**
sits at two and a half, where the floor clause stops deciding your second trade.

| | at a distance of two | past the handover |
|---|---|---|
| share of the daily limit spent | 0.916 | 0.946 |
| what remains of the limit | about one twelfth | about one nineteenth |

**Below a distance of two the day is smaller than either column**, because the floor clause then
caps the opener as well. It spends about 0.732 of the limit at a distance of 1.5 and about 0.244 at
a distance of half, and the limit itself shrinks with your balance. Section 6.4 is the table to use
if you're in drawdown, and the figures in this chapter aren't.

Neither version reaches the wall, and that's construction rather than luck. Each position takes a
fixed share of what's left, and a fixed share of a shrinking number never reaches zero. **A day of
three stopped-out losses cannot breach your daily limit under this rule.**

**Read the proviso as carefully as the claim.** That sentence is true only if every position closes
at its stop. Chapter 5 (What the account actually watches) measured how often price goes further
than that, and chapter 6 attached that measurement to each of the three trades. The last trade of a
bad day is the thinnest, and about one loser in eleven to one in eighteen travels far enough to
spend the rest of the day on its own.

So the day has two endings and only one of them is arithmetic. The arithmetic ending is 0.916 of the
limit and you go home. The other ending is a position that overran and took the day with it. The
rule controls the first. Chapter 9 (Getting out before the stop) is the only part of this manual
that touches the second.

---

## 7.3 Bad days in a row, and why the arithmetic is not a protection

Now run that day again tomorrow. Then the day after. Keep running it, and watch what the rule does
with a streak that doesn't stop.

**A maximally bad day is the worst day this rule's arithmetic produces: three losses, each closing
at its stop.** A position that overran its stop makes a worse day than that, which section 7.2 has
just said. And it isn't a day that loses your whole daily limit, because the rule can't spend the
whole limit in three trades. Chapter 2 (The two barriers) counts days of the second kind and finds
that three of them end an account. Count days of the first kind and three of them do not. **Both are
right, and the gap between them widens with every day**, because the floor clause shrinks each day's
spending against a distance that is itself shrinking.

Each maximally bad day takes a little under half of whatever distance to the floor you had at the
start of it. The first one takes about forty-six percent of it. Every one after that takes about
forty-nine percent, because from the second day onward the floor clause decides all three trades.

So the distance to the floor halves, roughly, once per bad day. It never reaches zero.

**That is a real property of the rule, and it is not a safety feature.** Here's the honest version.

| after this many maximally bad days | distance to the floor still unspent |
|---|---|
| one | about half |
| two | about a quarter |
| three | about a seventh |
| fourteen | about one part in eleven thousand |

The first row assumes the run starts at a distance of two. Start it further up and the first day
costs proportionally less, because the day spends a share of a daily limit against a distance that
is wider. From the second day onward every row is the same wherever the run began, since the floor
clause is deciding by then.

One part in eleven thousand is at the floor in every sense except the arithmetic one. On any account
size you're likely to trade, that's a number of cents. A rule that guarantees you'll never quite
touch the line, while leaving you cents away from it, has guaranteed you nothing you can use.

Set it against the rule this one replaced. That one sized every trade at a small fixed fraction, and
after the same fourteen days it left about a quarter of the distance to the floor intact. That was a
margin. **This one is not.** The headline sentence is identical for both rules and the thing it
protects has shrunk by a factor of thousands.

The three days that matter are the first three. Fourteen consecutive maximally bad days is a limit
calculation, not a scenario, and nobody trades through it. **After three you have spent about six
sevenths of everything you had**, and chapter 10 (Losing runs and what is normal) tells you how often
a run of three should be expected.

---

## 7.4 What actually stops you, and it is not the floor

Since losing can't quite reach the floor, something else has to end the account. Something does.

Every instrument has a smallest size the platform will accept. Chapter 3 (One unit, every vehicle)
introduced it, and chapter 4 (The stop is a measurement) gave you the division: your size is the
money at risk divided by the stop distance. Drive the money at risk down far enough and the
arithmetic asks for a position smaller than the smallest one that exists. Then there's no trade, and
an account that can't open a trade is finished whatever its balance says.

**That wall is the real end of the account, and this rule moved it closer to the floor.**

| | where the smallest-size wall arrives |
|---|---|
| the earlier fixed-fraction rule | with about a fifth of the distance to the floor still unspent |
| **this rule** | **with about one thirtieth of it still unspent** |

Here's the part that surprised me: that comparison runs the wrong way round from how it sounds. Under
the old rule the platform stopped you a long way above the floor, which was ugly but survivable.
Under this one it stops you close enough to the floor that the difference has no practical meaning.
The reason is direct. Near the floor this rule risks a fifth of the distance to it, which is many
times what the old rule risked, so it can keep producing tradeable sizes much further down.

And the wall moves with the market. Chapter 4 measured gold's noise floor moving by a factor of
about two and a half across five months. A wider noise floor means a wider stop, a wider stop means
a smaller position for the same money, and a smaller position hits the wall sooner. On the widest
month in that series the wall arrives with about one twelfth of the distance unspent instead of one
thirtieth. **The month you're trading changes where your account ends.**

Read the fraction as one instrument, one broker and one account size. The smallest tradeable size is
a fixed amount of the instrument, so the balance at which your arithmetic falls below it is a fixed
amount of money rather than a share of anything. On an account four times the size the same wall
arrives with about one part in a hundred and twenty of the distance unspent instead of one
thirtieth, and on a smaller account it arrives sooner. **The direction is the finding here. The
fraction is not portable, and you should recompute it for your own instrument and your own
balance.**

---

## 7.5 Three trades is a count, not a loss budget

The rule caps you at **three trades a day, taken and not lost**. Chapter 6 stated it. Here's why the
count is the right thing to cap.

A loss budget invites you to spend it. Tell a trader he may lose three times and he'll find three
trades. Tell him he may take three trades and you've put a limit on activity rather than a target
for losses, and activity is the thing he actually controls.

The count also closes a hole the loss budget leaves open. Two wins and a scratch, and under a loss
budget the day has cost nothing, so it's still open and the fourth trade is legitimate. Under
the count it isn't. **The day ends the same way whether it went well or badly**, and a winning day
that keeps going is how a good week becomes a bad one.

One difference from the rule this one replaced is worth seeing. The old rule closed the day
arithmetically after the second loss, because the third position it allowed was too small to be
worth taking. Under this rule the third trade is real. At a distance of two it's about half the size
of the opener, and it carries about 1.43 stops of absorption. **So you now have a third trade that
you previously did not, and it's the thinnest position of your day.** That's a change in what the
rule permits, not merely in what it computes.

---

## 7.6 The day at the account level

Two numbers put the day in proportion, and they're wildly out of proportion with each other. **A
maximally bad day costs a little under half of a phase target. A maximally good day, at the target
payoff, banks about one and three quarters of one.** So a good day is worth about four bad days.

That asymmetry isn't a discovery about markets. It's the direct consequence of the rule shrinking
after a loss and growing after a win, which chapter 6 sets out in full.

Now the reason it isn't an argument for the size. The good day assumes a payoff nobody has measured
on this system, and three wins from three trades. The bad day assumes nothing at all. One of those
two numbers is arithmetic and the other one is arithmetic resting on an assumption. Section 6.7
extends the ratchet rule to cover exactly this case: a figure resting on an assumed payoff may argue
you into a smaller size and never into a larger one. **So the most flattering number in this chapter
is barred from being used the way you'll want to use it.**

---

## 7.7 The day in five lines

These are steps rather than argument, so they're written as steps.

1. **Write down your daily limit before the first trade.** It moves with your balance.
2. **Size the opener at two fifths of it.** Check the floor clause and take the smaller answer.
3. **Size every later position at 70 percent of what's left.** Check the floor clause again.
4. **Count your trades, not your losses.** Stop at three.
5. **Close the day when the count is reached, whatever the result.**

---

## What is established and what is not

**A ruling:** the three-trade count, and capping activity rather than losses. Both are decisions,
made deliberately. No measurement produced either.

**Arithmetic:** every figure in sections 7.2, 7.3 and 7.6. The share of the daily limit a bad day
spends, the near-halving of the distance to the floor, the fourteen-day limit, and the comparison
between a good day and a bad one. Each follows from the rule and the account terms with nothing
added. **The good-day figure carries one assumed input**, which is the payoff, and it is the only
number in this chapter that does.

**Arithmetic, over a measured input:** the smallest-size wall in section 7.4. The arithmetic is
plain and it is computed over a measured noise floor, so the wall inherits the noise floor's band of
about plus or minus fifteen percent and its month-by-month movement.

**Measured:** the overrun figures quoted in section 7.2, which come from chapter 5. About 215 losing
trades on the S&P index, 751 on gold and 219 on the Nasdaq index.

**Not measured, and it matters:** how often a maximally bad day actually happens. Everything in
section 7.3 is a limit calculation. It tells you the shape of a losing run and says nothing about
its frequency, and the frequency is what you want. Chapter 10 (Losing runs and what is normal) takes
the question and does not fully answer it either.

**Where the money lives.** Not here. This chapter deliberately leaves out every money amount and
every firm constant. The figures here are shares of a daily limit, shares of a distance and shares
of a phase target, and chapter B3 turns them into money for one plan.
