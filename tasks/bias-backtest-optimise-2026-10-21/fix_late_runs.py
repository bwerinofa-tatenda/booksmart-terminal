"""Replace the 30m runs that fired about 29 minutes late with the on-mark replay's answers.

The late rows (D646 cadence, marks 2026-10-14 to 2026-10-19) are first copied to BACKUP, then each
is overwritten in place with the replay row for the same product and mark. Without --apply the
whole transaction runs and is rolled back, so the counts can be read first.
"""
import argparse
import csv
import io
import json
import subprocess
import sys

sys.path.insert(0, "scripts")
from bias_backtest import PSQL  # noqa: E402

REPLAY = "D:/booksmart-data/research/bias_replay_2026-10-19.jsonl"
BACKUP = "research.outlook_runs_late_backup_20261021"
EXPECTED = 502
LATE = ("frame = '30m' AND trigger = 'scheduled' "
        "AND as_of - close_at > interval '20 minutes'")

SQL = f"""
BEGIN;
CREATE TEMP TABLE fix (doc jsonb) ON COMMIT DROP;
COPY fix FROM STDIN WITH (FORMAT csv);
{{rows}}\\.
CREATE TABLE {BACKUP} AS SELECT * FROM booksmart_data.outlook_runs WHERE {LATE};
UPDATE booksmart_data.outlook_runs o SET
    contract = f.doc->>'contract',
    generated_at = (f.doc->>'generated_at')::timestamptz,
    as_of = (f.doc->>'as_of')::timestamptz,
    status = f.doc->>'status',
    permission = f.doc->>'permission',
    confidence = f.doc->>'confidence',
    answer = f.doc->'answer',
    facts = f.doc->'facts',
    model = f.doc->>'model',
    attempts = f.doc->'attempts',
    error = f.doc->>'error'
FROM fix f, {BACKUP} b
WHERE o.id = b.id
  AND o.instrument = f.doc->>'instrument'
  AND o.close_at = (f.doc->>'close_at')::timestamptz;
DO $$
DECLARE backed int; marks int; still_late int;
BEGIN
    SELECT count(*), count(DISTINCT (instrument, close_at)) INTO backed, marks FROM {BACKUP};
    SELECT count(*) INTO still_late FROM booksmart_data.outlook_runs WHERE {LATE};
    RAISE NOTICE 'backed up %, distinct marks %, still late %', backed, marks, still_late;
    IF backed <> {EXPECTED} OR marks <> backed OR still_late <> 0 THEN
        RAISE EXCEPTION 'refusing: expected {EXPECTED} rows on distinct marks and none left late';
    END IF;
END $$;
SELECT b.instrument, count(*) AS replaced,
       count(*) FILTER (WHERE b.permission IS DISTINCT FROM o.permission) AS permission_changed,
       count(*) FILTER (WHERE b.status <> 'answered') AS were_unanswered
FROM {BACKUP} b JOIN booksmart_data.outlook_runs o USING (id)
GROUP BY 1 ORDER BY 1;
{{end}};
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="commit instead of rolling back")
    args = parser.parse_args()
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    with open(REPLAY, encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                writer.writerow([json.dumps(json.loads(line))])
    sql = SQL.replace("{rows}", buffer.getvalue()).replace("{end}", "COMMIT" if args.apply else "ROLLBACK")
    result = subprocess.run([*PSQL, "-v", "ON_ERROR_STOP=1", "-f", "-"], input=sql, capture_output=True,
                            text=True, encoding="utf-8", errors="replace", check=False)
    print(result.stdout, result.stderr, f"psql exit {result.returncode}", "applied" if args.apply else "rolled back",
          sep="\n")


if __name__ == "__main__":
    main()
