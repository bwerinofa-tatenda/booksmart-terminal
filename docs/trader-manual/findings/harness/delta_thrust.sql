\pset footer off
\timing on

-- RE-MEASURING THE DELTA THRUST (C-022), step 5 of the directional sprint.
--
-- The registered version is unusable as a trade claim for three reasons, all recorded in
-- C-022 itself: it scores "favourable excursion exceeds adverse over 4 hours", which is a
-- path descriptor and not a trade; it has no stop; and its harness is machine-local and
-- uncommitted, so the trigger definition cannot be checked. This rebuilds it as a trade.
--
-- DEFINITION, chosen here because the original cannot be recovered, and stated so it is not
-- mistaken for the original: delta is ask_volume - bid_volume per minute bar. The thrust is
-- the sum of that over the trailing 10 minutes including the anchor bar. Direction is its sign.
--
-- APPROXIMATION, stated: the firing threshold is that product's own quantile of |thrust|
-- computed over the whole sample, which is in-sample selection. A quantile of a broad, stable
-- distribution is a second-order concern next to the sample-size problem below, and the fix is
-- a trailing-window threshold. Recorded as a follow-up, not done here.
--
-- CHANCE-SURVIVOR EXPECTATION, WRITTEN BEFORE THE QUERY IS RUN.
-- Cells produced: 3 products x 3 quantiles (p75, p90, p95) = 9, plus 3 pooled-by-quantile
-- and 1 overall. Day counts run roughly 30 for ES and NQ and 85 for gold, and the day-clustered
-- standard error at those counts has been 8 to 15 points everywhere else in this sprint.
-- So a cell must show an excess of about 20 to 30 points to clear zero. Among 9 cells at a
-- nominal 5% level, roughly 0.5 clear by chance; a single large cell is therefore NOT evidence.
-- What would count: the POOLED result clearing zero, or the same sign and rough size appearing
-- on all three products independently, or a monotone rise from p75 to p95. Anything else is
-- reported as a null regardless of how large the largest cell is.

drop table if exists research.thrust;

create temp table grid as
with bars as (
    select case when m.instrument like 'GC%' then 'GC'
                when m.instrument like 'ES%' then 'ES' else 'NQ' end as product,
           m.instrument, m.timestamp,
           (m.timestamp at time zone 'America/New_York')::date as d_et,
           (m.timestamp at time zone 'America/New_York')::time as t_et,
           m.close, m.volume,
           coalesce(m.ask_volume,0) - coalesce(m.bid_volume,0) as delta,
           coalesce(m.ask_volume,0) + coalesce(m.bid_volume,0) as classified
    from minute_bars m
    join research.front_month f
      on f.instrument = m.instrument
     and (m.timestamp at time zone 'America/New_York')::date between f.valid_from and f.valid_to
    where m.source = 'history'
),
rolled as (
    select *,
      sum(delta)      over w as thrust10,
      sum(classified) over w as classified10,
      count(*)        over w as bars10
    from bars
    window w as (partition by instrument order by timestamp
                 range between interval '9 minutes' preceding and current row)
)
select product, instrument, d_et, timestamp as t0, close as entry, thrust10, classified10, bars10,
       case when product='ES' then 15.50 when product='GC' then 11.60 else 100.25 end as d
from rolled
where t_et >= time '09:30' and t_et < time '16:00'
  and extract(minute from t_et)::int % 15 = 0
  and bars10 = 10;                     -- a full 10-minute lookback, no gaps

create index on grid (instrument, t0);

create table research.thrust as
with scanned as (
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
  from grid g
),
q as (
  select product,
         percentile_cont(0.75) within group (order by abs(thrust10)) as p75,
         percentile_cont(0.90) within group (order by abs(thrust10)) as p90,
         percentile_cont(0.95) within group (order by abs(thrust10)) as p95
  from scanned where n180 >= 170 group by product
)
select s.product, s.instrument, s.d_et, s.t0, s.entry, s.thrust10, s.n180,
       q.p75, q.p90, q.p95,
       case when s.thrust10 > 0 then 'long' else 'short' end as thrust_dir,
       case when s.t_up is not null and (s.t_dn is null or s.t_up < s.t_dn) then 'long'
            when s.t_dn is not null and (s.t_up is null or s.t_dn < s.t_up) then 'short' end as winner
