-- Heatmap column flag survey. Evidence for HC1b, tasks/heatmap-continuity-2026-09-07.md.
--
-- Run from the repo root:
--   Get-Content scripts/heatmap_flag_survey.sql | docker compose --env-file .env.prod \
--     -p booksmart exec -T timescaledb psql -U booksmart -d booksmart
--
-- Header offsets are column.py:43, _HEADER = "<4sBBHIQiHHiHHBBH". Byte 5 is flags,
-- byte 37 reserved1, bytes 38-39 source_count little-endian. Flag bits are
-- column.py:29-36. Expected sources per bucket is TIER_SECONDS[tier] * samples/s,
-- which is 20/s on NQ and 1/s on GC and ES (D532 P52).
\pset pager off

\echo == Q1 NQ tier-0 divergence by source_count: the inverse relation and the cliff
select
  get_byte(frame,38)+256*get_byte(frame,39) as src,
  count(*) as n,
  round(100.0*count(*) filter (where (get_byte(frame,5)&16)>0)/count(*),2) as pct_div
from public.heatmap_columns
where instrument='NQU6' and tier=0
group by 1 order by 1;

\echo == Q2 NQ full vs short buckets by tier
with e as (
  select tier, frame,
         (array[1,4,16,64,256])[tier+1]*20 as expected,
         get_byte(frame,38)+256*get_byte(frame,39) as src,
         (get_byte(frame,5)&16)>0 as div
  from public.heatmap_columns where instrument='NQU6'
)
select tier,
  count(*) filter (where src>=expected) as full_n,
  round(100.0*count(*) filter (where src>=expected and div)
        /nullif(count(*) filter (where src>=expected),0),2) as full_pct,
  count(*) filter (where src<expected) as short_n,
  round(100.0*count(*) filter (where src<expected and div)
        /nullif(count(*) filter (where src<expected),0),2) as short_pct,
  round(100.0*count(*) filter (where src<expected)/count(*),2) as pct_short
from e group by tier order by tier;

\echo == Q3 GC and ES source_count range by tier
with e as (
  select instrument, tier, frame,
         (array[1,4,16,64,256])[tier+1]*1 as expected,
         get_byte(frame,38)+256*get_byte(frame,39) as src,
         (get_byte(frame,5)&16)>0 as div
  from public.heatmap_columns where instrument in ('GCZ6','ESU6')
)
select instrument, tier, min(src) as min_src, max(src) as max_src,
  count(*) filter (where src>=expected) as full_n,
  round(100.0*count(*) filter (where src>=expected and div)
        /nullif(count(*) filter (where src>=expected),0),2) as full_pct
from e group by instrument, tier order by instrument, tier;

\echo == Q4 the screenshot window, NQ tier 2, 2026-09-04 09:56 to 11:56Z
with e as (
  select frame, 16*20 as expected,
         get_byte(frame,38)+256*get_byte(frame,39) as src,
         (get_byte(frame,5)&16)>0 as div
  from public.heatmap_columns
  where instrument='NQU6' and tier=2
    and ts >= timestamptz '2026-09-04 09:56Z' and ts < timestamptz '2026-09-04 11:56Z'
)
select count(*) filter (where src>=expected) as full_n,
  round(100.0*count(*) filter (where src>=expected and div)
        /nullif(count(*) filter (where src>=expected),0),2) as full_pct,
  count(*) filter (where src<expected) as short_n,
  round(100.0*count(*) filter (where src<expected and div)
        /nullif(count(*) filter (where src<expected),0),2) as short_pct,
  round(avg(src),1) as avg_src
from e;

\echo == Q5 legacy rows: flag set with reserved1 zero, and any non-zero reserved1
select instrument,
  count(*) filter (where (get_byte(frame,5)&16)>0 and get_byte(frame,37)=0) as flagged_byte37_zero,
  count(*) filter (where get_byte(frame,37)<>0) as byte37_nonzero
from public.heatmap_columns group by instrument order by instrument;

\echo == Q6 normal-session flag rates by product and tier, 2026-09-04
select instrument, tier, count(*) as columns,
  min(ts) as first_ts, max(ts) as last_ts,
  round(100.0*count(*) filter (where (get_byte(frame,5)&16)>0)/count(*),2) as pct_div,
  round(100.0*count(*) filter (where (get_byte(frame,5)&64)>0)/count(*),2) as pct_partial,
  round(100.0*count(*) filter (where (get_byte(frame,5)&128)>0)/count(*),2) as pct_no_mid,
  round(100.0*count(*) filter (where (get_byte(frame,5)&2)>0)/count(*),2) as pct_unseeded
from public.heatmap_columns
where ts >= timestamptz '2026-09-04 00:00Z' and ts < timestamptz '2026-09-05 00:00Z'
group by instrument, tier order by instrument, tier;

\echo == Q7 the render grey predicate (flags and 0x38) against its three bits, 2026-09-04
select instrument, tier,
  count(*) as columns,
  round(100.0*count(*) filter (where (get_byte(frame,5)&56)>0)/count(*),2) as pct_grey,
  round(100.0*count(*) filter (where (get_byte(frame,5)&32)>0)/count(*),2) as pct_unconfirmed,
  round(100.0*count(*) filter (where (get_byte(frame,5)&8)>0)/count(*),2) as pct_suspect,
  round(100.0*count(*) filter (where (get_byte(frame,5)&16)>0)/count(*),2) as pct_diverged,
  round(100.0*count(*) filter (where (get_byte(frame,5)&56)>0
                                 and (get_byte(frame,5)&16)=0)/count(*),2) as pct_grey_not_div
from public.heatmap_columns
where ts >= timestamptz '2026-09-04 00:00Z' and ts < timestamptz '2026-09-05 00:00Z'
group by instrument, tier order by instrument, tier;

\echo == Q8 NQ tier-0 short-bucket run lengths, 2026-09-04: the stall signature
with s as (
  select ts,
         (get_byte(frame,38)+256*get_byte(frame,39)) < 20 as short,
         row_number() over (order by ts) as rn
  from public.heatmap_columns
  where instrument='NQU6' and tier=0
    and ts >= timestamptz '2026-09-04 00:00Z' and ts < timestamptz '2026-09-05 00:00Z'
), g as (
  select ts, short, rn - row_number() over (partition by short order by ts) as grp
  from s
), r as (
  select grp, count(*) as run_len from g where short group by grp
)
select run_len, count(*) as runs, sum(run_len) as buckets
from r group by run_len order by run_len limit 25;

\echo == Q9 NQ tier-0 short-run summary, 2026-09-04
with s as (
  select ts,
         (get_byte(frame,38)+256*get_byte(frame,39)) < 20 as short,
         row_number() over (order by ts) as rn
  from public.heatmap_columns
  where instrument='NQU6' and tier=0
    and ts >= timestamptz '2026-09-04 00:00Z' and ts < timestamptz '2026-09-05 00:00Z'
), g as (
  select ts, short, rn - row_number() over (partition by short order by ts) as grp
  from s
), r as (
  select grp, count(*) as run_len from g where short group by grp
)
select count(*) as n_runs, sum(run_len) as short_buckets,
       round(avg(run_len),2) as mean_run, max(run_len) as max_run,
       count(*) filter (where run_len=1) as singleton_runs
from r;
