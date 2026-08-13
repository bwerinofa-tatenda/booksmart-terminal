# D220's new defect: diagnosed, 2026-08-13

D220 asks this defect to have "its own row and its own diagnosis of the compose `depends_on`
condition", and says "do not fold it into T6". This is that diagnosis. Written in `tasks/` rather
than as a row because D-numbers are colliding and `work-inventory.md` is under the other session's
edit. Nothing has been applied. No code was changed and no row was edited.

Everything below is from `docker inspect` and container logs on the running stack. No database read
was needed.

## Verdict

**The compose `depends_on` condition is already correct, and changing it fixes nothing.** All three
products already declare `condition: service_healthy` on both `timescaledb` and `nats`
(`docker-compose.yml:44-47`, `:82-84`, `:119-121`). The condition is the strong one already.

The defect is that **`depends_on` is honoured only by `docker compose up`, never by the daemon's
restart policy**. All eight containers carry `restart: unless-stopped` (`:54` and equivalents). After
a `wsl --shutdown` recovery the daemon restarts them from that policy, and the policy has no
dependency graph. So the condition is never consulted on the path where it is needed.

That makes this a **code** fix, not a compose fix.

## The control

`diagnose` Phase 3 asks whether the healthy case also has the alleged cause. The alleged cause here
is a weak `depends_on` condition, and it is **absent**: the condition is already `service_healthy`.
Anyone who opens the compose file to fix this will find nothing wrong and conclude the hypothesis is
refuted. It is not refuted; it is aimed at the wrong mechanism.

The positive evidence is the start spread. `.State.StartedAt` for all eight containers:

| container | started at |
|---|---|
| nats | 09:10:09.962046576 |
| rithmic-bridge | 09:10:10.002556977 |
| watchdog | 09:10:09.991965403 |
| es | 09:10:10.008604191 |
| nq | 09:10:09.971937384 |
| timescaledb | 09:10:10.013201761 |
| **booksmart (GC)** | **09:10:10.020400948** |
| caddy | 09:10:10.016850816 |

Spread **58.4 ms**, and GC starts **7.2 ms after** timescaledb's container. The timescaledb
healthcheck is `pg_isready -U booksmart` on a 5 s interval (`:199-203`), so it cannot have reported
healthy inside 7.2 ms. A `service_healthy` gate would have serialised the start by at least one
healthcheck interval. 58 ms is the signature of a policy restart, and it is the proof.

This independently confirms D219's "inside 60 ms" from the container metadata rather than from logs.

## Full timeline of the 09:10:10Z recovery

| time (UTC) | event | source |
|---|---|---|
| 09:10:10.013 | timescaledb **container** starts | `docker inspect` |
| 09:10:10.020 | GC container starts, 7.2 ms later | `docker inspect` |
| 09:10:12.482 | app logs **"PostgreSQL connected"**, sets `postgres_ready = True` | GC log |
| 09:10:12.492 | app logs **"booksmart_data store ready"** | GC log |
| 09:10:15.552 | Postgres postmaster starts, listening on 5432 | timescaledb log |
| 09:10:27.334 | first `upsert_news_item failed` | GC log |
| 09:10:28.068 | `Startup recovery: backfill failed`, `CannotConnectNowError('the database system is starting up')` | GC log |
| 09:10:29.401 | `seed.start` | GC log |
| 09:10:29.420 | `seed.complete duration_seconds=0.021`, all five suites failed | GC log |
| 09:10:33.526 | Postgres: not properly shut down, automatic recovery in progress | timescaledb log |
| **09:10:33.736** | **Postgres ready to accept connections** | timescaledb log |

Two numbers matter. The database was unavailable for **23.7 s** after the app started, and the seed
ran **4.3 s too early**. That 4.3 s is the whole of the warm-up loss D220 records, on all three
products, at 2.75 recoveries/day.

**A correction to D220's own row while you are in there.** It gives the seed failures as
"09:10:58 to 09:11:08Z". Those are `system_metrics` gauge-write times, one collection cycle after
the fact. The seed itself ran at **09:10:29.401** and was over 19 ms later. The row's reasoning is
unaffected, but the timestamps cannot be compared against log times as written, and read literally
they put the failure 25 s *after* Postgres was ready, which inverts the causality.

## Second finding: the boot's readiness flag cannot detect unreadiness

This is separable from the restart-policy question and is arguably the more serious half, because it
is why the condition was never noticed.

`main.py:1790-1796` sets `postgres_ready = True` and logs `"PostgreSQL connected"` as soon as
`init_postgres` returns. But `init_postgres` (`core/database.py:64-87`) only calls
`create_async_engine`, and a SQLAlchemy engine is **lazy**: it opens no connection. `init_booksmart_data`
(`core/booksmart_data.py:92-137`) is the same shape and logs `"booksmart_data store ready"`.

So on this boot the app asserted both stores were up at **09:10:12.48**, which is **21.3 s before**
Postgres was ready and **3 s before the Postgres process had even started**. Every consumer then
discovered the truth independently and failed on its own.

