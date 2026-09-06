-- Where the MECH_POSITION_OPEN gate fired, relative to the signal clusters.
--
-- The O4 counterfactual assumes the re-emissions are unchanged by suppressing
-- the first loop. That holds only if nothing about the first signal being SENT
-- is what admits or blocks the later loops. This gate is the candidate for
-- that coupling, so this counts how much of it lands inside a cluster window.
COPY (
    WITH s AS (
        SELECT id, instrument, generated_at
        FROM booksmart_data.signals
        WHERE payload->>'ai_provider' = 'mech' AND payload ? 'entry_price'
    ),
    a AS (
        SELECT id, instrument, created_at
        FROM booksmart_data.signal_attempts
        WHERE created_at >= '2026-08-14' AND failed_gate = 'MECH_POSITION_OPEN'
    )
    SELECT a.instrument,
           COUNT(*) AS gate_hits,
           COUNT(*) FILTER (
               WHERE EXISTS (
                   SELECT 1 FROM s
                   WHERE s.instrument = a.instrument
                     AND s.generated_at <= a.created_at
                     AND a.created_at < s.generated_at + INTERVAL '60 minutes'
               )
           ) AS inside_a_cluster_window
    FROM a
    GROUP BY 1
    ORDER BY 1
) TO STDOUT WITH CSV HEADER
