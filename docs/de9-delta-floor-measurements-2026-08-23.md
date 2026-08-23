# Delta divergence floors as session percentiles, and the horizons worth acting on (DE-9)

**Date:** 2026-08-23. **Phase:** P0 step 1 of
`tasks/signal-redesign-implementation-plan-2026-08-22.md`. **Question:** `docs/work-inventory.md`
DE-9, from Q-DLT.1 in D372.

> Re-express the divergence floors (5m/200 through 1h/800) as measured percentiles per session
> bucket, and confirm 15m/30m are the horizons worth acting on.

Both halves are answered. The first half confirms the premise and sharpens it. **The second half
refutes the hypothesis in the question**: 15m and 30m are not the horizons worth acting on, 1h is.

---

## 0. Premise corrections found before any measurement was read

Two, and the first invalidates a whole table if it is missed.

**The floors are per product, not the one ladder the question quotes.** `REWARD_DELTA_FLOOR` in
`ai/prompt_builder.py` is a default that `products.templates.configure_reward_floors`
(`products/templates.py:459`) overwrites in place from `config/templates/<product>-*.yaml`. The
5m/200-through-1h/800 ladder the question names is **gold's only**. ES and NQ run floors re-seeded
on 2026-08-17 under D262:

| horizon | GC | ES | NQ |
|---|---:|---:|---:|
| 5m | 200 | 684 | 324 |
| 10m | 400 | 953 | 469 |
| 15m | 500 | 1148 | 583 |
| 30m | 600 | 1589 | 812 |
| 1h | 800 | 2237 | 1189 |
| 4h | 1600 | 5365 | 2203 |
| 8h | 1600 | 5948 | 2734 |

The first pass of this measurement compared all four instruments against gold's ladder and produced
a table that was wrong for ES and NQ. Ledger 6.6 is what caught it. That entry quotes ES's 5m floor
as 1750 and NQ's as 600, which are the **pre**-D262 values it was written to criticise, so 6.6
records the defect and D262 records the repair.

**The numbers are not prompt decoration.** `ai/mech_dimensions.py:273` records that the mechanical
dimension classifier compares `abs(delta) < floor` against the same module-level dicts rather than
re-deriving the predicate. A floor that is never cleared therefore makes the classifier report
"genuinely small two-sided flow" for that product, session, and horizon whatever the tape does.

## 1. What the data is, and what a percentile over it means

`public.delta_metrics`, one row per instrument per timeframe per write, holding the **trailing
rolling** buy/sell/delta for that window. The tracker flushes on trade arrival and emits a
`DeltaUpdate` for every timeframe at once (`indicators/delta/tracker.py`, `main.py:1658-1666`), so
rows land at roughly 4-second spacing: 20,872 rows per timeframe per day on ESU6, 25,378 on NQU6,
11,920 to 13,669 on the two gold contracts.

These are overlapping windows sampled sub-minute, so a percentile over raw rows is **a duty cycle**,
not a distribution over independent observations: it answers "what fraction of sampled instants sits
above this floor". That is the right statistic here, because the floor is compared against the
current rolling value at the moment a prompt is built.

**Two biases, both stated rather than corrected.** Sampling is trade-driven, so quiet stretches are
under-sampled and every percentile is biased slightly toward busy instants. That bias points the
same way as the use, since prompts are built when something is happening. And consecutive rows are
strongly autocorrelated, so the effective sample size is far below the row count; this matters for
the confidence intervals nobody should read into these numbers, not for the point estimates.

Coverage: ESU6 605,291 rows per timeframe over 29 days (2026-07-19 to 08-21); NQU6 735,972 over 29
days; GCQ6 381,436 over 32 days (06-11 to 08-03); GCZ6 232,379 over 17 days (08-03 to 08-21). The
two gold contracts are kept apart at the 08-03 roll throughout.

