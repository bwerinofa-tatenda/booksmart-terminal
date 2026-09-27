SET statement_timeout = '120s';
SHOW track_commit_timestamp;
SELECT extversion FROM pg_extension WHERE extname = 'timescaledb';
SELECT count(*) AS chunks, count(*) FILTER (WHERE is_compressed) AS compressed
FROM timescaledb_information.chunks
WHERE hypertable_schema = 'public' AND hypertable_name = 'minute_bars';
SELECT hypertable_name, proc_name, config
FROM timescaledb_information.jobs
WHERE hypertable_name = 'minute_bars';
SELECT max("timestamp") AS newest_bar, max(created_at) AS newest_write FROM public.minute_bars
WHERE "timestamp" >= now() - interval '2 days';
