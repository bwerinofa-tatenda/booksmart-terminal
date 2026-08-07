# Chapter 4. Position size

**This is the most important chapter in this manual.** Everything before it was setup and everything
after it is protection. This chapter gives you the number.

Part 9 of the trader manual twice refuses to give it, and the refusal was correct. The fraction
depends on your account terms, your limits and your deadline, and the trader manual does not know
them. **This chapter knows them, so it can answer.**

---

## 4.1 The answer

> **Risk one thirtieth of the distance between your equity and the static floor, and never more
> than one five-hundredth of your equity.**
>
> On a fresh $25,000 2-Step Pro account both halves give **$50.00**, which is **0.200 percent**. That
> is your number and the rest of this chapter is why.
>
> **Your fraction never rises above that.** It falls as you lose, automatically. Chapter 07 owns
> both halves and you do not need it yet.

**The second number is not a round figure somebody liked.** The cap divisor is thirty divided by
your maximum loss fraction. On a 6 percent maximum that is 500. On a 10 percent maximum it is 300.
Chapter 07 section 7.2 shows what the choice buys.

### Where the fraction came from, and read this order carefully

**The arithmetic picks the number. The simulation only holds a veto.** It does not use it here.

| route | what it says on a 3 and 6 account |
|---|---|
| **Arithmetic** on the account's own limits | **0.20 percent** |
| **Simulation** of both evaluation phases | no objection. Near the top with no deadline |
| The **toy model** in the operator's source document | 0.25 to 0.50 percent. **Derived on other terms** |

**An earlier draft of this chapter said three routes agreed on 0.33 to 0.50 percent.** That draft
priced a 2-Step **Standard** account, at 5 and 10. The operator confirmed 2-Step **Pro** on
2026-08-07, at 3 and 6. The arithmetic route reads the firm's own limits, so a tighter firm gives a
smaller answer. **0.20 percent is that answer and the old band does not apply to you.**

**The toy model is now the odd one out and it should be.** It is a generic sketch that never saw
your limits. A rule that reads your actual floor beats a rule that does not.

---

## 4.2 Route one: arithmetic, which needs no assumptions at all

You can check this route with a calculator, and it is true whatever your skill.

The firm fixes the maximum loss limit in dollars. On a $25,000 Pro account the floor is $23,500 and
it never moves. So your **headroom** is what stands between your equity and that floor.

**The rule: risk headroom divided by thirty.**

| headroom, in losing trades | each trade risks | share of the firm's daily limit |
|---|---|---|
| 12 | 0.50% | 16.7% |
| 15 | 0.40% | 13.3% |
| 20 | 0.30% | 10.0% |
| **30** | **0.20%** | **6.7%** |

At a fresh $25,000 the headroom is $1,500, so thirty losses of headroom is $50. That is the same $50
as 0.20 percent of equity, because the account is fresh.

**The last column does not depend on your plan.** A trade is always two thirtieths of the firm's
daily line, on any account whose maximum limit is twice its daily limit. Chapter 01 section 1.5
shows that most of this industry has that shape.

**The two forms do different jobs.** Going down, the headroom form gives you less than 0.200
percent, which is the self-correction below and it is the point of the rule. Going up it would give
you more, and **the cap stops it at exactly your starting balance**. That is an identity, not a
choice of round number, and chapter 07 section 7.2 derives it in one line.

**Nothing in this chapter argues for a larger fraction than 0.200 percent, and section 4.6 argues
against every larger one the script tested.** Chapter 07 section 7.3 says why the ramp therefore only
ramps downward.

**This rule has three properties that a fixed percentage does not.**

**It corrects itself downward.** Headroom shrinks after losses, so your size shrinks with it, with
no decision to make. Part 9.3 of the trader manual asks for a deliberate step down after a drawdown
and names the trigger as the hard part. This rule removes the question by making the step continuous.

