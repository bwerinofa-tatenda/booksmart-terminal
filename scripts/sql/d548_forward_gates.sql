-- D548 forward gates. Re-runnable versions of the three queries the row's
-- gates need, kept here because the originals were written at a psql prompt
-- and would have died with the session that wrote them.
--
-- Run from PowerShell, never through the Bash tool, which rewrites the
-- container-side path:
--   docker compose --env-file .env.prod -p booksmart exec -T timescaledb \
--     psql -U booksmart -d booksmart -f /tmp/d548_forward_gates.sql
-- or paste one query at a time with -c.
--
-- Two things every query here depends on and neither is guessable:
-- signal_events.signal_id joins to signals.signal_code and NOT to signals.id,
-- and signal_code is a per-product sequence, so the join carries instrument on
-- both sides or one product's outcome is attributed to another's signal.
-- The EP code family carries no entry, stop or targets at all and is excluded
-- rather than filtered later.
--
-- Every query carries the same five-line params block, holding the locked
-- per-product geometry from signals/construction.py: min_t1_ticks 30/10/75
-- against tick 0.10/0.25/0.25, so the floor is GC 3.00, ES 2.50 and NQ 18.75
-- points, and low_risk_cap_ticks is 5/2/12. It is repeated rather than made a
-- temp view because the header above says a query may be pasted alone with
-- -c, and a view created by one -c does not survive into the next.
--
-- signals.instrument carries BOTH GCZ6 and GCZ6:COMEX, so a root is
-- left(split_part(instrument, ':', 1), 2) and never a bare prefix match.
-- signal_attempts.instrument carries only the suffixed form.
--
-- A signal is FLOORED when risk < min_t1_ticks * tick, which is the predicate
-- the gate itself fires on. It is not t1_r > 1.05: that proxy went blind over
-- GC risk of 28.58 to 30.00 ticks, where the 30-tick T1 is only 1.03R.

set time zone 'UTC';

-- Gate 1. D544's null against the ladder as it stands. Re-run once GC has
-- emitted past the D548 deploy: every figure recorded on 2026-09-10 is a
-- projection over rows the OLD geometry produced. Observed is TARGET_HIT at
-- target_index >= 1. The per-signal null for a target at k times risk is
-- 1/(1+k), summed rather than applied flat, because the min_t1_ticks floor
-- puts T2 anywhere from 2R to 13.5R.
with params (sym, tick, min_t1_ticks, low_risk_cap_ticks) as (
  values ('GC', 0.10::numeric, 30, 5),
         ('ES', 0.25::numeric, 10, 2),
         ('NQ', 0.25::numeric, 75, 12)
),
s as (
  select
    signal_code, instrument,
    left(split_part(instrument, ':', 1), 2) as sym,
    (payload->>'entry_price')::numeric as entry,
    (payload->>'stop_loss')::numeric   as stop,
    ((payload->'targets'->1)->>'price')::numeric as t2
  from booksmart_data.signals
  where generated_at >= '2026-09-01'
    and coalesce(signal_code, '') not like 'EP%'
    and payload->>'entry_price' is not null
    and payload->>'stop_loss' is not null
    and payload->'targets'->1 is not null
),
k as (
  select distinct on (s.signal_code, s.instrument)
    s.signal_code, s.instrument, s.sym,
    abs(s.entry - s.stop) as risk,
    p.tick * p.min_t1_ticks as floor_points,
    abs(s.t2 - s.entry) / nullif(abs(s.entry - s.stop), 0) as t2_r
  from s join params p on p.sym = s.sym
),
tagged as (
  select *,
    (risk < floor_points) as floored,
    (sym = 'GC') as is_gc,
    exists (
      select 1 from booksmart_data.signal_events e
      where e.signal_id = k.signal_code
        and e.instrument = k.instrument
        and e.update_type = 'TARGET_HIT'
        and e.target_index >= 1
    ) as hit_tp2
  from k
),
pops as (
  select 'all, as emitted' as population, * from tagged
  union all
  select 'GC floored suppressed', * from tagged where not (floored and is_gc)
  union all
  select 'clean cohort only', * from tagged where not floored
)
select
  population,
  count(*) as n,
  count(*) filter (where hit_tp2) as observed,
  round(avg(t2_r)::numeric, 2) as mean_k,
  round(sum(1.0 / (1.0 + t2_r))::numeric, 2) as expected,
  round(sqrt(sum((1.0 / (1.0 + t2_r)) * (1 - 1.0 / (1.0 + t2_r))))::numeric, 2) as sd,
  round(
    ((count(*) filter (where hit_tp2)) - sum(1.0 / (1.0 + t2_r)))
    / nullif(sqrt(sum((1.0 / (1.0 + t2_r)) * (1 - 1.0 / (1.0 + t2_r)))), 0)
  , 2) as z
