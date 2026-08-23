# The episode near-cut is geometry rather than a magnet, and the coin flip sits at half of it (DE-6)

P0 step 2 of `tasks/signal-redesign-implementation-plan-2026-08-22.md`. Run 2026-08-23 against the
production Timescale instance. No production code changed.

DE-6 asks, from Q-LIQ.2 (D372):

> The near cut currently equals one half-hour of normal travel. Is holding time the right normalizer
> for how you trade, and should the episode layer use a tighter "near" than the marker does?

The answer to the second half is **yes**, and the fitted cut is derived below. The answer to the
first half is that holding time is the right normalizer but it is being applied to the wrong
statistic, which is what makes the current cut about twice as wide as it reads.

---

## 0. The premise the question inherits, and what the F16 doc already said about it

`docs/heatmap-architecture-decisions.md:921-924` flagged this in advance, in its own words:

> **The reliability caveat, stated rather than hidden.** `near_max_ticks = 100` was calibrated for
> clustering, not for a magnet-versus-obstacle split. Reusing it is a defensible starting point, not
> a proven boundary. The design rule below is what converts that from a permanent unknown into a
> retrospective query.

So DE-6 is not overturning a decision. It is discharging one the architecture deliberately left open
and named the instrument for. Migrations 0030, 0032 and 0033 persisted `mid_price`,
`distance_ticks` and `near_max_ticks` precisely so a stored row is re-labelable at any threshold
rather than only the one in force, and that is what made this runnable today.

One correction to the framing carried into the plan. The phrase "half-hour-travel cut" appears in
the inventory row and in the workspace plan, but **it is not in the F16 document**, which grounds
the number in clustering instead. The travel reading turns out to be empirically true anyway, and
section 2 measures it, but it was being cited to a source that does not say it.

---

## 1. What the data is

`public.liquidity_dynamics`, every row carrying a non-null `distance_ticks`, which begins
2026-08-14 when migration 0032 landed. Reach is tested against `public.minute_bars` restricted to
`source='history'`; the live writer adds nothing inside this window.

| instrument | cut in force | rows inside the cut | rows beyond | tick size |
|---|---:|---:|---:|---:|
| ESU6 | 32 | 682 | 165 | 0.25 |
| GCZ6 | 100 | 4,917 | 1,828 | 0.10 |
| NQU6 | 250 | 799 | 731 | 0.25 |

GCQ6 has no rows: it stopped trading before F16 shipped. **GCZ6 is the only product with a sample
worth a per-bucket reading**; ES and NQ carry 4 to 88 rows per bucket inside the cut and are used
here only to confirm direction.

Buckets are tenths of each product's own cut, so the three are comparable as fractions even though
their cuts differ by a factor of eight. Tenth 10 is everything beyond the cut.

---

## 2. The premise measures true, and gold lands exactly on it

Median high-low range of a 30-minute window, over the same period, windows with at least 25 bars:

| instrument | cut (ticks) | measured median 30-minute range | ratio |
|---|---:|---:|---:|
| ESU6 | 32 | 25.0 | 1.28 |
| GCZ6 | 100 | 100.0 | 1.00 |
| NQU6 | 250 | 191.5 | 1.31 |

Gold's cut is the median 30-minute range to three significant figures. The other two are within a
third of it. So "one half-hour of normal travel" is a fair description of what the number is, even
though the document that set it reasoned from clustering instead.

### 2a. This disagrees with ledger 1.4, and the reason is the finding

Ledger entry 1.4 (2026-08-13) measured this exact ratio and got ES 0.97, NQ 1.00, and gold 1.04. It
concluded that all three cuts land within 4 per cent of their own median half-hour travel.
Mine are 1.28, 1.31 and 1.00. **Entry 1.4 is not wrong.** Re-running its statistic on its own window
and its own source reproduces it:

| instrument | source | window | median 30-minute range | entry 1.4 reported |
|---|---|---|---:|---:|
| ESU6 | live | 07-14 to 08-13 | 8.00 pts | 8.25 pts |
| NQU6 | live | 07-14 to 08-13 | 59.75 pts | 62.75 pts |
| GCQ6 | live | 07-14 to 08-13 | 8.70 $/oz | 9.60 pooled |
| GCZ6 | live | 07-14 to 08-13 | 10.50 $/oz | 9.60 pooled |

