# The delta thrust with an honest firing threshold: 2026-08-08

The first of the two follow-ups C-089 records as owed. It is a repair to the method of a null, not
a new search.

**The defect.** `delta_thrust.sql` sets each product's firing threshold at that product's own
quantile of the ten-minute thrust, computed over the whole sample. A trader who stands at an anchor
in April cannot know July's distribution. The in-sample threshold therefore decides which anchors
fire from information that did not exist yet. C-089 states this against itself and defers the fix.

**The repair.** The threshold now reads only sessions before the anchor's own session. The window
holds at most the 20 most recent prior sessions of the same product. It needs at least 10, so an
anchor with a shorter history does not trade. Trigger, direction, barriers, horizon, grid,
completeness gate and comparator stay identical. One thing changes, so any difference in the answer
belongs to the threshold.

`harness/delta_thrust_trailing.sql` carries the window, the warm-up and the two permitted readings
in its header. All three were fixed before the query ran.

---

## 1. What the repair cost

The warm-up consumes the first ten sessions of each product.

| product | sessions before | sessions after | in-sample p95 | trailing p95, mean |
|---|---|---|---|---|
| ES | 30 | 20 | 1910 | 1926 |
| GC | 85 | 75 | 297 | 297 |
| NQ | 30 | 21 | 948 | 872 |

The two thresholds sit close on average. That was the original harness's reason for calling the
in-sample quantile a second-order concern. Section 3 shows why the average is the wrong statistic
to look at.

---

## 2. The result

Excess is over a random entry on the same product, on the same day, on the same side.

| threshold | product-days | trades | thrust win | excess | 95% interval |
|---|---|---|---|---|---|
| p75 | 98 | 446 | 46.2% | **minus 1.1** | minus 6.4 to +4.2 |
| p90 | 80 | 195 | 47.9% | **+2.5** | minus 5.3 to +10.3 |
| p95 | 57 | 103 | 49.0% | **+3.4** | minus 8.1 to +14.9 |

Per product, every interval covers zero:

| threshold | ES | GC | NQ |
|---|---|---|---|
| p75 | minus 7.2 (minus 16.0 to 1.5) | minus 1.6 (minus 8.4 to 5.3) | +6.5 (minus 5.6 to 18.6) |
| p90 | minus 8.8 (minus 24.3 to 6.8) | +4.7 (minus 5.8 to 15.1) | +3.1 (minus 10.4 to 16.5) |
| p95 | +1.2 (minus 30.0 to 32.5) | +3.6 (minus 12.0 to 19.2) | +4.4 (minus 14.2 to 23.0) |

**Verdict: null, and C-089 stands as written.** The owed follow-up is discharged. The pooled cell
clears zero at no quantile, and no per-product cell clears zero either.

**The badly written criterion no longer passes on gold.** C-089 recorded a monotone rise from p75
to p95 as counting, then said in the same entry that the criterion was weak. Under an honest
threshold gold runs minus 1.6, +4.7, +3.6 and is not monotone. The pooled column still rises, at
minus 1.1, +2.5, +3.4, and it rises less than half as far as it did.

---

## 3. The control, and it refutes the harness's own guess

Two things changed together. The threshold became honest and the sample fell from 85 gold sessions
to 75. Either cause explains the move, so the move alone proves nothing. The control applies the
**original** in-sample threshold to the **same sessions** the trailing run could trade.

`harness/delta_thrust_tw_control.sql` states the two permitted readings before the query.

| gold, p95 | threshold | sessions | excess | 95% interval |
|---|---|---|---|---|
| original run | in-sample | 85 | +8.8 | minus 5.0 to +22.6 |
| control | in-sample | 75 | +6.7 | minus 8.5 to +21.9 |
| trailing run | trailing | 75 | **+3.6** | minus 12.0 to +19.2 |

The fall of 5.2 points splits into about 2.1 points of lost sessions and about **3.1 points of
threshold**. Pooled at p95 the threshold alone is worth 4.4 points, because the control gives +7.8
(minus 3.5 to +19.2) against the trailing run's +3.4.

**That is larger than the effect under study.** The original pooled p95 cell was +6.5.
A nuisance parameter that nobody intended to study moves the cell by two thirds of its own size.

**Why the averages hid it.** The two thresholds agree on average and disagree anchor by anchor.

| product | anchors | fire under both | trailing only | in-sample only |
|---|---|---|---|---|
| ES | 268 | 19 | 0 | 1 |
| GC | 1318 | 63 | 9 | 5 |
| NQ | 293 | 16 | 5 | 2 |

On gold, 14 of about 72 firings differ. That is one firing in five. The threshold moves cells by
five to ten points in both directions: ES at p90 runs minus 16.5 in the control against minus 8.8
in the trailing run, and NQ at p95 runs +13.1 against +4.4.

---

## 4. What this does to the gold hypothesis

C-089 leaves one thing not excluded. Very large delta thrusts on gold may carry something. That
hypothesis rested on a cell of +8.8 on 40 days.

**Three facts now stand against it, and none of them is a new measurement.**

1. Under an honest threshold the cell is **+3.6**, and its interval runs from minus 12.0 to +19.2.
2. The monotone rise across quantiles, which was the one pre-registered criterion the original run
   met, fails on gold.
3. The cell is **not stable** to a defensible change in a nuisance parameter. A reasonable analyst
   picks a 20-session trailing window instead of the whole sample, and then reads half the effect.

The hypothesis is not dead. It is weaker, and the pre-registration in `prereg-gold-thrust-p95.md`
now records the weaker number as the effect it must power for. **A pre-registration written against
+8.8 understates the sample it needs by a factor of about six.**

---

## 5. Noise, measured, for the power tables

The pre-registrations need the day-to-day spread of the excess, not a result.

| product | days at p95 | trades per day | standard deviation of daily excess |
|---|---|---|---|
| ES | 9 | 1.9 | 46.9 |
| GC | 36 | 1.9 | 46.8 |
| NQ | 12 | 1.6 | 32.2 |
| all | 57 | 1.8 | 43.5 |

A p95 firing happens on about 48 percent of gold sessions and delivers about two trades on the days
it happens.

---

## 6. Limits

- **The completeness gate is still a look-ahead.** The threshold pool keeps `n180 >= 170`, which an
  anchor cannot know. The gate is a data-quality filter and not an outcome, and holding it fixed
  keeps the comparison readable. It is not fixed here and it stays a stated approximation.
- **The window length is a choice.** Twenty sessions with a warm-up of ten was fixed before the run
  and it was chosen for sample rather than for outcome. A flat 20-session warm-up leaves ES and NQ
  with ten tradeable sessions each, which answers nothing. No other window was tried, and trying
  several and reporting the best would destroy the result.
- **ES and NQ are still too small to answer anything.** Twenty and twenty-one sessions carry
  intervals over 60 points wide at p95.
- **This is the third look at the same rows.** No cell here can create a claim. It can only remove
  one, and it removes one.

---

## Reproducing this

`harness/delta_thrust_trailing.sql`, then `harness/delta_thrust_tw_control.sql`. Both depend on
`research.front_month` and `research.day_base`, and the control also needs `research.thrust` from
`harness/delta_thrust.sql`. Tables left behind: `research.thrust_tw`.