**Session buckets are production's own**, `KillzoneScheduler.get_current_session`
(`killzones/scheduler.py:125-154`), four buckets by UTC clock with no gap: SYD 21:00-24:00, ASIA
00:00-07:00, LON 07:00-13:00, NY 13:00-21:00. The three-group `_SESSION_GROUP_SPANS` in the same
file is a different thing, used for heatmap hi/lo calibration, and is deliberately not used here.

---

## 2. Half one: where the shipped floors actually sit

Percentile of each product's own shipped floor within its own tape, per session. Read a cell as
"this fraction of sampled instants is **below** the floor", so 95.0 means the floor admits one
instant in twenty and 100.0 means it admits none.

| instrument | horizon | floor | ASIA | LON | NY | SYD | spread |
|---|---|---:|---:|---:|---:|---:|---:|
| ESU6 | 5m | 684 | 99.8 | 97.8 | **85.7** | 98.8 | 14.1 |
| ESU6 | 10m | 953 | 99.9 | 97.6 | **85.4** | 98.4 | 14.5 |
| ESU6 | 15m | 1148 | 99.9 | 97.1 | **85.5** | 98.0 | 14.4 |
| ESU6 | 30m | 1589 | **100.0** | 97.3 | 85.0 | 96.9 | 15.0 |
| ESU6 | 1h | 2237 | 99.9 | 98.0 | **83.5** | 97.9 | 16.4 |
| NQU6 | 5m | 324 | 98.6 | 98.7 | **86.9** | 98.9 | 12.0 |
| NQU6 | 10m | 469 | 98.7 | 98.9 | **86.3** | 98.8 | 12.6 |
| NQU6 | 15m | 583 | 98.9 | 98.8 | **86.4** | 98.3 | 12.5 |
| NQU6 | 30m | 812 | 99.1 | 99.3 | **84.6** | 99.1 | 14.7 |
| NQU6 | 1h | 1189 | 99.0 | 99.6 | **84.8** | **100.0** | 15.2 |
| GCZ6 | 5m | 200 | 95.1 | 92.3 | 94.9 | 98.3 | 6.0 |
| GCZ6 | 10m | 400 | 98.1 | 97.0 | 98.3 | 99.8 | 2.8 |
| GCZ6 | 15m | 500 | 97.9 | 97.3 | 98.7 | **100.0** | 2.7 |
| GCZ6 | 30m | 600 | 96.2 | 95.9 | 97.6 | 98.7 | 2.8 |
| GCZ6 | 1h | 800 | 94.6 | 97.7 | 95.9 | **100.0** | 5.4 |
| GCQ6 | 5m | 200 | 96.2 | 97.3 | 93.7 | 99.1 | 5.4 |
| GCQ6 | 10m | 400 | 98.5 | 98.7 | 96.4 | **100.0** | 3.6 |
| GCQ6 | 15m | 500 | 98.4 | 98.5 | 96.1 | **100.0** | 3.9 |
| GCQ6 | 30m | 600 | 97.8 | 98.0 | 95.0 | **100.0** | 5.0 |
| GCQ6 | 1h | 800 | 97.6 | 98.8 | 94.2 | **100.0** | 5.8 |

**Not one cell in the table is at p95 in the session it applies to.** The range is p83.5 to p100.0.

**The "p95 rule" the ES and NQ templates document is true in aggregate and false in every session.**
Pooling the sessions puts p95 at a value that is roughly p85 in NY and p97 to p100 everywhere else,
because NY supplies the busiest tape and drags the pooled quantile up. The rule was applied
correctly; the pooling is what broke it.

**Nine cells are dead**, in the sense that the floor admits fewer than one instant in a thousand:
ES ASIA at all five horizons, GCQ6 SYD at 10m/15m/30m/1h, GCZ6 SYD at 15m and 1h, NQ SYD at 1h.
The ES row is the one that matters, because it is not a corner: **the cumulative-delta dimension is
dark for the whole Asian session on ES, at every horizon it runs.**

