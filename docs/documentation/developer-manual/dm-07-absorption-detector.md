# Section 7 — Absorption Detector

**Source files**
- `src/booksmart/indicators/absorption/detector.py`
- `src/booksmart/indicators/absorption/config.py`
- `src/booksmart/core/types.py`

---

## 7.1 Absorption Theory — Detecting Hidden Demand/Supply

Absorption, in order-flow parlance, is the condition where a sustained flow of
aggressive market orders hits a price level and fails to move price — because
an equally sustained wall of passive limit orders on the opposite side is
quietly eating every contract thrown at it. The limit-order holder (typically
institutional) is said to be *absorbing* the aggressor flow. The price level
effectively acts as a magnet; it holds, and then, once the absorption is
complete, often springs back sharply in the direction of the absorbed side.

From the module docstring:

> Detects when large volumes of aggressive orders are absorbed at a price level
> without significant price movement — indicating strong resting limit orders
> (institutional support/resistance).

BookSmart's absorption detector is intentionally trade-stream-only. It works
exclusively from `TradeEvent` objects (defined in `core/types.py`) rather than
combining order-book snapshots with trade data. This keeps the signal latency
minimal and avoids coupling to order-book reconstruction state, which can be
temporarily inconsistent around connectivity events.

**What the detector is measuring**

The detector does not directly observe limit orders. It infers absorption from
the *trade side imbalance* at a price level over a compressed time window:
if a large volume of buys (or sells) accumulates at the same price tick within
`time_period_ms` milliseconds and price hasn't moved (because the per-price
accumulator tracks exactly that tick), the statistical inference is that
resting orders on the opposing side absorbed the flow. The `dominant_side`
property on `_PriceLevelAccumulator` surfaces whichever aggressor side was
dominant — not the passive defender.

**What absorption is not**

It is not a momentum signal. A single large trade that immediately moves price
is program trading or a sweep, not absorption. The time-window constraint
(`time_period_ms`) is the mechanism that enforces the "no movement" condition
implicitly: if price moved, volume would be accumulating across *different*
price tick buckets rather than stacking inside the same one.

---

### Design Decision

The decision to operate purely on the trade stream — rather than correlating
with order-book depth updates (`OrderBookEvent`, `BBOEvent`) — was deliberate.
Order-book state can be stale or temporarily inconsistent during reconnect
warm-up periods (`FeedReconnected` events), and joining two unreliable streams
introduces false positive risk. The trade feed from Rithmic/CME is a more
reliable primitive. The trade-only model also keeps the detector stateless with
respect to the book, making it safe to instantiate independently for backtesting
or replay.

An alternative was rejected: using cumulative delta (CVD) divergence as the
primary absorption signal. CVD is already computed by a separate indicator and
broadcasting via `DeltaUpdate` events. Duplicating that computation inside the
absorption detector would create two sources of truth for delta state and make
tuning harder, since CVD-based signals are sensitive to session-level context
that the absorption detector intentionally ignores.

### Assumptions

- `TradeEvent.side` is reliably tick-rule-classified upstream. The detector
  does not re-classify trade direction itself. If the upstream feed delivers
  mis-sided trades (a known issue on some replay datasets), the `buy_volume`
  and `sell_volume` split inside `_PriceLevelAccumulator` will be skewed, and
  `dominant_side` will be wrong.
- `TradeEvent.exchange_timestamp` is monotonically non-decreasing per
  instrument. Out-of-order timestamps will cause `window_ms()` to return a
  value smaller than the true elapsed window, potentially suppressing events
  that should trigger.
- Prices are already normalised to the correct tick resolution before arriving.
  `_round_price()` applies a secondary snap, but it is a safety net, not the
  primary normalisation layer.

### Warnings & Constraints

- The detector has **no price-movement check**. If a very active instrument
  trades thousands of contracts at many different prices within
  `time_period_ms`, each price bucket accumulates independently and might
  trigger independently, generating a burst of events. This is intentional
  by design but can flood the event bus during fast market conditions.
- The `_recent_events` deque has a hard cap of 100 events (no config knob).
  `get_recent()` filters by instrument and lookback, but if the system detects
  more than 100 events across all instruments, the oldest are silently dropped.

### Scalability

