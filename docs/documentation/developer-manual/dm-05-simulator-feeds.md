# Section 5 — Simulator Feeds

**Part II — Data Feeds**

> **Scope:** This section covers the two feed implementations used when live Rithmic data is unavailable or undesirable: `SyntheticFeed` for generated pseudo-random market data and `ReplayFeed` for deterministic JSONL playback. Both live in `src/booksmart/feeds/simulator/` and satisfy the `BaseFeed` contract identically to `RithmicFeed`, which means you can develop and test the entire indicator pipeline — absorption, delta, program detection, VPIN, liquidity analytics — without ever touching a live connection.

---

## 5.1 SyntheticFeed — Pseudo-Random Market Data Generation for Development

**Source:** `src/booksmart/feeds/simulator/synthetic_feed.py`

### Overview

`SyntheticFeed` is a fully self-contained market data generator. It produces a continuous, plausible stream of `TradeEvent`, `OrderBookEvent`, and `BBOEvent` objects through the standard `BaseFeed.stream()` async generator — no network, no broker account, no credentials required.

The feed is hardcoded to simulate gold futures (`GCM5:COMEX` by default) because that is the instrument all downstream indicators were built against. Configuration is controlled via `SyntheticConfig`, a plain dataclass with sensible defaults:

```python
@dataclass
class SyntheticConfig:
    base_price: float = 2350.0      # Starting mid-price
    tick_size: float = 0.10         # GC tick size
    volatility: float = 0.5         # Price movement per second, in ticks
    trade_frequency: float = 5.0    # Trades yielded per second
    depth_levels: int = 10          # Order book depth (each side)
    orders_per_level: int = 5       # Orders seeded per level at startup
    absorption_probability: float = 0.02  # Per-second chance of burst event
    min_trade_size: int = 1
    max_trade_size: int = 20
    instrument: str = "GCM5:COMEX"
```

Pass a custom `SyntheticConfig` to the constructor if you need faster data, shallower books, or a different base price. Passing nothing gives you a production-like data rate suitable for indicator development.

### Lifecycle

`SyntheticFeed` follows the standard `BaseFeed` lifecycle: `connect()` → `subscribe()` → `stream()` → `disconnect()`.

- **`connect()`** sets `_running = True` and `_connected = True`. There is no I/O; it returns immediately.
- **`subscribe(instruments)`** appends names to `_subscribed_instruments` but has no functional effect on output — the feed ignores the subscription list and always emits for `SyntheticConfig.instrument`. This is intentional simplicity for single-instrument dev work.
- **`stream()`** is the async generator that drives everything. It calls `_seed_order_book()` first, yielding the initial book depth, then enters the main event loop.
- **`disconnect()`** flips `_running = False`, which terminates the `while self._running` loop on the next iteration.
- **`is_connected()`** returns `True` only when both `_connected` and `_running` are set, making it an accurate liveness probe.
- **`get_status()`** returns a dict compatible with the `/status` endpoint, including `current_price`, `trade_count`, and `active_orders` count for real-time introspection during development.

### Event Generation Pipeline

Each iteration of `stream()`'s inner loop does four things in sequence:

**1. Trade generation (`_generate_trade`)**
A `TradeEvent` is created with a random `Side`, a price set to `_ask` for buys and `_bid` for sells, and a size drawn from `[min_trade_size, max_trade_size]`. There is a 10% chance the size jumps to `[max_trade_size, max_trade_size * 3]`, simulating the occasional block print that institutional activity produces. Trade IDs are truncated `uuid4` strings (first 8 characters), which is sufficient for uniqueness within a session.

**2. Price & BBO update (`_update_price` + inline `BBOEvent`)**
After each trade, `_update_price` applies a directional random walk. Buys push price up, sells push it down, with a base probability of 30% that the price moves one tick. That probability rises by 20 percentage points for large trades (volume > 10), adding momentum bias. There is also a flat 5% chance of a 1–3 tick random jump in either direction, injecting noise that prevents indicators from operating on perfectly correlated data. The BBO event is then yielded inline with random bid/ask sizes in `[5, 50]`.

