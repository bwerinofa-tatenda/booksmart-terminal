\pset footer off

-- The weighting gap (gold 39.0 trade-weighted against 46.5 day-weighted) says days with more
-- crossings had worse fades. Test it directly, because "how many times has price already left
-- value today" is observable at the moment you decide, which makes it a usable condition.

drop table if exists research.va_ord;
create table research.va_ord as
select f.*,
       row_number() over (partition by product, d_et order by t0) as nth_crossing_today
from research.va_fade f where n180 >= 170;

\echo '=== Fade outcome by which crossing of the day it is (all products pooled) ==='
select case when nth_crossing_today = 1 then '1st'
            when nth_crossing_today = 2 then '2nd'
            when nth_crossing_today = 3 then '3rd'
            when nth_crossing_today between 4 and 6 then '4th to 6th'
            else '7th or later' end as which,
       count(*) filter (where fade_won is not null) as trades,
       count(distinct (product, d_et)) as product_days,
       round((100.0*count(*) filter (where fade_won)
             /nullif(count(*) filter (where fade_won is not null),0))::numeric,1) as fade_win_pct
from research.va_ord group by 1
order by min(nth_crossing_today);

\echo ''
\echo '=== Same, gold only (the only product with enough days) ==='
select case when nth_crossing_today = 1 then '1st'
            when nth_crossing_today = 2 then '2nd'
            when nth_crossing_today = 3 then '3rd'
            when nth_crossing_today between 4 and 6 then '4th to 6th'
            else '7th or later' end as which,
       count(*) filter (where fade_won is not null) as trades,
       count(distinct d_et) as days,
       round((100.0*count(*) filter (where fade_won)
             /nullif(count(*) filter (where fade_won is not null),0))::numeric,1) as fade_win_pct
from research.va_ord where product='GC' group by 1
order by min(nth_crossing_today);

\echo ''
\echo '=== Control: is it the ORDINAL, or just the time of day it implies? ==='
select case when nth_crossing_today = 1 then '1st' else '2nd or later' end as which,
       case when et_hour < 12 then 'morning' else 'afternoon' end as part,
       count(*) filter (where fade_won is not null) as trades,
       round((100.0*count(*) filter (where fade_won)
             /nullif(count(*) filter (where fade_won is not null),0))::numeric,1) as fade_win_pct
from research.va_ord group by 1,2 order by 1,2;

\echo ''
\echo '=== How many days would be needed to settle the fade at plus or minus 5 points? ==='
with daily as (
    select product, fade_side, d_et,
           100.0*count(*) filter (where fade_won)/nullif(count(*) filter (where fade_won is not null),0) as rate
    from research.va_fade where n180 >= 170
    group by product, fade_side, d_et
    having count(*) filter (where fade_won is not null) > 0
)
select product, fade_side, count(*) as days_now,
       round(stddev_samp(rate)::numeric,1) as day_level_sd,
       ceil(power(stddev_samp(rate)/5.0, 2)) as days_needed_for_se5,
       round((ceil(power(stddev_samp(rate)/5.0,2)) / nullif(count(*),0)::numeric),1) as multiple_of_current
from daily group by product, fade_side order by product, fade_side;
