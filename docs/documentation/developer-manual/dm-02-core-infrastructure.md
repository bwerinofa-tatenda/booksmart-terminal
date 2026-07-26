# Section 2 — Core Infrastructure

> **Scope:** This section covers the five foundational modules that every other part of the codebase depends on — the event bus, the scheduler, the database layer, migrations, structured logging, and timezone handling. These modules live under `src/booksmart/core/` and are intentionally free of business logic. Treat them as the platform, not the application.

---

## 2.1 EventBus — Pub/Sub Backbone

**File:** `src/booksmart/core/event_bus.py`

### Design Decision

The `EventBus` class implements a lightweight, in-process publish/subscribe pattern backed by nothing more than a `defaultdict` of handler lists. There is no network broker (no Redis Pub/Sub, no Kafka, no NATS) — this is a deliberate choice. BookSmart is a single-process Python application; the latency and operational overhead of an external broker would be pure cost with no benefit at this scale.

The bus was introduced specifically to decouple the indicator layer from the AI engine and Telegram delivery. Before it existed, indicators called into the AI engine directly, making the call graph a tangle of import-time dependencies. Now an indicator fires a `SignalGenerated` event and has zero knowledge of what happens next. Subscribers register themselves at startup, and the bus routes accordingly.

Alternatives considered and rejected:
- **`asyncio.Queue`**: Good for producer/consumer pipelines but requires a dedicated consumer task per channel and does not naturally support multiple independent subscribers on the same event type.
- **External broker (Redis/NATS)**: Operationally heavier than the problem warrants; suitable if the system were to split into multiple processes or services.

### Subscribe / Publish API

```python
bus = EventBus()

# Registration — handler can be sync or async
bus.subscribe(SignalGenerated, my_async_handler)
bus.subscribe(SignalGenerated, my_sync_callback)

# Async publish — preferred, awaitable
await bus.publish(SignalGenerated(symbol="MNQ", direction="long"))

# Sync fire-and-forget — use only from non-async call sites
bus.publish_sync(SignalGenerated(symbol="MNQ", direction="long"))
```

`subscribe(event_type, handler)` appends the callable to the list keyed by the event's **class object**, not a string. This means event types are actual Python types — typos in event names become `NameError`s at import time rather than silent misses at runtime.

`unsubscribe(event_type, handler)` silently swallows a `ValueError` if the handler isn't found. That's fine for teardown code but means double-unsubscribe is invisible.

`subscriber_count(event_type)` is a diagnostic helper; use it in tests to assert wiring.

`clear()` removes all subscribers — useful in test isolation, dangerous in production.

### Async Handlers

`publish()` inspects each handler with `inspect.iscoroutinefunction()`. Coroutine handlers are wrapped in `asyncio.create_task()` and awaited sequentially after the synchronous handlers have already run. This means:

1. All sync handlers run first, in registration order, in the calling coroutine.
2. Async tasks are created (scheduled) for all async handlers before any of them is awaited.
3. Then each task is awaited in turn.

This is **not** true concurrency among async handlers — tasks are awaited one-by-one. If you have three async subscribers and one of them hangs, the next two are blocked. For the current workload (Telegram delivery, AI scoring) this is fine. If you add a slow subscriber, be aware of this.

Exceptions in both sync and async handlers are caught and logged; they do not propagate to the publisher. A broken subscriber cannot crash the publish call, but it also cannot signal failure back to the emitter.

`publish_sync()` calls `asyncio.get_running_loop().create_task(self.publish(event))`. If there is no running loop, the event is **silently dropped** with a WARNING log. This is the single biggest sharp edge on the bus — sync callers in threads or startup code outside the event loop will lose events with no error raised.

### Assumptions

- All events are simple Python dataclass or object instances.
- All subscribers are registered before the first publish. Late registration after a publish is safe but means the new subscriber missed earlier events — there is no replay.
- The application runs in a single asyncio event loop. Multi-loop scenarios (e.g., running a second loop in a thread) are not supported.

### Warnings & Constraints

- **No persistence.** Events are in-memory only. A crash loses all in-flight events.
- **No backpressure.** A slow subscriber delays the entire `publish()` call for subsequent async handlers.
- **`publish_sync` in a thread without a loop silently drops the event.** This is logged at WARNING, not ERROR. If you're calling `publish_sync` from a background thread, verify that the main event loop is accessible.
- **`clear()` in production is a footgun.** It removes all subscriptions globally, including those set up by unrelated modules.