**3. Order book churn (`_generate_ob_churn`)**
Each tick generates 1–3 `OrderBookEvent` messages with action `ADD`, `MODIFY`, or `DELETE`. The selection is weighted: 40% ADD (or always ADD when fewer than 20 orders are active), 30% MODIFY, 30% DELETE. Orders are tracked in `_active_orders` — a plain `dict[str, dict]` keyed by order ID — so MODIFY and DELETE always operate on legitimately existing orders. Order IDs use the deterministic `SYN-{counter}` scheme, making them stable across a single session for debugging.

**4. Absorption events (`_generate_absorption`)**
Absorption is checked once per second (every `trade_frequency` ticks). If `random.random() < absorption_probability` (default 2%), a burst of 5–15 trades fires at a single price level, each with size 10–50, with a 10ms `asyncio.sleep` between them. This simulates the signature footprint that the `AbsorptionDetector` indicator is designed to detect — a large resting order being hit repeatedly at the same price. Without this, the synthetic feed would never exercise the absorption codepath.

### Design Decision

The core decision here was to **generate data rather than mock it**. The rejected alternative was a simple mock that returned hardcoded events — that would have worked for unit tests but fails to exercise the full state space of downstream indicators, particularly those with time-window logic (absorption, VPIN) or running accumulators (delta tracker). The synthetic feed produces stateful, temporally coherent data that actually stresses those systems.

A secondary decision was to **stay single-instrument**. Supporting multiple instruments would have added complexity (per-instrument price state, separate order books) with zero benefit during pre-production development. When you need multi-instrument testing, use `ReplayFeed` with a recorded multi-instrument JSONL file.

The price model deliberately uses a random walk rather than a mean-reverting process (despite the comment in the module docstring mentioning "mean-reversion tendency"). The actual code in `_update_price` applies only directional drift — there is no Ornstein-Uhlenbeck term pulling price back to `base_price`. Over long runs, the price will drift arbitrarily far from its starting point. This is acceptable because the feed is intended for development sessions measured in minutes, not hours.

### Assumptions

- **Single-threaded async context.** `SyntheticFeed` uses `asyncio.sleep` for timing and is not thread-safe. Call it only from within an async event loop.
- **Single instrument.** Only `SyntheticConfig.instrument` receives events, regardless of what you pass to `subscribe()`.
- **Python's `random` module.** The feed does not seed `random` explicitly, so output is non-deterministic across runs. If you need reproducible sequences, call `random.seed(n)` before `connect()` in your test setup.
- **Consumer keeps up.** There is no internal buffering. If your consumer is slow, `asyncio.sleep` delays in `_generate_absorption` will cause the loop iteration to take longer, silently dropping time fidelity.

### Warnings & Constraints

- **Price drift is unbounded.** A long-running session (30+ minutes at default settings) will drift hundreds of ticks from `base_price`. If any downstream indicator hard-codes price bands, it will break. Restart the feed or reduce `volatility` for extended test sessions.
- **`subscribe()` is a no-op gate.** Passing a different instrument string has zero effect. Downstream code that filters events by instrument will receive events for `GCM5:COMEX` even if it subscribed to something else.
- **`_active_orders` grows without a hard cap.** The ADD/MODIFY/DELETE weighting is designed to keep the dict roughly bounded, but pathological random sequences can accumulate thousands of orders in memory. If you're running at `trade_frequency=50.0` or above, monitor `get_status()["active_orders"]`.
- **BBO sizes are synthetic noise.** The `bid_size` and `ask_size` on `BBOEvent` are `random.randint(5, 50)` with no relationship to the order book state. Any indicator that cross-references BBO size against the order book will find the data inconsistent.
- **Absorption timestamps are imprecise.** All trades in a `_generate_absorption` burst share the same `now` timestamp captured at the start of the iteration, with only the `asyncio.sleep(0.01)` interval between them. The `AbsorptionDetector`'s time-window logic will see these as near-simultaneous, which is correct behavior for testing, but the timestamps will not reflect real wall time if the event loop is under load.

### Scalability

At the default `trade_frequency=5.0`, the feed yields roughly 8–10 events per second (1 trade + 1 BBO + 1–3 OB events per iteration, plus occasional absorption bursts). At `trade_frequency=50.0` (10× default):

