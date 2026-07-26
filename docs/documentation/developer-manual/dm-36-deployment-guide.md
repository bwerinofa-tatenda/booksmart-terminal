# Section 36 — Deployment Guide

> **Scope:** Environment topology, Docker Compose service graph, health checks, startup sequence, prod deploy/rollback, and the on-demand staging runbook.

---

## 36.0 Environment Topology

BookSmart runs as three independent Compose stacks. Only **production** runs continuously; staging and dev are brought up on demand.

| | Production | Staging | Dev |
|---|---|---|---|
| Compose project | `booksmart` | `booksmart-staging` | `booksmart-dev` |
| Compose files | `docker-compose.yml` + `.env.prod` | `docker-compose.staging.yml` + `.env.staging` | `docker-compose.dev.yml` |
| `FEED_MODE` | `nats` (live Rithmic) | `synthetic` (default) | _(per dev env)_ |
| Rithmic bridge | Always on | **OFF by default** (Compose profile `live`) | _legacy_ |
| Data dir | `D:/booksmart-data` | `D:/booksmart-data-staging` | _legacy_ |
| Telegram | Production bot + group | **Separate** bot + group | _legacy_ |
| Deploy / rollback | `scripts/deploy.ps1` | On-demand runbook (§36.6) | _untouched_ |
| Status | **THE running stack** | Brought up to validate, then down | Legacy, untouched |

Production and staging share one Rithmic login, so their bridges must never run at the same time (see §36.7).

> **Note — `docker-compose.prod.yml` was deleted.** It was a never-run production *overlay* that pointed at production's own data dir (`D:/booksmart-data/pgdata`) and `.env.prod`. Running it (`-p booksmart-prod -f docker-compose.yml -f docker-compose.prod.yml`) would have started a **second Postgres on the same `pgdata`** and a **second Rithmic bridge on the shared login** — corrupting the database and breaking the live feed. Production is the base `docker-compose.yml` only; there is no overlay.

---

## 36.1 Docker Compose Service Topology

**File:** `docker-compose.yml`

Five services, with the following dependency graph:

```
timescaledb (service_healthy)
    │
    ├──► booksmart (depends_on: timescaledb, nats, rithmic-bridge)
    │
nats (service_healthy)
    │
    ├──► booksmart
    ├──► rithmic-bridge (depends_on: nats)
    │
rithmic-bridge (service_started)
    │
    └──► booksmart

watchdog (depends_on: timescaledb)
```

`booksmart` waits for `timescaledb` to be `service_healthy` (pg_isready passes) and `nats` to be `service_healthy` before starting. `rithmic-bridge` is a `service_started` dependency — the main app does not wait for the bridge to be healthy, only for the container to have started. The bridge's NATS status freshness check handles the case where the bridge is slow to connect to Rithmic.

---

## 36.2 Service Configuration

| Service | Image | Port | Volume |
|---|---|---|---|
| `booksmart` | Custom (Python app) | `8765:8765` *(legacy / unused)* | `D:/booksmart-data:/app/data`, `./skills:/app/skills` |
| `watchdog` | Custom (Python app) | _(none)_ | _(none)_ |
| `nats` | `nats:2-alpine` | `4222:4222`, `8222:8222` | _(none)_ |
| `rithmic-bridge` | Custom (.NET 8 app) | _(none)_ | _(none)_ |
| `timescaledb` | `timescale/timescaledb:latest-pg16` | `5432:5432` | `D:/booksmart-data/pgdata:/var/lib/postgresql/data` |

**The `skills` volume mount** at `./skills:/app/skills` is critical — the AI prompt builder reads skills files at runtime from this path. If the mount is missing, the app falls back to hard-coded default prompts without warning.

**Port 8765** is still mapped on the booksmart service for backwards compatibility but is **not bound** in the default runtime — the Python process does not start `WebSocketServer`. See Section 22 for the legacy WebSocket contract.

---

## 36.3 Health Checks

| Service | Command | Interval | Retries |
|---|---|---|---|
| `nats` | `wget http://localhost:8222/healthz` | 5s | 5 |
| `timescaledb` | `pg_isready -U booksmart` | 5s | 5 |

The NATS health check uses the built-in HTTP monitoring server (exposed on port 8222 with `--http_port 8222`). The TimescaleDB health check uses the standard PostgreSQL readiness probe.

