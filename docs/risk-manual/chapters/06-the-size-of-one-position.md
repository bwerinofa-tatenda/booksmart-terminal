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

**The first position of the day risks two fifths of the daily loss limit.** Divide one by two fifths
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

**Why not larger.** Push the opener to half the limit and absorption falls to 2.00 stops, which is
still thin in the data but leaves nothing for a second trade under the clause that follows. Push it
to two thirds and you have a one-trade day.

**Why not smaller.** A smaller opener buys absorption you were already unlikely to need and gives up
the size that makes the account move. Chapter 0 (How to read this manual) sets a rule about which
direction evidence may push you, and section 6.7 applies it to this exact choice.

---

## 6.3 What follows, and why it decays

**Every position after the first risks 70 percent of the headroom left today.** Not 70 percent of
the daily limit. Seventy percent of what remains of it.

**So the rule spends a fixed share of a shrinking number**, and that is the whole design. Each loss
makes the next position smaller, automatically, with no decision from you on the worst day of your
month. A trader who has just lost twice is the worst possible judge of how big his third trade
should be, so the rule takes the judgement away from him.

**Every position sized this way carries about 1.43 stops of absorption**, because one divided by
seven tenths is about 1.43. That is a much thinner position than the opener and the measurement says
so plainly.

| absorption | the S&P index | gold | the Nasdaq index |
|---|---|---|---|
| 2.50 stops, the opener | 0.00% | 0.40% | 0.00% |
| 1.43 stops, a 70 percent position | **9.30%** | **7.06%** | **5.48%** |

Read those as the share of losing trades that travelled far enough to end the day. **About one
losing trade in eleven on the S&P index, one in fourteen on gold and one in eighteen on the Nasdaq
index.** Chapter 5 explained why a forty percent change in the divisor produces a change of this
size: you have moved out of the empty tail and into the body of the distribution.

**The decay is worth more than any other single choice in this rule.** The same opening size with no
decay, taken flat three times a day, scores about fifteen points lower on passing an evaluation and
breaches between three and seven times as often. **The rule does not make any one position safer. It
makes the sequence fit inside the barrier.**

**Seventy percent was chosen over one half, and the manual prints the price.** Halving instead would
have cost nothing in the pass table and bought back three to four points of it, along with most of
the breach rate. The operator chose 70 percent because the larger later positions are what let a bad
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
clause does not behave the same way throughout the life of an account. **It binds hard when you are
new or behind, and it stops binding once you are ahead.**

| the second trade of a losing day | at or below the handover balance | above it |
|---|---|---|
| which clause decides | the floor clause | the 70 percent clause |
| size, as a share of the daily limit | 0.320 | 0.420 |
| compared with the opener at 0.400 | **smaller** | **larger** |
| stops of absorption | 1.88 | 1.43 |
| losing trades that exceed it, S&P index | 2.79% | 9.30% |
| losing trades that exceed it, gold | 1.07% | 7.06% |
| losing trades that exceed it, Nasdaq index | 0.00% | 5.48% |

**The handover sits a little over one and a half percent above your starting balance.** It is
arithmetic, not a measurement, and it comes from setting the two clauses equal to each other. As the
account grows, the distance to the floor grows with it while the daily limit stays a share of a
number that is no longer moving as fast. Eventually a fifth of that distance is more than the 70
percent clause allows, and the floor clause goes quiet.

**Read the honest consequence.** One and a half percent is a small part of what a phase asks you to
make, so you will cross the handover early and spend most of the account's life above it. **The rule
is at its most careful when you are new or behind. It is looser than that most of the time.** That
is the right direction for a rule to lean, and it is not the same claim as being careful throughout.

**Below the handover the second trade of a losing day is smaller than the first. Above it, it is
larger.** Both of those are the rule working correctly. An earlier version of this manual stated one
of them as if it were the whole story.

---

## 6.5 What a full day of losses costs

Three trades, all of them losing, all of them closing at exactly their stop, starting from a fresh
account.

| trade | share of the daily limit | which clause decided it | stops of absorption |
|---|---|---|---|
| first | 0.400 | the opener | 2.50 |
| second | 0.320 | the floor clause | 1.88 |
| third | 0.196 | the 70 percent clause | 1.43 |
| **the day** | **0.916** | | |

**A different clause binds on each of the three trades.** That is not a coincidence and it is worth
seeing once, because it shows the three clauses working as one rule rather than as three competing
ones.

