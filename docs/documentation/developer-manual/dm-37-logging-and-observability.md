# Section 37 — Logging and Observability

> **Scope:** `structlog` configuration, JSON vs console formats, log levels, and C# bridge Serilog alignment.

---

## 37.1 Python — `structlog` Structured Logging

**Files:** `src/booksmart/core/logging.py` (definition), `src/booksmart/main.py` stage 1 (invocation)

The application uses `structlog` for structured logging. `setup_logging(level, fmt, log_dir)` is defined in `core/logging.py` and is the very first thing called by `main()` (before configs are loaded) so all subsequent startup logs are captured in the configured format. Two output formats are available:

| `LOG_FORMAT` | Format | Use Case |
|---|---|---|
| `json` | One JSON object per line with `event`, `level`, `logger`, `timestamp` keys | Docker / production (machine parseable) |
| `console` | Coloured, human-readable output | Local development |

`LOG_LEVEL` (default `INFO`) controls verbosity. Set to `DEBUG` to see per-trade indicator computations, bucket events, and WebSocket message traces.

Key loggers and their significance:

| Logger | Significant Messages |
|---|---|
| `booksmart.indicators.vpin` | Bucket closes, VPIN value changes, alert transitions |
| `booksmart.ai.orchestrator` | Signal generation start/end, provider used, token counts |
| `booksmart.websocket.server` | Client connect/disconnect, buffer replay count *(dormant — see Section 22)* |
| `booksmart.feeds.nats_feed` | Bridge connect/disconnect, status freshness warnings |
| `booksmart.monitoring.service` | Heartbeat sent, threshold breaches |

---

## 37.2 C# Bridge — Serilog JSON Format Alignment

**File:** `services/rithmic-bridge/src/Logging/StructlogFormatter.cs`

The C# bridge uses a custom Serilog `ITextFormatter` (`StructlogFormatter`) that produces JSON matching the Python structlog format:

```json
{"event": "Trade received", "level": "debug", "logger": "MessageRouter", "timestamp": "2026-04-09T13:42:00.123Z", "symbol": "GCM6", "price": 3274.5}
```

This alignment means a single log aggregator (e.g. Loki, `jq`) can process logs from both services with the same queries. The `event` key (not `message`) is the structlog convention — `StructlogFormatter` extracts the `{Event}` Serilog property into the `event` field.

---

## 37.3 Log Volume Management

At `INFO` level, log volume during a live GC session is approximately:
- 1 line per bucket close (~500 buckets/session → ~500 lines from VPIN)
- 1 line per signal/brief generation (~5–10/session)
- 1 line per client connect/disconnect

At `DEBUG` level, log volume increases to ~50 lines/second during active trading (one line per MBO event processed by absorption detector). Only enable `DEBUG` for focused troubleshooting sessions.

**Design Decision:** Trade events themselves are not logged at `INFO` level (only at `DEBUG`) because logging every trade would produce ~200K lines/session, making log review impractical. Significant derived events (absorption, VPIN threshold, program detection) are logged at `INFO`.

---

## 37.4 Observability — No External Telemetry

BookSmart has no OpenTelemetry, Jaeger, or distributed tracing integration. Observability is via:

1. **Structured logs** — `structlog` JSON for correlation analysis
2. **Telegram monitoring thread** — human-readable operational heartbeats
3. **`MetricsRegistry`** — in-process gauges queried by `MonitoringService`

Adding OTLP export to a Grafana/Loki stack would be the recommended path for a multi-operator deployment.
