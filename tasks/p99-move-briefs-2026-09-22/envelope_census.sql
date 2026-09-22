-- Every narrative envelope since the layer went live, for the D586 census.
-- Run: docker exec booksmart-timescaledb-1 psql -U booksmart -d booksmart -q -f /tmp/envelope_census.sql
copy (
  select row_to_json(t) from (
    select id, instrument, generated_at, regime as directive_regime,
           narrative_envelope->>'status'      as status,
           narrative_envelope->>'reason'      as reason,
           narrative_envelope->>'regime'      as narr_regime,
           narrative_envelope->>'prose'       as prose,
           narrative_envelope->'bound_values' as bound
    from booksmart_data.staging_mech_directives
    where narrative_envelope is not null
      and generated_at >= '2026-09-14 16:36:00+00'
    order by generated_at
  ) t
) to stdout;
