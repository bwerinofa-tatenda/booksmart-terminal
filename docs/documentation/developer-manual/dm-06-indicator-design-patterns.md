# Section 6 — Indicator Design Patterns

Indicators in BookSmart are not passive calculators you call on demand. They are stateful, event-driven components that subscribe to a live data stream, accumulate rolling state, and publish higher-level events back into the same bus. If you understand that one sentence, the rest of this section is detail.

---

## 6.1 Event-Driven Indicator Architecture

### How It Works

Every raw market event — a trade print, a book update, or a BBO tick — is modelled as a plain Python dataclass in `src/booksmart/core/types.py`. Three event types form the core feed:

- **`TradeEvent`** — a single executed trade with `price`, `volume`, `side` (`Side.BUY` / `Side.SELL`), `exchange_timestamp`, and `instrument`.
- **`OrderBookEvent`** — an individual MBO (market-by-order) update carrying `order_id`, `action` (`ADD` / `MODIFY` / `DELETE`), `side`, `price`, and `size`.
- **`BBOEvent`** — the current best bid/offer snapshot: `bid`, `bid_size`, `ask`, `ask_size`.

All three are funnelled into indicators via `src/booksmart/core/event_bus.py`. The `EventBus` class is a lightweight in-process pub/sub router backed by a `defaultdict(list)` of handlers keyed on the Python type of the event. Registration is a one-liner:

```python
bus.subscribe(TradeEvent, my_handler)
```

Publishing is equally direct:

```python
await bus.publish(TradeEvent(...))   # async — awaits all async handlers
bus.publish_sync(TradeEvent(...))    # fire-and-forget via loop.create_task()
```

When `publish()` is called, it iterates the handler list for that exact type, creates `asyncio.Task` objects for coroutine handlers, and calls sync handlers inline. It does **not** use `asyncio.gather()` — tasks are created and then awaited sequentially in a second loop. This means a slow handler blocks the handlers that come after it in the registration order.

In `src/booksmart/main.py`, the wiring happens in `process_feed()` (around line 696). The main loop reads from `feed.stream()` and dispatches manually:

```python
if isinstance(event, TradeEvent):
    await event_bus.publish(event)
    await absorption.on_trade(event)
    await delta.on_trade(event)
    programs.on_trade(event)
    await vpin.on_trade(event)

elif isinstance(event, BBOEvent):
    order_book.update_bbo(event)
    programs.on_bbo_update(event.bid, event.bid_size, event.ask, event.ask_size)

elif isinstance(event, OrderBookEvent):
    order_book.process_mbo_event(event)
    heatmap.on_mbo_event(event, order_book)
    liquidity.on_book_update(order_book)
    heatmap.on_book_update(order_book)
```

Notice that `TradeEvent` is both published onto the bus (so downstream subscribers like WebSocket clients can observe it) **and** called directly on each indicator. This is a deliberate bypass: direct calls have no dispatch overhead, predictable ordering, and make the call graph readable in one place. The event bus is for cross-cutting concerns — Telegram delivery, AI orchestration, WebSocket broadcast — not for indicator-to-indicator plumbing.

Indicator output events (`AbsorptionEvent`, `DeltaUpdate`, `ProgramDetectionEvent`, `VPINUpdate`, etc.) are published back onto the bus using `publish_sync()` from inside the indicator's own methods, because those methods are called from async context but the indicator doesn't hold a reference to the running loop directly.

### Design Decision

The two-track approach (direct method calls for indicators, event bus for consumers) was chosen over a fully bus-driven design for one reason: **latency predictability**. A purely reactive system where `AbsorptionDetector` subscribes to `TradeEvent` adds an `asyncio.create_task()` round-trip per trade. At typical GC tape speeds that is negligible, but it makes profiling harder and stack traces ambiguous. Direct calls keep the hot path synchronous in intent. The bus is used where decoupling genuinely matters — nothing in `main.py` should need to import `TelegramBot`.

