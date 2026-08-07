# Chapter 4. Position size

**This is the most important chapter in this manual.** Everything before it was setup and everything
after it is protection. This chapter gives you the number.

Part 9 of the trader manual twice refuses to give it, and the refusal was correct. The fraction
depends on your account terms, your limits and your deadline, and the trader manual does not know
them. **This chapter knows them, so it can answer.**

---

## 4.1 The answer

> **Risk one thirtieth of the distance between your equity and the static floor, and never more
> than one three-hundredth of your equity.**
>
> On a fresh $25,000 account both halves give **$83.33**, which is **0.333 percent**. That is your
> number and the rest of this chapter is why.
>
> **Your fraction never rises above that.** It falls as you lose, automatically. Chapter 07 owns
> both halves and you do not need it yet.

Three separate methods reach the same band, and none of them uses the other two.

| method | what it says |
|---|---|
| **Arithmetic** on the account's own limits | 0.33 to 0.50 percent |
| **Simulation** of both evaluation phases | 0.33 to 0.50 percent |
| The **toy model** in the operator's source document | 0.25 to 0.50 percent |

The rule sits at the bottom of the band. Section 4.6 says why.

**Read the independence claim precisely, because it is stronger at the top than at the bottom.** All
three methods put a **ceiling** at 0.50 percent, and none of them used the other two to get there.
The **floor** at 0.33 is not three-way. Arithmetic produces a family of answers, one for each
divisor, and the simulation chose which member to take. So three methods corroborate the ceiling,
and two methods together produce the floor.

**0.50 percent is a ceiling, not an alternative.** Above it you are outside every method here, and
section 4.6 plus chapter 07 explain why the rule does not go there either.

---

## 4.2 Route one: arithmetic, which needs no assumptions at all

You can check this route with a calculator, and it is true whatever your skill.

The firm fixes the maximum loss limit in dollars. On a $25,000 account the floor is $22,500 and it
never moves. So your **headroom** is what stands between your equity and that floor.

**The rule: risk headroom divided by thirty.**

| headroom, in losing trades | each trade risks | share of the firm's daily limit |
|---|---|---|
| 12 | 0.83% | 16.7% |
| 15 | 0.67% | 13.3% |
| 20 | 0.50% | 10.0% |
| **30** | **0.33%** | **6.7%** |

At a fresh $25,000 the headroom is $2,500, so thirty losses of headroom is $83. That is the same
$82.50 as 0.33 percent of equity, because the account is fresh.

**The two forms do different jobs.** Going down, the headroom form gives you less than 0.333
percent, which is the self-correction below and it is the point of the rule. Going up it would give
you more, and **the cap stops it at exactly your starting balance**. That is an identity, not a
choice of round number, and chapter 07 section 7.2 derives it in one line.

**Nothing in this chapter argues for a larger fraction than 0.333 percent, and section 4.6 argues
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
| 3% | 1.50% |
| **5%** | **2.50%** |
| 8% | 4.00% |

**A firm with a more generous daily limit makes this rule bet more.** Read that again, because it is
the defect. The daily limit describes how much the firm tolerates before it closes the account for
the day. It says nothing about how much you should bet. A rule that reads it as an instruction has
mistaken a wall for a target.

There is a second reason and chapter 01 gave it. **Past 5.26 percent down, the daily limit permits
ruin.** A barrier that stops protecting you cannot be the thing you size from.

---

## 4.4 Route two: simulation, which is a stop sign

**Read chapter 00's SIMULATED label before this section.** Nobody measured the two inputs that
dominate the result, which are the win rate and the payoff.

So the script does not assume a win rate. It **sweeps** it. Read the worst column, because that is
the only column you can choose from on day one without a number that nobody has.

**Pass probability for both phases, on the real account rules.**

| risk per trade | 40% win rate | 45% | 50% | **worst** |
|---|---|---|---|---|
| 0.25% | 64.5% | 99.8% | 100.0% | 64.5% |
| **0.33%** | 73.5% | 99.8% | 100.0% | **73.5%** |
| **0.50%** | 72.8% | 98.6% | 99.9% | **72.8%** |
| 0.75% | 61.5% | 93.0% | 99.2% | 61.5% |
| 1.00% | 53.8% | 84.5% | 95.8% | 53.8% |
| 1.50% | 40.0% | 63.5% | 80.9% | 40.0% |
| 2.50% | 17.5% | 27.0% | 37.6% | 17.5% |

