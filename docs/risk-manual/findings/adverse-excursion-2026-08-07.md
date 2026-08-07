# Maximum adverse excursion, and overshoot past the stop

**Date:** 2026-08-07. **Query:** `harness/mae.sql`. **Claims:** RM-001, RM-002, RM-003.

```
docker exec -i booksmart-timescaledb-1 psql -U booksmart -d booksmart < harness/mae.sql
```

---

## Why this measurement exists

The firm closes the prop account on **equity, including floating profit and loss, on touch, at any
instant**. The account does not look at what a trade closed at. It looks at the deepest point the
trade ever showed.

The trader manual's register measures **favourable** excursion only, in C-055 and C-056. Nothing
measures the adverse side. So the number that position size depends on was not known.

---

## Method

The anchor set is identical to `research.day_base`, so the two are directly comparable.

- Front month only, through `research.front_month`.
- Regular hours, 09:30 to 16:00 ET. Anchors on a 15-minute grid.
- Barriers at the rebuilt C-053 30-minute floors. ES 15.50, GC 11.60, NQ 100.25.
- A 180-minute limit. First touch resolves. Completeness gate `n180 >= 170`.

The query measures excursion from the minute bars, over the window from entry to the resolving bar
inclusive. For a long the adverse price is the lowest low. For a short it is the highest high.

**The sanity gate passed on all three products.** Compare trade-weighted rates against
trade-weighted rates. `research.day_base` gives ES 44.01, GC 45.54 and NQ 43.96. This study gives ES
44.0, GC 45.5 and NQ 45.5. ES and GC match exactly.

**The NQ gap is explained and it is not a defect.** `research.day_base` ends on 2026-07-30 for NQ
and on 2026-08-04 for the other two. This study runs to 2026-08-04 on all three. That one extra day
carried 13 NQ resolutions, and **12 of the 13 won**. So 171 wins in 389 becomes 183 in 402, which is
45.52 percent. The whole gap is one strong trending day in the newer table.

Note the day-weighted figures, because a reader who compares against the wrong one will see a gap
that is not there. Day-weighted, the same table gives ES 47.87, GC 46.00 and NQ 50.40.

**Sample:** GC 1,379 trades over 86 days. ES 384 over 27 days. NQ 402 over 30 days. Gold carries the
study and the two index products give supporting evidence.

---

## The pre-registration, and how it did

Written into the query header before the query ran.

| Predicted | Measured | Verdict |
|---|---|---|
| Winners' MAE median 0.30 to 0.50 of the stop | **0.25 to 0.28** | Slightly better than predicted |
| Losers' overshoot median 0.05 to 0.15 | **0.065 to 0.086** | Inside the range |
| Small difference between products, as a fraction | Confirmed | Held |
| Would surprise me: winners' median above 0.7 | Did not happen | - |
| Would surprise me: losers' p95 overshoot above 0.5 | **ES reached 0.697** | One of three broke it |

---

## Result 1. A winning trade barely touches its stop, until it does

Maximum adverse excursion on trades that reached their target, in units of the stop.

| product | n | p50 | p75 | p90 | p95 | worst |
|---|---|---|---|---|---|---|
| ES | 169 | 0.258 | 0.500 | 0.742 | 0.874 | 0.968 |
| GC | 628 | 0.276 | 0.509 | 0.718 | 0.868 | 0.991 |
| NQ | 183 | 0.254 | 0.541 | 0.720 | 0.852 | 0.975 |

**The typical winner only ever draws about a quarter of its stop.** Half of all winners never go
more than a third of the way to the stop.

**But one winner in ten draws more than 0.72 of the stop, and one in twenty draws more than 0.87.**
Gold's worst winner reached 0.991, which means it came within one percent of the stop distance and
then went on to reach its target.

Construction bounds these figures below 1.0, because a first-touch winner never touched the stop.
The bound is arithmetic, not a finding. The distribution inside the bound is the finding.

**What it establishes:** a stop tightened by even a quarter would convert a large fraction of
winners into losers. At p90 of 0.72, moving the stop to three quarters of the measured floor would
turn about one winner in ten into a loss. This is the measured form of Part 9.2's rule that a stop
you tighten is worse than the stop you set.

---

## Result 2. A losing trade costs more than one stop