The detector is designed for a single instrument. At 10× trade throughput
(e.g., rolling into a highly liquid ES session from gold), the per-price
`_PriceLevelAccumulator` dict grows proportionally to the number of active
price ticks. The cleanup cycle runs every 5 seconds and prunes accumulators
whose `last_trade_time` is older than `2 × time_period_ms`, which bounds the
dict size in practice. The real concern at 10× volume is the `_volume_history`
deque: it is fixed at `maxlen=600` (designed for 1 sample per second over 10
minutes) but `_check_detection()` appends to it on every trade that doesn't
trigger. At high throughput, the deque fills in seconds rather than minutes,
drastically compressing the statistical baseline the AUTO mode uses — meaning
`mean` and `std` will reflect seconds of history rather than the intended
10-minute window. See §7.2 for the implication.

---

## 7.2 Detection Algorithms (MANUAL / AUTO threshold modes)

`AbsorptionDetector` runs two independent threshold tests in sequence inside
`_check_detection()`. They are not mutually exclusive in design, but because a
MANUAL trigger resets the accumulator immediately, a price level that triggers
MANUAL will never also emit an AUTO event for the same accumulated volume.

### MANUAL Mode

```python
if acc.total_volume >= self.config.min_size:
    window = acc.window_ms()
    if window <= self.config.time_period_ms:
        # emit AbsorptionEvent(detection_method="MANUAL", ...)
```

MANUAL is the primary, deterministic filter. It asks: *"Has the total volume
at this tick exceeded the configured floor within the configured time window?"*
Both conditions must hold simultaneously:

| Condition | Parameter | Default (GC) |
|---|---|---|
| `acc.total_volume >= min_size` | `AbsorptionConfig.min_size` | 75 contracts |
| `acc.window_ms() <= time_period_ms` | `AbsorptionConfig.time_period_ms` | 12 000 ms |

If both pass, `_emit()` is called and the accumulator at that price is
immediately reset to a fresh `_PriceLevelAccumulator`. This means a single
price level can fire multiple MANUAL events back-to-back if institutional
activity persists; each event is independent.

`threshold_used` on the emitted `AbsorptionEvent` is set to
`self.config.min_size` — an integer, the exact configured floor — so
downstream consumers can distinguish which regime generated the event without
inspecting `detection_method`.

### AUTO Mode

AUTO mode is the adaptive layer. It fires only when MANUAL did not — either
because `total_volume` hasn't yet crossed `min_size`, or because the
accumulation time exceeded `time_period_ms`.

```python
if len(self._volume_history) >= 60:
    arr = np.array(self._volume_history)
    mean = float(np.mean(arr))
    std  = float(np.std(arr))
    threshold = mean + self.config.sd_multiplier * std

    if acc.total_volume > threshold and threshold > 0:
        # emit AbsorptionEvent(detection_method="AUTO", ...)
```

The minimum history requirement of 60 samples means AUTO mode is silent for
roughly the first 60 trades after startup, giving the rolling baseline time to
form. Once active, it computes a Z-score-style threshold:
`mean + sd_multiplier × σ` over `_volume_history`. The default `sd_multiplier`
of `2.0` means the threshold sits at approximately the 97.7th percentile of
historical per-level volume, assuming Gaussian distribution (which trade
volumes are not — they are heavy-tailed, so in practice the threshold is
somewhat more permissive than a true 97.7th percentile would be).

`threshold_used` on an AUTO event is `int(threshold)` — the computed
adaptive value at the moment of detection. This allows post-hoc analysis of
how volatile the threshold was over a session.

The `guard threshold > 0` protects against the degenerate case of an entirely
zero-volume history (e.g., first few seconds after a cold start where only
zero-size phantom trades arrived), which would make any non-zero volume trigger.

### Mode Interaction

The two modes are designed to complement each other:

- **MANUAL** catches obvious, high-conviction clusters where a large player is
  clearly defending a level. It is fast (O(1), no numpy).
- **AUTO** catches subtler activity during low-volatility conditions where even
  a modest concentration of volume at one tick is statistically anomalous. It
  adapts to session rhythm rather than requiring the operator to re-tune
  `min_size` between sessions.

### Design Decision