### How much the session actually moves the distribution

p95 of `abs(delta)` measured inside each session, with the pooled value beside it for comparison.

| instrument | horizon | pooled p95 | ASIA | LON | NY | SYD | NY / quietest |
|---|---|---:|---:|---:|---:|---:|---:|
| ESU6 | 5m | 726 | 244 | 418 | 1125 | 307 | 4.61 |
| ESU6 | 10m | 1029 | 367 | 643 | 1521 | 418 | 4.14 |
| ESU6 | 15m | 1253 | 453 | 804 | 1797 | 565 | 3.97 |
| ESU6 | 30m | 1737 | 676 | 1265 | 2454 | 851 | 3.63 |
| ESU6 | 1h | 2435 | 962 | 1792 | 3715 | 1858 | 3.86 |
| ESU6 | 4h | 6011 | 2281 | 3318 | 7457 | 4550 | 3.27 |
| ESU6 | 8h | 8185 | 4081 | 3489 | 9662 | 6706 | 2.77 |
| NQU6 | 5m | 341 | 202 | 209 | 504 | 225 | 2.50 |
| NQU6 | 10m | 496 | 298 | 306 | 740 | 346 | 2.48 |
| NQU6 | 15m | 617 | 374 | 381 | 947 | 435 | 2.53 |
| NQU6 | 30m | 878 | 533 | 542 | 1408 | 529 | 2.66 |
| NQU6 | 1h | 1299 | 724 | 781 | 1968 | 622 | 3.16 |
| NQU6 | 4h | 3135 | 1192 | 1460 | 4594 | 1960 | 3.85 |
| NQU6 | 8h | 3506 | 1868 | 2530 | 4852 | 4178 | 2.60 |
| GCZ6 | 5m | 210 | 198 | 249 | 201 | 130 | 1.55 |
| GCZ6 | 10m | 294 | 287 | 327 | 267 | 214 | 1.25 |
| GCZ6 | 15m | 365 | 353 | 406 | 325 | 292 | 1.11 |
| GCZ6 | 30m | 528 | 563 | 568 | 460 | 397 | 1.16 |
| GCZ6 | 1h | 697 | 819 | 621 | 726 | 338 | 2.15 |
| GCZ6 | 4h | 1290 | 1308 | 1268 | 1338 | 1147 | 1.17 |
| GCZ6 | 8h | 1727 | 1603 | 1533 | 1920 | 1258 | 1.53 |
| GCQ6 | 5m | 184 | 178 | 157 | 227 | 119 | 1.91 |
| GCQ6 | 10m | 283 | 253 | 242 | 353 | 151 | 2.34 |
| GCQ6 | 15m | 346 | 317 | 292 | 446 | 180 | 2.48 |
| GCQ6 | 30m | 478 | 433 | 407 | 602 | 222 | 2.71 |
| GCQ6 | 1h | 680 | 640 | 500 | 832 | 265 | 3.14 |
| GCQ6 | 4h | 1253 | 1186 | 1109 | 1432 | 1674 | 1.29 |
| GCQ6 | 8h | 1602 | 1595 | 1494 | 1611 | 1916 | 1.08 |

Three readings.

**Session bucketing is required on ES and NQ and is a weaker case on gold.** The busiest session
carries 2.5 to 4.6 times the quiet one's p95 on the two index products at every horizon. Gold's
ratio is 1.1 to 3.1 and depends on which contract you ask.

**The two gold contracts disagree about which session is busiest**, which is a stability problem and
not only a magnitude one. GCQ6 puts NY highest and LON lowest at 5m; GCZ6 puts LON highest and NY
third. They agree only that SYD is quietest. Any gold session split fitted today is fitted to 17
days of one contract that the previous contract contradicts.

