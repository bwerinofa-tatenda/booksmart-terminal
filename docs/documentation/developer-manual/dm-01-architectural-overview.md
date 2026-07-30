# Section 1 — Architectural Overview

> **Developer Manual · BookSmart v0.1.0**
> Audience: Python/TypeScript engineers who are new to this codebase, not to software engineering.

> ⚠️ **STALE AS OF 2026-07-30 — read this section for the *reasoning*, not for the current shape.**
> It documents the **pre-relaunch, GC-only** architecture. The **2026-07-20 relaunch** moved to
> **three product processes (GC, ES, NQ) on a shared spine** — one TimescaleDB, one NATS, one
> Rithmic bridge, three application containers — with GC on `live`/`enforce` and ES and NQ on
> `observe` mode with shadow emission. **§1.1's "single instrument, deep analysis" and "not a
> multi-symbol screener" no longer hold**, and neither does the claim that every component is tuned
> for GC: thresholds are now per-product yaml, resolved **env > template > dataclass default**.
> The design *rationale* below (in-process `EventBus` over an external broker, delivery parity
> between Telegram and the WebSocket dashboard, in-memory indicator state) is still accurate.
>
> **Authoritative instead:** `docs/work-inventory.md`;
> `config/templates/{gc,es,nq}-draft.yaml`; `config/profiles/`.
>
> Not yet revised — see `dev-sections.md` and #142.

---

## 1.1 System Purpose and Design Philosophy

BookSmart is a real-time trading intelligence platform built specifically around gold futures (GC on COMEX). Its job is to ingest Market-By-Order (MBO) and Market-By-Price (MBP) data from Rithmic, run a suite of orderflow indicators in real time, synthesise that data through a multi-provider AI layer, and deliver structured, actionable intelligence — trade signals, market briefs, unusual options activity (UOA) alerts — to a Telegram supergroup and a React dashboard simultaneously.

The system is opinionated in a few important ways:

**Single instrument, deep analysis.** BookSmart is not a multi-symbol screener. Every component — from the order book to the AI prompt — is tuned for GC. This deliberate scope constraint means you can apply indicator thresholds, ADV seeds, killzone schedules, and AI context that would be nonsensical if generalised across arbitrary instruments.

**Events-first, not polling-first.** Internal communication between subsystems happens exclusively through a typed in-process `EventBus` (`src/booksmart/core/event_bus.py`). Indicators do not call each other directly, and the AI layer does not query indicators on a timer. Instead, each subsystem publishes domain events (`TradeEvent`, `AbsorptionEvent`, `SignalGenerated`, `VPINAlert`, etc.) and subscribes to the types it cares about. This keeps coupling at the type-interface boundary rather than the module boundary.

**Delivery parity between Telegram and the WebSocket dashboard.** Neither output channel is an afterthought. Both `BookSmartBot` and `WebSocketServer` are full consumers of the `EventBus`. This means a signal, brief, or UOA alert is guaranteed to reach both channels on the same event cycle — there is no secondary pipeline or polling job that fans out to the dashboard after Telegram is served.

**Design Decision:** An in-process event bus was chosen over a distributed message broker (e.g., Redis pub/sub or an additional NATS subject namespace) for the internal indicator pipeline. The round-trip latency of any external hop — even on localhost — is incompatible with the sub-millisecond processing budget for MBO events arriving at 500–2,000 ticks per second. The external NATS cluster is intentionally limited to the single seam between the C# Rithmic bridge and the Python process; everything downstream of that seam is synchronous in-process Python.

**Assumptions:** The system assumes a single active front-month GC contract at any given time, resolved by `ActiveInstrumentProvider.from_env()`. It assumes all market participants are in a single timezone-normalised UTC frame (exchange timestamps arrive as `ssboe` + `usecs` from Rithmic and are immediately converted). It assumes that AI signals are only commercially meaningful during defined killzone windows — signals fired outside killzones are filtered by `AIOrchestrator`.

