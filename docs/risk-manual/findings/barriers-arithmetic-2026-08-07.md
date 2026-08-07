# The two barriers: arithmetic

**Date:** 2026-08-07. **Claims:** RM-007, RM-008, RM-009, RM-010.

Everything here is arithmetic. No simulation, no measurement, no assumption about skill. It can be
checked with a calculator and it is true for any trader on these account terms.

Worked on a $25,000 FundingPips 2-Step Standard: **5 percent daily loss limit** recalculated each day
from the day's opening balance, **10 percent maximum loss limit fixed in dollars** from the initial
balance. The MLL floor is therefore $22,500 and it never moves.

---

## 1. The daily limit stops protecting the account, and it happens early

The maximum limit is **fixed in dollars**. The daily limit is a **percentage of a falling balance**.
So as the account loses, the two barriers converge.

| balance | daily limit | headroom to the MLL | full-limit days to breach |
|---|---|---|---|
| 26,000 | 1,300 | 3,500 | 2.69 |
| 25,000 | 1,250 | 2,500 | 2.00 |
| 24,000 | 1,200 | 1,500 | 1.25 |
| 23,700 | 1,185 | 1,200 | 1.01 |
| **23,500** | 1,175 | 1,000 | **0.85. One bad day breaches** |

**The crossover is at $23,684, which is 5.26 percent below the starting balance.**

Below that balance a trader can obey the firm's daily limit exactly, to the cent, and still lose the
account on a single permitted day. **The daily limit is not a survival limit. Past the crossover it
is a limit that permits ruin.**

### This generalises, and the general form is easier to remember

Let the daily limit be $D$ and the maximum limit be $M$, both as fractions of the starting balance.
The crossover sits at a drawdown of $(M-D)/(1-D)$.

Expressed in units of the daily limit itself, that is $(M-D)\,/\,D(1-D)$.

**When the maximum limit is exactly twice the daily limit, this is always just over 1.** On the
5 and 10 plan it is 1.05. On the 3 and 6 plan it is 1.03.

> **On any account where the maximum loss is twice the daily loss, the firm's daily limit stops
> protecting you after one maximally bad day.**

Both FundingPips plans have that shape. So does most of the industry.

### What follows

A personal daily stop is not discipline for its own sake. **It is the only daily limit that is
actually a limit.** And it cannot be a fixed percentage, because the thing it has to protect is
shrinking. It has to be a fraction of **remaining headroom to the maximum limit**.

| balance | headroom | leaves 3 days | leaves 4 | leaves 5 |
|---|---|---|---|---|
| 25,000 | 2,500 | $833 | $625 | $500 |
| 24,000 | 1,500 | $500 | $375 | $300 |
| 23,500 | 1,000 | $333 | $250 | $200 |
| 23,000 | 500 | $167 | $125 | $100 |

A trader who obeys this rule cannot breach it. The firm's rule lacks that property.

---

## 2. Anchoring size to the daily limit inverts the limit's meaning

The operator's proposed rule: total exposure must not exceed 50 percent of the daily loss limit.

| daily limit | what the rule risks per trade |
|---|---|
| 3% | 1.50% of the account |
| **5%** | **2.50% of the account** |
| 8% | 4.00% of the account |

**A firm with a more generous daily limit makes this rule bet more.** That is backwards. The daily
limit describes how much the firm tolerates before it closes the account. It says nothing about how
much a trader should bet. A rule that reads it as an instruction mistakes a wall for a target.

The failure is easy to miss because the rule looks conservative. Fifty percent of a limit sounds
like a safety margin. It is a safety margin against the wrong barrier.

---

## 3. The intraday ladder is sound and it is kept

The second half of the operator's rule takes 50 percent of the **remaining** daily budget on each
subsequent trade. On a $1,250 daily limit:

```
  $625.00   $312.50   $156.25   $78.12   $39.06   $19.53
  cumulative:  625  938  1094  1172  1211  1230
```

**The daily limit is asymptotic. A day can never quite reach it.** That is a genuinely good property
and it survives unchanged. Only the size of the first bite is wrong.

### The ladder's cost, which must be stated in the manual

Payoff 1.67R, the operator's own worked example.

| after | account is down | next trade risks | wins needed to reach flat |
|---|---|---|---|
| 1 loss | $625 (2.50%) | $312.50 | 1.2 |
| 2 losses | $937 (3.75%) | $156.25 | **3.6** |
| 3 losses | $1,094 (4.38%) | $78.12 | 8.4 |
| 4 losses | $1,172 (4.69%) | $39.06 | 18.0 |

The ladder is anti-martingale, which is correct for survival. The consequence is that **the day
becomes mathematically unrecoverable after about the second loss.**

That is not an argument against the ladder. It is an argument for saying so in print. A trader who
does not know it keeps trading a day that arithmetic already closed, and that chase produces the
fourth and the fifth trade.

---

## 4. The corrected rule: keep the shape, move the anchor

Anchor the first trade to the **maximum** limit, and keep the ladder for everything after it.

