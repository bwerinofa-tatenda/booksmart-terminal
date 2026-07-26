# Section 8 — Delta Tracker

**Files covered:**
- `src/booksmart/indicators/delta/tracker.py`
- `src/booksmart/indicators/delta/config.py`
- `src/booksmart/core/types.py`

The Delta Tracker is the system's primary order-flow pressure gauge. It maintains six concurrent rolling windows of buy and sell volume, derives per-timeframe bias classifications, cross-timeframe alignment scores, and session-scoped cumulative volume delta (CVD). Every consumed `TradeEvent` feeds a 1-second bucket; every completed second triggers a flush to all six windows and emits a `DeltaUpdate` event onto the event bus.

---

## 8.1 Multi-Timeframe CVD Architecture — Rolling Windows per Timeframe

### Overview

`DeltaTracker` (in `tracker.py`) maintains six instances of `_TimeframeState`, one for each of the supported windows: `5m`, `10m`, `15m`, `30m`, `1h`, and `4h`. These are defined in the module-level constant:

```python
TIMEFRAMES = {
    "5m":  300,
    "10m": 600,
    "15m": 900,
    "30m": 1800,
    "1h":  3600,
    "4h":  14400,
}
```

Each value is the window length in seconds. During `__init__`, one `_TimeframeState` is constructed per entry, with `buckets=deque(maxlen=seconds)`. This is the key structural decision: the `deque` max-length is set to the exact window size in seconds so that old buckets are automatically evicted when the window overflows, without any explicit expiry logic.

### The Two-Level Bucket Model

Raw trade data is not stored directly in the timeframe windows. Instead, trades are first aggregated into a `_SecondBucket` — a one-second time slot that tracks buy volume, sell volume, trade count, and the open/close price for that second. The current in-progress bucket lives on the tracker as `self._current_bucket`, keyed by `self._current_second` (a Unix epoch integer, seconds precision).

```python
@dataclass
class _SecondBucket:
    timestamp: datetime | None = None
    buy_volume: int = 0
    sell_volume: int = 0
    trade_count: int = 0
    open_price: float | None = None
    close_price: float | None = None

    @property
    def delta(self) -> int:
        return self.buy_volume - self.sell_volume
```

When `on_trade` detects that a new second has begun (i.e., `int(now.timestamp()) != self._current_second`), it calls `_flush_second()`, which appends the completed bucket to every timeframe's `deque` and triggers event emission. The new trade then opens a fresh `_SecondBucket`.

This two-level design means all six timeframe windows share the exact same `_SecondBucket` objects — they are appended by reference, not copied. This is memory-efficient but it also means buckets are immutable-in-practice once flushed; mutating a bucket after flush would corrupt all windows simultaneously.

### Computing Delta, Volume, and Returns on `_TimeframeState`

All aggregate metrics on `_TimeframeState` are computed lazily as properties, iterating over the `deque` on every call:

```python
@property
def delta(self) -> int:
    return sum(b.delta for b in self.buckets)

@property
def imbalance(self) -> float:
    total = self.total_volume
    if total == 0:
        return 0.0
    return self.delta / total

@property
def returns_pct(self) -> float:
    # Scans forward for first open, backward for last close
    ...
    return ((last_price - first_price) / first_price) * 100.0
```

`delta_rate` expresses delta per minute by dividing the window's total delta by the number of elapsed minutes (`len(self.buckets) / 60.0`), floored at one second to avoid division by zero during warmup.

### Design Decision

The choice of `deque(maxlen=N)` per timeframe, where N is the window in seconds, is a deliberately simple approach. The alternatives would be:
- **A single shared time-series with per-timeframe views** — reduces memory, but adds complexity in slicing and index management. Given that all six windows share the same bucket objects anyway, the marginal memory cost of six deques is just six deque headers and their pointer arrays, not six copies of the data.
- **Explicit timestamp-based expiry** — evicts based on wall time rather than count. More correct during gaps (e.g., market halt), but significantly more complex to implement and test.

The count-based eviction with `deque(maxlen)` was chosen because it's zero-maintenance: no cleanup loops, no sorted structures, no timestamp comparisons at flush time. The tradeoff is that the window is defined by trade-seconds, not wall-clock seconds. During a market halt where no trades arrive, the tracker simply stops flushing; the windows don't shrink. This is intentional — stale volume data is preferable to an artificially emptied window.

### Assumptions

