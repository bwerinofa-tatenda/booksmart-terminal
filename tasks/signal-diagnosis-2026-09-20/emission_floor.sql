-- Divergence gate Step 8.5: continuation emissions within the tier-down cost of the 2.5 floor.
-- Cost: 1.0 from STRONG, 0.75 from MODERATE (plan OPEN, signals/emission.py conv_mult and
-- declared_conf). The directive in force is the latest panel for the instrument at or before
-- the attempt.
create temp table a as
select s.id, s.created_at, s.instrument, s.outcome, s.signal_type,
       (s.decision_json::jsonb) as d, m.id as panel_id, m.regime, m.conviction, m.bias
from booksmart_data.signal_attempts s
left join lateral (
  select * from booksmart_data.staging_mech_directives m
  where m.instrument = s.instrument and m.generated_at <= s.created_at
  order by m.generated_at desc limit 1) m on true
where s.decision_json is not null
  and s.created_at >= timestamptz '2026-09-14T16:35:00Z';

create temp table e as
select *, (d->>'emit')::boolean as emit, (d->>'net')::numeric as net,
       d->'inputs'->>'brief_conviction' as brief_conv, d->'inputs'->>'brief_bias' as brief_bias,
       created_at < timestamptz '2026-09-22T12:00:00Z' as in_week
from a;

-- 1. The population, and whether the stored brief conviction matches the panel in force.
select in_week, count(*) as decisions,
       count(*) filter (where regime in ('CONTINUATION_UP', 'CONTINUATION_DOWN')) as under_continuation,
       count(*) filter (where regime in ('CONTINUATION_UP', 'CONTINUATION_DOWN') and emit) as continuation_emits,
       count(*) filter (where regime in ('CONTINUATION_UP', 'CONTINUATION_DOWN') and brief_conv is distinct from conviction) as conv_mismatch
from e group by 1 order by 1 desc;

-- 2. The count the plan asks for: continuation emits whose net sits within the cost of 2.5.
select in_week, conviction, count(*) as continuation_emits,
       count(*) filter (where brief_bias = signal_type) as brief_on_side,
       count(*) filter (where (conviction = 'STRONG' and net - 2.5 < 1.0)
                          or (conviction = 'MODERATE' and net - 2.5 < 0.75)) as within_margin,
       min(net) as min_net, round(percentile_cont(0.5) within group (order by net)::numeric, 2) as median_net
from e
where regime in ('CONTINUATION_UP', 'CONTINUATION_DOWN') and emit
group by 1, 2 order by 1 desc, 2;

-- 3. The rows within the margin.
select in_week, id, created_at, instrument, signal_type, conviction, brief_conv, brief_bias, net
from e
where regime in ('CONTINUATION_UP', 'CONTINUATION_DOWN') and emit
  and ((conviction = 'STRONG' and net - 2.5 < 1.0) or (conviction = 'MODERATE' and net - 2.5 < 0.75))
order by created_at;
