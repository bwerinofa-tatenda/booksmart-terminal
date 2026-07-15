# BookSmart

Trading intelligence platform for futures: real-time orderflow analysis, options analytics, and AI-generated signals delivered to Telegram. Symbol-agnostic — each product's instrument facts, analysis policy, and session delivery live in a **ProductSpec / AnalysisTemplate / SessionProfile** config triad. The repo ships a calibrated **GC** (COMEX gold) parity profile plus draft **ES** and **NQ** profiles; the profile is selected at startup by `BOOKSMART_PROFILE`.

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

- **Orderflow analysis** — Rithmic MBO/MBP feed → absorption & sweep detection, hybrid buy/sell program detection (threshold + BOCPD), multi-timeframe delta (5m–8h), liquidity heatmap, large-trade follow-through, volume profile, SVI (flow toxicity)
- **Options analytics** — GEX, gamma walls, zero-gamma level, hedging pressure (live Rithmic via NATS or delayed OIC/iVolatility fallback)
- **Unusual Options Activity (UOA)** — volume-spike detection with rolling ADV baseline; signals rated by severity and directional bias
- **AI signals** — 8 per-indicator AI specialists fan out → deterministic fusion → a single fused bias brief feeds both the hourly market brief (macro) and a fixed 10-minute signal loop (micro) that generates trade entries with bias, confirmation, and invalidation; includes a downgrade-only signal veto pass
- **Market briefs** — hourly while GC is open, plus a DST/STD session-open brief; two-pass generation (draft → critique → revise); fact-anchored daily recap at each session close; weekly recap on Sundays
- **Telegram delivery** — Telegram-first supergroup routing across dedicated topics for Signals, Buy/Sell Programs, Liquidity, SVI, Delta, Stacking/Pulling, Hedging, Large Trades, Absorption, UOA, Market Briefs, News, and Monitoring
- **React dashboard** — frontend and WebSocket code remain in the repo, but the default `python -m booksmart` runtime no longer starts the WebSocket server

---

## Prerequisites

- **Python 3.11+**
- **Docker & Docker Compose** — TimescaleDB, NATS, and the C# Rithmic bridge all run as containers
- **Rithmic account** with MBO data access (COMEX / GC)
- **Telegram bot token** and a supergroup with topic threads enabled
- **DeepSeek API key** — the specialist runtime is the sole production bias/signal source; a failed model probe blocks startup. Alibaba and/or OpenRouter keys are recommended for the cross-provider fallback chains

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
# Runtime default: rithmic (valid options: rithmic | oic)
OPTIONS_PROVIDER=rithmic
# Product root passed to the live streaming options subscription (OptionsConfig)
OPTIONS_RITHMIC_UNDERLYING=GC
# Live discovery/filter settings are loaded separately from RithmicOptionsConfig
RITHMIC_OPTIONS_UNDERLYING_CONTRACT=GCM6
RITHMIC_STRIKE_BAND_DOLLARS=200
# Live Rithmic support is currently monthly OG products only
RITHMIC_MAX_DAYS_TO_EXPIRY=45
OIC_EMAIL=
OIC_PASSWORD=
OIC_USER_ID=OIC_test
# Static token; leave blank to auto-login
OIC_BEARER_TOKEN=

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
# 8 per-indicator AI specialists fan out → deterministic fusion. The fused
# brief is the SOLE production bias source for both the hourly market brief
# (macro) and a fixed-cadence signal loop (micro). There is no legacy/shadow
# fallback loop — a failed specialist-model startup probe is FATAL, so the app
# refuses to start rather than run without a bias source.
AI_SPECIALIST_PROVIDER=deepseek
AI_SPECIALIST_MODEL=deepseek-v4-flash
AI_SIGNAL_INTERVAL_SECONDS=600       # Signal loop cadence (default 10min, all day while GC is open)
AI_SIGNAL_DEDUP_WINDOW_MINUTES=10

