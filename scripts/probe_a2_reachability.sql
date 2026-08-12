-- A2 reachability count (D188's release condition).
--
-- A2 lowers the continuation bar from `flow_agreement == "COHERENT"` to
-- "not INTERNAL_DISAGREE" at mech_directive.py:824 and :831. Both lines sit
-- inside _select_regime, which mech_directive.py:645-648 reaches ONLY when no
-- WAIT-class rule fired. D188 holds A2 until that reachable population is
-- counted, so a null result after it ships cannot be read as the ruling being
-- wrong when it was simply never exercised.
--
-- Q1 answers "how often is _select_regime reached at all".
--
-- Discriminator: `rules_fired` is a JSON array of "{id} {note}" strings built at
-- mech_directive.py:744. Every WAIT-class note carries the literal WAIT (R1, the
-- unsuspended R2, the unsuspended R3, the unsuspended R4, R6, R8) and none of the
-- five non-WAIT notes does (both `suspended (archetype D ...)` arms, R5, R7, and
-- `R3/R8 suspended (reversal candidate)`). So `rules_fired NOT LIKE '%WAIT%'`
-- is exactly `wait_class == False`.
--
-- Connect with: psql -U postgres -d booksmart
-- staging_mech_directives lives in the booksmart_data schema.

\echo '=== Q0. Row span and coverage, so the sample size is visible before any rate ==='
SELECT
    instrument,
    brief_mode,
    count(*)                                        AS rows,
    min(created_at)                                 AS first_row,
    max(created_at)                                 AS last_row,
    count(*) FILTER (WHERE rules_fired IS NULL)     AS rules_fired_null
FROM booksmart_data.staging_mech_directives
GROUP BY instrument, brief_mode
ORDER BY instrument, brief_mode;

\echo ''
\echo '=== Q1. Count (1): cycles reaching _select_regime, i.e. wait_class false ==='
SELECT
    instrument,
    count(*)                                                          AS cycles,
    count(*) FILTER (WHERE rules_fired NOT LIKE '%WAIT%')             AS reached_select_regime,
    round(100.0 * count(*) FILTER (WHERE rules_fired NOT LIKE '%WAIT%')
          / nullif(count(*), 0), 2)                                   AS pct_reached
FROM booksmart_data.staging_mech_directives
WHERE rules_fired IS NOT NULL
GROUP BY ROLLUP (instrument)
ORDER BY instrument NULLS LAST;

\echo ''
\echo '=== Q1b. Consistency check, NOT a second measurement ==='
\echo '-- wait_class true implies conviction WAIT and regime BALANCE (mech_directive.py:646,672).'
\echo '-- Any row in the first bucket refutes the discriminator and Q1 must not be believed.'
SELECT
    count(*) FILTER (WHERE rules_fired LIKE '%WAIT%'
                       AND (conviction <> 'WAIT' OR regime <> 'BALANCE'))  AS waitclass_rows_that_disagree,
    count(*) FILTER (WHERE rules_fired NOT LIKE '%WAIT%')                  AS reached_rows,
    count(*) FILTER (WHERE rules_fired NOT LIKE '%WAIT%'
                       AND conviction = 'WAIT')                            AS reached_but_still_wait_on_n0,
    count(*) FILTER (WHERE rules_fired NOT LIKE '%WAIT%'
                       AND regime IN ('CONTINUATION_UP', 'CONTINUATION_DOWN')) AS reached_and_continued
FROM booksmart_data.staging_mech_directives
WHERE rules_fired IS NOT NULL;

\echo ''
\echo '=== Q2. Of the reached rows, where did _select_regime land? ==='
\echo '-- A2 can only ever convert a row that landed on COILING or BALANCE into a'
\echo '-- CONTINUATION. Rows already on CONTINUATION_* or REVERSAL_* are not addressable.'
SELECT
    instrument,
    regime,
    count(*) AS rows
FROM booksmart_data.staging_mech_directives
WHERE rules_fired IS NOT NULL
  AND rules_fired NOT LIKE '%WAIT%'
GROUP BY instrument, regime
ORDER BY instrument, rows DESC;

\echo ''
\echo '=== Q3. R7 on the reached rows, since R7 blocks CONTINUATION_* outright ==='
\echo '-- mech_directive.py:821. An R7 row is not addressable by A2 whatever'
\echo '-- flow_agreement says, so it comes out of the denominator for count (2).'
SELECT
    instrument,
    count(*)                                                  AS reached,
    count(*) FILTER (WHERE rules_fired LIKE '%R7 %')           AS reached_with_r7,
    count(*) FILTER (WHERE rules_fired NOT LIKE '%R7 %')       AS reached_without_r7
FROM booksmart_data.staging_mech_directives
WHERE rules_fired IS NOT NULL
  AND rules_fired NOT LIKE '%WAIT%'
GROUP BY ROLLUP (instrument)
ORDER BY instrument NULLS LAST;