Having two modes in a single `_check_detection()` call — rather than two
separate detector classes — keeps the state shared. Both modes read from the
same `_PriceLevelAccumulator` and the same `_volume_history`. A two-class
design would require either duplicating accumulator state or introducing a
shared-state coupling, both worse options.

BOCPD (Bayesian Online Change Point Detection) was evaluated as an alternative
adaptive mechanism — it is already present in the `DetectionMethod` enum in
`core/types.py`. It was deferred because BOCPD requires hyperparameter
selection (hazard rate, observation model) that is not intuitive for traders to
tune, and its latency at detection is variable by design, which conflicts with
the near-real-time alerting requirement.

### Assumptions

- `_volume_history` is implicitly assumed to be sampled at approximately 1
  trade per second. The `maxlen=600` comment says *"10 min at 1/s"*. At
  significantly higher trade rates, the statistical window collapses.
- The AUTO threshold computation runs on the *full* `_volume_history` deque
  contents, which include volumes from *all* price levels. This is intentional:
  it captures the instrument's general activity level, not per-level history,
  making the AUTO threshold a session-wide adaptive baseline.
- numpy is a hard dependency. There is no fallback for environments where numpy
  is unavailable.

### Warnings & Constraints

- AUTO mode fires only if `threshold > 0`. In a session where all historical
  volumes are identical (e.g., a replayed dataset with uniform trade sizes),
  `std` will be 0, `threshold` will equal `mean`, and any above-average level
  will trigger — potentially generating a storm of AUTO events.
- There is no time-window enforcement in AUTO mode. Unlike MANUAL, which
  checks `window <= time_period_ms`, AUTO fires purely on the volume threshold
  without caring how long the accumulation took. A price level that slowly
  accumulates `mean + k*σ` volume over an hour will fire an AUTO event if it
  ever crosses the threshold, even though it is not absorption in any practical
  sense.
- The MANUAL check runs first. If `min_size` is configured too low, MANUAL
  will consume most events before AUTO ever sees them, effectively disabling
  the adaptive layer.

### Scalability

At 10× volume, `_volume_history` fills in seconds. `np.mean` and `np.std` over
a 600-element deque are O(n) with small n — negligible CPU. The problem is
semantic: a 600-trade window at high throughput might represent 30 seconds of
session history instead of 10 minutes, making the AUTO baseline highly reactive
to short-term spikes rather than session rhythm. If you operate on ES or NQ
at peak liquidity, consider increasing `_volume_history`'s `maxlen` or switching
to a time-based rolling window keyed on `exchange_timestamp` rather than trade
count.

---

## 7.3 AbsorptionConfig Parameters and Tuning Guide

`AbsorptionConfig` lives in `src/booksmart/indicators/absorption/config.py`
and is a plain `@dataclass` with no validation logic. All fields have defaults
calibrated for **GC (Gold futures, COMEX)**.

```python
@dataclass
class AbsorptionConfig:
    min_size: int = 75
    time_period_ms: int = 12000
    sd_multiplier: float = 2.0
    sd_interval_seconds: int = 600
    tick_size: float = 0.10
```

### Parameter Reference

#### `min_size: int` — default `75`

The minimum total volume (buy + sell, in contracts) that must accumulate at a
single price tick within `time_period_ms` to trigger a MANUAL detection.

This is the single most instrument-sensitive parameter. Gold (GC) is a thin
book; 75 contracts in 12 seconds is already an outlier. ES, with a much deeper
book and higher average trade size, warrants `250` (as set in
`AbsorptionConfig.for_es()`). Setting `min_size` too low generates noise
— every routine cluster fires. Too high, and real absorption events are missed
because the accumulator is reset by `_cleanup()` before the threshold is
reached.

**Tuning approach:** Run `get_recent()` with `minutes=60` after a session and
histogram the `volume` field of returned events. If the bulk of events cluster
right at `min_size`, you're firing on routine noise; raise the threshold. If
the histogram is sparse and right-skewed (a few events far above the threshold,
most at it), the threshold is appropriately calibrated.

#### `time_period_ms: int` — default `12000` (12 seconds)

The maximum elapsed time between the first and last trade in an accumulation
window for the cluster to qualify as absorption. Computed as
`acc.window_ms() = (last_trade_time - first_trade_time).total_seconds() * 1000`.