**It grows the right way after profit.** The floor is static, so every dollar you bank is a permanent
increase in headroom. Chapter 07 is about this property and it is the largest free advantage the
account gives you.

**It anchors to the barrier that ends you.** Not to the one that pauses you. Section 4.3 explains
why that distinction is the whole argument.

---

## 4.3 Why not anchor to the daily limit

The rule this manual replaces was "exposure must not exceed 50 percent of the daily loss limit". It
sounds conservative and its shape is wrong.

| the firm's daily limit | what the rule then risks per trade |
|---|---|
| **3%** | **1.50%** |
| 5% | 2.50% |
| 8% | 4.00% |

**A firm with a more generous daily limit makes this rule bet more.** Read that again, because it is
the defect. The daily limit describes how much the firm tolerates before it closes the account for
the day. It says nothing about how much you should bet. A rule that reads it as an instruction has
mistaken a wall for a target.

**Your own plan shows the defect from the other side.** Pro halves the daily limit against Standard,
so the old rule would halve your bet. Nothing about your skill changed when you chose the plan.

There is a second reason and chapter 01 gave it. **Past 3.09 percent down, the daily limit permits
ruin.** A barrier that stops protecting you cannot be the thing you size from.

---

## 4.4 Route two: simulation, which is a stop sign

**Read chapter 00's SIMULATED label before this section.** Nobody measured the two inputs that
dominate the result, which are the win rate and the payoff.

So the script does not assume a win rate. It **sweeps** it. Read the worst column, because that is
the only column you can choose from on day one without a number that nobody has.

**Pass probability for both phases, on the real Pro rules.** Both targets are 6 percent.

| risk per trade | 40% win rate | 45% | 50% | **worst** |
|---|---|---|---|---|
| **0.20%** | 57.5% | 99.6% | 100.0% | **57.5%** |
| 0.25% | 64.8% | 99.2% | 100.0% | 64.8% |
| 0.33% | 62.9% | 97.6% | 99.9% | 62.9% |
| 0.50% | 50.6% | 88.9% | 98.0% | 50.6% |
| 0.75% | 38.7% | 71.8% | 88.9% | 38.7% |
| 1.00% | 10.8% | 23.6% | 39.0% | 10.8% |
| 1.50% | 9.4% | 16.8% | 27.0% | 9.4% |
| 2.50% | 7.0% | 11.3% | 17.9% | 7.0% |

**The old rule is the bottom row.** Fifty percent of a 3 percent daily limit is 1.50 percent, and it
scores 9.4 percent. The rule this chapter gives scores 57.5. **The gap is six-fold and this table
sets a 200-day deadline the plan does not have.** Section 4.6 removes the deadline and the gap grows.

**Note the row where the table falls off a cliff.** Between 0.75 and 1.00 percent the worst column
drops from 38.7 to 10.8. That cliff is the equity trigger and section 4.5 explains it. A Standard
account has no cliff there, because its floor is twice as far away.

**The 40 percent column already assumes you have an edge.** At a payoff of 1.67R the breakeven win
rate is 37.5 percent. So the worst column already grants you 2.5 points over a coin flip on every
trade. No measurement in either manual shows that you have them.

Three cautions on this table, all of them in the source document's limits section.

- **Trades are independent in the model.** Real trades cluster. Clustering makes every figure here
  optimistic.
- **There are no costs in the model.** Every figure is gross.
- **The model trades three times a day, always.** The trader manual says a day with no trade is the
  normal outcome, so the model over-trades relative to the method it serves.

Nearly every limit points the same way. **The real numbers are worse than the table.** That does not
change which row is best, because comparison is what a simulation is for. It does mean no figure
above is your chance of success.

---

## 4.5 The strongest argument for a small size, and it is invisible on a statement

Chapter 01 said the firm reads equity, on touch, at any instant. Here is what that costs.

The script ran the simulation twice. Once it treated every loss as exactly one stop, which is what
an account checked on closed trades sees. Once it checked both limits at the **worst point the trade
reached**, using the measured draws from chapter 06.

