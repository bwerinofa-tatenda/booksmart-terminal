# How much to risk per trade: a simulation

**Date:** 2026-08-07. **Script:** `harness/sizing_sim.py`. **Claims:** RM-004, RM-005, RM-006,
RM-019.

Every table below comes from one command.

```
python sizing_sim.py gc_loss.csv gc_win_mae.csv
```

The two input files come from `research.mae`. The script header gives the two queries.

---

## Read this before the tables

**This is a simulation, not a measurement.** Nobody measured its two most important inputs on this
system. Those inputs are the win rate and the payoff. The trader manual's front page says plainly
that no setup in it beats a random entry. Nothing here changes that.

So the script **sweeps** the win rate instead of assuming one. The reader finds the row that matches
what he can do. If he does not know, he reads the worst column. The payoff of 1.67R comes from the
operator's own worked example, a 200-pip target against a 120-pip stop.

**A simulation that assumes an edge cannot prove an edge.** It can compare sizing choices against
each other **at the same assumed skill**. That comparison stays valid even when the assumption is
wrong, because the script holds the assumption constant down every column.

**The 40 percent floor of the sweep is already an assumed edge.** At a payoff of 1.67R the breakeven
win rate is 37.5 percent. A random entry achieves that. So the worst column in every table below
already assumes the trader beats a coin flip by 2.5 points on every trade. No measurement in either
manual shows that he does.

This document carries the **SIMULATED** evidence label. That label is new to this manual and it
reads as a stop sign.

---

## Setup

FundingPips 2-Step Standard. **Verify against the live dashboard before relying on it.**

| | |
|---|---|
| Daily loss limit | 5% of the day's opening balance |
| Maximum loss limit | 10%, **static**, from the initial balance |
| Phase 1 target | 8% |
| Phase 2 target | 5% |
| Breach trigger | equity including floating profit and loss, on touch, at any instant |
| Payoff | 1.67R |
| Trades per day | up to 3 |
| Deadline | 200 trading days. **A modelling input, not an account rule.** Swept below |
| Risk base | current equity, recomputed each trade |
| Paths | 20,000 per cell |

The two phases run as independent accounts. Each starts at its opening balance with the maximum
limit re-based to it. Both must pass, so every figure below is the product of two phase
probabilities.

The two measured inputs come from `research.mae`, built by `harness/mae.sql` and written up in
`adverse-excursion-2026-08-07.md`. On a losing gold trade the equity trough runs to a median of 1.09
stops, a p95 of 1.49 and a worst of 4.05. On a winning gold trade it runs to a median of 0.28 and a
p95 of 0.87.

---

## The result

Two models. The first treats every loss as exactly one stop, which is what a **balance-triggered**
account sees. The second checks both limits at the **equity trough** and samples the measured draw
distributions. The second is what this account does.

### Balance-triggered, the wrong model, shown for comparison

| risk per trade | 40% win rate | 45% | 50% | **worst** |
|---|---|---|---|---|
| 0.25% | 64.5% | 99.8% | 100.0% | 64.5% |
| 0.33% | 73.6% | 99.9% | 100.0% | 73.6% |
| 0.50% | 73.3% | 98.7% | 99.9% | 73.3% |
| 0.75% | 63.2% | 93.4% | 99.3% | 63.2% |
| 1.00% | 56.6% | 87.1% | 97.3% | 56.6% |
| 1.50% | 48.6% | 75.3% | 90.1% | 48.6% |
| 2.50% | 41.6% | 60.8% | 76.2% | 41.6% |

### Equity-triggered on touch, the real account

| risk per trade | 40% win rate | 45% | 50% | **worst** |
|---|---|---|---|---|
| 0.25% | 64.5% | 99.8% | 100.0% | 64.5% |
| **0.33%** | 73.5% | 99.8% | 100.0% | **73.5%** |
| **0.50%** | 72.8% | 98.6% | 99.9% | **72.8%** |
| 0.75% | 61.5% | 93.0% | 99.2% | 61.5% |
| 1.00% | 53.8% | 84.5% | 95.8% | 53.8% |
| 1.50% | 40.0% | 63.5% | 80.9% | 40.0% |
| 2.50% | 17.5% | 27.0% | 37.6% | 17.5% |

---

## Four findings

### 1. The equity trigger is a size-dependent penalty

Compare the two tables row by row.

| risk per trade | cost of the equity trigger |
|---|---|
| 0.25% | 0.0 points |
| 0.50% | 0.5 points |
| 1.00% | 2.8 points |
| 1.50% | 8.6 points |
| 2.50% | **24.1 points** |

**A check on equity rather than on closed trades is almost free at small size and severe at large
size.** The mechanism is not subtle. A 1.5-stop trough is a small number when one stop is half a
percent of the account. It is a fatal number when one stop is two and a half percent.

This is the strongest argument in the manual for a small size. It is also the one a trader is least
likely to reach on his own, because a profit and loss statement never shows it. **The trades that
break an account this way can be trades that won.**

### 2. The band is 0.33% to 0.50%, and it needs no win-rate estimate

At 20,000 paths the standard error on a cell near 73 percent is about 0.3 points. So 0.33 percent at
73.5 and 0.50 percent at 72.8 are not distinguishable. Everything outside that band is clearly
worse.

