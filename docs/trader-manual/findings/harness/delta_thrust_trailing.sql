\pset footer off
\timing on

-- THE DELTA THRUST WITH A TRAILING FIRING THRESHOLD.
-- The first of the two follow-ups C-089 records as owed.
--
-- WHY. delta_thrust.sql sets each product's firing threshold at that product's own quantile
-- of |thrust10| computed over the WHOLE sample. A trader standing at an anchor in April cannot
-- know July's distribution, so the in-sample threshold decides which anchors fire using
-- information that did not exist yet. C-089 states this against itself and defers the fix.
-- This is the fix.
--
-- EXACTLY ONE THING CHANGES. The threshold pool is restricted to sessions strictly before the
-- anchor's own session. Trigger, direction, barriers, horizon, grid, completeness gate and
-- comparator are all identical to delta_thrust.sql, so any difference in the answer is
-- attributable to the threshold and to nothing else.
--
-- THE WINDOW, FIXED HERE BEFORE THE QUERY IS RUN.
-- At most the 20 most recent prior sessions of the same product. At least 10, so an anchor
-- whose product has fewer than 10 prior sessions does not trade at all. Twenty sessions carry
-- roughly 520 grid anchors, which puts the p95 at about the 26th largest observation. That is
-- estimable. Ten is the warm-up floor and it is chosen for sample, not for outcome: a flat
-- 20-session warm-up would leave ES and NQ with 10 tradeable sessions each out of 30, which
-- answers nothing. The expected cost is stated in advance: ES and NQ lose their first 10
-- sessions, gold loses its first 10 of 85.
--
-- RESIDUAL LOOK-AHEAD, STATED. The threshold pool keeps the n180 >= 170 completeness gate, so
-- it is the same pool as the original with the window applied. That gate is not knowable at the
-- anchor. It is kept because changing two things at once would make the comparison unreadable,
-- and because a completeness gate is a data-quality filter rather than an outcome. It is a
-- second-order concern next to the in-sample quantile and it is not fixed here.
--
-- WHAT COUNTS, WRITTEN BEFORE THE QUERY IS RUN.
-- This repairs the method of a null. It is not a new search. The question is whether the null
-- survives an honest threshold, and there are only two readings:
--   1. The pooled excess still covers zero at every quantile, and gold's p95 cell still covers
--      zero. Then C-089 stands as written and the owed follow-up is discharged.
--   2. Some cell now clears zero. That is NOT a finding. It is the third look at the same rows,
--      after the in-sample run and after the per-product split, and the chance-survivor
--      arithmetic in delta_thrust.sql applies to it unchanged. Such a cell goes into the gold
--      pre-registration as a second arm to be tested on data that does not exist yet.
-- No cell in this script can create a claim. It can only remove one.

drop table if exists research.thrust_tw;

create temp table grid_tw as
with bars as (
    select case when m.instrument like 'GC%' then 'GC'
                when m.instrument like 'ES%' then 'ES' else 'NQ' end as product,
           m.instrument, m.timestamp,
           (m.timestamp at time zone 'America/New_York')::date as d_et,
           (m.timestamp at time zone 'America/New_York')::time as t_et,
           m.close,
           coalesce(m.ask_volume,0) - coalesce(m.bid_volume,0) as delta
    from minute_bars m
    join research.front_month f
      on f.instrument = m.instrument
     and (m.timestamp at time zone 'America/New_York')::date between f.valid_from and f.valid_to
    where m.source = 'history'
),
rolled as (
    select *,
      sum(delta) over w as thrust10,
      count(*)   over w as bars10
    from bars
    window w as (partition by instrument order by timestamp
                 range between interval '9 minutes' preceding and current row)
)
select product, instrument, d_et, timestamp as t0, close as entry, thrust10,
       case when product='ES' then 15.50 when product='GC' then 11.60 else 100.25 end as d
from rolled
where t_et >= time '09:30' and t_et < time '16:00'
  and extract(minute from t_et)::int % 15 = 0
  and bars10 = 10;

create index on grid_tw (instrument, t0);

create temp table scanned_tw as
select g.*,
  (select min(b.timestamp) from minute_bars b
     where b.instrument = g.instrument and b.source='history'
       and b.timestamp > g.t0 and b.timestamp <= g.t0 + interval '180 minutes'
       and b.high >= g.entry + g.d) as t_up,
  (select min(b.timestamp) from minute_bars b
     where b.instrument = g.instrument and b.source='history'
       and b.timestamp > g.t0 and b.timestamp <= g.t0 + interval '180 minutes'
       and b.low  <= g.entry - g.d) as t_dn,
  (select count(*) from minute_bars b
     where b.instrument = g.instrument and b.source='history'
       and b.timestamp > g.t0 and b.timestamp <= g.t0 + interval '180 minutes') as n180
from grid_tw g;

-- Session index per product, over the same gated pool the original used.
create temp table sess_tw as
select product, d_et, row_number() over (partition by product order by d_et) as si
from (select distinct product, d_et from scanned_tw where n180 >= 170) s;

-- The trailing threshold: quantiles over the prior 10 to 20 sessions, this session excluded.
create temp table thr_tw as
select a.product, a.d_et, a.si,
       count(distinct s.d_et) as win_sessions,
       count(*) as win_anchors,
       percentile_cont(0.75) within group (order by abs(sc.thrust10)) as p75,
       percentile_cont(0.90) within group (order by abs(sc.thrust10)) as p90,
       percentile_cont(0.95) within group (order by abs(sc.thrust10)) as p95
