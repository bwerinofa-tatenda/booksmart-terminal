# What the state split on chapter 8's markers actually costs: 2026-08-08

C-092 is the governing idea of the directional sprint. The state of the market decides whether a
pattern helps you or hurts you, and the same picture means opposite things in different states.
Its register entry gives the test: score any chapter 8 marker separately by state. It also says the
test is not run, because "the state split is precisely what the existing marker tests could not
afford".

C-058 makes the same point as a prediction: split by state and the halves separate, which "23 days
cannot power".

**Neither statement carries a number. This supplies one.** It is a costing, not a measurement. No
marker is scored here and no claim changes.

---

## 1. The first cost is not days, and it blocks everything else

**There is no validated pre-entry state classifier in this project.**

chapter 8's state test is a judgement a reader makes as the session runs. Progress goes one way. Each
push goes beyond the last. Each pullback stops short of the previous push. Fade attempts fail more
than once.

A person can apply that test. Nothing measures it.

Three candidates exist and each has a stated defect.

- **Opening location against prior value.** C-087 uses it and defends it, because a trader knows it
  at 09:30. It is a proxy for the state, not the state. C-087 measured the three opening states.
  The balance proxy came out weakest of the three, at +3.1 with an interval from minus 9.1 to
  +15.4.
- **The crossing count of prior value.** C-088 offers it and refuses to attach a number to it. Its
  raw split runs 63.9, 56.9, 47.1, 39.8, 24.4 across five bins and collapses to +16.2, +5.0, +0.8,
  +0.3 against each day's own rate. C-088 records that the chance-survivor expectation was not
  computed before the output was read.
- **A path-efficiency measure**, meaning net move divided by total distance travelled. It is the
  standard trend measure and it is **hindsight**: it is only known at the close, so it cannot
  condition an entry made at 11:00.

**So the split needs a classifier built and validated before it needs a single extra session.** A
classifier that is itself unvalidated turns a two-arm test into a test of the classifier, and a
null then means nothing.

---

## 2. The power table

The daily standard deviation is back-solved from the published cluster-robust interval. C-058
reports absorption on gold at +2.6 points, with a 2SE of plus or minus 10.7 on 23 days. It reports
sweep at +2.9 with plus or minus 9.5.

| marker | published 2SE | days | implied daily standard deviation |
|---|---|---|---|
| absorption, GC | 10.7 | 23 | **25.7** |
| sweep, GC | 9.5 | 23 | **22.8** |

**Days needed to separate the two arms**, at 80 percent power and 95 percent confidence. The table
uses the absorption figure, which is the wider of the two. `D` is the difference between what the
marker does in balance and what it does in trend.

| D | even split | 35 / 65 | 25 / 75 |
|---|---|---|---|
| 10 points | 207 | 227 | 276 |
| 15 points | 92 | 101 | 122 |
| **20 points** | **52** | 57 | 69 |
| 25 points | 33 | 36 | 44 |

**Why 20 points is the row to read, stated as an assumption rather than a result.** C-092 claims the
marker reverses meaning. A marker worth trading in one state needs roughly +10 against the day
there. If it is harmful in the other state by roughly the same amount, the two arms differ by about
20. A smaller separation would not change what the manual tells a reader to do.

**The unbalanced columns matter.** If one state is only a quarter of sessions, the smaller arm sets
the cost and the requirement rises by about a third.

For context, a single arm needs 101 days in that arm to settle to plus or minus 5 points. It needs
25 days for plus or minus 10, and 11 days for plus or minus 15.

---

## 3. What exists, and how fast it grows

**The marker sample cannot be extended backwards.** `absorption_events` and `sweep_events` start
on 2026-06-08 for gold and 2026-07-20 for ES and NQ. Minute bars reach back to February. The
detectors read the live order-flow stream and the history plant does not carry it, so this sample
only ever accrues forward.

| product | absorption events | sweep events | days with events | usable days |
|---|---|---|---|---|
| GC | 470 plus 72 | 483 plus 117 | 31 | **15** |
| ES | 122 | 223 | 14 | **4** |
| NQ | 111 | 170 | 15 | **5** |

"Usable" applies the regular-hours and complete-window gates. The published study reached 23 usable
gold days under its own gate. Both figures are given below, because the answer differs by a factor
of two and neither gate is wrong.

Gold accrued its usable days over 7.1 weeks.

| gate | usable days now | rate per week | to reach 52 (D = 20) | to reach 92 (D = 15) |
|---|---|---|---|---|
| regular hours and complete window | 15 | 2.1 | 18 weeks, about **4.1 months** | 37 weeks, about 8.5 months |
| the published study's gate | 23 | 3.2 | 9 weeks, about **2.1 months** | 21 weeks, about 4.9 months |

**ES and NQ are not close.** Four and five usable days against a requirement of 52. At their
observed rate neither reaches a testable sample inside a year, and their contracts expire and are
deleted from the history plant before then.

---

## 4. The answer

**C-092 is right that the split cannot be afforded, and it is affordable sooner than "high" implies.**

- The coarsest useful version, a 20-point separation on gold absorption with an even split, needs
  **52 usable gold marker-days**. That is between **two and four months** away at the observed
  accrual rate, depending on the gate.
- A 15-point separation needs 92 days, which is **five to nine months**.
- **The classifier is the binding constraint, not the calendar.** A pre-entry state classifier
  needs a build and a validation. That work can start today, and nothing else waits on it. Without
  it, the sessions accrue and the test still cannot run.
- **Drop ES and NQ from the design.** They add two more cells that cannot answer. That is how C-058
  came to report four cells out of six that could never answer anything.

**One thing this costing does not license.** 52 days do not make the split a good test. They make
it a powered one. The pre-registration must still fix the classifier, the marker, the side, the
barrier, the horizon and the single primary criterion before the query runs. It must also compute
its chance-survivor expectation in advance. C-088 records what a reversed order costs.

---

## 5. Limits

- **The standard deviation is back-solved, not re-measured.** It comes from C-058's published
  interval and assumes plus or minus 10.7 is a 2SE, which the source table labels it as. A direct
  recomputation from `research.marker_trades` would need the matched baseline rebuilt.
- **The accrual rate is measured over 7.1 weeks of one product.** It assumes the feed stays as
  healthy as it was. The recorded tick-feed uptime on ES and NQ is 68 to 74 percent, so a slower
  rate is the likelier error.
- **The 20-point design effect is an assumption**, stated in section 2 and open to challenge. Every
  number in the table moves with the square of it.
- **An even split is assumed for the headline.** Section 2 prices the unbalanced cases and they are
  worse.

---

## Reproducing this

The event counts come from `absorption_events`, `sweep_events` and `research.marker_trades`. The
arithmetic is four lines of standard sample-size algebra and is reproduced in section 2 from the
inputs given there.