| risk per trade | what the equity trigger costs you |
|---|---|
| 0.20% | 0.5 points |
| 0.25% | none that the model can see |
| 0.33% | 1.1 points |
| 0.50% | 2.7 points |
| 0.75% | 4.7 points |
| 1.00% | **27.6 points** |
| 2.50% | 21.8 points |

**Differences under about one point are noise**, because 20,000 paths cannot resolve them. The 0.25
percent row came back very slightly better with the trigger on, which is how you know a small
negative number here means zero.

**Small size is almost immune to the equity trigger. Large size is not.**

The mechanism is not subtle. On a losing gold trade the equity trough ran to a median of 1.09 stops
and a p95 of 1.49. A trough of one and a half stops is a small number when one stop is a fifth of a
percent of the account. It is a fatal number when one stop is one percent and the floor is six.

**This argument is stronger on Pro than on Standard.** The same table on a 5 and 10 account costs
2.8 points at 1.00 percent. Here it costs 27.6. Halving the distance to the floor did not double the
damage. It multiplied it by ten.

**A trader will almost never reach this argument alone, because a profit and loss statement never
shows it.** The trades that break an account this way can be trades that won.

---

## 4.6 Why the simulation does not move the number

The arithmetic gave 0.20 percent. This section asks one question. **Does the simulation object?**

**Pass probability at two deadlines, worst column, with the equity trigger on.**

| risk | 200-day deadline | 1000-day deadline |
|---|---|---|
| 0.10% | 14.0% | 97.0% |
| 0.17% | 48.6% | 89.1% |
| **0.20%** | **57.9%** | **84.3%** |
| 0.25% | 64.9% | 75.9% |
| 0.33% | 63.2% | 65.6% |
| 0.50% | 50.6% | 50.3% |

**The plan sets no time limit, so the right column is the honest one.** There 0.20 percent is beaten
only by sizes too small to trade, and section 4.7 shows where the broker's minimum lot stops you.

**On the left column 0.25 percent scores seven points better, and the rule still does not move.**
Chapter 00's ratchet rule says a simulated number may never justify a larger size than you already
take. It can argue you down. It may not argue you up. That rule exists so that a model with two
unmeasured inputs cannot talk you into betting more.

**Take the worse of the two columns and 0.25 percent still wins, by the same seven points.** So the
ratchet rule is carrying this on its own, and you should know what it is carrying. **The second
answer is in the failure counts.** Split the 200-day paths by how they ended, at a 40 percent win
rate. At 0.20 percent, 6.7 percent breach and 17.6 percent run out of days. At 0.25 percent, 11.7
percent breach and 7.9 percent run out. **The larger size buys ten points of timeout with five
points of breach.** Running out of days costs an evaluation fee. Breaching costs the account, and
once funded it costs the balance too. **The plan sets no deadline, so the failure it protects you
from cannot happen to you.**

**Say the weakness of the right column out loud.** Read alone, "no deadline, so take the 1000-day
column" would drive you to 0.10 percent, which scores 97.0. This manual does not go there for two
reasons and both are outside the simulation. The broker's minimum lot makes it untradeable in a
drawdown. And a funded account has payout cycles and a thirty-day inactivity rule, so unlimited time
is not a thing you actually own.

**Four further things all point the same way.**

**One. Every stated limit of the simulation makes reality worse than the table, and worse means more
breaches.** When the error is one-directional, take the side of the error.

**Two. The runway.** At 0.20 percent it takes 31 consecutive losses to reach the floor. At 0.33
percent it takes 19. At 0.50 percent it takes 13.

**Three. The equity trigger.** Section 4.5 shows the cliff sitting just above this size on a Pro
account.

**Four. The cap is the same number.** Section 4.2's cap and the arithmetic route meet at exactly
your starting balance, so there is no seam to argue about.

---

## 4.7 Doing it

