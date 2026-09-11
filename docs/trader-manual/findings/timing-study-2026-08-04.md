# Timing study: measured results

**Date:** 2026-08-04
**Data:** `minute_bars`, `source='history'` only, live TimescaleDB.
ESU6 143 days (2026-02-12 → 08-03), NQU6 141 days, GCQ6 127 days.
**Author's note:** every number here came from a query run against our own bars. Where a result
is inconclusive it is reported as inconclusive, not rounded into a finding.

---

## 0. Controls run before believing anything

Three, all passed or usefully failed:

1. **Timezone control.** If the ET conversion is right, the CME maintenance break (17:00–18:00
   ET) must appear as a volume hole. It does: hour 17 holds 0.5% of expected bars and
   0.03–0.04% of volume on all three instruments. Clock handling verified.

2. ⚠️ **Bar-labelling control. 2026-09-11: THE CONTROL WAS RIGHT FOR THE TABLE IT READ, and the 2026-09-07 correction below is wrong about the study; the note that closes this item has the measurement.** That correction, kept as written: **THIS CONTROL IS WRONG AND WAS CORRECTED ON 2026-09-07. Bars are
   START-labelled.** What it said, kept visible because the conclusions below were computed under
   it: *"The session resumes at 18:00 ET; the first bar present is labelled 18:01, not 18:00. Bars
   are therefore end-labelled: a bar stamped `m` covers clock minute `m−1`. This shifted every
   minute-level reading by one and invalidated a first pass at the reversal test, which was
   redone."*

   **Both halves fail. The observation is false and the inference from it does not hold either.**
   Measured on `public.minute_bars`, `source='history'`, the same filter this study used:

   ```
    hhmm  | es | nq | gc          hhmm  |    dow    | bars
   -------+----+----+-----       -------+-----------+------
    16:58 | 60 | 56 | 120         16:59 | Monday    |   44
    16:59 | 64 | 60 | 124         16:59 | Friday    |   50
    17:00 |  0 |  0 |   1         17:00 | Thursday  |    1
    18:00 | 80 | 85 | 149         18:00 | Monday    |   59
    18:01 | 72 | 68 | 131         18:00 | Thursday  |   56
                                  18:00 | Sunday    |   79
   ```

   The bar labelled 18:00 is present, so the claim that the first bar after the break is 18:01 is
   simply not what the table holds. The second query is the control that settles it, because Sunday
   opens at 18:00 ET under either convention and would otherwise confound the test: 18:00 bars
   appear Monday through Thursday as well, and under end-labelling those would cover 17:59 to
   18:00, inside the maintenance break, so they could not exist. The decisive cell is the other
   one. Under end-labelling the last bar before the break is stamped 17:00, so 17:00 would be
   present on every trading day; it is absent on all of them but a single Thursday.

   **What this does and does not change.** It does not change any headline below. Confirmed twice:
   the era split across this study's own 2026-08-03 sample boundary shows the convention stable on
   both sides, so this is an error in the study rather than a change in the data; and the minute
   table further down is numerically consistent with RAW labels, so its conclusion that 09:30:00 to
   09:30:59 is the most extreme minute of the equity index day is correct and only the stated
   reason for it was wrong. At the hour-band resolution every other reading here uses, the
   difference is one minute in sixty.

   Full measurement, with two further discriminators: `docs/mech-calendar/2026-09-07/tape-calendar-effects.md`
   section 0.4. Found by the leg-3 research agent on that task and re-measured independently before
   this correction was written.

   ⚠️ **2026-09-11: the 2026-09-07 correction above is itself wrong about the study, and the control
   as first written was right for the table it read.** `public.minute_bars` changed convention
   underneath this document. Until 2026-08-20 it stored Rithmic's end-of-interval stamp verbatim, so
   a bar labelled `m` did cover minute `m-1`. Migration 0037 then rebuilt every row one minute
   earlier onto the opening edge (D303, carried into production by D306), and kept the old rows in
   `public.minute_bars_pre0037`. The 2026-09-07 measurement read the rebuilt table, where both sides
   of this study's sample boundary already carry the new labels, so its era split could not see the
   change, and "an error in the study rather than a change in the data" is false. This control's own
   test, re-run with `source='history'` and `timestamp < '2026-08-04'`:

   ```
    table               | 16:59 es/nq/gc | 17:00 es/nq/gc | 18:00 es/nq/gc | 18:01 es/nq/gc
   ---------------------+----------------+----------------+----------------+----------------
    minute_bars_pre0037 |  42 / 38 / 101 |  46 / 42 / 105 |   0 /  0 /   0 |  63 / 66 / 131
    minute_bars, today  |  46 / 42 / 105 |   0 /  0 /   0 |  63 / 66 / 131 |  55 / 49 / 113
   ```

   The archive holds a 17:00 bar and no 18:00 bar, which is what the control reported, and today's
   table holds the same counts one label earlier. **Nothing below moves.** The study shifted
   end-of-interval labels to reach clock minutes, and today's opening-edge labels already are clock
   minutes, so both readings of the minute table land on the same minutes. A query against today's
   table applies no shift; one against the archive, or against an extract taken before 2026-08-20,
   adds a minute first.