Gold's 9.60 sits between the two contracts because that window straddles the 2026-08-03 roll, so
1.4's gold figure pools GCQ6 and GCZ6. It happens not to have distorted its conclusion.

Two things separate the readings, and the second one matters far more than the first:

- **Source.** 1.4 used live trades; this uses history bars. On ES over the same window they read
  8.00 and 11.25. `public.trades` has permanent RTH holes, so a range built from it is built from a
  subset of the ticks and understates the true high-low travel.
- **Period, and this is the important one.** On the same source, history, the median 30-minute range
  moved between the two windows:

| instrument | 07-14 to 08-13 | 08-14 to 08-23 | change |
|---|---:|---:|---:|
| ESU6 | 11.25 | 6.25 | -44% |
| NQU6 | 76.00 | 47.88 | -37% |
| GCZ6 | 9.20 | 10.00 | +9% |

**Realised volatility on the two index products fell by roughly 40 per cent in six weeks while
gold's rose slightly.** That is the whole of the disagreement, and it is why gold's ratio still
agrees with 1.4 and the other two no longer do. The cut did not move; the market did.

The consequence for what P2 ships is in section 7, and it is the single most actionable thing in
this document: **a near cut expressed as a fixed number of ticks is perishable.** ES's cut was
0.71 times its median half-hour travel in July and is 1.28 times it today, without a line of
config changing.

**And that is exactly where the error enters.** A range is a round trip: it is the high minus the
low, so it counts movement in both directions. Reaching a level requires a **one-sided excursion**
from the mid in one particular direction. For a driftless walk the range over a window is about
twice the typical one-sided move, so a cut set at the median range sits at roughly **twice** the
distance at which reaching it is a coin flip. Sections 3 and 5 measure that factor rather than
assuming it.

---

## 3. Reach decays from the first tenth, and coverage is not the reason

Whether price touched `price_level` within 30 minutes, by tenth of the cut. `reach_all` is every
row; `reach_fullcov` keeps only rows whose forward window carries at least 28 of 30 minute bars, so
a missing bar cannot score as a miss.

| instrument | tenth | n | reach 30m | n full cov. | reach full cov. | avg bars |
|---|---:|---:|---:|---:|---:|---:|
| ESU6 | 0 | 249 | 96.4 | 173 | 96.5 | 26.6 |
| ESU6 | 1 | 168 | 79.2 | 119 | 76.5 | 26.6 |
| ESU6 | 2 | 41 | 65.9 | 29 | 62.1 | 26.6 |
| ESU6 | 3 | 79 | 50.6 | 60 | 51.7 | 27.2 |
| ESU6 | 4 | 31 | 41.9 | 23 | 39.1 | 27.0 |
| ESU6 | 5 | 49 | 26.5 | 35 | 22.9 | 26.7 |
| ESU6 | 6 | 29 | 34.5 | 19 | 26.3 | 26.4 |
| ESU6 | 7 | 14 | 7.1 | 6 | 16.7 | 24.2 |
| ESU6 | 8 | 18 | 11.1 | 15 | 13.3 | 27.7 |
| ESU6 | 9 | 4 | 0.0 | 2 | 0.0 | 24.3 |
| ESU6 | beyond | 165 | 0.0 | 132 | 0.0 | 27.6 |
| GCZ6 | 0 | 832 | 89.3 | 825 | 89.6 | 29.8 |
| GCZ6 | 1 | 623 | 80.6 | 618 | 80.7 | 29.9 |
| GCZ6 | 2 | 471 | 69.6 | 470 | 69.6 | 30.0 |
| GCZ6 | 3 | 302 | 63.6 | 302 | 63.6 | 30.0 |
| GCZ6 | 4 | 258 | 57.4 | 258 | 57.4 | 30.0 |
| GCZ6 | 5 | 461 | 40.1 | 461 | 40.1 | 30.0 |
| GCZ6 | 6 | 1,149 | 29.2 | 1,147 | 29.3 | 30.0 |
| GCZ6 | 7 | 521 | 22.6 | 521 | 22.6 | 30.0 |
| GCZ6 | 8 | 176 | 25.0 | 176 | 25.0 | 30.0 |
| GCZ6 | 9 | 124 | 26.6 | 124 | 26.6 | 30.0 |
| GCZ6 | beyond | 1,828 | 3.1 | 1,803 | 3.1 | 29.7 |
| NQU6 | 0 | 213 | 89.7 | 202 | 89.1 | 29.4 |
| NQU6 | 1 | 139 | 76.3 | 131 | 76.3 | 29.3 |
| NQU6 | 2 | 82 | 59.3 | 72 | 62.5 | 28.6 |
| NQU6 | 3 | 88 | 31.8 | 74 | 36.5 | 27.5 |
| NQU6 | 4 | 66 | 34.8 | 59 | 37.3 | 28.9 |
| NQU6 | 5 | 63 | 25.4 | 56 | 26.8 | 28.6 |
| NQU6 | 6 | 52 | 21.2 | 52 | 21.2 | 30.0 |
| NQU6 | 7 | 35 | 22.9 | 32 | 25.0 | 28.9 |
| NQU6 | 8 | 38 | 15.8 | 35 | 17.1 | 29.3 |
| NQU6 | 9 | 23 | 8.7 | 21 | 9.5 | 29.4 |
| NQU6 | beyond | 731 | 1.8 | 710 | 1.8 | 29.7 |

