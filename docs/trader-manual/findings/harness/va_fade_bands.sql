\pset footer off

-- Two fixes before the fade result can be read.
-- 1. The baseline must be RTH-only, because every fade anchor is RTH. C-086's headline
--    pooled RTH with overnight and is not the right comparator here.
-- 2. Bands must cluster by DAY. 197 gold crossings are 34 days, and crossings on one day
--    share that day's character completely.

\echo '=== 1. RTH-ONLY random baseline, barrier = 1x noise floor, 3h ==='
select product,
       count(*) filter (where side in ('long','short')) as n,
       count(distinct d_et) as days,
       round((100.0*count(*) filter (where side='long')
             /nullif(count(*) filter (where side in ('long','short')),0))::numeric,1) as random_long_win,
       round((100.0*count(*) filter (where side='short')
             /nullif(count(*) filter (where side in ('long','short')),0))::numeric,1) as random_short_win
from (
  select product, d_et, rth,
         case when u1 is not null and (d1 is null or u1 < d1) then 'long'
              when d1 is not null and (u1 is null or d1 < u1) then 'short' else 'none' end as side
  from research.ladder
) x
where rth group by product order by product;

\echo ''
\echo '=== 2. FADE result with DAY-clustered bands (mean of daily rates, t at df=days-1) ==='
with daily as (
    select product, fade_side, d_et,
           100.0*count(*) filter (where fade_won)/nullif(count(*) filter (where fade_won is not null),0) as rate,
           count(*) filter (where fade_won is not null) as n
    from research.va_fade where n180 >= 170
    group by product, fade_side, d_et
    having count(*) filter (where fade_won is not null) > 0
),
agg as (
    select product, fade_side, count(*) as days, sum(n) as trades,
           avg(rate) as mean_rate,
           stddev_samp(rate)/sqrt(count(*)) as se
    from daily group by product, fade_side
)
select product, fade_side, days, trades,
       round(mean_rate::numeric,1) as fade_win_pct,
       round(se::numeric,1) as se,
       round((mean_rate - (case days-1 when 7 then 2.365 when 8 then 2.306 when 9 then 2.262
              when 10 then 2.228 when 11 then 2.201 when 14 then 2.145 when 15 then 2.131
              when 19 then 2.093 when 24 then 2.064 else 2.100 end)*se)::numeric,1) as ci_lo,
       round((mean_rate + (case days-1 when 7 then 2.365 when 8 then 2.306 when 9 then 2.262
              when 10 then 2.228 when 11 then 2.201 when 14 then 2.145 when 15 then 2.131
              when 19 then 2.093 when 24 then 2.064 else 2.100 end)*se)::numeric,1) as ci_hi
from agg order by product, fade_side;

\echo ''
\echo '=== 3. Is a crossing even a rare event, or is this just "price is outside value"? ==='
select product, count(distinct d_et) as days_with_crossings,
       round(avg(c)::numeric,1) as mean_crossings_per_day, max(c) as max_in_one_day
from (select product, d_et, count(*) as c from research.va_fade where n180>=170 group by 1,2) x
group by product order by product;

\echo ''
\echo '=== 4. CONTROL. Does the excursion CONTINUE? Score the BREAKOUT side instead. ==='
\echo 'breakout = the mirror of the fade, so these must sum to 100 on resolved trades.'
select product, fade_side,
       count(*) filter (where fade_won is not null) as n,
       round((100.0*count(*) filter (where not fade_won)/nullif(count(*) filter (where fade_won is not null),0))::numeric,1) as breakout_win_pct
from research.va_fade where n180 >= 170
group by product, fade_side order by product, fade_side;

\echo ''
\echo '=== 5. Sample honesty: how many DAYS carry each conditional cell? ==='
select product, open_loc, fade_side, count(distinct d_et) as days,
       count(*) filter (where fade_won is not null) as trades
from research.va_fade where n180>=170
group by 1,2,3 having count(distinct d_et) >= 5
order by 1,2,3;
