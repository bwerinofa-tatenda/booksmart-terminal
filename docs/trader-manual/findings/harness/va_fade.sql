\pset footer off
\timing on

-- THE VALUE-AREA FADE, measured as a trade rather than as a path shape.
--
-- Trade: when price crosses OUT of the prior day's value area during RTH, fade it.
-- Above prior VAH, sell. Below prior VAL, buy. Target and stop both at the C-053
-- RTH noise floor, three-hour limit, first barrier touched wins. This makes the
-- result directly comparable to C-086's random-entry baseline.
--
-- Anchors are CROSSINGS (inside -> outside), not every outside bar. A trend day that
-- leaves value once and never returns contributes one anchor; a rotational day that
-- probes six times contributes six. That is what the trader actually faces.
--
-- The state split is the whole point, and it must be knowable BEFORE the entry, so it
-- is the session's OPEN location against the prior value area, not anything about the close.

drop table if exists research.va_fade;
create table research.va_fade as
with bars as (
    select case when m.instrument like 'GC%' then 'GC'
                when m.instrument like 'ES%' then 'ES' else 'NQ' end as product,
           m.instrument,
           m.timestamp,
           (m.timestamp at time zone 'America/New_York')::date as d_et,
           (m.timestamp at time zone 'America/New_York')::time as t_et,
           extract(hour from (m.timestamp at time zone 'America/New_York'))::int as et_hour,
           m.close
    from minute_bars m
    join research.front_month f
      on f.instrument = m.instrument
     and (m.timestamp at time zone 'America/New_York')::date between f.valid_from and f.valid_to
    where m.source = 'history'
      and (m.timestamp at time zone 'America/New_York')::time >= time '09:30'
      and (m.timestamp at time zone 'America/New_York')::time <  time '16:00'
),
-- prior trading day's value area, per instrument
pv as (
    select instrument, d_et,
           lag(val)  over (partition by instrument order by d_et) as pval,
           lag(vah)  over (partition by instrument order by d_et) as pvah,
           rth_open
    from research.value_areas
),
-- where did TODAY open relative to YESTERDAY's value? known at 09:30.
openloc as (
    select instrument, d_et, pval, pvah,
           case when pval is null then null
                when rth_open > pvah then 'opened ABOVE value'
                when rth_open < pval then 'opened BELOW value'
                else 'opened INSIDE value' end as open_loc
    from pv
),
tagged as (
    select b.*, o.pval, o.pvah, o.open_loc,
           case when b.close > o.pvah then 'above'
                when b.close < o.pval  then 'below'
                else 'inside' end as loc
    from bars b
    join openloc o on o.instrument = b.instrument and o.d_et = b.d_et
    where o.pval is not null
),
crossed as (
    select t.*, lag(loc) over (partition by instrument, d_et order by timestamp) as prev_loc
    from tagged t
),
anch as (
    select product, instrument, d_et, timestamp as t0, t_et, et_hour, close as entry,
           open_loc, pval, pvah, loc,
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

-- Did the FADE win? A fade short wins when the down barrier is hit first.
alter table research.va_fade add column fade_won boolean;
update research.va_fade set fade_won = case
    when fade_side = 'fade SHORT' and t_dn is not null and (t_up is null or t_dn < t_up) then true
    when fade_side = 'fade SHORT' and t_up is not null and (t_dn is null or t_up < t_dn) then false
    when fade_side = 'fade LONG'  and t_up is not null and (t_dn is null or t_up < t_dn) then true
    when fade_side = 'fade LONG'  and t_dn is not null and (t_up is null or t_dn < t_up) then false
    else null end;

\echo '=== Anchor counts ==='
select product, count(*) as crossings, count(distinct d_et) as days,
       count(*) filter (where fade_side='fade SHORT') as above_vah,
       count(*) filter (where fade_side='fade LONG')  as below_val,
       count(*) filter (where fade_won is null) as unresolved_3h
from research.va_fade where n180 >= 170 group by product order by product;

\echo ''
\echo '=== HEADLINE: fade win rate, 3h, resolved only ==='
\echo 'The bar is NOT 50 percent. For gold the drift-adjusted baseline is 46.9 long / 53.1 short (C-086).'
select product, fade_side,
       count(*) filter (where fade_won is not null) as n,
       count(distinct d_et) as days,
       round((100.0*count(*) filter (where fade_won)/nullif(count(*) filter (where fade_won is not null),0))::numeric,1) as fade_win_pct
from research.va_fade where n180 >= 170
group by product, fade_side order by product, fade_side;

\echo ''
\echo '=== THE CONDITIONAL. Split by where the session OPENED against prior value. ==='
\echo 'Known at 09:30 ET, so this is tradeable rather than hindsight.'
select product, open_loc, fade_side,
       count(*) filter (where fade_won is not null) as n,
       count(distinct d_et) as days,
       round((100.0*count(*) filter (where fade_won)/nullif(count(*) filter (where fade_won is not null),0))::numeric,1) as fade_win_pct
from research.va_fade where n180 >= 170
group by product, open_loc, fade_side order by product, open_loc, fade_side;

\echo ''
\echo '=== Gold only, pooled sides, by open location, with day counts ==='
select open_loc,
       count(*) filter (where fade_won is not null) as n,
       count(distinct d_et) as days,
       round((100.0*count(*) filter (where fade_won)/nullif(count(*) filter (where fade_won is not null),0))::numeric,1) as fade_win_pct
from research.va_fade where n180 >= 170 and product='GC'
group by open_loc order by open_loc;

\echo ''
\echo '=== Does the archive claim hold: is the test weaker later in the session? ==='
select case when et_hour < 12 then 'morning 09:30-11:59' else 'afternoon 12:00-16:00' end as part_of_day,
       product,
       count(*) filter (where fade_won is not null) as n,
       round((100.0*count(*) filter (where fade_won)/nullif(count(*) filter (where fade_won is not null),0))::numeric,1) as fade_win_pct
from research.va_fade where n180 >= 170
group by 1,2 order by 2,1;