Alternatives considered and rejected:
- **Full bus routing for indicators**: Adds task-creation overhead and non-deterministic handler ordering.
- **Separate asyncio queues per indicator**: More isolation but higher complexity for no measurable gain at current data rates.
- **Shared-memory ring buffer**: Overkill; Python's GIL and asyncio's single-threaded model make this unnecessary for single-instrument operation.

### Assumptions

- The feed emits events in exchange-timestamp order. `DeltaTracker._flush_second()` determines bucket boundaries by comparing `int(trade.exchange_timestamp.timestamp())` — out-of-order trades from NATS replay will corrupt the rolling buckets silently.
- Only one instrument is active at a time. `DeltaTracker` hardcodes `instrument="GC"` in `_emit_delta_update()`. `AbsorptionDetector` reads it from the incoming `TradeEvent.instrument` field, so it is portable — but it is never instantiated with per-instrument isolation.
- All handlers registered on the bus are well-behaved (no infinite loops, no blocking I/O). The bus has no timeout mechanism per handler.

### Warnings & Constraints

- **Exception swallowing**: `EventBus.publish()` wraps each handler in a `try/except` and logs at `EXCEPTION` level but does not re-raise. A handler that throws will be silently absorbed — always check logs if an indicator appears to stop producing output.
- **`publish_sync()` drops events without a running loop**: If called from a thread or during shutdown before the loop is running, the event is silently discarded with a `WARNING` log. There is no queue fallback.
- **Handler ordering is insertion order**: `subscribe()` appends to a list. The order handlers fire in is the order they were registered. If two subscribers need a specific sequence, the registration order in `main.py` is load-bearing.

### Scalability

At 10× trade volume (e.g., switching from GC to ES in a fast tape), each `TradeEvent` triggers four direct awaits plus the bus publish. The bottleneck is not the bus itself — it is the `np.mean()` and `np.std()` calls inside `AbsorptionDetector._check_detection()` when the `_volume_history` deque has 600 entries. Those run on every trade in AUTO mode. At ES speeds (thousands of trades per minute) this could accumulate measurable latency. The `DeltaTracker` avoids NumPy entirely, operating on integer sums over `deque` structures, and will scale more cleanly.

---

## 6.2 Separation of Config, Logic, and State

### How It Works

Every indicator module follows a consistent three-file layout:

| File | Responsibility |
|---|---|
| `config.py` | Dataclass of tunable parameters with instrument-specific class methods |
| `detector.py` / `tracker.py` / `calculator.py` | Algorithm, state, and event emission |
| *(implied)* `__init__.py` | Public re-exports |

**Config layer** (`AbsorptionConfig`, `DeltaConfig`, `BuySellConfig`) are frozen-style `@dataclass` instances that carry only plain scalars. They have no methods beyond `__init__` and named constructors. The named constructors — `for_gold()`, `for_es()`, `for_nq()` — encode the instrument-specific knowledge that would otherwise be buried in magic numbers:

```python
# src/booksmart/indicators/absorption/config.py
@classmethod
def for_gold(cls) -> "AbsorptionConfig":
    return cls(min_size=75, time_period_ms=12000, tick_size=0.10)

@classmethod
def for_es(cls) -> "AbsorptionConfig":
    return cls(min_size=250, time_period_ms=10000, tick_size=0.25)
```

`DeltaConfig` goes further, encoding per-timeframe minimum volumes and cross-timeframe alignment weights as dicts:

```python
# src/booksmart/indicators/delta/config.py
alignment_weights: dict[str, float] = field(default_factory=lambda: {
    "4h": 3.0,
    "1h": 2.0,
    "30m": 1.5,
    "15m": 1.0,
    "10m": 0.85,
    "5m": 0.75,
})
```

The 4h timeframe carries 4× the weight of 5m in the alignment score. This is a deliberate institutional-bias weighting — longer frames have more informational content about order flow programs.

**Logic and state layer** keeps all mutable runtime data inside private attributes on the indicator class. `AbsorptionDetector` holds:

- `_accumulators: dict[float, _PriceLevelAccumulator]` — per-price-level rolling accumulation
- `_volume_history: deque[float]` — 600-entry rolling window for adaptive threshold computation
- `_recent_events: deque[AbsorptionEvent]` — last 100 detections for the context engine