Neither `booksmart` nor `rithmic-bridge` have health checks defined. A future improvement would be to expose a small HTTP `/healthz` endpoint inside `booksmart` (currently no inbound port is in use). Operational health is currently delivered via the Telegram Monitoring thread heartbeat — see Section 32.

---

## 36.4 Startup Sequence

On `docker-compose up`:

1. `timescaledb` starts; health check passes after ~5 seconds.
2. `nats` starts; health check passes after ~3 seconds.
3. `rithmic-bridge` starts; connects to NATS; attempts Rithmic WSS login.
4. `booksmart` starts and walks through the 15-stage initialisation in `main.py` (see Section 1.3): logging, Pydantic configs, Postgres + SQLite, EventBus + shared OrderBook, feed, indicators, options engine, AI providers, Telegram bot (`BookSmartBot.start()` opens a long-poll updater for inbound thread inputs), monitoring service, APScheduler with all cron + date jobs (Section 33), then the asyncio task topology (Section 1.4).
5. `watchdog` starts; polls TimescaleDB for heartbeat metrics and re-broadcasts alerts to the Telegram Monitoring thread on staleness.

---

## 36.5 Prod Deploy and Rollback (`scripts/deploy.ps1`)

Production deploys and rollbacks go through `scripts/deploy.ps1`. The script is rollback-safe: it snapshots the currently-running images **before** building, and it only brings the stack up after a fully successful build.

### Deploy

```powershell
.\scripts\deploy.ps1
```

The deploy flow:

1. Checks that Docker is available.
2. Captures the current git **short SHA**.
3. **Refuses a dirty tracked tree** (uncommitted changes to tracked files) unless `-Force` is passed.
4. **Snapshots each running container's image as `<repo>:rollback`** — this happens *before* the build, so the rollback tags always point at the last known-good running images.
5. Builds the images.
6. Tags the new images `:latest` and `:<shortsha>`.
7. `up -d` to bring the stack up on the new images.
8. Prints the resulting status.

After deploying, **watch the Telegram Monitoring thread** to confirm the heartbeat and that broadcasts resume cleanly.

### Rollback

```powershell
.\scripts\deploy.ps1 -Rollback
```

The rollback flow:

1. Verifies all three `:rollback` tags exist.
2. Retags each `:rollback` image back to `:latest`.
3. `up -d` to bring the stack up on the restored images.

The bad build is **not** discarded — it survives under its `:<shortsha>` tag, so you can inspect or re-promote it later.

### Last stable release

**"Last stable release"** = the `:rollback` tag captured at the start of the **most recent** deploy. Because the rollback tags are taken from the **running** containers *before* any build, and `up` only runs after a **fully successful** build, a failed build **cannot half-deploy** — either the new images build completely and the stack is brought up on them, or the build fails and the running stack is left exactly as it was.

---

## 36.6 Staging Bring-Up Runbook (On-Demand)

Staging runs as the `booksmart-staging` project from `docker-compose.staging.yml` with `.env.staging`. It defaults to **synthetic** feed mode with the Rithmic bridge **off** (behind the `live` Compose profile). Migrations are **not** auto-run — the image ships `alembic/` and `alembic.ini`, so you run them explicitly against a fresh staging DB.

```powershell
# First time only — create the staging data dir
New-Item -ItemType Directory -Force D:\booksmart-data-staging

# Bring up the database first
docker compose -p booksmart-staging -f docker-compose.staging.yml up -d --build timescaledb

# Run migrations against the fresh staging DB (NOT auto-run)
docker compose -p booksmart-staging -f docker-compose.staging.yml run --rm booksmart alembic upgrade head

# Bring up the rest of the (synthetic) stack
docker compose -p booksmart-staging -f docker-compose.staging.yml up -d

# Validate in the STAGING Telegram group
docker compose -p booksmart-staging -f docker-compose.staging.yml logs -f booksmart

# Tear down when done
docker compose -p booksmart-staging -f docker-compose.staging.yml down
```

> **Note:** The SQLite `options.db` auto-initialises at app startup — no separate migration step is needed for it. Only the TimescaleDB schema requires `alembic upgrade head`.

---

## 36.7 Live-Window Procedure

To run staging against the **live** Rithmic feed for a short validation window, the bridge must be switched over from prod to staging. Production and staging share a single Rithmic login.