- `TradeEvent.exchange_timestamp` is monotonically non-decreasing. If timestamps arrive out of order across second boundaries, the flush logic will skip seconds or re-flush incorrectly. There is no out-of-order correction.
- The feed delivers at least one trade per second during active market hours. Sparse seconds are handled gracefully (the `_flush_second` no-op guard checks `trade_count == 0`), but the window never shrinks due to inactivity.
- The tracker is single-instrument. The `instrument` field on emitted `DeltaUpdate` events is hardcoded to `"GC"` inside `_emit_delta_update`. Multi-instrument use requires separate tracker instances.

### Warnings & Constraints

- **Shared bucket references**: Since `_SecondBucket` objects are appended by reference to all six deques, any post-flush mutation of a bucket object will silently corrupt all six windows. Do not hold references to `_current_bucket` after calling `_flush_second`.
- **No gap detection**: If the feed drops for 10 minutes and resumes, the 5m window will show volume from before the gap mixed with volume from after. The window does not know wall time has passed.
- **Hardcoded instrument**: `_emit_delta_update` always passes `instrument="GC"` to the `DeltaUpdate` constructor. This will produce incorrect event data if the tracker is reused for ES or NQ without modification.

### Scalability

Each second produces one bucket flush. At 10× trade volume (e.g., a news spike), the number of flush operations per second is unchanged — still one. What changes is the `buy_volume` and `sell_volume` accumulations within `_current_bucket`, which are simple integer increments. The O(N) property scans on `_TimeframeState` (where N = window seconds, max 14,400) happen once per flush regardless of trade volume. This module is effectively O(1) in trade throughput and O(W) per flush in window size. Ten times the trades per second does not meaningfully increase CPU cost.

---

## 8.2 Buy/Sell Volume Classification and Imbalance Scoring

### Overview

Every `TradeEvent` carries a `side: Side` field (`Side.BUY` or `Side.SELL`, from `core/types.py`). The tracker uses this field directly — there is no tick-rule inference or quote-matching. The feed is expected to deliver pre-classified aggressor direction.

Inside `on_trade`:

```python
if trade.side == Side.BUY:
    self._current_bucket.buy_volume += trade.volume
    self._session_buy_volume += trade.volume
else:
    self._current_bucket.sell_volume += trade.volume
    self._session_sell_volume += trade.volume
self._current_bucket.trade_count += 1
self._session_cvd = self._session_buy_volume - self._session_sell_volume
```

Volume is accumulated as integers. `delta` is `buy_volume - sell_volume`. Imbalance is `delta / total_volume`, which normalizes delta into `[-1.0, 1.0]`.

### Bias Classification via `_compute_bias`

Per-timeframe bias is assigned by `_compute_bias(state: _TimeframeState) -> Bias`, using fixed thresholds on the imbalance ratio:

| Imbalance range | `Bias` returned |
|---|---|
| `> 0.6` | `STRONG_BUY` |
| `> 0.3` | `BUY` |
| `< -0.6` | `STRONG_SELL` |
| `< -0.3` | `SELL` |
| Otherwise | `NEUTRAL` |

Before evaluating imbalance, the method checks `state.total_volume < state.min_volume`. If total volume has not yet crossed the configured minimum for that timeframe (see Section 8.2 below), the method short-circuits to `Bias.NEUTRAL`. This prevents bias signals from being generated on noise — a 10-contract window will not show `STRONG_BUY` just because two trades happened to be buys.

The `Bias` enum is defined in `core/types.py` as a `str` enum: `STRONG_BUY`, `BUY`, `NEUTRAL`, `SELL`, `STRONG_SELL`. Its string values are used directly in the timeframe dict emitted to the frontend.

### Minimum Volume Thresholds via `DeltaConfig`

`DeltaConfig` (in `config.py`) holds `min_volumes: dict[str, int]`, with defaults calibrated for gold futures (GC):

```python
min_volumes: dict[str, int] = field(default_factory=lambda: {
    "5m": 50,
    "10m": 100,
    "15m": 200,
    "30m": 400,
    "1h": 800,
    "4h": 2000,
})
```

These are raw contract volumes, not dollar-notional. For GC on CME/COMEX, a 50-contract 5-minute minimum is intentionally low — gold is a thinner book than ES. Two preset factory methods are available for other instruments:

- `DeltaConfig.for_es()` — scales minimums 10× (e.g., 5m → 500)
- `DeltaConfig.for_nq()` — scales approximately 6× (e.g., 5m → 300)

Passing a custom `DeltaConfig` instance to `DeltaTracker.__init__` overrides these defaults entirely.

### Design Decision

