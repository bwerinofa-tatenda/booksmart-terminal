\pset footer off

-- Rival explanation under test: the ordinal carries no information of its own. Late crossings
-- cluster on trending days, fades lose on trending days, so any trend tell would do the same job.
-- Subtract each product-day's OWN random rate, matched on side. If the trend survives, counting
-- crossings adds information beyond "this is a trend day".

create or replace view research.va_x as
select o.*, b.n_base,
       case when o.fade_side='fade LONG' then b.base_long else b.base_short end as day_base,
       (case when o.fade_won then 100.0 else 0 end)
       - (case when o.fade_side='fade LONG' then b.base_long else b.base_short end) as excess
from research.va_ord o
join research.day_base b on b.product=o.product and b.d_et=o.d_et
where o.fade_won is not null and b.n_base >= 8;

\echo '=== 0. How much of the fade sample survives the baseline requirement? ==='
select (select count(*) from research.va_ord where fade_won is not null) as fade_trades_resolved,
       (select count(*) from research.va_x) as with_day_baseline,
       (select count(distinct (product,d_et)) from research.va_x) as product_days;

\echo ''
\echo '=== 1. Fade EXCESS over the same day''s own random rate, by ordinal (day-clustered) ==='
with per_day as (
  select product, d_et,
         case when nth_crossing_today = 1 then '1 first'
              when nth_crossing_today between 2 and 3 then '2 second or third'
              when nth_crossing_today between 4 and 6 then '3 fourth to sixth'
              else '4 seventh or later' end as bin,
         avg(excess) as excess, count(*) as n
  from research.va_x group by 1,2,3
)
select bin, count(*) as product_days, sum(n) as trades,
       round(avg(excess)::numeric,1) as excess_pp,
       round((stddev_samp(excess)/sqrt(count(*)))::numeric,1) as se,
       round((avg(excess) - 2.0*stddev_samp(excess)/sqrt(count(*)))::numeric,1) as ci_lo,
       round((avg(excess) + 2.0*stddev_samp(excess)/sqrt(count(*)))::numeric,1) as ci_hi
from per_day group by bin order by bin;

\echo ''
\echo '=== 2. Is the ordinal just a proxy for the day''s character? ==='
select case when day_base >= 55 then 'day favoured this side (base 55+)'
            when day_base >= 45 then 'day was neutral (45 to 55)'
            else 'day fought this side (base under 45)' end as day_character,
       count(*) as trades, count(distinct (product,d_et)) as product_days,
       round((100.0*count(*) filter (where fade_won)/count(*))::numeric,1) as fade_win_pct,
       round(avg(day_base)::numeric,1) as day_base_pct,
       round(avg(excess)::numeric,1) as excess_pp,
       round(avg(nth_crossing_today)::numeric,1) as mean_ordinal
from research.va_x group by 1 order by 1;

\echo ''
\echo '=== 3. Paired sign test on EXCESS, early vs late within the SAME day ==='
with pairs as (
  select product, d_et,
         avg(excess) filter (where nth_crossing_today <= 2) as early,
         avg(excess) filter (where nth_crossing_today >= 4) as late
  from research.va_x group by 1,2
)
select count(*) as days_with_both,
       count(*) filter (where early > late) as early_better,
       count(*) filter (where early < late) as late_better,
       count(*) filter (where early = late) as tied,
       round(avg(early - late)::numeric,1) as mean_gap_pp,
       round((stddev_samp(early-late)/sqrt(count(*)))::numeric,1) as se
from pairs where early is not null and late is not null;

\echo ''
\echo '=== 4. FIRST crossing only, excess over the day''s own rate, per product ==='
select product, count(*) as days,
       round((100.0*count(*) filter (where fade_won)/count(*))::numeric,1) as fade_win_pct,
       round(avg(day_base)::numeric,1) as day_base_pct,
       round(avg(excess)::numeric,1) as excess_pp,
       round((stddev_samp(excess)/sqrt(count(*)))::numeric,1) as se
from research.va_x where nth_crossing_today = 1 group by product
union all
select 'ALL', count(*),
       round((100.0*count(*) filter (where fade_won)/count(*))::numeric,1),
       round(avg(day_base)::numeric,1),
       round(avg(excess)::numeric,1),
       round((stddev_samp(excess)/sqrt(count(*)))::numeric,1)
from research.va_x where nth_crossing_today = 1;

\echo ''
\echo '=== 5. And the side split on excess, because the raw trend was a long-side trend ==='
select fade_side,
       case when nth_crossing_today = 1 then '1 first'
            when nth_crossing_today between 2 and 3 then '2 second or third'
            else '3 fourth or later' end as bin,
       count(*) as trades,
       round(avg(day_base)::numeric,1) as day_base_pct,
       round((100.0*count(*) filter (where fade_won)/count(*))::numeric,1) as fade_win_pct,
       round(avg(excess)::numeric,1) as excess_pp
from research.va_x group by 1,2 order by 1,2;
