-- Floor prints on the stored tape that have no large-trade alert row, per
-- product and cash session (09:30 to 16:00 New York time). Read-only.
--
-- The match is a key match on (instrument, ts, volume, price), not an identity
-- join: the recorder and the feed each mint their own trade_id. Two prints with
-- the same microsecond, size and price both match one alert, so the no_alert
-- column can undercount and can't overcount.
--
-- Run from PowerShell, from the repo root:
--   Get-Content tasks\queue-overflow-diagnosis-2026-10-04\tape-vs-alerts.sql |
--     docker compose --env-file .env.prod -p booksmart exec -T timescaledb `
--     psql -U booksmart -d booksmart -v from=2026-09-30 -v to=2026-10-03
--
-- Baseline, tape_prints/no_alert for 2026-09-30, 10-01 and 10-02, run on
-- 2026-10-04, before the batched consumer (D622) saw a session:
--   ES 860/0, 705/19, 607/98; NQ 219/51, 168/39, 122/62; GC 14/0, 9/0, 25/7.
with floors(root, floor) as (
    values ('ES', 25), ('NQ', 15), ('GC', 20)
),
prints as (
    select f.root, t.instrument, t.ts, t.volume, t.price,
           (t.ts at time zone 'America/New_York')::date as et_date
    from public.trades t
    join floors f on t.instrument like f.root || '%'
    where t.source = 'live'
      and t.volume >= f.floor
      and t.ts >= :'from'::timestamptz
      and t.ts < :'to'::timestamptz
      and (t.ts at time zone 'America/New_York')::time >= time '09:30'
      and (t.ts at time zone 'America/New_York')::time < time '16:00'
)
select p.root,
       p.et_date,
       count(*) as tape_prints,
       count(*) filter (where a.ts is null) as no_alert,
       round(100.0 * count(*) filter (where a.ts is null) / count(*), 1) as pct_lost
from prints p
left join lateral (
    select a.ts
    from public.large_trade_alerts a
    where a.instrument = p.instrument
      and a.ts = p.ts
      and a.trade_volume = p.volume
      and a.price = p.price::numeric
    limit 1
) a on true
group by p.root, p.et_date
order by p.root, p.et_date;