# ── Telegram ──────────────────────────────────────────────────────────────
TELEGRAM_BOT_TOKEN=
TELEGRAM_GROUP_ID=-1003872663727    # Supergroup ID (negative number)
TELEGRAM_SIGNALS_THREAD_ID=4         # Signals + signal updates
TELEGRAM_LIQUIDITY_THREAD_ID=1037    # Liquidity snapshots
TELEGRAM_KEY_LEVELS_THREAD_ID=2350   # Key-level controls
TELEGRAM_SVI_THREAD_ID=1035          # SVI snapshots + alerts
TELEGRAM_BUYSELL_THREAD_ID=1033      # Buy/Sell programs
TELEGRAM_DELTA_THREAD_ID=1041        # Delta snapshots
TELEGRAM_DELTA_RETURNS_MODE=both     # both | points | pct
TELEGRAM_LIQUIDITY_MARKER_THREAD_ID=11249  # Liquidity marker (alias: TELEGRAM_STACKPULL_THREAD_ID)
TELEGRAM_HEDGING_THREAD_ID=1046      # Hedging pressure
TELEGRAM_LARGE_TRADES_THREAD_ID=1039 # Large trades
TELEGRAM_ABSORPTION_THREAD_ID=1050   # Absorption
TELEGRAM_MONITORING_THREAD_ID=1      # Monitoring
TELEGRAM_UOA_THREAD_ID=2             # UOA
TELEGRAM_BRIEFS_THREAD_ID=3          # Market briefs
TELEGRAM_NEWS_THREAD_ID=2353         # Breaking news + weekly macro releases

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
# which runs on a fixed cadence all day whenever GC is open.

# WebSocket / Logging
WS_PORT=8765                         # Preserved frontend/WebSocket config; not started by default runtime
LOG_LEVEL=INFO
LOG_FORMAT=json                      # json | console

