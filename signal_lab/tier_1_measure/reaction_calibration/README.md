# Reaction Calibration

**Status:** shipped (read-only tooling); store fills after deploy + soak.

Host-only, read-only horizon calibration report over the `level_reactions`
SQLite table. It answers the prior-calibration question that the touch-tracking
feature exists to measure: *how often does a level of a given horizon / age / tier
actually hold versus break versus trap?*

## What it reads

The `level_reactions` table — one row per terminal level-reaction scenario the
`LevelReactionMonitor` emits (S1 hold / S2 break / S3 trap / S4 balance /
S5 grind / S6 phantom, plus the naked hi/lo outcomes `NAKED_HOLD` /
`NAKED_BREAK`). Hi/lo levels also carry provenance: `horizon`
(`session|daily|weekly|monthly`) and `level_age_days`.

The database is opened **read-only** (`file:{path}?mode=ro`, `uri=True`) directly
via `sqlite3`, not through the live SQLAlchemy engine, so the report is safe to
run against a production `options.db` while the app is writing to it. It performs
exactly one `GROUP BY` query and buckets in Python; it never writes.

## Buckets and metrics

Each terminal row is bucketed by:

- **horizon** — `session` / `daily` / `weekly` / `monthly`, or `structure` when
  the row has no hi/lo provenance (a confluence / resting level).
- **level-age band** — `[0-1)`, `[1-3)`, `[3-7)`, `[7-30)`, `[30+)`, or `null`
  (no age, e.g. ordinary structure levels).
- **tier** — `A` / `B` / `C`.
- **role** — `support` / `resistance`.

Per-bucket metrics (a count `n` plus rates over `n`):

- `hold` = S1_CONFIRMED, `break` = S2_CONFIRMED, `trap` = S3_CONFIRMED,
  `phantom` = S6_PHANTOM, `n_hold` = NAKED_HOLD, `n_break` = NAKED_BREAK.
- `S4_BALANCE` / `S5_WATCH` are printed as raw secondary counts (`bal/grind`),
  not rates — they are not directional outcomes.

A separate **naked roll-up** collapses the NAKED_HOLD / NAKED_BREAK rows by
horizon × age.

## Low-data caveat

Below `--min-rows` (default 30) the report prints a header line
`INSUFFICIENT FOR CALIBRATION` and degrades the table to **raw counts** — the
rates would be statistical noise. Until the naked-tracking + provenance feature
has been **deployed and soaked**, the store is near-empty and this guard will
trip. There is deliberately no `minute_bars` replay / backfill synthesis: the
calibration dataset accumulates only from live touches.

## Run

```bash
python signal_lab/tier_1_measure/reaction_calibration/reaction_calibration.py
python signal_lab/tier_1_measure/reaction_calibration/reaction_calibration.py --days 30
python signal_lab/tier_1_measure/reaction_calibration/reaction_calibration.py --db /alt/path.db --instrument GC
python signal_lab/tier_1_measure/reaction_calibration/reaction_calibration.py --min-rows 0
```

Flags: `--db` (default `D:/booksmart-data/options.db`), `--days` (0 = all rows,
the default), `--instrument`, `--min-rows` (default 30). Requires
`pip install -e .[dev]` so `booksmart` is importable for the shared types, though
the report itself reads only `sqlite3`.
