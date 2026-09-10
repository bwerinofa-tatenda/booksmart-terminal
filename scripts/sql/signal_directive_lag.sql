-- Minutes from the directive flip a mech signal sits under to the signal itself.
--
-- A flip is the first directive of a run of one bias for one instrument, taken
-- over booksmart_data.staging_mech_directives. Each signal is attached to the
-- most recent directive at or before it, and reports that run's start.
--
-- Used by scripts/reemission_split.py to test whether the cluster head is in
-- fact the first loop after a flip, which is the predicate the proposed rule
-- names and is not the predicate the first/repeat split partitions on.
--
-- Both sides measure from the signal's own payload timestamp, coalescing to
-- generated_at, so this and the in-process rule read the same instant. The
-- joins are LEFT so a signal with no attachable directive is reported with a
-- null run_start rather than dropped. See plan O4-3 and O4-10.
COPY (
    WITH d AS (
        SELECT instrument,
               generated_at,
               bias,
               LAG(bias) OVER (PARTITION BY instrument ORDER BY generated_at) AS prev_bias
        FROM booksmart_data.staging_mech_directives
        WHERE generated_at >= '2026-08-01'
    ),
    marked AS (
        SELECT *,
               SUM(CASE WHEN bias IS DISTINCT FROM prev_bias THEN 1 ELSE 0 END)
                   OVER (PARTITION BY instrument ORDER BY generated_at) AS run_id
        FROM d
    ),
    runs AS (
        SELECT instrument, run_id, bias, MIN(generated_at) AS run_start
        FROM marked
        GROUP BY 1, 2, 3
    ),
    s AS (
        SELECT id,
               instrument,
               signal_type,
               generated_at,
               COALESCE((payload->>'timestamp')::timestamptz, generated_at) AS signal_at,
               payload->>'reemission_class' AS rule_class,
               (payload->>'reemission_suppressed')::boolean AS rule_suppressed
        FROM booksmart_data.signals
        WHERE payload->>'ai_provider' = 'mech' AND payload ? 'entry_price'
    )
    SELECT s.id,
           s.instrument,
           s.signal_type,
           m.bias AS directive_bias,
           r.run_start,
           ROUND((EXTRACT(EPOCH FROM (s.signal_at - r.run_start)) / 60)::numeric, 1)
               AS mins_since_flip,
           EXTRACT(EPOCH FROM (s.signal_at - r.run_start)) AS seconds_since_flip,
           s.rule_class,
           s.rule_suppressed
    FROM s
    LEFT JOIN LATERAL (
        SELECT bias, run_id
        FROM marked m
        WHERE m.instrument = s.instrument AND m.generated_at <= s.signal_at
        ORDER BY m.generated_at DESC
        LIMIT 1
    ) m ON TRUE
    LEFT JOIN runs r ON r.instrument = s.instrument AND r.run_id = m.run_id
    ORDER BY s.generated_at
) TO STDOUT WITH CSV HEADER
