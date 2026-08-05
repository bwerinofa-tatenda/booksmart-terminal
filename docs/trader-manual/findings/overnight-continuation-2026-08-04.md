# Does the overnight move carry into New York?: 2026-08-04

The operator's own observation, in his words: some moves from the close continue into the next
session, and some are reversed. This measures whether the direction of the overnight move, on its
own, tells you which.

**Answer: no. Both happen, and the overnight direction does not predict which one.**

---

## Method

Per trading day, from `minute_bars`, history only, ESU6 / NQU6 / GCQ6:

- **Overnight move** = price at 09:30 ET minus price at the previous 18:00 ET session open.
- **New York move** = price at 16:00 ET minus price at 09:30 ET.

82 usable days on ES and gold, 76 on NQ.

---

## Result

| | days | continued | **chance baseline** | correlation | 2SE on correlation |
|---|---|---|---|---|---|
| ES | 82 | 56.1% | **51.9%** | +0.067 | ±0.221 |
| GC | 82 | 39.0% | **49.3%** | −0.179 | ±0.221 |
| NQ | 76 | 52.6% | **51.6%** | +0.079 | ±0.229 |

Split into three groups by the size of the overnight move, ES runs 53.6 / 59.3 / 55.6%, gold 32.1 /
44.4 / 40.7%, NQ 57.7 / 48.0 / 52.0%. **No monotone pattern, and every band is about ±19 points wide.**
A big overnight move does not behave differently from a small one, as far as this data can tell.

---

## The chance baseline is the point, and it is not 50%

This is the part worth remembering, because the naive version of this study reaches the opposite
conclusion.

Over this period the market rose on most days. New York finished up on **59.8% of days for ES** and
**61.8% for NQ**. The overnight session was also up more often than not: 59.8%, 54.9% and 56.6%.

So "overnight up, then New York up" happens often **simply because both are usually up.** Working out
how often the two would agree by accident:

> P(both up) + P(both down) = **51.9% for ES**, 49.3% for gold, 51.6% for NQ.

Measured against 50%, ES's 56.1% looks like a six-point effect worth trading. Measured against its
actual accidental-agreement rate of 51.9%, it is four points with an error band of eleven. **Nothing.**

**Correlation is the honest statistic here** because it is unaffected by adding a constant drift to
either series. All three correlations are near zero and all three sit inside their bands.

**General rule, and it has now bitten this project twice: whenever you count how often two things
agree, compute how often they would agree by accident before you look at the answer.**

---

## What this does and does not say

**It does not say overnight moves are meaningless.** It says the crudest possible reading of them -
which way did it go: carries no information about the day ahead. Everything else about the overnight
session is untouched: where the move stopped, what level it left behind, whether price was accepted
at the new prices or rejected from them, and how much participation was behind it.

**It does not contradict the working practice** that a move made on thin overnight participation
reverses more easily than one made on heavy participation. That practice conditions on participation.
This measurement did not look at participation at all.

**Gold is the one cell worth re-testing.** It leans towards reversal by 10 points against chance with
a correlation of −0.18, and misses its band. With 82 days that is a hint, not a finding. It is also
the direction a trader would expect from a market that fell 22.6% over the sample, so drift is a live
alternative explanation even though correlation should be immune to it.

---

## Limits

**82 days is few.** Resolving a five-point effect needs several hundred.

**One period, one regime**, and a period in which two of three products rose substantially.

**Session boundaries are fixed clock times**, not event-aware. A day with an early economic release or
a holiday close is treated the same as any other.

**Whole-session moves only.** A day that ran up 40 points and gave it all back finishes flat and is
counted as flat, which throws away most of what happened.