### Scalability

At 10× the current event volume, the bottleneck will likely be the sequential await of async handler tasks in `publish()`. If, for example, `SignalGenerated` grows to 10 subscribers and some are I/O-bound (database writes, HTTP calls), the publish latency stacks additively. Consider migrating heavy subscribers to `asyncio.Queue`-based workers that consume events off a queue rather than being directly awaited by the bus.

---

## 2.2 Scheduler — APScheduler Wrapper

**File:** `src/booksmart/core/scheduler.py`

### Design Decision

The `Scheduler` class wraps APScheduler's `AsyncIOScheduler`. APScheduler was chosen over alternatives (`schedule`, raw `asyncio.sleep` loops, Celery beat) because it integrates natively with `asyncio`, supports both cron-style and interval triggers in the same instance, and handles the messy edge cases of missed jobs out of the box.

The wrapper exists to enforce three invariants globally:
1. **`coalesce=True`** — if the system is paused or overloaded and a job misses one or more fire times, it runs exactly once on recovery rather than N times in rapid succession. Without this, a 1-minute options-fetch job that misses 30 slots during a long GC pause would fire 30 times back-to-back.
2. **`max_instances=1`** — prevents overlapping executions of the same job. If an AI analysis cycle takes longer than its scheduled interval, a second instance is not spawned.
3. **`misfire_grace_time=60`** — a job that fires within 60 seconds of its scheduled time is still considered on time and will run. Beyond 60 seconds it is treated as missed and subject to the coalesce behaviour.

### Cron Jobs

```python
scheduler.add_cron_job(
    fetch_options_chain,
    hour=9,
    minute=30,
    day_of_week="mon-fri",
    job_id="options_open_fetch",
)
```

`add_cron_job()` accepts `hour`, `minute`, and `day_of_week` as keyword arguments and passes only the provided fields to APScheduler's `CronTrigger`. Fields not passed default to APScheduler's wildcard (`*`), which means omitting `day_of_week` fires on all days. Always pass `job_id` — it is the only stable handle for `remove_job()` and for log correlation.

### Interval Jobs

```python
scheduler.add_interval_job(
    refresh_calendar,
    minutes=15,
    job_id="calendar_refresh",
)
```

Intervals are expressed in `minutes` and `seconds`. There is no `hours` parameter on the wrapper — if you need an hourly job, pass `minutes=60`. `replace_existing=True` is set on every `add_job` call, so re-registering the same `job_id` silently replaces the existing entry rather than creating a duplicate.

### DST Awareness

The scheduler's timezone is set at construction time via `Scheduler(timezone="UTC")`. The default and the expected production value is `"UTC"`. Since all internal scheduling is UTC-anchored and display conversion is handled separately by `timezone.py`, DST is simply not a concern for the scheduler itself. Do not construct the scheduler with a DST-observing timezone (e.g., `"America/Chicago"`) unless you want cron triggers to shift by an hour during DST transitions. If you must schedule relative to a market's local time, compute the UTC equivalent before registering the job.

`shutdown()` calls APScheduler's `shutdown(wait=True)`, which blocks until all currently executing jobs complete. This is the correct behaviour for a clean application shutdown — a job mid-flight should not be killed.

### Assumptions

- `start()` is called after the asyncio event loop is already running. Calling it before the loop is up will result in APScheduler being unable to attach to the loop.
- Job functions are either regular coroutines or standard callables. Lambda expressions work but produce unhelpful job IDs if `job_id` is not supplied.
- All job IDs are unique across the application lifetime. Duplicate IDs are silently replaced due to `replace_existing=True`.

### Warnings & Constraints

- **`shutdown(wait=True)` blocks the thread.** If a job is stuck in an infinite loop, the shutdown will hang. Set an upper bound on job execution time via your own logic.
- **No persistent job store is configured.** All scheduled jobs are in-memory. A restart loses the schedule; jobs must be re-registered at startup.
- **`remove_job()` swallows the not-found exception**, logging only a WARNING. If you remove a job by ID and the ID was wrong, you will not find out at call time.

### Scalability

APScheduler's `AsyncIOScheduler` runs all job management on the main event loop thread. At 10× the current number of jobs, the in-memory job store lookup remains O(n) but the real concern is job execution time — long-running jobs hold the event loop's thread. Consider offloading heavy job callbacks to a `ThreadPoolExecutor` via `asyncio.get_event_loop().run_in_executor()` if CPU-bound work is added to the schedule.

