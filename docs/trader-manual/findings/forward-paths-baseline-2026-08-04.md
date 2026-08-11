# The forward-path dataset and the random-entry baseline: 2026-08-04

**Built to answer the question the manual has never asked: where does price actually go after you get
in?** Every target in the manual was structural reasoning with no outcome measure behind it. This is
the measurement that lets targets be argued about with evidence.

---

## The dataset

`research.forward_paths` in the production database. **214,462 rows**, one per history minute bar on
ESU6, NQU6 and GCQ6, spanning 2026-02-12 to 2026-08-04.

For each anchor bar it stores the entry price (that bar's close) and, over the next 30, 60, 120 and
180 minutes: the furthest price travelled up, the furthest travelled down, and **the number of bars
actually present in that window**.

That last column is the whole reason the dataset is trustworthy. History coverage is roughly a
quarter of all trading minutes, and a forward window missing bars understates how far price
travelled. **That error runs in the direction that makes targets look easier to reach than they
are**, which is exactly the direction that would flatter every conclusion below.

**Coverage is clumped rather than uniformly thin.** About 54% of ES and NQ anchors and 51% of GC
anchors have essentially complete three-hour windows (170 of 180 bars or better), leaving 113,394
usable rows. Everything below uses only those. The threshold also excludes anchors whose window
crosses the daily exchange break or a weekend, which is correct: a three-hour horizon containing a
one-hour halt is not a three-hour trade.

Build once, read many times. Every question below is a read off this table, not a fresh search.

---

## Read 1: how far price travels from a random point

**Median** excursion, complete windows only. Each cell is `median up / median down`: the median
distance price travelled above the entry, and the median distance it travelled below it, over the
window.

> **Corrected 2026-08-05.** This line previously read "Median and 90th percentile excursion", which
> described neither axis of the table. No 90th percentile is computed anywhere in this document.
> The error mattered downstream: chapter 9.6 of the manual carried three figures (48.00, 2.7x, 3.3x)
> presented as 90th-percentile excursions, which appear in no finding and no register entry. They
> have been removed from the chapter. **Nothing on this page is a tail measurement**, and the
> distinction is load-bearing for targets, because a target is a bet on the tail and this table only
> describes the middle.

| | | 30m up / down | 60m | 120m | 180m |
|---|---|---|---|---|---|
| **ES** | RTH | 7.75 / 7.75 | 10.50 / 11.25 | 14.00 / 17.50 | **15.25 / 21.50** |
| | outside | 3.75 / 4.00 | 5.50 / 5.75 | 8.25 / 8.75 | 11.00 / 11.25 |
| **GC** | RTH | 5.50 / 6.20 | 7.70 / 8.80 | 9.90 / 12.50 | **10.80 / 15.70** |
| | outside | 4.70 / 5.20 | 6.70 / 7.60 | 9.50 / 11.50 | 11.70 / 14.80 |
| **NQ** | RTH | 48.75 / 55.50 | 66.25 / 82.00 | 86.25 / 113.25 | **99.00 / 139.25** |
| | outside | 26.25 / 28.75 | 38.00 / 43.50 | 59.00 / 67.00 | 75.00 / 85.50 |

**Price travels further down than up, on all three products, and the gap widens with horizon.** At
three hours in RTH the downside excursion is 41% larger on ES, 45% larger on GC and 41% larger on NQ.
Overnight the two are nearly symmetric; the asymmetry is a regular-hours phenomenon.

### The control, which overturned the obvious explanation

The obvious explanation is that the sample fell, so downside excursions are larger. **It is wrong.**

| | price change over the sample |
|---|---|
| ES | **+8.2%** |
| NQ | **+13.6%** |
| GC | −22.6% |

Two of the three products **rose substantially** and still show larger downside excursions. The
asymmetry runs *against* the drift on ES and NQ, which makes it stronger evidence rather than weaker.

The remaining explanation is the well-documented tendency for markets to fall faster than they rise:
advances grind, declines are sharp. A sharp decline reaches a given distance quickly; a slow advance
of the same eventual size does not. Our data reproduces that. **This is one six-month sample and one
volatility regime**, so treat the mechanism as confirmed-consistent rather than established.

---

## Read 2: the random-entry baseline, and it is the important one

The question chapter 9 needs: **with the stop where chapter 10 says it belongs, what does an entry with no
edge achieve?**

Stop and first target both set at the measured 30-minute regular-hours noise floor (ES 17.75, GC
11.80, NQ 119.50). Long side, regular hours, three-hour limit. **Resolved by which barrier price
touched first**, not by which excursion was larger, because excursion size alone cannot tell you the
order and 17 to 19% of cases had touched both.

| | wins (+1R first) | loses (−1R first) | still open at 3h |
|---|---|---|---|
| **ES** | 35.3% | 48.7% | 16.0% |
| **GC** | 38.7% | 51.0% | 10.3% |
| **NQ** | 32.3% | 48.7% | 19.0% |

Among trades that resolved, the long win rate is **42.0% on ES, 43.1% on GC, 39.9% on NQ.**

**At 1R, breakeven requires 50%.** A random entry with a correctly-sized stop is meaningfully
negative, which is what a null should look like. The value of the number is that it is the bar.

### What this sets for chapter 9

**Any scenario in chapter 8 must beat roughly 40 to 43% at 1R before it is worth risking money on**, and
must beat it by enough to also cover costs, which have never been measured. A scenario that "works"
at 45% is not a finding.

**The median three-hour favourable excursion is smaller than the minimum defensible stop** on all
three products: ES 15.25 against 17.75, GC 10.80 against 11.80, NQ 99.00 against 119.50. So the
typical random entry never reaches 1R at all. Reaching it is the exception, not the rule, and that is
the arithmetic reason a wider stop makes the target problem harder rather than easier.

**Wider stops do not obviously fix it.** The asymmetry means a symmetric barrier is biased against
long positions regardless of where the barrier sits.

---

## What this is NOT, and the discipline matters here

The mirror of the table above is that a **short** entry would win 48.7% of races on ES against 35.3%
lost. That looks like a discovered edge. **It is not being reported as one, and it should not be
traded on.** Four reasons, any one sufficient:

1. **A barrier race is not a profit and loss statement.** Between 10 and 19% of cases were still open
   at three hours with the result unknown, and in a market that rose 8 to 14% those open positions
   were on average moving against shorts.
2. **ES rose 8.2% while its "short wins" rate was 48.7%.** Those two facts sit badly together, and
   until that is reconciled the number is not understood, only observed.
3. **Effective sample size is far smaller than it looks.** Anchors are every minute against three-hour
   windows, so they overlap roughly 24 times over. Across about 120 regular-hours days there are
   only around **260 genuinely independent three-hour episodes**, not 9,243. And ES and NQ are
   near-duplicate tapes, so three products is closer to two observations.
4. **No costs are modelled.** Commission and worse-than-quoted fills come off every one of these
   trades, and slippage has never been measured on these products.

The honest output is the **baseline**, not a strategy. Anything else here is a hypothesis that needs
its own pre-registered study.

---

## What is now unblocked and what is still open

**Unblocked.** chapter 9 can be written. It has a floor from the earlier noise-band work, a measured
null to compare against, and evidence that the target problem is genuinely hard rather than merely
unmeasured.

**Still open, in order of value:**

1. **Do any of the chapter 8 scenarios beat the baseline?** It is the question the whole manual turns
   on. **It is not one join away, and an earlier version of this section said it was.** There is no
   signals table in the database, so the scenarios as written cannot be tested directly. What can be
   tested is the markers underneath them: `absorption_events` (655 rows) and `sweep_events` (784),
   joined to this table by timestamp. **Only gold carries enough of either to detect a moderate
   effect**: roughly 470 and 483 events against 91–178 on ES and NQ. The pre-registration is in
   `marker-test-PREREGISTRATION-2026-08-04.md` and states the power limit before the result: on ES
   and NQ, **a null means unmeasured, not absent.**
2. **What does a 2R target do to the win rate?** Breakeven at 2R needs only 33%. The first-touch run
   above was done at 1R only, and the 2R figures available so far are not order-resolved, so they are
   deliberately not quoted here.
3. **Does partial profit at 1R with a runner beat all-out at 1R?** A read off this table once 2 is done.
4. **The overnight continuation question.** This table can answer it directly: excursion from anchors
   in the final overnight hours, split by whether the New York session then went with or against.
5. **Costs.** Every conclusion above is gross.

---

## Reproducing this

The table persists as `research.forward_paths` in a dedicated `research` schema, separate from the
application's own tables and safe to drop and rebuild. Filters used throughout: `n180 >= 170` for
complete windows, and New York hours defined as ET hour 9 through 15 inclusive.

**One operational note recorded because it affected this session.** The container stack restarted
itself mid-build, and before that the engine returned errors that a pipeline exit code would have
hidden. Neither was caused by anything run here. Any measurement taken across such an interruption
should be re-run rather than trusted.