**Gold moves by 0.0 to 0.3 points under the coverage restriction and averages 30.0 of 30 bars**, so
the curve is not an artefact of the known `public.trades` holes. ES and NQ move 1 to 4 points with
the shape unchanged.

Two readings that matter:

- **The far side of the cut is well earned.** Beyond the cut, reach is 0.0, 3.1 and 1.8 per cent.
  Whatever else is wrong, `near_max_ticks` is a real outer boundary.
- **The near side is not.** A marker sitting in the outer half of its own "near" band is reached
  within half an hour 20 to 30 per cent of the time on gold, and less on the other two. It is
  labelled near, and its stacking and pulling are treated as a testable claim about price, when
  price arrives less than a third of the time.

---

## 4. Control one: the clock, not the distance

If reach recovers at a longer horizon, then the cut is right about distance and wrong only about the
window it implies. Same rows, 30 minutes against 120:

| instrument | tenth | reach 30m | reach 120m | instrument | tenth | reach 30m | reach 120m |
|---|---:|---:|---:|---|---:|---:|---:|
| ESU6 | 0 | 96.4 | 97.6 | GCZ6 | 5 | 40.1 | 68.3 |
| ESU6 | 3 | 50.6 | 72.2 | GCZ6 | 6 | 29.2 | 60.6 |
| ESU6 | 5 | 26.5 | 55.1 | GCZ6 | 7 | 22.6 | 57.0 |
| ESU6 | 7 | 7.1 | 42.9 | GCZ6 | 9 | 26.6 | 53.2 |
| ESU6 | beyond | 0.0 | 4.8 | GCZ6 | beyond | 3.1 | 11.1 |
| NQU6 | 3 | 31.8 | 69.3 | NQU6 | 6 | 21.2 | 48.1 |
| NQU6 | 5 | 25.4 | 50.8 | NQU6 | beyond | 1.8 | 7.1 |

Full table in section 8.

**The control fires.** At two hours the outer half of the cut recovers to roughly 50 to 60 per cent
on all three products, while the beyond-cut bucket stays at 5 to 11 per cent. So the outer band is
reachable; it is simply not reachable in thirty minutes. **The cut is a two-hour boundary being
described and consumed as a half-hour one.**

---

## 5. Control two: the mirror, which is the one that decides it

The question the reach curve cannot answer on its own is whether a **marker** is reached more often
than any other price would be at the same distance. For each row, reflect the level through the mid
(`2 * mid_price - price_level`) and test the identical 30-minute window. Same instant, same
distance, same product, same volatility regime, same session, and no marker there.

| instrument | tenth | n | reach marker | reach mirror | excess |
|---|---:|---:|---:|---:|---:|
| GCZ6 | 0 | 832 | 89.3 | 89.4 | -0.1 |
| GCZ6 | 1 | 623 | 80.6 | 78.5 | +2.1 |
| GCZ6 | 2 | 471 | 69.6 | 72.0 | -2.3 |
| GCZ6 | 3 | 302 | 63.6 | 57.0 | +6.6 |
| GCZ6 | 4 | 258 | 57.4 | 51.9 | +5.4 |
| GCZ6 | 5 | 461 | 40.1 | 40.8 | -0.7 |
| GCZ6 | 6 | 1,149 | 29.2 | 27.7 | +1.6 |
| GCZ6 | 7 | 521 | 22.6 | 26.3 | -3.6 |
| GCZ6 | 8 | 176 | 25.0 | 21.0 | +4.0 |
| GCZ6 | 9 | 124 | 26.6 | 20.2 | +6.5 |
| GCZ6 | beyond | 1,828 | 3.1 | 3.7 | -0.6 |