---

## 2.3 Database Layer — PostgreSQL (TimescaleDB) + SQLite Dual-Store Rationale

**File:** `src/booksmart/core/database.py`

### Design Decision

BookSmart uses two databases simultaneously, and that is intentional:

| Store | Engine | Driver | Usage |
|---|---|---|---|
| PostgreSQL + TimescaleDB | Async (SQLAlchemy `asyncpg`) | `asyncpg` | Time-series market data, tick storage, signals, AI outputs |
| SQLite | Sync (SQLAlchemy standard) | `sqlite3` (stdlib) | Options chain snapshots, market briefs |

The split exists for a practical reason: **options chain data arrives in large, self-contained snapshots that are read once per cycle and then effectively replaced**. SQLite handles this pattern well — it requires no running server, is trivially backed up by file copy, and supports the synchronous access pattern used by the options processing pipeline without the overhead of asyncpg connection management. TimescaleDB, on the other hand, is essential for the time-series queries over tick data where hypertable partitioning and continuous aggregates provide query performance that a standard PostgreSQL table or SQLite cannot match.

Alternatives considered:
- **SQLite for everything**: Inadequate for concurrent async writes and unsuitable for time-series range queries at scale.
- **PostgreSQL for everything**: Options snapshot data does not need the operational overhead of a running Postgres server in development and testing environments; SQLite makes local development dependency-free for that subsystem.
- **MongoDB / document stores**: The data is relational and time-series; a document store would sacrifice query expressiveness without gaining anything meaningful.

The shared `Base` class (`class Base(DeclarativeBase)`) is the SQLAlchemy declarative base for all PostgreSQL models. Options models use a separate `OptionsBase` imported from `..options.models`, and briefs use `BriefsBase` from `..briefs.repository`. This separation ensures that `Base.metadata.create_all()` does not accidentally create SQLite-targeted tables in Postgres and vice versa.

---

## 2.4 DatabaseConfig and Connection Lifecycle

**File:** `src/booksmart/core/database.py`

### Initialisation

Both engines are module-level singletons held in private globals (`_pg_engine`, `_pg_session_factory`, `_sqlite_engine`, `_sqlite_session_factory`). They start as `None` and must be explicitly initialised before any session is requested.

**PostgreSQL:**

```python
engine = await init_postgres(
    "postgresql+asyncpg://booksmart:booksmart_dev@localhost:5432/booksmart"
)
```

`init_postgres()` creates an `AsyncEngine` with a connection pool of `pool_size=10`, `max_overflow=20` (allowing up to 30 total connections under burst load), and `pool_pre_ping=True` (validates connections before handing them to the application, avoiding stale-connection errors after network blips). The `database_url` passed to the engine is logged with the `host:port/db` portion only — credentials are stripped by splitting on `@`.

**SQLite:**

```python
init_sqlite("./data/options.db")
```

`init_sqlite()` is synchronous. It creates the parent directory if it does not exist (`db_path.parent.mkdir(parents=True, exist_ok=True)`) before constructing the engine, so you will never get a `FileNotFoundError` for the containing directory.

### Session Usage

Both session factories expose context-manager accessors that handle commit/rollback/close automatically:

```python
# PostgreSQL — async
async with get_pg_session() as session:
    result = await session.execute(select(TickData).where(...))

# SQLite — sync
with get_sqlite_session() as session:
    rows = session.execute(select(OptionsSnapshot)).scalars().all()
```

Both managers commit on clean exit and roll back on any exception, then always close the session in the `finally` block. `expire_on_commit=False` is set on both factories — accessed attributes on committed model instances remain valid after the `with` block exits, which is important when returning ORM objects from repository functions.

Calling either context manager before the corresponding `init_*` function raises `RuntimeError` with an explicit message. This is preferable to a cryptic `AttributeError` on `None`.

### Health Checks

`pg_health_check()` (async) and `sqlite_health_check()` (sync) each execute `SELECT 1` and return a `bool`. Call these at startup after initialisation to confirm connectivity before the application begins accepting work. Both catch all exceptions and return `False` on failure — they never raise.

### Close Hooks

```python
await close_postgres()   # disposes async engine, nils globals
close_sqlite()           # disposes sync engine, nils globals
```