# Runtime manual brief trigger (file-based, one-shot)
MANUAL_BRIEF_TRIGGER_ENABLED=1
MANUAL_BRIEF_TRIGGER_FILE=D:/booksmart-data/runtime_triggers/brief_now.txt
MANUAL_BRIEF_TRIGGER_POLL_SECONDS=2
PRE_KILLZONE_BRIEF_SAFETY_REBUILD_MINUTES=15
```

### Telegram setup

BookSmart uses a single **supergroup with Topics** enabled. Create topics for Signals, Liquidity Snapshots, SVI, Buy/Sell Programs, Delta Snapshots, Stacking/Pulling, Hedging Pressure, Large Trades, Absorption, UOA, Market Briefs, News, and Monitoring. Get each `message_thread_id` via:

```bash
curl "https://api.telegram.org/bot<TOKEN>/getUpdates"
```

Make the bot an admin with **Post Messages** permission.

The bot is mostly outbound-only, but two topics accept runtime input:

- **Large Trades** - send a positive whole number to update the in-memory large-trade filter
- **Key Levels** - send either:
  - a positive width like `2.5` or `25 ticks` to update key-level clustering bin width
  - `top 7` (or `7 levels`) to set how many key levels are included in key-level snapshots

These inputs update live runtime state only; they do not rewrite `.env`.

### Manual brief trigger (runtime)

#### Market-brief title & fallback (run-book)

* **Title prefixes**
  * Hourly / session-open / manual: `DD/MM/YY: LABEL` – e.g. `09/07/26: H14` (hour bucket), `09/07/26: H_OPEN` (session-open), `09/07/26: MANUAL` (manual trigger).
  * Daily recap (fact-anchored, generated at session close): `DD/MM/YY: DAILY`.
  * Weekly recap: `WEEKLY BRIEF: DD/MM/YY - DD/MM/YY`.
  * The prefix is prepended directly into the brief body (there is no separate title field).
* **Fallback behaviour**
  * Brief generation uses `AI_BRIEF_PROVIDER` / `AI_BRIEF_MODEL`, independent of macro/micro signal providers.
  * The default brief path is DeepSeek `deepseek-v4-pro`.
  * Briefs use two-pass generation by default: draft → critique → revise for higher-quality output.
  * BookSmart retries the primary brief provider/model, then tries same-provider alternate models and cross-provider fallback.
  * A Telegram alert is posted before a fallback brief, for example: `MARKET BRIEF ALERT ... Primary deepseek (deepseek-v4-pro) unavailable after 3 attempts. Switched to claude (claude-opus-4-6).`
* **Where it appears** – the same prefixed content is:
  * Persisted in PostgreSQL (`market_briefs` table)
  * Broadcast to Telegram ➜ **Market Briefs** topic (thread id configured via `TELEGRAM_BRIEFS_THREAD_ID`)
  * Published as `MarketBriefEvent` (WebSocket/front-end later)

---

Use this when you want to force a market brief immediately without waiting for the next scheduled hourly run.

Behavior:

- Trigger is file-based and one-shot.
- Runtime polls for the file every `MANUAL_BRIEF_TRIGGER_POLL_SECONDS` (default `2`).
- When found, BookSmart reads the file text as a reason, generates a brief, persists it, publishes `MarketBriefEvent`, broadcasts to Telegram, and deletes the trigger file.
- Manual briefs are tagged with label `MANUAL`.
- A live-bias catch-up job runs every 5 minutes and regenerates the hourly brief if GC is open with no current specialist bias. Weekly-brief catch-up runs every `PRE_KILLZONE_BRIEF_SAFETY_REBUILD_MINUTES` (default `15`) as a separate safety net (name kept from the pre-killzone era; it no longer rebuilds brief jobs).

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
| `rithmic` (default) | CME GC options via `rithmic-bridge` + NATS | Real-time streaming, greeks computed client-side | `FEED_MODE=nats`; provider selection + live root symbol come from `OptionsConfig` (`OPTIONS_PROVIDER`, `OPTIONS_RITHMIC_UNDERLYING`), while live discovery/filter settings come from `RithmicOptionsConfig` via `RITHMIC_*`; live symbology currently filtered to monthly `OG` products |
| `oic` | iVolatility / OIC (GLD proxy) | Delayed, greeks provided | `OIC_EMAIL` + `OIC_PASSWORD` or `OIC_BEARER_TOKEN` |

The UOA pipeline is **trade-fed** on the live Rithmic/NATS path (block, short-dated OTM, and volume-spike detection). It falls back to **degraded mode** (volume-spike detection only) on snapshot-based feeds. See `docs/uoa-live-limitations.md`.

### Recording

The C# bridge publishes trades/BBO/MBO/MBP to NATS continuously (no time-of-day mode switch). The Python `CaptureRecorder` writes them to PostgreSQL when `RECORDER_ENABLED=true`:

- Trades, BBO, and MBO are always captured when subscribed.
- MBP snapshots are throttled to one per `RECORDER_MBP_SAMPLE_SECONDS` and gated separately by `RECORDER_MBP_ENABLED` (default `false` — currently unconsumed downstream).

MBO data (individual orders with `exchange_order_id`) enables liquidity stacking/pulling metadata, absorption context, and order-book analytics. MBP is aggregated price levels only.

### Contract auto-roll

The C# bridge opens a persistent **template-113** subscription for each pair
in `RITHMIC_FRONT_MONTH_TRACK` (e.g. `GC:COMEX` on the default GC profile) with `need_updates=true`,
so Rithmic pushes a **template-116** update on every front-month change. The
bridge republishes to `rithmic.front_month.{symbol}.{exchange}` (change-only;
duplicate values are deduped at the bridge).

`ActiveInstrumentProvider` consults sources in this priority order:

1. `RITHMIC_CONTRACT_OVERRIDE` — operator escape hatch, highest priority
2. Cached push from the bridge — freshest production source
3. On-demand pull via `NatsFeed.query_front_month()` (async path only)
4. `NATS_INSTRUMENTS` / `RITHMIC_INSTRUMENTS` env — boot/maintenance fallback
5. The active product's `ContractCalendar` (from its `ProductSpec`, keyed by `RITHMIC_ROOT_SYMBOL`) — final fallback for synthetic / replay / no-bridge modes

On every actual roll, `main.py` issues the bridge `roll` command (unsubscribe
old + subscribe new) and resets the label-keyed indicators (`LiquidityHeatmap`,
`LiquidityMarker`, `DeltaTracker`) so the new contract starts with a clean
buffer. Per-instrument-keyed indicators (SVI, absorption, programs) get a
fresh state slot on first event for the new symbol.

---

## Architecture

```
C# rithmic-bridge (Docker) ──── Rithmic WSS/Protobuf ──── CME / COMEX
        │
        │  MessagePack over NATS
        ▼
   nats:4222 (Docker)
        │
        ├─ rithmic.trade.GCM6.COMEX ──→ NatsFeed ──→ TradeHandler ──→ BuySellProgram / DeltaTracker / SVI / LargeTrades / VolumeProfile
        ├─ rithmic.bbo.GCM6.COMEX   ──→ NatsFeed ──→ OrderBook    ──→ AbsorptionDetector (+ sweeps) / LiquidityHeatmap
        ├─ rithmic.mbo.GCM6.COMEX   ──→ NatsFeed ──→ MBOHandler   ──→ LiquidityMarker
        └─ rithmic.mbp.GCM6.COMEX   ──→ NatsFeed ──→ OrderBook    ──→ Aggregated depth snapshots