3. **Coverage control.** History bars cover only **24–45% of clock minutes, and coverage rises
   with activity** (24.1% at 00:00 ET, 45.3% at 10:00 ET). This is a backfill artefact, not an
   absence of trading. It biases any metric normalised by clock duration, so every headline
   below is normalised **per present bar** instead, and the two normalisations are compared.

**`source='live'` was excluded throughout.** Live bars carry the known ES/NQ tick-feed outages
(68–74% uptime), and outages are not uniformly distributed across the clock: including them
would manufacture the very time-of-day structure this study is testing for.

---

## 1. Where volume and movement actually concentrate

Concentration is expressed as a ratio to the instrument's own all-day average, per present bar.
`1.00` means the window is exactly average. Range = bar high − low.

### Killzone windows, graded

> **Correction 2026-08-04: the `ET` column below is a WINTER (EST) conversion.** The zones are
> fixed in UTC+2 with no DST handling, so their US Eastern position moves with the season. **Add
> one hour to every entry in this column for the summer (EDT) position**, which is where the sample
> mostly sits: NY2 is **07:40–08:30 EDT**, NY3 **08:40–09:30**, NY4 **09:50–10:20**, NY5
> **10:40–11:30**, NY6 **12:40–13:30**, NY7 **15:20–15:40**.
>
> **The grades themselves are unaffected**: they were computed on the fixed UTC/CAT windows, not
> on these labels, and the mislabel was applied afterwards. The check: NY4's 2.95× matches the
> 09:45/10:00 **EDT** buckets (2.92, 2.97), not the 08:30/09:15 EST buckets (0.64, 0.79). The
> numbers are right; the column that says where they sit was wrong.
>
> Because the sample runs Feb–Aug and is therefore mostly EDT, **these grades describe the summer
> positions.** How the same zones grade in winter has not been measured separately.

| Zone | ET *(winter/EST: add 1h for summer)* | ES vol | ES rng | NQ vol | GC vol | GC rng |
|---|---|---|---|---|---|---|
| ASIA1 | 17:00–17:40 | 0.22 | 1.02 | 0.44 | 0.63 | 1.06 |
| ASIA2 | 18:30–19:50 | 0.23 | 0.95 | 0.52 | 0.64 | 1.01 |
| ASIA3 | 20:40–21:40 | 0.19 | 0.71 | 0.40 | 0.78 | 1.02 |
| LON1 | 23:30–00:25 | 0.17 | 0.60 | 0.33 | 0.54 | 0.69 |
| LON2 | 00:40–01:30 | 0.23 | 0.66 | 0.41 | 0.83 | 1.04 |
| LON3 | 02:40–03:25 | 0.32 | 0.80 | 0.42 | 0.85 | 0.89 |
| LON4 | 04:00–04:30 | 0.24 | 0.71 | 0.33 | 0.76 | 0.77 |
| NY1 | 06:00–06:30 | 0.31 | 1.08 | 0.43 | 0.87 | 0.94 |
| **NY2** | 06:40–07:30 | **0.37** | 0.87 | **0.48** | 1.16 | 1.06 |
| NY3 | 07:40–08:30 | 0.64 | 0.92 | 0.76 | 1.77 | 1.39 |
| **NY4** | 08:50–09:20 | **2.95** | **1.81** | **2.74** | **2.43** | **1.77** |
| NY5 | 09:40–10:30 | 2.23 | 1.47 | 1.93 | 1.52 | 1.31 |
| NY6 | 11:40–12:30 | 1.41 | 1.16 | 1.24 | 0.95 | 0.84 |
| NY7 | 14:20–14:40 | 1.94 | 1.11 | 1.61 | 0.97 | 0.77 |