Both `close_postgres()` and `close_sqlite()` call `engine.dispose()`, which closes all pooled connections and resets the module-level globals to `None`. Call these during application shutdown (e.g., in a FastAPI `lifespan` context or a `finally` block in your entrypoint). After disposal, any attempt to use `get_pg_session()` or `get_sqlite_session()` will raise `RuntimeError` again, which is the correct failure mode.

`create_options_tables()` and `create_briefs_tables()` are convenience functions that call `metadata.create_all()` on the SQLite engine for their respective model registries. They are used during first-run setup and in tests. Note that schema changes to existing tables are **not** handled here — that is Alembic's job for Postgres and a manual migration for SQLite.

### Assumptions

- `init_postgres()` is called exactly once per process lifetime, before any `get_pg_session()` call.
- `init_sqlite()` is called exactly once per process lifetime, before any `get_sqlite_session()` call.
- The PostgreSQL URL uses the `postgresql+asyncpg://` scheme. Passing a `postgresql+psycopg2://` URL will fail at engine creation time with a driver mismatch.
- SQLite is accessed from a single thread. The synchronous engine uses SQLite's default `check_same_thread=True` behaviour. If you access SQLite from multiple threads, you must pass `connect_args={"check_same_thread": False}` to the engine — this is not currently done.

### Warnings & Constraints

- **The globals are not thread-safe for initialisation.** If two coroutines race on `init_postgres()`, the second call will overwrite the globals set by the first, orphaning the first engine and its connection pool. Initialise at startup before the event loop serves any requests.
- **`pool_pre_ping=True` adds one round-trip per connection checkout** when a stale connection is detected. This is the right default for long-running services but adds latency to the first query after an idle period.
- **SQLite does not support concurrent async writes.** Any async code path that needs to write to SQLite must do so from a thread executor or accept the blocking call on the event loop thread.

### Scalability

At 10× tick data volume, the PostgreSQL connection pool (`pool_size=10`, `max_overflow=20`) becomes the bottleneck before the database itself does. TimescaleDB's hypertable architecture will handle the data volume, but 30 concurrent connections is a soft ceiling on query throughput. PgBouncer in transaction-pooling mode in front of the Postgres instance is the standard remedy.

SQLite at 10× options snapshot data volume is unlikely to be a concern — snapshots are small and replaced frequently. The real risk is if concurrent write access is introduced; at that point SQLite must be replaced for that subsystem.

---

## 2.5 Alembic Migrations Strategy

**File:** `alembic.ini`

### Design Decision

Schema migrations for PostgreSQL are managed by Alembic with its `script_location` set to the `alembic/` directory at the project root. SQLite schema changes are currently handled by `create_all()` calls for initial setup — Alembic is not wired to SQLite. This is a deliberate simplification: SQLite holds ephemeral snapshot data, and its schema evolves rarely. If SQLite schema changes become frequent, add a second Alembic environment pointed at the SQLite file.

The `alembic.ini` connection URL (`postgresql+asyncpg://booksmart:booksmart_dev@localhost:5432/booksmart`) is a **development default**. It must be overridden in CI and production, either by setting `SQLALCHEMY_URL` in the environment or by editing the `sqlalchemy.url` key before running migrations. Never commit production credentials here.

Alembic logging is configured at `INFO` for the `alembic` logger and `WARN` for `sqlalchemy.engine` — migration SQL is not echoed to the console by default, which is the right balance between verbosity and noise.

### Running Migrations

```bash
# Apply all pending migrations
alembic upgrade head

# Roll back one step
alembic downgrade -1

# Generate a new migration after model changes
alembic revision --autogenerate -m "add_signal_table"
```

Always review autogenerated migrations before committing them. Alembic's autogenerate is good at detecting added/removed columns but will miss: custom PostgreSQL types, TimescaleDB hypertable declarations, check constraints defined outside the ORM, and index changes on existing columns in some cases.

### Assumptions

- All PostgreSQL models inherit from `Base` (defined in `database.py`) and are imported before Alembic inspects `Base.metadata`. If a model is not imported in the Alembic `env.py`, it will be invisible to autogenerate.
- TimescaleDB `create_hypertable()` calls are made in migrations manually, not via the ORM. Document these in migration file comments.
- Migrations run sequentially and are not parallelised. The `alembic_version` table in the database serialises this.

### Warnings & Constraints

- **The `alembic.ini` URL hardcodes a dev credential.** This is acceptable for local development but will cause a failed migration if a developer runs `alembic upgrade head` against a production database without overriding the URL.
- **Downgrade scripts are not always reversible** for destructive operations (column drops, table drops). Write downgrade logic explicitly; do not leave it as `pass`.
- **Alembic does not manage SQLite schema changes.** If `options.db` or `briefs.db` schema changes are needed, they require a manual migration path or a SQLite-targeted Alembic environment.