Size-weighted excess across the inside of the cut: **gold +0.95 points on 4,917 rows**, the S&P
-0.88 on 682, the Nasdaq -6.91 on 799. Per-bucket excess on gold runs -3.6 to +6.6 with no sign
structure. ES and NQ swing between -20.5 and +12.9 on buckets of 4 to 88 rows, which is noise, and
their central tendency is if anything negative.

**A resting liquidity marker is reached no more often than an arbitrary price the same distance away
on the other side of the mid.** Whatever the near label is encoding, it is not a magnet.

---

## 6. Control three: the simulated null, so no constant is taken on faith

Section 2 argued that a range is twice a one-sided move. Rather than assert the textbook constant,
the null was simulated: 200,000 driftless Gaussian walks, 900 steps across the 30-minute window so
that intra-minute extremes are captured the way a bar's high and low capture them, total variance
fixed at 1. Script archived at section 8.

```
median range / sigma.sqrtT   1.4753
mean   range / sigma.sqrtT   1.5572     (closed form sqrt(8/pi) = 1.5958)
coin-flip distance           0.6535 sigma.sqrtT
  as a fraction of the median range     0.4429
```

Mapping each product's cut into those units through its measured median range gives a predicted
reach per tenth with no free parameters. Measured against predicted:

| tenth | GCZ6 measured | GCZ6 null | diff | ESU6 measured | ESU6 null | diff | NQU6 measured | NQU6 null | diff |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 89.3 | 92.6 | -3.3 | 96.4 | 91.0 | +5.4 | 89.7 | 90.9 | -1.2 |
| 1 | 80.6 | 81.0 | -0.4 | 79.2 | 76.2 | +3.0 | 76.3 | 75.8 | +0.5 |
| 2 | 69.6 | 69.7 | -0.1 | 65.9 | 62.3 | +3.6 | 59.3 | 61.6 | -2.3 |
| 3 | 63.6 | 59.2 | +4.4 | 50.6 | 49.5 | +1.1 | 31.8 | 48.7 | -16.9 |
| 4 | 57.4 | 49.4 | +8.0 | 41.9 | 38.4 | +3.5 | 34.8 | 37.5 | -2.7 |
| 5 | 40.1 | 40.6 | -0.5 | 26.5 | 29.0 | -2.5 | 25.4 | 28.0 | -2.6 |
| 6 | 29.2 | 32.8 | -3.6 | 34.5 | 21.2 | +13.3 | 21.2 | 20.3 | +0.9 |
| 7 | 22.6 | 26.0 | -3.4 | 7.1 | 15.1 | -8.0 | 22.9 | 14.3 | +8.6 |
| 8 | 25.0 | 20.2 | +4.8 | 11.1 | 10.4 | +0.7 | 15.8 | 9.8 | +6.0 |
| 9 | 26.6 | 15.5 | +11.1 | 0.0 | 7.0 | -7.0 | 8.7 | 6.5 | +2.2 |

**On gold the measured curve tracks a coin-flipping random walk within a few points for eight of ten
buckets, with no systematic sign.** The two controls agree with each other and were arrived at
independently: the mirror is empirical and absorbs volatility clustering, sessions, and the real
distribution of markers; the simulation is analytic and assumes none of that. Both say the same
thing.

The residual worth naming is gold's top two buckets, +4.8 and +11.1 above null on 176 and 124 rows,
where the mirror also shows +4.0 and +6.5. That is the only place in the measurement where a marker
looks like it might carry information, it is at the far edge of the band rather than near, and it is
too small a sample to call.

---

## 7. What ships, and what deliberately does not

The plan's P0.2 says: *if the query is decisive, P2 ships the fitted cut.* It is decisive on gold and
directionally confirmed on the other two, so the fitted cut ships.

**The rule, rather than three tuned numbers:**

> `episode_near_ticks = 0.44 x (median 30-minute high-low range, in ticks, for that product)`

0.44 is the simulated coin-flip fraction, 0.4429, and it is a property of a random walk rather than
of this dataset, so it does not need refitting when the sample grows. What each product needs is its
own median range.

