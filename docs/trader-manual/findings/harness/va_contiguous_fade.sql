\pset footer off
\timing on

-- DOES THE VALUE-AREA CONSTRUCTION CHANGE C-087?
-- The second of the two follow-ups the value-area study records as owed.
--
-- C-087 measured the fade against a value area drawn as the 15th to 85th percentile of
-- volume walking price upward. It states that as an approximation of the classic contiguous
-- band and says the classic band would settle whether the approximation matters.
--
-- FOUR DEFINITIONS, one variable moving between each pair.
--   p_typical  percentile band, one price per minute bar. This IS C-087. It is the baseline.
--   c_typical  contiguous band, same histogram. This answers the registered question literally.
--   p_spread   percentile band, volume spread across each bar's range. Histogram alone.
--   c_spread   contiguous band, spread histogram. Both changes together.
--
-- WHY THE SPREAD HISTOGRAM IS HERE. The classic band grows outward from the point of control.
-- Under the typical-price histogram the point of control holds 1.6 to 2.9 percent of the day's
-- volume on 4 to 10 bars out of 388, so it is the mode of a nearly flat histogram. Comparing
-- contiguous against percentile on that histogram alone would test a band grown from noise.
-- The spread histogram is 1.8 to 6.3 times denser.
--
-- WHAT COUNTS, WRITTEN BEFORE THE QUERY IS RUN.
--   1. All four definitions agree inside their own standard errors. Then the construction does
--      not matter, and C-087's stated approximation is discharged.
--   2. They disagree by more than that. Then the approximation is load-bearing, C-087's caveat
--      is real, and the densest construction becomes the definition of record for later work.
-- NO CELL HERE CAN CREATE A CLAIM. Four definitions on the same rows are four looks at one
-- sample. A cell that clears zero under one definition and not another is evidence about the
-- definition, and it is evidence against the stability of the cell.

drop table if exists research.va_defs;
create table research.va_defs as
select 'p_typical' as defn, product, instrument, d_et, val_p as val, vah_p as vah
  from research.value_areas_x where hist='typical'
union all
select 'c_typical', product, instrument, d_et, val_c, vah_c
  from research.value_areas_x where hist='typical'
union all
select 'p_spread', product, instrument, d_et, val_p, vah_p
  from research.value_areas_x where hist='spread'
union all
select 'c_spread', product, instrument, d_et, val_c, vah_c
  from research.value_areas_x where hist='spread';

create index on research.va_defs (defn, instrument, d_et);

\echo '=== 1. How far apart are the bands, in units of the C-053 noise floor? ==='
\echo 'A difference under one floor cannot move a barrier race whose target IS one floor.'
with base as (
  select product, instrument, d_et, val, vah,
         case when product='ES' then 15.50 when product='GC' then 11.60 else 100.25 end as d
  from research.va_defs where defn='p_typical'
),
cmp as (
  select x.defn, b.product,
         abs(x.val - b.val) / b.d as dval,
         abs(x.vah - b.vah) / b.d as dvah,
         (x.vah - x.val) / b.d as width,
         (b.vah - b.val) / b.d as base_width
  from research.va_defs x
  join base b on b.instrument = x.instrument and b.d_et = x.d_et
  where x.defn <> 'p_typical'
)
select defn, product, count(*) as days,
       round(avg(base_width)::numeric,2) as baseline_width_floors,
       round(avg(width)::numeric,2) as this_width_floors,
       round((percentile_cont(0.5) within group (order by dval))::numeric,2) as med_val_shift,
       round((percentile_cont(0.5) within group (order by dvah))::numeric,2) as med_vah_shift,
       round(100.0*count(*) filter (where dval > 1 or dvah > 1)/count(*),0) as pct_days_over_one_floor
from cmp group by defn, product order by product, defn;