**The old rule is the bottom row.** Fifty percent of a 5 percent daily limit is 2.50 percent, and it
scores 17.5 percent against 73.5. It is more than four times worse than the rule this chapter gives.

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
| 0.25% | 0.0 points |
| 0.50% | 0.5 points |
| 1.00% | 2.8 points |
| 1.50% | 8.6 points |
| 2.50% | **24.1 points** |

**Small size is almost immune to the equity trigger. Large size is not.**

The mechanism is not subtle. On a losing gold trade the equity trough ran to a median of 1.09 stops
and a p95 of 1.49. A trough of one and a half stops is a small number when one stop is a third of a
percent of the account. It is a fatal number when one stop is two and a half percent.

**A trader will almost never reach this argument alone, because a profit and loss statement never
shows it.** The trades that break an account this way can be trades that won.

---

## 4.6 Why the bottom of the band and not the top

The simulation cannot separate 0.33 from 0.50. At 20,000 paths the standard error near 73 percent is
about 0.3 points, and the two rows differ by 0.7. That is why the result is a band.

**Four things then break the tie, and all four point down.**

**One. It never scores lower.** The deadline in the model is an assumption, because FundingPips sets
no time limit. Tested at two deadlines, 0.33 percent wins both.

| risk | 200-day deadline | 1000-day deadline |
|---|---|---|
| 0.10% | 8.4% | 97.0% |
| 0.17% | 41.8% | 97.9% |
| 0.25% | 64.4% | 93.6% |
| **0.33%** | **73.4%** | **86.9%** |
| 0.50% | 72.4% | 74.0% |

**Two. Every stated limit of the simulation makes reality worse than the table, and worse means more
breaches.** When the error is one-directional, take the side of the error.

**Three. The runway is half as long again.** Chapter 06 does this arithmetic. At 0.33 percent it
takes 31 consecutive losses to reach the floor. At 0.50 percent it takes 21.

**Four. Chapter 00 forbids the other direction.** The ratchet rule says a simulated number may never
justify a larger size than you already take. A simulated band may argue you down. It may not argue
you up.

**One thing this table does not do is argue for going smaller.** Below the band the deadline starts
to dominate. At 0.10 percent the two horizons differ by 88.6 points. A trader who sizes there bets
on unlimited time and unlimited patience. **The deadline only rules out a smaller
size. It never asks for a larger one.**

---

## 4.7 Doing it

Four steps, once per trade.

1. **Read your equity**, not your balance. Equity includes open profit and loss.
2. **Headroom is equity minus the static floor.** On a fresh $25,000 account that is $2,500.
3. **R is the smaller of headroom over 30 and equity over 300.** On a fresh account both give
   $83.33.
4. **Read the stop in points** from the current noise floor. Chapter 03 says how.
5. **Lots are R, divided by the stop in points, divided by 100.**

**Worked, on $25,000 with gold's July floor of 10.10 points.** R is $83.33. One lot risks $1,010. So
the position is 0.0825 lots.

Round **down**, never up. On a broker accepting 0.01 lots, that is 0.08.

**Two checks before the order.**

- **If the correct size is below your minimum tradable size, there is no trade.** Chapter 02 shows
  this binding immediately on gold futures, and **on a contract for difference it binds in a
  drawdown**. At a 0.01 lot minimum and gold's July floor, the rule runs out of
  size at $22,803, which is 8.8 percent down. At March's wider floor it arrives at 6.9 percent down.
  **That is the rule working.** Meet it here rather than at the screen, because you will meet it on
  the day you most want to trade back.
- **One open position at a time.** Equity reads the sum of everything open, so two correlated
  positions are one position in double size. Part 9.4 of the trader manual measured ES and NQ
  resolving the same way about 80 percent of the time.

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
between 0.90 and 1.08 of a phase's opening balance, and **it never runs a funded account**. The cap
in chapter 07 holds you on the best-scoring row this table tested.

**One thing voids this chapter.** Everything in it assumes **a maximum loss limit that never
moves**. Route one anchors to it by name. If your firm trails the limit behind your
highest equity, route one is wrong for you and the headroom form inverts. Chapter 07 section 7.9 and
chapter 11's first pre-launch question both exist for this.
