SET statement_timeout = '300s';
WITH params(product, tick) AS (VALUES ('GC', 0.1::float8), ('ES', 0.25::float8), ('NQ', 0.25::float8)),
bars AS (
  SELECT p.product, p.tick, b.instrument, b."timestamp" AS ts, b.open, b.high, b.low, b.volume,
         ((b."timestamp" AT TIME ZONE 'America/New_York') + interval '6 hours')::date AS tdate
  FROM public.minute_bars b JOIN params p ON left(b.instrument, 2) = p.product
  WHERE b."timestamp" >= '2026-06-14 22:00+00' AND b."timestamp" < '2026-09-25 01:00+00'
    AND b.created_at <= '2026-09-25 16:00+00'
),
front AS (
  SELECT DISTINCT ON (product, tdate) product, tdate, instrument
  FROM (SELECT product, tdate, instrument, sum(volume) AS v FROM bars GROUP BY 1, 2, 3) s
  ORDER BY product, tdate, v DESC, instrument DESC
),
fb AS (
  SELECT b.* FROM bars b JOIN front f USING (product, tdate, instrument)
  WHERE b.tdate BETWEEN '2026-06-15' AND '2026-09-24'
),
w AS (
  SELECT fb.*, max(high) OVER win AS hh, min(low) OVER win AS ll,
         first_value(ts) OVER win AS first_ts, count(*) OVER win AS nprev
  FROM fb
  WINDOW win AS (PARTITION BY product, instrument ORDER BY ts ROWS BETWEEN 60 PRECEDING AND 1 PRECEDING)
),
ev AS (
  SELECT product, tick, instrument, ts, tdate, 'BUY' AS side, hh + tick AS stop FROM w
   WHERE nprev = 60 AND ts - first_ts = interval '60 minutes'
     AND high >= hh + tick - 1e-9 AND open < hh + tick - 1e-9
  UNION ALL
  SELECT product, tick, instrument, ts, tdate, 'SELL', ll - tick FROM w
   WHERE nprev = 60 AND ts - first_ts = interval '60 minutes'
     AND low <= ll - tick + 1e-9 AND open > ll - tick + 1e-9
),
trig AS (
  SELECT ev.*, f.ts AS trig_ts, f.price AS trig_price
  FROM ev LEFT JOIN LATERAL (
    SELECT t.ts, t.price FROM public.trades t
    WHERE t.instrument = ev.instrument AND t.source = 'live'
      AND t.ts >= ev.ts AND t.ts < ev.ts + interval '1 minute'
      AND CASE WHEN ev.side = 'BUY' THEN t.price >= ev.stop - 1e-9 ELSE t.price <= ev.stop + 1e-9 END
    ORDER BY t.ts, t.trade_id LIMIT 1
  ) f ON true
),
v AS (
  SELECT trig.*, sweep.worst, nxt.price AS next_price
  FROM trig
  LEFT JOIN LATERAL (
    SELECT CASE WHEN trig.side = 'BUY' THEN max(t.price) ELSE min(t.price) END AS worst
    FROM public.trades t
    WHERE t.instrument = trig.instrument AND t.source = 'live' AND t.ts = trig.trig_ts
  ) sweep ON trig.trig_ts IS NOT NULL
  LEFT JOIN LATERAL (
    SELECT t.price FROM public.trades t
    WHERE t.instrument = trig.instrument AND t.source = 'live'
      AND t.ts > trig.trig_ts AND t.ts < trig.trig_ts + interval '1 minute'
    ORDER BY t.ts, t.trade_id LIMIT 1
  ) nxt ON trig.trig_ts IS NOT NULL
),
s AS (
  SELECT product, tdate, trig_price, next_price,
    round(((CASE WHEN side = 'BUY' THEN trig_price - stop ELSE stop - trig_price END) / tick)::numeric) AS v1,
    round(((CASE WHEN side = 'BUY' THEN worst - stop ELSE stop - worst END) / tick)::numeric) AS v2,
    round(((CASE WHEN side = 'BUY' THEN next_price - stop ELSE stop - next_price END) / tick)::numeric) AS v3
  FROM v
)
SELECT product, count(*) AS events, count(trig_price) AS measured, count(next_price) AS measured_v3,
  count(DISTINCT tdate) AS event_days,
  round(avg(v1), 3) AS v1_first, round(avg(v2), 3) AS v2_sweep_worst, round(avg(v3), 3) AS v3_next,
  percentile_cont(0.9) WITHIN GROUP (ORDER BY v3) AS v3_p90, percentile_cont(0.99) WITHIN GROUP (ORDER BY v3) AS v3_p99,
  max(v3) AS v3_max, max(v2) AS v2_max
FROM s GROUP BY product ORDER BY product;