`DeltaTracker` holds:
- `_states: dict[str, _TimeframeState]` — one state object per timeframe, each containing a `deque` of `_SecondBucket` objects
- `_current_bucket: _SecondBucket` — the in-flight, not-yet-flushed current second
- `_session_cvd`, `_session_buy_volume`, `_session_sell_volume` — session-level accumulators reset by `reset_session()`

Private dataclasses (`_PriceLevelAccumulator`, `_SecondBucket`, `_TimeframeState`) carry the fine-grained state that the main indicator class coordinates. They are prefixed with `_` to signal they are implementation details, not part of any public contract.

**The boundary between config and state is strict**: nothing in `AbsorptionConfig` changes at runtime. If you find yourself wanting to write to a config field during processing, that value belongs in the indicator's `__init__`-initialized state instead.

### Design Decision

Separating config from logic makes indicators testable in isolation. You can construct `AbsorptionDetector(mock_bus, AbsorptionConfig(min_size=10))` in a unit test without touching the live feed. The named constructors (`for_gold()`, `for_es()`) make instrument onboarding a one-line change in `main.py` rather than a grep across hardcoded numbers.

The private-dataclass pattern for intermediate state (`_PriceLevelAccumulator`, `_SecondBucket`) was chosen over bare tuples or dicts because it gives named attribute access, a `@property` layer for derived values (e.g., `_SecondBucket.delta`, `_TimeframeState.imbalance`), and a clear place to add validation later.

Alternatives rejected:
- **Single God class with config fields**: Every test would need to set dozens of attributes. Refactoring one indicator would risk breaking another.
- **YAML/TOML config files at runtime**: Adds a file I/O dependency and a reload mechanism for something that legitimately varies per instrument, not per deployment environment.
- **Pydantic models for config**: Pydantic adds validation and serialization that these configs don't need. The `@dataclass` is sufficient and has zero import overhead.

### Assumptions

- Config is set once at startup and treated as immutable. `AbsorptionDetector.__init__` does `self.config = config or AbsorptionConfig()` — there is no setter, no reload path.
- The caller is responsible for selecting the right named constructor. `main.py` currently passes `AbsorptionDetector(event_bus)` with no explicit config, defaulting to `AbsorptionConfig()` which uses gold defaults. This is correct for the current single-instrument deployment but would be wrong for ES without an explicit `AbsorptionConfig.for_es()`.
- `_TimeframeState.buckets` uses `deque(maxlen=14400)` (4h in seconds) as a construction default but is immediately replaced by `deque(maxlen=seconds)` in `DeltaTracker.__init__`. The field default is effectively dead code — a subtle trap if you instantiate `_TimeframeState` directly outside of `DeltaTracker`.

### Warnings & Constraints

- **Config defaults are GC-biased**: `AbsorptionConfig()` with no arguments gives `min_size=75` and `tick_size=0.10`. Deploying against ES without `AbsorptionConfig.for_es()` will produce an extremely noisy signal — ES's tick size is 0.25 and its book is 3× deeper. There is no runtime warning for this mismatch.
- **`_volume_history` deque saturation**: `AbsorptionDetector` won't enter AUTO mode until at least 60 entries exist in `_volume_history`. On a quiet tape (holiday sessions, pre-open) this could take minutes. During that window, only MANUAL mode fires.
- **Session CVD leaks across sessions if `reset_session()` is not called**: `DeltaTracker.reset_session()` must be called at the CME 23:00 UTC boundary. That call is the responsibility of the caller in `main.py` — there is no internal timer.
- **`_accumulators` growth is unbounded between cleanup cycles**: `AbsorptionDetector._cleanup()` runs every 5 seconds and removes accumulators whose `last_trade_time` is older than `time_period_ms * 2`. On a wide-ranging tape with many distinct price levels (e.g., a 100-tick range move), the accumulator dict can grow to several hundred entries between cleanup cycles.

### Scalability