### Scalability

Alembic's approach scales without issue — migrations are run once at deployment, not during request handling. The only scalability concern is long-running migrations (e.g., backfilling a column on a large hypertable), which should be written as online operations using `NOT VALID` constraints and background workers rather than blocking `ALTER TABLE` statements.

---

## 2.6 Structured Logging

**File:** `src/booksmart/core/logging.py`

### Design Decision

Logging is built on `structlog`, layered over the standard `logging` module. The standard `logging` module is the integration point — all `logging.getLogger(__name__)` calls throughout the codebase feed into `structlog`'s processing pipeline, which means the rest of the codebase does not need to import `structlog` directly. This is the correct architecture: the logging module is infrastructure, not an API that every module couples to.

`structlog` was chosen over plain `logging` because it produces genuinely machine-parseable JSON in production. With plain `logging` and a `JSONFormatter`, you still get a string-formatted message inside a JSON wrapper — structlog produces first-class JSON fields from structured `key=value` logging calls.

### setup_logging

```python
setup_logging(
    level="INFO",         # DEBUG | INFO | WARNING | ERROR | CRITICAL
    fmt="json",           # "json" for production, "console" for development
    log_dir="data/logs",  # directory for the rotating file handler
)
```

Call this once, early in the application entrypoint, before any module does any logging. Calling it multiple times is safe (the root logger's handlers are cleared and rebuilt each time) but wasteful.

**Shared processors** applied to all log records:
- `merge_contextvars` — merges any structlog context variables bound to the current async task.
- `add_log_level` — injects the log level string into the structured record.
- `add_logger_name` — injects the logger's `__name__`, so you know which module emitted the record.
- `TimeStamper(fmt="iso")` — ISO 8601 timestamp, always UTC.
- `StackInfoRenderer` — renders stack traces as structured data rather than a raw string blob.
- `UnicodeDecoder` — normalises byte string values to Unicode.

**Console handler** writes to `stderr`. In development (`fmt="console"`), `ConsoleRenderer` uses colour output when stderr is a TTY, falling back to plain text when piped. In production (`fmt="json"`), the console handler also emits JSON — both stdout redirection and `stderr` piping are handled consistently.

**File handler** is a `RotatingFileHandler` that writes to `data/logs/booksmart.log`, rotating at **10 MB** with **5 backups**. The file handler always uses `JSONRenderer` regardless of the `fmt` argument — log files are always JSON, even in development, so they remain parseable by log aggregators. The total maximum disk usage for logs is 60 MB (`10 MB × (1 active + 5 backups)`).

**Noise suppression:** `httpx`, `httpcore`, `asyncio`, and `sqlalchemy.engine` are pinned to `WARNING` regardless of the global log level. This prevents DEBUG-level SQLAlchemy query echo and httpx wire logs from flooding output during development.

### Assumptions

- `setup_logging()` is called before the first log statement in any module. Python's logging system initialises lazily; modules that log at import time before `setup_logging()` is called will use the default unconfigured handler and output unstructured text.
- The `data/logs/` directory (or the `log_dir` argument) is writable. The function creates it if absent, but if the process lacks write permission, the `RotatingFileHandler` constructor will raise `PermissionError` and crash startup.
- `cache_logger_on_first_use=True` in the structlog config means the logger pipeline is built once per logger name and cached. Do not call `setup_logging()` after the application has begun logging; the cached pipelines will not pick up the new configuration.

### Warnings & Constraints

- **`root.handlers.clear()` removes any handlers added by third-party libraries** before `setup_logging()` is called. If a dependency configures a handler at import time, it will be wiped. This is usually desirable but worth knowing.
- **Rotating file handler is not async-safe.** File rotation is synchronous I/O on the event loop thread. Under very high log volume, this can introduce latency spikes. For production at scale, consider a `QueueHandler` that offloads file writes to a background thread.
- **Log files are always local.** There is no built-in shipping to a log aggregator (Loki, Elasticsearch, Datadog). Integrate at the infrastructure level (e.g., Promtail reading `booksmart.log`) rather than in the application.

### Scalability

At 10× throughput, the synchronous `RotatingFileHandler` becomes the main concern. A `logging.handlers.QueueHandler` feeding a `QueueListener` (standard library, no third-party dependency) that performs the actual file write in a background thread is the right fix. The structlog processing pipeline itself is fast — the processors listed are all in-memory string operations.

---

## 2.7 Timezone Handling Utilities and DST-Aware Scheduling

**File:** `src/booksmart/core/timezone.py`

### Design Decision

The timezone strategy is deliberately simple: **UTC everywhere internally, CAT (Central Africa Time, UTC+2) for display only.** The module is nine lines of substantive code and three functions. That brevity is a feature.

CAT has no DST. Zimbabwe, the implied deployment locale for the primary user base, observes UTC+2 year-round with no clock changes. This means the conversion function is a single fixed offset — `timezone(timedelta(hours=2))` — with no edge cases, no ambiguous times, no fold-handling, and no pytz/zoneinfo DST table lookups.

The `CAT` constant is a plain `datetime.timezone` object, which is part of the Python standard library. There is no dependency on `pytz` or `zoneinfo` for this module. If DST-observing timezones are ever needed (e.g., for New York session open/close display), `zoneinfo.ZoneInfo("America/New_York")` from the standard library is the right tool — do not reach for pytz in new code.

### API

```python
from booksmart.core.timezone import to_local, format_local, format_local_datetime, CAT

# Convert a UTC datetime to a CAT-aware datetime object
cat_dt = to_local(utc_dt)

# Format as "HH:MM" in CAT — most common use case in Telegram messages
time_str = format_local(utc_dt)               # → "14:35"

# Format as "YYYY-MM-DD HH:MM" in CAT
datetime_str = format_local_datetime(utc_dt)   # → "2026-03-31 16:35"
```

`to_local()` handles naive datetimes by assuming UTC (`dt.replace(tzinfo=timezone.utc)`). This is the right default — all datetimes produced internally are UTC, and naive datetimes in this codebase are assumed to be UTC by convention. A naive datetime that is actually local time passed into `to_local()` will be silently mislabelled; enforce UTC-awareness at the boundaries where external data enters the system.

`format_local()` uses `"%H:%M"` as its default format, which is the standard for time display in Telegram signal messages. Pass a custom `fmt` string if you need seconds or a different layout.

### Assumptions

- All `datetime` objects stored in the database and passed between modules are UTC. There is no enforcement mechanism — this is a convention that must be maintained by discipline.
- The deployment environment's primary display timezone is CAT (UTC+2) with no DST. If the application is deployed for users in a DST-observing timezone, this module needs extending.
- Naive datetimes are UTC. This assumption is encoded in `to_local()`'s fallback but is not validated elsewhere.

### Warnings & Constraints

- **There is no input validation on timezone-awareness.** A timezone-aware datetime in a non-UTC timezone (e.g., `America/New_York`) passed to `to_local()` will be correctly converted to CAT via `astimezone()`, but the result may be surprising if the caller expected UTC to be the input. Be explicit about what you pass in.
- **No DST logic for scheduling.** If market open/close times for DST-observing markets (CME, NYSE) are expressed as CAT times in configuration, they will be wrong by one hour during US DST transitions. The correct approach is to store all schedule times in UTC and recalculate them at DST transition events. See Section 2.2 on the Scheduler for how cron triggers interact with the UTC-anchored design.
- **`format_local` and `format_local_datetime` return strings.** They are formatting utilities for output, not for computation. Never parse their output back into `datetime` objects for further calculation — work with the `datetime` objects directly and format only at the final display boundary.

### DST-Aware Scheduling in Practice

Because the `Scheduler` is always constructed with `timezone="UTC"` and `timezone.py` uses a fixed UTC+2 offset, DST transitions in US markets affect only the *interpretation* of market open/close times in CAT, not the scheduling itself. For example, when the US moves to EDT (UTC-4 from UTC-5), CME open is at 23:00 UTC instead of 00:00 UTC. If a killzone job is scheduled at `hour=0, minute=0` UTC, it will fire an hour after the actual market open during EDT. The correct handling is to schedule these jobs in UTC, detect DST transition dates, and re-register the jobs with the correct UTC hour at each transition. This is not currently implemented — it is a known gap documented here for the next engineer who owns the killzone scheduler.

### Scalability

The timezone module has no scalability concerns. It performs arithmetic on datetime objects; it does not touch I/O, the database, or the event loop. At any volume, `to_local()` and the format functions are effectively free.

---

*End of Section 2 — Core Infrastructure.*
