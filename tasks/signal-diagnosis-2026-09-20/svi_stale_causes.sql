-- Row 8 Step 7: every stale_clock panel since the repoint, sorted into one cause each.
-- Order of precedence: bridge feed late (> 60 s), then a process freeze (the two 09-22
-- windows where the GC log shows the heatmap grid 3239.5 s and 3813.1 s off the wall
-- clock and missed scheduled jobs), then the daily-halt reopen, then quiet tape.
create temp table p as
select m.generated_at, split_part(m.instrument, ':', 1) as sym,
       coalesce((m.inputs_json::jsonb)->'findings'->'svi'->>'failure_class', 'ok') as fc,
       s.timestamp as last_close, s.bucket_duration_seconds as dur, s.bucket_volume as bvol,
       extract(epoch from (m.generated_at - s.timestamp)) as age,
       (select max(x.value) from public.system_metrics x
         where x.component = 'bridge' and x.metric_name = 'feed_age_seconds'
           and x.instrument = left(split_part(m.instrument, ':', 1), 2)
           and x.time > m.generated_at - interval '2 minutes' and x.time <= m.generated_at) as feed_age,
       (select coalesce(sum(b.volume), 0) from public.minute_bars b
         where b.instrument = split_part(m.instrument, ':', 1)
           and b.timestamp >= m.generated_at - interval '1800 seconds'
           and b.timestamp < m.generated_at) as vol_30m
from booksmart_data.staging_mech_directives m
left join lateral (
  select * from public.svi_metrics s
  where s.instrument = split_part(m.instrument, ':', 1) and s.timestamp <= m.generated_at
    and s.timestamp > timestamptz '2026-09-20T21:00:00Z'
  order by s.timestamp desc limit 1) s on true
where m.instrument in ('ESZ6:CME', 'NQZ6:CME', 'GCZ6:COMEX')
  and m.generated_at >= timestamptz '2026-09-20T21:00:00Z';

create temp table c as
select *,
  case when feed_age > 60 then '1 bridge feed late'
       when generated_at between timestamptz '2026-09-22T09:00:00Z' and timestamptz '2026-09-22T09:10:00Z'
         or generated_at between timestamptz '2026-09-22T11:20:00Z' and timestamptz '2026-09-22T11:30:00Z'
         then '2 process freeze'
       when (generated_at at time zone 'UTC')::time between time '22:00' and time '22:10' then '3 halt reopen'
       when vol_30m < bvol then '4 quiet tape, under one bucket in 30 min'
       when dur > 1800 then '5 quiet tape, last bucket took over 30 min'
       else '6 unexplained' end as cause
from p where fc = 'stale_clock';

select sym, cause, count(*) from c group by 1, 2 order by 1, 2;

select sym, generated_at, round(dur::numeric, 0) as dur, round(age::numeric, 0) as age,
       vol_30m, bvol, round(feed_age::numeric, 0) as feed_age
from c where cause = '6 unexplained' order by 1, 2;