\echo ''
\echo '=== 2. Build the fade anchors for every definition ==='
drop table if exists research.va_fade_x;
create table research.va_fade_x as
with bars as (
    select case when m.instrument like 'GC%' then 'GC'
                when m.instrument like 'ES%' then 'ES' else 'NQ' end as product,
           m.instrument, m.timestamp,
           (m.timestamp at time zone 'America/New_York')::date as d_et,
           m.close
    from minute_bars m
    join research.front_month f
      on f.instrument = m.instrument
     and (m.timestamp at time zone 'America/New_York')::date between f.valid_from and f.valid_to
    where m.source = 'history'
      and (m.timestamp at time zone 'America/New_York')::time >= time '09:30'
      and (m.timestamp at time zone 'America/New_York')::time <  time '16:00'
),
pv as (
    select defn, instrument, d_et,
           lag(val) over (partition by defn, instrument order by d_et) as pval,
           lag(vah) over (partition by defn, instrument order by d_et) as pvah
    from research.va_defs
),
tagged as (
    select b.*, p.defn, p.pval, p.pvah,
           case when b.close > p.pvah then 'above'
                when b.close < p.pval  then 'below'
                else 'inside' end as loc
    from bars b
    join pv p on p.instrument = b.instrument and p.d_et = b.d_et
    where p.pval is not null
),
crossed as (
    select t.*, lag(loc) over (partition by defn, instrument, d_et order by timestamp) as prev_loc
    from tagged t
),
anch as (
    select defn, product, instrument, d_et, timestamp as t0, close as entry, loc,
           case when loc = 'above' then 'fade SHORT' else 'fade LONG' end as fade_side,
           case when product='ES' then 15.50 when product='GC' then 11.60 else 100.25 end as d
    from crossed
    where prev_loc = 'inside' and loc in ('above','below')
)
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
from anch a;

create index on research.va_fade_x (defn, product, d_et);

\echo ''
\echo '=== 3. Anchor counts. Does the definition change what a crossing even is? ==='
select defn, product, count(*) as crossings, count(distinct d_et) as days,
       count(*) filter (where fade_side='fade LONG') as below_val,
       count(*) filter (where fade_side='fade SHORT') as above_vah
from research.va_fade_x where n180 >= 170 group by defn, product order by product, defn;

\echo ''
\echo '=== 4. THE ANSWER: pooled fade excess over the same day''s own random rate ==='
\echo 'Horizon is three hours, which is C-087''s headline cell.'
with r as (
  select f.*,
    case when f.t_up is not null and (f.t_dn is null or f.t_up < f.t_dn) then 'long'
         when f.t_dn is not null and (f.t_up is null or f.t_dn < f.t_up) then 'short' end as winner
  from research.va_fade_x f where f.n180 >= 170
),
scored as (
  select r.defn, r.product, r.d_et, r.fade_side,
         case when r.fade_side='fade LONG'  then (r.winner='long')
              else (r.winner='short') end as fade_won,
         case when r.fade_side='fade LONG'  then b.base_long else b.base_short end as day_base
  from r join research.day_base b on b.product=r.product and b.d_et=r.d_et
  where r.winner is not null and b.n_base >= 8
),
per_day as (
  select defn, product, d_et, count(*) as n,
         avg(case when fade_won then 100.0 else 0 end) - avg(day_base) as excess
  from scored group by 1,2,3
)
select defn, count(*) as product_days, sum(n) as trades,
       round(avg(excess)::numeric,1) as excess_pp,
       round((stddev_samp(excess)/sqrt(count(*)))::numeric,1) as se,
       round((avg(excess) - 2.0*stddev_samp(excess)/sqrt(count(*)))::numeric,1) as ci_lo,
       round((avg(excess) + 2.0*stddev_samp(excess)/sqrt(count(*)))::numeric,1) as ci_hi
from per_day group by defn order by defn;

