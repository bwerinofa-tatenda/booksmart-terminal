# The two barriers: arithmetic

**Date:** 2026-08-07. **Claims:** RM-007, RM-008, RM-009, RM-010, RM-027, RM-028, RM-030.

Everything here is arithmetic. No simulation, no measurement, no assumption about skill. It can be
checked with a calculator and it is true for any trader on these account terms.

Worked on a $25,000 FundingPips **2-Step Pro**. The **3 percent daily loss limit** recalculates each
day, from the higher of the day's opening balance and its opening equity. The **6 percent maximum
loss limit** stays fixed in dollars, from the initial balance. The MLL floor is therefore
**$23,500** and it never moves.

> **Rebuilt on 2026-08-07 for 2-Step Pro.** The first version of this document worked a 2-Step
> **Standard** account at 5 and 10, with a floor of $22,500. The operator confirmed Pro the same
> day. **Every structural result survived and only the magnitudes moved**, because both plans have
> the same shape: the maximum limit is exactly twice the daily one. Where a Standard figure is
> useful as a comparison, the text names it as Standard.

---

## 1. The daily limit stops protecting the account, and it happens early

The maximum limit is **fixed in dollars**. The daily limit is a **percentage of a falling balance**.
So as the account loses, the two barriers converge.

| balance | daily limit | headroom to the MLL | full-limit days to breach |
|---|---|---|---|
| 26,000 | 780 | 2,500 | 3.21 |
| 25,000 | 750 | 1,500 | 2.00 |
| 24,500 | 735 | 1,000 | 1.36 |
| 24,300 | 729 | 800 | 1.10 |
| **24,226.80** | **726.80** | **726.80** | **1.00. One bad day breaches** |
| 24,000 | 720 | 500 | 0.69 |

**The crossover is at $24,226.80, which is 3.09 percent below the starting balance.**

Below that balance a trader can obey the firm's daily limit exactly, to the cent, and still lose the
account on a single permitted day. **The daily limit is not a survival limit. Past the crossover it
is a limit that permits ruin.**

**Pro reaches this point sooner than Standard**, which crosses at 5.26 percent down. The crossover
is not a fixed distance. It is a property of the two limits, and a tighter plan brings it closer.

### This generalises, and the general form is easier to remember

Let the daily limit be $D$ and the maximum limit be $M$, both as fractions of the starting balance.
The crossover sits at a drawdown of $(M-D)/(1-D)$.

Expressed in units of the daily limit itself, that is $(M-D)\,/\,D(1-D)$.

**When the maximum limit is exactly twice the daily limit, this is always just over 1.** On the
3 and 6 plan it is 1.03. On the 5 and 10 plan it is 1.05.

> **On any account where the maximum loss is twice the daily loss, the firm's daily limit stops
> protecting you after one maximally bad day.**

Both FundingPips plans have that shape. So does most of the industry.

### What follows

A personal daily stop is not discipline for its own sake. **It is the only daily limit that is
actually a limit.** And it cannot be a fixed percentage, because the thing it has to protect is
shrinking. It has to be a fraction of **remaining headroom to the maximum limit**.

| balance | headroom | leaves 3 days | leaves 4 | leaves 5 |
|---|---|---|---|---|
| 25,000 | 1,500 | $500 | $375 | $300 |
| 24,500 | 1,000 | $333 | $250 | $200 |
| 24,000 | 500 | $167 | $125 | $100 |
| 23,800 | 300 | $100 | $75 | $60 |

A trader who obeys this rule cannot breach it. The firm's rule lacks that property.

---

## 2. Anchoring size to the daily limit inverts the limit's meaning

The operator's proposed rule: total exposure must not exceed 50 percent of the daily loss limit.

| daily limit | what the rule risks per trade |
|---|---|
| **3%** | **1.50% of the account** |
| 5% | 2.50% of the account |
| 8% | 4.00% of the account |

**A firm with a more generous daily limit makes this rule bet more.** That is backwards. The daily
limit describes how much the firm tolerates before it closes the account. It says nothing about how
much a trader should bet. A rule that reads it as an instruction mistakes a wall for a target.

The failure is easy to miss because the rule looks conservative. Fifty percent of a limit sounds
like a safety margin. It is a safety margin against the wrong barrier.