**The session effect attenuates as the window outgrows the bucket, exactly as smearing predicts.**
ES's NY-to-quietest ratio falls from 4.61 at 5m to 2.77 at 8h. A trailing 8h window observed during
SYD contains mostly NY tape, so the session label describes the observation instant and not the
data. This is the reason 4h and 8h are excluded from the session split below rather than a judgement
call about them.

### The constants this produces

Per-session p95 for 5m through 1h; a single pooled p95 for 4h and 8h. Gold ships from **GCZ6**, the
contract actually trading, with GCQ6 recorded above as the known disagreement.

| product | horizon | ASIA | LON | NY | SYD |
|---|---|---:|---:|---:|---:|
| GC | 5m | 198 | 249 | 201 | 130 |
| GC | 10m | 287 | 327 | 267 | 214 |
| GC | 15m | 353 | 406 | 325 | 292 |
| GC | 30m | 563 | 568 | 460 | 397 |
| GC | 1h | 819 | 621 | 726 | 338 |
| ES | 5m | 244 | 418 | 1125 | 307 |
| ES | 10m | 367 | 643 | 1521 | 418 |
| ES | 15m | 453 | 804 | 1797 | 565 |
| ES | 30m | 676 | 1265 | 2454 | 851 |
| ES | 1h | 962 | 1792 | 3715 | 1858 |
| NQ | 5m | 202 | 209 | 504 | 225 |
| NQ | 10m | 298 | 306 | 740 | 346 |
| NQ | 15m | 374 | 381 | 947 | 435 |
| NQ | 30m | 533 | 542 | 1408 | 529 |
| NQ | 1h | 724 | 781 | 1968 | 622 |

| product | 4h (pooled) | 8h (pooled) |
|---|---:|---:|
| GC | 1290 | 1727 |
| ES | 6011 | 8185 |
| NQ | 3135 | 3506 |

**No absolute floor is needed under the percentile.** The smallest cell in the table is 130
contracts, on gold's quietest session at its shortest horizon, which is still a real push on that
tape. This is the opposite of what DE-4 found for large trades, where the percentile arm never bound
against a static floor of 20 and the hybrid collapsed to a constant. Here the percentile binds
everywhere and the static arm would be the dead one.

**Two things the re-seed also fixes in passing.** ES and NQ's own pooled p95 has drifted since the
D262 fit six days ago: 6 to 10 per cent at 5m through 1h, and 12 to 43 per cent at 4h and 8h (ES 8h
shipped 5948 against 8185 measured; NQ 4h shipped 2203 against 3135). The long horizons are the
unstable ones. And gold's ladder has never been re-seeded at all: it comes from the 2026-06-11
absorption spec and is the reason every gold cell sits at p92 to p100.

---

## 3. Half two: which horizons are worth acting on

The question proposes 15m and 30m. Answering it needs the returns side, which `delta_metrics` does
not carry, so this is joined to `public.minute_bars` with `source='history'`.

### What is being asked, precisely

The shipped `reward_check` is **contemporaneous**: REWARDED means the trailing delta and the
trailing return over the *same* window clear their floors and share sign. It describes the window
that just closed. "Worth acting on" is a different and stronger property, and it is the one a
decision layer needs: does that label carry any information about what happens next.

So the measurement is the correlation between the trailing delta over a window and the **forward**
return over an equal-length window, all rows and then restricted to rows clearing the shipped floor.

### The control, run first

If the join is broken, forward correlation is zero for a reason that has nothing to do with the
market. The control is the same join against the **trailing** return, which must come back strongly
positive by construction.

