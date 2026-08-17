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
