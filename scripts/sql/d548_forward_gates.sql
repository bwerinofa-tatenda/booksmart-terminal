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

-- Gate 2b. Gate 2's continuation past the deploy, and the reason it needs one
-- is the same blindness Gate 3 had: it counts EMITTED rows, and the deploy is
-- what stops a floored ladder being emitted. So the cohort Gate 2 is waiting
-- to grow to about 60 is CLOSED by the deploy, and the count above freezes at
-- whatever it reached. Waiting on it after that is waiting on rows that can
-- never be written. Its direction is safe, since it delays a D552 reopen
-- rather than causing a bad one, but it delays it permanently.
--
-- The continuation counts the same arrivals where they land once the gate
-- enforces, which is an H4 failure on the attempt. Gate 2 is a CLUSTERING
-- test rather than a magnitude one, so it does not need the risk distance,
-- which is just as well: signal_attempts stores no entry or stop and
-- decision_json carries the gate verdicts and the primary reason but no
-- geometry, so the distance is not recoverable here at all.
--
-- Run BOTH after the deploy and add the day counts. Pre-deploy this returns
-- nothing, and that is the disabled predicate rather than an empty cohort.
select
  created_at::date as day,
  left(instrument, 2) as sym,
  count(*) as h4_failed,
  count(*) filter (where failed_gate like '%H4_RISK_UNDER_MIN_T1%') as under_min_t1
from booksmart_data.signal_attempts
where decision_json like '{%'
  and (decision_json::jsonb -> 'gates' ->> 'H4') = 'FAIL'
  and created_at >= '2026-09-01'
group by 1, 2
order by 1, 2;

-- Gate 3. The cap-versus-floor conflict, which belongs to D552. GC's
-- low_risk_cap_ticks is 5 and its min_t1_ticks is 30 (signals/construction.py),
-- so a LOW GC signal obeying its own stop cap is rejected by H4 by
-- construction. Measured 2026-09-10 the band between them is EMPTY, which is
-- what makes this a forward gate rather than a blocker.
--
-- Its trigger as first written was UNREACHABLE, and the sentence is corrected
-- here rather than deleted because the shape recurs. It read "non-zero in
-- within_low_cap or under_min_t1_floor on the LOW row is the trigger". The
-- event it names is the stop path starting to honour the LOW cap, which puts
-- GC risk at 5 ticks against a 30-tick floor; H4 rejects exactly that, so the
-- row never reaches signals and this query answers zero whether the system is
-- healthy or broken. The rows it looks for are the ones removed by the gate it
-- exists to detect. A verification that cannot fail is worse than none,
-- because it certifies. Measured 2026-09-10.
--
-- So this query keeps the job it can do, which is describing the EMITTED
-- population, and the trigger moves to Gate 0, which reads the table a
-- rejected attempt actually lands in.
--
-- What it is genuinely good for is the DEPLOY FORECAST, since the check it
-- describes is disabled in the running image (see Gate 0). Measured
-- 2026-09-10 over GC since 09-01: LOW is 6 signals with an empty band, and
-- MEDIUM is 15 of which 4 sit under the floor at 28, 18, 18 and 3 ticks, all
-- recorded H4 PASS because the predicate is inert. Those 4 are the shape
-- D548 exists to reject, so about 19% of GC emissions should stop the day
-- this deploys. A drop of that size is the fix landing, not a regression.
--
-- Read those as TWO claims with different labels. Measured: 4 of 21 GC
-- signals since 09-01 carry a risk under the 30-tick floor and all four
-- recorded a pass. Inferred, not measured: that about 19% of emissions stop
-- on the deploy. The inference adds a forward rate taken from a trailing
-- n=21, which is roughly 5% to 42% at 95%, so 19% is the centre of a wide
-- band rather than a threshold to alert on.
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