> **WARNING — Never run both bridges at once.** Production and staging share **one** Rithmic login. Two concurrent bridges fight over the same session and break the live feed. **Stop the prod bridge before starting the staging bridge**, and stop the staging bridge before restarting prod's.

```powershell
# 1. Stop the production bridge
docker compose -p booksmart stop rithmic-bridge

# 2. Temporarily set FEED_MODE=nats in .env.staging
#    (edit .env.staging: FEED_MODE=nats)

# 3. Bring up staging WITH the live bridge profile
docker compose -p booksmart-staging -f docker-compose.staging.yml --profile live up -d

# 4. Validate, then revert:
#    - tear staging down
docker compose -p booksmart-staging -f docker-compose.staging.yml down
#    - set FEED_MODE=synthetic back in .env.staging
#    - restart the production bridge
docker compose -p booksmart start rithmic-bridge
```

---

## 36.8 Why Staging Is On-Demand

Staging is **not** left running. Outside `nats` feed mode, the market-hours broadcast gate is **disabled**:

```python
# main.py
live_market_hours_gate_enabled = settings.feed_mode == FeedMode.NATS
```

When the gate is disabled, `market_data_allowed()` short-circuits to `True`, so a **synthetic** staging stack broadcasts **24/7** regardless of market hours — and every broadcast consumes real **AI provider keys**. Bring staging up only to validate a change, then bring it down.

---

## 36.9 Known Limitations

- **`./skills` is shared across environments.** The `./skills` bind mount comes from the **same working tree** into both prod and staging (`./skills:/app/skills`). Editing a skills file affects **both** environments immediately — there is no per-environment copy.
- **Degraded options pipeline in synthetic staging.** With the bridge off (synthetic mode), staging has no live options feed, so the options pipeline runs **degraded**. This is **expected**, not a bug.

---

## 36.10 Running the Frontend (Optional / Legacy)

BookSmart's default runtime is **Telegram-first** — the React frontend is not started by `docker-compose up` and is not required to operate the system. The `client/` source tree is preserved so the dashboard can be reactivated for development or for users who prefer a screen-based workflow, but you must wire it up manually.

The Python runtime does **not** start `WebSocketServer` by default. To run the frontend against live data you must either:

1. **Run against mocks** (default frontend behaviour). The dashboard's `App.tsx` defaults to `MockDataSource` so you can boot the UI without any backend connectivity at all — useful for component / UX work.
2. **Run against a manually-started WebSocket server**. Modify `main.py` (or use a fork) to instantiate and start `src/booksmart/websocket/server.py` (see Section 22 for the legacy contract), then point the frontend at it.

Frontend dev server commands:

```bash
# Development (with HMR)
cd client
npm run dev   # Starts at http://localhost:5173

# Production build
npm run build   # Outputs to client/dist/
```

Frontend environment variables (`client/.env.local`):

```env
VITE_USE_MOCK=true                  # Default; mock data only
# To use a real backend, set both:
# VITE_USE_MOCK=false
# VITE_WS_URL=ws://localhost:8765
```

See Section 23's banner for details on the data-source flag model.

---

## 36.11 First-Time Setup

```powershell
# 1. Create env files from the template, then edit with real credentials
#    - .env.prod    (production: FEED_MODE=nats, production Telegram bot/group)
#    - .env.staging (staging:    FEED_MODE=synthetic, separate Telegram bot/group)
Copy-Item .env.example .env.prod
Copy-Item .env.example .env.staging

# 2. Create the production data dir (TimescaleDB will not init without it)
New-Item -ItemType Directory -Force D:\booksmart-data

# 3. Deploy production via the deploy script (builds, tags, brings up — see §36.5)
.\scripts\deploy.ps1

# 4. Run database migrations the first time (against the freshly-built image)
docker compose -p booksmart run --rm booksmart alembic upgrade head
```

**Warning:** The `D:/booksmart-data/pgdata` directory is created under `D:/booksmart-data`, which **must exist** before first start or TimescaleDB will fail to initialise its data directory. Create it manually: `New-Item -ItemType Directory -Force D:\booksmart-data`.

For **staging** first-time setup (including its separate data dir and migrations), follow the on-demand runbook in §36.6. For the React frontend, see §36.10.