This is the implicit "no price movement" proxy. If the absorbing wall holds for
longer than this window, the accumulator does not reset — it keeps growing —
but MANUAL will not fire until both conditions are met simultaneously. Values
above ~30 seconds start capturing volume that has genuinely drifted across
multiple micro-trends and is no longer true absorption.

The GC default of 12 seconds is slightly longer than the ES/NQ default of
10 000 ms (`for_es()`, `for_nq()`) because gold prints trades less frequently;
12 seconds of accumulation corresponds to fewer absolute trades.

#### `sd_multiplier: float` — default `2.0`

The number of standard deviations above the rolling mean that the AUTO mode
threshold is set at. Higher values mean fewer, higher-conviction AUTO events;
lower values increase sensitivity. The module docstring notes this explicitly:
*"trigger if volume > mean + (k * stddev) over sd_interval"*.

`2.0` is a conventional choice for anomaly detection (the classic 2σ rule), but
trade volume distributions are fat-tailed. In practice, `2.5`–`3.0` may
produce cleaner signals on liquid instruments where large trades are more common
and the distribution's tail is heavier.

#### `sd_interval_seconds: int` — default `600` (10 minutes)

Documented as the intended rolling stats window. **Important caveat:** this
parameter is stored on the config but is not currently used to gate
`_volume_history` in `detector.py`. The deque's `maxlen=600` is a hardcoded
constant in `__init__`, not derived from `sd_interval_seconds`. If you change
`sd_interval_seconds` in config, it has no effect on the actual history window
used by `_check_detection()`. This is a latent inconsistency — treat
`sd_interval_seconds` as documentary only until the detector is updated to
derive `maxlen` from it.

#### `tick_size: float` — default `0.10`

Used exclusively by `_round_price()`:

```python
def _round_price(self, price: float) -> float:
    tick = self.config.tick_size
    return round(round(price / tick) * tick, 4)
```

This snaps an incoming price to the nearest valid tick boundary before using it
as the accumulator dictionary key. Without this, floating-point imprecision
would cause `2.3000000001` and `2.3` to hash to different buckets, fragmenting
what is actually the same price level across multiple accumulators and
preventing detection.

The outer `round(..., 4)` eliminates residual floating-point error after the
tick multiplication. For GC, tick_size `0.10` is correct. For ES and NQ, both
using `0.25`, the arithmetic is `round(price / 0.25) * 0.25`.

### Instrument Presets

Three class-method constructors are provided:

| Method | `min_size` | `time_period_ms` | `tick_size` | Notes |
|---|---|---|---|---|
| `AbsorptionConfig.for_gold()` | 75 | 12 000 | 0.10 | Thin book, slower pace |
| `AbsorptionConfig.for_es()` | 250 | 10 000 | 0.25 | Deep book, high frequency |
| `AbsorptionConfig.for_nq()` | 200 | 10 000 | 0.25 | Medium depth |

`for_gold()` is equivalent to the default constructor. All three leave
`sd_multiplier` and `sd_interval_seconds` at their defaults.

### Design Decision

`AbsorptionConfig` is a `@dataclass` rather than a Pydantic model, consistent
with the rest of the codebase's event and config types (`TradeEvent`,
`AbsorptionEvent`, etc. are all dataclasses). The trade-off is no runtime
validation: passing `min_size=-1` or `tick_size=0` will not raise at
construction time. `tick_size=0` would cause a `ZeroDivisionError` in
`_round_price()` at the first trade — a loud failure, but late. A defensive
`__post_init__` validator would be cheap to add.

### Warnings & Constraints

- There is no cross-parameter validation. A config where `min_size=10` and
  `sd_multiplier=5.0` is accepted silently; MANUAL will fire constantly while
  AUTO almost never fires.
- `sd_interval_seconds` is cosmetically stored but functionally ignored (see
  above). This is a known inconsistency.
- `tick_size` must exactly match the instrument's minimum price increment. A
  wrong tick size (e.g., using `0.10` for ES) will cause price levels to be
  bucketed at wrong boundaries, causing missed detections and phantom splits.

### Scalability