-- Gate 0, the cheap one to run first after the deploy, and since 2026-09-10
-- the one that carries Gate 3's trigger as well as its own. H4 had fired 0
-- times in 18,938 attempts all-time as of that date, so the first non-zero
-- here is the first evidence the gate works at all. The shadow products record
-- the FAIL inside decision_json without suppressing, so the second column is
-- expected to run about 5.5x the first: the floored cohort is 22 of 75
-- post-sprint signals and GC holds 4 of them.
--
-- READ THE FOURTH COLUMN, not the first two. Both of those match a REASON
-- string, and emission.to_json() serializes gates, components, primary_reason
-- and the construction block but never `reasons`, so the string can only reach
-- decision_json through primary_reason or construction_primary_reason. Both
-- are the FIRST failure in their gate order, so an H4 that fails alongside an
-- H1, H2 or H3 is invisible to both. The fourth column reads the gates map,
-- which carries a verdict for H4 whatever else failed. Measured 2026-09-10:
-- the key is present on all 344 decisions of the last 30 days.
--
-- Baseline to compare the post-deploy run against, measured 2026-09-10 on
-- 19,115 attempts: every column zero, with H4 PASS on all 344. The first
-- column has no time filter and works only because that baseline is exactly
-- zero, so record it before the deploy rather than after.
--
-- THE ZERO IS VACUOUS PRE-DEPLOY, and this is the part to read before
-- treating any figure here as a baseline. H4_RISK_UNDER_MIN_T1 has fired 0
-- times in 19,118 attempts because the check is ABSENT from the running
-- image, not because the geometry is sound. The two commits that carry the
-- floor, a7225054 and f0f24a5a, are both 2026-09-10 against an image of
-- 2026-09-07T06:28:59Z, so they are on the far side of the rebuild.
--
-- This comment said DISABLED and blamed a zeroed min_t1_ticks until the bf
-- session refuted it on 2026-09-10. Re-measured inside booksmart-booksmart-1:
-- min_t1_ticks is in main.py, signals/geometry.py, signals/construction.py
-- and research/episode_outcomes.py, and NOT in signals/emission.py;
-- H4_RISK_UNDER_MIN_T1 is in no file; the control H4_GEOMETRY does resolve
-- signals/emission.py, so the search reaches the file. Nothing passes a 0,
-- because no field exists to receive one. The conclusion is unchanged and the
-- risk class is not: the deploy is this floor's first execution rather than a
-- repair to a live but neutralised check. Measured 2026-09-10.
--
-- So the pre-deploy run of this file establishes that the gate cannot fire,
-- which is a different claim from the band being empty, and the two read
-- identically in the output. The first post-deploy non-zero is the first
-- evidence the check runs at all.
--
-- Masking is real on top of that, and it is measured rather than argued.
-- h4_failed_at_all is 3 all-time while both reason columns are 0: all three
-- are ES shadow decisions, and two of them were masked by H2_STOP_BREACHED
-- winning the gate order. Read the fourth column as a trip-wire, not a
-- verdict, because it cannot say WHICH H4 reason fired; `reasons` is not
-- serialized, so the row has to be opened to tell the min-T1 case from
-- H4_GEOMETRY.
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
  count(*) filter (
    where decision_json like '{%'
      and (decision_json::jsonb -> 'gates' ->> 'H4') = 'FAIL'
  ) as h4_failed_at_all,
  count(*) filter (
    where decision_json like '{%'
      and (decision_json::jsonb -> 'gates' ->> 'H4') = 'PASS'
  ) as h4_passed,
  count(*) as attempts_all_time
from booksmart_data.signal_attempts;

-- ---------------------------------------------------------------------------
-- Gate 4: does the PUBLISHED tier still agree with the RECORDED one?
--
-- The D548 re-decision at orchestrator.py:1647 replaces `emission_decision`
-- with a verdict taken on the re-planned ladder, and :1658 writes that into
-- the payload. It does not rewrite signal["confidence"], which :1611 set from
-- the FIRST decision. So after a re-decision the row and the payload can carry
-- different tiers. Reported as F3 by the fable council leg.
--
-- Which side is the outlier is settled by the ladder rather than argued.
-- _apply_mechanical_geometry passes tier=signal.get("confidence") into
-- plan_trade_geometry (:3816) and runs at :1618, which is AFTER :1611, so the
-- cap and the published label agree and the PAYLOAD is the odd one out. A hit
-- here is a reporting divergence, not a mis-sized stop.
--
-- READ cap_moved BEFORE READING A ZERO IN tier_diverged. Only LOW is capped
-- (geometry.py:372 returns None for MEDIUM and HIGH), so _retier_moves_the_cap
-- is true exactly when one side is LOW, and that is the condition under which
-- the re-decision runs at all. cap_moved = 0 means the path was cold and the
-- zero beside it says nothing. It is a proxy and not a copy: declared_
-- confidence is the PRE-veto tier while prior_tier at :1610 is the post-veto
-- one, so a veto downgrade makes them differ.
--
-- The shadow rows are the control, and they are in this same result rather
-- than in a second query: there :1611 never runs, confidence is the LLM's own
-- tier, and the disagreement is the ordinary LLM-versus-code one that :1689
-- already logs. A non-zero there with a zero on enforce means the expression
-- discriminates. Both zero means it is measuring nothing.
--
-- Baseline recorded 2026-09-10, all time: GC enforce 82 rows, tier_diverged 0,
-- cap_moved 10 (7 MEDIUM-to-LOW, 2 HIGH-to-LOW, 1 LOW-to-MEDIUM). ES shadow
-- tier_diverged 4, which is the control and NOT this defect. NQ shadow 0.
select
  left(instrument, 2) as sym,
  payload -> 'emission_decision' ->> 'mode' as mode,
  count(*) as rows_with_decision,
  count(*) filter (
    where (upper(coalesce(payload ->> 'declared_confidence', 'LOW')) = 'LOW')
       <> (upper(coalesce(confidence, 'LOW')) = 'LOW')
  ) as cap_moved,
  count(*) filter (
    where upper(coalesce(confidence, ''))
       <> upper(coalesce(payload -> 'emission_decision' ->> 'final_tier', ''))
  ) as tier_diverged
from booksmart_data.signals
where jsonb_typeof(payload -> 'emission_decision') = 'object'
group by 1, 2
order by 1, 2;