from scanned s join q on q.product = s.product
where s.n180 >= 170;

alter table research.thrust add column thrust_won boolean;
update research.thrust set thrust_won = (winner = thrust_dir) where winner is not null;

\echo '=== 0. What the thresholds actually are, in contracts of net delta over 10 minutes ==='
select product, count(*) as grid_anchors, count(distinct d_et) as days,
       round(max(p75)::numeric,0) as p75, round(max(p90)::numeric,0) as p90, round(max(p95)::numeric,0) as p95,
       count(*) filter (where winner is null) as unresolved_3h
from research.thrust group by product order by product;

\echo ''
\echo '=== 1. THE RESULT: thrust win rate, and excess over the same day''s own random rate ==='
with fired as (
  select t.*, b.base_long, b.base_short,
         case when t.thrust_dir='long' then b.base_long else b.base_short end as day_base
  from research.thrust t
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
\echo '=== 2. POOLED by quantile. This is the cell that decides it, per the pre-registration. ==='
with fired as (
  select t.*, case when t.thrust_dir='long' then b.base_long else b.base_short end as day_base
  from research.thrust t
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
\echo '=== 3. Direction split: is a buy thrust different from a sell thrust? ==='
with fired as (
  select t.*, case when t.thrust_dir='long' then b.base_long else b.base_short end as day_base
  from research.thrust t
  join research.day_base b on b.product=t.product and b.d_et=t.d_et
  where t.winner is not null and b.n_base >= 8 and abs(t.thrust10) >= t.p75
),
per_day as (
  select thrust_dir, product, d_et, count(*) as n,
         avg(case when thrust_won then 100.0 else 0 end) - avg(day_base) as excess,
         avg(case when thrust_won then 100.0 else 0 end) as win
  from fired group by 1,2,3
)
select thrust_dir, count(*) as product_days, sum(n) as trades,
       round(avg(win)::numeric,1) as thrust_win_pct,
       round(avg(excess)::numeric,1) as excess_pp,
       round((stddev_samp(excess)/sqrt(count(*)))::numeric,1) as se,
       round((avg(excess) - 2.0*stddev_samp(excess)/sqrt(count(*)))::numeric,1) as ci_lo,
       round((avg(excess) + 2.0*stddev_samp(excess)/sqrt(count(*)))::numeric,1) as ci_hi
from per_day group by thrust_dir order by thrust_dir;

\echo ''
\echo '=== 4. The FADE of the thrust, because C-022 measured a negative and it may be the real shape ==='
\echo 'This is the exact mirror of section 2, so excess flips sign. Printed so it is not re-discovered later.'
with fired as (
  select t.*, case when t.thrust_dir='long' then b.base_short else b.base_long end as day_base_fade
  from research.thrust t
  join research.day_base b on b.product=t.product and b.d_et=t.d_et
  where t.winner is not null and b.n_base >= 8 and abs(t.thrust10) >= t.p90
),
per_day as (
  select product, d_et, count(*) as n,
         avg(case when thrust_won then 0 else 100.0 end) - avg(day_base_fade) as excess
  from fired group by 1,2
)
select count(*) as product_days, sum(n) as trades,
       round(avg(excess)::numeric,1) as fade_excess_pp,
       round((stddev_samp(excess)/sqrt(count(*)))::numeric,1) as se,
       round((avg(excess) - 2.0*stddev_samp(excess)/sqrt(count(*)))::numeric,1) as ci_lo,
       round((avg(excess) + 2.0*stddev_samp(excess)/sqrt(count(*)))::numeric,1) as ci_hi
from per_day;
