# BookSmart Risk Manual

Version 4, 2026-08-10. Nineteen chapters in two parts, plus a reference section.

How to stay in the market long enough to find out whether you can win in it.

---

## What this manual is for, and who it is for

The trader manual tells you what the market does. This one tells you what your account does.

They are different subjects and they fail in different ways. You can read the market well and still
lose the account, because the account has rules of its own that have nothing to do with whether a
trade was a good idea.

It is written for a trader rather than for a developer. Nothing in it asks you to look at code, and
nothing in it refers to any. It assumes you've traded before and that a prop account is the new part.

A prop account changes the question, and here is how. The trader manual refuses to tell you how much
to risk, and it says so twice. That refusal is correct: a trader with their own money has no barrier
except zero, and the thing that stops them is their own judgement, which nobody else can set for
them. A prop account replaces that judgement with arithmetic. It states how much you may lose in a
day, how much you may lose in total, what you must earn to pass, and exactly what ends the account.
Once those four things are written down, the fraction stops being a matter of taste.

### Your account has two barriers

One resets every day and one never moves. Cross either and there's no next trade, whatever your
analysis was worth. This manual is about the distance between you and those two lines.

It is also about one fact the firm doesn't advertise: **its own daily limit stops protecting you very
early.** Lose a little more than one full daily allowance in total, spread over as many days as you
like, and you arrive at the balance where a day in which you lose precisely what the firm permits
takes you to the floor. Chapter 2 (The two barriers) derives that point and calls it the crossover;
chapter B3 (Alpha Capital Pro 6%) does the arithmetic for one real plan and puts it at 3.09 percent
below the starting balance.

A limit you can obey exactly and still be closed by is not protecting you. So something other
than the firm's line has to govern your day, and chapter 6 (The size of one position) is what.

### What it exists to buy you

The system you are trading was built to give you an advantage. The claim is that the advantage is
real and that it comes from years of watching these markets rather than from any measurement behind
this manual. That is exactly why this manual is careful. An advantage nobody has measured is still an
advantage, but it isn't a number and it can't be used as one.

So the job, stated once. This manual exists to keep the account alive long enough for the
advantage to show itself. Applied to a method that loses money, risk management only makes it lose
money more slowly. Applied to one that wins, it is the difference between still being here when the
winning arrives and having been closed out three weeks before.

---

## How the manual is split, and why the split matters

The split earns its keep: a change in your circumstances touches one place instead of fifteen.

Part A is the method. Sixteen chapters, and not one number in them is a sum of money, a lot size,
or a rule from any particular firm. Everything is written in fractions, percentages and multiples.
Two fifths of the daily limit. Seventy percent of what is left. A fifth of the distance to the floor.

You will change your trading vehicle and you will change your firm, and Part A survives both only
because it never names either. A fraction of a limit is a fraction of a limit, whatever the limit
turns out to be. Market measurements do stay in Part A, because they describe the market rather
than the account: how far a trade travels in units of its own stop, noise floors as multiples, run
lengths as counts.

Part B is the vehicles and the firms, and every number lives there. One chapter tells you what
you're actually holding, whether that is a contract for difference on gold or a micro futures
contract. One chapter teaches you to read a new firm's rule sheet. Then one chapter per firm turns
Part A's fractions into real percentages, real dollars and real lot sizes. Part B is also the part
that changes most often, because firms change their terms and you'll add firms. When that happens,
Part A doesn't move.

Part C is reference. The glossary, the claims register, the findings, and a short page on the
epigraphs.

One warning here has already caught an experienced reader. Every fraction in Part A is a fraction of
a limit and **none of them is ever a position size**. Two fifths of the daily loss limit is a
quantity of money; it isn't two fifths of a lot and it isn't two fifths of your account. The rule
sets the money, the market sets the stop distance, and the position size is what falls out. Section
1.6a of chapter 1 (The words this manual uses) and section 6.6 of chapter 6 (The size of one
position) both spell the conversion out.

---

## The rule

Here is the sizing rule the manual ships. Chapter 6 (The size of one position) quotes it in section
6.1. The wording is a ruling rather than a finding; no measurement produced it.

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

