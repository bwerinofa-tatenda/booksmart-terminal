\pset footer off
\timing on

-- Closes step 3's own verify condition: report the value-area fade at 30m, 1h and 2h, not only 3h.
--
-- First touch within 180 minutes, restricted to the first N, IS first touch within N. So the fade
-- side is a pure read off research.va_fade. Only the baseline has to be rebuilt, because day_base
-- stored aggregates rather than times.
--
-- ONE CHOICE STATED: the anchor set is held fixed at the 3h completeness gate (n180 >= 170) for
-- every horizon. A 30-minute horizon would admit more anchors under its own gate, but then each
-- horizon would rest on a different sample and the comparison across horizons would confound the
-- horizon with the sample. Same anchors throughout, so the only thing changing is the time limit.
--
-- CHANCE-SURVIVOR EXPECTATION, WRITTEN BEFORE THE QUERY IS RUN.
-- Four horizons, pooled, plus four by side = 12 cells. Day counts fall as the horizon shortens
-- because fewer trades resolve, so standard errors will be WIDER at 30m than at 3h, not narrower.
-- Expect 8 to 20 points of standard error. A cell needs roughly 20 to 40 points to clear zero and
-- about 0.6 of twelve clears by chance. What would count: a monotone trend in excess across the
-- four horizons, in the same direction on both sides. A single short-horizon cell is noise, and
-- the 30m cell is the one most likely to produce a spurious large number because it resolves least.

drop table if exists research.day_base_t;

create temp table bat as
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

create index on bat (instrument, t0);

create table research.day_base_t as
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
from bat a;

\echo '=== 1. How much resolves at each horizon? The fade is unusable where this is low. ==='
select h.mins,
       round((100.0*count(*) filter (where least(coalesce(f.t_up,'infinity'::timestamptz),
                                                 coalesce(f.t_dn,'infinity'::timestamptz))
                                     <= f.t0 + (h.mins || ' minutes')::interval)
             /count(*))::numeric,1) as pct_resolved
from research.va_fade f
cross join (values (30),(60),(120),(180)) as h(mins)
where f.n180 >= 170
group by h.mins order by h.mins;

\echo ''
\echo '=== 2. THE ANSWER: fade excess over the same day''s own rate, at each horizon ==='
with horizons as (select * from (values (30),(60),(120),(180)) as t(mins)),
fade as (
  select h.mins, f.product, f.d_et, f.fade_side,
         case when f.fade_side='fade SHORT' then
                (f.t_dn is not null and f.t_dn <= f.t0 + (h.mins||' minutes')::interval
                 and (f.t_up is null or f.t_up > f.t0 + (h.mins||' minutes')::interval or f.t_dn < f.t_up))
              else
                (f.t_up is not null and f.t_up <= f.t0 + (h.mins||' minutes')::interval
                 and (f.t_dn is null or f.t_dn > f.t0 + (h.mins||' minutes')::interval or f.t_up < f.t_dn))
         end as won,
         (least(coalesce(f.t_up,'infinity'::timestamptz), coalesce(f.t_dn,'infinity'::timestamptz))
          <= f.t0 + (h.mins||' minutes')::interval) as resolved
  from research.va_fade f cross join horizons h where f.n180 >= 170
),
base as (
  select h.mins, b.product, b.d_et,
         100.0*count(*) filter (where b.t_up is not null and b.t_up <= b.t0 + (h.mins||' minutes')::interval
                                  and (b.t_dn is null or b.t_dn > b.t0 + (h.mins||' minutes')::interval or b.t_up < b.t_dn))
              / nullif(count(*) filter (where least(coalesce(b.t_up,'infinity'::timestamptz),
                                                    coalesce(b.t_dn,'infinity'::timestamptz))
                                              <= b.t0 + (h.mins||' minutes')::interval),0) as base_long,
         count(*) filter (where least(coalesce(b.t_up,'infinity'::timestamptz),
                                      coalesce(b.t_dn,'infinity'::timestamptz))
                                <= b.t0 + (h.mins||' minutes')::interval) as n_base
  from research.day_base_t b cross join horizons h where b.n180 >= 170
  group by h.mins, b.product, b.d_et
),
per_day as (
  select f.mins, f.product, f.d_et, count(*) as n,
         avg(case when f.won then 100.0 else 0 end)
         - avg(case when f.fade_side='fade LONG' then b.base_long else 100.0 - b.base_long end) as excess,
         avg(case when f.won then 100.0 else 0 end) as win
  from fade f
  join base b on b.mins=f.mins and b.product=f.product and b.d_et=f.d_et
  where f.resolved and b.n_base >= 8
  group by 1,2,3
)
select mins as horizon_min, count(*) as product_days, sum(n) as trades,
       round(avg(win)::numeric,1) as fade_win_pct,
       round(avg(excess)::numeric,1) as excess_pp,
       round((stddev_samp(excess)/sqrt(count(*)))::numeric,1) as se,
       round((avg(excess) - 2.0*stddev_samp(excess)/sqrt(count(*)))::numeric,1) as ci_lo,
       round((avg(excess) + 2.0*stddev_samp(excess)/sqrt(count(*)))::numeric,1) as ci_hi
