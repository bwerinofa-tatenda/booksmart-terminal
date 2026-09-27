-- Every narrative envelope that carries prose, for the garble scan (scan.py).
-- Run inside timescaledb: psql -U booksmart -d booksmart -A -t -o /tmp/prose.json -f /tmp/prose.sql
select json_agg(t order by t.id) from (
  select id, instrument, generated_at,
         narrative_envelope->>'status' as status,
         narrative_envelope->>'reason' as reason,
         narrative_envelope->>'prose' as prose,
         narrative_envelope->'bound_values' as bound
  from booksmart_data.staging_mech_directives
  where narrative_envelope->>'prose' is not null
) t;