**Warnings & Constraints:** The current architecture is a single-process, single-node design. There is no horizontal scaling path without significant refactoring of the `EventBus` and the shared `OrderBook` instance. All state — the rolling delta, the VPIN bucket, the order book, and the pre-killzone brief deduplication set — lives in memory. A process crash resets all indicator state, with no replay warm-up except the 60-second NATS warm-up grace period (`NatsFeedConfig.warm_up_seconds`).

**Scalability:** At 10× tick volume (e.g., during a major macro event), the primary bottleneck is the synchronous `process_feed()` loop in `main.py`. Every `TradeEvent` passes through `absorption.on_trade()`, `delta.on_trade()`, `programs.on_trade()`, and `vpin.on_trade()` in serial. An order of magnitude more ticks means each of those calls must be correspondingly faster, or the asyncio event loop will fall behind. The `EventBus.publish()` is also serial across subscribers (tasks are awaited in a `for` loop), so more subscribers on `TradeEvent` compound the problem.

---

## 1.2 High-Level Component Map and Data Flow

The system has four clearly bounded layers: **ingestion**, **analysis**, **intelligence**, and **delivery**. Here is how data moves through each:

```
┌─────────────────────────────────────────────────────────────────────┐
│  INGESTION LAYER                                                    │
│                                                                     │
│  C# rithmic-bridge ──NATS (MessagePack)──► NatsFeed                │
│  (or SyntheticFeed / ReplayFeed)            │                       │
│                                             ▼                       │
│                                        BaseFeed.stream()            │
│                                        TradeEvent | BBOEvent |      │
│                                        OrderBookEvent               │
└──────────────────────────────────────────────┬──────────────────────┘
                                               │
┌──────────────────────────────────────────────▼──────────────────────┐
│  ANALYSIS LAYER                                                     │
│                                                                     │
│  TradeEvent ──► AbsorptionDetector                                  │
│             ──► DeltaTracker                                        │
│             ──► DetectionManager (buy/sell programs)                │
│             ──► VPINCalculator                                      │
│                                                                     │
│  BBOEvent   ──► OrderBook.update_bbo()                              │
│             ──► DetectionManager.on_bbo_update()                   │
│                                                                     │
│  OrderBookEvent ──► OrderBook.process_mbo_event()                  │
│                 ──► LiquidityHeatmap.on_mbo_event()                │
│                 ──► LiquidityMarker.on_book_update()               │
│                                                                     │
│  OptionsEngine ──► GEX / Walls / HedgingPressure / UOA             │
│  KillzoneScheduler ──► session tracking, brief triggers            │
│  EconomicCalendar ──► macro context                                 │
└──────────────────────────────────────────────┬──────────────────────┘
                                               │ EventBus
┌──────────────────────────────────────────────▼──────────────────────┐
│  INTELLIGENCE LAYER                                                 │
│                                                                     │
│  ContextEngine ─────────────────────────────────────────────────── │
│   (assembles delta + absorption + programs + liquidity +           │
│    options + calendar + killzones + VPIN into a single snapshot)   │
│                  ▼                                                  │
│  PromptBuilder ──► AIOrchestrator                                  │
│                     ├── macro: claude-opus-4-6 (briefs/context)    │
│                     └── micro: deepseek-chat (signals)             │
└──────────────────────────────────────────────┬──────────────────────┘
                                               │ EventBus + direct calls
┌──────────────────────────────────────────────▼──────────────────────┐
│  DELIVERY LAYER  (Telegram-first runtime)                           │
│                                                                     │
│  BookSmartBot (Telegram supergroup, 14 topic threads)              │
│    Signals (4) ◀── signal_generation_loop, SignalUpdated           │
│    Buy/Sell (1033) ◀── ProgramDetectionEvent (≥0.8 conviction)     │
│    VPIN (1035) ◀── vpin_snapshot_loop + VPINAlert                  │
│    Liquidity (1037) + Key Levels (2350) ◀── liquidity_loop         │
│    Large Trades (1039) ◀── TradeEvent (≥ large_trade_min_size)     │
│    Delta (1041) ◀── delta_snapshot_loop                            │
│    Spoofing (1043) ◀── LiquidityDynamicsEvent (SPOOF/STACK/PULL)   │
│    Hedging (1046) ◀── hedging_snapshot_loop                        │
│    Absorption (1050) ◀── AbsorptionEvent                           │
│    Monitoring (1) ◀── MonitoringService (heartbeat / watchdog)     │
│    UOA (2) ◀── UOASignalProvider                                    │
│    Briefs (3) ◀── pre-killzone, weekly, manual brief triggers      │
│    News (2353) ◀── breaking news + weekly macro releases           │
│                                                                     │
│  MonitoringService ──► MetricsRegistry + watchdog (Postgres heartbeat)│
└─────────────────────────────────────────────────────────────────────┘
```

