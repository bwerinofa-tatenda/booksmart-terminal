# Chapter 6. Losing runs, and what is normal

**Part 11 of the trader manual owns psychology.** It covers tilt, revenge trading, and what to do
after a loss. This chapter does not repeat it.

This chapter answers one question that Part 11 opens and the account now makes urgent. **How long
does a bad run get before it means something?** A trader who does not know the answer reads an
ordinary run as evidence that his method broke. That belief is what makes him change size.

---

## 6.1 What one losing trade actually costs

A stop is not the worst point of a losing trade. Price trades **past** the stop before the trade
resolves, and the firm reads equity while that happens.

**Measured on gold, 751 losing trades over 86 days, in units of the stop distance.**

| | how far past the stop |
|---|---|
| median | 0.086 |
| p75 | 0.190 |
| p90 | 0.345 |
| p95 | 0.487 |
| worst | **3.05** |

So the **total draw** on a typical losing gold trade is 1.09 stops, and one loss in twenty reaches
1.49. The worst single trade in the sample reached **4.05 stops**.

ES and NQ reproduce the shape. ES ran to a p95 of 0.70 past the stop and NQ to 0.45.

**Read this correctly. It is not slippage.** A stop order triggers at your stop and fills at the
next available price. Price reaching the low of the bar does not mean you filled there. **So this
number is an upper bound on slippage.** **It is also the exact number for the equity question**,
because an equity check inside the resolving minute can read any price in that bar.

**And a winner draws too.** On 628 winning gold trades the adverse excursion ran to a median of
0.28 of the stop. The p75 was 0.51, the p90 was 0.72 and the p95 was 0.87. Nearly one winner in ten
spent time at three quarters of the stop.

Chapter 05 already used this. It is why a day of three winners still spent three R.

---

## 6.2 How long a run gets

This is arithmetic over a measured base rate. Gold's long side resolved as a win 45.5 percent of the
time, so a loss arrives 54.5 percent of the time.

**Over 100 trades, the chance of seeing at least one run of that many losses.**

| run length | at a 50 percent win rate | at gold's measured 45.5 percent |
|---|---|---|
| 4 losses | 97% | 99% |
| 5 losses | 81% | **91%** |
| 6 losses | 55% | **71%** |
| 7 losses | 32% | 48% |
| 8 losses | 17% | 29% |

**Six losses in a row is not a signal. It is Tuesday.** Over a hundred trades you should expect to
see it about seven times in ten.

Even over only 20 trades, a run of four losses turns up about half the time.

---

## 6.3 What a run costs you at the correct size

Now put the two together. At 0.20 percent per trade, against the static floor.

**This table prices a flat 0.20 percent and the real rule is kinder than that.** 0.20 percent is
what chapter 04's rule gives at $25,000. Below that balance the rule takes size off you as you lose.
So the true drawdown is smaller at every row, and it **never reaches the floor at all**.

| consecutive losses | this table says | the rule actually gives |
|---|---|---|
| 6 | 1.19% | 1.10% |
| 15 | 2.96% | 2.39% |
| 30 | 5.83% | 3.83% |
| 31 | 6.02%, breaches | 3.90%, and it never breaches |

**Read the flat figures anyway.** They are the pessimistic side and they are easier to hold in your
head. A rule you can compute at the screen beats one you cannot. Chapter 07 section 7.6 carries
the exact form. Above your starting balance the fraction does not rise, so no row here ever gets
larger.

| consecutive losses | account is down | how far to the crossover at 3.09% | how far to the floor at 6% |
|---|---|---|---|
| 4 | 0.80% | far | far |
| 6 | 1.19% | far | far |
| 10 | 1.98% | still inside | far |
| **15** | **2.96%** | **just past it** | far |
| 20 | 3.92% | past it. Step down | far |
| **30** | **5.83%** | | **the 31st breaches** |

**Read the 15 row.** You will very probably never see fifteen consecutive losses. That run arrives
just past the point where the firm's daily limit stops protecting you, and the rule has already
halved your size by then.