`AbsorptionConfig` is immutable in practice (no methods mutate it after
construction). One config instance per `AbsorptionDetector` instance is the
design, and this holds fine at any throughput. If you need to hot-swap
thresholds mid-session (e.g., widen `min_size` after a news event), you must
replace the `detector.config` reference — there is no `update()` method. A
swap during active accumulation will affect the *next* `_check_detection()`
call; any partially-accumulated price levels continue accumulating under the
new thresholds immediately.

---

## 7.4 Event Shape: AbsorptionEvent — Fields and Their Semantics

`AbsorptionEvent` is defined in `src/booksmart/core/types.py` and is the only
output produced by the detector. It is published to the event bus via
`event_bus.publish_sync(event)` inside `_emit()`, and simultaneously appended
to the in-memory `_recent_events` deque (cap 100) for retrieval by the context
engine via `get_recent()`.

```python
@dataclass
class AbsorptionEvent:
    instrument: str
    timestamp: datetime
    price_level: float
    volume: int
    side: Side
    time_window_ms: int
    aggressor_trades: int
    first_trade_time: datetime
    last_trade_time: datetime
    detection_method: str
    threshold_used: int | None = None
    price_impact: float | None = None
```

### Field-by-Field Semantics

#### `instrument: str`

Passed through from `TradeEvent.instrument`. This is the raw instrument
identifier string as received from the upstream feed (e.g., `"GCM5:COMEX"`),
not a structured `Instrument` object. Consumers filtering by instrument should
do exact string comparison; no normalisation is applied.

#### `timestamp: datetime`

The wall-clock time at which the event was *emitted* by the detector
(`datetime.now(timezone.utc)` at the moment `_emit()` is called). This is
**not** the exchange time of the last trade. For latency measurement, compare
`timestamp` against `last_trade_time`. In replay scenarios, `timestamp` will
always reflect replay wall time, making it useless as a market-time anchor
— use `last_trade_time` instead.

#### `price_level: float`

The tick-snapped price at which absorption was detected, as produced by
`_round_price()`. This is the accumulator dictionary key — guaranteed to be a
valid tick boundary. Consumers displaying this to users should format with
appropriate decimal places (1 for GC, 2 for ES/NQ given 0.25 tick).

#### `volume: int`

`acc.total_volume` at the moment of detection — the sum of `buy_volume +
sell_volume` accumulated in the window. This is the *aggressor* volume (trades
that happened), not the passive limit-order volume that absorbed it. The two
are not necessarily equal; it is theoretically possible that a large limit
order absorbed the entire flow with volume to spare.

#### `side: Side`

The `dominant_side` of the accumulator — `Side.BUY` if `buy_volume >=
sell_volume`, `Side.SELL` otherwise. This represents the *aggressor* side, the
direction of the trades that were absorbed. The *defending* (absorbing) side
is the opposite: a `side = Side.BUY` absorption event means buy-side
aggressors were absorbed by a sell-side limit order wall (potential resistance).

This inversion trips up many first-time consumers. The `side` field answers
"who was attacking?" not "who was defending?". A `Side.BUY` event is a bearish
signal (selling absorbed buying); a `Side.SELL` event is a bullish signal
(buying absorbed selling).

#### `time_window_ms: int`

`acc.window_ms()` at detection — the milliseconds elapsed between
`first_trade_time` and `last_trade_time`. For MANUAL events, this is
guaranteed to be `<= time_period_ms` (it is the filter condition). For AUTO
events, no upper bound is enforced, so this can be arbitrarily large. Consumers
comparing AUTO and MANUAL events should not assume comparable `time_window_ms`
values.

#### `aggressor_trades: int`

`acc.trade_count` — the number of discrete `TradeEvent` objects that
contributed to this accumulation. Combined with `volume`, this gives the
average trade size (`volume / aggressor_trades`). A high average trade size
(few large trades) suggests a sweep. A low average trade size (many small
trades) is more consistent with algorithmic iceberg activity.

#### `first_trade_time` / `last_trade_time: datetime`

Exchange timestamps of the first and last `TradeEvent` in the window,
taken directly from `TradeEvent.exchange_timestamp`. These are the closest
proxy to "when did the absorption actually happen in market time" and should
be preferred over `timestamp` for any time-series indexing or replay alignment.

#### `detection_method: str`