Overshoot **past** the stop on trades that hit the stop, in units of the stop. A value of 0.00 means
price stopped exactly at the stop level. A value of 0.50 means price traded a further half of the
stop distance beyond it.

| product | n | p50 | p75 | p90 | p95 | worst |
|---|---|---|---|---|---|---|
| ES | 215 | 0.065 | 0.145 | 0.381 | 0.697 | 1.274 |
| GC | 751 | 0.086 | 0.190 | 0.345 | 0.487 | **3.052** |
| NQ | 219 | 0.077 | 0.150 | 0.297 | 0.447 | 0.803 |

**So the equity draw of a losing trade is not one stop. At p95 it is about 1.5 stops.** Gold's worst
observed draw was 4.05 stops in total, which on an 11.60-point stop is a 47-point excursion.

**What this is, precisely.** An equity snapshot inside the resolving minute can read any price in
that bar. So the bar low **is** what the trigger can read. This is the correct number for the
equity-limit question and it is exact for that purpose.

**What this is not.** It is not slippage. A stop order triggers at the stop. It then fills at the
next available price, which in a liquid regular-hours market sits at or near the stop. Price
reaching the bar low does not mean you filled there, because price can reach it after your fill.
**Overshoot is an upper bound on slippage, not a measurement of it.**

**It does partly fill the manual's largest declared gap.** C-057 records that slippage is
permanently unmeasurable here, because no record of actual fills exists. That remains true. But the
statement "we know nothing about what happens past the stop" is no longer true. We know how far
price goes, we know it at four percentiles, and we know the worst case in a 1,379-trade sample.

---

## Result 3. The short side is the control, and it passes

Same two quantities computed on the short side, where adverse means the high rather than the low.

| product | winners' MAE p50 | p90 | losers' overshoot p50 | p95 |
|---|---|---|---|---|
| ES | 0.290 | 0.703 | 0.048 | 0.258 |
| GC | 0.284 | 0.759 | 0.086 | 0.506 |
| NQ | 0.294 | 0.688 | 0.052 | 0.295 |

Against the long side at 0.25 to 0.28 and 0.065 to 0.086, the two sides agree closely.

**This matters because it removes a competing explanation.** These are properties of how price
moves around a barrier, not properties of the direction the sample happened to travel. The sample
period fell 22.6 percent on gold, which flatters short results everywhere else in this research.
It does not flatter these.

---

## What this changes for position size

Three things, in order of size.

**1. The equity trigger is a size-dependent penalty.** Simulated with these measured draws, the
penalty is almost nothing at small size and severe at large size. At 0.50 percent risk per trade it
costs 0.5 percentage points of pass probability. At 2.50 percent it costs **24.1 percentage
points**, and it takes the operator's proposed rule from 41.6 percent to 17.5 percent. Full table in
`sizing-simulation-2026-08-07.md`.

The mechanism is not subtle. A 1.5-stop trough is a small number when one stop is 0.5 percent of the
account and a fatal one when it is 2.5 percent.

**2. Budgeting one stop per losing trade is wrong one time in twenty.** If the account must survive
its p95 loss, the equity budget per trade is about 1.5 times the stop, not 1.0.

**3. The tail is not symmetric and no plan removes it.** Gold's worst draw was 4.05 stops. No sizing
rule derived from a median survives that. Only a small enough absolute size does.

---

## Limits of this measurement, stated

- **Regular hours only.** Nobody measured overnight overshoot. C-060 measured that the size resting
  at the best price on **ES** falls by about four fifths overnight. It measured nothing on gold, so
  the extension to gold is an inference from a thinner book and not a measurement. The direction is
  not in doubt and the size of it is. **Not measured and it matters.**
- **Minute bars, so the intra-minute path is invisible.** The true trough is worse than the bar low
  only if the bar low is wrong. It cannot be better.
- **Barriers are symmetric and fixed at the C-053 floor.** A trader using a wider stop gets a
  different distribution, and this study does not say how it scales.
- **No event filter.** Scheduled releases are inside the sample. That is deliberate, because they
  are inside a trading life too, but it means the tail includes them.
- **NQ and ES carry small samples**, at 402 and 384 trades. Gold carries the study at 1,379.
- **NQ's win rate is sensitive to one day.** A single session moved it by 1.5 points, which is what
  a 402-trade sample does. Read the NQ column as direction, not as a figure.