| instrument | horizon | n | r trailing | sign agreement |
|---|---|---:|---:|---:|
| ESU6 | 5m | 6184 | 0.352 | 61.3% |
| ESU6 | 15m | 6012 | 0.354 | 63.5% |
| ESU6 | 1h | 5701 | 0.288 | 65.5% |
| GCQ6 | 5m | 13443 | 0.355 | 61.6% |
| GCQ6 | 15m | 13304 | 0.414 | 64.2% |
| GCQ6 | 1h | 12780 | 0.312 | 66.0% |
| GCZ6 | 5m | 5474 | 0.373 | 63.6% |
| GCZ6 | 15m | 5398 | 0.420 | 65.7% |
| GCZ6 | 1h | 5068 | 0.447 | 69.5% |
| NQU6 | 5m | 9056 | 0.434 | 67.5% |
| NQU6 | 15m | 8862 | 0.452 | 72.6% |
| NQU6 | 1h | 8357 | 0.377 | 71.8% |

The control passes in all twelve cells: r 0.288 to 0.452, sign agreement 61 to 73 per cent. The
timestamps line up and delta tracks the move it accompanies. Anything the forward table shows is
therefore about the market.

Worth noting on its own: even contemporaneously, delta explains only ten to twenty per cent of the
variance of the move it accompanies.

### The forward result

| instrument | horizon | n | r all | sign all | n clearing | r clearing | sign clearing |
|---|---|---:|---:|---:|---:|---:|---:|
| ESU6 | 5m | 6165 | -0.007 | 45.2% | 327 | -0.040 | 44.6% |
| ESU6 | 10m | 6065 | 0.038 | 48.6% | 340 | -0.020 | 48.5% |
| ESU6 | 15m | 6003 | 0.066 | 49.1% | 347 | 0.117 | 52.4% |
| ESU6 | 30m | 5881 | 0.075 | 52.2% | 364 | -0.003 | 41.8% |
| ESU6 | 1h | 5779 | 0.245 | 52.3% | 334 | **0.394** | **69.2%** |
| NQU6 | 5m | 9037 | 0.040 | 49.6% | 328 | 0.139 | 57.3% |
| NQU6 | 10m | 8929 | 0.030 | 47.9% | 345 | 0.150 | 53.0% |
| NQU6 | 15m | 8838 | 0.025 | 49.1% | 352 | 0.145 | 55.4% |
| NQU6 | 30m | 8673 | 0.071 | 49.0% | 361 | 0.272 | 60.4% |
| NQU6 | 1h | 8515 | 0.118 | 50.9% | 336 | **0.579** | **72.6%** |
| GCZ6 | 5m | 5475 | -0.024 | 46.6% | 175 | 0.053 | 58.9% |
| GCZ6 | 10m | 5443 | 0.000 | 50.5% | 55 | -0.056 | 52.7% |
| GCZ6 | 15m | 5417 | 0.022 | 53.0% | 56 | 0.716 | 82.1% |
| GCZ6 | 30m | 5353 | 0.103 | 52.9% | 98 | 0.137 | 72.4% |
| GCZ6 | 1h | 5235 | 0.103 | 55.6% | 174 | **0.433** | **79.9%** |
| GCQ6 | 5m | 13411 | 0.015 | 47.9% | 383 | 0.142 | 57.2% |
| GCQ6 | 10m | 13321 | 0.015 | 48.7% | 176 | 0.062 | 52.8% |
| GCQ6 | 15m | 13237 | 0.016 | 49.7% | 198 | 0.061 | 50.0% |
| GCQ6 | 30m | 13024 | 0.002 | 50.2% | 313 | 0.069 | 47.6% |
| GCQ6 | 1h | 12656 | 0.114 | 53.8% | 325 | **-0.030** | **38.8%** |

**15m and 30m are not the horizons worth acting on. 1h is.**

All-rows forward correlation is indistinguishable from zero at 5m (-0.024 to 0.040), 10m (0.000 to
0.038) and 15m (0.016 to 0.066), rises slightly at 30m (0.002 to 0.103), and is the only thing
resembling signal at 1h (0.103 to 0.245). Sign agreement at 5m is 45.2 to 49.6 per cent, which is at
or below a coin flip on every instrument.