`DeltaTracker`'s six `_TimeframeState` objects each hold a `deque(maxlen=window_seconds)`. At 10× data volume, the deques still cap at their configured sizes — the memory footprint is bounded. However, `_emit_delta_update()` iterates all six states on every second boundary to build the `DeltaUpdate` payload and calls `_compute_alignment()`. At 10× trade frequency this still only fires once per second (the flush is second-gated), so the scaling concern is on the trade path, not the emit path.

`AbsorptionDetector` does scale linearly with the number of distinct price levels active in the time window. ES in a trending move can produce 50+ active price levels simultaneously — the `_accumulators` dict will be proportionally larger, and the per-trade `_check_detection()` call does a dict lookup plus two NumPy calls.

---

## 6.3 Indicator Warm-Up — Why Signals Are Suppressed Immediately After Startup

### How It Works

There are two distinct warm-up layers in BookSmart, operating at different levels:

**Layer 1 — Feed-level warm-up** (`NatsFeed`, `src/booksmart/feeds/nats_feed.py`):

`NatsFeed` tracks a `_warm_up_until: datetime | None` timestamp. On reconnect, `_on_reconnected()` sets it to `now + config.warm_up_seconds` (default: 60 seconds) and publishes a `FeedReconnected` event:

```python
# nats_feed.py ~line 312
self._warm_up_until = datetime.now(timezone.utc) + timedelta(
    seconds=self.config.warm_up_seconds
)
await self.event_bus.publish(
    FeedReconnected(warm_up_until=self._warm_up_until, timestamp=...)
)
```

During this window, `is_warming_up()` returns `True`. Anything that needs to gate on feed health can check this flag. The `FeedReconnected` type carries `warm_up_until: datetime` explicitly, so subscribers (e.g., the WebSocket server or the monitoring service) can display a countdown to clients without re-querying the feed.

**Layer 2 — Indicator-level warm-up** (per-indicator):

Each indicator implements its own guard independently, because each has different statistical requirements before its output is trustworthy.

- **`BuySellConfig.warm_up_seconds = 60`** (`src/booksmart/indicators/buysell_program/config.py`): The `DetectionManager` / detection logic will not emit a `ProgramDetectionEvent` until it has observed at least 60 seconds of OFI data. The OFI z-score computation requires a populated baseline — before that baseline exists, any z-score is meaningless noise.

- **`AbsorptionDetector`** — AUTO mode requires `len(self._volume_history) >= 60` entries before the adaptive threshold (`mean + sd_multiplier * std`) is computed. Below that, only MANUAL mode (fixed threshold) can fire. This is implicit warm-up: no flag, no timer, just a length check on the deque.

- **`VPINCalculator.config.warm_up_buckets = 10`** (`src/booksmart/indicators/vpin/config.py`): VPIN is calculated as the average imbalance across the last N completed volume buckets. With fewer than `warm_up_buckets` completed, `_current_vpin` is set to `0.0` and any `VPINUpdate` published carries that zero. The `VPINAlert` handler in `main.py` gates on `event.vpin < 0.80`, so a zero VPIN during warm-up produces no alert — but it does produce a published `VPINUpdate` event with a misleading `vpin=0.0` value. Consumers need to be aware of this.

- **`DeltaTracker`** — has no explicit warm-up gate. `_compute_bias()` guards against noise by returning `Bias.NEUTRAL` when `state.total_volume < state.min_volume`. For the 4h timeframe, `min_volume = 2000` contracts. On startup the 4h window is empty, so all timeframe biases return `NEUTRAL` and the alignment score is 0.0 — a safe, conservative default.

The relationship between these two layers:

```
Feed reconnects
    └─ NatsFeed sets _warm_up_until (+60s)
    └─ Publishes FeedReconnected
           └─ Indicators continue receiving events
               └─ Absorption AUTO mode: no signal until _volume_history has 60 entries
               └─ BuySellConfig: no program signal until 60s of OFI baseline
               └─ VPIN: emits 0.0 until 10 buckets complete
               └─ Delta: emits NEUTRAL until min_volume thresholds are met
```