- **CPU:** The inner loop becomes CPU-bound for `_generate_ob_churn` because it does `random.choice(list(self._active_orders.keys()))` on every iteration, which re-creates a list from the dict keys each time. At high frequency this becomes measurable. Precomputing the key list or switching to a structure with O(1) random access would fix it.
- **Memory:** `_active_orders` will grow faster than it shrinks if the ADD weight dominates. Expect several thousand entries within a few minutes at 10× rate.
- **Downstream backpressure:** If consumers (e.g., WebSocket broadcast, indicator calculators) cannot process events at 50/s, the async generator will stall behind the consumer's `async for` pull. There is no drop-or-skip mechanism. This is by design for dev use, but is unsuitable for benchmarking throughput.
- **Event loop saturation:** The 10ms sleep in `_generate_absorption` is not skipped under load. At 10× frequency with frequent absorption events, this can introduce non-trivial jitter into the main loop's timing.

---

## 5.2 ReplayFeed — JSONL Playback with Speed Control and Loop Support

**Source:** `src/booksmart/feeds/simulator/replay_feed.py`

### Overview

`ReplayFeed` reads a recorded market data file in JSON Lines (JSONL) format and replays it through the `BaseFeed` interface at a configurable speed. Unlike `SyntheticFeed`, which generates data from scratch, `ReplayFeed` gives you deterministic, historically accurate (or precisely crafted) event sequences. This makes it the right tool for regression testing, indicator calibration, and reproducing specific market conditions that triggered bugs.

```python
feed = ReplayFeed(
    file_path="data/gc_session_2025-01-15.jsonl",
    speed=1.0,    # 1.0 = real-time, 10.0 = 10x, 0 = instant
    loop=False,   # True = restart from beginning after EOF
    on_event=None # Optional callable(event) for per-event side effects
)
```

The constructor converts `file_path` to a `pathlib.Path` immediately. All subsequent operations use the `Path` object.

### JSONL File Format

Each line is an independent JSON object. The `type` field determines which event class is constructed. The three supported types map directly to the core event types in `src/booksmart/core/types.py`:

**Trade event:**
```json
{"type": "trade", "instrument": "GCM5:COMEX", "timestamp": "2025-01-15T14:32:01.123456+00:00", "price": 2351.5, "volume": 4, "side": "BUY", "trade_id": "abc12345"}
```

**Order book event:**
```json
{"type": "order_book", "instrument": "GCM5:COMEX", "timestamp": "2025-01-15T14:32:01.125000+00:00", "order_id": "ORD-00421", "action": "ADD", "side": "BUY", "price": 2350.9, "size": 12}
```

**BBO event:**
```json
{"type": "bbo", "instrument": "GCM5:COMEX", "timestamp": "2025-01-15T14:32:01.130000+00:00", "bid": 2351.4, "bid_size": 22, "ask": 2351.5, "ask_size": 18}
```

Timestamp fields can be named either `timestamp` or `exchange_timestamp` — `_get_timestamp()` checks both. Lines that fail `json.loads`, produce an unknown `type`, or are missing required fields are silently skipped via `_parse_event`'s `try/except (KeyError, ValueError)` block, logged at `DEBUG` level only.

### Lifecycle

- **`connect()`** validates that the file exists, raising `FileNotFoundError` immediately if not. This is the only I/O validation. It resets all counters (`_event_count`, `_loop_count`, `_first_timestamp`, `_last_timestamp`) so the object is safe to reconnect after a disconnect.
- **`subscribe(instruments)`** appends to `_subscribed`, but like `SyntheticFeed`, this has no filtering effect. All events in the file are replayed regardless of subscription.
- **`stream()`** is the core async generator. It opens the file in text mode, iterates line by line, applies timing, and yields parsed events.
- **`disconnect()`** sets `_connected = False`. The `stream()` loop checks `self._connected` both at the top of the outer `while` loop and inside the inner `for` loop, so disconnect is honoured within one event of being called.
- **`get_status()`** returns `events_replayed`, `loop_count`, `speed`, and `duration_seconds` (computed from `_first_timestamp` to `_last_timestamp`). This is useful for progress monitoring during long replays.

### Timing Model

The timing logic in `stream()` is the most important part of `ReplayFeed`:

```python
if self.speed > 0 and prev_ts is not None and ts:
    delay = (ts - prev_ts).total_seconds() / self.speed
    if delay > 0:
        await asyncio.sleep(min(delay, 5.0))
prev_ts = ts
```