The bias thresholds (`0.3` and `0.6`) and the per-timeframe minimum volumes are both fixed in config, not learned or adaptive. A dynamic threshold approach (e.g., based on rolling percentile of imbalance) was not chosen because it would make the classification non-reproducible during backtesting and harder to reason about in a live debugging session. The fixed approach is auditable: a developer can look at the imbalance value and immediately know which `Bias` it will produce.

### Assumptions

- `trade.side` is correctly pre-classified at the feed level. The tracker has no fallback. If the Rithmic bridge sends all trades as `BUY`, the delta will be permanently positive and bias will always show `STRONG_BUY`.
- `trade.volume` is an integer (contracts). Float volumes would cause silent accumulation errors due to the `int` type annotation on the bucket fields.

### Warnings & Constraints

- The bias thresholds are not percentile-based. In low-volume pre-market conditions, an imbalance of `0.31` will produce `BUY` bias even if the absolute volume is tiny — but only if `total_volume >= min_volume`. Verify that `min_volume` settings are appropriate for the instrument and session before deploying.
- There is no hysteresis: a state that flickers between `0.29` and `0.31` imbalance will produce alternating `NEUTRAL` / `BUY` classifications every second. This can produce noisy downstream signals. Consumers should debounce or smooth `bias` values if they're driving UI state.

### Scalability

Classification is O(1) per timeframe per flush. At 10× data volume, bias is still computed six times per second, each in constant time. The bottleneck at scale is the O(W) property scans (summing across the deque), not the threshold comparisons. No change to this section's behavior at higher throughput.

---

## 8.3 DeltaUpdate Alignment Logic (ALIGNED_BULLISH, ALIGNED_BEARISH, MIXED)

### Overview

Once per-timeframe biases are computed, `_compute_alignment` produces a single cross-timeframe summary: either `DeltaAlignment.ALIGNED_BULLISH`, `DeltaAlignment.ALIGNED_BEARISH`, or `DeltaAlignment.MIXED`. The `DeltaAlignment` enum is defined in `core/types.py`:

```python
class DeltaAlignment(str, Enum):
    ALIGNED_BULLISH = "ALIGNED_BULLISH"
    ALIGNED_BEARISH = "ALIGNED_BEARISH"
    MIXED = "MIXED"
```

The result is emitted as part of every `DeltaUpdate` event along with a scalar `alignment_score` that expresses the weighted mean directional pressure.

### The Weighted Scoring Mechanism

`_compute_alignment` maps each `Bias` string to a numeric value, then computes a weighted average across all configured timeframes:

```python
bias_values = {
    "STRONG_BUY": 1.0, "BUY": 0.5, "NEUTRAL": 0.0,
    "SELL": -0.5, "STRONG_SELL": -1.0,
}
```

The weights come from `DeltaConfig.alignment_weights`:

```python
alignment_weights: dict[str, float] = field(default_factory=lambda: {
    "4h": 3.0,
    "1h": 2.0,
    "30m": 1.5,
    "15m": 1.0,
    "10m": 0.85,
    "5m": 0.75,
})
```

Higher-timeframe windows are given more weight. A `STRONG_BUY` on the 4h timeframe contributes `3.0 × 1.0 = 3.0` to the weighted sum; a `STRONG_BUY` on the 5m contributes `0.75 × 1.0 = 0.75`. The final score is `weighted_sum / total_weight`, constrained to `[-1.0, 1.0]` by construction (since individual bias values are bounded to that range).

Classification against the score uses two thresholds from `DeltaConfig`:

```python
alignment_bullish_threshold: float = 0.4
alignment_bearish_threshold: float = -0.4
```

```python
if score > self.config.alignment_bullish_threshold:
    return DeltaAlignment.ALIGNED_BULLISH, score
elif score < self.config.alignment_bearish_threshold:
    return DeltaAlignment.ALIGNED_BEARISH, score
return DeltaAlignment.MIXED, score
```

To reach `ALIGNED_BULLISH` from a standing start, you need a weighted-average bias of at least `0.4`. In practice this requires either a combination of moderate bullish readings across multiple timeframes, or strong bullish readings on the higher-weighted windows (1h, 4h). A `STRONG_BUY` on 4h and `NEUTRAL` on everything else yields `3.0 / (3.0+2.0+1.5+1.0+0.85+0.75) = 3.0 / 9.1 ≈ 0.33` — still `MIXED`. To clear the threshold on 4h alone, you'd need `STRONG_BUY` on 4h plus at least moderate bullish readings on 1h.

### Design Decision

