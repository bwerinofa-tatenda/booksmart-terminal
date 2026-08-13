# Section 12 — Options Engine Architecture

> **Scope:** This section covers the `OptionsEngine` class, the `BaseOptionsFeed` interface, the `create_options_feed()` factory, the distinction between polling and streaming feeds, and how options data flows into hedging pressure events on the EventBus.

---

## 12.1 `OptionsEngine` — Orchestration of Feed, Repository, and UOA Adapter

**File:** `src/booksmart/options/engine.py`

`OptionsEngine` is the central coordinator of the options analytics sub-system. It sits between the options data feed and every downstream consumer: the `OptionsRepository` (SQLite persistence), the optional `UOASnapshotAdapter` (snapshot-derived unusual activity detection), and the `EventBus` (frontend delivery).

The engine's dependency graph:

```
BaseOptionsFeed
       │
       ▼
 OptionsEngine ──────► OptionsRepository (SQLite)
       │
       ├──────────────► UOASnapshotAdapter ──► UOADetector ──► UOASignalProvider
       │                (injection point; no provider wires it)
       │
       └──────────────► EventBus ──► HedgingPressureUpdate
                                 └──► OptionsUpdate
```

All dependencies are injected via constructor and default to `None`. The engine is deliberately schedule-agnostic: it does not create any timers or background tasks itself. It is the caller's responsibility (either `main.py` or the feed's streaming loop) to invoke `run()` at the appropriate cadence.

`uoa_adapter` is the one dependency that is never supplied in production. Nothing in `main.py` passes it, so the snapshot-derived UOA branch inside `run()` stays `None` and is inert outside tests. Live UOA is driven by the option trade stream instead (Section 15). The parameter and the `UOASnapshotAdapter` class are kept for feeds that deliver snapshots without an individual-trade stream.

**Design Decision:** Separating scheduling from the engine's pipeline logic means the same `run()` method is called by the APScheduler interval job (the CBOE polling path) and by the NATS streaming consumer (the Rithmic path). No branching is needed inside the engine itself.

### Throttle Constants

```python
PIPELINE_INTERVAL_SEC: int = 30 * 60   # 30 minutes between full pipeline runs
UOA_KILLZONE_INTERVAL_SEC: int = 30    # UOA-only refresh during active killzones
```

The 30-minute pipeline interval prevents hammering the options repository and GEX computation on every snapshot update. During an active killzone, the UOA path runs on a shorter 30-second cadence for responsiveness. These constants are intentional: changing `PIPELINE_INTERVAL_SEC` to 5 minutes would stress the SQLite writer and produce large amounts of near-identical snapshots.

---

## 12.2 Feed Factory Pattern (`create_options_feed`): NatsOptionsFeed vs. CboeOptionsFeed Selection

**File:** `src/booksmart/options/feeds/factory.py`

`create_options_feed()` is the single entry point for options feed instantiation. Provider selection follows a strict priority chain:

1. Explicit `provider` argument passed by the caller
2. `OPTIONS_PROVIDER` environment variable
3. Hard-coded default: `"rithmic"` (which maps to `NatsOptionsFeed`)

```python
selected_provider = (
    provider
    or os.getenv("OPTIONS_PROVIDER", "").lower().strip()
    or "rithmic"
)
```

The string `"rithmic"` as the default is a naming legacy — it now routes to `_create_nats_options_feed()`, which creates a `NatsOptionsFeed` backed by the C# sidecar. **There is no direct async-rithmic options feed in the Python tree** — the legacy `RithmicOptionsFeed` was removed during the bridge migration. The Python side speaks NATS only; all Rithmic protocol handling lives in `services/rithmic-bridge/` (Section 4 + Section 29). When `OPTIONS_PROVIDER=rithmic`, the factory dispatches to NATS. The only other accepted value is `cboe`, which builds a `CboeOptionsFeed` against the CBOE delayed-quotes endpoint and does not involve the bridge at all (Section 13.1). `get_available_providers()` returns exactly these two names.

**Errors:** there is one exception, `OptionsProviderError`, and it has no subclasses. The factory raises it for an unknown provider name, for a `cboe` request whose active product carries an options arm that is not a `CboeIndexOptionsSpec`, and for anything a feed constructor raises (both provider branches wrap constructor exceptions in it). Callers therefore catch a single type; see Section 13.3 for the recovery pattern and the degraded-startup behaviour.