Two findings, both robust:

**The multiplier system was inverted.** `dm-20` assigns NY2 the highest significance multiplier
in the system (1.5×). NY2 measures **0.37× for ES and 0.48× for NQ**: it is among the deadest
windows on the board. This is the measured confirmation of C-027, which was already wrong by
arithmetic.

**For ES and NQ, every London and Asia killzone is dead time.** All fourteen non-NY zones fall
between 0.17× and 0.52×. Only four zones out of fourteen exceed 1.0× on ES. Whatever these
windows were selected for, it was not ES or NQ volume.

*Robustness:* the same table computed with clock-duration normalisation (the coverage-biased
metric) gives higher magnitudes (NY4 4.51, NY2 0.39), but an **identical ordering**. Both
metrics agree, so the ranking is sound and only the magnitudes are uncertain.

### The real shape of the day (15-minute buckets, ET)

| ET | ES vol | ES rng | NQ vol | GC vol | GC rng |
|---|---|---|---|---|---|
| 08:30 | 0.64 | 1.22 | 0.78 | **1.94** | 1.42 |
| 09:15 | 0.79 | 0.89 | 0.98 | 1.54 | 1.31 |
| **09:30** | **3.72** | **1.99** | **3.67** | 2.38 | 1.81 |
| 09:45 | 2.92 | 1.87 | 2.84 | 2.21 | 1.69 |
| 10:00 | 2.97 | 1.76 | 2.69 | **2.64** | **1.87** |
| 11:00 | 2.12 | 1.37 | 1.87 | 1.44 | 1.28 |
| 13:00 | 1.42 | 1.16 | 1.23 | 0.94 | 0.83 |
| 15:45 | 3.22 | 1.33 | 2.29 | 1.04 | 0.79 |
| **16:00** | **5.90** | 1.55 | 3.34 | 0.72 | 0.65 |
| 16:15 | 0.63 | 0.84 | 0.71 | 0.43 | 0.53 |

---

## 2. The three findings that change how the manual teaches timing

### Volume and opportunity are not the same thing

ES at **16:00 ET has the highest volume of the day, 5.90×, but only 1.55× range.** ES at
**09:30 has 3.72× volume and 1.99× range**. The highest range of the day.

Per unit of volume, the open delivers roughly **twice** the movement of the close. The 16:00
peak is the closing auction: enormous size changing hands at a price that barely travels. A
trader who needs price to *move* is looking for range concentration, not volume concentration,
and the two peak at different times. Any rule of the form "trade where the volume is" points
straight at the worst-value window of the day.

### The most extreme minute of the day is the one the killzones skip

Minute-resolution around the open (⚠️ **the parenthetical here said "end-label corrected, so the
bar labelled 09:31 covers 09:30:00-09:30:59"; bars are start-labelled, see control 2 above, so read
the clock minutes in this table as the RAW labels, which is what they turn out to match.** 2026-09-11:
the original parenthetical was right for the table the study read, which stored end-of-interval labels
until migration 0037 re-based it on 2026-08-20, so its shift and today's raw labels give the same
clock minutes; see the second note on control 2. The
conclusion is unaffected: 09:30 is the first minute of the cash session and it is the extreme one):

| Clock minute (ET) | ES vol | ES rng | NQ vol | NQ rng |
|---|---|---|---|---|
| 09:28:00 | 1.29 | 1.01 | 1.81 | 1.22 |
| 09:29:00 | 1.94 | 1.16 | 2.47 | 1.22 |
| **09:30:00** | **6.55** | **3.01** | **7.16** | **3.59** |
| 09:31:00 | 4.88 | 2.48 | 4.24 | 2.70 |
| 09:32:00 | 4.02 | 2.13 | 4.24 | 2.48 |
| 09:35:00 | 3.68 | 1.95 | 3.61 | 2.50 |
| 09:40:00 | 4.28 | 2.36 | 3.50 | 2.32 |