The three clauses are not alternatives and you do not choose between them. Work out all three
before every position and **take the smallest answer.** That instruction is the rule.

Two words in the fourth sentence do the heavy lifting. *At its real size* means a closed loss counts
what it actually cost, not what you planned for it to cost. *At its stop* means an open position
reserves its full planned loss the moment you open it, even though it has not lost anything yet;
you are refusing to count room you have already promised to a live trade.

*Plus every closed win* has its own ruling behind it. A closed win does widen today's headroom,
because the firm reads the gap between your equity and today's line and a win widens that gap.

**The ruling has a condition under it that is still open.** It holds only if your daily limit is
measured from the balance the day opened on. The firm's own help centre fixes the daily limit to the
balance and equity at the start of the trading day, which is the reading the win term needs; the same
page also summarises that realised gains do not increase your capacity, which points the other way,
and nobody has watched a dashboard to see which sentence the platform enforces. Chapter 6 section 6.1
states the condition and chapter B3 section B3.8 lists the check that closes it.

A fourth clause was offered at the same time and refused: a cap holding every later trade to the size
of the first. The rule is three clauses and it stands exactly as written above, so the largest
position of a winning day is its third and not its first.

### What the rule produces

On a plan whose total loss limit is exactly twice its daily one, a fresh account stands at a
distance to the floor of two daily limits. Three losing trades that each close at their stop then
look like this, from section 6.5 of chapter 6:

| trade | share of the daily limit | which clause decided it | stops of absorption |
|---|---|---|---|
| first | 0.400 | the opener | 2.50 |
| second | 0.320 | the floor clause | 1.88 |
| third | 0.196 | the 70 percent clause | 1.43 |
| **the whole day** | **0.916** | | |

A different clause binds on each of the three trades, which is a coincidence of that one distance
rather than a design, and it is worth seeing once because it shows the three clauses working as one
rule.

Now the warning that goes with the table, and it is the most expensive mistake this front page could
cause. Those figures are for a distance of two. **In drawdown they're far too large for you.** Below
a distance of 1.84 the floor clause caps every trade of the day: your opener is your distance divided
by five and each position after it is four fifths of the one before. At a distance of half a daily
limit the rule permits 0.100, then 0.080, then 0.064. **Take 0.320 for your second trade while you
are in drawdown and you are oversized**, four times over at that distance. Section 6.4 of chapter 6
has the full table on the distance scale, and it's the one to read if you're behind.

Above a distance of two and a half the floor clause goes quiet, the second trade of a losing day
becomes slightly larger than the first, and the day runs 0.400, 0.420, 0.126. Chapter 6 prints all
three regimes.

---

## The chapters

### Part A. The method

No money, no lot sizes, no firm constants.

*Section 1. What you are up against.*

| chapter | read this when |
|---|---|
| **0. How to read this manual** | First, and again whenever you want to know how much weight a sentence here is entitled to. It defines the evidence labels |
| **1. The words this manual uses** | A sentence in a later chapter stops making sense. The cause is usually one of a dozen words rather than the argument around it |
| **2. The two barriers** | Before you buy anything. It tells you what actually ends an account, and why the daily limit is the less important of the two lines |
| **3. One unit, every vehicle** | You want to know why a measurement taken on futures is allowed to say anything about the gold contract for difference you will actually trade |
| **4. The stop is a measurement** | Before you decide where a stop goes, and once a month after that, because the distance moves |
| **5. What the account actually watches** | You are tempted to size against your closed losses. The firm reads equity, on touch, at any instant |

*Section 2. The rule.*

| chapter | read this when |
|---|---|
| **6. The size of one position** | Before every trade, until the three clauses are automatic. It's the chapter the rest of the manual exists to support |
| **7. The size of one day** | You want to know what a whole bad day costs, and what actually ends the account, which is not the floor |
| **8. Two positions at once** | Before you open a second position while the first is still live. It prices the most expensive single decision in the manual |
| **9. Getting out before the stop** | A position has gone against you and you are deciding whether to cut it before the stop is hit |

*Section 3. Living with it.*

