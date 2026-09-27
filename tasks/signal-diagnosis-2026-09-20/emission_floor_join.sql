-- Appended after divergence_replay.sql's temp tables ev and v: the continuation emits
-- within the margin whose panel in force carries a 5m to 1h DIVERGENT verdict, which is
-- the set R3b would have taken under the floor.
create temp table pd as
select id as panel_id,
       bool_or(verdict = 'DIVERGENT' and tf in ('5m', '10m', '15m', '30m', '1h')) as r3b_fires,
       string_agg(tf, ',' order by array_position(array['5m', '10m', '15m', '30m', '1h'], tf))
         filter (where verdict = 'DIVERGENT' and tf in ('5m', '10m', '15m', '30m', '1h')) as tfs
from v group by id;

create temp table a as
select s.id, s.created_at, s.instrument, s.signal_type, (s.decision_json::jsonb) as d,
       m.id as panel_id, m.regime, m.conviction
from booksmart_data.signal_attempts s
left join lateral (
  select * from booksmart_data.staging_mech_directives m
  where m.instrument = s.instrument and m.generated_at <= s.created_at
  order by m.generated_at desc limit 1) m on true
where s.decision_json is not null
  and s.created_at >= timestamptz '2026-09-14T16:35:00Z';

select a.created_at < timestamptz '2026-09-22T12:00:00Z' as in_week,
       count(*) as continuation_emits,
       count(*) filter (where pd.r3b_fires) as r3b_fires,
       count(*) filter (where pd.r3b_fires and (
         (a.conviction = 'STRONG' and (d->>'net')::numeric - 2.5 < 1.0)
         or (a.conviction = 'MODERATE' and (d->>'net')::numeric - 2.5 < 0.75))) as would_stop_emitting,
       count(*) filter (where pd.panel_id is null) as panel_not_in_replay
from a left join pd on pd.panel_id = a.panel_id
where a.regime in ('CONTINUATION_UP', 'CONTINUATION_DOWN') and (d->>'emit')::boolean
group by 1 order by 1 desc;

select a.id, a.created_at, a.instrument, a.conviction, (d->>'net')::numeric as net, pd.tfs
from a join pd on pd.panel_id = a.panel_id
where a.regime in ('CONTINUATION_UP', 'CONTINUATION_DOWN') and (d->>'emit')::boolean and pd.r3b_fires
  and ((a.conviction = 'STRONG' and (d->>'net')::numeric - 2.5 < 1.0)
    or (a.conviction = 'MODERATE' and (d->>'net')::numeric - 2.5 < 0.75))
order by a.created_at;