**The plan change is a clean demonstration of the defect.** Moving from Standard to Pro halves the
daily limit, so the rule halves the bet, from 2.50 percent to 1.50 percent. Nothing about the trader
changed. The rule moved because the firm's tolerance moved, which is the wrong input.

---

## 3. The intraday ladder is sound and it is kept

The second half of the operator's rule takes 50 percent of the **remaining** daily budget on each
subsequent trade. On a $750 daily limit:

```
  $375.00   $187.50   $93.75   $46.88   $23.44   $11.72
  cumulative:  375  562  656  703  727  738
```

**The daily limit is asymptotic. A day can never quite reach it.** That is a genuinely good property
and it survives unchanged. Only the size of the first bite is wrong.

### The ladder's cost, which must be stated in the manual

Payoff 1.67R, the operator's own worked example.

| after | account is down | next trade risks | wins needed to reach flat |
|---|---|---|---|
| 1 loss | $375 (1.50%) | $187.50 | 1.2 |
| 2 losses | $562 (2.25%) | $93.75 | **3.6** |
| 3 losses | $656 (2.62%) | $46.88 | 8.4 |
| 4 losses | $703 (2.81%) | $23.44 | 18.0 |

**The recovery column is unchanged from the Standard version of this table**, because it is a ratio
of trade sizes and both halve together.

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
| 12 | 0.50% | 16.7% |
| 15 | 0.40% | 13.3% |
| 20 | 0.30% | 10.0% |
| **30** | **0.200%** | **6.7%** |

**The last column is plan-invariant.** For a divisor of `n`, one trade is always `2/n` of the firm's
daily line. That holds on any account whose maximum limit is twice its daily one. So the share
column matches the Standard version of this table exactly, and the middle column is two thirds of
it.

**The rule becomes: each trade risks remaining MLL headroom divided by thirty, and the day stops
after three of them.**

> **Corrected 2026-08-07, before any chapter used it.** The first version of this section said
> "divided by twenty" and then "every trade after it risks half of the remaining daily budget". The
> second half carried the ladder across from the rule this document rejects, and it is incoherent
> against the firm's daily limit. **The replacement is a flat day of three trades**, which is what
> the simulation actually modelled. See RM-020.
>
> **The "divided by twenty is the ceiling" line did not survive the plan change.** It rested on the
> Standard-era band of 0.33 to 0.50 percent, and RM-004 no longer supports a ceiling above the rule.

Three properties, none of which the original rule had.

**It corrects itself.** Headroom shrinks after losses, so size shrinks with it, continuously and
without a decision. Part 9.3 asks for a deliberate step down after a drawdown and names the trigger
as the hard part. This rule makes the step down automatic and removes the trigger question.

**It scales the right way after profit.** The maximum limit is static, so banked profit permanently
increases headroom. The rule then grows size as the cushion grows. That is the risk ramp, and the
arithmetic produces it rather than the manual adding it.

> **Added 2026-08-07, corrected the same day by the council gate, then rebuilt for Pro. The ramp
> does not run upward at all.** R is the smaller of headroom over thirty and **equity over five
> hundred**.
>
> **The cap binds at exactly the initial balance**, by identity. Solve `(E - 0.94B)/30 = E/500` and
> `470E = 470B`. So the fraction never rises above 0.200 percent, and it falls below it in a
> drawdown.
>
> **The cap divisor is not a taste.** Put the floor at `(1-M)B` and the headroom divisor at `n`. The
> two halves then meet at the initial balance if and only if the cap divisor is `n/M`. That is 500
> on a 6 percent floor and 300 on a 10 percent one. **Keeping 300 on this plan would let the
> fraction climb**, from 0.200 to 0.333 percent, once the account passed 104.44 percent of the
> start. An upward ramp is the one direction the rule forbids.
>
> **Three reasons the fraction does not climb, and the first settles it.** Chapter 00's ratchet rule
> forbids a simulated number from justifying a **larger** size, and every argument for climbing runs
> through the simulation. The horizon that matches this plan, which is the one without a deadline,
> does not prefer a larger fraction. And **nobody simulated a moving fraction at all**.
>
> **One reason weakened when the plan changed and the manual prints it.** On Standard terms no
> tested horizon preferred a larger fraction. On Pro terms the 200-day column prefers 0.25 percent
> over the rule by seven points. See RM-004, RM-006 and RM-019.
>
> **The first version of this note capped at 0.50 percent** and argued that a climb into the tested
> band stayed on tested ground. That is wrong twice. It used the simulation in the forbidden
> direction, and a climb from 0.33 to 0.50 passes through 0.42 and 0.45, which are not rows.
>
> **Two facts fall out of the same formula.** Below the initial balance three trades cost exactly
> **one tenth of headroom**. So the rule needs no separate daily cap, and RM-026 was withdrawn for
> adding one. **That form is false above the initial balance**, where the day is 0.60 percent of
> equity
> instead. Run the formula downward and at the $24,226.80 crossover R is $24.23, which is **exactly
> 0.100 percent of equity**, half its starting fraction. That is the step down RM-023 prescribes.
> **On Standard the manual had to call the second half a rounding coincidence. On Pro it is exact.**