Options Feed (Rithmic via NATS or OIC) ──→ OptionsEngine ──→ GEX / Walls / HedgingPressure
                                           └─→ NatsOptionsFeed (trade callback) ──→ UOADetector ──→ UOASignalProvider

News / Calendar ───────────────→ EconomicCalendar (Forex Factory XML + news feeds)

All indicators ────────────────→ EventBus ──→ ContextEngine ──→ AIOrchestrator
                                           │    8 per-indicator specialists (deepseek-v4-flash +
                                           │    fallbacks) → deterministic fusion → sole macro+micro
                                           │    bias source; hourly + session-open briefs (two-pass:
                                           │    draft → critique → revise) + downgrade-only signal veto;
                                           │    fixed 10-min signal loop, gated only on GC market hours
                                           │
                                           ├─→ BookSmartBot (Telegram-first)
                                           |     |- Thread 4: Signals + signal updates
                                           |     |- Thread 1033: Buy/Sell Programs
                                           |     |- Thread 1037: Liquidity Snapshots
                                           |     |- Thread 1035: SVI snapshots + alerts
                                           |     |- Thread 1041: Delta Snapshots
                                           |     |- Thread 11249: Stacking / Pulling
                                           |     |- Thread 1046: Hedging Pressure
                                           |     |- Thread 1039: Large Trades
                                           |     |- Thread 1050: Absorption
                                           |     |- Thread 2: UOA alerts
                                           |     |- Thread 3: Market Briefs
                                           |     |- Thread 2353: News + weekly macro releases
                                           |     \- Thread 1: Monitoring
                                           |
                                           +--> React/WebSocket code preserved in repo
                                                 (not started by the default main runtime)

**UOA note:** The live path is trade-fed — `NatsOptionsFeed` calls `UOADetector.process_trade` on each option trade, emitting `BLOCK_TRADE` (premium-only), `SHORT_DATED_OTM`, and `VOLUME_SPIKE` (summed execution premium vs daily-ADV multiples). The `UOASnapshotAdapter` degraded path (`VOLUME_SPIKE` only) is retained for snapshot-only feeds but is no longer wired in `main.py`. See `docs/uoa-live-limitations.md`.

**Frontend/WebSocket note:** The preserved frontend/WebSocket layer still models `OPTIONS_STATUS` as `{eventType, connected, message}`, but `python -m booksmart` no longer starts that server by default.

---

## Running the System

### Development

```bash
docker compose up -d timescaledb nats rithmic-bridge
python -m booksmart
```

### Production (Docker)

```bash
docker compose up -d
docker compose logs -f booksmart
docker compose down
```