\echo ''
\echo '=== 5. THE CELL THAT MATTERS: fade LONG at two and three hours, by definition ==='
\echo 'This is the one cell C-087 leaves not excluded. It ran +11.6 and +11.4 under p_typical.'
\echo 'THE BASELINE IS REBUILT AT THE MATCHING HORIZON, as va_fade_horizons.sql does. A two-hour'
\echo 'fade scored against a three-hour dart is a mismatched comparator and reads about 3 points high.'
with horizons as (select * from (values (120),(180)) as t(mins)),
fade as (
  select h.mins, f.defn, f.product, f.d_et, f.fade_side,
         case when f.fade_side='fade SHORT' then
                (f.t_dn is not null and f.t_dn <= f.t0 + (h.mins||' minutes')::interval
                 and (f.t_up is null or f.t_up > f.t0 + (h.mins||' minutes')::interval or f.t_dn < f.t_up))
              else
                (f.t_up is not null and f.t_up <= f.t0 + (h.mins||' minutes')::interval
                 and (f.t_dn is null or f.t_dn > f.t0 + (h.mins||' minutes')::interval or f.t_up < f.t_dn))
         end as won,
         (least(coalesce(f.t_up,'infinity'::timestamptz), coalesce(f.t_dn,'infinity'::timestamptz))
          <= f.t0 + (h.mins||' minutes')::interval) as resolved
  from research.va_fade_x f cross join horizons h where f.n180 >= 170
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
  select f.mins, f.defn, f.fade_side, f.product, f.d_et, count(*) as n,
         avg(case when f.won then 100.0 else 0 end)
         - avg(case when f.fade_side='fade LONG' then b.base_long else 100.0 - b.base_long end) as excess
  from fade f
  join base b on b.mins=f.mins and b.product=f.product and b.d_et=f.d_et
  where f.resolved and b.n_base >= 8
  group by 1,2,3,4,5
)
select defn, mins as horizon_min, fade_side, count(*) as product_days, sum(n) as trades,
       round(avg(excess)::numeric,1) as excess_pp,
       round((stddev_samp(excess)/sqrt(count(*)))::numeric,1) as se,
       round((avg(excess) - 2.0*stddev_samp(excess)/sqrt(count(*)))::numeric,1) as ci_lo,
       round((avg(excess) + 2.0*stddev_samp(excess)/sqrt(count(*)))::numeric,1) as ci_hi
from per_day group by defn, mins, fade_side order by fade_side, mins, defn;

\echo ''
\echo '=== 6. Day-to-day spread of the fade-LONG excess at two hours, for the power table ==='
with fade as (
  select f.defn, f.product, f.d_et,
         (f.t_up is not null and f.t_up <= f.t0 + interval '120 minutes'
          and (f.t_dn is null or f.t_dn > f.t0 + interval '120 minutes' or f.t_up < f.t_dn)) as won,
         (least(coalesce(f.t_up,'infinity'::timestamptz), coalesce(f.t_dn,'infinity'::timestamptz))
          <= f.t0 + interval '120 minutes') as resolved
  from research.va_fade_x f where f.n180 >= 170 and f.fade_side='fade LONG'
),
base as (
  select b.product, b.d_et,
         100.0*count(*) filter (where b.t_up is not null and b.t_up <= b.t0 + interval '120 minutes'
                                  and (b.t_dn is null or b.t_dn > b.t0 + interval '120 minutes' or b.t_up < b.t_dn))
              / nullif(count(*) filter (where least(coalesce(b.t_up,'infinity'::timestamptz),
                                                    coalesce(b.t_dn,'infinity'::timestamptz))
                                              <= b.t0 + interval '120 minutes'),0) as base_long,
         count(*) filter (where least(coalesce(b.t_up,'infinity'::timestamptz),
                                      coalesce(b.t_dn,'infinity'::timestamptz))
                                <= b.t0 + interval '120 minutes') as n_base
  from research.day_base_t b where b.n180 >= 170 group by b.product, b.d_et
),
per_day as (
  select f.defn, f.product, f.d_et, count(*) as n,
         avg(case when f.won then 100.0 else 0 end) - avg(b.base_long) as excess
  from fade f join base b on b.product=f.product and b.d_et=f.d_et
  where f.resolved and b.n_base >= 8
  group by 1,2,3
)
select defn, count(*) as product_days, round(avg(n)::numeric,1) as trades_per_day,
       round(stddev_samp(excess)::numeric,1) as sd_of_daily_excess
from per_day group by defn order by defn;
