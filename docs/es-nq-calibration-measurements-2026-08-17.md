# ES/NQ calibration measurements, 2026-08-17

Raw harness measurements for the ES/NQ calibration close-out, taken off stored history.

## STATUS

- Q1: DONE
- Q2: DONE
- Q3: DONE
- Q4: DONE
- Q5: DONE
- Q6: DONE
- Q7: DONE
- Q8: DONE (bounded, see Q8 section for the exact bound used)
- Q9: DONE
- Q10: DONE
- Q11: DONE
- Q12: DONE

## Interpretation, 2026-08-17

Written by me, not by the measuring agent, and kept separate from its raw output on
purpose. Everything below Q1 is measurement; everything here is a reading of it. All
three conclusions are recommendations for an operator ruling, because a template edit
is both a live bind mount and operator-facing, so nothing here has been applied.

**1. `threshold_contracts`: change nothing, and the close-out plan's own premise was
wrong.** That plan said to lock `threshold_contracts` to the measured p99.75, ES 36 and
NQ 13. That is superseded by **D162**, which deliberately chose NOTIONAL PARITY over
p99.75 and says so in both templates: `nq-draft.yaml:44` carries the note "NOT p99.75
(measured p99.75 is NQ 6, GC 10)". So the ask was to re-open a decision already taken,
and I would have applied it without noticing had the raw numbers not been laid beside
the templates.

D162 is also working, which Q10 measures directly: large-trade alerts run **ES 88.4/day
and NQ 96.9/day**, near parity, against the pre-D162 state its own note records (ES 0.81
alerts/h vs NQ 8.42). Moving ES from 25 to 36 would cut ES alerts and break that parity.
Q9 confirms both settings sit where a p99.75 anchor would put them anyway: ES at 36 takes
0.2529% of prints, NQ at 13 takes 0.2596%, both the ~0.25% a p99.75 cut means by
definition. NQ's live 15 is already at its measured p99.75 of 13; only ES's 25 sits
below its 36, which is what notional parity requires.

Worth recording rather than acting on: the two products' large prints carry very
different shares of total volume, ES 19.04% at its threshold against NQ 4.81%. Parity in
alert RATE is not parity in how much of the tape those alerts describe.

**2. Returns floors: change nothing.** Q3 puts the ES 5-minute floor of 4.0 points at
about the 82nd percentile of the measured 5-minute move (p75 3.0, p90 5.25), and the NQ
floor of 30.0 at about the 84th (p75 21.75, p90 36.5). The 10-minute floors interpolate
to roughly p90 on both. The two products are matched to each other and to their own
distributions.

**3. Delta floors are mis-set by a factor of two to four, and this is the UPSTREAM half
of the stand-aside that F1 fixes downstream.** Both templates label the block "[p95
rule; M]". Measured against Q7, neither is at p95:

| TF | ES floor | ES p95 | ES p99 | NQ floor | NQ p95 | NQ p99 |
|----|---------:|-------:|-------:|---------:|-------:|-------:|
| 5m  | 1750 | 684 | 1328 | 600 | 324 | 640 |
| 10m | 3500 | 953 | 1867 | 1250 | 469 | 927 |
| 15m | 4250 | 1148 | 2381 | 1500 | 583 | 1139 |
| 30m | 5000 | 1589 | 2717 | 1750 | 812 | 1638 |
| 1h  | 7000 | 2237 | 4132 | 2500 | 1189 | 2163 |
| 4h  | 13500 | 5365 | 7616 | 5000 | 2203 | 4246 |
| 8h  | 13500 | 5948 | 9553 | 5000 | 2734 | 4058 |

ES sits at 2.3x to 3.7x its measured p95 and **above its own p99 in every single
bucket**. NQ sits at 1.8x to 2.7x p95, at or just below p99. So a floor documented as
"the level 5% of windows clear" is in practice a level ES clears well under 1% of the
time.