Either `"MANUAL"` or `"AUTO"` (string literals, not the `DetectionMethod`
enum, despite that enum existing in `core/types.py` with `MANUAL` and `AUTO`
members). Consumers should be prepared for either. Note that the
`DetectionMethod` enum also has `THRESHOLD`, `BOCPD`, and `HYBRID` values
which are not currently used by this detector.

#### `threshold_used: int | None`

- For MANUAL events: `self.config.min_size` (the configured floor).
- For AUTO events: `int(mean + sd_multiplier * std)` at the moment of
  detection — the computed adaptive threshold.
- `None` if neither path set it (should not occur in practice, but the field
  is optional to allow constructing the dataclass without it).

This is the most useful field for post-session analysis. Plotting
`threshold_used` over time for AUTO events reveals how the adaptive baseline
evolved through a session.

#### `price_impact: float | None`

Always `None` as currently emitted. The field exists on the dataclass (likely
reserved for a future feature that measures price displacement after the
absorption event), but `_emit()` never populates it. Do not rely on this field.

### Event Bus Publication

`_emit()` calls `event_bus.publish_sync(event)` — a synchronous publish,
meaning the call blocks until all registered subscribers have processed the
event. If a subscriber does expensive work inline (e.g., a database write),
this backpressures the trade processing loop. Subscribers to `AbsorptionEvent`
should be fast or hand off to a queue internally.

### `get_recent()` — Context Engine Interface

```python
async def get_recent(self, instrument: str, minutes: int = 30) -> list[dict]:
```

Returns a list of plain dicts (not `AbsorptionEvent` instances) for events in
`_recent_events` that match `instrument` and fall within the `minutes` lookback
from now. The dict keys are a subset of the event fields:
`instrument`, `timestamp` (ISO 8601 string), `price_level`, `volume`, `side`
(string value, not enum), `time_window_ms`, `aggressor_trades`,
`detection_method`. `threshold_used` and `price_impact` are not included.

This method is `async` for API consistency but contains no `await` — it is
fully synchronous internally. Callers can safely `await` it or call it in a
sync context via `asyncio.get_event_loop().run_until_complete()`.

### Design Decision

`AbsorptionEvent` uses a plain string for `detection_method` rather than the
`DetectionMethod` enum despite the enum being available in the same module.
This was likely an early implementation choice to keep the dataclass
serialisation trivial (no enum-to-string step needed for JSON output), at the
cost of losing type safety. If you're writing a consumer and want to branch on
`detection_method`, use string comparison (`== "MANUAL"`) and document it —
don't assume the enum values will match without verification.

### Assumptions

- `first_trade_time` and `last_trade_time` are always non-None at emission
  time, because detection is only reached after at least one trade has been
  accumulated (which sets `first_trade_time`). The fields are typed as
  `datetime` without `Optional` on the `AbsorptionEvent` dataclass, consistent
  with this expectation.
- The event bus is live and its `publish_sync()` method is non-throwing. If the
  bus raises, the exception propagates up through `on_trade()` uncaught.

### Warnings & Constraints

- `price_impact` is always `None`. Do not build logic that depends on it.
- The `_recent_events` deque cap of 100 is per-detector instance, not per
  instrument. A multi-instrument setup using a single detector would see cross-
  instrument events competing for the 100-slot buffer, reducing effective per-
  instrument history. Each instrument should have its own `AbsorptionDetector`
  instance.
- `get_recent()` filters events by `e.instrument == instrument` using exact
  string equality. Instrument string normalisation (e.g., `"GCM5"` vs
  `"GCM5:COMEX"`) must be consistent upstream.

### Scalability

Each `AbsorptionEvent` is a small, fixed-size dataclass — a few floats, ints,
and datetimes. Memory pressure from events themselves is negligible. The
bottleneck is `publish_sync()`: at 10× volume, if detection rate increases
proportionally, the number of synchronous subscriber callbacks grows linearly.
The `_recent_events` buffer remains bounded at 100 regardless of throughput, so
in-memory growth is constant. `get_recent()` is O(n) over at most 100 elements
— equally negligible.

---

*Last updated: 2026-04-06 — covers `detector.py`, `config.py`, and the
`AbsorptionEvent` definition as of commit range on branch `feature/client-v2`.*