Key points:

- **Relative, not absolute.** The delay between events is computed from the gap between consecutive timestamps, not from wall clock time. Replay starts immediately without waiting for a specific session open time.
- **5-second cap.** `min(delay, 5.0)` prevents the feed from sleeping indefinitely during gaps in the data — overnight pauses, pre-market quiet periods, or sparse data at file boundaries. Without this cap, a file with a 1-hour gap at `speed=1.0` would stall for 3,600 seconds.
- **`speed=0` bypass.** Setting `speed=0` skips the timing block entirely (`if self.speed > 0` is false), yielding events as fast as the consumer can consume them. This is the correct mode for backtesting and unit tests where wall-clock time is irrelevant.
- **No catch-up.** If the consumer is slow (e.g., a heavy indicator calculation takes 200ms to process an event), `ReplayFeed` does not compress subsequent delays to compensate. Each inter-event gap is calculated independently from the recorded timestamps, so real-time playback will gradually fall behind wall clock under load.

### Looping

When `loop=True`, `stream()` wraps the file iteration in a `while self._connected` loop. After EOF, it logs the completed loop count and reopens the file from the beginning. There is no reset of `_event_count` between loops — it accumulates across all iterations, giving you total events replayed in `get_status()`. `_loop_count` separately tracks how many full passes have completed.

A key consideration with looping: the `prev_ts` variable is reset to `None` at the start of each loop iteration. This means there is no inter-loop timing delay — the replay jumps immediately from the last event of one pass to the first event of the next, regardless of the timestamp difference. If you are testing indicators that are sensitive to time continuity (e.g., rolling VPIN windows), looped replays will inject an artificial discontinuity at the seam.

### The `on_event` Callback

The optional `on_event: callable` is called synchronously for every successfully parsed event before it is yielded. It is designed for lightweight side effects — incrementing an external counter, writing to a log, or collecting test metrics. Exceptions from the callback are caught and logged at `DEBUG` level; they do not interrupt replay.

Do not use `on_event` for expensive operations. Because it is called synchronously inside the async generator, a slow callback blocks the event loop and degrades timing accuracy.

### Design Decision

The fundamental choice in `ReplayFeed` was to use **JSONL as the storage format rather than a binary format** (e.g., Protobuf, MessagePack, or pickle). This was the right call for this stage of the project:

- JSONL files are human-readable and trivially editable. You can craft a specific scenario — a liquidity sweep followed by absorption — by hand in a text editor without a special recording tool.
- JSONL is language-agnostic. The same file can be read by a Python script, a TypeScript test harness, or inspected with `jq` and `cat` on the command line.
- The C# Rithmic bridge already produces MessagePack binary data over NATS; translating that to JSONL for replay files keeps the two concerns separate — live data transport stays binary and efficient, while recorded test data stays readable.

The rejected alternative was to record raw Rithmic Protobuf messages and replay them through the full deserialization stack. That approach would be higher fidelity but would couple the replay system to Rithmic's schema, making it impossible to craft synthetic scenarios or replay data from other sources.

The **5-second sleep cap** deserves explicit mention as a design decision. An alternative would have been to strip out intra-file gaps during recording. The cap is preferable because it preserves the original event density within active trading periods while handling quiet periods transparently, without requiring any pre-processing of the JSONL file.

### Assumptions

- **File is UTF-8 encoded.** `open(self.file_path, "r")` uses the platform default encoding with no explicit `encoding=` argument. On Windows, this defaults to the system code page (often cp1252), not UTF-8. If your JSONL files contain non-ASCII characters in instrument names or other string fields, this will silently corrupt or raise on Windows. Always record files with explicit UTF-8 encoding.
- **Timestamps are ISO 8601 with timezone info.** `datetime.fromisoformat()` parses standard ISO 8601 strings. If timestamps are Unix epoch integers or have non-standard formats, `_get_timestamp()` returns `None`, timing is skipped for that event, and it is yielded immediately.
- **File is small enough to read line-by-line without buffering concerns.** Python's file iterator reads lines lazily, so even large files (several GB) won't cause OOM issues. However, see the scalability note below about line-parse overhead.
- **Events in the file are time-ordered.** The timing model computes delays between consecutive events using `prev_ts`. Out-of-order timestamps (negative `delay`) are silently treated as zero-delay (the `if delay > 0` guard skips the sleep), which is correct but means the replay won't reproduce the original event ordering if the source data was out-of-sequence.
- **`on_event` is thread-safe.** The callback is invoked from the async event loop. If your callback writes to shared state from another thread, you are responsible for synchronization.