**A band beats a point here, because the choice then needs no win rate.** Read the worst column. It
gives the pass probability for a trader at the bottom of a plausible range. Maximising it is a
decision available on day one. It is the only column that needs no number that nobody has.

**Three independent routes reached this band.** The toy model in the operator's own source document
peaked at 0.50 percent and recommended 0.25 to 0.50. This simulation, built separately and against
different account parameters, peaks at 0.33 to 0.50. The arithmetic in
`barriers-arithmetic-2026-08-07.md` uses no simulation at all and gives 0.50 percent for twenty
losing trades of headroom.

### 3. Too small fails by running out of days, too large fails by breach

Phase 1 only, equity-triggered, showing how each path ended.

| risk | 40% win rate: pass / breached / ran out | 45% | 50% |
|---|---|---|---|
| 0.25% | 73.7 / 2.3 / **24.0** | 99.9 / 0.0 / 0.1 | 100.0 / 0.0 / 0.0 |
| 0.50% | 83.1 / 15.3 / 1.6 | 99.2 / 0.8 / 0.0 | 99.9 / 0.1 / 0.0 |
| 1.00% | 70.0 / 30.0 / 0.0 | 91.4 / 8.6 / 0.0 | 97.7 / 2.3 / 0.0 |
| 1.50% | 58.2 / 41.8 / 0.0 | 78.1 / 21.9 / 0.0 | 88.3 / 11.7 / 0.0 |
| 2.50% | 36.5 / **63.5** / 0.0 | 47.6 / 52.4 / 0.0 | 58.0 / 42.0 / 0.0 |

**There are two ways to fail and they pull in opposite directions.** That is why the answer is a
band and not "as small as possible". At 0.25 percent against a thin edge, almost a quarter of paths
run out of trading days before they reach the target.

The two failures do not cost the same. A path that runs out of days loses the evaluation fee. A path
that breaches loses the account, and on a funded account it loses the balance too.

### 4. The deadline is a modelling input, and below the band the answer depends on it

FundingPips 2-Step Standard sets no time limit. The 200-day deadline is the script's assumption, so
finding 3 needs a test. The worst column, at two deadlines.

| risk per trade | 200-day deadline | 1000-day deadline | **worst of the two** |
|---|---|---|---|
| 0.10% | 8.4% | 97.0% | 8.4% |
| 0.17% | 41.8% | 97.9% | 41.8% |
| 0.25% | 64.4% | 93.6% | 64.4% |
| **0.33%** | 73.4% | 86.9% | **73.4%** |
| **0.50%** | 72.4% | 74.0% | **72.4%** |

**Given unlimited time the model prefers a much smaller size.** At a 1000-day deadline the best row
is 0.17 percent, and 0.10 percent moves from 8.4 percent to 97.0. That is the model saying what an
unlimited horizon always says. With enough time and a real edge, bet as little as possible.

**The band survives the test and the sizes below it do not.** Take the worst of the two deadlines,
which is the honest reading for a trader who does not know how patient he will be. The answer is
still 0.33 to 0.50 percent. At 0.50 percent the two deadlines differ by 1.6 points, so that row
barely notices the question. At 0.10 percent they differ by 88.6 points.

**So the deadline never argues for a larger size. It only rules out a smaller one.** A trader who
sizes below the band bets that he has unlimited time and unlimited patience, and that his assumed
edge holds for years.

---

## What the operator's proposed rule scores

His rule is "exposure must not exceed 50 percent of the daily loss limit". Against a 5 percent daily
limit that is **2.50 percent per trade**, the bottom row of both tables. Worst case **17.5 percent**.

**The rule's defect is structural, not numerical.** It anchors size to the daily loss limit, so a
firm with a more generous limit makes the rule bet more. On a 3 percent limit it risks 1.5 percent.
On this 5 percent limit it risks 2.5 percent. The daily limit is a **boundary that the firm will not
let you cross**. It is not a statement about how much to bet.

The intraday mechanism inside his rule is sound and the manual keeps it. See
`barriers-arithmetic-2026-08-07.md`.

---

## Limits of this simulation, stated

- **The script assumes the win rate and the payoff.** They dominate the result and nobody measured
  either one.
- **The 40 percent floor already assumes an edge.** Breakeven at this payoff is 37.5 percent.
- **Trades are independent in the model.** Real trades cluster, and Part 9.4 measured ES and NQ
  resolving the same way 80 percent of the time. Clustering makes every figure here optimistic.
- **Three trades a day, always taken when the budget allows.** The trader manual says a day with no
  trade is the normal outcome. So the model over-trades relative to the method it serves.
- **The measured draws are gold, regular hours.** Nobody measured overnight, and it is likely worse.
- **No costs.** The model has no spread and no commission, so every figure is gross. C-057 rules
  cost at zero for calculation, and on an equity-triggered account cost debits the number that
  breaches.
- **One stop per trade, no scaling, no partial exits.** Part 8.7 and Part 8.8 describe trades that
  this model does not represent.

**Nearly every one of these limits points the same way. The real numbers are worse than the
table.** That does not change which row is best, because comparison is what the simulation is for.
It does mean that no figure here is a chance of success.
