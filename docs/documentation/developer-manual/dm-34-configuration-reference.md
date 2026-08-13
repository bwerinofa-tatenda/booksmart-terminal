# Section 34 — Configuration Reference

> **Scope:** Every environment variable consumed by the Python runtime or the C# rithmic-bridge sidecar, the Pydantic `BaseSettings` classes that load them, alias chains, and the `data_root` convention.

The canonical example file is `.env.example` at the repository root. Always check it for the most recent set of variables before consulting this section.

---

## 34.1 Configuration Classes

**File:** `src/booksmart/config.py`

All configuration uses Pydantic `BaseSettings`. Each class has an `env_prefix` (some shared keys also have `AliasChoices`):

| Class | `env_prefix` | Purpose |
|---|---|---|
| `Settings` | _(none)_ | Root: feed mode, logging, data root, DB URL, replay options |
| `OptionsConfig` | `OPTIONS_` | Options provider selection, analytics label, polling cadence, spot-staleness window |
| `AIConfig` | `AI_` | Provider API keys, default + macro/micro provider/model selection |
| `TelegramConfig` | `TELEGRAM_` | Bot token, group/thread IDs, runtime-mutable input defaults |
| `NatsFeedConfig` | `NATS_` | NATS URL, instruments, status/warmup timing |
| `RithmicOptionsConfig` | `RITHMIC_` | Live discovery/filter settings for the streaming options feed |

The C# bridge consumes `RITHMIC_*` and `NATS_*` directly via `RithmicConfig.FromEnvironment()` (see Section 4) — those variables are **not** loaded into a Python class.

---

## 34.2 Root `Settings` Variables

```env
DATA_ROOT=D:/booksmart-data            # Base directory for all data files
FEED_MODE=nats                         # nats | replay | synthetic
REPLAY_FILE=                           # Path to JSONL recording (required for FEED_MODE=replay)
REPLAY_SPEED=1.0                       # Replay speed multiplier (0=instant, 1=real-time)
REPLAY_LOOP=false                      # Loop replay file indefinitely
LOG_LEVEL=INFO
LOG_FORMAT=json                        # json | console
DATABASE_URL=postgresql+asyncpg://booksmart:password@localhost:5432/booksmart
SQLITE_PATH=D:/booksmart-data/options.db
```

`Settings.recordings_dir` and `Settings.logs_dir` are computed properties (`{DATA_ROOT}/recordings` and `{DATA_ROOT}/logs`). `Settings.ensure_data_dirs()` creates them on startup; idempotent.

---

## 34.3 Manual Brief Trigger Variables

Read directly from environment in `main.py` (not part of any `BaseSettings` class):

| Variable | Default | Description |
|---|---|---|
| `MANUAL_BRIEF_TRIGGER_ENABLED` | `1` (truthy) | Set to `0`, `false`, `off`, or `no` to disable the polling loop. |
| `MANUAL_BRIEF_TRIGGER_FILE` | `{DATA_ROOT}/runtime_triggers/brief_now.txt` | Path of the trigger file. The directory is created at startup if missing. |
| `MANUAL_BRIEF_TRIGGER_POLL_SECONDS` | `2` | Polling interval. Minimum 1; invalid values fall back to default with a warning. |

When the trigger file exists, its contents (≤160 chars after whitespace normalisation) are used as the trigger reason and a manual brief is generated and broadcast to the Briefs thread. The file is deleted after consumption. See Section 28 for the full trigger flow.

---

## 34.4 AI Provider Variables (`AIConfig`)

All API keys support both the bare name and an `AI_`-prefixed alias via Pydantic `AliasChoices`:

| Variable | Alias | Provider |
|---|---|---|
| `ANTHROPIC_API_KEY` | `AI_ANTHROPIC_API_KEY` | Claude |
| `DEEPSEEK_API_KEY` | `AI_DEEPSEEK_API_KEY` | DeepSeek |
| `GROK_API_KEY` | `AI_GROK_API_KEY` | Grok |
| `GEMINI_API_KEY` | `AI_GEMINI_API_KEY` | Gemini |
| `OPENROUTER_API_KEY` | `AI_OPENROUTER_API_KEY` | OpenRouter |

Provider/model selection:

| Variable | Default | Description |
|---|---|---|
| `AI_DEFAULT_PROVIDER` | `claude` | Fallback chain head; one of `claude`, `deepseek`, `grok`, `gemini`, `openrouter` |
| `AI_MACRO_PROVIDER` | `claude` | Provider for macro/brief stage |
| `AI_MACRO_MODEL` | `claude-opus-4-6` | Macro model |
| `AI_MICRO_PROVIDER` | `deepseek` | Provider for signal stage |
| `AI_MICRO_MODEL` | `deepseek-chat` | Signal model |
| `AI_SIGNAL_ALL_KILLZONES` | `false` | When `true`, allow signal generation during low-significance killzones (overrides multiplier filter) |
| `AI_MODEL_SIGNALS` | `deepseek-chat` | Legacy / fallback signal model |
| `AI_MODEL_BRIEFS` | `claude-opus-4-6` | Legacy / fallback brief model |