**The floor earns its keep only at 1h.** Restricting to rows that clear the shipped floor lifts 1h
to r 0.394 / 0.433 / 0.579 with sign agreement 69.2 / 79.9 / 72.6 per cent on ES, GCZ6, and NQ. At
5m, 10m, and 15m the same restriction changes nothing worth having. So the floor is doing its job as
a selector, at exactly one horizon.

**GCQ6 dissents at 1h**, r -0.030 and sign agreement 38.8 per cent on 325 clearing rows, against the
other three instruments' 0.39 to 0.58. This is the one cell that argues the 1h result is not
universal, and it should not be explained away: it is the previous gold contract, over a longer
window, and it disagrees in sign.

❓ **Not measured and it matters, three ways.**

- **The clearing subsets are small**, 55 to 383 rows, and these are autocorrelated rolling windows
  rather than independent draws, so the effective sample is smaller again. GCZ6 15m's r of 0.716 on
  56 rows is not a finding, it is noise, and is left in the table only so the sample column explains
  why it is being ignored.
- **The join keeps only minutes carrying a history bar at both ends**, which is 6,165 of roughly
  42,000 ES delta-minutes. Which minutes survive is a selection nobody has characterised, and
  `public.trades` is separately known to have permanent RTH holes whose lost minutes are busier than
  the kept ones.
- **1h against a 1h forward window is one horizon pair.** Whether the 1h delta predicts the next 15
  minutes, or the next four hours, is not tested here, and the answer would change what the episode
  layer should do with it.

---

## 4. Queries

Session bucket, used by every query below:

```sql
CASE WHEN EXTRACT(hour FROM timestamp AT TIME ZONE 'UTC') >= 21 THEN 'SYD'
     WHEN EXTRACT(hour FROM timestamp AT TIME ZONE 'UTC') <  7 THEN 'ASIA'
     WHEN EXTRACT(hour FROM timestamp AT TIME ZONE 'UTC') < 13 THEN 'LON'
     ELSE 'NY' END
```

Where the shipped floor sits (section 2, first table), with the per-product floors supplied as a
`VALUES` list rather than assumed:

```sql
WITH floors(instrument, timeframe, fl) AS (VALUES
  ('GCZ6','5m',200),('GCZ6','10m',400),('GCZ6','15m',500),('GCZ6','30m',600),('GCZ6','1h',800),
  ('ESU6','5m',684),('ESU6','10m',953),('ESU6','15m',1148),('ESU6','30m',1589),('ESU6','1h',2237),
  ('NQU6','5m',324),('NQU6','10m',469),('NQU6','15m',583),('NQU6','30m',812),('NQU6','1h',1189)),
b AS (SELECT instrument, timeframe, abs(delta) AS ad, <session bucket> AS session
      FROM public.delta_metrics)
SELECT b.instrument, b.session, b.timeframe, f.fl,
       round(100.0 * avg((b.ad < f.fl)::int), 1) AS floor_pctile
FROM b JOIN floors f USING (instrument, timeframe)
GROUP BY 1,2,3,4;
```

The shipping constants (section 2, third table):

```sql
SELECT instrument, timeframe, session,
       round(percentile_cont(0.95) WITHIN GROUP (ORDER BY abs(delta))::numeric, 0) AS p95
FROM (SELECT instrument, timeframe, delta, <session bucket> AS session
      FROM public.delta_metrics) b
GROUP BY 1,2,3;
```

Note that `percentile_cont` is an ordered-set aggregate and has no `OVER` form; a window version of
this fails with `OVER is not supported for ordered-set aggregate percentile_cont`. Aggregate and
join instead.

Forward return and its control (section 3). Swap `+` for `-` in the `fw` join to get the control:

