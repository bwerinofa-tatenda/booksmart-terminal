-- A2 reachability, part 2: count (2), the addressable population.
--
-- Part 1 (probe_a2_reachability.sql) answered count (1): 579 of 1,095 directive
-- rows reach _select_regime. This part narrows those 579 to the rows A2 could
-- actually convert.
--
-- A2 changes `flow_agreement == "COHERENT"` to "not INTERNAL_DISAGREE" on the two
-- continuation arms (mech_directive.py:824, :831). For a row to change outcome,
-- ALL of these must already hold and only flow_agreement may block:
--   not r7                     -- measured 0 of 579 in part 1, so never blocks
--   dominant in (LONG, SHORT)
--   svi_state matches dominant -- TRENDING_/DRIFT_ on the same side
--   not r3_raw
--   flow_agreement in (INCONCLUSIVE, WARMING, EMERGING)
--                              -- COHERENT already passes; INTERNAL_DISAGREE still fails
--
-- Q4 and Q5 measure the last condition and `dominant`, which are both persisted.
-- svi_state and r3_raw are NOT persisted per cycle, so Q5's figure is an UPPER
-- BOUND on A2's addressable population, not the population itself. Stated as a
-- bound deliberately: a bound that is near zero settles the question, and a bound
-- that is large does not.
--
-- Connect with: psql -U booksmart -d booksmart

\echo '=== Q4. Join coverage first: can the fusion panel be reached from the directive row? ==='
SELECT
    count(*)                                            AS reached_rows,
    count(*) FILTER (WHERE d.cycle_id IS NULL)          AS no_cycle_id,
    count(f.id)                                         AS joined_on_cycle_id,
    count(f.flow_vote)                                  AS with_flow_vote
FROM booksmart_data.staging_mech_directives d
LEFT JOIN booksmart_data.staging_fusion_panels f
       ON f.cycle_id = d.cycle_id
      AND f.instrument IS NOT DISTINCT FROM d.instrument
WHERE d.rules_fired IS NOT NULL
  AND d.rules_fired NOT LIKE '%WAIT%';

\echo ''
\echo '=== Q5. flow_agreement on the reached rows, split by whether A2 touches it ==='
SELECT
    d.instrument,
    coalesce(f.flow_vote::jsonb ->> 'agreement', '(no panel row)')  AS flow_agreement,
    count(*)                                                        AS rows,
    CASE coalesce(f.flow_vote::jsonb ->> 'agreement', '')
        WHEN 'COHERENT'          THEN 'already passes, A2 changes nothing'
        WHEN 'INTERNAL_DISAGREE' THEN 'still blocked after A2'
        WHEN ''                  THEN 'unjoinable'
        ELSE                          'ADDRESSABLE by A2'
    END                                                             AS a2_effect
FROM booksmart_data.staging_mech_directives d
LEFT JOIN booksmart_data.staging_fusion_panels f
       ON f.cycle_id = d.cycle_id
      AND f.instrument IS NOT DISTINCT FROM d.instrument
WHERE d.rules_fired IS NOT NULL
  AND d.rules_fired NOT LIKE '%WAIT%'
GROUP BY d.instrument, 2, 4
ORDER BY d.instrument, rows DESC;

\echo ''
\echo '=== Q6. The upper bound: addressable agreement AND a directional dominant ==='
\echo '-- Restricted to rows that landed BALANCE or COILING, since a row already on'
\echo '-- CONTINUATION_* or REVERSAL_* is not one A2 can convert.'
SELECT
    d.instrument,
    count(*)                                                            AS reached_balance_or_coiling,
    count(*) FILTER (
        WHERE f.flow_vote::jsonb ->> 'agreement' NOT IN ('COHERENT', 'INTERNAL_DISAGREE')
    )                                                                   AS agreement_addressable,
    count(*) FILTER (
        WHERE f.flow_vote::jsonb ->> 'agreement' NOT IN ('COHERENT', 'INTERNAL_DISAGREE')
          AND f.dominant_side IN ('LONG', 'SHORT')
    )                                                                   AS upper_bound_addressable
FROM booksmart_data.staging_mech_directives d
LEFT JOIN booksmart_data.staging_fusion_panels f
       ON f.cycle_id = d.cycle_id
      AND f.instrument IS NOT DISTINCT FROM d.instrument
WHERE d.rules_fired IS NOT NULL
  AND d.rules_fired NOT LIKE '%WAIT%'
  AND d.regime IN ('BALANCE', 'COILING')
GROUP BY ROLLUP (d.instrument)
ORDER BY d.instrument NULLS LAST;

\echo ''
\echo '=== Q7. Control: is dominant_side directional at all on these rows? ==='
\echo '-- If dominant is almost never LONG/SHORT, then flow_agreement is not the'
\echo '-- binding constraint and A2 is the wrong lever regardless of its own count.'
SELECT
    coalesce(f.dominant_side, '(unjoined)')  AS dominant_side,
    count(*)                                 AS rows
FROM booksmart_data.staging_mech_directives d
LEFT JOIN booksmart_data.staging_fusion_panels f
       ON f.cycle_id = d.cycle_id
      AND f.instrument IS NOT DISTINCT FROM d.instrument
WHERE d.rules_fired IS NOT NULL
  AND d.rules_fired NOT LIKE '%WAIT%'
  AND d.regime IN ('BALANCE', 'COILING')
GROUP BY 1
ORDER BY rows DESC;
