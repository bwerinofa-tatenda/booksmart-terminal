copy (
with series as (
  select case when instrument like 'GC%' then 'GC' when instrument like 'ES%' then 'ES' else 'NQ' end as product,
         instrument, timestamp, close
  from public.minute_bars
  where timestamp >= '2026-09-14 15:30:00+00'
), w as (
  select product, instrument, timestamp, close,
    first_value(close) over (partition by instrument order by timestamp range between interval '30 minutes' preceding and current row) as base,
    count(*)      over (partition by instrument order by timestamp range between interval '30 minutes' preceding and current row) as nbars
  from series
), m as (
  select *, (close-base)/nullif(base,0) as smove, abs(close-base)/nullif(base,0) as amove
  from w
  where nbars >= 25 and timestamp >= '2026-09-14 16:36:00+00'
    and ( instrument = 'GCZ6'
       or (instrument in ('ESU6','NQU6') and timestamp <  '2026-09-18 00:00:00+00')
       or (instrument in ('ESZ6','NQZ6') and timestamp >= '2026-09-18 00:00:00+00') )
), thr as (
  select product, percentile_cont(0.99) within group (order by amove) as p99 from m group by product
), fl as (
  select m.* from m join thr using(product) where m.amove >= thr.p99
), g as (
  select fl.*, case when lag(timestamp) over (partition by product order by timestamp) is null
                     or timestamp - lag(timestamp) over (partition by product order by timestamp) > interval '31 minutes'
                    then 1 else 0 end as nb from fl
), i as (
  select g.*, sum(nb) over (partition by product order by timestamp) gid from g
), pk as (
  select distinct on (product, gid) product, gid, instrument, timestamp peak_t, close peak_close, base peak_base, smove
  from i order by product, gid, amove desc
), ep as (
  select e.product, e.gid, (e.first_ex - interval '30 minutes') as move_start, e.last_ex, e.mins,
         pk.instrument as move_instrument, pk.peak_t, pk.smove, pk.peak_base, pk.peak_close
  from (select product, gid, min(timestamp) first_ex, max(timestamp) last_ex, count(*) mins from i group by 1,2) e
  join pk using (product, gid)
)
  select row_to_json(t) from (
    select ep.product, ep.gid,
           to_char(ep.move_start,'YYYY-MM-DD HH24:MI') as move_start,
           to_char(ep.peak_t,'YYYY-MM-DD HH24:MI')     as peak_t,
           to_char(ep.last_ex,'YYYY-MM-DD HH24:MI')    as last_ex,
           ep.mins, ep.move_instrument,
           round((ep.smove*100)::numeric,3) as pct,
           round(ep.peak_base,2) as from_px, round(ep.peak_close,2) as to_px,
           s.id, to_char(s.generated_at,'YYYY-MM-DD HH24:MI') as brief_t,
           s.instrument as brief_instrument,
           s.narrative_envelope->>'status'  as status,
           s.narrative_envelope->>'reason'  as reason,
           s.narrative_envelope->>'prose'   as prose,
           s.narrative_envelope->'bound_values' as bound_values,
           s.regime, s.bias, s.conviction, s.primary_p, s.digest_text
    from ep
    left join booksmart_data.staging_mech_directives s
      on left(s.instrument,2) = ep.product
     and s.narrative_envelope is not null
     and s.generated_at <= ep.move_start
     and s.generated_at >  ep.move_start - interval '60 minutes'
    order by ep.product, ep.move_start, s.generated_at
  ) t
) to stdout;

