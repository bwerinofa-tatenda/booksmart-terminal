# Chapter 2. One unit for every vehicle

You will trade gold in at least two forms. A contract for difference now, and futures later. This
chapter makes them the same thing, so that you learn nothing twice.

---

## 2.1 R is the unit

**R is the money you lose if a trade reaches its stop.** One R. That is the whole definition.

R is not a number of points, and it is not a number of lots. Those change every month. R is an
amount of money, and you decide it once a day.

Every rule in this manual uses R.

- Chapter 04 sets R at 0.200 percent of your equity on a fresh account.
- Chapter 05 sets your day at 3R.
- Chapter 07 shrinks R automatically as the account falls, and holds it still as the account grows.

These rules do not change when the market changes. They do not change when you change product. They
do not change when you move to a futures contract. Only the arithmetic between R and your lot size
changes, and section 2.4 does that arithmetic.

**Three units, and each has one job.**

| unit | what it measures | where it appears |
|---|---|---|
| **point** | price | the stop, the target, the noise floor |
| **lot** | size | your order ticket |
| **R** | risk | every rule in this manual |

The pip appears once, in the next section, so that you can read a broker's ticket. After that this
manual does not use it.

---

## 2.2 One gold lot is one gold contract

This is a contract specification. It is not an inference from any measurement, and you can check it
against the published documents.

> **One XAUUSD lot is 100 ounces.**
> **One GC futures contract is 100 ounces.**
> **One pip, at ten cents an ounce, is one GC tick.**

So the two instruments are the same quantity of gold, priced the same way.

**A point is one dollar an ounce, which is ten pips, which is one hundred dollars per lot.**

The operator's own worked example checks against this. Take 0.30 lots, a 120-pip stop, and ten cents
a pip per ounce. That is 0.30 times 100 ounces times 120 pips times $0.10, which is $360.

---

## 2.3 So the trader manual carries across without conversion

This matters more than it looks.

The trader manual measured gold in points, on futures data. The noise floors in Part 8.3, the hourly
figures in Part 3.3, the excursion figures in chapter 04 of this manual. The research measured all
of it on GC.

A lot and a contract are the same 100 ounces. So **every one of those numbers applies to your
contract for difference.** No conversion, and no loss of accuracy.

Nothing you learned about gold stops being true because the ticket says XAUUSD.

There is one thing that does not carry, and section 2.5 covers it.

---

## 2.4 From R to lots, and the wall you will hit later

The arithmetic has three steps.

1. **R in money.** On a fresh account, your equity times 0.200 percent. Chapter 07 gives the full
   rule, which is smaller than this in a drawdown.
2. **The stop in points.** Read it from the current noise floor. Chapter 03 says where.
3. **Lots.** R divided by the stop in points, divided by 100.

The last division is by 100 because one point moves one lot by $100.

**Worked, on a $25,000 account, using gold's July noise floor of 10.10 points.**

R is $50.00. The stop is 10.10 points, so one lot risks $1,010. That gives **0.0495 lots**.

On a contract for difference this works, but only just. Most brokers accept 0.01 lots, so you can
size to about a fifth of the correct answer. **Round down to 0.04.** Chapter 04 section 4.7 explains
why the rounding always goes down, and where this granularity becomes a wall of its own.

**On futures it is a wall.**

0.0495 lots is 4.95 ounces of gold. Compare that with what the exchange sells.

| instrument | size | what you would need |
|---|---|---|
| GC | 100 ounces | 0.05 contracts. **Not available** |
| MGC | 10 ounces | 0.50 contracts. **Not available** |

**At the correct size, a $25,000 account cannot trade gold futures at all.** Not even the micro. One
micro contract is about twice your whole R, and one full contract is about twenty times it.

This is not an argument against futures. It is an argument about account size. Part 9.1 of the
trader manual already gives the rule: **if the correct size is less than one contract, there is no
trade.** That rule almost never binds on a contract for difference. On futures it binds immediately.

**So the order is not an accident.** Contracts for difference first, because they let you trade the
correct size on a small account. Futures later, when the account is large enough that one micro is a
fraction of R rather than a multiple of it.

**Here is roughly where that point is, and it is a long way off.** One micro gold contract is 10
ounces. At gold's July floor of 10.10 points, ten ounces risks $101 on one stop. For that to be one
R rather than more, R has to reach $101, and R is a fifth of a percent of equity. **That needs about
$50,500 of equity.** At March's wider floor of 25.60 points it needs about $128,000.

**Neither figure is a target and nobody measured either one.** The floor moves month to month, which
is chapter 03's whole argument. Recompute it when the question becomes live.

---

## 2.5 Cost, which does not carry across cleanly

The trader manual rules trading costs at **zero** for the purpose of calculation. That is an
operator ruling, and it is not a measurement. No record of your actual fills exists, so nobody can
measure slippage here, and nobody ever will be able to measure it looking backwards.

**On this account that ruling needs a caution rather than a repeat.**

The reason is chapter 01. The firm reads equity, and cost debits equity. The trader manual can treat
a cost as a rounding error. This account debits it from the exact number that breaches you.

Three costs apply to a contract for difference and none of them are in any figure in this manual.

- **The spread**, paid on entry and again on exit.
- **Commission**, if your account charges one.
- **Financing**, charged for holding a position overnight. It debits equity with no price movement
  at all. Chapter 09 covers it, and it does not apply if your account is swap-free.

**What to do about it.** Do not try to model these. Read your own contract specification, and treat
the result as making every figure in chapter 04 slightly optimistic. The direction is certain even
though the size is not.

---

## What is established and what is not

**A specification, and you can verify it from published documents:** the identity in section 2.2.
One lot is one contract is 100 ounces. One pip is one tick.

**Arithmetic:** section 2.4. The lot calculation and the futures wall follow from that identity and
from chapter 04's fraction.

**A ruling, not a measurement:** cost at zero. It is the trader manual's C-057, and section 2.5
carries it forward with a caution attached.

**Not measured, and it matters:** your actual costs. Nobody measured them, no fill record exists to
measure them from, and on this account they debit the number that ends you. **This is the largest
declared gap in either manual.**

**Withdrawn.** An earlier note in this project observed that the operator's 120-pip example stop
matched the measured noise floor closely. He confirmed that 120 was an arbitrary number chosen for a
worked example. The agreement is a coincidence, so this manual withdraws the observation. The
contract identity above holds, because it is a specification rather than an inference.
