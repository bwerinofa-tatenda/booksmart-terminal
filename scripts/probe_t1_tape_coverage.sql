-- T1 tape coverage: how much of the tape reaches Python, and is what arrives biased?
--
-- Run from the host:
--   Get-Content scripts/probe_t1_tape_coverage.sql -Raw |
--     docker compose -p booksmart exec -T timescaledb psql -U booksmart -d booksmart
--
-- Connect with `-d booksmart`. `booksmart_data` is a SCHEMA inside that database, not a
-- database name, so `psql -d booksmart_data` fails. The tables read below (`trades`,
-- `minute_bars`) live in `public`.
--
-- READ QUERY 0 FIRST. `minute_bars` is a union of two DISJOINT sources: measured
-- 2026-08-12, history and live share ZERO minutes on all three instruments. The history
-- plant backfills precisely the minutes the live feed did not cover. So a source-blind
-- denominator sums minutes the live tape was never meant to have, and any ratio taken
-- against it understates the tape. Always filter on `source`.

\pset numericlocale off

\echo '== Q0: are the two minute_bars sources disjoint? (if BOTH_mins is 0, never pool them) =='
with h as (
  select distinct instrument, timestamp as m from minute_bars
  where source = 'history' and timestamp >= now() - interval '48 hours'
),
l as (
  select distinct instrument, timestamp as m from minute_bars
  where source = 'live' and timestamp >= now() - interval '48 hours'
)
select coalesce(h.instrument, l.instrument)            as instrument,
       count(*) filter (where h.m is not null)         as history_mins,
       count(*) filter (where l.m is not null)         as live_mins,
       count(*) filter (where h.m is not null and l.m is not null) as both_mins
from h
full outer join l on h.instrument = l.instrument and h.m = l.m
group by 1 order by 1;

\echo ''
\echo '== Q1: is the received tape SIZE-BIASED? (compare vol_pct against cnt_pct) =='
-- Computed only over minutes both producers cover, so this isolates within-minute loss.
-- vol_pct ~= cnt_pct, and our_avg_size ~= exch_avg_size, means whole prints are lost
-- without regard to size, which is what volume-anchored calibration needs to know.
with t as (
  select instrument, date_trunc('minute', ts) as m,
         sum(volume)::bigint as v, count(*)::bigint as c
  from trades where source = 'live' and ts >= now() - interval '24 hours'
  group by 1, 2
),
b as (
  select instrument, timestamp as m, volume::bigint as v, num_trades::bigint as c
  from minute_bars
  where source = 'live' and timestamp >= now() - interval '24 hours'
    and volume > 0 and num_trades > 0
)
select b.instrument,
       count(*)                                                as mins,
       round(100.0 * sum(t.v) / nullif(sum(b.v), 0), 1)         as vol_pct,
       round(100.0 * sum(t.c) / nullif(sum(b.c), 0), 1)         as cnt_pct,
       round(sum(t.v)::numeric / nullif(sum(t.c), 0), 2)        as our_avg_size,
       round(sum(b.v)::numeric / nullif(sum(b.c), 0), 2)        as exch_avg_size
from b join t on t.instrument = b.instrument and t.m = b.m
group by 1 order by 1;

\echo ''
\echo '== Q2: decompose the shortfall into DARK MINUTES vs WITHIN-MINUTE loss =='
-- The two terms multiply to OVERALL_pct: (1 - pct_vol_lost_to_dark) * within_minute_pct.
-- CAVEAT: this is conditional on a LIVE BAR existing, and the live bar feed has its own
-- gaps (live_bar_reconnects was 17). Minutes where the bar feed AND the tape were both
-- down are invisible here, so mins_dark is a LOWER BOUND on total absence. The size-bias
-- conclusion in Q1 is unaffected, being computed inside covered minutes.
with b as (
  select instrument, timestamp as m, volume::bigint as v, num_trades::bigint as c
  from minute_bars
  where source = 'live' and timestamp >= now() - interval '24 hours' and volume > 0
),
t as (
  select instrument, date_trunc('minute', ts) as m,
         sum(volume)::bigint as v, count(*)::bigint as c
  from trades where source = 'live' and ts >= now() - interval '24 hours'
  group by 1, 2
)
select b.instrument,
       count(*)                                                      as bar_mins,
       count(*) - count(t.m)                                         as mins_dark,
       round(100.0 * count(t.m) / count(*), 1)                       as pct_mins_covered,
       round(100.0 * sum(b.v) filter (where t.m is null)
             / nullif(sum(b.v), 0), 1)                               as pct_vol_lost_to_dark,
       round(100.0 * sum(t.v)
             / nullif(sum(b.v) filter (where t.m is not null), 0), 1) as within_minute_pct,
       round(100.0 * coalesce(sum(t.v), 0) / nullif(sum(b.v), 0), 1) as overall_pct
from b
left join t on t.instrument = b.instrument and t.m = b.m
group by 1 order by 1;