| chapter | read this when |
|---|---|
| **10. Losing runs and what is normal** | Before you start, not during the run. The moment you need it is the moment you won't believe it |
| **11. The risk ramp** | You want to see what the rule does across the whole life of an account, and what banked profit actually buys you |
| **12. The three stages of an account** | Before you buy an evaluation, and again on the day you pass one |
| **13. Emotional risk** | You have just lost twice and you want the third trade to be bigger |
| **14. Operational risk** | A position might still be open at the reset, overnight, over a weekend, or into a futures changeover |
| **15. The desk protocol** | Every day. It's the only part of this manual you should have open while a position is live |

### Part B. The vehicles and the firms

Every number lives here.

| chapter | read this when |
|---|---|
| **B1. The vehicles you trade** | You need to turn a money amount into a number of lots or contracts, or to find out which instruments your account is still too small for |
| **B2. How to read a firm's rule sheet** | Before you buy an account from any firm, including one you already trust. Nine questions, and the marketing page answers two |
| **B3. Alpha Capital Pro 6%** | You trade the plan this manual is built around. Read section B3.8 before you read the dollars |

### If you read nothing else

Chapter 0 (How to read this manual) names three. This page adds a fourth, because it is the chapter
the rule itself lives in.

Chapter 2 (The two barriers) tells you what actually ends the account. Almost every mistake in
this subject comes from a trader who was watching the wrong one of the two.

Chapter 5 (What the account actually watches) tells you that the firm does not look at your closed
trades. It looks at the deepest point your equity ever touched, at any instant, including while a
position is still open. Everything after it is built on that one fact, and a trader who has not
understood it will size wrongly in a way that no profit and loss statement will ever show them.

Chapter 6 (The size of one position) carries the rule and prices every clause of it.

Chapter 7 (The size of one day) is the container the trades sit in, and it says what actually
ends the account, which turns out not to be the floor.

---

## What this manual establishes

*Measured on this manual's own data*, in regular trading hours on front-month futures data, on
about 215 losing trades on the S&P index, 751 on gold and 219 on the Nasdaq index:

- A losing trade costs more than one stop. Price traded past the stop by a median of 1.065, 1.086
  and 1.077 stop distances on the S&P index, gold and the Nasdaq index. The p95 runs 1.697, 1.487 and
  1.447, and gold's worst observed trade reached 4.052. The S&P index owns the body of the
  distribution and gold owns the tail, which are two different dangers. Chapter 5.
- A winning trade barely touches its stop, until it does. Median adverse excursion about a
  quarter to 0.28 of the stop, p90 between 0.718 and 0.742, p95 between 0.852 and 0.874. Gold's worst
  winner reached 0.991. **So the account can close on a trade you won**, and your statement will show
  the win. Chapters 4 and 5.
- Cutting a trade early is wrong, and gold carries the finding. At a quarter of the stop, cutting
  costs between nearly twice and about six times what holding costs, at about five standard errors on
  gold's 1,379 trades. Past halfway the two choices measure as equal, and the manual declines to
  invent a tiebreak. Chapter 9.
- A fixed stop distance is a floating risk decision. Gold's median 30-minute range moved by a
  factor of about two and a half across five consecutive months, so the same fixed stop was a
  different trade every month. Chapter 4.

*Arithmetic, so you can check it with a calculator:*

- The crossover is the balance at which your distance to the floor equals exactly one daily
  limit, and on a plan whose total limit is twice its daily one it arrives after just over one
  daily limit of total drawdown. Chapters 2 and 11.
- That is also the balance at which the rule has already halved your size, on any plan that
  started at or above the corner. Nobody arranged that; it falls out of the same two barriers read
  two ways. Chapter 11 section 11.4 states the one plan shape where it fails.
- Three losses that each close at their stop cannot breach your daily limit. At a distance of two
  they spend 0.916 of it. **The proviso is carrying real weight**, because chapter 5 measured how
  often price goes further than the stop. Chapter 7.
- The account cannot reach the floor by losing, and that isn't a safety feature. Each maximally
  bad day takes a little under half of your remaining distance, so the distance halves and never
  arrives. What stops you instead is the smallest size your platform will accept, and under this rule
  that wall arrives with only about one thirtieth of the distance still unspent. Chapter 7 section
  7.4.

