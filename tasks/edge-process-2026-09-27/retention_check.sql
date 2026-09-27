SET statement_timeout = '120s';
SELECT hypertable_schema, hypertable_name, proc_name, config
FROM timescaledb_information.jobs
WHERE proc_name = 'policy_retention'
ORDER BY hypertable_name;
SELECT min(ts) AS bbo_first, max(ts) AS bbo_last FROM public.bbo_quotes;
SELECT left(instrument, 2) AS product, min(ts) AS first_live
FROM public.trades WHERE source = 'live' AND ts >= '2026-06-01'
GROUP BY 1 ORDER BY 1;