### Warnings & Constraints

- **No timestamp normalization on loop.** As described above, the seam between loop iterations has no delay. Indicators with long-window accumulators will see a temporal discontinuity. Design your loop-based tests accordingly, or reset your indicators between loops using the `on_event` callback at EOF detection (which is not natively supported — you'd need to compare `_loop_count` via `get_status()` polling).
- **Malformed lines are silently dropped.** There is no mechanism to surface parse errors to the caller beyond `DEBUG`-level log output. A corrupted JSONL file can produce a replay that is subtly incomplete. If data integrity matters, validate the file before opening the feed using `python -m json.tool` or a dedicated validator script.
- **`subscribe()` does not filter.** All events in the file are yielded. If you recorded a multi-instrument session and want to replay only one instrument, you must pre-filter the file or add filtering logic in your consumer's `async for` loop.
- **Real-time mode is not wall-clock synchronized.** If replay starts at 09:00 local time and the first event in the file has timestamp `14:30:00 UTC`, the events play back at the correct relative spacing but are not aligned to the current time of day. This matters if your indicators or downstream services perform time-of-day checks (killzone activation, for example).
- **File handle is not pooled.** Each loop iteration opens and closes the file. For a looping replay of a large file on a spinning disk, this adds measurable latency at the loop boundary due to the `open()` call and initial buffered read.

### Scalability

At `speed=0` (backtest mode), `ReplayFeed` replays events as fast as the consumer can pull them. With a well-optimized consumer, throughput is bounded by:

1. **JSON parse speed.** `json.loads()` in CPython is C-accelerated but still roughly 1–3 µs per line. A 10-million-event file takes ~10–30 seconds of CPU time in JSON parsing alone. At 10× the event density, this scales linearly — no non-linear degradation.
2. **Memory.** The file is read line by line; memory usage is O(1) with respect to file size. The parsed `data` dict and resulting event object are both short-lived. No issues at 10× volume.
3. **Consumer backpressure.** In real-time mode (`speed=1.0`), the generator yields at most one event per recorded inter-event gap. At 10× data density, the gaps are 10× shorter, and the consumer has 10× less time between events. Slow consumers will cause the event loop to queue up `asyncio.sleep` callbacks, increasing latency progressively. There is no backpressure signaling to the producer — `ReplayFeed` has no concept of a buffer fill level.
4. **Loop overhead at scale.** With `loop=True` and a dense file, the boundary between loops involves a file `close()` and `open()` call. This is negligible for normal use but becomes relevant if you are running tight backtesting loops with very short files (sub-second recordings) where the loop overhead is a non-trivial fraction of total playback time.

---

## Cross-Feed Notes

Both feeds share a critical property: **they implement `BaseFeed` completely and correctly**. Any code path that accepts a `BaseFeed` reference — the indicator pipeline, the WebSocket server, the status endpoint — works identically whether it receives a `SyntheticFeed`, a `ReplayFeed`, or the production `NatsFeed`. This is the payoff of the abstraction layer described in Section 3.

When choosing between them:

| Need | Use |
|---|---|
| Developing a new indicator from scratch | `SyntheticFeed` — no files to manage, always available |
| Reproducing a specific bug or market condition | `ReplayFeed` — deterministic, inspectable |
| Regression testing an indicator after a change | `ReplayFeed` — same input, compare output |
| Benchmarking throughput | `ReplayFeed` with `speed=0` |
| Demonstrating the UI with realistic-looking data | `SyntheticFeed` — continuous, never-ending stream |
| Testing loop/restart behavior | `ReplayFeed` with `loop=True` |

Neither feed is appropriate for production. They carry no authentication, no connection health monitoring, no reconnect logic, and no sequence-number gap detection. The `is_connected()` method on `SyntheticFeed` returns `True` as long as `_running` is set, regardless of whether any consumers are actually receiving events — a meaningful check in a real feed becomes a trivial flag check in the simulator.
