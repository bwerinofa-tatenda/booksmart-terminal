# Section 32 — Monitoring and Alerting

> **Scope:** `MonitoringService`, `MetricsRegistry`, watchdog process, CRITICAL/WARNING threshold rules, and Telegram heartbeat messages.

---

## 32.1 `MonitoringService` — Metric Collection and Threshold Rules

**File:** `src/booksmart/monitoring/service.py`

`MonitoringService` runs on a 60-second polling loop. Each tick it:

1. Collects metrics from the active feed (`_collect_feed_metric()`)
2. Checks all registered threshold rules
3. Sends a Telegram heartbeat to the monitoring thread
4. Triggers CRITICAL/WARNING alerts if thresholds are breached

Threshold rules are declarative:

```python
THRESHOLD_RULES = [
    {"metric": "bridge.connected", "op": "==", "value": 0,    "level": "CRITICAL"},
    {"metric": "bridge.heartbeat_rtt_ms", "op": ">", "value": 5000, "level": "WARNING"},
    # ...
]
```

Rules are only alerted after sustained breach for 120 seconds (2 consecutive missed heartbeats). This prevents transient network glitches from triggering false CRITICAL alerts.

---

## 32.2 `MetricsRegistry` — Gauge and Counter Store

**File:** `src/booksmart/monitoring/metrics.py`

`MetricsRegistry` is a lightweight in-process metrics store — not Prometheus, not StatsD. It stores `gauge` (point-in-time value) and `counter` (cumulative count) metrics in plain Python dicts:

```python
registry.gauge("bridge.heartbeat_rtt_ms", 12.5)
registry.counter("bridge.trade_count", 1)
```

Metrics are read by `MonitoringService` each polling cycle. No external metrics system is required — all monitoring is delivered via Telegram messages.

**Design Decision:** A third-party metrics system (Prometheus, Grafana) was considered and rejected. The operator interface is Telegram; adding a Prometheus scrape endpoint and Grafana dashboard would require additional infrastructure with no UX benefit for a single-operator system.

---

## 32.3 Watchdog Process

**File:** `src/booksmart/monitoring/__main__.py`

The watchdog runs as a separate Docker container (`watchdog` service in `docker-compose.yml`). It connects to TimescaleDB and checks that the `booksmart` container is alive by querying the `system_metrics` table for recent entries.

If the main process has not written a heartbeat metric within the configured timeout, the watchdog sends a Telegram alert to the monitoring thread.

The watchdog is intentionally a separate process (not a thread in the main app) so that a crash of the main `booksmart` container does not silence the watchdog.

---

## 32.4 Heartbeat Telegram Message Format

Example monitoring thread message:

```
BookSmart Heartbeat
Feed: connected | Bridge: STREAMING | HB RTT: 12ms
Trades: 4,821 | Signals: 3 | Killzone: NY2
Memory: 312MB | Uptime: 6h 24m
```

The `Bridge: STREAMING` segment is only included when `FeedMode.NATS` is active and bridge status is available. For `SYNTHETIC` or `REPLAY` modes, the bridge section is omitted.

Heartbeats are intentionally plain text — no emoji, no Markdown, no HTML parse mode. This keeps the message readable on any Telegram client (including non-emoji-rendering ones) and matches the repository policy of not using emoji in code or operator surfaces.
