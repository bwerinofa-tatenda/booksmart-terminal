# Calibrating the CUMULATIVE DELTA header badge, per product

**Date:** 2026-08-24. **Status:** research complete, nothing implemented, awaiting an operator ruling
on the operating point. **Requested by:** the operator, after the axis-R alignment work surfaced the
badge as the same defect class one column over.

---

## 1. What the variable is

`frontend/src/features/flow/modules/DeltaModule.tsx:19-20`. The CUMULATIVE DELTA module on the FLOW
page carries a header badge. It reads exactly one number, the **30-minute net delta** on the current
product, and turns it into one of four labels:

| condition | badge |
| --- | --- |
| no row yet | `—` |
| `window_fill_pct < 0.5` | `WARMING UP` |
| `delta >= 300` | `BUYERS PAYING` |
| `delta <= -300` | `SELLERS PAYING` |
| otherwise | `BALANCED` |

Net delta is aggressive buy volume minus aggressive sell volume over the trailing thirty minutes, in
contracts. So the badge answers one question at a glance: **is the last half hour being pushed by
buyers, by sellers, or by neither?**

The `±300` is hardcoded and **product-blind**. GC, ES, and NQ all use it. The docstring at `:3`
attributes it to a "D15 floor", but that citation does not resolve: `D15` in `docs/work-inventory.md`
is the `.gitignore` widening to `.env.prod*`, and no document in the repo carries a delta-badge
`D15`. There is no recorded decision behind the number and no evidence it was ever calibrated. It
reads as a round number.

This matters because the same panel now computes its AXIS R column from **per-product** floors
calibrated at p95, so one card holds a calibrated threshold and an uncalibrated one, three rows
apart.

---

## 2. Methodology

### 2.1 Source

`public.delta_metrics`, the table the recorder writes on every DELTA event
(`main.py:1658-1662` through `core/models.py:941`). It carries `timestamp`, `instrument`,
`timeframe`, `delta`, `buy_volume`, `sell_volume`, `trade_count`. Rows are written per DELTA
publish, not per bucket, so the population is **evaluation instants**, which is exactly what the
badge experiences: it re-renders on every event.

Seeding is suppressed at the writer (`runtime_flags.SEEDING_ACTIVE`), so there are no synthetic
replay rows in this table. That is worth stating because `public.trades` does carry synthetic
backfill rows and needs a `source='live'` filter; this table does not.

### 2.2 Window and contracts

Front months only, **2026-08-04 to 2026-08-24**, on GCZ6, ESU6, and NQU6.

The start date is set by gold's roll, not chosen for convenience. GCQ6 decays across the last week of
July (14,121 rows on 07-28, then 5,138, then 1,154, then 73) and GCZ6 takes over on 08-03 with 118
rows, reaching normal volume on 08-04. Pooling across the roll would mix a dying contract's thin
tape into gold's distribution. Twenty-one calendar days, sixteen trading days.

### 2.3 Reconstructing the window-fill gate

**The one real methodological hazard, and it had to be solved rather than noted.** The badge only
shows a verdict when `window_fill_pct >= 0.5`; below that it shows `WARMING UP`. But
`window_fill_pct` is **not persisted**—`delta_update_to_metric_rows` writes seven columns and that
is not one of them. So raw `delta_metrics` mixes windows the badge would have judged with windows it
would have refused, and the refused ones have artificially small deltas that drag every quantile
down.

`window_fill_pct` is time-coverage: the fraction of the window backed by tape, with every hole longer
than `_gap_threshold` subtracted, and for the 30m window that threshold is `max(60, 1800/48) = 60`
seconds (`indicators/delta/tracker.py:45-52`). Since a hole in the tape is also a hole in the DELTA
publish stream, the gate can be rebuilt from the row timestamps themselves: for each row, sum the
gaps longer than 60 seconds over the preceding thirty minutes, and keep the row only when that sum is
under 900 seconds.

That filter drops 18% to 23% of rows. **It barely moves the answer**, which is the result that makes
the rest of this trustworthy:

| | rows kept | median unfiltered | median filtered | %≥300 unfiltered | %≥300 filtered |
| --- | --- | --- | --- | --- | --- |
| GC | 213,987 / 260,538 | 118 | 128 | 16.6% | 18.3% |
| ES | 259,153 / 336,603 | 294 | 278 | 49.5% | 47.7% |
| NQ | 321,887 / 411,050 | 178 | 180 | 32.1% | 32.5% |

Everything below is on the **filtered** population, because that is the population the badge actually
judges.

### 2.4 The control

A distribution alone cannot say whether a threshold is set well; it can only say where it sits. So
the second measurement asks whether the label is **true**: when net delta is positive, did price
actually rise over the same thirty minutes?

One sample per instrument per minute, joined to `public.minute_bars` closes at the sample minute and
thirty minutes earlier, `source='history'` for a single consistent series. Agreement is the share of
samples where net delta and the price change carry the same sign. Zero-delta samples excluded, a flat
price counted as disagreement.