**Above the handover balance the same day looks like this**: 0.400, then 0.420, then 0.126, for a
total of 0.946 of the daily limit. The floor clause never speaks. The second trade is the largest of
the three and the third is much the smallest.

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
fraction of a fraction. On a tight daily limit that lands near one percent of the balance. On a loose
one it lands nearer two. **Chapter B3 (FundingPips 2-Step Pro) does this arithmetic in real money for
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
of his account into one trade has misread the rule by a factor of about thirty. That sounds like an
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

At a payoff of twice the risk, passing both phases:

| win rate | the S&P index | gold | the Nasdaq index |
|---|---|---|---|
| 40 percent | 63.7 | 67.3 | 75.5 |
| 50 percent | 85.4 | 87.3 | 92.7 |
| **60 percent** | **93.0** | **93.9** | **96.9** |
| 70 percent | 97.1 | 97.1 | 98.7 |

**The honest floor of the whole grid sits outside this table.** At a payoff of one and a half times
the risk, a 40 percent win rate earns nothing per trade before costs. That combination scores between
16 and 18 percent. **So a rule with no edge at all passes about one evaluation in six against these
barriers.** Every other cell assumes some edge, and this manual has never measured the edge.

**Read the cost line and do not let any chapter soften it.** At the operator's assumed skill on gold,
about one evaluation in sixteen ends on a breach rather than on a failure to reach the target. That
is not a trading loss. **It is the account closing.**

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

---

## 6.8 A winning day is not the mirror of a losing one

The rule shrinks after a loss. **It grows after a win, and it grows faster than most readers expect.**

A win does not spend headroom. It adds to the distance between your equity and both barriers, so the
next position sized against that distance is larger. On a winning day the floor clause is the one
that decides every trade, and each success widens the distance it measures.

**Three winning trades at the target payoff, from a fresh account, bank more than a whole phase
target.** Not most of it. More than all of it, by about three quarters again.

**One winning opener alone banks about two fifths of a phase target.**

**Read that twice, because it changes what an evaluation is.** You are not grinding towards a target
across dozens of trades. Under this rule a single good day can end a phase. That is what the size is
for and it is the reason the operator chose it.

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

**Why a ceiling at all.** The fourth trade of a day is not sized by anything. Below the handover
balance the third trade already uses more than nine tenths of the daily limit, so a fourth position
has almost no room to be sized against and the arithmetic produces something too small to be worth
taking. Above the handover it produces something small for a different reason. **In both cases the
rule has finished talking and what remains is you wanting another trade.**

**The one thing this section cannot enforce.** Nothing in the arithmetic stops you opening a fourth
position. Chapter 13 (Emotional risk) and chapter 15 (The desk protocol) are where the ceiling stops
being a number and becomes a routine.

---

## What is established and what is not

**A ruling:** the rule itself. All three clauses, the 70 percent fraction, the two fifths opener, the
one fifth floor term, the reserve at the stop rather than at the trough, and the three-trade ceiling.
**The operator set every one of those.** No measurement produced them and none of them is presented
here as a finding. What the research did was price them.

**Arithmetic:** the stops of absorption in sections 6.2 to 6.5, the day traces, the handover balance
a little over one and a half percent above the starting balance, and the winning-day figures in
section 6.8. Each follows from the rule and the account terms with no assumption added.

**Measured, on this manual's own data:** every exceedance percentage in this chapter. About 215
losing trades on the S&P index, 751 on gold and 219 on the Nasdaq index, in regular trading hours on
front-month data. **Those trades had their stops at the measured 30-minute noise floor**, and chapter
5 explains why that matters for a reader who trades a wider one.

**Simulated:** the pass table in section 6.7 and the fifteen-point value of the decay in section 6.3.
Two assumed inputs, neither measured on this system: the win rate and the payoff. **This is the
weakest evidence in the manual and it is the most quotable, which is why the ratchet rule exists.**

**Not measured, and it matters:** the win rate and the payoff. Everything in section 6.7 is
conditional on them. This is the largest declared gap in either manual and no chapter closes it.

**Not measured, and it also matters:** what level of absorption is enough. Chapter 5 declined to set
a threshold and this chapter does not set one either. What it does instead is show you what each
level of absorption costs against a measured distribution, and let the choice stay visible.

**What this chapter deliberately leaves out.** Every money amount, every lot size and every firm
constant. Section 6.6 explains the three conversions and names the chapter that performs each one.
