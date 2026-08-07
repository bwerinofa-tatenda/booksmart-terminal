\pset footer off

-- Price-volume histograms for the C-087 value-area follow-up, two constructions of the
-- histogram itself. Piped into va_contiguous.py. Ordered so the script can group in one pass.
--
-- HISTOGRAM A, "typical". Each minute bar puts its whole volume on one tick, the typical
-- price (h+l+c)/3 rounded to the tick. This is what value_areas.sql already does, so the
-- percentile band computed from A must reproduce research.value_areas. That is the check
-- on the whole pipeline.
--
-- HISTOGRAM B, "spread". Each minute bar spreads its volume evenly across every tick from
-- its low to its high. This is the usual approximation when tick data is absent. It exists
-- because A is too sparse to carry a classic value area: the point of control under A holds
-- 1.6 to 2.9 percent of the day's volume on 4 to 10 bars out of 388, so it is the mode of a
-- nearly flat histogram rather than a control point.
--
-- The day set is pinned to research.value_areas so every comparison runs on identical sessions.

COPY (
with b as (
    select case when m.instrument like 'GC%' then 'GC'
                when m.instrument like 'ES%' then 'ES' else 'NQ' end as product,
           m.instrument,
           (m.timestamp at time zone 'America/New_York')::date as d_et,
           m.high, m.low, m.close, m.volume,
           case when m.instrument like 'GC%' then 0.10 else 0.25 end as tk
    from minute_bars m
    join research.front_month f
      on f.instrument = m.instrument
     and (m.timestamp at time zone 'America/New_York')::date between f.valid_from and f.valid_to
    where m.source = 'history'
      and (m.timestamp at time zone 'America/New_York')::time >= time '09:30'
      and (m.timestamp at time zone 'America/New_York')::time <  time '16:00'
),
kept as (
    select b.* from b
    join research.value_areas va on va.instrument = b.instrument and va.d_et = b.d_et
),
typical as (
    select 'typical'::text as hist, product, instrument, d_et,
           round(((high + low + close) / 3.0) / tk)::numeric * tk as p,
           sum(volume)::numeric as v
    from kept group by 1,2,3,4,5
),
spread as (
    select 'spread'::text as hist, product, instrument, d_et,
           (round(low / tk)::bigint + g)::numeric * tk as p,
           sum(volume::numeric / (round(high / tk)::bigint - round(low / tk)::bigint + 1)) as v
    from kept,
         lateral generate_series(0, (round(high / tk)::bigint - round(low / tk)::bigint)) g
    group by 1,2,3,4,5
)
select hist, product, instrument, d_et, p, v from typical
union all
select hist, product, instrument, d_et, p, v from spread
order by hist, product, instrument, d_et, p
) TO STDOUT WITH CSV HEADER;