⚠️ **That median must be computed on a rolling basis rather than frozen into the template, and
section 2a is why.** ES's median half-hour travel fell 44 per cent and the Nasdaq's 37 per cent in
the six weeks before this measurement, while gold's rose 9 per cent. A cut written as a fixed
integer silently drifts from 0.71 to 1.28 times its intended meaning as volatility breathes, which
is precisely how `near_max_ticks` came to be twice as wide as it reads. Shipping a fitted integer
here would reproduce the defect this document exists to report, one volatility cycle later.

**So the fitted quantity is the fraction, and the range under it is re-derived** from a trailing
window of stored bars, the same query as section 8, run per product on the schedule P2 chooses. The
tick values in the table below are what that rule evaluates to **today**, given as a sanity check on
the arithmetic and as the starting value, not as a constant to paste into a template.

| product | cut now | median 30m range | coin-flip distance | **fitted cut** | fraction of current | mean reach now | mean reach fitted | sample kept |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ESU6 | 32 | 25.0 | 11.1 | **11** | 0.35 | 70.2% | 81.9% | 78.7% |
| GCZ6 | 100 | 100.0 | 44.3 | **44** | 0.44 | 53.5% | 77.0% | 50.6% |
| NQU6 | 250 | 191.5 | 84.8 | **85** | 0.34 | 55.0% | 71.6% | 65.3% |

Mean reach is size-weighted across rows inside the relevant cut. The fitted column is evaluated at
the nearest tenth boundary, so it is approximate to within a bucket.

**On gold the trade is: halve the cut, keep half the rows, and take the average episode from a
53.5 per cent chance of being tested to 77 per cent.** ES and NQ keep more of their sample because
their current cuts already sit at 1.28 and 1.31 times their median range rather than 1.00.

**Three things this deliberately does not do.**

- **It does not touch `near_max_ticks`.** The marker's own cut is consumed by `clustering.py:866`,
  `tiering.py:118` and `level_reaction.py`, was calibrated for clustering, and works as an outer
  boundary. This is a second, tighter cut owned by the episode layer, which is what Q-LIQ.2 asked
  for. Changing the marker's cut would be a production behaviour change nobody requested.
- **It does not claim the episode layer is worthless.** Section 5 says a marker's *location* carries
  no reach information beyond distance. It says nothing about whether a marker's *behaviour*, the
  stacking and pulling the episode layer exists to log, carries information. That is the layer's
  whole premise and this measurement does not touch it.
- **It does not treat 50 per cent as discovered.** The coin flip is a choice about how testable each
  logged episode should be, traded against how many survive. The table above is the trade at three
  points so the choice is visible; 0.44 is the recommendation, not a measurement of where a boundary
  in the market sits. There is no such boundary, which is the finding.

**Not measured and it matters.** Reach is "did price touch the level at all", which is not the same
as "did the level do something when price arrived"; a level that is touched and sliced through is
scored identically to one that holds. The window is nine days on one product with a real sample, and
covers no roll, no CPI print, and no FOMC. ES and NQ contribute 682 and 799 rows against gold's
4,917, so their fitted cuts rest mostly on the shared random-walk constant rather than on their own
tape, and should be re-derived once the episode layer has logged for a few weeks. GCQ6 contributes
nothing at all, so nothing here is cross-checked against a second gold contract the way DE-9's
findings were. **And the nine days are a low-volatility regime for the two index products**, 40 per
cent below the preceding six weeks by section 2a's own measurement, so ES and NQ are being read at
one end of a range rather than at a typical point in it. That does not touch the mirror control or
the null fit, both of which are internally scaled to the same window, but it is the reason the tick
values in section 7 are a starting value rather than an answer.

---

## 8. Queries and scripts

Reach by tenth, with the coverage control (section 3):

```sql
WITH m AS (
  SELECT instrument, timestamp AS t, price_level, distance_ticks, near_max_ticks
  FROM public.liquidity_dynamics
  WHERE distance_ticks IS NOT NULL AND timestamp >= '2026-08-14'),
r AS (
  SELECT m.instrument, m.near_max_ticks,
         least(10, floor(10.0*m.distance_ticks/m.near_max_ticks)::int) AS tenth,
         x.nbars, x.touched
  FROM m CROSS JOIN LATERAL (
    SELECT count(*) AS nbars,
           bool_or(b.low <= m.price_level AND b.high >= m.price_level) AS touched
    FROM public.minute_bars b
    WHERE b.instrument=m.instrument AND b.source='history'
      AND b.timestamp > m.t AND b.timestamp <= m.t + interval '30 minutes') x)
SELECT instrument, near_max_ticks AS cut, tenth,
       count(*) AS n_all, round(100.0*avg(touched::int),1) AS reach_all,
       count(*) FILTER (WHERE nbars>=28) AS n_fullcov,
       round(100.0*avg(touched::int) FILTER (WHERE nbars>=28),1) AS reach_fullcov,
       round(avg(nbars),1) AS avg_bars
FROM r GROUP BY 1,2,3 ORDER BY 1,3;
```

