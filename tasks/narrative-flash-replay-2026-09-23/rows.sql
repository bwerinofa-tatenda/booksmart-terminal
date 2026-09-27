-- The five accepted narratives that gave a level a role the mech never gave
-- (docs/narrative-brief-evaluation-2026-09-20.md section 4). 2820, 2823, 2981
-- and 3015 use a wall; 3064 uses VAH.
-- Run inside timescaledb: psql -U booksmart -d booksmart -A -t -o /tmp/rows.json -f /tmp/rows.sql
select json_agg(t order by t.id) from (
  select id, instrument, generated_at, regime, bias, conviction, primary_p,
         dimensions_aligned, invalidation, squeeze_watch, alt1_bias, alt1_p,
         alt1_activation, alt2_bias, alt2_p, alt2_activation, digest_text,
         inputs_json, narrative_envelope
  from booksmart_data.staging_mech_directives
  where id in (2820, 2823, 2981, 3015, 3064)
) t;