from pops
group by population
order by population;

-- Gate 2. The counter-argument's clustering check. Re-run past about 60
-- floored signals spanning more than 15 days. The apparent edge in the
-- floored cohort collapsed because the wins fell on two days, so what this
-- has to show before the ruling is reopened is floored signals arriving
-- INDEPENDENTLY rather than in day-clusters.
with params (sym, tick, min_t1_ticks, low_risk_cap_ticks) as (
  values ('GC', 0.10::numeric, 30, 5),
         ('ES', 0.25::numeric, 10, 2),
         ('NQ', 0.25::numeric, 75, 12)
),
s as (
  select
    s.id, s.instrument, s.generated_at,
    left(split_part(s.instrument, ':', 1), 2) as sym,
    abs((s.payload->>'entry_price')::numeric - (s.payload->>'stop_loss')::numeric) as risk,
    p.tick * p.min_t1_ticks as floor_points
  from booksmart_data.signals s
  join params p on p.sym = left(split_part(s.instrument, ':', 1), 2)
  where s.generated_at >= '2026-09-01'
    and coalesce(s.signal_code, '') not like 'EP%'
    and s.payload->>'entry_price' is not null
    and s.payload->>'stop_loss' is not null
    and s.payload->'targets'->0 is not null
)
select
  generated_at::date as day,
  sym,
  count(*) filter (where risk < floor_points) as floored,
  count(*) as total
from s
group by 1, 2
having count(*) filter (where risk < floor_points) > 0
order by 1, 2;

-- Gate 3. The cap-versus-floor conflict, which belongs to D552. GC's
-- low_risk_cap_ticks is 5 and its min_t1_ticks is 30 (signals/construction.py),
-- so a LOW GC signal obeying its own stop cap is rejected by H4 by
-- construction. Measured 2026-09-10 the band between them is EMPTY, which is
-- what makes this a forward gate rather than a blocker. It stops being empty
-- the day the stop-selection path starts honouring the LOW cap: this query is
-- what says so. Non-zero in within_low_cap or under_min_t1_floor on the LOW
-- row is the trigger.
with params (sym, tick, min_t1_ticks, low_risk_cap_ticks) as (
  values ('GC', 0.10::numeric, 30, 5),
         ('ES', 0.25::numeric, 10, 2),
         ('NQ', 0.25::numeric, 75, 12)
),
s as (
  select
    s.confidence,
    p.low_risk_cap_ticks,
    p.min_t1_ticks,
    abs((s.payload->>'entry_price')::numeric - (s.payload->>'stop_loss')::numeric) / p.tick
      as risk_ticks
  from booksmart_data.signals s
  join params p on p.sym = left(split_part(s.instrument, ':', 1), 2)
  where s.generated_at >= '2026-09-01'
    and coalesce(s.signal_code, '') not like 'EP%'
    and p.sym = 'GC'
    and s.payload->>'entry_price' is not null
    and s.payload->>'stop_loss' is not null
)
select
  confidence,
  count(*) as n,
  count(*) filter (where risk_ticks <= low_risk_cap_ticks) as within_low_cap,
  count(*) filter (where risk_ticks < min_t1_ticks)        as under_min_t1_floor,
  round(min(risk_ticks), 1) as ticks_min,
  round(max(risk_ticks), 1) as ticks_max
from s
group by 1
order by 1;

-- Gate 0, the cheap one to run first after the deploy. H4 had fired 0 times
-- in 18,938 attempts all-time as of 2026-09-10, so the first non-zero here is
-- the first evidence the gate works at all. The shadow products record the
-- FAIL inside decision_json without suppressing, so the second column is
-- expected to run about 5.5x the first: the floored cohort is 22 of 75
-- post-sprint signals and GC holds 4 of them.
--
-- The first column carries its own instrument filter rather than relying on
-- GC being the only product that enforces. That is true today and is a
-- profile setting, so the day es-draft or nq-draft moves to enforce, an
-- unfiltered column would go on saying gated_on_gc while counting three
-- products.
select
  count(*) filter (
    where failed_gate like '%H4_RISK_UNDER_MIN_T1%'
      and instrument like 'GC%'
  ) as gated_on_gc,
  count(*) filter (where decision_json like '%H4_RISK_UNDER_MIN_T1%') as decided_any_product,
  count(*) as attempts_all_time
from booksmart_data.signal_attempts;
