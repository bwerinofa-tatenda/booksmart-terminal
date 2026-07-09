-- Read-only login role for out-of-process readers (signal_lab host tools,
-- eval_* harnesses, Telegram digests, boot rehydration). Grants SELECT across
-- both schemas the app owns (raw tape in `public`, app-state in
-- `booksmart_data`) and sets ALTER DEFAULT PRIVILEGES so tables created later
-- are readable too. This role can only read: no INSERT/UPDATE/DELETE grants.
--
-- Apply during the cold-cutover window (prod app down), operator supplies the
-- password (psql `-v pw` binds the `:'pw'` literal below):
--
--   docker compose -p booksmart exec -T timescaledb \
--     psql -v ON_ERROR_STOP=1 -U booksmart -d booksmart \
--     -v pw="<password>" -f - < scripts/sql/booksmart_ro.sql
--
-- Then point the host tools at it (see .env.example):
--   BOOKSMART_RO_URL=postgresql://booksmart_ro:<password>@localhost:5432/booksmart
--
-- Re-apply: this DROPs the role's grants implicitly via re-GRANT (idempotent);
-- if the role already exists, comment out the CREATE ROLE line and uncomment
-- the ALTER ROLE line to rotate the password instead.

CREATE ROLE booksmart_ro LOGIN PASSWORD :'pw';
-- ALTER ROLE booksmart_ro LOGIN PASSWORD :'pw';   -- use instead of CREATE on re-apply

GRANT CONNECT ON DATABASE booksmart TO booksmart_ro;
GRANT USAGE ON SCHEMA public, booksmart_data TO booksmart_ro;
GRANT SELECT ON ALL TABLES IN SCHEMA public, booksmart_data TO booksmart_ro;

ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO booksmart_ro;
ALTER DEFAULT PRIVILEGES IN SCHEMA booksmart_data GRANT SELECT ON TABLES TO booksmart_ro;