**Note on the WebSocket server.** A `WebSocketServer` implementation lives at `src/booksmart/websocket/server.py` and historically powered a React dashboard. The current `main.py` runtime does **not** instantiate or start it — BookSmart is delivered exclusively over Telegram. The websocket package is preserved for potential reactivation; see Section 22 for its (currently dormant) protocol contract.

**Data Flow for a Single Trade:**

1. The C# `rithmic-bridge` sidecar receives a raw Rithmic trade tick, serialises it as a `NormalizedTick` (MessagePack array format), and publishes to `rithmic.trade.GCM6.COMEX` on NATS.
2. `NatsFeed._on_tick_message()` receives the NATS message, calls `_deserialize_tick()`, constructs a `TradeEvent`, and puts it onto `_event_queue` (bounded at 50,000 items).
3. The `process_feed()` coroutine in `main.py` pulls `TradeEvent` from `feed.stream()`, calls each indicator serially (`absorption.on_trade`, `delta.on_trade`, `programs.on_trade`, `vpin.on_trade`), and calls `await event_bus.publish(event)` to dispatch to all subscribers.
4. Telegram fan-out runs through closures registered with `event_bus.subscribe`: large trades, programs, absorption, spoof/stack/pull, VPIN alerts, signal updates. Each closure formats and calls the matching `bot.broadcast_*` helper.
5. Concurrently, `signal_generation_loop()` polls every 60 seconds and asks `SignalLoopPolicy.evaluate()` whether the current killzone is eligible. When it is, the loop calls `orchestrator.generate_signal(active_instrument)` which assembles a `ContextEngine` snapshot and invokes the macro+micro AI pipeline. Successful results are persisted via `save_signal()` and broadcast via `bot.broadcast_signal()`.

**Design Decision:** The `OrderBook` instance is constructed in `main.py` and passed explicitly into both `NatsFeed` (so the `MBOHandler` can update it from raw bridge data) and the indicator layer (so `LiquidityHeatmap` and `LiquidityMarker` read the same object). This shared-reference pattern was chosen over event-driven book reconstruction because it avoids double-processing MBO events — the book is a mutable projection, not a derived event stream.

**Assumptions:** All MBO events arrive in exchange-timestamp order from Rithmic. Out-of-order MBO events (which can occur during reconnects) are not explicitly sorted; indicators will see the data in arrival order.

**Warnings & Constraints:** The `_event_queue` in `NatsFeed` is bounded (`maxsize=50_000`) and uses `put_nowait()`. On queue full, ticks are silently dropped. There is no back-pressure signal to the bridge. Under sustained high-throughput conditions, this is the first place where data loss occurs.

**Scalability:** At 10× volume the `_event_queue` bound becomes critical — at 10× GC tick rates during a liquidity event, the queue can fill within seconds if any indicator stalls. The Telegram fan-out is rate-limited by Telegram itself (~30 msg/min per group); the snapshot loops are designed around that constraint via cadence-gated `_snapshot_due` checks rather than per-event sends.

---

## 1.3 The Startup Sequence — Walking Through `main.py`

`main.py` is the wiring harness for the entire application. There are no frameworks managing dependency injection; every component is constructed in order, with explicit dependency passing. The `main()` coroutine is a 15-stage sequential initialisation, and understanding the ordering is essential before attempting to add new components.

Here is the sequence with rationale for each stage's position:

| Stage | What happens | Why here |
|-------|-------------|----------|
| **1 — Logging** | `setup_logging()` called first, before any imports that might log | Ensures all subsequent startup logs are captured in the correct format |
| **2 — Config** | `load_config()`, `load_ai_config()`, `load_telegram_config()`, `load_options_config()` | All configs are loaded as Pydantic `BaseSettings` objects. Must precede all components that read environment variables |
| **3 — Database** | `init_postgres()` attempted (non-fatal), then `init_sqlite()` + table creation | PostgreSQL failure is treated as a warning, not a fatal error; SQLite is the primary options/briefs store |
| **4 — EventBus** | `EventBus()` instantiated | Must exist before any subscriber is constructed |
| **4b — Shared OrderBook** | `OrderBook()` constructed and held in `main()` scope | Same instance is later passed into `NatsFeed` (so `MBOHandler` shares the book) and read by `LiquidityHeatmap`, `LiquidityMarker`, and `AbsorptionDetector` |
| **5 — Feed** | `SyntheticFeed`, `ReplayFeed`, or `NatsFeed` constructed based on `settings.feed_mode` | Feed must exist before `ActiveInstrumentProvider` (stage 5b) and before indicators that subscribe to `OrderBookEvent` are wired |
| **5b — Instrument provider** | `ActiveInstrumentProvider.from_env()` resolves the active GC contract | Instrument string is needed by multiple indicators and the options engine |
| **6 — Indicators** | `AbsorptionDetector`, `DeltaTracker`, `DetectionManager`, `LiquidityMarker`, `LiquidityHeatmap`, `VPINCalculator` | All take `event_bus` as constructor argument; they subscribe internally and begin buffering on first event |
| **6b — Killzone scheduler** | `KillzoneScheduler()` | `OptionsEngine` depends on it; must precede stage 7 |
| **7 — Options** | `initialize_options_feed()`, `OptionsEngine`, `UOADetector`, `UOASignalProvider`, `ADVFetcher`, `UOASnapshotAdapter` (when feed is streaming) | Options feed creation degrades gracefully — `OptionsAuthConfigError` and other failures are caught upstream and the engine runs with `feed=None` |
| **8 — Calendar** | `EconomicCalendar()` | Calendar feeds into `ContextEngine`; constructed before AI stage |
| **10 — AI engine** | `ProviderManager`, `ContextEngine`, `PromptBuilder`, `AIOrchestrator` | All analysis components must exist first so `ContextEngine` can hold references to them |
| **11 — Telegram bot** | `BookSmartBot` | Needs `orchestrator` and `killzone_scheduler`; carries every thread ID + runtime-mutable input default. See Section 28 |
| **11b — Monitoring** | `MonitoringService` wrapping `MetricsRegistry` | Needs `bot`, `feed`, and `orchestrator` — hence last in the dependency chain |
| **12 — Scheduler & jobs** | `Scheduler` registered with cron jobs (`calendar_daily`, `weekly_macro_schedule`, `breaking_news_dst/std`, `uoa_eod_dst/std`, `vpin_reset_dst/std`, `delta_reset_dst/std`, `weekly_brief_dst/std`, `pre_killzone_brief_rebuild`); options polling cron only when feed is non-streaming | Jobs reference `options`, `calendar`, `orchestrator`, `vpin`, `delta`, `uoa_detector` — all must exist. See Section 33 |
| **12b — Pre-killzone brief schedule** | `rebuild_pre_killzone_brief_jobs(scheduler, generate_pre_killzone_brief)` registers per-killzone date jobs for the next 24 hours, lead 180s | Replaces the old polling loop. Re-runs at startup and daily at 00:01 UTC via `pre_killzone_brief_rebuild` |
| **13 — Event subscriptions** | `event_bus.subscribe()` calls for `SignalUpdated`, `ProgramDetectionEvent`, `HedgingPressureUpdate`, `VPINAlert`, `TradeEvent`, `LiquidityDynamicsEvent`, `AbsorptionEvent`, `VPINUpdate` | These are the Telegram fan-out closures over `bot` plus the VPIN persistence sink. See Section 28 |
| **13b/13c — Long-running coroutines** | `killzone_monitor()`, `liquidity_snapshot_loop()`, `vpin_snapshot_loop()`, `delta_snapshot_loop()`, `hedging_snapshot_loop()`, `signal_generation_loop()`, `manual_brief_trigger_loop()` defined as closures | Wrapped in `asyncio.Task` at stage 15 |
| **14 — Start everything** | `feed.connect()`, `feed.subscribe()`, `options_feed.connect()` + optional `subscribe_chain()`, `calendar.daily_refresh()`, `bot.start()`, `publish_weekly_macro_schedule()`, `monitoring.start()`, `schedule_pre_killzone_briefs()`, `scheduler.start()`, `uoa_signal_provider.start()` | All components constructed; now accepting live data and emitting Telegram traffic |
| **15 — Main loop** | `asyncio.create_task()` for `process_feed()`, `killzone_monitor()`, the four snapshot loops (liquidity/vpin/delta/hedging), `signal_generation_loop()`, `monitoring.run_loop()`, optional `manual_brief_trigger_loop()`, optional `options.run_stream()` | Tasks run concurrently; `shutdown_event.wait()` blocks until SIGINT/SIGTERM |