from sess_tw a
join sess_tw s
  on s.product = a.product and s.si between a.si - 20 and a.si - 1
join scanned_tw sc
  on sc.product = s.product and sc.d_et = s.d_et and sc.n180 >= 170
group by 1,2,3;

create table research.thrust_tw as
select s.product, s.instrument, s.d_et, s.t0, s.entry, s.thrust10, s.n180,
       t.win_sessions, t.win_anchors, t.p75, t.p90, t.p95,
       case when s.thrust10 > 0 then 'long' else 'short' end as thrust_dir,
       case when s.t_up is not null and (s.t_dn is null or s.t_up < s.t_dn) then 'long'
            when s.t_dn is not null and (s.t_up is null or s.t_dn < s.t_up) then 'short' end as winner
from scanned_tw s
join thr_tw t on t.product = s.product and t.d_et = s.d_et
where s.n180 >= 170
  and t.win_sessions >= 10;

alter table research.thrust_tw add column thrust_won boolean;
update research.thrust_tw set thrust_won = (winner = thrust_dir) where winner is not null;

\echo '=== 0. What the trailing threshold cost in sample, and how much it moves ==='
select product,
       count(*) as anchors, count(distinct d_et) as tradeable_days,
       min(win_sessions) as min_window, max(win_sessions) as max_window,
       round(min(p95)::numeric,0) as p95_min, round(avg(p95)::numeric,0) as p95_mean,
       round(max(p95)::numeric,0) as p95_max,
       count(*) filter (where winner is null) as unresolved_3h
from research.thrust_tw group by product order by product;

\echo ''
\echo '=== 0b. Side by side against the in-sample threshold, so the cost is visible ==='
select t.product,
       count(distinct t.d_et) as in_sample_days,
       (select count(distinct d_et) from research.thrust_tw w where w.product=t.product) as trailing_days,
       round(max(t.p95)::numeric,0) as in_sample_p95,
       (select round(avg(p95)::numeric,0) from research.thrust_tw w where w.product=t.product) as trailing_p95_mean
from research.thrust t group by t.product order by t.product;

\echo ''
\echo '=== 1. THE RESULT, per product. Excess over the same day''s own random rate. ==='
with fired as (
  select t.*, case when t.thrust_dir='long' then b.base_long else b.base_short end as day_base
  from research.thrust_tw t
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
         avg(case when thrust_won then 100.0 else 0 end) - avg(day_base) as excess,
         avg(case when thrust_won then 100.0 else 0 end) as win
  from lvl group by 1,2,3
)
select q, product, count(*) as days, sum(n) as trades,
       round(avg(win)::numeric,1) as thrust_win_pct,
       round(avg(excess)::numeric,1) as excess_pp,
       round((stddev_samp(excess)/sqrt(count(*)))::numeric,1) as se,
       round((avg(excess) - 2.0*stddev_samp(excess)/sqrt(count(*)))::numeric,1) as ci_lo,
       round((avg(excess) + 2.0*stddev_samp(excess)/sqrt(count(*)))::numeric,1) as ci_hi
from per_day group by q, product order by q, product;

\echo ''
\echo '=== 2. POOLED by quantile. This is the cell the pre-registration named. ==='
with fired as (
  select t.*, case when t.thrust_dir='long' then b.base_long else b.base_short end as day_base
  from research.thrust_tw t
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
         avg(case when thrust_won then 100.0 else 0 end) - avg(day_base) as excess,
         avg(case when thrust_won then 100.0 else 0 end) as win
  from lvl group by 1,2,3
)
select q, count(*) as product_days, sum(n) as trades,
       round(avg(win)::numeric,1) as thrust_win_pct,
       round(avg(excess)::numeric,1) as excess_pp,
       round((stddev_samp(excess)/sqrt(count(*)))::numeric,1) as se,
       round((avg(excess) - 2.0*stddev_samp(excess)/sqrt(count(*)))::numeric,1) as ci_lo,
       round((avg(excess) + 2.0*stddev_samp(excess)/sqrt(count(*)))::numeric,1) as ci_hi
from per_day group by q order by q;

\echo ''
\echo '=== 3. The per-day standard deviation of excess, which the pre-registrations need ==='
\echo 'This is the input to the power table. It is a measurement of noise, not a result.'
with fired as (
  select t.*, case when t.thrust_dir='long' then b.base_long else b.base_short end as day_base
  from research.thrust_tw t
  join research.day_base b on b.product=t.product and b.d_et=t.d_et
  where t.winner is not null and b.n_base >= 8 and abs(t.thrust10) >= t.p95
),
per_day as (
  select product, d_et, count(*) as n,
         avg(case when thrust_won then 100.0 else 0 end) - avg(day_base) as excess
  from fired group by 1,2
)
select product, count(*) as days, round(avg(n)::numeric,1) as trades_per_day,
       round(stddev_samp(excess)::numeric,1) as sd_of_daily_excess
from per_day group by product
union all
select 'ALL', count(*), round(avg(n)::numeric,1), round(stddev_samp(excess)::numeric,1)
from per_day;