*Simulated, which is a stop sign and not support:*

- The ramp is worth 21.5, 20.8 and 20.9 points of pass probability on the S&P index, gold and the
  Nasdaq index, and the within-day decay is worth 14.7, 16.4 and 17.9. Both are measured by deleting
  one clause and running the model again with every other input held fixed, which is the one
  comparison a simulation is genuinely good at. Chapters 6 and 11.
- Three related positions open at once lose the day about one time in five. Chapter 8.
- The rule that governs all of it. A simulated result may argue you into a smaller size. **It may
  never argue you into a larger one.** Chapter 0, section 0.4.

---

## The gaps this manual declares

- It doesn't give you an edge, and it can't. Chapter 0 states that, and it is the whole frame of
  the book.
- Your win rate and your payoff are unknown. Nobody measured either for this system. This is
  the largest declared gap in either manual and no chapter closes it. Chapters 6 and 10 sweep a
  range of values instead of choosing one.
- Nothing here measures overnight or the weekend. Every distribution in Part A was entered in
  regular trading hours. Thinner markets move further on less, so every figure in chapter 5 is an
  understatement for a position held overnight, by an amount nobody has computed. Chapter 14 calls
  this the largest hole in the manual's measurement coverage.
- Slippage is unmeasured, and nothing here can measure it. Chapter 5 records that slippage cannot
  be measured from fills alone.
- Your trading costs are unmeasured. The spread, the commission and the financing all debit the
  exact equity that closes your account, and no figure in this project describes any of them. Chapter
  B1 section B1.8 tells you where to find yours.
- It covers one shape of account: a daily limit that resets and a maximum loss limit that never
  moves once it is set. **If your firm's maximum limit follows your highest equity upward, chapters 6,
  7 and 11 are wrong for you and the error is not small.** Chapter B2 tells you how to find out which
  kind you have, and it is the first thing to check about any firm.
- Your firm's prohibited-strategy list is unknown here, and so are its restrictions around
  scheduled news. Chapter 12 names the class: some firms end an account with no loss at all, and a
  rule of that kind cannot be survived by good risk management, only known about. Chapter B3 leaves
  both off its table because no source for them was read closely enough to print.
- What a breach of the consistency rule costs was never sourced. The threshold itself is
  published: 40 percent of one withdrawal window's profit, carried by the on-demand fee schedule
  rather than by the account. Section B3.7 works through what it means on a day that clears a phase
  target in one session.
- No number in it ever ran on a live account. Every figure comes from historical bars, from
  arithmetic, or from a model.
- It is not investment advice, and nobody involved is licensed to give any.

---

## Part C. Reference

| | |
|---|---|
| [`glossary.md`](glossary.md) | Every word the manual holds to a fixed meaning, alphabetically, each one naming the chapter that owns it |
| [`practice.md`](practice.md) | The drill sheet. Every drill, the trade log, the weekly review and the progression ladder, each one naming the chapter it came from |
| [`claims-register.md`](claims-register.md) | **The gate.** Every claim, its evidence class, its source, its sample and its limits. Nothing enters a chapter without an entry here |
| [`findings/`](findings/) | The measurement documents behind the chapters: adverse excursion, the barriers arithmetic, the sizing rule, the concurrency pricing and the early-exit study |
| [`findings/harness/`](findings/harness/) | The queries and the models that produced them, with their input files, so that every figure can be run again |
| [`sources/`](sources/) | Outside material, and how far each of it can be trusted |
| [`epigraph-notes.md`](epigraph-notes.md) | Optional. Why each chapter opens on the quotation it does, a short paragraph each, written so that it gives nothing away |
| [`PLAN-v2.md`](PLAN-v2.md) | Why the manual is shaped this way, and the decision log behind the rule |
| [`PLAN-v3.md`](PLAN-v3.md) | The voice this version is written in, and the plan switch behind Part B |

This manual sits next to the trader manual and does not repeat it. The trader manual owns where a
stop goes, why it does not move once placed, and the psychology of a losing run. This manual owns
the account: your size, your day, and the two barriers. Where it needs a fact from the other, it
points at that fact rather than restating it.

