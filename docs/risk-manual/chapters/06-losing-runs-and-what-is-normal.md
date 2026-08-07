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

Now put the two together. At 0.33 percent per trade, against the static floor.

**These are fresh-account figures.** 0.33 percent is what chapter 04's rule gives at $25,000. As the
account grows the fraction rises toward 0.50 percent and no further. So at the top of the ramp every
figure below is about half as large again. Chapter 07 gives the ceiling and the reason for it.

| consecutive losses | account is down | how far to the crossover at 5.26% | how far to the floor at 10% |
|---|---|---|---|
| 4 | 1.31% | far | far |
| 6 | 1.96% | far | far |
| 10 | 3.25% | still inside | far |
| **15** | **4.84%** | **almost there** | far |
| 20 | 6.40% | past it. Step down | far |
| **31** | **9.74%** | | **the 32nd breaches** |

**Read the 15 row.** You will very probably never see fifteen consecutive losses. Even that run
does not reach the point where the firm's daily limit stops protecting you.

**So the account does not die of attrition at this size.** It dies from one instant, one broken rule,
or one operational failure. That is a different problem and chapters 08 and 09 are about it.

**This is the whole argument for the fraction in chapter 04.** At 2.50 percent per trade the same
six-loss run costs 14.1 percent, which is past the floor. The run does not change. Only your
exposure to it does.

---

## 6.4 Real runs are longer than that table

One simplification sits inside section 6.2 and it runs against you.

**The table treats trades as independent, and they are not.** Trades taken on the same day share the
day's direction. The trader manual measured this and the effect is large. On gold's better days a
random long won about four times in five, and on its worse days about one in six.

So a bad day does not deal you three independent losses. It deals you one bad day, three times.

**Correct for it by expecting the runs to be longer than the table says.** Nobody measured how much
longer. The direction is certain and the size is not.

This is also the reason chapter 05 caps the day at three trades. The fourth trade on a bad day is
the most correlated trade you will take all week.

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
4. **You never decide a size change.** Chapter 07 shows the rule reaching 0.17 percent by the time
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