**It no longer reaches the same answer three ways, and the manual says so.** On Standard terms the
arithmetic, the simulation and the operator's toy model all landed on 0.33 to 0.50 percent. On Pro
the arithmetic gives 0.200 percent and the simulation's deadline-free column agrees. **The toy model
does not.** Its author derived it on other terms, and it reads no floor at all. Chapter 04 section
4.1 states the disagreement rather than averaging it away.

---

## 5. The two crossovers are one balance, and only on a doubling plan

Two different questions have the same answer on this account.

- **Where does the firm's daily limit stop protecting you?** At `(1-M)B/(1-D)`.
- **Where has the rule halved your size?** At `(1-M)B/(1-M/2)`.

Those are equal **if and only if `D = M/2`**.

| plan | crossover, as a fraction of B | halving balance | same? |
|---|---|---|---|
| 3 and 6, Pro | 0.969072 | 0.969072 | **yes** |
| 5 and 10, Standard | 0.947368 | 0.947368 | **yes** |
| 4 and 10, a counter-example | 0.937500 | 0.947368 | no |

**Both FundingPips plans have the doubling shape**, so the reader has one number to know rather than
two. The manual states it as an identity and gives the counter-example, so that a reader on a
different plan knows the two can separate.

---

## 6. The account cannot reach the floor by losing, and something else stops you first

Under the rule each maximally bad day costs a tenth of remaining headroom, so the drawdown decays
and never arrives.

| after | equity | down from start | headroom left |
|---|---|---|---|
| day 1 | 24,850.00 | 0.60% | 1,350.00 |
| day 5 | 24,385.74 | 2.46% | 885.74 |
| day 10 | 24,023.02 | 3.91% | 523.02 |
| day 14 | 23,843.15 | 4.63% | 343.15 |

**So the binding limit is not the floor. It is the broker's minimum lot.** At 0.01 lots, which is one
ounce of gold, a position exists only while R is at least the stop in points. R is headroom over
thirty, so the wall arrives when headroom falls below thirty stops.

| gold noise floor | R must reach | wall at equity | which is |
|---|---|---|---|
| July, 10.10 points | $10.10 | $23,803 | **4.79% down** |
| March, 25.60 points | $25.60 | $24,268 | **2.93% down** |

**This is the design working, not a defect.** The account cannot die of attrition, so something has
to stop the reader before the arithmetic becomes theoretical, and this does. **The wall is much
closer on Pro**: the same two checks arrive at 8.8 and 6.9 percent on Standard terms.

It is also the reason the manual does not follow the simulation's 1000-day column down to 0.10
percent. At that fraction the wall is already close on a fresh account.

---

## 7. A fixed stop in pips is a floating risk decision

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

At R of $50, sizing off the current floor instead gives 0.0195 lots in March and 0.0495 lots in
July. A fixed stop takes 0.0417 lots in both.

**So a fixed pip number cannot give you a size.** Size comes from the current floor, which BookSmart
measures.

---

## 8. The vehicle translation, which is a specification fact

**One XAUUSD lot is 100 ounces. One GC futures contract is 100 ounces. One pip at $0.10 per ounce is
one GC tick.**

So a 120-pip gold CFD stop is a 120-tick GC stop. Every measured figure in the trader manual
therefore transfers to CFD trading with no conversion loss. The operator's own worked example
checks. 0.30 lots times 100 ounces times 120 pips times $0.10 is $360.

This is a contract specification, not an inference from any measurement.
