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

set time zone 'UTC';

-- Gate 1. D544's null against the ladder as it stands. Re-run once GC has
-- emitted past the D548 deploy: every figure recorded on 2026-09-10 is a
-- projection over rows the OLD geometry produced. Observed is TARGET_HIT at
-- target_index >= 1. The per-signal null for a target at k times risk is
-- 1/(1+k), summed rather than applied flat, because the min_t1_ticks floor
-- puts T2 anywhere from 2R to 13.5R.
with s as (
  select
    signal_code, instrument,
    (payload->>'entry_price')::numeric as entry,
    (payload->>'stop_loss')::numeric   as stop,
    ((payload->'targets'->0)->>'price')::numeric as t1,
    ((payload->'targets'->1)->>'price')::numeric as t2
  from booksmart_data.signals
  where generated_at >= '2026-09-01'
    and coalesce(signal_code, '') not like 'EP%'
    and payload->>'entry_price' is not null
    and payload->>'stop_loss' is not null
    and payload->'targets'->1 is not null
),
k as (
  select distinct on (signal_code, instrument)
    signal_code, instrument,
    abs(t1 - entry) / nullif(abs(entry - stop), 0) as t1_r,
    abs(t2 - entry) / nullif(abs(entry - stop), 0) as t2_r
  from s
),
tagged as (
  select *,
    (t1_r > 1.05) as floored,
    (split_part(instrument, ':', 1) like 'GC%') as is_gc,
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
with s as (
  select
    id, instrument, generated_at,
    (payload->>'entry_price')::numeric as entry,
    (payload->>'stop_loss')::numeric   as stop,
    ((payload->'targets'->0)->>'price')::numeric as t1
  from booksmart_data.signals
  where generated_at >= '2026-09-01'
    and coalesce(signal_code, '') not like 'EP%'
    and payload->>'entry_price' is not null
    and payload->>'stop_loss' is not null
    and payload->'targets'->0 is not null
)
select
  generated_at::date as day,
  split_part(instrument, ':', 1) as sym,
  count(*) filter (where abs(t1 - entry) / nullif(abs(entry - stop), 0) > 1.05) as floored,
  count(*) as total
from s
group by 1, 2
having count(*) filter (where abs(t1 - entry) / nullif(abs(entry - stop), 0) > 1.05) > 0
order by 1, 2;

-- Gate 3. The cap-versus-floor conflict, which belongs to D552. GC's
-- low_risk_cap_ticks is 5 and its min_t1_ticks is 30 (signals/construction.py),
-- so a LOW GC signal obeying its own stop cap is rejected by H4 by
-- construction. Measured 2026-09-10 the band between them is EMPTY, which is
-- what makes this a forward gate rather than a blocker. It stops being empty
-- the day the stop-selection path starts honouring the LOW cap: this query is
-- what says so. Non-zero in within_low_cap or under_min_t1_floor on the LOW
-- row is the trigger.
with s as (
  select
    confidence,
    abs((payload->>'entry_price')::numeric - (payload->>'stop_loss')::numeric) / 0.10
      as risk_ticks
  from booksmart_data.signals
  where generated_at >= '2026-09-01'
    and coalesce(signal_code, '') not like 'EP%'
    and instrument like 'GC%'
    and payload->>'entry_price' is not null
    and payload->>'stop_loss' is not null
)
select
  confidence,
  count(*) as n,
  count(*) filter (where risk_ticks <= 5)  as within_low_cap,
  count(*) filter (where risk_ticks < 30)  as under_min_t1_floor,
  round(min(risk_ticks), 1) as ticks_min,
  round(max(risk_ticks), 1) as ticks_max
from s
group by 1
order by 1;

-- Gate 0, the cheap one to run first after the deploy. H4 had fired 0 times
-- in 18,938 attempts all-time as of 2026-09-10, so the first non-zero here is
-- the first evidence the gate works at all. The shadow products record the
-- FAIL inside decision_json without suppressing, so the second column is
-- expected to run about 4.5x the first.
select
  count(*) filter (where failed_gate like '%H4_RISK_UNDER_MIN_T1%') as gated_on_gc,
  count(*) filter (where decision_json like '%H4_RISK_UNDER_MIN_T1%') as decided_any_product,
  count(*) as attempts_all_time
from booksmart_data.signal_attempts;