`pool_pre_ping=True` does not cover this. Pre-ping validates a **pooled** connection against staleness;
it does not wait for a server that answers `CannotConnectNowError`.

There is no readiness wait anywhere: `wait_for_db`, `_wait_for_postgres` and any connect-retry return
nothing across `src/booksmart`.

## The fix, finished but unapplied

Handed over rather than applied because it is a behaviour change on the live startup path of three
products plus the watchdog, red-first testing is binding for it, and it is code, so it needs the
image rebuild rather than a container restart. That is an operator call.

**Seam.** `core/database.py`, next to the engine it validates. One function, used by both boot paths.

```python
async def wait_for_postgres(*, timeout_s: float = 60.0, interval_s: float = 1.0) -> bool:
    """Round-trip a trivial query until the server answers, or the budget expires.

    `init_postgres` builds a lazy engine and never connects, so an auto-heal
    restart hands the engine to consumers while Postgres is still replaying WAL.
    Returns True if the server answered.
    """
    deadline = time.monotonic() + timeout_s
    while True:
        try:
            async with get_pg_engine().connect() as conn:
                await conn.execute(text("SELECT 1"))
            return True
        except Exception:
            if time.monotonic() >= deadline:
                return False
            await asyncio.sleep(interval_s)
```

**Call site**, replacing the body of `main.py:1790-1796`:

```python
postgres_ready = False
try:
    await init_postgres(settings.database_url)
    postgres_ready = await wait_for_postgres()
    if postgres_ready:
        logger.info("PostgreSQL connected")
    else:
        logger.warning("PostgreSQL did not become ready within 60s")
except Exception:
    logger.warning("PostgreSQL not available, running without database")
```

`watchdog.py:60` calls `init_postgres` too and wants the same two lines.

Reusing the engine already built avoids a second pool. Placing the wait before
`init_booksmart_data` covers both stores, since both point at the same server from the same
`settings.database_url`.

**Tests, red first.** Fake the engine so `connect` raises `CannotConnectNowError` for the first N
calls and then succeeds.

1. `test_wait_for_postgres_retries_while_starting_up`: returns True, and connect was attempted more
   than once.
2. `test_wait_for_postgres_gives_up_at_deadline`: always raises, returns False inside the budget.
3. `test_boot_reports_not_ready_when_server_never_arrives`: `postgres_ready` is False and the
   warning is logged rather than the "connected" line.

**Mutation that proves the guard is load-bearing:** collapse the loop to a single attempt. Test 1
must fail. Without that, test 1 passes against today's code, which is exactly the defect.

**Tradeoff to sanction, because it is a real behaviour change.** Today the app boots immediately and
broken. With this it boots up to 60 s later and working. On a normal `docker compose up` the
healthcheck gate has already run, so the first attempt succeeds and the cost is one round trip. Only
the auto-heal path pays, and there it pays about 24 s, which is the point. If you would rather it
never block, the alternative is to leave `postgres_ready` honest (set it from the round trip) and let
each consumer degrade, but that keeps losing the seed on every recovery.

## Probe hazard found on the way, and it is general

**`docker logs` without `--tail`, and `--tail` with a large N, silently return stale rotated content
on this stack.** Measured on `booksmart-timescaledb-1`:

| `--tail N` | lines returned | newest timestamp |
|---|---|---|
| 10 | 10 | 10:56:58 |
| 100 | 100 | 10:56:58 |
| 400 | 400 | 10:56:58 |
| 800 | 800 | 10:56:58 |
| 1200 | 355 | **00:28:51** |
| 1600 | 755 | **00:28:51** |
| 3000 | 1260 | **00:28:51** |

Past the current file's length it returns the **rotated** file only and drops the newest entirely,
returning fewer lines than asked for while looking complete. Bare `docker logs` behaves like the
large-N case. This cost me a false finding: I briefly recorded that Postgres produced no startup log
at all, which would have been a fabricated anomaly. Use a small `--tail` and widen only if needed.

Same family as the `--since` trap already on record, and worse, because there is no argument on the
command that looks suspicious.

Separate PowerShell trap in the same area: `docker logs ... 2>&1` piped in PowerShell reorders and
truncates, because Postgres writes to stderr and PowerShell wraps native stderr in ErrorRecords.
Redirect at the OS level (`cmd /c "... > file 2>&1"`) and read the file.

## Scope

Not folded into T6, per D220. T6 is "the query ran and the tape was not there"; this is "the query
never ran". The `seed.completed=1` with `replay_rows=0` signature cannot separate them, which D220
already records as the signature being too loose. This diagnosis does not close T6 and does not
touch it.

Downstream: D220 notes this "plausibly feeds T5, T18 and T10's fill-rate problem". For T18
specifically, the connection is now measured rather than plausible, and it is in
`tasks/t18-cob-warmup-measurement-2026-08-13.md`: the 09:10:10Z recovery is the same event whose
17m56s COB warm-up is timed there, so one of D208's unsourced clears is observed end to end.