Five steps, once per trade.

1. **Read your equity**, not your balance. Equity includes open profit and loss.
2. **Headroom is equity minus the static floor.** On a fresh $25,000 Pro account that is $1,500.
3. **R is the smaller of headroom over 30 and equity over 500.** On a fresh account both give
   $50.00.
4. **Read the stop in points** from the current noise floor. Chapter 03 says how.
5. **Lots are R, divided by the stop in points, divided by 100.**

**Worked, on $25,000 with gold's July floor of 10.10 points.** R is $50.00. One lot risks $1,010. So
the position is 0.0495 lots.

Round **down**, never up. On a broker accepting 0.01 lots, that is 0.04.

**Two checks before the order.**

- **If the correct size is below your minimum tradable size, there is no trade.** Chapter 02 shows
  this binding immediately on gold futures, and **on a contract for difference it binds in a
  drawdown**. At a 0.01 lot minimum and gold's July floor, the rule runs out of size at $23,803,
  which is 4.8 percent down. At March's wider floor it arrives at 2.9 percent down. **That is the
  rule working.** Meet it here rather than at the screen, because you will meet it on the day you
  most want to trade back.
- **One open position at a time.** Equity reads the sum of everything open, so two correlated
  positions are one position in double size. Part 9.4 of the trader manual measured ES and NQ
  resolving the same way about 80 percent of the time.

**The wall is much closer on Pro than on Standard.** The same two checks arrive at 8.8 and 6.9
percent down on a 5 and 10 account. Here they arrive at 4.8 and 2.9. **You will meet the minimum lot
before you meet the floor**, and chapter 07 section 7.6 shows that this is the rule doing its job
rather than failing.

---

## 4.8 A trade you have opened has already cost you the R

This is not obvious and it changes how chapter 05 counts.

You commit R when the position **opens**. A trade that wins does not refund it, because the account
carried that R for the whole time the trade was live.

**Worked.** One closed loss of 1R. Then a winner that drew 0.9R against you before it worked. Your
book shows plus 0.67R for the day. Your worst equity was **minus 1.9R**.

The firm checks the second number. A count of closed losses misses it completely, and chapter 06's
measurement says that draw is ordinary rather than rare.

---

## What is established and what is not

**Arithmetic, and you can check it:** section 4.2 and section 4.3. Headroom divided by thirty, and
the three limits that produce three different bets from the same rule.

**Simulated, which is a stop sign:** sections 4.4, 4.5 and 4.6. Read the limits above and the
source document before quoting any of these figures.

**Measured here:** the equity troughs quoted in 4.5, and the draw distribution behind them. They are
gold, regular hours.

**Reasoned, and carrying no number:** section 4.8, and the one-position rule in 4.7. Both follow
from the account reading equity on touch. Chapter 06 supplies the measured draw that makes 4.8 bite.

**Not measured, and it matters:** **your win rate and your payoff.** Two numbers nobody has dominate
the table in 4.4. That is why the answer comes from the worst column rather than from the best
cell.

**Not measured:** costs. Every figure here is gross, and cost debits the exact number that breaches
you.

**Not simulated at all:** a fraction that moves. The script runs a fixed percentage of equity,
between 0.94 and 1.06 of a phase's opening balance, and **it never runs a funded account**. The cap
in chapter 07 holds you at the size the arithmetic chose.

**Superseded on 2026-08-07.** This chapter first priced a 2-Step Standard account and published a
band of 0.33 to 0.50 percent. The operator confirmed 2-Step Pro the same day. Every figure here now
comes from a Pro run of the same script, and the Standard numbers survive only where the text names
them as a comparison.

**One thing voids this chapter.** Everything in it assumes **a maximum loss limit that never
moves**. Route one anchors to it by name. If your firm trails the limit behind your
highest equity, route one is wrong for you and the headroom form inverts. Chapter 07 section 7.9 and
chapter 11's first pre-launch question both exist for this.