from per_day group by mins order by mins;

\echo ''
\echo '=== 3. Same, split by side, because a trend in one side only would be the interesting case ==='
with horizons as (select * from (values (30),(60),(120),(180)) as t(mins)),
fade as (
  select h.mins, f.product, f.d_et, f.fade_side,
         case when f.fade_side='fade SHORT' then
                (f.t_dn is not null and f.t_dn <= f.t0 + (h.mins||' minutes')::interval
                 and (f.t_up is null or f.t_up > f.t0 + (h.mins||' minutes')::interval or f.t_dn < f.t_up))
              else
                (f.t_up is not null and f.t_up <= f.t0 + (h.mins||' minutes')::interval
                 and (f.t_dn is null or f.t_dn > f.t0 + (h.mins||' minutes')::interval or f.t_up < f.t_dn))
         end as won,
         (least(coalesce(f.t_up,'infinity'::timestamptz), coalesce(f.t_dn,'infinity'::timestamptz))
          <= f.t0 + (h.mins||' minutes')::interval) as resolved
  from research.va_fade f cross join horizons h where f.n180 >= 170
),
base as (
  select h.mins, b.product, b.d_et,
         100.0*count(*) filter (where b.t_up is not null and b.t_up <= b.t0 + (h.mins||' minutes')::interval
                                  and (b.t_dn is null or b.t_dn > b.t0 + (h.mins||' minutes')::interval or b.t_up < b.t_dn))
              / nullif(count(*) filter (where least(coalesce(b.t_up,'infinity'::timestamptz),
                                                    coalesce(b.t_dn,'infinity'::timestamptz))
                                              <= b.t0 + (h.mins||' minutes')::interval),0) as base_long,
         count(*) filter (where least(coalesce(b.t_up,'infinity'::timestamptz),
                                      coalesce(b.t_dn,'infinity'::timestamptz))
                                <= b.t0 + (h.mins||' minutes')::interval) as n_base
  from research.day_base_t b cross join horizons h where b.n180 >= 170
  group by h.mins, b.product, b.d_et
),
per_day as (
  select f.mins, f.fade_side, f.product, f.d_et, count(*) as n,
         avg(case when f.won then 100.0 else 0 end)
         - avg(case when f.fade_side='fade LONG' then b.base_long else 100.0 - b.base_long end) as excess
  from fade f
  join base b on b.mins=f.mins and b.product=f.product and b.d_et=f.d_et
  where f.resolved and b.n_base >= 8
  group by 1,2,3,4
)
select mins as horizon_min, fade_side, count(*) as product_days, sum(n) as trades,
       round(avg(excess)::numeric,1) as excess_pp,
       round((stddev_samp(excess)/sqrt(count(*)))::numeric,1) as se,
       round((avg(excess) - 2.0*stddev_samp(excess)/sqrt(count(*)))::numeric,1) as ci_lo,
       round((avg(excess) + 2.0*stddev_samp(excess)/sqrt(count(*)))::numeric,1) as ci_hi
from per_day group by mins, fade_side order by fade_side, mins;
