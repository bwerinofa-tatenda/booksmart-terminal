\pset footer off
\timing on

-- ============================================================================
-- MAXIMUM ADVERSE EXCURSION, and overshoot past the stop.
--
-- WHY THIS EXISTS. The risk manual's account is breached on EQUITY, including
-- floating profit and loss, on touch, at any instant. So the account does not
-- care what a trade closed at. It cares about the deepest point the trade ever
-- showed. Nothing in the register measures that. C-055 and C-056 measure
-- FAVOURABLE excursion only.
--
-- Two quantities, one query.
--   (a) WINNERS: how close did a winning trade come to its stop, in units of
--       the stop. Bounded below 1 by construction, because a first-touch
--       winner never touched the stop. Tells you how much of the stop a
--       winning trade actually consumes while it is open.
--   (b) LOSERS: how far past the stop did price trade in the resolving minute,
--       in units of the stop. This is overshoot. An equity snapshot taken
--       during that minute could have seen any price inside the bar, so the
--       bar low IS what the trigger could have seen. C-057 records that
--       slippage is permanently unmeasurable because no fill records exist.
--       Overshoot is a different quantity and it IS measurable from bars.
--
-- PRE-REGISTERED EXPECTATION, written before the query was run, 2026-08-07.
--   Winners' MAE: median near 0.30 to 0.50 of the stop. If it comes back above
--     0.7 then winning trades routinely sit near their stop and the stop is
--     doing far less separating work than Part 8 assumes.
--   Losers' overshoot: median near 0.05 to 0.15 of the stop, with a long right
--     tail. In regular hours all three products are liquid.
--   Difference between products, expressed as a FRACTION of each product's own
--     stop: small. If a product's fractional overshoot is much worse than the
--     others, that is a fact about its book, not about its volatility.
--   What would surprise me: a winners' median above 0.7, or a losers' p95
--     overshoot above 0.5, either of which would mean the stop distance is a
--     poor proxy for the equity draw and position size must be cut further.
--
-- METHOD. Identical anchor set to research.day_base so the two are comparable:
-- front-month only, regular hours 09:30 to 16:00 ET, 15-minute grid, barriers
-- at the rebuilt C-053 30-minute floors, 180-minute limit, first touch
-- resolves, completeness gate n180 >= 170.
--
-- DEPENDS ON research.front_month. Run day_base.sql first if you want the
-- baseline cross-check at the bottom to work.
-- ============================================================================

drop table if exists research.mae;

create temp table mae_anchor as
with bars as (
    select case when m.instrument like 'GC%' then 'GC'
                when m.instrument like 'ES%' then 'ES' else 'NQ' end as product,
           m.instrument, m.timestamp,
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
select product, instrument, timestamp as t0, close as entry,
       case when product='ES' then 15.50 when product='GC' then 11.60 else 100.25 end as d
from bars
where extract(minute from t_et)::int % 15 = 0;

create index on mae_anchor (instrument, t0);

-- First pass: when does each side resolve, and is the window complete.
create temp table mae_res as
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
from mae_anchor a;

create index on mae_res (instrument, t0);

-- Second pass: the deepest adverse price up to and including the resolving bar.
-- LONG trade: adverse is the LOW.  SHORT trade: adverse is the HIGH.
create table research.mae as
with sided as (
  select r.*,
         case when t_up is not null and (t_dn is null or t_up < t_dn) then 'long_win'
              when t_dn is not null and (t_up is null or t_dn < t_up) then 'long_loss'
              end as long_out,
         -- a long resolves at whichever barrier came first
         least(coalesce(t_up, r.t0 + interval '180 minutes'),
               coalesce(t_dn, r.t0 + interval '180 minutes')) as t_end
  from mae_res r
  where r.n180 >= 170
)
select s.product, s.instrument, s.t0,
       (s.t0 at time zone 'America/New_York')::date as d_et,
       s.entry, s.d, s.long_out, s.t_end,
       -- deepest price against a LONG, i.e. the lowest low over the holding window
       (select min(b.low) from minute_bars b
          where b.instrument = s.instrument and b.source='history'
            and b.timestamp > s.t0 and b.timestamp <= s.t_end) as min_low,
       -- deepest price against a SHORT, i.e. the highest high
       (select max(b.high) from minute_bars b
          where b.instrument = s.instrument and b.source='history'
            and b.timestamp > s.t0 and b.timestamp <= s.t_end) as max_high
from sided s
where s.long_out is not null;

\echo ''
\echo '=== Coverage ==='
select product, count(*) as trades, count(distinct d_et) as days,
       count(*) filter (where long_out='long_win')  as long_wins,
       count(*) filter (where long_out='long_loss') as long_losses
from research.mae group by product order by product;

\echo ''
\echo '=== (a) WINNERS: max adverse excursion as a fraction of the stop ==='
\echo '    long winners, adverse = how far below entry price went before the target'
select product, count(*) as n,
       round(percentile_cont(0.50) within group (order by (entry-min_low)/d)::numeric,3) as p50,
       round(percentile_cont(0.75) within group (order by (entry-min_low)/d)::numeric,3) as p75,
       round(percentile_cont(0.90) within group (order by (entry-min_low)/d)::numeric,3) as p90,
       round(percentile_cont(0.95) within group (order by (entry-min_low)/d)::numeric,3) as p95,
       round(max((entry-min_low)/d)::numeric,3) as worst
from research.mae where long_out='long_win' group by product order by product;

\echo ''
\echo '=== (b) LOSERS: overshoot PAST the stop, as a fraction of the stop ==='
\echo '    0.00 means price stopped exactly at the stop. 0.25 means it traded a'
\echo '    further quarter of the stop distance beyond it inside the window.'
select product, count(*) as n,
       round(percentile_cont(0.50) within group (order by ((entry-min_low)/d - 1.0))::numeric,3) as p50,
       round(percentile_cont(0.75) within group (order by ((entry-min_low)/d - 1.0))::numeric,3) as p75,
       round(percentile_cont(0.90) within group (order by ((entry-min_low)/d - 1.0))::numeric,3) as p90,
       round(percentile_cont(0.95) within group (order by ((entry-min_low)/d - 1.0))::numeric,3) as p95,
       round(max((entry-min_low)/d - 1.0)::numeric,3) as worst
from research.mae where long_out='long_loss' group by product order by product;

\echo ''
\echo '=== (c) SHORT side, same two quantities, as a control ==='
\echo '    a short WINS when the down barrier came first; adverse is the HIGH'
select product,
       count(*) filter (where long_out='long_loss') as short_wins,
       round(percentile_cont(0.50) within group (order by (max_high-entry)/d)
             filter (where long_out='long_loss')::numeric,3) as win_mae_p50,
       round(percentile_cont(0.90) within group (order by (max_high-entry)/d)
             filter (where long_out='long_loss')::numeric,3) as win_mae_p90,
       round(percentile_cont(0.50) within group (order by ((max_high-entry)/d - 1.0))
             filter (where long_out='long_win')::numeric,3) as loss_overshoot_p50,
       round(percentile_cont(0.95) within group (order by ((max_high-entry)/d - 1.0))
             filter (where long_out='long_win')::numeric,3) as loss_overshoot_p95
from research.mae group by product order by product;

\echo ''
\echo '=== (d) Sanity: pooled long win rate must land near the known figures ==='
\echo '    expected ES 44.0, GC 45.5, NQ 44.0. If it does not, the anchor set is broken.'
select product,
       round(100.0*count(*) filter (where long_out='long_win')/count(*)::numeric,1) as long_win_pct
from research.mae group by product order by product;
