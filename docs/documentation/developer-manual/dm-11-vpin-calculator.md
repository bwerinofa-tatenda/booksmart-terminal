# Section 11 — VPIN Calculator

> **Scope:** This section covers the `VPINCalculator` class, the `_VolumeBucket` internal type, the `VPINConfig` parameters, and the two event types the calculator emits: `VPINUpdate` and `VPINAlert`. VPIN is the system's primary flow-toxicity signal — a measure of the probability that recent order flow contains informed (i.e. non-random) trading.

---

## 11.1 Volume-Synchronized Probability of Informed Trading — Mathematical Basis

**File:** `src/booksmart/indicators/vpin/calculator.py`

VPIN (Volume-Synchronized Probability of Informed Trading) was introduced by Easley, López de Prado, and O'Hara as a real-time adaptation of the classical PIN model. The core insight is simple: in markets where informed traders are active, buy and sell volumes within a fixed-size volume window will be persistently imbalanced — informed sellers dominate one side, uninformed noise traders the other.

The standard academic formula uses Bulk Volume Classification (BVC) to estimate buyer- and seller-initiated volume from price changes. This implementation discards BVC entirely.

**Design Decision:** Because MBO (Market-By-Order) data from the Rithmic bridge provides the exact aggressor side on every trade, there is no need to estimate which side initiated each trade. `TradeEvent.side` is either `Side.BUY` or `Side.SELL`, set by the `TradeHandler` from the Rithmic `last_aggressor_side` field. This makes the implementation significantly more accurate than published BVC-based VPIN at the cost of requiring MBO-quality data.

The calculation:

```
bucket_imbalance = |V_buy - V_sell| / V_total

VPIN = (1/n) * Σ bucket_imbalance[i]   for the last n closed buckets
```

where `n = VPINConfig.n_buckets` (default 50) and each bucket contains exactly `VPINConfig.bucket_volume` (default 500) contracts.

**Assumptions:** The formula assumes that informed trading produces consistent directional imbalance within a volume window. This assumption holds well for liquid futures like GC but breaks down during thin overnight sessions where random noise can produce high imbalance with no informational content. The `warm_up_buckets` guard (default 10) suppresses output until at least 10 buckets have closed, reducing startup false positives.

---

## 11.2 Bucket Construction — Volume Bucketing vs. Time Bucketing

**File:** `src/booksmart/indicators/vpin/calculator.py` — `_VolumeBucket`, `on_trade()`

The `_VolumeBucket` dataclass accumulates trades until its total volume reaches `bucket_volume`. This is the defining feature of volume-synchronization: each bucket represents a fixed *economic* unit of activity, not a fixed time interval.

```python
@dataclass
class _VolumeBucket:
    buy_volume: int = 0
    sell_volume: int = 0
    trade_count: int = 0
    start_price: float = 0.0
    end_price: float = 0.0

    @property
    def imbalance(self) -> float:
        total = self.total_volume
        if total == 0:
            return 0.0
        return abs(self.buy_volume - self.sell_volume) / total
```

**Design Decision:** Volume buckets are preferred over time bars because informed trading is triggered by information events, not clock ticks. An informed trader executes quickly; their footprint is visible in the volume domain even if the activity spans only seconds. A 1-minute time bar that straddles the event boundary would dilute the signal.

**Overflow handling:** If a single large trade fills more than one bucket — common in block trades — the overflow volume is attributed to the dominant side of the closing bucket and carried into the next bucket:

```python
overflow = bucket.total_volume - self.config.bucket_volume
if overflow > 0:
    if bucket.buy_volume > bucket.sell_volume:
        bucket.buy_volume -= overflow
        next_buy = overflow
    else:
        bucket.sell_volume -= overflow
        next_sell = overflow
```

This avoids artificially starting the next bucket from zero when a large trade bridges two bucket boundaries.

**Scalability:** The bucket ring buffer uses `collections.deque(maxlen=n_buckets)`, so memory footprint is constant regardless of session length. At 500-contract buckets and ~250k contracts/session, roughly 500 buckets close per GC session — well within the 50-bucket rolling window. A 10× volume increase (e.g. around major economic announcements) would simply produce buckets faster without any structural issue.