> **Section heading kept for the record. The ladder did not survive.** The blockquote below replaces
> it with a flat day of three trades, and the chapters implement the flat day. Section 3's heading
> "The intraday ladder is sound and it is kept" is superseded by the same blockquote.

| headroom you want, in losing trades | each trade risks | as a share of the daily limit |
|---|---|---|
| 12 | 0.83% | 16.7% |
| 15 | 0.67% | 13.3% |
| 20 | 0.50% | 10.0% |
| **30** | **0.33%** | **6.7%** |

**The rule becomes: each trade risks remaining MLL headroom divided by thirty, and the day stops
after three of them.**

> **Corrected 2026-08-07, before any chapter used it.** The first version of this section said
> "divided by twenty" and then "every trade after it risks half of the remaining daily budget". The
> second half carried the ladder across from the rule this document rejects, and it is incoherent
> against the firm's daily limit. Half of the remaining 4.5 percent is 2.25 percent, which is over
> four times the first trade. **The replacement is a flat day of three trades**, which is what the
> simulation actually modelled. See RM-020. The anchor moved from twenty losses of headroom to
> thirty for a separate reason, given in RM-004. Divided by twenty remains the ceiling.

Three properties, none of which the original rule had.

**It corrects itself.** Headroom shrinks after losses, so size shrinks with it, continuously and
without a decision. Part 9.3 asks for a deliberate step down after a drawdown and names the trigger
as the hard part. This rule makes the step down automatic and removes the trigger question.

**It scales the right way after profit.** The maximum limit is static, so banked profit permanently
increases headroom. The rule then grows size as the cushion grows. That is the risk ramp, and the
arithmetic produces it rather than the manual adding it.

> **Added 2026-08-07, then corrected the same day by the council gate. The ramp does not run
> upward at all.** R is the smaller of headroom over thirty and **equity over three hundred**.
>
> **The cap binds at exactly the initial balance**, by identity. Solve `(E - 0.9B)/30 = E/300` and
> `9E = 9B`. So the fraction never rises above 0.333 percent, and it falls below it in a drawdown.
>
> **Three reasons, and the first settles it.** Chapter 00's ratchet rule forbids a simulated number
> from justifying a **larger** size, and every argument for climbing runs through the simulation. No
> tested horizon prefers a larger fraction: 0.33 beats 0.50 at 73.4 to 72.4 over 200 days and at
> 86.9 to 74.0 over 1000. And **nobody simulated a moving fraction at all**.
>
> **The first version of this note capped at 0.50 percent** and argued that a climb into the tested
> band stayed on tested ground. That is wrong twice. It used the simulation in the forbidden
> direction, and a climb from 0.33 to 0.50 passes through 0.42 and 0.45, which are not rows.
>
> **Two facts fall out of the same formula.** Below the initial balance three trades cost exactly
> **one tenth of headroom**, so no separate daily cap is needed and RM-026 was withdrawn for adding
> one. **That form is false above the initial balance**, where the day is one percent of equity
> instead. Run the formula downward and at the 23,684.21 crossover R is 39.47, which is **0.167
> percent of equity**, half its starting fraction. That is the step down RM-023 prescribes. The
> halving is exact and the match to 0.167 is a rounding coincidence. See RM-027.

**It reaches the same band three independent ways.** Headroom divided by twenty gives 0.50 percent
and divided by thirty gives 0.33. The simulation in `sizing-simulation-2026-08-07.md` peaks at 0.33
to 0.50 percent. The toy model in the operator's own source document peaked at 0.50 percent and
recommended 0.25 to 0.50. None of the three uses the others.

---

## 5. A fixed stop in pips is a floating risk decision

Gold's median 30-minute regular-hours range, by month, from C-053. Each figure carries about
plus or minus 15 percent.

| | Mar | Apr | May | Jun | Jul |
|---|---|---|---|---|---|
| floor, points | 25.60 | 14.70 | 12.05 | 12.55 | 10.10 |
| floor, pips | 256 | 147 | 120 | 126 | 101 |
| a fixed 120-pip stop, as a share of it | **47%** | 82% | 100% | 96% | **119%** |

The same 120-pip stop was less than half a typical bar in March and more than a whole one in July.
**A stop that does not move with the floor is a different trade every month while looking like the
same one.**

At a fixed $125 risk, sizing off the current floor instead gives 0.049 lots in March and 0.124 lots
in July. A fixed stop takes 0.104 lots in both.

**So a fixed pip number cannot give you a size.** Size comes from the current floor, which BookSmart
measures.

---

## 6. The vehicle translation, which is a specification fact

**One XAUUSD lot is 100 ounces. One GC futures contract is 100 ounces. One pip at $0.10 per ounce is
one GC tick.**

So a 120-pip gold CFD stop is a 120-tick GC stop. Every measured figure in the trader manual
therefore transfers to CFD trading with no conversion loss. The operator's own worked example
checks. 0.30 lots times 100 ounces times 120 pips times $0.10 is $360.

This is a contract specification, not an inference from any measurement.