**Assumptions:** `_create_nats_options_feed()` assumes the NATS server is reachable at `NATS_URL` (default `nats://nats:4222`). In development without the sidecar running, `NatsOptionsFeed.connect()` will raise — but it will not raise at factory creation time. This lazy-failure model is intentional: it allows the main process to start and log a clean error rather than crashing at import time.

---

## 12.3 Streaming vs. Polling Feeds — When Each Is Used and Why

**File:** `src/booksmart/options/feeds/base.py`

`BaseOptionsFeed` declares the `is_streaming()` predicate:

```python
class BaseOptionsFeed(ABC):
    def is_streaming(self) -> bool:
        return False  # Default: polling

    def provides_greeks(self) -> bool:
        return False  # Default: Greeks not provided

    async def fetch_chain(self, underlying: str) -> OptionsChainSnapshot: ...
    async def subscribe_chain(self, underlying: str) -> None: ...
    async def run_stream(self) -> AsyncIterator[OptionsChainSnapshot]: ...
```

The two concrete implementations diverge on these predicates:

| Feed | `is_streaming()` | `provides_greeks()` | Underlying | Cadence |
|---|---|---|---|---|
| `CboeOptionsFeed` | `False` | `True` | CBOE index chains (`_SPX` to ES, `_NDX` to NQ) | Scheduled poll, `fetch_interval_min` |
| `NatsOptionsFeed` | `True` | `False` | GC (futures) | Real-time via NATS |

**Design Decision:** `is_streaming()` tells `OptionsEngine.run()` (and `main.py`) how to consume the feed. Polling feeds are invoked by the APScheduler cron job and `run()` is called manually. Streaming feeds are consumed by starting an `asyncio.Task` that calls `run_stream()` in a loop, and the engine's `run()` is called from within the stream consumer each time a new snapshot arrives.

**CBOE vs. NATS:** the CBOE delayed-quotes payload carries vendor Greeks (delta, gamma, IV) per leg, so `CboeOptionsFeed.provides_greeks()` returns `True`. NATS options data comes from Rithmic's exchange feed, which supplies only price and volume, so `NatsOptionsFeed.provides_greeks()` returns `False`. `OptionsEngine._calculate_from_chain()` reads that predicate: when it is `False` it instantiates `GreeksCalculator` locally and calls `enrich_quote()` on each quote before running GEX. This costs CPU per chain update but avoids depending on a third party for the Greeks.

**Warning:** `CboeOptionsFeed.stream()` yields nothing and returns immediately, so consuming it as a stream silently produces no data rather than raising. The guard in `main.py` checks `feed.is_streaming()` before starting the stream task and registers the polling job instead. If you add a new feed type, you must implement both `is_streaming()` returning the correct value and the corresponding consumption path.

**Scalability:** the polling path (CBOE) is one HTTP request per interval, but the work that follows it is not cheap. The parse plus the engine's GEX and dealer-flow profile computation is GIL-bound and runs for minutes on a full index chain, which is why `main.py` phase-offsets the two products' `options_fetch` jobs: ES and NQ computing on the same instant starved the NATS read path. The streaming path (NATS) involves a persistent subscription and per-message deserialization. At current GC options chain sizes (~500 strikes × 2 sides = 1,000 quotes), deserialization takes < 1ms. If the chain expands (e.g. weekly options added), the bottleneck will be `GreeksCalculator.enrich_quote()` called 1,000+ times per update. The fix would be to batch-vectorize the Black-Scholes computation with NumPy.

---

## 12.4 Expiry-Filter Bucket Metrics — Overlapping GEX / Hedging Views

**File:** `src/booksmart/options/engine.py`

Alongside the single chain-wide GEX / hedging snapshot, the engine computes **five expiry-filter views** of the same chain so the AI and the 0DTE Telegram thread (Section 28) can reason about gamma concentration at specific tenors. `_compute_buckets(chain, now=None)` runs after the top-level "all" snapshot/hedging so those stay byte-identical, and attaches the result under the `"buckets"` key of the dict returned by `get_latest_hedging_pressure()`.

The five buckets are **overlapping filters, not a partition**:

| Bucket | Predicate |
|---|---|
| `0dte` | `_bucket_dte(quote.expiration, now) == 0` |
| `1dte` | `_bucket_dte(quote.expiration, now) == 1` |
| `weekly` | `quote.is_weekly` |
| `monthly` | `not quote.is_weekly` |
| `all` | every quote (the master view) |

A quote can fall into several buckets at once (e.g. a 0DTE weekly is in `0dte`, `weekly`, and `all`). `all` is the **master view** — it equals the chain-wide snapshot — so consumers must never sum buckets to get a chain total.

**Calendar DTE.** `_bucket_dte(expiration, now=None)` uses a calendar-date diff, `(expiration.date() - now.date()).days` (with `now` defaulting to `datetime.now(timezone.utc)`), deliberately matching the discovery DTE filter (Section 13.2.1) rather than the intraday-floored UOA `_calculate_dte` helpers. The practical effect: a chain stays in the `0dte` bucket for the **entire** expiry day, including the evening after the cash close.

**Per-bucket payload and the absent-when-empty rule.** For each **non-empty** bucket the engine runs the existing stateless `_calculate_from_chain` + `_compute_hedging_pressure` on that quote subset and stores `{"snapshot": ..., "hedging": ..., "quote_count": n}`. An **empty bucket is omitted entirely** — there is no zero-valued placeholder. The absence of the `0dte` key is precisely the "no 0DTE expiration today" signal that the Telegram loop (Section 28) keys off to skip its 0DTE post.

**Event / websocket contract stays frozen.** Buckets are **not** added to the `HedgingPressureUpdate` dataclass (`core/types.py`): the event, the websocket serializer, and the frontend keep their current fields. The bucket data travels only through the in-memory hedging dict — which the AI context engine reads directly (`ai/context_engine.py:113-115`) — and through the persisted `bucket_metrics` column below.

### Persistence — `bucket_metrics` Column

`OptionsSnapshotModel` (`options/models.py`) gains a nullable `bucket_metrics = Column(Text)` JSON column, mirroring the existing `top_5_gex` pattern. `OptionsRepository.insert_snapshot_with_strikes()` writes `json.dumps(snapshot_data["bucket_metrics"])` (or `NULL` when absent), and `get_recent_snapshots()` reads it back.

**Guarded ALTER for the live SQLite file.** `OptionsSnapshotModel` is persisted to a SQLite database (`options.db`). `create_all()` only creates missing tables — it never alters an existing one — so a database file created before this column existed would silently drop the bucket payload on every insert. `ensure_options_snapshot_columns()` in `core/database.py` reconciles the live table against the model and issues an idempotent `ALTER TABLE options_snapshots ADD COLUMN "bucket_metrics" TEXT` for any gap (SQLite supports `ADD COLUMN` for nullable columns, which is all the model grows). This mirrors `signals.attempts.ensure_attempt_columns`. Because the table is SQLite-only, there is **no** Alembic migration for it — see Section 30.

### AI Prompt Rendering

`ai/prompt_builder.py` renders the buckets in a sub-block explicitly labelled as overlapping:

```
<hedging_pressure_buckets note="overlapping views, not a partition; 'all' is the master view" source="options_engine" dimension="options">
- 0dte: score +0.42 (BULLISH), GEX ..., walls ..., quotes 184
- weekly: ...
- monthly: ...
- all: ...
</hedging_pressure_buckets>
```

The top-level `<hedging_pressure>` block (the OPTIONS / GAMMA confluence input) remains the "all" view; the bucket sub-block is supplementary tenor detail. The `note=` attribute and the master-view framing exist to stop the model double-counting overlapping filters as independent confluence votes (see Section 18).

### Telegram 0DTE Thread

The existing hedging Telegram thread keeps the "all" view unchanged. A dedicated **"Hedging pressure 0DTE"** thread renders only the `0dte` bucket, configured by `TelegramConfig.hedging_0dte_thread_id` (env `TELEGRAM_HEDGING_0DTE_THREAD_ID`). The hedging snapshot loop posts the 0DTE view on the same cadence as the "all" view, sourcing it from `get_latest_hedging_pressure()["buckets"].get("0dte")` and **skipping the post entirely when that key is absent** (no 0DTE expiration that day). See Section 28 for the bot wiring.