---

## Status

The method is complete. The firm's numbers are not confirmed. Read that sentence as the summary
of everything below.

Part A is written and reviewed, chapters 0 to 15. Part B carries three chapters and one of them is
firm-specific. Part C is the glossary, the drill sheet, the claims register, the findings and the
notes on the epigraphs.
Version 1 of this manual is archived rather than deleted, and its chapter numbers do not match
these.

### The one thing you must do before you use any dollar figure

> **No plan term in chapter B3 has been read off a live dashboard, and most of that table has no firm
> source at all.** The limits, the drawdown type, the phase targets, the reset and the activity rule
> come from the plan comparison this manual was rebuilt against. Two rows carry
> over from the plan the manual used to work and have not been re-sourced for this firm: what the
> daily limit is measured from, and what the firm reads and when. One row is partly sourced: the
> firm's own help centre fixes the daily limit to the balance and equity at the start of the trading
> day, and the same page also summarises that realised gains do not increase your capacity, so it
> points both ways at once. One row does have a firm source: the consistency rule comes from the
> firm's published payout terms, and only what a breach of it costs is still unsourced.

Chapter B3 section B3.8 lists every figure one by one, with its status and with the check that
would close it. It is a table, it takes a few minutes to work through, and it is the honest form of
this warning.

**Confirm your own daily loss limit and your own total loss limit off your own dashboard before you
use any dollar figure in Part B.** Those two numbers are what every dollar in chapter B3 is computed
from. A figure the platform displays about your account is the figure being enforced on your
account, which is the top of chapter B2's order of authority. If your dashboard disagrees with
chapter B3, your dashboard is right and the chapter is wrong.

Reading those two figures settles less than you'd hope. It says nothing about whether your floor is
static or trailing, whether there is a deadline, whether a closed win widens the day, or when your day
resets. Chapter B2 section B2.5 says not to buy an account until you can answer the static question.

### What has been confirmed, and what has not

The words leading these paragraphs report where a plan term came from. They are not the evidence
labels of chapter 0 section 0.3, which say what kind of claim a statement is; chapter B3 section
B3.8 carries a status column of this same kind.

*Settled:* the plan itself. Alpha Capital Pro 6% at twenty-five thousand dollars is the account
this manual works in, and it was chosen rather than found. Yours may differ, and chapter B3
section B3.6 rescales every dollar figure to your own balance.

*Partly sourced:* what the daily limit is measured from. The firm's own help centre fixes it to the
balance and equity at the start of the trading day, which is the reading chapter 6's win term needs.
Which of the two it takes was not sourced, and the same page contradicts itself about whether a closed
win widens the day.

*Published:* the consistency rule at payout, 40 percent of one withdrawal window's profit, scoped to
on-demand performance fees. What a breach of it costs was never sourced.

*Unverified, and load-bearing:* the daily and total loss percentages, whether the floor is static,
the phase target, the activity rule, the reset hour, and the reading every position size in Part A
rests on, which is that the firm reads equity including floating profit and loss, on touch, at any
instant. Part A assumes that last one everywhere because it is the harsher of the two readings and the
safe one to be wrong about. Section B3.8 holds them all.

*Unsettled:* whether the plan carries a time limit, which chapter 6 section 6.7 and chapter B2 both
assume it does not; whether a closed win widens today's headroom, which changes one table in chapter 6
and one in chapter B3; and whether a withdrawal moves you down the ramp, which is a stated answer
rather than a published page and has not been checked against this firm.

### Three questions to answer off your own dashboard

Chapter 2 section 2.7 asks these and this page repeats them, because each one can invalidate a later
chapter and each takes under a minute.

1. Is your maximum loss limit static or trailing? This is the most important of the three.
2. What is your daily limit measured from? The day's opening balance, the higher of opening
   balance and opening equity, or your peak equity during the session.
3. When does the day reset, in your own local time? Check it again after the American and the
   European clock changes, whether or not your own region changes its clocks.

What this manual assumes the answers are, so that you can compare: the maximum limit is static,
the daily limit is measured from the higher of the day's opening balance and its opening equity, and
the reset happens at midnight platform time.