The descending-weight scheme (higher timeframes weighted more) reflects a deliberate market-structure philosophy: higher-timeframe delta is structural context; lower-timeframe delta is noise relative to it. A 5-minute spike that contradicts 4-hour pressure is classified as `MIXED`, not `ALIGNED_BULLISH`. The alternative — equal weights — would make the alignment score more reactive but would generate more false alignment readings during short-term counter-trend moves.

The `0.4 / -0.4` symmetric thresholds create a meaningful `MIXED` band. Widening this band (e.g., `±0.5`) would make `ALIGNED_*` harder to achieve; narrowing it (e.g., `±0.2`) would make it trigger too easily in normal market oscillation.

### Assumptions

- All six timeframes are expected to be present in `alignment_weights`. If a timeframe key is missing from the config, `_compute_alignment` silently skips it (the `.get(name)` guard), reducing `total_weight` and shifting the effective weights of the remaining timeframes.
- The bias scoring uses string matching (`tf.get("bias", "NEUTRAL")`). If a new `Bias` enum value is added to `core/types.py` without a corresponding entry in `bias_values`, it will silently score as `0.0` (NEUTRAL behavior), which is a silent data loss bug.

### Warnings & Constraints

- **No temporal smoothing on alignment**: `alignment` can flip from `ALIGNED_BULLISH` to `MIXED` and back on consecutive seconds if a large counter-trend second crosses the threshold boundary. Downstream consumers (e.g., the AI context engine) should not treat alignment flips as independent signals.
- **Threshold symmetry is assumed**: `alignment_bullish_threshold` and `alignment_bearish_threshold` are compared independently. There is no validation that `alignment_bullish_threshold > 0` and `alignment_bearish_threshold < 0`. If they are misconfigured to overlap (e.g., both set to `0.1` and `-0.1` respectively with an accidentally positive bearish threshold), the logic would still function but the classification labels would be meaningless.
- **`total_weight == 0` guard**: If `alignment_weights` is empty or none of its keys match `timeframes`, the function returns `(DeltaAlignment.MIXED, 0.0)` — a safe default, but silently wrong. Log or assert on this condition during startup if deploying to a new instrument.

### Scalability

`_compute_alignment` is O(T) where T is the number of timeframes (currently 6, fixed). At 10× trade volume, this function is still called once per second and iterates over six entries. Completely unaffected by volume.

---

## 8.4 Session CVD vs. Timeframe Delta — Distinction and Use Cases

### Overview

`DeltaTracker` maintains two fundamentally different kinds of cumulative delta: timeframe-window delta (rolling, bounded by window size) and session CVD (unbounded, resets on a schedule). Understanding the distinction is critical for interpreting `DeltaUpdate` events correctly.

### Timeframe Delta

Each `_TimeframeState.delta` property is the net buy-minus-sell volume within that timeframe's rolling window. By design, it is bounded: the 5m window holds at most 300 seconds of data; older data is evicted. This means a 5m delta reflects current short-term pressure and is comparable across different times of day.

### Session CVD

`self._session_cvd` is the running sum of all buy volume minus all sell volume since the last session reset:

```python
self._session_cvd = self._session_buy_volume - self._session_sell_volume
```

It grows without bound during a session and is reset to zero by `reset_session()`:

```python
def reset_session(self) -> None:
    """Reset session CVD (called at CME session boundary, 23:00 UTC)."""
    self._session_cvd = 0
    self._session_buy_volume = 0
    self._session_sell_volume = 0
    logger.info("Session CVD reset")
```

The reset boundary is 23:00 UTC, matching the CME Globex session open. This is a hardcoded convention — there is no configurable session boundary. The session CVD is exposed directly on every `DeltaUpdate` event as `session_cvd: int`.

### The `DeltaUpdate` Event

`DeltaUpdate` (defined in `core/types.py`) is the single output type of `DeltaTracker`:

```python
@dataclass
class DeltaUpdate:
    instrument: str
    timestamp: datetime
    timeframes: dict[str, dict[str, Any]] = field(default_factory=dict)
    session_cvd: int = 0
    alignment: DeltaAlignment = DeltaAlignment.MIXED
    alignment_score: float = 0.0
```

Each key in `timeframes` is a timeframe name (e.g., `"5m"`, `"4h"`), mapping to a dict containing: `delta`, `buy_volume`, `sell_volume`, `imbalance`, `delta_rate`, `bias`, `trade_count`, and `returns_pct`. This is emitted via `event_bus.publish_sync(event)` every second that has at least one trade.

