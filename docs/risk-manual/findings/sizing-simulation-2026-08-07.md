# How much to risk per trade: a simulation

**Date:** 2026-08-07. **Script:** `harness/sizing_sim.py`. **Claims:** RM-004, RM-005, RM-006,
RM-019.

**Rebuilt the same day for 2-Step Pro.** The first version of this document ran 2-Step **Standard**
terms of 5 and 10. The manual published a band of 0.33 to 0.50 percent from it. The operator then
confirmed the plan is **2-Step Pro**, on 2026-08-07. Section 8 keeps the Standard run as a
control.

Every table below comes from one command.

```
python sizing_sim.py gc_loss.csv gc_win_mae.csv pro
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

**One thing changed about this document's job.** On Standard terms the simulation chose the number.
On Pro terms **the arithmetic chooses the number and the simulation holds a veto**. Section 6 states
where the simulation disagrees, rather than reporting agreement it does not have.

This document carries the **SIMULATED** evidence label. That label is new to this manual and it
reads as a stop sign.

---

## Setup

FundingPips 2-Step Pro. **Verify against the live dashboard before relying on it.** The firm's own
pages returned 403 and 429 to every automated read attempted for this manual.

| | |
|---|---|
| Daily loss limit | 3% of the higher of the day's opening balance and opening equity |
| Maximum loss limit | 6%, **static**, from the initial balance |
| Phase 1 target | 6% |
| Phase 2 target | 6% |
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
| 0.20% | 58.0% | 99.7% | 100.0% | 58.0% |
| 0.25% | 64.2% | 99.4% | 100.0% | 64.2% |
| 0.33% | 64.0% | 97.4% | 99.9% | 64.0% |
| 0.50% | 53.3% | 90.4% | 98.7% | 53.3% |
| 0.75% | 43.4% | 77.8% | 92.9% | 43.4% |
| 1.00% | 38.4% | 66.9% | 86.0% | 38.4% |
| 1.50% | 33.8% | 54.9% | 73.3% | 33.8% |
| 2.50% | 28.8% | 44.5% | 60.1% | 28.8% |

### Equity-triggered on touch, the real account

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

**The bold row is the rule.** RM-027 sets it from the account terms, not from this table.

---

## Five findings

### 1. The equity trigger is a size-dependent penalty, and Pro moved the cliff down

Compare the two tables row by row.

| risk per trade | cost of the equity trigger |
|---|---|
| 0.20% | 0.5 points |
| 0.25% | minus 0.6 points. **Read as zero** |
| 0.33% | 1.1 points |
| 0.50% | 2.7 points |
| 0.75% | 4.7 points |
| **1.00%** | **27.6 points** |
| 1.50% | 24.4 points |
| 2.50% | 21.8 points |

**A negative cost is not possible, so the 0.25 percent cell is noise.** The standard error on these
cells is about 0.35 points. Treat anything under half a point as zero.

**A check on equity rather than on closed trades is almost free at small size and severe at large
size.** The mechanism is not subtle. A 1.5-stop trough is a small number when one stop is a fifth of
a percent of the account. It is a fatal number when one stop is one percent.

**Halving the distance to the floor multiplied the penalty by about ten.** On Standard terms the
1.00 percent row cost 2.8 points. On Pro it costs 27.6. **The cliff sits between 0.75 and 1.00
percent**, where on Standard it sat well above 1.00. A reader carrying a Standard-era sizing habit
onto a Pro account walks straight into it.

This is the strongest argument in the manual for a small size. It is also the one a trader is least
likely to reach on his own, because a profit and loss statement never shows it. **The trades that
break an account this way can be trades that won.**

### 2. There is no band on Pro terms, and the routes no longer agree

On Standard terms three routes reached 0.33 to 0.50 percent and the manual published the band. **On
Pro terms they separate.**

| route | answer on Pro |
|---|---|
| Arithmetic, headroom over thirty | **0.200 percent** |
| This simulation, 1000-day column | 0.200 percent is the best tradeable row |
| This simulation, 200-day column | 0.25 percent, by seven points |
| The toy model in the operator's source document | 0.25 to 0.50 percent, derived on other terms |

**The manual takes the arithmetic route and section 6 says why.** The short reason is that the
arithmetic route reads your own floor and the other two do not.

### 3. Too small fails by running out of days, too large fails by breach

Phase 1 only, equity-triggered, showing how each path ended.

| risk | 40% win rate: pass / breached / ran out | 45% | 50% |
|---|---|---|---|
| **0.20%** | 75.7 / 6.7 / **17.6** | 99.8 / 0.1 / 0.1 | 100.0 / 0.0 / 0.0 |
| 0.25% | 80.4 / 11.7 / 7.9 | 99.7 / 0.3 / 0.0 | 100.0 / 0.0 / 0.0 |
| 0.50% | 70.7 / 29.3 / 0.0 | 94.3 / 5.7 / 0.0 | 99.0 / 1.0 / 0.0 |
| 1.00% | 33.2 / 66.8 / 0.0 | 48.8 / 51.2 / 0.0 | 63.4 / 36.6 / 0.0 |
| 1.50% | 30.9 / 69.1 / 0.0 | 41.1 / 58.9 / 0.0 | 52.3 / 47.7 / 0.0 |
| 2.50% | 26.8 / **73.2** / 0.0 | 33.8 / 66.2 / 0.0 | 41.9 / 58.1 / 0.0 |

**This table explains finding 2's disagreement.** Moving from 0.20 to 0.25 percent buys ten points
of timeout and pays five points of breach. The pass column shows a gain. The failure columns show a
trade.

**The two failures do not cost the same.** A path that runs out of days loses the evaluation fee. A
path that breaches loses the account, and on a funded account it loses the balance too.

**And the plan sets no deadline**, so the failure that 0.25 percent buys off cannot happen on the
real account. That removes almost the whole of its advantage.

### 4. The deadline is a modelling input, and the answer depends on it everywhere below 0.33 percent

FundingPips 2-Step Pro sets no time limit. The 200-day deadline is the script's assumption, so
finding 3 needs a test. The worst column, at two deadlines.

| risk per trade | 200-day deadline | 1000-day deadline | **worst of the two** |
|---|---|---|---|
| 0.10% | 14.0% | 97.0% | 14.0% |
| 0.17% | 48.6% | 89.1% | 48.6% |
| **0.20%** | 57.9% | **84.3%** | 57.9% |
| 0.25% | 64.9% | 75.9% | **64.9%** |
| 0.33% | 63.2% | 65.6% | 63.2% |
| 0.50% | 50.6% | 50.3% | 50.3% |

**Given unlimited time the model prefers a much smaller size.** At a 1000-day deadline the best row
is 0.10 percent, at 97.0. That is what an unlimited horizon always says. With enough time and a real
edge, bet as little as possible.

**Two sizes below 0.20 percent are not tradeable and the model cannot see it.** The broker's minimum
lot is 0.01, which is one ounce of gold. At 0.10 percent of a $25,000 account, R is $25, and on
gold's July noise floor of 10.10 points that is 0.0247 lots. It rounds to 0.02, which is a 20 percent
sizing error, and it stops working entirely a short way into a drawdown. RM-028 gives the
arithmetic.

**Say the awkward result plainly. Even the worst-of-two column prefers 0.25 percent**, at 64.9
against 57.9. The Standard-era version of this document said no tested horizon preferred a larger
fraction, and **that sentence is false on Pro terms**. Section 6 answers it.

### 5. What the operator's proposed rule scores

His rule is "exposure must not exceed 50 percent of the daily loss limit". Against a **3 percent**
daily limit that is **1.50 percent per trade**. Worst case **9.4 percent**.

**The rule's defect is structural, not numerical.** It anchors size to the daily loss limit, so a
firm with a more generous limit makes the rule bet more. On this 3 percent limit it risks 1.5
percent. On a 5 percent limit it risks 2.5 percent. The daily limit is a **boundary that the firm
will not let you cross**. It is not a statement about how much to bet.

**Pro shows the defect from the other side.** The plan halves the daily limit against Standard, so
the rule halves the bet, from 2.50 percent to 1.50 percent. **Nothing about the trader changed.**
The score moves from 17.5 to 9.4 because a tighter floor punishes a large size. The rule chose that
size for no reason connected to the floor.

The intraday mechanism inside his rule is sound and the manual keeps it. See
`barriers-arithmetic-2026-08-07.md`.

---

## 6. Why the manual does not take 0.25 percent

Findings 3 and 4 both prefer 0.25 percent over the rule at a 200-day deadline. **Three answers, and
the first settles it.**

**One. Chapter 00's ratchet rule.** A simulated number may never justify a **larger** size than the
reader already takes. It can argue him down. It may not argue him up. Every argument for 0.25
percent runs through this document, and there is no other source for one.

**Two. The deadline is not real.** RM-013 records that the plan sets no time limit. Finding 3 shows
that 0.25 percent's advantage is almost entirely bought-off timeout, which is a failure mode the
real account does not have.

**Three. The arithmetic route is the better instrument.** Headroom over thirty reads the reader's
actual distance from his actual floor and shrinks as that distance shrinks. This simulation runs a
constant fraction. **Nobody simulated a moving fraction at all**, so no cell in any table above
describes the rule the manual actually gives.

**State the cost of that decision.** Give the reader a 40 percent win rate, a 1.67R payoff and a
hard 200-day deadline. The manual's rule then costs him about seven points against 0.25 percent.
Nobody measured three of those four inputs, and the fourth is false.

---

## 7. Limits of this simulation, stated

- **The script assumes the win rate and the payoff.** They dominate the result and nobody measured
  either one.
- **The 40 percent floor already assumes an edge.** Breakeven at this payoff is 37.5 percent.
- **The script runs a constant fraction.** The manual's rule is not constant. No table here scores
  the rule the reader is given.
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
- **The model has no broker minimum lot.** That is why finding 4 needs RM-028 bolted on to it.
- **One random generator serves every table in sequence.** Adding a risk row moves later tables by
  about 0.3 points, so a figure here reproduces exactly only against this version of the script.
  The register carries this as an open item.

**Nearly every one of these limits points the same way. The real numbers are worse than the
table.** That does not change which row is best, because comparison is what the simulation is for.
It does mean that no figure here is a chance of success.

---

## 8. The Standard control

The script keeps 2-Step Standard selectable, because the manual's superseded band was derived on it
and the register still cites that derivation.

```
python sizing_sim.py gc_loss.csv gc_win_mae.csv standard
```

Equity-triggered, worst column, at a 200-day deadline.

| risk per trade | Standard, 5 and 10 | Pro, 3 and 6 |
|---|---|---|
| 0.20% | 53.1% | 57.5% |
| 0.25% | 64.7% | 64.8% |
| 0.33% | 73.3% | 62.9% |
| 0.50% | 72.3% | 50.6% |
| 1.00% | 54.0% | 10.8% |
| 2.50% | 17.5% | 7.0% |

**The control reproduces the originally published Standard figures to within about half a point.**
The published numbers were 73.5 and 72.8 at 0.33 and 0.50 percent. The small difference is the
shared-generator artefact in section 7, not a change of result.

**Read the two columns as one finding.** Below about 0.25 percent Pro scores **better** than
Standard, because a 6 percent target is easier to reach than 8 and 5. Above it Pro scores far worse,
because the floor is half as far away. **The tighter plan does not punish a small size. It punishes
a large one, hard.**