```sql
WITH floors(instrument, timeframe, fl, mins) AS (VALUES /* as above, plus minutes */),
dm AS (
  SELECT DISTINCT ON (instrument, timeframe, date_trunc('minute', timestamp))
         instrument, timeframe, date_trunc('minute', timestamp) AS m, delta
  FROM public.delta_metrics WHERE timeframe IN ('5m','10m','15m','30m','1h')
  ORDER BY instrument, timeframe, date_trunc('minute', timestamp), timestamp),
mb AS (SELECT instrument, date_trunc('minute', timestamp) AS m, close
       FROM public.minute_bars WHERE source='history')
SELECT d.instrument, d.timeframe, count(*) AS n,
       round(corr(d.delta, fw.close - bs.close)::numeric, 3) AS r_all,
       round(100.0*avg((sign(d.delta)=sign(fw.close-bs.close))::int)::numeric, 1) AS sign_all,
       count(*) FILTER (WHERE abs(d.delta) >= f.fl) AS n_clear,
       round(corr(d.delta, fw.close - bs.close)
             FILTER (WHERE abs(d.delta) >= f.fl)::numeric, 3) AS r_clear
FROM dm d JOIN floors f USING (instrument, timeframe)
JOIN mb bs ON bs.instrument = d.instrument AND bs.m = d.m
JOIN mb fw ON fw.instrument = d.instrument AND fw.m = d.m + (f.mins * interval '1 minute')
GROUP BY 1,2;
```

`minute_bars` has no `time` column; it is `timestamp`. `source='history'` is required, because the
live writer leaves holes and the two sources are pooled in the same table.

All queries were run through the sanctioned path, which renders no secrets:

```
docker compose --env-file .env.prod -p booksmart exec -T timescaledb \
  psql -U booksmart -d booksmart -A -F'|' -c "..."
```

---

## 5. P0 step 3: anchor verification sweep

Every identifier the implementation plan names, against `src/`. Hit counts are files containing the
term.

| identifier | files in `src/` | verdict |
|---|---:|---|
| `LevelReactionMonitor` | 7 | present |
| `MetaOrderClusterer` | 6 | present |
| `full_session_cvd` | 8 | present |
| `heatmap_targets_ranked` | 10 | present |
| `refill_episodes` | 6 | present, and is the precedent migration 0039 follows |
| S1 to S6 constants | `indicators/liquidity/level_reaction.py:47-52` | present |
| `BiasLedger` | 0 | expected: the name is free, the plan introduces it |
| `src/booksmart/episodes/` | absent | expected: the plan creates it |
| `signals/bias_tracker.py` | present | unrelated to `BiasLedger`, no collision |

No drift found. Nothing changed, per the phase instruction.

---

## 6. What P4 should ship, and the one thing that is not mine to settle

**Settled here, and applied in P4.**

1. The floors move into `config/templates/<product>-*.yaml` as a **per-session** map for 5m through
   1h, taking the section 2 constants, and stay a single pooled value for 4h and 8h. The target
   stays **p95**, which is the rule the templates already document; the only thing changing is that
   it is measured inside the session it applies to instead of across all four. This is deliberately
   one change and not two.
2. Gold's floors are re-seeded for the first time, from **GCZ6**, with the GCQ6 disagreement
   recorded above and a re-fit at the next roll.
3. No absolute floor under the percentile, on the measurement in section 2.
4. `configure_reward_floors` gains the session dimension; `ai/mech_dimensions.py` reads the same
   dicts and must resolve the session at classification time rather than at configuration time,
   since a single process spans all four.
5. `tests/fixtures/golden_config_gc.json` pins `gc-default.yaml` and will need updating with the
   gold re-seed. Expected, not a surprise at commit time.

⚠️ **Not settled here, because it is a design change to a plan the operator ruled on.** The plan
proposes 15m and 30m as the horizons the episode layer acts on. Section 3 refutes that and points at
1h. The measurement is P0's job and is done; choosing what the episode layer therefore *does* is
not, and it changes the shape of P4. The recommendation is to act on 1h, keep 30m as the secondary,
and demote 5m/10m/15m to descriptive context that never carries a verdict on its own. It is flagged
rather than applied.