The horizon control (section 4) is the same shape with two scalar subqueries at
`interval '30 minutes'` and `interval '120 minutes'`.

The mirror control (section 5):

```sql
WITH m AS (
  SELECT instrument, timestamp AS t, price_level, mid_price, distance_ticks, near_max_ticks
  FROM public.liquidity_dynamics
  WHERE distance_ticks IS NOT NULL AND mid_price IS NOT NULL AND timestamp >= '2026-08-14'),
r AS (
  SELECT m.instrument, m.near_max_ticks,
         least(10, floor(10.0*m.distance_ticks/m.near_max_ticks)::int) AS tenth, x.*
  FROM m CROSS JOIN LATERAL (
    SELECT bool_or(b.low <= m.price_level AND b.high >= m.price_level) AS hit_real,
           bool_or(b.low <= (2*m.mid_price - m.price_level)
               AND b.high >= (2*m.mid_price - m.price_level)) AS hit_mirror
    FROM public.minute_bars b
    WHERE b.instrument=m.instrument AND b.source='history'
      AND b.timestamp > m.t AND b.timestamp <= m.t + interval '30 minutes') x)
SELECT instrument, near_max_ticks AS cut, tenth, count(*) AS n,
       round(100.0*avg(hit_real::int),1)   AS reach_marker,
       round(100.0*avg(hit_mirror::int),1) AS reach_mirror,
       round(100.0*(avg(hit_real::int)-avg(hit_mirror::int)),1) AS excess
FROM r GROUP BY 1,2,3 ORDER BY 1,3;
```

The median 30-minute range (section 2):

```sql
WITH w AS (
  SELECT instrument, date_trunc('hour', timestamp)
         + interval '30 min' * floor(extract(minute FROM timestamp)/30) AS win,
         max(high) AS hi, min(low) AS lo, count(*) AS nb
  FROM public.minute_bars
  WHERE source='history' AND timestamp >= '2026-08-14'
    AND instrument IN ('GCZ6','ESU6','NQU6')
  GROUP BY 1,2)
SELECT instrument, count(*) AS n_windows,
       round(percentile_cont(0.5) WITHIN GROUP (ORDER BY (hi-lo)/(CASE instrument
         WHEN 'GCZ6' THEN 0.10 ELSE 0.25 END))::numeric,1) AS median_range_ticks
FROM w WHERE nb>=25 GROUP BY 1 ORDER BY 1;
```

The simulated null (section 6) is a standalone script, reproduced here because the scratchpad it ran
from is session-local:

```python
import numpy as np

RNG = np.random.default_rng(20260823)
CHUNK, NCHUNK, STEPS = 5_000, 40, 900

runmax, runmin = [], []
for _ in range(NCHUNK):
    inc = RNG.standard_normal((CHUNK, STEPS)) / np.sqrt(STEPS)
    path = np.cumsum(inc, axis=1)
    runmax.append(path.max(axis=1))
    runmin.append(path.min(axis=1))
hi = np.concatenate(runmax)
lo = np.concatenate(runmin)
med_range = float(np.median(hi - lo))

def ptouch(d):
    """One-sided barrier: the marker sits above or below the mid, not both."""
    return float((hi >= d).mean())

lo_b, hi_b = 0.0, 3.0
for _ in range(60):
    mid = (lo_b + hi_b) / 2
    lo_b, hi_b = (mid, hi_b) if ptouch(mid) > 0.5 else (lo_b, mid)
d50 = (lo_b + hi_b) / 2
print(med_range, d50, d50 / med_range)
```

**A trap worth recording, hit while writing these.** `public.minute_bars` keys its time column
`timestamp`, not `time`, the same as `public.delta_metrics`. A query written against `time` fails
with `column "time" does not exist`, which reads as a missing table rather than a renamed column.
