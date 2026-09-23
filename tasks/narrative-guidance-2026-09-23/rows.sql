-- The replay's ten rows: the five with an invented level role (2820, 2823, 2981,
-- 3015, 3064) and five garble rows from scan.out.txt (2937, 2970, 2996, 3025, 3045).
-- Run inside timescaledb: psql -U booksmart -d booksmart -A -t -o /tmp/rows.json -f /tmp/rows.sql
select json_agg(t order by t.id) from (
  select id, instrument, generated_at, regime, bias, conviction, primary_p,
         dimensions_aligned, invalidation, squeeze_watch, alt1_bias, alt1_p,
         alt1_activation, alt2_bias, alt2_p, alt2_activation, digest_text,
         inputs_json, narrative_envelope
  from booksmart_data.staging_mech_directives
  where id in (2820, 2823, 2981, 3015, 3064, 2937, 2970, 2996, 3025, 3045)
) t;