**Design Decision:** Deferred `.start()` calls (components are constructed before they open sockets or subscribe to events) were chosen over constructing-and-starting in one step. This prevents a race where a component starts receiving events before its dependencies are ready. For example, `BookSmartBot` is constructed at stage 11 but does not call `application.start_polling()` until stage 14 — by then every snapshot loop and the AI orchestrator are wired up, so the very first inbound thread message has somewhere to land.

**Assumptions:** The startup sequence assumes that all environment variables are available at process launch via `.env`. There is no runtime re-configuration — if `FEED_MODE` changes, a process restart is required.

**Warnings & Constraints:** The `on_uoa_alert` closure at stage 7 references `bot`, which is not constructed until stage 11. This is safe at runtime because the closure is only *called* after stage 11, but it is a silent forward-reference that will raise `UnboundLocalError` if the ordering is ever changed carelessly. Watch this if adding new closures that capture late-constructed objects.

**Scalability:** The startup sequence is inherently serial and takes O(seconds) — this is acceptable for a long-running service. Adding more indicators or providers increases startup time linearly but does not affect steady-state throughput.

---

## 1.4 Asynchronous Architecture Rationale (asyncio Event Loop, Task Topology)

BookSmart runs on a single `asyncio` event loop, started by `asyncio.run(main())` inside the `run()` entry point. There are no threads, no `ProcessPoolExecutor` calls, and no `concurrent.futures` anywhere in the core pipeline. This is a deliberate constraint.

**The Task Topology**

At steady state, eight to ten concurrent `asyncio.Task` objects are running on the event loop:

| Task | Coroutine | Role |
|------|-----------|------|
| `feed_task` | `process_feed()` | Drives `feed.stream()` — the main data ingestion loop |
| `kz_monitor_task` | `killzone_monitor()` | Polls `KillzoneScheduler` every 10 seconds; emits `KillzoneActivated` / `KillzoneDeactivated` events; calls `context_engine.on_session_change` on session boundaries |
| `liquidity_task` | `liquidity_snapshot_loop()` | Fan-out to Liquidity (1037) + Key Levels (2350) threads; cadence 5min in killzone, 30min outside |
| `vpin_task` | `vpin_snapshot_loop()` | Fan-out to VPIN (1035); cadence 10min in killzone, 30min outside |
| `delta_task` | `delta_snapshot_loop()` | Fan-out to Delta (1041); cadence 5min in killzone, 30min outside |
| `hedging_task` | `hedging_snapshot_loop()` | Fan-out to Hedging (1046); cadence 10min in killzone, 60min outside |
| `signal_task` | `signal_generation_loop()` | 60-second polling loop; calls `SignalLoopPolicy.evaluate()` and dispatches to `orchestrator.generate_signal()` when the current killzone is eligible |
| `monitoring_task` | `monitoring.run_loop()` | Periodic health checks and heartbeat to the Monitoring thread |
| `manual_brief_task` *(conditional)* | `manual_brief_trigger_loop()` | Polls a runtime-trigger file (default `{DATA_ROOT}/runtime_triggers/brief_now.txt`) every 2 seconds; on detection, generates and broadcasts a manual market brief. Disabled by `MANUAL_BRIEF_TRIGGER_ENABLED=false` |
| `options_stream_task` *(conditional)* | `options.run_stream()` | Only active when a streaming options feed is configured (e.g., `NatsOptionsFeed`); consumes streaming options snapshots |