### Use Cases and When to Reach for Each

**Session CVD** is the right metric when you want to answer: "What has the net order-flow direction been since the start of today's session?" It captures the cumulative drift of who has been more aggressive — buyers or sellers — across the entire day. A consistently positive session CVD through the afternoon suggests sustained buy-side pressure. It is not bounded and grows throughout the day, so it is not directly comparable between sessions or instruments without normalization.

**Timeframe delta** is the right metric when you want to answer: "What is order flow doing right now, in a specific context window?" The 5m delta captures momentum over the last few minutes; the 4h delta captures structural pressure over a half-session. They are bounded and self-normalizing in scale relative to the window.

**`alignment` and `alignment_score`** are the right metrics when you want a single synthesized view of whether all timeframes are pointing in the same direction. This is what the AI context engine consumes — rather than reasoning over six independent bias values, it receives one alignment label and a confidence score.

The `get_state` method is the pull interface for the context engine and any other synchronous consumer:

```python
def get_state(self, instrument: str) -> dict:
    self._flush_second()  # Ensure current bucket is counted
    ...
```

It forces a flush of the in-progress second before building the state snapshot. This means the state returned by `get_state` is always as current as possible, including the current (not-yet-complete) second's trades. This is a subtle but important distinction from the `DeltaUpdate` event, which is only emitted on second boundaries and does not include the in-progress bucket.

### Design Decision

Maintaining session CVD separately from timeframe delta, rather than deriving it as a rolling sum over the 4h window, was a deliberate choice. Session CVD should accumulate context that outlasts the 4h window — at 16:00 ET (session midpoint), a full 8+ hours of flow has occurred, which a 4h window cannot represent. Session CVD gives the AI and frontend a single number that describes the full-day narrative, while timeframe deltas describe recent momentum.

The alternative — deriving session CVD from a variable-length "session window" deque — would have required session-boundary detection logic and a much larger deque. The simple integer accumulator with an explicit reset call is easier to reason about and requires no time-aware data structure.

### Assumptions

- `reset_session()` is called externally (by a scheduler or session manager) at the correct time. The tracker itself has no clock; it will never self-reset. If the caller misses the reset (e.g., a crash at 23:00 UTC), session CVD will accumulate across session boundaries until the next restart.
- Session CVD is only meaningful within a single session. Consumers must not compare raw session CVD values across different days or treat it as a percentile or score without normalization.

### Warnings & Constraints

- **No automatic reset**: There is no internal timer. If `reset_session` is never called, `_session_cvd` grows without bound for the lifetime of the process. A process running across multiple sessions without a reset will produce an inflated and meaningless session CVD.
- **The `instrument` parameter of `get_state` is cosmetic**: `get_state` accepts an `instrument: str` argument and passes it through to the returned dict, but the tracker itself has no internal instrument state — all windows are computed identically regardless of what `instrument` string is passed. The actual instrument tracked is determined entirely by which `TradeEvent` objects the caller feeds via `on_trade`.
- **`returns_pct` can be `0.0` during warmup**: The `_TimeframeState.returns_pct` property scans for the first non-None open price and last non-None close price. During the first few seconds after startup, before both have been set, it returns `0.0`. Consumers should not interpret this as a flat market.

### Scalability

Session CVD is three integer increments per trade, O(1) unconditionally. The `reset_session` call is O(1). No scaling concerns here. The only session-CVD-related concern at 10× volume is integer overflow: `_session_cvd` is a Python `int`, which is arbitrary precision, so overflow is not a risk. However, if this value is later serialized into a database column typed as `INT` (32-bit), it could overflow on an extremely active high-volume day for a liquid instrument like ES. This is not a present concern for GC given the `min_volumes` defaults, but worth noting for any ES adaptation.

---

## Cross-Cutting Notes

**Event bus coupling**: `DeltaTracker` depends on `EventBus` only through `publish_sync`. It does not import or reference any subscriber. This makes the tracker testable in isolation by passing a mock event bus.

**`on_trade` is an `async` method that does no `await`**: The method signature is `async def on_trade(...)` but the body contains no awaited calls. It was likely declared async for consistency with the broader event-driven handler interface. Calling it without `await` in a non-async context will return a coroutine object silently — always await it.

**Config fallback**: `DeltaTracker.__init__` defaults to `DeltaConfig()` when `config` is `None`. This is safe for GC but will produce incorrect bias classifications for ES or NQ unless the appropriate factory method (`DeltaConfig.for_es()`, `DeltaConfig.for_nq()`) is passed at construction time.