Providers are registered at startup only when the matching key is non-empty (`provider.is_available()` is a truthiness check on the key). If `AI_DEFAULT_PROVIDER` points at an unregistered provider, `main.py` logs a warning at startup and the runtime fallback chain skips it on each call.

---

## 34.5 Options Variables (`OptionsConfig` + `RithmicOptionsConfig`)

`OptionsConfig` (`env_prefix=OPTIONS_`):

| Variable | Aliases | Default | Description |
|---|---|---|---|
| `OPTIONS_PROVIDER` | _(none)_ | `rithmic` | `rithmic` (CME options through the C# bridge and NATS, streaming) or `cboe` (CBOE index chains, delayed polling). Normally leave it unset: `main.py` resolves the provider from the active product's options arm (GC to `rithmic`, ES and NQ to `cboe`), and an env value incompatible with that arm is rejected at boot. |
| `OPTIONS_SYMBOL` | _(none)_ | _(empty)_ | Options-analytics instrument label. Blank means "use the product default", which `main.py` resolves to the configured Rithmic underlying on the rithmic arm and to the spec's `underlying_symbol` on the CBOE arm. Set it only to override the persisted and emitted label. |
| `OPTIONS_FETCH_INTERVAL_MIN` | _(none)_ | `20` | Poll cadence in minutes; used only when the feed is non-streaming (CBOE). Env wins over the analysis template's `options_engine.fetch_interval_min`, which wins over this default. |
| `OPTIONS_SPOT_STALE_SECONDS` | _(none)_ | `300.0` | Spot-price staleness window. A snapshot built from an older spot is tagged `spot_source="stale"` and the pipeline skips that cycle instead of pricing GEX off a frozen spot. |
| `OPTIONS_RITHMIC_UNDERLYING` | `RITHMIC_UNDERLYING` | `GC` | Root symbol for the streaming options subscription |

`RithmicOptionsConfig` is loaded separately and controls the live streaming filter:

```env
RITHMIC_OPTIONS_UNDERLYING_CONTRACT=GCM6   # Front-month contract
RITHMIC_STRIKE_BAND_DOLLARS=200            # Width around spot to subscribe
RITHMIC_MAX_DAYS_TO_EXPIRY=45              # Filter to monthly OG products
```

The CBOE feed's endpoint settings are read directly by `_create_cboe_feed()` in `src/booksmart/options/feeds/factory.py`, so they carry no `OPTIONS_` prefix and belong to no `BaseSettings` class:

| Variable | Default | Description |
|---|---|---|
| `CBOE_BASE_URL` | _(empty)_ | Base URL of the delayed-quotes host; the path comes from the product spec's `endpoint_path`. No live endpoint is baked into the code, and an unset value boots the CBOE feed in a degraded no-data state rather than guessing a host. |
| `CBOE_API_KEY` | _(empty)_ | Optional `Authorization: Bearer` header, for a paid endpoint of the same shape. |

⚠ The free CBOE delayed-quotes endpoint's Terms of Service bar automated use. Setting `CBOE_BASE_URL` to it is an explicit operator acceptance of that risk. Never commit a live URL to the repository.

**Default**: `OPTIONS_PROVIDER=rithmic` routes to `NatsOptionsFeed` via `_create_nats_options_feed()`. There is **no** direct async-rithmic options feed in tree — Rithmic protocol handling lives entirely in the C# sidecar. See Section 12.

---

## 34.6 Telegram Variables (`TelegramConfig`)

```env
TELEGRAM_BOT_TOKEN=                       # BotFather token (required)
TELEGRAM_API_ID=                          # Optional; for Telethon news scraper, NOT BookSmartBot
TELEGRAM_API_HASH=                        # Optional; for Telethon news scraper

# Group + thread IDs
TELEGRAM_GROUP_ID=-1003872663727
TELEGRAM_SIGNALS_THREAD_ID=4
TELEGRAM_LIQUIDITY_THREAD_ID=1037
TELEGRAM_KEY_LEVELS_THREAD_ID=2350
TELEGRAM_VPIN_THREAD_ID=1035
TELEGRAM_BUYSELL_THREAD_ID=1033
TELEGRAM_DELTA_THREAD_ID=1041
TELEGRAM_SPOOFING_THREAD_ID=1043
TELEGRAM_HEDGING_THREAD_ID=1046
TELEGRAM_LARGE_TRADES_THREAD_ID=1039
TELEGRAM_ABSORPTION_THREAD_ID=1050
TELEGRAM_MONITORING_THREAD_ID=1
TELEGRAM_UOA_THREAD_ID=2
TELEGRAM_BRIEFS_THREAD_ID=3
TELEGRAM_NEWS_THREAD_ID=2353

# Runtime-mutable input defaults (overridable via thread messages at runtime)
TELEGRAM_LARGE_TRADE_MIN_SIZE=10
TELEGRAM_LIQUIDITY_BUCKET_TICKS=30
```

`TELEGRAM_API_ID` / `TELEGRAM_API_HASH` are consumed by the standalone Telethon-based news scraper, **not** by `BookSmartBot`. The bot uses only `TELEGRAM_BOT_TOKEN`.

`TELEGRAM_LARGE_TRADE_MIN_SIZE` and `TELEGRAM_LIQUIDITY_BUCKET_TICKS` are **start-up defaults** for runtime-mutable filters. Operators can override them at runtime by posting plain-text messages to the Large Trades / Liquidity / Key Levels threads (see Section 28.4).

---

## 34.7 NATS Feed Variables (`NatsFeedConfig`)

Consumed by the Python `NatsFeed`:

| Variable | Default | Description |
|---|---|---|
| `NATS_URL` | `nats://nats:4222` | NATS broker URL (Docker-internal default) |
| `NATS_INSTRUMENTS` | `""` | Comma-separated `SYMBOL:EXCHANGE` pairs to subscribe to |
| `NATS_STATUS_TIMEOUT` | `30.0` | Seconds before bridge `rithmic.status` freshness expires |
| `NATS_WARM_UP_SECONDS` | `60.0` | Warm-up window after a NATS reconnect |

---

## 34.8 Rithmic Bridge (C# Sidecar) Variables

Read directly by the C# bridge via `RithmicConfig.FromEnvironment()`. Set them in the same `.env` (Docker Compose injects them into both containers).

| Variable | Required | Default | Description |
|---|---|---|---|
| `RITHMIC_USER` | Yes | — | Rithmic account username |
| `RITHMIC_PASSWORD` | Yes | — | Rithmic account password |
| `RITHMIC_SYSTEM` | No | `Rithmic Test` | Gateway system name; `Rithmic Paper Trading` for sim, `Rithmic 01` for live |
| `RITHMIC_GATEWAY` | No | `rituz00100.rithmic.com` | Gateway hostname or full `wss://` URL |
| `RITHMIC_PORT` | No | `443` | WSS port |
| `RITHMIC_INSTRUMENTS` | No | `GCM6:COMEX` | Comma-separated `SYMBOL:EXCHANGE` for startup subscriptions |
| `RITHMIC_SSL_CERT_PATH` | No | `rithmic_ssl_cert_auth_params` | Path to Rithmic CA cert inside the container |

---

## 34.9 WebSocket Server Variables (Legacy / Dormant)

`WS_PORT` (default `8765`) is still present in `.env.example` and the `docker-compose.yml` port mapping. The current Python runtime does **not** start `WebSocketServer`, so the variable is unused. Preserved for potential reactivation; see Section 22.

---

## 34.10 Reserved / Not-Yet-Wired

| Variable / Enum | Status | Notes |
|---|---|---|
| `RecordingMode` (`config.py`) | Reserved | Defines `FULL`, `KILLZONE_ONLY`, `MBP_ONLY` modes for hypothetical recording subsystem; no code currently consumes the enum. Section 31 covers the conceptual design but the recording path itself is not wired. |

---

## 34.11 `data_root` Convention

All on-disk artefacts live under `DATA_ROOT`:

```
{DATA_ROOT}/
  recordings/                 ← reserved for future MBO/MBP capture
  logs/                       ← rotating application logs
  options.db                  ← SQLite (path overridable via SQLITE_PATH)
  pgdata/                     ← TimescaleDB volume mount
  runtime_triggers/
    brief_now.txt             ← manual brief trigger (consumed and deleted on detection)
```

In Docker Compose, the host path `D:/booksmart-data` is mounted into the booksmart container at `/app/data` and `DATA_ROOT=/app/data` is used internally. On bare-metal, `DATA_ROOT=D:/booksmart-data` is the production default.

`Settings.ensure_data_dirs()` creates `recordings/` and `logs/` at startup. The `runtime_triggers/` directory is created on first call to `manual_brief_trigger_loop` (specifically by `os.makedirs(trigger_dir, exist_ok=True)` in `main.py`).