The main coroutine then awaits `shutdown_event.wait()`, yielding control to the event loop. All other work happens inside the tasks above plus three external callback surfaces: NATS subscription callbacks (`NatsFeed._on_tick_message()`), Telegram update handlers (`BookSmartBot._handle_thread_input()`, registered with `python-telegram-bot`'s long-poll updater), and APScheduler job invocations (registered in stage 12).

**Why asyncio and not threading?**

The primary workload is I/O-bound: NATS messages arrive, are decoded, and are forwarded to downstream coroutines. The indicators themselves are CPU-light — they maintain rolling buffers and compute simple statistics. The AI calls (the only genuinely latency-heavy operations) are network I/O to external APIs and use `await` correctly. `asyncio` gives cooperative multitasking at near-zero overhead for this workload profile.

A threading model would introduce lock contention on the shared `OrderBook` and the `EventBus`'s `_subscribers` dict — both currently lock-free because they are only accessed from coroutines on the same event loop thread. With asyncio, the global interpreter lock (GIL) is not a meaningful concern because the hot path never runs two computationally intensive Python frames simultaneously.

**The `EventBus.publish()` execution model**

When `await event_bus.publish(event)` is called, the bus iterates its subscriber list and either calls sync handlers directly (blocking, but expected to be fast) or creates an `asyncio.Task` for each async handler. It then `await`s each task sequentially in a second `for` loop. This means subscribers execute one after another — not truly concurrently — even though they are wrapped in tasks.

The implication: if a slow subscriber (e.g., a Telegram broadcast that hits a transient API latency spike) blocks for hundreds of milliseconds, it delays the next subscriber in the chain. The current ordering is incidental (order of `subscribe()` calls), not priority-based.

**Design Decision:** `asyncio.create_task()` + sequential `await` was chosen over `asyncio.gather()` for subscribers to preserve error isolation — one failing subscriber does not cancel the others. If `gather(return_exceptions=True)` were used, all subscribers would run concurrently, improving throughput at the cost of harder-to-attribute exceptions.

**Assumptions:** All `EventBus` interactions happen from within the same event loop. The `publish_sync()` method exists for the edge case where a sync context needs to fire an event (`_on_reconnected` in `NatsFeed` uses it), and it explicitly checks for a running loop. Calling `publish_sync()` from a different thread would silently drop the event if no loop is running in that thread.

**Warnings & Constraints:** `asyncio.sleep(0)` (yield-to-event-loop) is not explicitly called in `process_feed()`. If a batch of events is processed without any `await` that yields (e.g., a batch of synchronous indicator calls), the event loop can be held for several milliseconds. At high tick rates, this degrades the responsiveness of the snapshot-loop tasks and the Telegram bot's inbound polling.

**Scalability:** At 10× volume, the single-loop model becomes the binding constraint. The most impactful optimisation would be to make `EventBus.publish()` use `asyncio.gather()` for subscriber tasks and to move CPU-bound indicator computations (delta rolling windows, VPIN bucket filling) to a `ProcessPoolExecutor`, deserialising results back into the event loop via `loop.run_in_executor()`.

---

## 1.5 Delivery Model — Telegram-First Runtime

BookSmart's runtime delivers exclusively over Telegram. There is no REST API, no GraphQL endpoint, and — in the default configuration — no live WebSocket server. Every output channel terminates in a Telegram supergroup topic thread; see Section 28 for the full thread layout, broadcast methods, and runtime-mutable inputs.

**Telegram as the operator interface.** Three of the fourteen threads (Large Trades, Liquidity, Key Levels) accept inbound plain-text messages that mutate runtime filters — the operator can change `large_trade_min_size`, the liquidity bucket width, or the key-levels top-N from a phone without restarting BookSmart. This makes the supergroup both an output sink and a control plane.

**Why no dashboard?** The original architecture included a React dashboard backed by a `WebSocketServer` on port 8765. The runtime moved to Telegram-first because (a) the dashboard required a human to be at a screen, while Telegram pushes notifications to phones during overnight sessions, (b) Telegram's natural archival model gave a free audit log of every signal and brief without building a separate persistence layer, and (c) the supergroup's per-topic threads provided a built-in segmentation model that closely matched the indicator taxonomy. The `WebSocketServer` code at `src/booksmart/websocket/server.py` is preserved but not started — see Section 22 for its (currently dormant) protocol contract.

**Brief on-demand triggers.** Manual brief generation is exposed via a file-based trigger at `{DATA_ROOT}/runtime_triggers/brief_now.txt`. When the file exists, `manual_brief_trigger_loop()` reads its contents (used as the trigger reason, max 160 chars), generates a brief through the same `generate_market_brief()` path used by pre-killzone scheduling, and broadcasts to the Briefs thread. This file-based interface is intentionally crude — it can be triggered from any shell, cron job, or external automation without authenticating to a Telegram bot.

**Design Decision:** Telegram-only was chosen because the operator needs alert delivery on the move, not a desk-bound dashboard. The cost is that ad-hoc data exploration (drilling into a specific signal's reasoning, scrubbing through historical liquidity heatmaps) is not currently supported — those queries land in SQLite via `briefs/repository.py` and `signals/repository.py` and are inspected with raw SQL today.

**Assumptions:** The operator has Telegram installed and is a member of the supergroup. The `TELEGRAM_BOT_TOKEN` is present at startup; without it, the bot logs `"Telegram bot token not set — bot disabled"` and the rest of the system continues running silently — useful for local development but a silent failure in production. Watch for that log line as a startup health signal.

**Warnings & Constraints:** The supergroup is a privileged operations surface — anyone with write access to the runtime-mutable threads (Large Trades, Liquidity, Key Levels) can change filter thresholds. There is no per-user authorization; gate membership tightly. Telegram itself rate-limits bots to roughly 30 messages/minute per group; the snapshot-loop cadences (5–60 minute intervals) are well below this ceiling, but `broadcast_*` calls do not retry on send failure — a dropped message stays dropped.

**Scalability:** Telegram is rate-limited per group, not per topic thread, so adding more threads does not increase the available throughput. If sustained drops are observed, the right fix is a per-thread `asyncio.Queue` with a single drain task that respects rate limits — not currently implemented.

---

## 1.6 Feed Mode Strategy (SYNTHETIC → REPLAY → NATS progression)

One of BookSmart's most practically useful design decisions is its three-stage feed mode ladder. The `FeedMode` enum in `config.py` defines `SYNTHETIC`, `REPLAY`, and `NATS`. The active mode is set via `FEED_MODE` in `.env` and controls which concrete implementation of `BaseFeed` is instantiated in `main.py`.

All three feed modes implement the same abstract interface — `BaseFeed` in `src/booksmart/feeds/base.py` — which defines `connect()`, `disconnect()`, `subscribe()`, `unsubscribe()`, `stream()`, `is_connected()`, and `get_status()`. The rest of the system, from `process_feed()` to the monitoring watchdog, depends only on this interface. No indicator, no AI component, and no scheduler has a direct import from any feed implementation.

**SYNTHETIC — Zero-dependency development**

`SyntheticFeed` in `src/booksmart/feeds/simulator/synthetic_feed.py` generates realistic GC futures data in-process: a random-walk price around a `base_price` of 2350.0 with configurable `volatility`, `trade_frequency` (default 5 trades/second), and `absorption_probability` (default 2% per second). It synthesises `TradeEvent`, `BBOEvent`, and `OrderBookEvent` — all three types — so every indicator in the analysis layer operates on correctly typed inputs. `SyntheticConfig.instrument` defaults to `GCM5:COMEX`, which means the instrument string matches production format.

This mode requires no external process, no credentials, and no network. It is the recommended starting point during initial setup (the README's first-run checklist explicitly sets `FEED_MODE=synthetic` before attempting Rithmic credentials).

**REPLAY — Deterministic regression testing**

`ReplayFeed` in `src/booksmart/feeds/simulator/replay_feed.py` reads a JSONL recording (produced during live sessions under `killzone` or `full` recording modes) and replays events at a configurable `speed` multiplier. At `speed=0`, events are emitted as fast as the event loop allows (useful for batch analysis). At `speed=1.0`, events are emitted at real-time cadence. At `speed=10`, a one-hour killzone session replays in 6 minutes.

The `replay_loop=True` option causes the feed to restart from the beginning of the recording file on EOF, which is useful for sustained integration testing without a live connection.

**NATS — Production via the C# bridge sidecar**

In production (`docker-compose.yml` sets `FEED_MODE: nats`), data flows from Rithmic through the `rithmic-bridge` Docker service — a C# process that authenticates with Rithmic's proprietary protocol, subscribes to GC MBO/MBP/trade feeds, and republishes normalised ticks to NATS on subjects following the pattern `rithmic.{type}.{symbol}.{exchange}`.

`NatsFeed` in `src/booksmart/feeds/nats_feed.py` subscribes to these subjects and deserialises the MessagePack-encoded `NormalizedTick` arrays. The array format matches C#'s `[MessagePackObject]` with `[Key(N)]` integer attributes — the Python side indexes by integer position with bounds-checked access (`_g(key, default)`). After deserialisation, ticks are placed onto `_event_queue` (capacity 50,000) and yielded by `stream()`.

The bridge communicates its own health via `rithmic.status` (JSON), which `NatsFeed._on_status_message()` tracks. `is_connected()` requires both a live NATS TCP connection *and* a fresh bridge status message within `NatsFeedConfig.status_timeout` (default 30 seconds). This dual health check prevents the system from silently processing stale data if the bridge crashes while NATS remains up.

When the NATS connection drops and reconnects, `NatsFeed._on_reconnected()` sets `_warm_up_until` to 60 seconds in the future and fires a `FeedReconnected` event on the `EventBus`. Indicators that track rolling state (e.g., VPIN buckets) can subscribe to this event and reset their accumulators to avoid contaminating post-reconnect data with a mix of pre- and post-gap ticks.

The `NatsFeed` also exposes a `nats_client` property so `NatsOptionsFeed` can share the same underlying NATS TCP connection. This connection sharing is explicitly handled in `main.py` (stage 14): if `settings.feed_mode == FeedMode.NATS` and the options feed is a `NatsOptionsFeed`, the market data feed's `_nc` client is injected into the options feed's `_shared_nc` attribute before `options_feed.connect()` is called.

**Design Decision:** The three-mode ladder was chosen over a "always connect to Rithmic" model because Rithmic account approval can take days to weeks, and the C# bridge adds a non-trivial setup surface area (Docker build, credentials, gateway configuration). By making `SyntheticFeed` a fully capable substitute, a new developer can validate the entire indicator and AI pipeline before touching any Rithmic configuration. This also means CI test runs can exercise `process_feed()` with `SyntheticFeed` without requiring real market data.

**Assumptions:** REPLAY mode assumes that recorded JSONL files preserve the original `exchange_timestamp` values so that killzone-boundary detection (`KillzoneScheduler`) produces the same results during replay as during the live session. NATS mode assumes the `rithmic-bridge` container is reachable at `NATS_URL` (defaulting to `nats://nats:4222` in Docker). The Python process does not start the bridge — it must be independently healthy before `NatsFeed.subscribe()` sends the `rithmic.command` subscription directive.

**Warnings & Constraints:** In NATS mode, subscribing to `rithmic.command` is fire-and-forget — the bridge consumes the JSON subscribe command asynchronously. If the bridge is not yet connected to Rithmic when the command arrives (e.g., it is still in its own startup authentication sequence), the subscription may be silently lost. The bridge's own reconnect logic is expected to re-subscribe, but this is a coordination gap between two independently restarting processes.

**Scalability:** SYNTHETIC mode is limited by the `trade_frequency` parameter — it is a single-threaded generator that produces events at a controlled rate by design. REPLAY mode can saturate the event loop at `speed=0` — this is the one scenario where the indicator pipeline processes events as fast as Python can run them, making it the closest thing BookSmart has to a load test. NATS mode handles 10× tick volume without structural changes, subject to the `_event_queue` capacity discussed in section 1.2.

---

*Next: Section 2 — Core Types and the EventBus Contract*
