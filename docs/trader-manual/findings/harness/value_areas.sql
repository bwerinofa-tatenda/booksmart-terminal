\pset footer off
\timing on

-- Daily RTH value areas from minute bars, front month only.
-- volume_profile_snapshots holds only 11 to 26 days and cannot carry this study.
--
-- APPROXIMATION, stated because it must be: the value area here is the price band between
-- the 15th and 85th percentile of volume, walking price upward, rather than the classic
-- contiguous band grown outward from the POC. For a single-peaked session the two agree
-- closely; for a double distribution the classic method can produce a narrower band.
-- Volume is assigned to each minute's typical price (h+l+c)/3 rounded to the tick.

drop table if exists research.value_areas;
create table research.value_areas as
with b as (
    select case when m.instrument like 'GC%' then 'GC'
                when m.instrument like 'ES%' then 'ES' else 'NQ' end as product,
           m.instrument,
           (m.timestamp at time zone 'America/New_York')::date as d_et,
           (m.timestamp at time zone 'America/New_York')::time as t_et,
           m.open, m.high, m.low, m.close, m.volume,
           (m.high + m.low + m.close) / 3.0 as typ
    from minute_bars m
    join research.front_month f
      on f.instrument = m.instrument
     and (m.timestamp at time zone 'America/New_York')::date between f.valid_from and f.valid_to
    where m.source = 'history'
      and (m.timestamp at time zone 'America/New_York')::time >= time '09:30'
      and (m.timestamp at time zone 'America/New_York')::time <  time '16:00'
),
tick as (
    select b.*, case when product = 'GC' then 0.10 else 0.25 end as tk from b
),
px as (
    select product, instrument, d_et,
           round((typ / tk))::numeric * tk as p,
           sum(volume) as v
    from tick group by 1,2,3,4
),
cum as (
    select px.*,
           sum(v) over (partition by instrument, d_et order by p
                        rows between unbounded preceding and current row) as cv,
           sum(v) over (partition by instrument, d_et) as tv
    from px
),
va as (
    select product, instrument, d_et,
           min(p) filter (where cv >= 0.15 * tv) as val,
           min(p) filter (where cv >= 0.85 * tv) as vah,
           (array_agg(p order by v desc))[1] as poc,
           max(tv) as rth_volume
    from cum group by 1,2,3
),
sess as (
    select product, instrument, d_et,
           count(*) as rth_bars,
           max(high) as rth_high, min(low) as rth_low,
           (array_agg(open order by t_et))[1] as rth_open,
           (array_agg(close order by t_et desc))[1] as rth_close
    from b group by 1,2,3
)
select v.product, v.instrument, v.d_et, v.val, v.vah, v.poc, v.rth_volume,
       s.rth_bars, s.rth_high, s.rth_low, s.rth_open, s.rth_close
from va v join sess s using (product, instrument, d_et)
where s.rth_bars >= 300;

create index on research.value_areas (product, d_et);

\echo '=== Value areas built ==='
select product, count(*) as days, min(d_et) as first_day, max(d_et) as last_day,
       round(avg(vah - val)::numeric,1) as mean_va_width,
       round(avg(rth_high - rth_low)::numeric,1) as mean_rth_range,
       round(avg((vah - val)/nullif(rth_high - rth_low,0))::numeric,2) as va_share_of_range
from research.value_areas group by product order by product;

\echo ''
\echo '=== Sanity: is the POC inside the value area, and value inside the range? ==='
select product,
       count(*) filter (where poc between val and vah) as poc_inside_va,
       count(*) filter (where val >= rth_low and vah <= rth_high) as va_inside_range,
       count(*) as days
from research.value_areas group by product order by product;

\echo ''
\echo '=== Sample rows ==='
select product, d_et, val, poc, vah, rth_low, rth_high
from research.value_areas where product='GC' order by d_et desc limit 5;
