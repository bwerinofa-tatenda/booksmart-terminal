-- Replay of Axis-R over the continuation panels of the week to 2026-09-22.
--
-- Question: of the 31 CONTINUATION_UP / CONTINUATION_DOWN panels since the
-- 2026-09-14T16:35Z deploy, how many would report a delta DIVERGENT verdict
-- with (a) the p95 delta floor removed, (b) the long end cut to 5m-30m, and
-- (c) both. Today's reading is the control: R3 gates the continuation, so a
-- faithful replay of the current rules must return zero.
--
-- Reproduces indicators/delta/reward.py axis_r_verdict and
-- feeds/bars/returns.py BarReturnsProvider.get_returns from stored tape.
-- window_fill_pct is not persisted anywhere and is assumed to pass, so every
-- count below is an UPPER bound on the verdicts that survive.

create temp table ev as
with panels as (
  select id, generated_at, split_part(instrument, ':', 1) as sym, regime
  from booksmart_data.staging_mech_directives
  where generated_at >= timestamptz '2026-09-14T16:35:00Z'
    and regime in ('CONTINUATION_UP', 'CONTINUATION_DOWN')
),
tfs (tf, wsec, dfloor, rfloor) as (values
  ('5m', 300, 200, 5.0), ('10m', 600, 400, 10.0), ('15m', 900, 500, 12.5),
  ('30m', 1800, 600, 15.0), ('1h', 3600, 800, 20.0), ('4h', 14400, 1600, 40.0),
  ('8h', 28800, 1600, 40.0)
),
pt as (
  select p.id, p.generated_at, p.sym, p.regime,
         t.tf, t.wsec, t.dfloor, t.rfloor,
         date_trunc('minute', p.generated_at) as flr
  from panels p cross join tfs t
),
base as (
  select pt.*,
    (select dm.delta from public.delta_metrics dm
       where dm.instrument = pt.sym and dm.timeframe = pt.tf
         and dm.timestamp <= pt.generated_at
         and dm.timestamp > pt.generated_at - interval '120 seconds'
       order by dm.timestamp desc limit 1) as delta,
    (select mb.timestamp from public.minute_bars mb
       where mb.instrument = pt.sym
         and mb.timestamp >= pt.flr - make_interval(secs => pt.wsec)
       order by mb.timestamp asc limit 1) as anchor_ts,
    (select mb.open from public.minute_bars mb
       where mb.instrument = pt.sym
         and mb.timestamp >= pt.flr - make_interval(secs => pt.wsec)
       order by mb.timestamp asc limit 1) as anchor_open,
    (select mb.timestamp from public.minute_bars mb
       where mb.instrument = pt.sym and mb.timestamp < pt.flr
       order by mb.timestamp desc limit 1) as latest_ts,
    (select mb.close from public.minute_bars mb
       where mb.instrument = pt.sym and mb.timestamp < pt.flr
       order by mb.timestamp desc limit 1) as latest_close,
    (select count(*) from public.minute_bars mb
       where mb.instrument = pt.sym
         and mb.timestamp >= pt.flr - make_interval(secs => pt.wsec)
         and mb.timestamp < pt.flr) as bars_in_window
  from pt
),
e as (
  select base.*,
    (latest_close - anchor_open) as returns_points,
    bars_in_window::numeric / (wsec / 60) as coverage,
    extract(epoch from (generated_at - latest_ts)) - 60 as age_s,
    extract(epoch from (latest_ts - anchor_ts)) + 60 as span_s
  from base
)
select * from e;

create temp table v as
  select id, generated_at, sym, regime, tf, delta, returns_points,
    abs(delta) < dfloor as below_floor,
    case
      when delta is null then null
      when anchor_ts is null or latest_ts is null then null
      when coverage < 0.25 then null
      when age_s > 180 then null
      when span_s < 0.75 * wsec then null
      when delta = 0 then 'FLAT'
      when (delta > 0 and returns_points < 0)
        or (delta < 0 and returns_points > 0) then 'DIVERGENT'
      when ((delta > 0 and returns_points > 0)
         or (delta < 0 and returns_points < 0))
        and abs(returns_points) >= rfloor then 'REWARDED'
      else 'UNREWARDED'
    end as verdict
  from ev;

with agg as (
  select id, regime, sym, generated_at,
    bool_or(verdict = 'DIVERGENT' and not below_floor) as control,
    bool_or(verdict = 'DIVERGENT') as a_floor_off_7tf,
    bool_or(verdict = 'DIVERGENT' and not below_floor
            and tf in ('5m', '10m', '15m', '30m')) as b_floor_on_4tf,
    bool_or(verdict = 'DIVERGENT'
            and tf in ('5m', '10m', '15m', '30m')) as c_floor_off_4tf,
    bool_or(verdict = 'DIVERGENT'
            and tf in ('5m', '10m', '15m', '30m', '1h')) as c_plus_1h,
    count(*) filter (where verdict is not null) as tf_evaluable,
    count(*) filter (where verdict is not null and not below_floor)
      as tf_above_floor
  from v group by 1, 2, 3, 4
)
select count(*) as panels,
  count(*) filter (where control) as control_today,
  count(*) filter (where a_floor_off_7tf) as a_floor_off_7tf,
  count(*) filter (where b_floor_on_4tf) as b_floor_on_4tf,
  count(*) filter (where c_floor_off_4tf) as c_floor_off_4tf,
  count(*) filter (where c_plus_1h) as c_plus_1h,
  sum(tf_evaluable) as tf_evaluable,
  sum(tf_above_floor) as tf_above_floor
from agg;

-- Which timeframe carries each new divergence, and how often it is alone.
select tf,
  count(*) filter (where verdict = 'DIVERGENT') as divergent,
  count(*) filter (where verdict = 'DIVERGENT' and below_floor)
    as divergent_below_floor,
  count(*) filter (where verdict is not null) as evaluable,
  count(*) as rows_total
from v group by tf
order by array_position(
  array['5m', '10m', '15m', '30m', '1h', '4h', '8h'], tf);

-- Why a timeframe is unevaluable at all, for the caveat in the plan.
select tf,
  count(*) filter (where delta is null) as no_delta_row,
  count(*) filter (where delta is not null and anchor_ts is null) as no_anchor,
  count(*) filter (where delta is not null and coverage < 0.25) as thin_coverage,
  count(*) filter (where delta is not null and age_s > 180) as stale_bars,
  count(*) filter (where delta is not null and coverage >= 0.25
                     and age_s <= 180 and span_s < 0.75 * wsec) as short_span
from ev group by tf
order by array_position(
  array['5m', '10m', '15m', '30m', '1h', '4h', '8h'], tf);

-- The control's disagreements: a panel the replay calls above-floor DIVERGENT
-- could not have been a continuation, so each one measures the replay's error.
select id, sym, regime, generated_at, tf, delta, returns_points
from v
where verdict = 'DIVERGENT' and not below_floor
order by generated_at, tf;