**So the account does not die of attrition at this size.** It dies from one instant, one broken rule,
or one operational failure. That is a different problem and chapters 08 and 09 are about it.

**This is the whole argument for the fraction in chapter 04.** At 2.50 percent per trade the same
six-loss run costs 14.1 percent, which is more than twice the floor. The run does not change. Only your
exposure to it does.

---

## 6.4 Real runs are longer than that table

One simplification sits inside section 6.2 and it runs against you.

**The table treats trades as independent, and real trades overlap.** Trades taken close together
follow the same stretch of price. A three-hour horizon entered three times in a session is not three
separate looks at the market.

**Be careful how you state the reason, because the trader manual corrected itself here.** Gold's day
outcomes do scatter widely, from about four wins in five on the best days to about one in six on the
worst. **That spread is not evidence that days differ.** C-106 ran a random walk with no day
structure at all through the same geometry and got a spread of the same width or wider. C-107
records the day-effect reading as wrong. **What survives is the overlap**, which is a fact about the
sampling and not about the market.

**Correct for it by expecting the runs to be longer than the table says.** Nobody measured how much
longer. **This paragraph carries no number for that reason**, and the direction is the only part
that is certain.

This is also part of why chapter 05 caps the day at three trades. The fourth trade of a session
overlaps the three before it more than any of them overlap each other.

---

## 6.5 What this chapter cannot tell you

**It cannot tell you when your method has actually broken.**

A run of eight losses is consistent with a working method having a bad month. It is also consistent
with a method that stopped working. **The arithmetic above cannot separate those two, and neither
can anything else in this manual.** Separating them needs far more trades than an evaluation
contains.

That is not a comfortable answer, and the honest form of it is this. **You will finish or fail the
evaluation before you have enough data to know whether your method works.**

Two consequences follow, and both are already rules here.

- **Size for the case where you have no edge.** Chapter 04 reads the worst column for exactly this
  reason.
- **Do not change size because of a run.** The only size change in this manual is the automatic one.
  Headroom shrinks, so R shrinks. That is chapter 04 doing it for you, and it needs no judgment from
  you during the run.

---

## 6.6 What to do during a losing run

Nothing changes. That is the rule and it is harder than it sounds.

1. **Same rule.** R is still headroom over thirty. It is already smaller in dollars than it was
   before the run, because headroom fell. The rule steps you down for you.
2. **Same three trades a day.** Not fewer out of fear, and not more out of repair.
3. **Same stop method.** Chapter 03. A run does not change the market's noise floor.
4. **You never decide a size change.** Chapter 07 shows the rule reaching 0.100 percent by the time
   you are at chapter 01's crossover. The arithmetic acts on a level, not on a feeling and not on a
   count of losses.

**Write the expected run length where you can see it.** Six in a row is a 71 percent event over a
hundred trades. Knowing that in advance is what stops you re-deciding your method in the middle of
one.

---

## What is established and what is not

**Measured here:** every figure in 6.1. Gold, regular hours, 751 losses and 628 winners over 86
days. ES and NQ reproduce them, and the short side reproduces them too. That control matters,
because the sample period fell 22.6 percent and flatters short results elsewhere.

**Arithmetic over a measured rate:** the run table in 6.2 and the drawdown table in 6.3. The run
probabilities are a standard recursion and re-computable in a few lines. The base rate under them is
the trader manual's C-093.

**A stated simplification, and it runs against you:** independence. Section 6.4 says so and nobody
measured the correction.

**Not measured:** overnight. Every draw figure here is regular hours.

**Not knowable, and it matters:** whether a given run means your method broke. Section 6.5 states
this plainly rather than offering a rule that would only look like an answer.

**Rebuilt on 2026-08-07 for 2-Step Pro.** Section 6.3 previously priced a 2-Step Standard account at
5 and 10. Every measured figure in 6.1 and every run probability in 6.2 is unchanged, because
neither depends on your account terms.