**Warning:** Never change `bucket_volume` at runtime. The rolling window average mixes buckets of different sizes if the config is mutated mid-session, making VPIN meaningless. If reconfiguration is needed, call `reset_session()` first.

---

## 11.3 Alert Level Thresholds (0.60 INFO / 0.75 WARNING / 0.85 CRITICAL) and Direction Classification

**File:** `src/booksmart/indicators/vpin/config.py`, `src/booksmart/indicators/vpin/calculator.py` — `_check_alerts()`

`VPINConfig` defines three thresholds:

| Level | Default | Meaning |
|---|---|---|
| `alert_threshold` | 0.60 | Flow toxicity elevated — monitor closely |
| `warning_threshold` | 0.75 | High informed-trading probability — caution on new entries |
| `critical_threshold` | 0.85 | Extreme toxicity — potential volatility event imminent |

These thresholds were calibrated against GC (gold futures) empirically. For instruments with deeper books and higher noise-to-signal ratios (ES, NQ), the `for_es()` and `for_nq()` constructors raise `alert_threshold` to 0.65 to reduce false positives from normal order flow imbalance.

Alert state transitions use a level-change detector with `cooldown_seconds = 120`. This means:
- Only level *transitions* produce `VPINAlert` events (NONE → INFO, INFO → WARNING, WARNING → CRITICAL, and all downgrades).
- Two consecutive alerts at the same level within the cooldown window are suppressed.

**Direction classification** examines the last 5 VPIN readings from `_vpin_history`:

```python
recent_avg = sum(recent[-2:]) / 2
older_avg  = sum(recent[:-2]) / max(len(recent[:-2]), 1)
diff = recent_avg - older_avg
if diff > 0.03:   return "RISING"
elif diff < -0.03: return "FALLING"
return "STABLE"
```

The 0.03 threshold represents a 3-percentage-point change over the recent window. Below that, the trend is considered noise. This direction string is included in `VPINAlert` and displayed as the direction arrow in the frontend `VPINMonitor` component.

**Warning:** `publish_sync()` is used instead of `await event_bus.publish()` because `_close_bucket()` is called from within an async handler but the alerts need to fire synchronously within the same event loop tick. Do not change this to `await` without verifying that the event bus handles concurrent publish correctly under load.

---

## 11.4 `VPINUpdate` and `VPINAlert` Event Contracts

**File:** `src/booksmart/core/types.py`

Two event types flow from the calculator to the EventBus:

### `VPINUpdate`

Emitted every time a bucket closes. Carries the full state needed for the frontend progress bar:

| Field | Type | Description |
|---|---|---|
| `instrument` | `str` | Symbol the VPIN was computed for |
| `timestamp` | `datetime` | When the bucket closed |
| `vpin` | `float` | Current VPIN value (0–1 scale) |
| `vpin_previous` | `float` | VPIN before this bucket |
| `bucket_imbalance` | `float` | Imbalance of the just-closed bucket |
| `bucket_direction` | `str` | `"BUY"` or `"SELL"` |
| `bucket_duration_seconds` | `float` | How long the bucket took to fill |
| `buckets_completed` | `int` | Total buckets closed this session |

### `VPINAlert`

Emitted only on level transitions. Carries messaging for Telegram and the frontend tooltip:

| Field | Type | Description |
|---|---|---|
| `alert_level` | `str` | New level: `"INFO"`, `"WARNING"`, `"CRITICAL"` |
| `previous_level` | `str` | Prior level |
| `direction` | `str` | `"RISING"`, `"FALLING"`, or `"STABLE"` |
| `message` | `str` | Human-readable alert description |

**Design Decision:** Splitting into two event types (continuous update vs. threshold crossing) allows the frontend to update the progress bar smoothly on every bucket close while only popping a notification on genuine threshold crossings. Merging them into one event would require the WebSocket serializer to distinguish "update" from "alert" within a single type, which is more error-prone.

**Scalability:** Both events are published synchronously via `event_bus.publish_sync()`. If the event bus accumulates a backlog of handlers (e.g. 10+ concurrent WebSocket clients all handling VPIN updates), this could introduce latency in the trade processing loop. The current single-subscriber model (WebSocket server) does not exhibit this problem in practice.
