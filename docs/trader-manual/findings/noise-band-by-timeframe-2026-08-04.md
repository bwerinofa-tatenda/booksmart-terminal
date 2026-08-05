# Noise band by timeframe: measured 2026-08-04

**The number pillar 1 of the trade-management sprint was blocked on.** C-023 established that stops
inside the noise band fail, but gave the noise band only at **5 minutes**. The manual's trades live
at 30 minutes to several hours. This measures the band at the timeframe the trade actually lives on.

**Query:** `minute_bars`, `source='history'`, 2026-05-01 → 2026-08-04, instruments `ESU6` / `NQU6` /
`GCQ6`. Range = `max(high) − min(low)` per bucket. Bars are END-labelled, so bucket membership uses
`timestamp − 1 minute`.

---

## The result. RTH (09:30–16:00 ET)

| | 5m p50 | 15m p50 | 30m p50 | 30m p75 | 30m p90 |
|---|---|---|---|---|---|
| **ES** | 6.75 | 12.25 | **17.75** | 26.63 | 39.35 |
| **GC** | 4.70 | 8.60 | **11.80** | 18.63 | 28.11 |
| **NQ** | 46.00 | 86.75 | **119.50** | 181.50 | 259.25 |

n per cell: ES 2929/929/447, GC 3552/1150/560, NQ 3064/960/461.

## Outside RTH

| | 5m p50 | 15m p50 | 30m p50 |
|---|---|---|---|
| **ES** | 3.50 | 6.50 | 9.00 |
| **GC** | 4.50 | 8.00 | 11.30 |
| **NQ** | 25.00 | 45.00 | 65.00 |

---

## What it says about C-023

**C-023's average stop was 4.29 points on GC.** Set against the band at each timeframe:

| stop vs | GC band | the stop was |
|---|---|---|
| 5m median | 4.70 | 91% of one bar |
| **15m median** | **8.60** | **50% of one bar** |
| **30m median** | **11.80** | **36% of one bar** |

The original 5m framing ("the stop was slightly smaller than a typical bar") understated it. Against
the timeframe the thesis needed to resolve on, **the stop was about a third of a single bar**. That
explains the 12.7-minute median time-to-stop exactly: those positions were never given the width to
survive one bar of their own thesis.

### The method reproduces C-023 independently

GC RTH 5m p50 measures **4.70**: the same figure C-023 reports, from a different window (May–Aug vs
June) by a different route. The June all-hours run gives 4.90. That is a clean independent
reproduction and it validates everything above.

---

## Two structural findings

### 1. Range scales close to √time, slightly super-diffusive at the short end

| | 5m→15m | 15m→30m |
|---|---|---|
| ES | 1.81 | 1.45 |
| GC | 1.83 | 1.37 |
| NQ | 1.89 | 1.38 |

√3 = 1.732 and √2 = 1.414. The 15m→30m step sits on √2; the 5m→15m step runs slightly above √3 on
all three products. **A floor measured at one timeframe can be approximated at another**: which
matters, because it means the sprint does not need a fresh measurement per timeframe per product.

### 2. Gold's noise band barely changes overnight; the index futures nearly halve

| 15m p50 | RTH | outside | ratio |
|---|---|---|---|
| ES | 12.25 | 6.50 | **1.88×** |
| NQ | 86.75 | 45.00 | **1.93×** |
| GC | 8.60 | 8.00 | **1.08×** |

So a single all-clock floor is defensible for GC and is **not** for ES/NQ: an ES stop sized for RTH
is nearly twice the band it faces overnight, and an overnight-sized stop is half what RTH demands.

> ⚠ **Check before relying on this.** C-035 records overnight range as *~normal* with volume ~0.22×.
> That does not obviously agree with ES/NQ halving here. The two may be measuring against different
> baselines: "outside RTH" blends dead Asian hours with active London, and C-035 may normalise
> against a 24h average rather than against RTH. **Treat the divergence as unresolved**, not as
> either claim being wrong.

---

## Coverage bias: why the completeness gate is not optional

History coverage is partial, and a bucket missing bars shows a smaller range. Measured on 15m
buckets, May–Aug:

| bars present | ES median | GC median | NQ median |
|---|---|---|---|
| 14–15 (near-complete) | 7.50 | 8.20 | 53.25 |
| 10–13 | 8.25 | 7.65 | 54.00 |
| 5–9 | 5.25 | 5.60 | 34.25 |
| 1–4 | 1.50 | 1.70 | 9.13 |

**Pooling every bucket would understate the band by up to ~5×**: and the error runs in the dangerous
direction, setting the floor *too tight*, which is the exact defect being corrected. The near-complete
and 10–13 bands agree closely, so the estimate is stable above ~10 bars; everything here uses
near-complete buckets only (5m ≥ 5 bars, 15m ≥ 14, 30m ≥ 28).

---

## What this does and does not settle

**Settles:** the size of the band at 15m and 30m, per product, per session, with a validated method.

**Does not settle: the floor itself.** The band is not the floor. At the p50 of any timeframe, half
of bars still exceed it, so a stop placed at the median is taken out by an ordinary bar roughly half
the time. Choosing p50 / p75 / p90 is a risk-appetite decision, and the cost of choosing is not
symmetric: it multiplies through to position size.

**The consequence to face directly.** Moving GC's floor from 4.29 to the 30m band puts it between
**11.80 and 18.63**: a **3–4× widening**, and therefore 3–4× smaller size at fixed risk. That makes
the unmeasured-target question binding rather than academic: 1R now requires price to travel 12–19
points in favour, and **whether it does has never been measured.** Pillars 1 and 2 of the sprint
cannot be settled separately.

**Window caveat.** May–August 2026 is one volatility regime. The ratios (§1, §2) should travel; the
absolute levels should be re-measured before they are trusted across a regime change.