**The control's own control** is the bottom decile: if the instrument works, near-zero delta should
agree with price about half the time. It does, on all three products, which is reported in §3.2.

---

## 3. Results

### 3.1 The distribution, and where 300 falls in it

Absolute 30-minute net delta, in contracts, filled windows only:

| | n | p50 | p66.7 | p83.4 | p95 | **% of time ≥ 300** |
| --- | --- | --- | --- | --- | --- | --- |
| **GC** (GCZ6) | 213,987 | 128 | 194 | 315 | 542 | **18.3%** |
| **ES** (ESU6) | 259,153 | 278 | 479 | 986 | 1,958 | **47.7%** |
| **NQ** (NQU6) | 321,887 | 180 | 291 | 546 | 1,039 | **32.5%** |

**This is the defect, quantified.** One number, three different meanings:

- On **GC**, 300 sits near the 82nd percentile. The badge is directional less than one fifth of the
  time.
- On **ES**, 300 sits at roughly the **median**. The badge is directional almost half the time.
- On **NQ**, 300 sits near the 68th percentile.

A trader watching all three sees the same words meaning "top 18% of readings" on gold and "an
ordinary half hour" on the S&P. The badge is **2.6 times more likely to claim a direction on ES than
on GC**, and nothing about the market causes that; the threshold does.

For scale, the products differ by a factor of about 2.2 at the median (GC 128, ES 278) and about 3.6
at p95 (GC 542, ES 1,958), which is consistent with ledger 8.12.

### 3.2 The control: agreement between delta and price

Agreement by decile of absolute delta, with each decile's median size:

| Decile | GC size | GC agree | ES size | ES agree | NQ size | NQ agree |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 8 | **49.0%** | 17 | **49.5%** | 12 | **50.2%** |
| 2 | 24 | 55.0% | 55 | 56.9% | 36 | 53.2% |
| 3 | 44 | 59.7% | 96 | 62.9% | 62 | 65.7% |
| 4 | 64 | 64.1% | 141 | 64.2% | 91 | 73.2% |
| 5 | 84 | 68.4% | 194 | 65.9% | 125 | 78.0% |
| 6 | 109 | 76.3% | 260 | 71.4% | 160 | 80.6% |
| 7 | 144 | 78.9% | 361 | 63.9% | 209 | 88.3% |
| 8 | 185 | 80.8% | 503 | 65.8% | 284 | 86.9% |
| 9 | 257 | 80.2% | 851 | 66.3% | 428 | 86.0% |
| 10 | 432 | 75.2% | 1,706 | 85.6% | 828 | 84.0% |

**The bottom decile reads 49.0 / 49.5 / 50.2 percent.** That is a coin flip on all three products,
which is what a working instrument must say about a window that nets almost nothing. The control
passes, so the rest of the column is measuring something.

**The information arrives early and then stops.** Normalised to each product's own median, agreement
is already at its plateau in the first band above the median: gold 79.7% and the Nasdaq 87.5% at one
to two times typical size, neither improving materially over the next two bands. Full band table in
ledger 8.14.

**Gold's far tail may invert.** Gold's 5x-to-8x band reads 63.8% over 154 samples on 13 days, below
every band from 1x to 5x, and neither index product shows the effect. The 8x-plus band reads 0.0%,
but that is **one hour on one day** and 20 overlapping samples of a single episode; it is recorded
here only so nobody rediscovers it and believes it. Labelled *not measured and it matters*.

**Caveat bounding all of §3.2.** Consecutive samples are one minute apart on a thirty-minute window,
so they share twenty-nine thirtieths of their input. The shape of the curve is robust; the precision
of any single cell is not.

### 3.3 Candidate operating points

Five policies, each giving a per-product threshold. Frequency is measured on the full filled-window
population; agreement is measured on the price-matched subsample of §2.4.

| policy | | GC | ES | NQ |
| --- | --- | --- | --- | --- |
| **P0 flat 300** (today) | threshold | 300 | 300 | 300 |
| | directional | 18.3% | 47.7% | 32.5% |
| | agreement | 76.4% | 70.4% | 85.1% |
| **P1 hold gold's rate** | threshold | 300 | 930 | 520 |
| | directional | 18.3% | 17.8% | 17.7% |
| | agreement | 76.4% | 82.2% | 84.0% |
| **P2 the axis-R p95 floor** | threshold | 600 | 1,589 | 812 |
| | directional | 3.5% | 8.7% | 8.9% |
| | agreement | 57.0% | 92.3% | 85.4% |
| **P3 tercile (q=0.667)** | threshold | 194 | 479 | 291 |
| | directional | 33.5% | 33.4% | 33.4% |
| | agreement | **78.0%** | **73.1%** | 84.9% |
| **P4 median (q=0.50)** | threshold | 128 | 278 | 180 |
| | directional | 50.1% | 50.1% | 50.0% |
| | agreement | 78.7% | 70.4% | 86.2% |

---

## 4. Conclusions