**The single minute 09:30:00–09:30:59 is the most extreme minute of the entire ES and NQ day**
on both volume and range: 6.5–7.2× volume, 3.0–3.6× range. NY4 ends at 09:20 and NY5 begins at
09:40. The killzone grid brackets this minute on both sides and covers neither it nor the ten
minutes either side of it.

### The three products do not share a clock

GC's profile is materially flatter (peak 2.64× vs ES 5.90×) and peaks an hour later, at 10:00
rather than 09:30. GC responds strongly to the **08:30 ET data release (1.94× volume, 1.42×
range)** where ES barely reacts (0.64×). GC also carries a secondary bump at 21:00 ET that ES
and NQ do not have at all.

**A single killzone set cannot serve all three products.** The manual must give per-product
windows, and this is measured, not asserted.

### One more, useful for execution

Overnight ES runs **0.22× volume at ~1.00× range**: near-normal movement on a fifth of the
participation. Thin and whippy is the worst combination for execution: the same price travel,
far less depth to get filled against.

---

## 3. Claims tested: results, including the nulls

### C-016, session share of volume. **WRONG**

Claimed (Weekly Context): Asian 15–20%, London 40–45%, NY 35–40%.
Measured, coverage-corrected (avg volume per bar × clock minutes in session):

| Session | ES | NQ | GC |
|---|---|---|---|
| ASIA | 7.3% | 14.3% | 22.7% |
| LONDON | **9.7%** | **12.3%** | **24.7%** |
| NEW_YORK | **80.4%** | **68.0%** | **45.2%** |
| SYDNEY | 2.5% | 5.5% | 7.5% |

London is nowhere near 40–45% on any product. The claim is an **FX-market convention**: true
for spot currency, where London genuinely dominates: imported unmodified and applied to US
index futures and COMEX gold, where New York owns the day. Classify WRONG for our instruments
and remove it from any chapter.

### C-014, Friday ATR is 60–80% of Wednesday's. **NOT SUPPORTED**

Measured daily range, indexed to each product's weekly mean: ES Friday 101 vs Wednesday 110
(= 92%); GC Friday 89 vs Wednesday 109 (= 82%). The claimed 60–80% band is missed on ES by a
wide margin and only touched at the edge on GC. Friday is mildly quieter, not dramatically so.

### C-015, daily volume by weekday. **CONFOUNDED, no verdict**

Measured ES volume-per-bar by weekday (Mon 136, Tue 109, Wed 118, Thu 82, Fri 138) contradicts
the claim (Mon 80–90, Tue 110–120, Fri 70–85) on Monday and Friday in particular. **But I am not
calling it wrong.** Backfill coverage itself varies by weekday (ES: Mon 119, Fri 94), and Friday
combines the *lowest* coverage with the *highest* volume-per-bar: the exact signature of a
selection artefact where only the busiest Friday minutes were backfilled.

The honest position: the claim is unsupported, my contradicting numbers are also untrustworthy,
and **neither belongs in the manual**. Settling this needs complete minute bars.

### The open-reversal "trap". **NOT ESTABLISHED**

Pre-registered before running, one window pair only, to avoid fishing: *does the direction of the
first five minutes of the cash session reverse over 09:35–10:30?*

| | days | reversal | 2 SE |
|---|---|---|---|
| ES | 89 | 58.4% | ±10.4 |
| NQ | 88 | 55.7% | ±10.4 |

Both lean toward reversal and both confidence intervals **include 50%**. This is not evidence.
It is suggestive enough to be worth re-running on ~4× the data, which is the amount needed to
halve the standard error, and no more than that.

The manual will say the open is the most volatile minute of the day, because that is measured.
It will **not** say the open is a trap, because that is not.

---

## 4. What this study does not cover

Stated so the coverage is not mistaken for completeness:

- **No directional edge by window was measured.** This study measures where volume and movement
  concentrate: a descriptive claim, with a large effect and high signal-to-noise. Testing
  whether a window is *profitable* is a different and far more sample-hungry question, and with
  143 days it would be an invitation to find a spurious winner. The one directional test here
  was pre-registered and returned a null.
- **Coverage is 24–45% of minutes.** Ordinal conclusions are robust across both normalisations;
  absolute magnitudes are not.
- **One contract per product**, over five to six months. No seasonal or roll effects.
- GCM6 and GCZ6 were excluded; GCQ6 covers the period cleanly.