No indicator depends on the feed-level `_warm_up_until` flag directly. The feed warm-up is a courtesy signal for monitoring and the frontend — indicators enforce their own statistical readiness independently.

### Design Decision

Each indicator owns its warm-up guard for the same reason config is separated from logic: an indicator must be testable in isolation. If warm-up were centrally controlled (e.g., a global `is_warmed_up` flag gating all `publish_sync()` calls), you could not unit-test an indicator's detection logic without also simulating the warm-up lifecycle. Independent guards mean each indicator's test suite can fast-forward through warm-up by populating its internal state directly.

The implicit approach used by `AbsorptionDetector` (length check on `_volume_history`) and `DeltaTracker` (volume threshold returning `NEUTRAL`) was preferred over an explicit `self._is_warmed_up: bool` flag because the statistical condition *is* the guard. There is no separate "warm-up mode" that needs to be tracked — the data structures either have enough observations or they don't.

Alternatives rejected:
- **Global warm-up gate in `EventBus.publish()`**: Would prevent any indicator output during warm-up, including harmless informational events. Too blunt.
- **Time-based global gate in `main.py`**: Any hardcoded wall-clock delay is wrong on a replay feed (where time advances at `N×` speed) and would need special-casing.
- **Discard events during warm-up at the feed level**: Indicators that use MANUAL mode (fixed threshold) or `NEUTRAL` defaults are already safe to receive data immediately — discarding events would delay `_volume_history` accumulation, extending warm-up unnecessarily.

### Assumptions

- The feed delivers a reasonably representative sample of market activity during the warm-up window. If startup happens during pre-open (very thin tape), `_volume_history` may still be sparse after 60 seconds, keeping `AbsorptionDetector` in MANUAL-only mode well beyond the nominal warm-up period.
- `FeedReconnected.warm_up_until` is informational only. No indicator checks it. If you add a new indicator that should respect it, you must implement the check yourself.
- `DeltaTracker.reset_session()` is treated as the equivalent of a mini-restart for session CVD. It does not reset the rolling `_states` deques — those continue accumulating. This is intentional: you want accurate 4h delta at 08:30 ET even if the CVD counter restarted at 23:00 UTC. But it means there is no warm-up reset on session boundary for delta timeframes.

### Warnings & Constraints

- **`VPINCalculator` publishes `vpin=0.0` during warm-up**: Any consumer treating a 0.0 VPIN as a valid observation (e.g., logging to a database, charting on the frontend) will record misleading data. The warm-up period is visible in the `buckets_completed` field of `VPINUpdate` — consumers should filter on `buckets_completed >= config.warm_up_buckets` before trusting the value.
- **No warm-up status is surfaced to the WebSocket client**: The frontend receives `DeltaUpdate` events with all biases as `NEUTRAL` and `alignment_score=0.0` during warm-up. Without an explicit flag in the event payload, a client cannot distinguish "genuinely neutral market" from "still warming up." This is a known gap.
- **Replay feeds can exhaust warm-up before real analysis time begins**: At `replay_speed=10.0`, the 60-second feed warm-up elapses in 6 real seconds, but the indicator statistical guards depend on the number of events observed, not wall-clock time. A sparse replay file will still leave `AbsorptionDetector` in MANUAL-only mode regardless of replay speed.
- **`BuySellConfig.warm_up_seconds` is defined in config but the enforcement is in `DetectionManager`**: If you instantiate a different config with `warm_up_seconds=0` for testing, verify that `DetectionManager` actually reads and applies this field — a config value that is declared but not consumed is a silent no-op.

### Scalability

At 10× data volume, warm-up completes faster in wall-clock time (more trades per second fill the statistical baselines sooner), which is the desirable direction. The only concern is that at very high tape speeds, the 60-second `NatsFeedConfig.warm_up_seconds` may become conservative — the indicators are ready well before the feed reports `is_warming_up() == False`. This is a safe failure mode: the system may be conservative for a short period, but it will not emit false signals.

---

*Related sections: Section 4 — Feed Architecture, Section 7 — Adding a New Indicator, Section 9 — AI Context Engine Integration.*