**1. The threshold is genuinely mis-set, and not by a little.** It is near gold's 82nd percentile and
the S&P's 50th. Whatever the badge is supposed to mean, it cannot mean both.

**2. Reusing the axis-R floor is the obvious idea and it is wrong.** P2 costs nothing to build,
because `below_floor` is already on the wire from the axis-R work. But those floors are p95 by
design, so the badge would go directional 3.5% to 8.9% of the time, and on gold the agreement
*collapses* to 57.0%—barely above chance, because gold's p95 floor sits out in the tail band where
agreement inverts. A p95 gate answers "is this flow big enough to trade", which is a different
question from "which way is the last half hour leaning". **Do not wire the badge to `below_floor`.**

**3. The evidence points to the middle of the distribution, not the tail.** Two independent lines
converge on roughly 1.5x each product's own median: equalising the badge's rate across products puts
it there, and the knee of the agreement curve is there. Convergence of a distributional argument and
an outcome argument is the strongest evidence available here.

**4. P3 improves or holds agreement on all three products while equalising the rate.** That is
unusual and worth naming, because a threshold change normally trades coverage against precision.
Here it does not, because the flat 300 is badly placed on two of the three:

- **GC**: directional 18.3% → 33.5%, agreement 76.4% → **78.0%**. Nearly double the useful output
  *and* slightly more accurate, because gold's tail is where agreement decays.
- **ES**: directional 47.7% → 33.4%, agreement 70.4% → **73.1%**. Less flicker and more accurate.
- **NQ**: directional 32.5% → 33.4%, agreement 85.1% → 84.9%. Effectively unchanged, because 300
  already sits close to NQ's tercile of 291.

**5. Today's number is accidentally about right for NQ only.** NQ's tercile is 291 against the
hardcoded 300. So the badge has been correct on one of three products by coincidence.

**6. A separate finding, outside this question but measured on the way.** ES and NQ's 30m axis-R
reward floors (1,589 and 812, seeded by D262 on 2026-08-17) now sit **below** their measured p95 on
this window (1,958 and 1,039). Gold's 600 sits **above** its 542. So the p95 floors have drifted since
seeding and no longer land at p95 on any of the three. That is a re-seed question for D262's owner,
not a badge question, and nothing here depends on it.

---

## 5. Recommendations

### 5.1 The number

**Adopt P3, rounded: GC 200, ES 480, NQ 290.**

Rounding from 194 / 479 / 291 moves each rate by well under a percentage point and buys a threshold a
human can hold in their head. The rule to record alongside it is *the two-thirds quantile of absolute
30-minute net delta on the product's own front month*, so a future re-seed is a re-measurement rather
than an argument.

If the operator prefers the badge to stay an exception flag rather than a state label, **P1** is the
defensible alternative (GC 300, ES 930, NQ 520): it holds gold's current behaviour exactly and fixes
only the cross-product inconsistency. It is the smaller change and the easier one to explain. What it
gives up is that the badge stays quiet on gold, which is the complaint that started this.

**P2 and P4 are not recommended.** P2 for the reason in conclusion 2. P4 puts the badge in a
directional state half the time, which makes `BALANCED` the exception and the badge close to a
coin-flip readout of the sign of delta.

### 5.2 Where the number must live, which matters more than its value

**Do not put a per-product threshold table in the frontend.** That is precisely the defect closed
today in `axisR.ts`: a second calibrated table in TypeScript that nothing keeps in step with the
backend's, which drifted silently for eighteen days and made the terminal disagree with the signal
prompt on live data.

The shape that follows the decision already taken as D-A1 and D-A2:

1. A per-product scalar beside the existing floors in `src/booksmart/indicators/delta/reward.py`,
   configured in place by the same mechanism `configure_reward_floors` already uses, and seeded from
   `config/templates/{gc-default,es-draft,nq-draft}.yaml` so the value is per product by construction
   and not by a lookup someone has to remember to update.
2. `serialize_delta` computes the badge state and ships it on the 30m row, exactly as it now ships
   `axis_r`.
3. `DeltaModule.tsx` renders what it is given. `headerBadge` loses its comparison and keeps its four
   labels.

A scalar, not a dict: the badge reads the 30m row only, and a seven-timeframe table would be
speculative structure for a surface that has one.

### 5.3 What to do about the dangling `D15`

The docstring cites a decision that does not exist. Whichever threshold is chosen, the replacement
should carry a real `Dnnn` from `docs/work-inventory.md` and this document's path, so the next person
to ask "why this number" gets an answer instead of a dead reference.

---

## 6. Reproducing this

All measurements are one command each against the production database, from PowerShell:

```
docker compose --env-file .env.prod -p booksmart exec -T timescaledb \
  psql -U booksmart -d booksmart -c "<query>"
```

The four queries are the distribution (§3.1), the fill-gate reconstruction (§2.3), the decile
agreement table (§3.2) and the operating-point grid (§3.3). The market findings are recorded
separately in `docs/market-dynamics-ledger.md` section 8.14, which is where they belong for the
manuals; this document is the engineering decision record.
