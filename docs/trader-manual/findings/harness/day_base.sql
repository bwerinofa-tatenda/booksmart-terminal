\pset footer off
\timing on

-- Per-product-day random-entry baseline, built to MATCH the fade anchors exactly:
-- same front-month instrument, same RTH window, same C-053 barrier, same 3h limit,
-- same n180 >= 170 completeness gate, same first-touch resolution.
-- Anchors every 15 minutes so each day carries ~26 of them.

drop table if exists research.day_base;

create temp table ba as
with bars as (
    select case when m.instrument like 'GC%' then 'GC'
                when m.instrument like 'ES%' then 'ES' else 'NQ' end as product,
           m.instrument, m.timestamp,
           (m.timestamp at time zone 'America/New_York')::date as d_et,
           (m.timestamp at time zone 'America/New_York')::time as t_et,
           m.close
    from minute_bars m
    join research.front_month f
      on f.instrument = m.instrument
     and (m.timestamp at time zone 'America/New_York')::date between f.valid_from and f.valid_to
    where m.source = 'history'
      and (m.timestamp at time zone 'America/New_York')::time >= time '09:30'
      and (m.timestamp at time zone 'America/New_York')::time <  time '16:00'
)
select product, instrument, d_et, timestamp as t0, close as entry,
       case when product='ES' then 15.50 when product='GC' then 11.60 else 100.25 end as d
from bars
where extract(minute from t_et)::int % 15 = 0;

create index on ba (instrument, t0);

create table research.day_base as
with scanned as (
  select a.*,
    (select min(b.timestamp) from minute_bars b
       where b.instrument = a.instrument and b.source='history'
         and b.timestamp > a.t0 and b.timestamp <= a.t0 + interval '180 minutes'
         and b.high >= a.entry + a.d) as t_up,
    (select min(b.timestamp) from minute_bars b
       where b.instrument = a.instrument and b.source='history'
         and b.timestamp > a.t0 and b.timestamp <= a.t0 + interval '180 minutes'
         and b.low  <= a.entry - a.d) as t_dn,
    (select count(*) from minute_bars b
       where b.instrument = a.instrument and b.source='history'
         and b.timestamp > a.t0 and b.timestamp <= a.t0 + interval '180 minutes') as n180
  from ba a
),
sided as (
  select product, d_et,
         case when t_up is not null and (t_dn is null or t_up < t_dn) then 'long'
              when t_dn is not null and (t_up is null or t_dn < t_up) then 'short' end as winner
  from scanned where n180 >= 170
)
select product, d_et,
       count(*) filter (where winner is not null) as n_base,
       100.0*count(*) filter (where winner='long') /nullif(count(*) filter (where winner is not null),0) as base_long,
       100.0*count(*) filter (where winner='short')/nullif(count(*) filter (where winner is not null),0) as base_short
from sided group by product, d_et;

\echo '=== Baseline coverage per product-day ==='
select product, count(*) as days, round(avg(n_base)::numeric,1) as mean_anchors,
       min(n_base) as min_anchors,
       count(*) filter (where n_base >= 8) as days_with_8plus,
       round(avg(base_long)::numeric,1) as mean_base_long
from research.day_base group by product order by product;

\echo ''
\echo '=== Sanity: pooled baseline should land near the RTH figures already measured ==='
select product,
       round((100.0*sum(n_base*base_long/100.0)/sum(n_base))::numeric,1) as pooled_base_long
from research.day_base group by product order by product;