**Security:** the base-only invocation above is for a **trusted/local host only** — it publishes NATS (4222/8222, no auth) and Postgres (5432, default password) to the host. A public/internet-facing deploy MUST add the Caddy overlay (`-f docker-compose.yml -f deploy/docker-compose.caddy.yml`, which clears those host ports so Caddy is the only exposed service) **and** a cloud firewall (Docker's DNAT bypasses host `ufw`). Never expose the base compose's NATS/Postgres ports publicly. See `deploy/HARDENING.md`; for the frontend edge use `scripts/deploy.ps1` (Frontend section below).

### First-run checklist

1. `docker compose ps` — confirm TimescaleDB, NATS, and rithmic-bridge are healthy/running
2. `alembic upgrade head` — run migrations
3. Set `FEED_MODE=synthetic` first to verify the full pipeline without Rithmic
4. `python -m booksmart` — watch startup logs for provider/auth warnings
5. Switch to `FEED_MODE=nats` and start the full stack once Rithmic credentials are confirmed

---

## Frontend Dashboard

The terminal frontend is a Vite + React SPA under `frontend/`.

```bash
cd frontend
npm install
npm run dev                     # Vite dev server (connects to the live WebSocket)
VITE_USE_MOCK=true npm run dev  # offline mock mode (no running backend needed)
```

The app connects to the WebSocket endpoint at `/ws/gc`. User settings (theme, density, overlay toggles) persist server-side under the `ui.v1` settings key.

**Production:** run `scripts/deploy.ps1` — it builds the SPA and restarts Caddy, which serves the built `frontend/dist` and reverse-proxies `/ws/gc` to the backend.

`SIGNAL_CREATED` / `SIGNAL_UPDATED` payloads may send `entry_price` and `stop_loss` as `null` until a level is known.

**Sections:** Chart | Flow | Orderflow | Structure | Options | Intel

---

## Troubleshooting

**No Rithmic account yet** — set `FEED_MODE=synthetic`. All indicators, AI, and Telegram work identically on generated data.

**Bridge not connecting** — check `docker compose logs rithmic-bridge`. Look for `FATAL` (bad credentials) vs `RECONNECTING` (transient, auto-recovers with exponential backoff). Verify `RITHMIC_USER`, `RITHMIC_PASSWORD`, `RITHMIC_SYSTEM`, and `RITHMIC_GATEWAY` in `.env`.

**Bridge connected but no data in Python** — confirm NATS is healthy (`docker compose ps nats`) and `NATS_URL` matches. Check `bridge.connected` and `bridge.heartbeat_rtt_ms` in monitoring logs.

**Options feed disabled at startup** — look for `Options auth misconfigured` in logs. Set `OIC_BEARER_TOKEN` or both `OIC_EMAIL` and `OIC_PASSWORD`.

**Options status says no instruments discovered / weekly contracts missing** — the live parser currently supports monthly `OG` GC option symbols only. Weekly product codes are intentionally filtered until weekly symbology is standardized across live feed and UOA/ADV paths.

**`queue_overflow_drops` increasing** — the app is falling behind real-time intake. BookSmart now preserves the freshest data by evicting older queued events/snapshots and logs the drop count; treat repeated growth as a throughput warning.

**No AI signals** — check logs for `No AI providers registered`, or a fatal specialist startup-probe error (`DEEPSEEK_API_KEY` must be valid — the specialist runtime is the sole bias source and a failed probe blocks startup). Signals run on a fixed loop (`AI_SIGNAL_INTERVAL_SECONDS`, default 10min) all day whenever GC is open — there is no time-of-day gate.

**Telegram silent** — confirm `TELEGRAM_BOT_TOKEN` is valid, the bot is an admin in the supergroup, and `TELEGRAM_GROUP_ID` is the correct negative ID.


---

## Further Reading

- `docs/uoa-live-limitations.md` — UOA degraded mode explained
- `docs/IMPLEMENTATION_PLAN.md` — architecture and design decisions
- `.env.example` — fully annotated environment template
- `services/rithmic-bridge/` — C# sidecar source (handles all Rithmic WSS/Protobuf)
- `scripts/` — session replay, threshold analysis

---

## License

Private — Not for redistribution.
