# Section 30 — Database Layer

> **Scope:** Dual-database design (TimescaleDB + SQLite), Alembic migrations, and the options repository.

---

## 30.1 Dual-Database Design — TimescaleDB for Metrics, SQLite for Options

BookSmart uses two databases with distinct roles:

| Database | Engine | Location | Purpose |
|---|---|---|---|
| TimescaleDB | PostgreSQL 16 + TimescaleDB extension | Docker container, port 5432 | Time-series indicator output, VPIN metrics, system metrics |
| SQLite | SQLite via `aiosqlite` | Host volume `D:/booksmart-data/options.db` | Options chain snapshots, UOA events, market briefs, AI signals |

**Design Decision:** SQLite for options data avoids exposing a PostgreSQL write connection in the options pipeline — options data is written sequentially (one snapshot at a time) with no concurrent writers, which is SQLite's optimal use case. SQLite also allows the options DB to be copied, inspected, and shared as a single file without database tooling.

TimescaleDB is used for VPIN metrics because they are high-frequency time-series data that benefit from TimescaleDB's hypertable chunking and automatic compression.

---

## 30.2 Alembic Migrations

**Files:** `alembic/`, `alembic.ini`

Two migration scripts are present:

| File | What It Creates |
|---|---|
| `0001_add_vpin_metrics.py` | `vpin_metrics` hypertable with instrument, timestamp, vpin, bucket_imbalance |
| `0002_add_system_metrics.py` | `system_metrics` hypertable with metric_name, value, timestamp |

Migrations run with:
```bash
alembic upgrade head
```

**Warning:** Alembic migrations target TimescaleDB only (`DATABASE_URL` env var). SQLite schema is managed separately via `OptionsBase.metadata.create_all` and `BriefsBase.metadata.create_all` (called from `create_options_tables()` and `create_briefs_tables()` respectively) — see §30.3. There are no Alembic migrations for SQLite, so non-additive schema changes require a manual data migration.

---

## 30.3 Options Repository — SQLite Schema and Sync Access

**Files:** `src/booksmart/options/repository.py`, `src/booksmart/options/models.py`, `src/booksmart/core/database.py`

`OptionsRepository` uses **synchronous** SQLAlchemy ORM with a session factory built by `init_sqlite()` and consumed via the `get_sqlite_session()` context manager (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\core\database.py:114-156`). There is no `aiosqlite` and no async access path — every options write happens on the asyncio event loop thread but uses synchronous SQLAlchemy under the hood. This is acceptable because options writes happen at most a few times per minute (one snapshot per options-engine cycle), so the blocking time is negligible.

Tables are defined as ORM models (`OptionsBase.metadata.create_all`) rather than raw `CREATE TABLE` statements. The `init_sqlite()` + `create_options_tables()` calls in `main.py` stage 3 ensure the schema exists before any write.

### Tables

| Table | Model | Purpose |
|---|---|---|
| `options_snapshots` | `OptionsSnapshotModel` | One row per options-engine cycle: spot, total GEX, zero-gamma strike, call/put walls, P/C ratio, top-5 GEX (JSON-encoded blob) |
| `options_strike_data` | `OptionsStrikeDataModel` | One row per (snapshot, strike, expiration, call/put): bid, ask, volume, OI, delta, gamma, IV, GEX-by-OI, GEX-by-volume, OI / volume change deltas |
| `options_daily_reference` | `OptionsDailyReferenceModel` | One row per (date, symbol, strike, expiration): EOD call/put OI baseline + first-fetch call/put volume of the day |

**Snapshots are not stored as JSON blobs.** They are normalised across the snapshot/strike-data table pair. The only JSON-encoded field is `top_5_gex` on the snapshot row — a small denormalised cache of the top-5 contributing strikes by absolute GEX, populated at write time so the frontend / brief layer doesn't need to recompute it. Schema evolution requires either a backwards-compatible model change (adding a nullable column) or an Alembic migration; ad-hoc field additions to `OptionsChainSnapshot` are **not** automatically reflected in the persisted schema.

### Briefs and signals tables

A second SQLAlchemy metadata namespace (`BriefsBase`) backs the briefs and signals tables. `create_briefs_tables()` (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\core\database.py:181-191`) imports `signals.repository` so the `SignalModel` is registered on `BriefsBase.metadata` before `create_all` runs:

| Table | Module | Purpose |
|---|---|---|
| `briefs` | `src/booksmart/briefs/repository.py` | Persisted AI-generated market briefs: content, killzone label, session, timestamp, `is_weekly` flag |
| `signals` | `src/booksmart/signals/repository.py` | Persisted AI-generated trade signals: direction, entry, SL, TP, killzone, multiplier, slot number, raw response, status |

Both tables share the same SQLite file. The split between `OptionsBase` and `BriefsBase` is purely organisational — it lets the options layer stand alone for tests and scripts that don't need brief/signal models loaded.

**Scalability:** A typical day produces ~24 options snapshots and 6 daily briefs + 0–40 signals depending on killzone activity. Annual row counts:
- `options_snapshots` — ~8,700/year
- `options_strike_data` — ~8,700 × ~250 strikes = ~2.2M/year (still trivial for SQLite)
- `briefs` — ~2,200/year (daily briefs + ~50 weekly recaps)
- `signals` — ~5,000–10,000/year

`OptionsRepository.purge_old_data(days=30)` provides a sliding-window cleanup hook that callers can wire up to a scheduled job if disk usage becomes a concern.

---

## 30.4 Configuration

```env
DATABASE_URL=postgresql+asyncpg://booksmart:password@timescaledb:5432/booksmart
SQLITE_PATH=/app/data/options.db  # (or D:/booksmart-data/options.db on host)
```

Both paths are configured in `Settings` (root config) and passed to their respective modules at startup in `main.py`.