This is load-bearing on F1 rather than a tidiness point. `configure_reward_floors`
(`products/templates.py:458-463`) writes these numbers into the module-level dicts, and
the MECHANICAL dimension classifier reads those same dicts rather than re-deriving the
predicate, on purpose, so it cannot drift from the renderer
(`ai/mech_dimensions.py:271-274` and `:300-309`). The comparison is
`abs(delta) < floor` at `ai/mech_dimensions.py:335`, and `_has_below_floor_timeframe`
exists precisely to isolate the skip that means "genuinely small two-sided flow" rather
than "no data" (`:312-319`).

Put together with the live config measured today (specialists off, mech dimensions on,
so the flow legs ARE this classifier's output): the cumulative-delta leg reads
flat-but-healthy nearly always because its floor is unreachable, not because the tape is
balanced. F1 is still the right fix for the fusion half, since a healthy flat leg should
abstain rather than veto. But F1 alone leaves the delta leg almost never directional, so
COHERENT will keep resting on the svi leg on its own.

**Recommendation, needing a ruling:** re-seed both delta blocks to the Q7 p95 column,
which is what the comment already claims they are, and treat the change as making the
config match its own stated rule rather than as new doctrine. Flagged under the standing
rule, because it makes the system MORE active: it lowers ES's 5-minute floor from 1750 to
684 and NQ's from 600 to 324, and every timeframe moves the same way. Ruling it should
wait for the F1 council verdict, so the two effects do not land in one unattributable
step.

**Two smaller observations, recorded not acted on.** NQ options OI coverage runs 0.918
against ES 0.997 (Q11), and NQ's last snapshot is 2026-08-14 against ES's 08-17, which is
consistent with NQ being RTH-only over a weekend rather than a fault. And ES carries two
to three fewer days of indicator coverage than NQ across svi, absorption and sweeps
(Q10: 18/19/19 against 21/21/20), which is the same ES-quiet asymmetry F3 is tracking.

## Q1

```
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "SELECT instrument, extract(hour from timestamp AT TIME ZONE 'America/New_York') h, sum(volume) v FROM public.minute_bars WHERE instrument IN ('ESU6','NQU6') AND timestamp >= '2026-06-15' GROUP BY 1,2 ORDER BY 1,2;"
```

```
 instrument | h  |    v    
------------+----+---------
 ESU6       |  0 |  265738
 ESU6       |  1 |  336022
 ESU6       |  2 |  450163
 ESU6       |  3 |  613181
 ESU6       |  4 |  665887
 ESU6       |  5 |  470209
 ESU6       |  6 |  489210
 ESU6       |  7 |  770324
 ESU6       |  8 | 1268846
 ESU6       |  9 | 6916389
 ESU6       | 10 | 8723530
 ESU6       | 11 | 6186212
 ESU6       | 12 | 4369776
 ESU6       | 13 | 3605015
 ESU6       | 14 | 3992816
 ESU6       | 15 | 6252674
 ESU6       | 16 | 4584213
 ESU6       | 17 |   23661
 ESU6       | 18 |  379442
 ESU6       | 19 |  278929
 ESU6       | 20 |  558672
 ESU6       | 21 |  463418
 ESU6       | 22 |  339696
 ESU6       | 23 |  316908
 NQU6       |  0 |  234720
 NQU6       |  1 |  262878
 NQU6       |  2 |  311486
 NQU6       |  3 |  309799
 NQU6       |  4 |  344368
 NQU6       |  5 |  245040
 NQU6       |  6 |  247256
 NQU6       |  7 |  384816
 NQU6       |  8 |  609748
 NQU6       |  9 | 3241799
 NQU6       | 10 | 3659322
 NQU6       | 11 | 2409637
 NQU6       | 12 | 1763029
 NQU6       | 13 | 1403908
 NQU6       | 14 | 1454821
 NQU6       | 15 | 2048685
 NQU6       | 16 | 1193024
 NQU6       | 17 |    7752
 NQU6       | 18 |  310776
 NQU6       | 19 |  271081
 NQU6       | 20 |  488998
 NQU6       | 21 |  390102
 NQU6       | 22 |  293670
 NQU6       | 23 |  266892
(48 rows)

```

## Q2

```
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "SELECT instrument, count(*) n, percentile_cont(0.5) within group (order by mv) p50, percentile_cont(0.75) within group (order by mv) p75, percentile_cont(0.9) within group (order by mv) p90, percentile_cont(0.95) within group (order by mv) p95, percentile_cont(0.99) within group (order by mv) p99 FROM (SELECT instrument, abs(close - lag(close,1) over (partition by instrument order by timestamp)) mv FROM public.minute_bars WHERE instrument IN ('ESU6','NQU6') AND timestamp >= '2026-06-15') q WHERE mv IS NOT NULL GROUP BY 1 ORDER BY 1;"
```

```
 instrument |   n   | p50  | p75  |  p90  | p95 | p99  
------------+-------+------+------+-------+-----+------
 ESU6       | 58802 | 0.75 | 1.25 |  2.25 |   3 | 5.75
 NQU6       | 59098 | 4.75 |  9.5 | 16.25 |  22 |   39
(2 rows)

```

## Q3

```
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "SELECT instrument, count(*) n, percentile_cont(0.5) within group (order by mv) p50, percentile_cont(0.75) within group (order by mv) p75, percentile_cont(0.9) within group (order by mv) p90, percentile_cont(0.95) within group (order by mv) p95, percentile_cont(0.99) within group (order by mv) p99 FROM (SELECT instrument, abs(close - lag(close,5) over (partition by instrument order by timestamp)) mv FROM public.minute_bars WHERE instrument IN ('ESU6','NQU6') AND timestamp >= '2026-06-15') q WHERE mv IS NOT NULL GROUP BY 1 ORDER BY 1;"
```

```
 instrument |   n   |  p50  |  p75  | p90  | p95  |  p99  
------------+-------+-------+-------+------+------+-------
 ESU6       | 58799 |   1.5 |     3 | 5.25 |    7 |    13
 NQU6       | 59095 | 11.25 | 21.75 | 36.5 | 49.5 | 89.25
(2 rows)

```

## Q4

```
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "SELECT instrument, count(*) n, percentile_cont(0.5) within group (order by mv) p50, percentile_cont(0.75) within group (order by mv) p75, percentile_cont(0.9) within group (order by mv) p90, percentile_cont(0.95) within group (order by mv) p95, percentile_cont(0.99) within group (order by mv) p99 FROM (SELECT instrument, abs(close - lag(close,15) over (partition by instrument order by timestamp)) mv FROM public.minute_bars WHERE instrument IN ('ESU6','NQU6') AND timestamp >= '2026-06-15') q WHERE mv IS NOT NULL GROUP BY 1 ORDER BY 1;"
```

```
 instrument |   n   |  p50  | p75  |  p90  |  p95  |        p99         
------------+-------+-------+------+-------+-------+--------------------
 ESU6       | 58789 |  2.75 | 5.25 |  8.75 | 12.25 |              23.25
 NQU6       | 59085 | 19.75 |   38 | 64.25 | 87.25 | 158.03999999999905
(2 rows)

```

## Q5

```
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "SELECT instrument, count(*) n, percentile_cont(0.5) within group (order by mv) p50, percentile_cont(0.75) within group (order by mv) p75, percentile_cont(0.9) within group (order by mv) p90, percentile_cont(0.95) within group (order by mv) p95, percentile_cont(0.99) within group (order by mv) p99 FROM (SELECT instrument, abs(close - lag(close,30) over (partition by instrument order by timestamp)) mv FROM public.minute_bars WHERE instrument IN ('ESU6','NQU6') AND timestamp >= '2026-06-15') q WHERE mv IS NOT NULL GROUP BY 1 ORDER BY 1;"
```

```
 instrument |   n   |  p50  | p75  |  p90  |  p95   |  p99   
------------+-------+-------+------+-------+--------+--------
 ESU6       | 58774 |  3.75 | 7.25 | 12.75 |   17.5 |  32.75
 NQU6       | 59070 | 28.25 | 54.5 |  92.5 | 125.25 | 232.75
(2 rows)

```

## Q6

```
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "SELECT instrument, count(*) n, percentile_cont(0.5) within group (order by mv) p50, percentile_cont(0.75) within group (order by mv) p75, percentile_cont(0.9) within group (order by mv) p90, percentile_cont(0.95) within group (order by mv) p95, percentile_cont(0.99) within group (order by mv) p99 FROM (SELECT instrument, abs(close - lag(close,60) over (partition by instrument order by timestamp)) mv FROM public.minute_bars WHERE instrument IN ('ESU6','NQU6') AND timestamp >= '2026-06-15') q WHERE mv IS NOT NULL GROUP BY 1 ORDER BY 1;"
```

```
 instrument |   n   | p50  |  p75  | p90 |  p95   |        p99         
------------+-------+------+-------+-----+--------+--------------------
 ESU6       | 58744 | 5.25 |  10.5 |  19 |     26 |                 44
 NQU6       | 59040 | 40.5 | 77.75 | 133 | 178.75 | 330.15250000000015
(2 rows)

```

## Q7

```
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "SELECT instrument, timeframe, count(*) n, percentile_cont(0.5) within group (order by abs(delta)) p50, percentile_cont(0.95) within group (order by abs(delta)) p95, percentile_cont(0.99) within group (order by abs(delta)) p99 FROM public.delta_metrics WHERE instrument IN ('ESU6','NQU6') GROUP BY 1,2 ORDER BY 1,2;"
```

```
 instrument | timeframe |   n    | p50 | p95  |        p99        
------------+-----------+--------+-----+------+-------------------
 ESU6       | 10m       | 505812 | 129 |  953 |              1867
 ESU6       | 15m       | 505812 | 162 | 1148 |              2381
 ESU6       | 1h        | 505812 | 350 | 2237 | 4131.890000000014
 ESU6       | 30m       | 505812 | 233 | 1589 |              2717
 ESU6       | 4h        | 505812 | 627 | 5365 |              7616
 ESU6       | 5m        | 505812 |  84 |  684 |              1328
 ESU6       | 8h        | 505812 | 816 | 5948 |              9553
 NQU6       | 10m       | 614822 |  90 |  469 |               927
 NQU6       | 15m       | 614822 | 114 |  583 |              1139
 NQU6       | 1h        | 614822 | 226 | 1189 |              2163
 NQU6       | 30m       | 614822 | 165 |  812 |              1638
 NQU6       | 4h        | 614822 | 411 | 2203 |              4246
 NQU6       | 5m        | 614822 |  61 |  324 |               640
 NQU6       | 8h        | 614822 | 531 | 2734 |              4058
(14 rows)

```

## Q8

Bound used: `ts >= now() - interval '1 day'` added to the original query's WHERE clause, run against `public.bbo_quotes` (a 31-chunk hypertable, primary key `(ts, instrument)`, indexed on `ts DESC`). Run last, single line, per the mid-task procedure change; the original query as given carried no time filter and was scanning the full table (measured row count for ESU6+NQU6 with no bound: 58,159,302 + 112,033,431 = 170,192,733 rows) when it was superseded by this bounded run.

```
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "SELECT instrument, count(*) n, percentile_cont(0.5) within group (order by (ask-bid)) spr_p50, percentile_cont(0.95) within group (order by (ask-bid)) spr_p95, percentile_cont(0.5) within group (order by bid_size) bid_p50, percentile_cont(0.95) within group (order by bid_size) bid_p95, percentile_cont(0.5) within group (order by ask_size) ask_p50, percentile_cont(0.95) within group (order by ask_size) ask_p95 FROM public.bbo_quotes WHERE instrument IN ('ESU6','NQU6') AND ts >= now() - interval '1 day' GROUP BY 1 ORDER BY 1;"
```

```
 instrument |   n    | spr_p50 | spr_p95 | bid_p50 | bid_p95 | ask_p50 | ask_p95 
------------+--------+---------+---------+---------+---------+---------+---------
 ESU6       | 397427 |    0.25 |     0.5 |      16 |      30 |      16 |      31
 NQU6       | 897180 |       1 |    1.25 |       1 |       4 |       1 |       4
(2 rows)

```

## Q9

```
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "SELECT instrument, round(100.0*sum(volume) filter (where volume >= 36)/sum(volume),2) share_ge_36, round(100.0*sum(volume) filter (where volume >= 13)/sum(volume),2) share_ge_13, round(100.0*count(*) filter (where volume >= 36)/count(*),4) pct_prints_ge_36, round(100.0*count(*) filter (where volume >= 13)/count(*),4) pct_prints_ge_13 FROM public.trades WHERE instrument IN ('ESU6','NQU6') GROUP BY 1 ORDER BY 1;"
```

```
 instrument | share_ge_36 | share_ge_13 | pct_prints_ge_36 | pct_prints_ge_13 
------------+-------------+-------------+------------------+------------------
 ESU6       |       19.04 |       22.88 |           0.2529 |           0.5568
 NQU6       |        1.24 |        4.81 |           0.0238 |           0.2596
(2 rows)

```

## Q10

```
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "SELECT src, instrument, round(avg(n),1) mean_per_day, min(n) mn, max(n) mx, count(*) days FROM (SELECT 'large_trades' src, instrument, ts::date d, count(*) n FROM public.large_trade_alerts WHERE instrument IN ('ESU6','NQU6') GROUP BY 1,2,3 UNION ALL SELECT 'svi', instrument, ts::date, count(*) FROM public.svi_alerts WHERE instrument IN ('ESU6','NQU6') GROUP BY 1,2,3 UNION ALL SELECT 'absorption', instrument, timestamp::date, count(*) FROM public.absorption_events WHERE instrument IN ('ESU6','NQU6') GROUP BY 1,2,3 UNION ALL SELECT 'sweeps', instrument, timestamp::date, count(*) FROM public.sweep_events WHERE instrument IN ('ESU6','NQU6') GROUP BY 1,2,3) q GROUP BY 1,2 ORDER BY 1,2;"
```

```
     src      | instrument | mean_per_day | mn | mx  | days 
--------------+------------+--------------+----+-----+------
 absorption   | ESU6       |         10.4 |  1 |  31 |   19
 absorption   | NQU6       |          7.7 |  1 |  25 |   21
 large_trades | ESU6       |         88.4 |  1 | 304 |   24
 large_trades | NQU6       |         96.9 |  4 | 252 |   25
 svi          | ESU6       |          5.1 |  1 |  17 |   18
 svi          | NQU6       |          8.0 |  1 |  24 |   21
 sweeps       | ESU6       |         17.4 |  3 |  41 |   19
 sweeps       | NQU6       |         12.5 |  1 |  54 |   20
(8 rows)

```

## Q11

```
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "SELECT symbol, count(*) n, min(fetched_at)::date d0, max(fetched_at)::date d1, round(avg(oi_coverage)::numeric,3) avg_oi_coverage, count(*) filter (where gex_basis='oi') basis_oi, count(*) filter (where gex_basis<>'oi') basis_other FROM booksmart_data.options_snapshots WHERE symbol IN ('ES','NQ') GROUP BY 1 ORDER BY 1;"
```

```
 symbol |  n  |     d0     |     d1     | avg_oi_coverage | basis_oi | basis_other 
--------+-----+------------+------------+-----------------+----------+-------------
 ES     | 896 | 2026-07-20 | 2026-08-17 |           0.997 |      896 |           0
 NQ     | 238 | 2026-07-20 | 2026-08-14 |           0.918 |      238 |           0
(2 rows)

```

## Q12

```
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "SELECT underlying, round(avg(n),1) mean_per_day, min(n) mn, max(n) mx, count(*) days FROM (SELECT underlying, ts::date d, count(*) n FROM booksmart_data.uoa_alerts WHERE underlying IN ('ES','NQ') GROUP BY 1,2) q GROUP BY 1 ORDER BY 1;"
```

```
 underlying | mean_per_day | mn |  mx  | days 
------------+--------------+----+------+------
 ES         |       1472.7 |  1 | 5870 |   25
 NQ         |        382.5 |  2 | 1989 |   20
(2 rows)

```
