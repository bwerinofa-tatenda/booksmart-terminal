# BookSmart

**Market intelligence platform for futures.** It gives any market participant the orderflow and hedging tools that normally take a quant team, an engineering team, and an exchange data budget to build.

Reading a market properly, meaning who is absorbing size, where the icebergs are, and where the market's own hedging demand is building, is not secret knowledge. It is a build. What is scarce is the team that writes that stack, runs it against a live exchange feed, and keeps it alive, which is why it mostly lives inside hedge funds. BookSmart is that build: done once, delivered as a product. It runs the stack continuously across gold and the indices, and it publishes conclusions rather than charts, because the value is in the read and not in the raw data. If you are trading it, the conclusion is an entry. If you are carrying exposure, it is where the market's hedging demand is going to bite.

One boundary, stated up front. What the platform reads is *the market's* hedging pressure: dealer gamma, the call and put walls, zero gamma, open-interest shift. It does not hold your book and it does not size your hedge.

**The model never produces a number.** Every input a model sees is deterministic, computed by the indicator stack, and its only job is to interpret that state in words a human can act on. Above it, a mechanical directive derived by explicit, testable rules is canonical, and a downgrade-only veto pass can override the model's conclusion. People size positions off this output, so being confidently wrong is the failure mode that actually costs money. Most of the engineering here is guardrails and evaluation rather than prompting.

### How it is put together

Symbol-agnostic. Each product's instrument facts, analysis policy, and session delivery live in a **ProductSpec / AnalysisTemplate / SessionProfile** config triad. `BOOKSMART_PROFILE` selects the profile at startup. Startup aborts loudly if it is unset.

**Three products run as three separate processes over one shared spine.** A single TimescaleDB, NATS, and C# Rithmic bridge serve `booksmart` (GC), `booksmart-es`, and `booksmart-nq`, each loading its own profile and its own Telegram bot. GC runs `mode: live` with `emission_decision: enforce`. ES and NQ run `mode: observe` with `emission_decision: shadow`, so they compute and record everything but broadcast nothing. Promoting a product is a profile edit, not a code change.

---

## Table of Contents

