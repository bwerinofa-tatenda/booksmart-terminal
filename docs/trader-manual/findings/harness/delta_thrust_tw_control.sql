\pset footer off

-- CONTROL FOR delta_thrust_trailing.sql.
--
-- The trailing run changed two things at once and only one of them was intended. The threshold
-- became honest, and the sample fell from 85 gold sessions to 75 because the warm-up consumes
-- the first ten. Gold's p95 cell moved from +8.8 to +3.6 across that change. Either cause would
-- produce the move, so the move on its own says nothing.
--
-- This applies the ORIGINAL in-sample threshold to the SAME sessions the trailing run could
-- trade. Everything else is held. Two readings, fixed before the query runs:
--   1. The control reproduces roughly +8.8 on gold. Then the drop is the threshold, and the
--      in-sample quantile was doing the work.
--   2. The control reproduces roughly +3.6 on gold. Then the drop is the ten lost sessions, and
--      the threshold changed almost nothing. Note that this reading is the one the original
--      harness predicted in its own header.

\echo '=== Control: in-sample threshold, restricted to the trailing run''s tradeable sessions ==='
with keep as (
  select distinct product, d_et from research.thrust_tw
),
fired as (
  select t.*, case when t.thrust_dir='long' then b.base_long else b.base_short end as day_base
  from research.thrust t
  join keep k on k.product = t.product and k.d_et = t.d_et
  join research.day_base b on b.product=t.product and b.d_et=t.d_et
  where t.winner is not null and b.n_base >= 8
),
lvl as (
  select 'p75' as q, * from fired where abs(thrust10) >= p75
  union all select 'p90', * from fired where abs(thrust10) >= p90
  union all select 'p95', * from fired where abs(thrust10) >= p95
),
per_day as (
  select q, product, d_et, count(*) as n,
         avg(case when thrust_won then 100.0 else 0 end) - avg(day_base) as excess
  from lvl group by 1,2,3
)
select q, product, count(*) as days, sum(n) as trades,
       round(avg(excess)::numeric,1) as excess_pp,
       round((stddev_samp(excess)/sqrt(count(*)))::numeric,1) as se,
       round((avg(excess) - 2.0*stddev_samp(excess)/sqrt(count(*)))::numeric,1) as ci_lo,
       round((avg(excess) + 2.0*stddev_samp(excess)/sqrt(count(*)))::numeric,1) as ci_hi
from per_day group by q, product order by q, product;

\echo ''
\echo '=== Same control, pooled ==='
with keep as (
  select distinct product, d_et from research.thrust_tw
),
fired as (
  select t.*, case when t.thrust_dir='long' then b.base_long else b.base_short end as day_base
  from research.thrust t
  join keep k on k.product = t.product and k.d_et = t.d_et
  join research.day_base b on b.product=t.product and b.d_et=t.d_et
  where t.winner is not null and b.n_base >= 8
),
lvl as (
  select 'p75' as q, * from fired where abs(thrust10) >= p75
  union all select 'p90', * from fired where abs(thrust10) >= p90
  union all select 'p95', * from fired where abs(thrust10) >= p95
),
per_day as (
  select q, product, d_et, count(*) as n,
         avg(case when thrust_won then 100.0 else 0 end) - avg(day_base) as excess
  from lvl group by 1,2,3
)
select q, count(*) as product_days, sum(n) as trades,
       round(avg(excess)::numeric,1) as excess_pp,
       round((stddev_samp(excess)/sqrt(count(*)))::numeric,1) as se,
       round((avg(excess) - 2.0*stddev_samp(excess)/sqrt(count(*)))::numeric,1) as ci_lo,
       round((avg(excess) + 2.0*stddev_samp(excess)/sqrt(count(*)))::numeric,1) as ci_hi
from per_day group by q order by q;

\echo ''
\echo '=== How much does the trailing threshold actually move which anchors fire? ==='
\echo 'Agreement between the two thresholds at p95, on the anchors both runs can see.'
select w.product,
       count(*) as anchors,
       count(*) filter (where abs(w.thrust10) >= w.p95 and abs(t.thrust10) >= t.p95) as fire_both,
       count(*) filter (where abs(w.thrust10) >= w.p95 and abs(t.thrust10) <  t.p95) as fire_trailing_only,
       count(*) filter (where abs(w.thrust10) <  w.p95 and abs(t.thrust10) >= t.p95) as fire_insample_only
from research.thrust_tw w
join research.thrust t on t.product=w.product and t.t0=w.t0
group by w.product order by w.product;