1. [What It Does](#what-it-does)
2. [Prerequisites](#prerequisites)
3. [Quick Start](#quick-start)
4. [Configuration](#configuration)
5. [Architecture](#architecture)
6. [Running the System](#running-the-system)
7. [Frontend Dashboard](#frontend-dashboard)
8. [Troubleshooting](#troubleshooting)
9. [Further Reading](#further-reading)

---

## What It Does

- **Orderflow analysis**: Rithmic MBO/MBP feed → absorption & sweep detection, liquidity heatmap with stacking/pulling markers and level clustering, multi-timeframe delta (5m to 8h), large-trade follow-through with meta-order clustering and an HHI concentration read, volume profile, SVI (signed volume imbalance)
- **Iceberg stack**: `src/booksmart/indicators/iceberg/` carries a full detect → estimate → predict chain with its own evaluation pass. It is **in-tree but not wired into `main.py`**, so it does not run in production yet
- **Options analytics**: GEX, gamma walls, zero-gamma level, hedging pressure (live Rithmic via NATS for GC, delayed CBOE index chains for ES/NQ)
- **Unusual Options Activity (UOA)**: volume-spike detection with rolling ADV baseline. Signals carry a severity and a directional bias
- **AI signals**: 6 per-indicator AI specialists fan out → deterministic fusion → a single fused bias brief feeds both the market brief (macro) and a fixed-cadence signal loop (micro) that generates trade entries with bias, confirmation, and invalidation. A downgrade-only signal veto pass runs after it
- **Mechanical directive**: the fused panel is reduced to a bias/conviction directive by explicit, testable rules rather than by the model. The mechanical path is canonical. The LLM ("brain") output stays alongside it as a diff reference, so we can compare the two per cycle
- **Market briefs**: killzone-scheduled while the product is open. Two-pass generation (draft → critique → revise). Fact-anchored daily recap at each session close. Weekly recap on Sundays
- **Telegram delivery**: one supergroup, one bot per product, and a deliberately slim topic map: per-product **Briefs** and **Signals** threads plus a **News** and a **Monitoring** topic shared across all three products
- **React dashboard**: Vite + React SPA under `frontend/`, served by Caddy, talking to each product's own WebSocket server (`/ws/gc`, `/ws/es`, `/ws/nq`)

---

## Prerequisites

- **Python 3.11+**
- **Docker & Docker Compose**: TimescaleDB, NATS, and the C# Rithmic bridge all run as containers
- **Rithmic account** with MBO data access (COMEX / GC)
- **One Telegram bot per product** (`GC_`/`ES_`/`NQ_TELEGRAM_BOT_TOKEN`) and a supergroup with topic threads enabled
- **DeepSeek API key**: the specialist runtime is the sole production bias/signal source. A failed model probe blocks startup. Alibaba and/or OpenRouter keys are strongly recommended for the cross-provider fallback chains, which do real work. A dead primary is survivable only because the fallbacks are funded

---

## Quick Start

```bash
# 1. Clone and set up
git clone <repo-url> booksmart
python -m venv .venv
.venv\Scripts\activate      # Windows
# source .venv/bin/activate # Linux/Mac
pip install -e ".[dev]"

# 2. Configure
cp .env.example .env
# Edit .env — see Configuration section below

# 3. Start infrastructure
docker compose up -d timescaledb nats rithmic-bridge
alembic upgrade head

# 4. Run
python -m booksmart
```

Set `FEED_MODE=synthetic` in `.env` to run without a Rithmic connection (generated data, full pipeline active).

---

## Configuration

Copy `.env.example` to `.env` and fill in your values. Key variables:

```env
# ── Product profile (required) ────────────────────────────────────────────
BOOKSMART_PROFILE=config/profiles/gc.yaml   # REQUIRED — selects the product's
# ProductSpec + AnalysisTemplate + Telegram delivery map + runtime mode. There
# is no implicit-GC boot: startup aborts loudly if this is unset. Ships with
# gc.yaml (parity default), es-draft.yaml, nq-draft.yaml. The GC-flavoured
# values below are the GC default profile's parity settings; another profile
# overrides them.

# ── Data ──────────────────────────────────────────────────────────────────
DATA_ROOT=D:/booksmart-data          # All recordings, logs, and runtime triggers land here
DATABASE_URL=postgresql+asyncpg://booksmart:password@localhost:5432/booksmart

# ── Feed ──────────────────────────────────────────────────────────────────
FEED_MODE=nats                       # synthetic | replay | nats
REPLAY_FILE=                         # Path to .jsonl recording (replay mode only)
REPLAY_SPEED=1.0                     # 0=instant, 1=real-time, 10=10x

# ── NATS (required when FEED_MODE=nats) ───────────────────────────────────
# Python connects to NATS; the C# rithmic-bridge sidecar handles Rithmic WSS/Protobuf
NATS_URL=nats://localhost:4222
NATS_INSTRUMENTS=GCM6:COMEX          # bootstrap fallback; auto-roll overrides at runtime
NATS_STATUS_TIMEOUT=30.0             # Bridge status freshness threshold (seconds)

# ── Rithmic Bridge Sidecar (consumed by the C# rithmic-bridge container) ──
RITHMIC_USER=your_username
RITHMIC_PASSWORD=your_password
RITHMIC_SYSTEM=Rithmic Paper Trading # or "Rithmic 01" for live
RITHMIC_GATEWAY=wss://rituz00100.rithmic.com:443
RITHMIC_INSTRUMENTS=GCM6:COMEX       # bootstrap fallback (same role as NATS_INSTRUMENTS)
RITHMIC_FRONT_MONTH_TRACK=GC:COMEX   # pairs the bridge keeps a persistent need_updates=true subscription for
RITHMIC_CONTRACT_OVERRIDE=           # operator override (e.g. "GCQ6:COMEX"); empty = auto-roll
RITHMIC_ROOT_SYMBOL=GC               # used by env/calendar fallbacks when bridge unavailable

# ── Options ───────────────────────────────────────────────────────────────
# Runtime default: the active product's options arm (valid: rithmic | cboe)
OPTIONS_PROVIDER=rithmic
# Product root passed to the live streaming options subscription (OptionsConfig)
OPTIONS_RITHMIC_UNDERLYING=GC
# Live discovery/filter settings are loaded separately from RithmicOptionsConfig
RITHMIC_OPTIONS_UNDERLYING_CONTRACT=GCM6
RITHMIC_STRIKE_BAND_DOLLARS=200
# Live Rithmic support is currently monthly OG products only
RITHMIC_MAX_DAYS_TO_EXPIRY=45

# ── AI ────────────────────────────────────────────────────────────────────
AI_DEFAULT_PROVIDER=deepseek         # claude | deepseek | grok | gemini | openrouter | alibaba
ANTHROPIC_API_KEY=
DEEPSEEK_API_KEY=                    # Required — sole specialist/micro provider by default
# GROK_API_KEY=
# GEMINI_API_KEY=
# OPENROUTER_API_KEY=
# ALIBABA_API_KEY=                   # Alibaba Cloud Model Studio (Bailian/DashScope), Qwen-direct
# ALIBABA_BASE_URL=https://dashscope-intl.aliyuncs.com/compatible-mode/v1
AI_MACRO_PROVIDER=deepseek
AI_MACRO_MODEL=deepseek-v4-pro
# Veto is PINNED to DeepSeek so a micro-model switch never silently moves the
# veto. Fallback lists accept a `model@provider` suffix to cross providers.
AI_MICRO_PROVIDER=deepseek
AI_MICRO_MODEL=deepseek-v4-pro
AI_VETO_PROVIDER=deepseek
AI_VETO_MODEL=deepseek-v4-pro
AI_BRIEF_PROVIDER=deepseek
AI_BRIEF_MODEL=deepseek-v4-pro

# ── Specialist-fused signal pipeline (always on) ──────────────────────────
# 6 per-indicator AI specialists fan out → deterministic fusion. The fused
# brief is the SOLE production bias source for both the hourly market brief
# (macro) and a fixed-cadence signal loop (micro). There is no legacy/shadow
# fallback loop — a failed specialist-model startup probe is FATAL, so the app
# refuses to start rather than run without a bias source.
AI_SPECIALIST_PROVIDER=deepseek
AI_SPECIALIST_MODEL=deepseek-v4-flash
AI_SIGNAL_INTERVAL_SECONDS=600       # Signal loop cadence, all day while the product is open.
# NOTE this is a SLOT interval, not a timeout. The LLM fallback chain is bounded
# separately; a chain that outruns the slot delays the next one.
AI_SIGNAL_DEDUP_WINDOW_MINUTES=10

# ── Telegram ──────────────────────────────────────────────────────────────
# One bot per product. Compose maps exactly ONE of these into the
# TELEGRAM_BOT_TOKEN each product process actually reads, so a process can only
# ever post as its own bot.
GC_TELEGRAM_BOT_TOKEN=
ES_TELEGRAM_BOT_TOKEN=
NQ_TELEGRAM_BOT_TOKEN=
TELEGRAM_GROUP_ID=                   # Supergroup ID (negative number)
TELEGRAM_DELTA_RETURNS_MODE=both     # both | points | pct

# ⚠ Thread IDs are PROFILE-owned, not env-owned — they live under
# `session_profile.delivery.threads` in config/profiles/*.yaml. Do NOT define
# TELEGRAM_*_THREAD_ID overrides in .env.prod: the delivery map is a WHITELIST,
# so a category the profile omits resolves to None and is suppressed at the send
# choke point. An env var can narrow delivery but can never resurrect a category
# the profile left out, which makes env overrides silently ineffective.

# ── Large Trade Alerts ────────────────────────────────────────────────────
LARGE_TRADE_THRESHOLD_CONTRACTS=20   # Single-trade contract threshold (runtime mutable via Large Trades thread)
LARGE_TRADE_RECENT_ALERT_LIMIT=10    # Recent alerts retained for AI context
LARGE_TRADE_FOLLOWTHROUGH_1M_THRESHOLD=100
LARGE_TRADE_FOLLOWTHROUGH_5M_THRESHOLD=500
LARGE_TRADE_FOLLOWTHROUGH_1M_WINDOW_SECONDS=60
LARGE_TRADE_FOLLOWTHROUGH_5M_WINDOW_SECONDS=300

# ── Trading Sessions ─────────────────────────────────────────────────────
# 4-session model, continuous 24h by UTC clock: SYDNEY 21:00-00:00, ASIA
# 00:00-07:00, LONDON 07:00-13:00, NEW_YORK 13:00-21:00. Used for session-
# scoped delta CVD reset, signal-code labeling (e.g. 090726NY1), and
# historical hi/lo session-group windows — NOT for gating signal generation,
# which runs on a fixed cadence all day whenever the product is open.

# WebSocket / Logging
WS_PORT=8765                         # Per-product WebSocket server; Caddy proxies /ws/{product} here
LOG_LEVEL=INFO
LOG_FORMAT=json                      # json | console

# Runtime manual brief trigger (file-based, one-shot)
MANUAL_BRIEF_TRIGGER_ENABLED=1
MANUAL_BRIEF_TRIGGER_FILE=D:/booksmart-data/runtime_triggers/brief_now.txt
MANUAL_BRIEF_TRIGGER_POLL_SECONDS=2
PRE_KILLZONE_BRIEF_SAFETY_REBUILD_MINUTES=15
```

### Telegram setup

BookSmart uses a single **supergroup with Topics** enabled, shared by all three products. The topic map is deliberately slim: per-product Briefs and Signals, plus one News and one Monitoring topic shared across products:

| Topic | Owner |
|---|---|
| Monitoring (the supergroup's General topic) | shared |
| News | shared, all products |
| GC Briefs / GC Signals | GC bot |
| ES Briefs / ES Signals | ES bot |
| NQ Briefs / NQ Signals | NQ bot |

Get each `message_thread_id` via:

```bash
curl "https://api.telegram.org/bot<TOKEN>/getUpdates"
```

then record it in that product's profile under `session_profile.delivery.threads`, and **not** in `.env`. Make each bot an admin with **Post Messages** permission in the supergroup.

UOA is intentionally **not** routed to Telegram. It reaches the operator through the terminal (live WebSocket plus cold-load hydrate) only. There is no UOA topic, and the send path returns before it builds a payload, with no fallback to General.

The bot is mostly outbound-only, but two topics accept runtime input:

- **Large Trades** - send a positive whole number to update the in-memory large-trade filter
- **Key Levels** - send either:
  - a positive width like `2.5` or `25 ticks` to update key-level clustering bin width
  - `top 7` (or `7 levels`) to set how many key levels are included in key-level snapshots

These inputs update live runtime state only. They do not rewrite `.env`.

### Manual brief trigger (runtime)

#### Market-brief title & fallback (run-book)

* **Title prefixes**
  * Hourly / session-open / manual: `DD/MM/YY: LABEL`, for example `09/07/26: H14` (hour bucket), `09/07/26: H_OPEN` (session-open), `09/07/26: MANUAL` (manual trigger).
  * Daily recap (fact-anchored, generated at session close): `DD/MM/YY: DAILY`.
  * Weekly recap: `WEEKLY BRIEF: DD/MM/YY - DD/MM/YY`.
  * The prefix is prepended directly into the brief body (there is no separate title field).
* **Fallback behaviour**
  * Brief generation uses `AI_BRIEF_PROVIDER` / `AI_BRIEF_MODEL`, independent of macro/micro signal providers.
  * The default brief path is DeepSeek `deepseek-v4-pro`.
  * Briefs use two-pass generation by default: draft → critique → revise for higher-quality output.
  * BookSmart retries the primary brief provider/model, then tries same-provider alternate models and cross-provider fallback.
  * A Telegram alert is posted before a fallback brief, for example: `MARKET BRIEF ALERT ... Primary deepseek (deepseek-v4-pro) unavailable after 3 attempts. Switched to claude (claude-opus-4-6).`
* **Where it appears**: the same prefixed content is:
  * Persisted in PostgreSQL (`market_briefs` table)
  * Broadcast to Telegram ➜ that product's **Briefs** topic (thread id owned by the profile, under `session_profile.delivery.threads.briefs`)
  * Published as `MarketBriefEvent` (WebSocket/front-end later)

---

Use this when you want to force a market brief immediately without waiting for the next scheduled hourly run.

Behavior:

- Trigger is file-based and one-shot.
- Runtime polls for the file every `MANUAL_BRIEF_TRIGGER_POLL_SECONDS` (default `2`).
- When found, BookSmart reads the file text as a reason, generates a brief, persists it, publishes `MarketBriefEvent`, broadcasts to Telegram, and deletes the trigger file.
- Manual briefs are tagged with label `MANUAL`.
- A live-bias catch-up job runs every 5 minutes and regenerates the brief if the product is open with no current specialist bias. Weekly-brief catch-up runs every `PRE_KILLZONE_BRIEF_SAFETY_REBUILD_MINUTES` (default `15`) as a separate safety net (the name comes from the pre-killzone era, and it no longer rebuilds brief jobs).

Default trigger path:

- Host path: `D:/booksmart-data/runtime_triggers/brief_now.txt`
- Container path: `/app/data/runtime_triggers/brief_now.txt`

PowerShell example (host):

```powershell
New-Item -ItemType Directory -Force -Path "D:\booksmart-data\runtime_triggers" | Out-Null
Set-Content -Path "D:\booksmart-data\runtime_triggers\brief_now.txt" -Value "smoke_test $(Get-Date -Format o)" -NoNewline
```

Docker exec example (inside container):

```bash
docker compose exec -T booksmart sh -lc 'mkdir -p /app/data/runtime_triggers && printf "%s" "smoke_test $(date -Iseconds)" > /app/data/runtime_triggers/brief_now.txt'
```

Expected log sequence:

- `Manual brief trigger consumed: file=... reason=...`
- `Specialist bias brief trigger fired: source=manual_file:... label=MANUAL catch_up=False`
- `Market brief sent: source=manual_file:... label=MANUAL id=...`

### Options provider

| Provider | Source | Data | Setup |
|----------|--------|------|-------|
| `rithmic` (default) | CME GC options via `rithmic-bridge` + NATS | Real-time streaming, greeks computed client-side | `FEED_MODE=nats`. Provider selection and live root symbol come from `OptionsConfig` (`OPTIONS_PROVIDER`, `OPTIONS_RITHMIC_UNDERLYING`), while live discovery/filter settings come from `RithmicOptionsConfig` via `RITHMIC_*`. Live symbology is currently filtered to monthly `OG` products |
| `cboe` | CBOE index chains basis-translated to futures points (`_SPX`→ES, `_NDX`→NQ) | Delayed, greeks provided | `CBOE_BASE_URL` (+ optional `CBOE_API_KEY`). Selected automatically for ES/NQ from the product's options arm; an unset base URL boots the feed degraded rather than guessing a host |

The UOA pipeline is **trade-fed** on the live Rithmic/NATS path (block, short-dated OTM, and volume-spike detection). It falls back to **degraded mode** (volume-spike detection only) on snapshot-based feeds. See `docs/uoa-live-limitations.md`.

### Recording

The C# bridge publishes trades/BBO/MBO/MBP to NATS continuously (no time-of-day mode switch). The Python `CaptureRecorder` writes them to PostgreSQL when `RECORDER_ENABLED=true`:

- Trades, BBO, and MBO are always captured when subscribed.
- MBP snapshots are throttled to one per `RECORDER_MBP_SAMPLE_SECONDS` and gated separately by `RECORDER_MBP_ENABLED` (default `false`, and currently unconsumed downstream).

MBO data (individual orders with `exchange_order_id`) enables liquidity stacking/pulling metadata, absorption context, and order-book analytics. MBP is aggregated price levels only.

### Contract auto-roll

The C# bridge opens a persistent **template-113** subscription for each pair
in `RITHMIC_FRONT_MONTH_TRACK` with `need_updates=true`. One example pair is `GC:COMEX` on the default GC profile.
Rithmic then pushes a **template-116** update on every front-month change. The
bridge republishes to `rithmic.front_month.{symbol}.{exchange}` (change-only,
duplicate values are deduped at the bridge).

`ActiveInstrumentProvider` consults sources in this priority order:

1. `RITHMIC_CONTRACT_OVERRIDE`: operator escape hatch, highest priority
2. Cached push from the bridge: freshest production source
3. On-demand pull via `NatsFeed.query_front_month()` (async path only)
4. `NATS_INSTRUMENTS` / `RITHMIC_INSTRUMENTS` env: boot/maintenance fallback
5. The active product's `ContractCalendar` (from its `ProductSpec`, keyed by `RITHMIC_ROOT_SYMBOL`): final fallback for synthetic / replay / no-bridge modes

On every actual roll, `main.py` issues the bridge `roll` command (unsubscribe
old + subscribe new) and resets the label-keyed indicators (`LiquidityHeatmap`,
`LiquidityMarker`, `DeltaTracker`) so the new contract starts with a clean
buffer. Per-instrument-keyed indicators (SVI, absorption, programs) get a
fresh state slot on first event for the new symbol.

---

## Architecture

### Shared spine, three product processes

One bridge, one NATS, one database. Three independent Python processes each load a
profile and own their product end to end:

```
                   ┌─ booksmart      (GC)  profile: gc.yaml       live / enforce
timescaledb ───────┼─ booksmart-es   (ES)  profile: es-draft.yaml observe / shadow
nats ──────────────┼─ booksmart-nq   (NQ)  profile: nq-draft.yaml observe / shadow
rithmic-bridge ────┘
                     watchdog  (python -m booksmart.monitoring) — posts to Monitoring
```

The processes do not talk to each other. They coordinate only through the shared
database, and where two could act on the same row they arbitrate by insert-wins
(`ON CONFLICT DO NOTHING`, then `rowcount == 1` decides who broadcasts).

Instrument keys are stored **exchange-qualified** (`GCQ6:COMEX`, `ESU6:CME`), so
product scoping is always a root PREFIX match, never equality on the stored value.

```
C# rithmic-bridge (Docker) ──── Rithmic WSS/Protobuf ──── CME / COMEX
        │
        │  MessagePack over NATS
        ▼
   nats:4222 (Docker)
        │
        ├─ rithmic.trade.GCM6.COMEX ──→ NatsFeed ──→ TradeHandler ──→ DeltaTracker / SVI / LargeTradeTracker (+ MetaOrderClusterer) / VolumeProfile
        ├─ rithmic.bbo.GCM6.COMEX   ──→ NatsFeed ──→ OrderBook    ──→ AbsorptionDetector (+ sweeps) / LiquidityHeatmap
        ├─ rithmic.mbo.GCM6.COMEX   ──→ NatsFeed ──→ MBOHandler   ──→ LiquidityMarker
        └─ rithmic.mbp.GCM6.COMEX   ──→ NatsFeed ──→ OrderBook    ──→ Aggregated depth snapshots

Options Feed (Rithmic via NATS, or CBOE) ─→ OptionsEngine ──→ GEX / Walls / HedgingPressure
                                           └─→ NatsOptionsFeed (trade callback) ──→ UOADetector ──→ UOASignalProvider

News / Calendar ───────────────→ EconomicCalendar (Forex Factory XML + news feeds)

All indicators ────────────────→ EventBus ──→ ContextEngine ──→ AIOrchestrator
                                           │    6 per-indicator specialists (deepseek-v4-flash +
                                           │    cross-provider fallbacks) → deterministic fusion →
                                           │    mechanical directive (canonical) with the LLM brain
                                           │    kept alongside as a diff reference → sole macro+micro
                                           │    bias source; killzone-scheduled briefs (two-pass:
                                           │    draft → critique → revise) + downgrade-only veto
                                           │
                                           ├─→ BookSmartBot — this product's bot only
                                           |     |- Briefs   (per product)
                                           |     |- Signals  (per product; suppressed in observe mode)
                                           |     |- News     (shared across products)
                                           |     \- Monitoring (shared, General topic)
                                           |
                                           +--> WebSocketServer :8765 ──→ Caddy ──→ React SPA
                                                 (/ws/gc, /ws/es, /ws/nq — one per product)
```

**UOA note:** The live path is trade-fed. `NatsOptionsFeed` calls `UOADetector.process_trade` on each option trade, emitting `BLOCK_TRADE` (premium-only), `SHORT_DATED_OTM`, and `VOLUME_SPIKE` (summed execution premium vs daily-ADV multiples). The `UOASnapshotAdapter` degraded path (`VOLUME_SPIKE` only) is retained for snapshot-only feeds but is no longer wired in `main.py`. See `docs/uoa-live-limitations.md`.

**Frontend/WebSocket note:** each product process starts its own `WebSocketServer` on `:8765` inside its container. Caddy routes `/ws/gc`, `/ws/es`, `/ws/nq` to the matching container. The server persists its replay rings to `$DATA_ROOT` and re-seeds them at boot, so a client that connects after a restart receives the last session's frames. Those arrive stamped `restored_from`, and the terminal shows a **NOT LIVE** badge that names each stored feed and its data age.

---

## Running the System

### Development

```bash
docker compose up -d timescaledb nats rithmic-bridge
python -m booksmart
```

### Production (Docker)

The full stack is the base compose **plus** the Caddy overlay, run against `.env.prod`
under an explicit project name:

```bash
CADDY_DOMAIN=localhost docker compose --env-file .env.prod \
  -f docker-compose.yml -f deploy/docker-compose.caddy.yml \
  -p booksmart up -d --build

docker compose -p booksmart logs -f booksmart
```

Two things that bite in practice:

- **Build services sequentially, not all at once.** A parallel build of all four Python
  images is enough memory pressure to wedge the Docker engine on a 16 GB host.
  Recovery is `wsl --shutdown` (containers resume on restart), after which Caddy's
  host port-proxy is stale and needs `docker restart booksmart-caddy-1`.
- **Verify by inspecting the running containers, not the exit code.** Piping the
  compose output through `tail`/`head` returns *that* command's status, so a failed
  build can still look like success.

**Security:** a base-only `docker compose up -d` is for a **trusted/local host only**. It publishes NATS (4222/8222, no auth) and Postgres (5432, default password) to the host. A public/internet-facing deploy MUST add the Caddy overlay (`-f docker-compose.yml -f deploy/docker-compose.caddy.yml`, which clears those host ports so Caddy is the only exposed service) **and** a cloud firewall (Docker's DNAT bypasses host `ufw`). Never expose the base compose's NATS/Postgres ports publicly. For deployment hardening see `deploy/HARDENING.md`, and for the frontend edge use `scripts/deploy.ps1` (Frontend section below).

### First-run checklist

1. `docker compose ps`: confirm TimescaleDB, NATS, and rithmic-bridge are healthy/running
2. `alembic upgrade head`: run migrations
3. Set `FEED_MODE=synthetic` first to verify the full pipeline without Rithmic
4. `python -m booksmart`: watch startup logs for provider/auth warnings
5. Switch to `FEED_MODE=nats` and start the full stack once Rithmic credentials are confirmed

### Tests

```bash
PYTHONPATH=src python -m pytest
```

`PYTHONPATH=src` is **required**. A bare `pytest` resolves `booksmart` through the
editable install, which may point at a different checkout. The tests then pass or
fail against code you are not editing.

The suite is not green on `main`, and is not expected to be: there is known drift
between `src/` and `tests/`. Judge a change by *diffing* the failure set against a
clean checkout, not by expecting zero failures.

### Secrets

`.env.prod` and `.env.staging` hold live broker credentials, database passwords, and
Telegram bot tokens. **Do not open or copy them.** Not with an editor, not to a
scratchpad, not to a `.bak`. To inspect, print variable NAMES only:

```bash
grep -n "PATTERN" .env.prod | sed 's/=.*/=<redacted>/'
```

To change one value, do a targeted in-place `sed -i` on that single key without
echoing the file. Container environments are readable the same way, via
`docker inspect` piped through the same redaction.

---

## Frontend Dashboard

The terminal frontend is a Vite + React SPA under `frontend/`.

```bash
cd frontend
npm install
npm run dev                     # Vite dev server (connects to the live WebSocket)
VITE_USE_MOCK=true npm run dev  # offline mock mode (no running backend needed)
```

The app connects to one WebSocket endpoint per product: `/ws/gc`, `/ws/es`, `/ws/nq`. The product switcher in the top bar changes which one. User settings (theme, density, overlay toggles) persist server-side under the `ui.v1` settings key.

```bash
cd frontend
npx vitest run     # tests, one pass
npm run typecheck  # tsc -b --noEmit
```

Both commands are written that way for a reason. `npm test` is bare `vitest`,
which is watch mode and never exits. And `npx tsc --noEmit` checks **zero
files** here: `tsconfig.json` is solution-style, with `"files": []` and project
references, and plain `tsc` does not follow references. Measured with
`--listFiles` on 2026-08-21: 0 files for `npx tsc --noEmit`, 0 for the same
command with `-p tsconfig.json`, 1,225 for `tsc -b`. So a typecheck run the
first way passes on a tree that does not compile.

**Production:** run `scripts/deploy.ps1`. It builds the SPA and restarts Caddy, which serves the built `frontend/dist` and reverse-proxies each `/ws/{product}` to the matching container.

`SIGNAL_CREATED` / `SIGNAL_UPDATED` payloads may send `entry_price` and `stop_loss` as `null` until a level is known.

**Sections:** Chart | Flow | Orderflow | Structure | Options | Intel

---

## Troubleshooting

**No Rithmic account yet.** Set `FEED_MODE=synthetic`. All indicators, AI, and Telegram work identically on generated data.

**Bridge not connecting.** Check `docker compose logs rithmic-bridge`. Look for `FATAL` (bad credentials) vs `RECONNECTING` (transient, auto-recovers with exponential backoff). Verify `RITHMIC_USER`, `RITHMIC_PASSWORD`, `RITHMIC_SYSTEM`, and `RITHMIC_GATEWAY` in `.env`.

**Bridge connected but no data in Python.** Confirm NATS is healthy (`docker compose ps nats`) and `NATS_URL` matches. Check `bridge.connected` and `bridge.heartbeat_rtt_ms` in monitoring logs.

**Options feed disabled at startup.** Look for `Options feed startup failed for provider=` in logs. On `rithmic` the usual cause is NATS being unreachable; on `cboe` it is an unset `CBOE_BASE_URL` or an options arm that is not a `CboeIndexOptionsSpec`. Either way the app continues in degraded mode without options.

**Options status says no instruments discovered, or weekly contracts are missing.** The live parser currently supports monthly `OG` GC option symbols only. Weekly product codes are intentionally filtered until weekly symbology is standardized across live feed and UOA/ADV paths.

**`queue_overflow_drops` increasing.** The app falls behind real-time intake. BookSmart now preserves the freshest data when it evicts older queued events and snapshots, and it logs the drop count. Treat repeated growth as a throughput warning.

**No AI signals.** In order: is the product in `observe` mode (then emission is shadowed by design)? Then check logs for `No AI providers registered` or a fatal specialist startup-probe error (`DEEPSEEK_API_KEY` must be valid, because the specialist runtime is the sole bias source and a failed probe blocks startup). Signals run on a fixed loop (`AI_SIGNAL_INTERVAL_SECONDS`) all day whenever the product is open. There is no time-of-day gate.

**Signals thin out without errors.** Check provider funding before code. The chain falls back across providers, and a dead primary is invisible in the logs as long as a fallback answers. Probe from inside the container using the app's own environment, and print the HTTP status only. Never echo the key.

**Telegram silent.** First check the product's `mode`. ES and NQ run `observe`, where signal delivery is suppressed by design and silence is correct. Otherwise confirm the product's own `*_TELEGRAM_BOT_TOKEN` is valid, that bot is an admin in the supergroup, and `TELEGRAM_GROUP_ID` is the correct negative ID.

**A category never appears in Telegram.** Check the profile's `delivery.threads` map before checking env. The map is a whitelist: a category it omits resolves to `None` and is dropped at the send choke point, and no environment variable can add it back.

**Terminal shows NOT LIVE.** The WebSocket server re-seeded its replay rings from disk and no live frame has replaced them yet. The badge names each stored feed and the age of its data. It clears per feed as live frames arrive. A feed that never clears has no publisher, which is a backend bug, not a display one.

**A product's data looks like another product's.** Instrument keys are exchange-qualified (`GCQ6:COMEX`), so any scoping done with equality on a bare root, or with no scoping at all, silently blends products. Scope by root prefix.


---

## Further Reading

- `docs/work-inventory.md`: the single source of truth for planned work, plus a decision log recording why each judgement call was made and whether it is reversible
- `docs/uoa-live-limitations.md`: UOA degraded mode explained
- `docs/archive/IMPLEMENTATION_PLAN.md`: architecture and design decisions
- `deploy/HARDENING.md`: what the Caddy overlay closes, and what it does not
- `config/profiles/`: the per-product triad, and the authority on modes, delivery, and calibrated thresholds
- `.env.example`: fully annotated environment template (names and shapes, never real values)
- `services/rithmic-bridge/`: C# sidecar source (handles all Rithmic WSS/Protobuf)
- `scripts/`: session replay, threshold analysis, regime calibration
- `scripts/analyze_complexity.py` · `scripts/report_dark_branches.py`: a test-maintenance pair that ranks
  functions by own cyclomatic complexity, then lists the decision arms no test has ever taken. Read-only,
  and both work while the suite is red. See `docs/work-inventory.md` Phase 9 bucket D.

---

## License

Private. Not for redistribution.
