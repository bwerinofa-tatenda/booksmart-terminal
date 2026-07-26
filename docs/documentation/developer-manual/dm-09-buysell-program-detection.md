# Section 9 — Buy/Sell Program Detection

Buy/sell program detection answers a single operational question: *is a coordinated, institutional-scale order flow campaign currently underway?* The answer is expressed as a three-state `Regime` enum (`BUY_PROGRAM`, `SELL_PROGRAM`, `NEUTRAL`) published onto the event bus every time the regime changes. This section walks through how that regime is computed, how the state machine that owns it works, what the confidence number actually means, why BBO updates feed into it, and what downstream systems do with the resulting event.

All code lives under `src/booksmart/indicators/buysell_program/`. The two implementation files are `detection_manager.py` and `config.py`. Shared types are in `src/booksmart/core/types.py`.

---

## 9.1 Order Flow Imbalance (OFI) — Calculation and Z-Score Normalization

**What OFI measures.** Order Flow Imbalance is a signed quantity that compares pressure arriving on the bid side of the book against pressure arriving on the ask side. A strongly positive OFI means the bid is being refreshed or expanded faster than the ask is being consumed — consistent with institutional accumulation. A strongly negative OFI signals the opposite.

**How it is computed in `FeatureEngine.on_bbo_update`.** The `FeatureEngine` class in `detection_manager.py` maintains the last-seen best-bid price/size (`_last_bid`, `_last_bid_vol`) and best-ask price/size (`_last_ask`, `_last_ask_vol`). On every BBO update the delta logic runs:

```python
delta_bid = bid_size - self._last_bid_vol if bid >= self._last_bid else -self._last_bid_vol
delta_ask = self._last_ask_vol - ask_size if ask <= self._last_ask else self._last_ask_vol
self._current_ofi = delta_bid - delta_ask
```

The sign convention is: a bid improvement (price ticked up) or a size increase at the existing best bid contributes positively. An ask improvement or size increase at the existing best ask contributes negatively. If the bid price *fell*, the entire old bid volume is treated as lost (`-self._last_bid_vol`). The result is a single float per BBO event stored in `_current_ofi`, which will be swept up at the end of each wall-clock second.

**Z-score normalization in `FeatureEngine.flush_second`.** `flush_second` is called once per second from the main event loop. It appends the latest `_current_ofi` to `_ofi_buffer` (a `deque` with `maxlen=60`, representing a 60-second rolling window), then computes:

```python
if len(self._ofi_buffer) >= 10:
    arr = list(self._ofi_buffer)
    mean = float(np.mean(arr))
    std  = float(np.std(arr))
    if std > 0:
        ofi_zscore = (self._current_ofi - mean) / std
```

The minimum lookback of 10 samples before z-scoring is intentional — fewer samples produce unreliable standard deviations. Until that threshold is reached, `ofi_zscore` is pinned at `0.0`, which means the system will not trigger any signals during the first ~10 seconds of operation. This is separate from (and shorter than) the full `warm_up_seconds` guard in `BuySellConfig` (default 60 s).

**Design Decision.** BBO-delta OFI was chosen over trade-tape-only approaches (e.g., cumulative delta) because it captures *passive* queue changes — the institutional behaviour of adding and pulling liquidity — which often precede aggressive execution. A pure trade-tape approach would miss this. The rejected alternative was a full order-book imbalance across multiple depth levels; that was designed into `FeatureEngine` (see the `book_imbalance` and `vwbi` fields on `_FeatureSnapshot`) but the detector's hot-path currently only acts on `ofi_zscore`.

**Assumptions.** The BBO feed delivers updates in real time without gaps. If the feed pauses, `_current_ofi` stays stale for the remainder of that second, then resets to `0.0` on `flush_second`. The buffer does not gap-fill.

**Warnings & Constraints.** Because `_current_ofi` is overwritten on every BBO event within a second rather than accumulated, intra-second OFI volatility is invisible — only the *last* BBO delta of each second enters the buffer. In a low-activity second with a single flickering quote, that last delta might be an artefact rather than a signal. The `std > 0` guard prevents a zero-division error but does nothing to correct data quality.

**Scalability.** The 60-second buffer is a `deque` so appends are O(1). NumPy mean/std on a 60-element list is negligible. At 10× BBO rate, `on_bbo_update` is called more frequently but still only captures the last value per second, so `flush_second` is unchanged. The bottleneck would be upstream dispatch, not this module.

---

## 9.2 Detection Manager — State Machine and Regime Transitions

**Responsibilities.** `DetectionManager` is the orchestrator. It owns a `FeatureEngine` instance, drives it with incoming market data, calls `check_detection` once per second, and decides when the regime changes. It has no async internals — all detection is synchronous.

**The three-counter state machine.** Inside `check_detection`, the OFI z-score from each second's snapshot is compared against two config thresholds:

| Counter | Increments when | Resets when |
|---|---|---|
| `_consecutive_above` | `z > buy_threshold` | either other counter increments |
| `_consecutive_below` | `z < -buy_threshold` | either other counter increments |
| `_consecutive_neutral` | `\|z\| < neutral_threshold` | either above/below counter increments |

There is a fourth case — `|z|` sits between `neutral_threshold` and `buy_threshold` — where none of the counters change. This is the "slow decay" zone: the counters hold their current values. This is a deliberate design choice to prevent a regime from being prematurely terminated by a single ambiguous second.

**Transition logic.** After updating counters, three transition conditions are evaluated in order:

1. **BUY_PROGRAM entry:** `_consecutive_above >= config.consecutive_intervals` and current regime is not already `BUY_PROGRAM`.
2. **SELL_PROGRAM entry:** `_consecutive_below >= config.consecutive_intervals` and current regime is not already `SELL_PROGRAM`.
3. **Termination:** `_consecutive_neutral >= config.termination_intervals` and current regime is not already `NEUTRAL`.

Only the first matched condition fires. Once a transition fires, `_emit_detection` is called, which updates `_current_regime`, resets `_regime_since` and `_regime_volume`, and publishes a `ProgramDetectionEvent` synchronously onto the event bus.

**How `check_detection` is triggered.** In `main.py`, every incoming `TradeEvent` is checked against a `last_detection_second` integer (derived from `event.exchange_timestamp`). When the second changes, `check_detection` is called exactly once:

```python
second = int(event.exchange_timestamp.timestamp())
if second != last_detection_second:
    programs.check_detection(event.instrument)
    last_detection_second = second
```

This means detection cadence is gated on trade arrival. If no trades arrive during a given second, `flush_second` is never called for that second, and the OFI buffer does not advance. In slow markets, the effective resolution of the z-score window is compressed.

**Design Decision.** A persistence-based state machine (N consecutive seconds above threshold) was chosen over a single-sample trigger to suppress noise. The alternatives considered were BOCPD (Bayesian Online Change Point Detection, represented by `lambda_hazard` in `BuySellConfig` and referenced in the `DetectionManager` docstring) and a hybrid approach. BOCPD is architecturally scaffolded but not yet wired into the transition logic — `check_detection` currently uses only the threshold path, with `method` hardcoded to `"THRESHOLD"`. The `DetectionMethod` enum in `types.py` includes `BOCPD` and `HYBRID` as valid values, indicating this is planned.

**Assumptions.** One `DetectionManager` instance per instrument. The `instrument` label is passed in at `check_detection` call time, not bound at construction. If the same instance were incorrectly shared across instruments, the regime counters would conflate the two order flows.

**Warnings & Constraints.** The "slow decay" zone is implicit — there is no timeout or explicit counter decay. A regime could, in principle, remain on the edge of a transition indefinitely if z-scores consistently land in the ambiguous band. Additionally, transitioning directly from `BUY_PROGRAM` to `SELL_PROGRAM` without passing through `NEUTRAL` is possible: if `_consecutive_below` reaches `consecutive_intervals` while in a buy program, condition 2 fires regardless. The counters are not cross-reset on regime entry.

**Scalability.** The state machine is pure Python with O(1) counter arithmetic per second. At 10× trade volume, `check_detection` is still called once per second (gated by the timestamp comparison), so there is no scalability concern here. The `_recent_detections` deque caps at 50 events; old events are silently dropped.

---

## 9.3 Confidence Computation and the THRESHOLD Method

**The formula.** When `_emit_detection` constructs a `ProgramDetectionEvent`, confidence is computed as:

```python
confidence = min(1.0, abs(snap.ofi_zscore) / 3.0)
```

This is a linear scale: a z-score of `±1.5` gives 50% confidence, `±3.0` saturates at 100%, and anything above `±3.0` is clamped. Confidence is always non-negative regardless of regime direction — the absolute value is used.

**What it signals to consumers.** The event bus subscriber in `main.py` uses confidence as a gate for push notifications:

```python
async def on_program(event: ProgramDetectionEvent):
    if event.confidence < 0.8:
        return
```

An 0.8 threshold corresponds to an OFI z-score of `±2.4`. Given that `BuySellConfig.buy_threshold` defaults to `2.0`, a program event fires at z ≈ 2.0 (after N consecutive seconds), but a push notification only goes out if the *triggering second's* z-score is at or above 2.4. This creates a two-layer filter: the state machine fires on persistence, and the notification layer filters on magnitude.

**The `method` field.** `ProgramDetectionEvent.method` is typed as `str` in the dataclass (not `DetectionMethod`), and currently always receives the string literal `"THRESHOLD"` from `_emit_detection`. The `DetectionMethod` enum exists in `types.py` with values `THRESHOLD`, `BOCPD`, `HYBRID`, `MANUAL`, and `AUTO`. When BOCPD confirmation is eventually integrated, `method` should be updated to use the enum directly or validated against it — otherwise downstream consumers parsing this field will silently accept arbitrary strings.

**Design Decision.** The `abs(z) / 3.0` formula was chosen for its interpretability — a z-score of 3 is a conventional "high significance" cutoff in statistics, so normalising by it produces an intuitive scale. The rejected alternative was a sigmoid transformation, which would better model the probability distribution of z-scores but is harder to tune and explain.

**Assumptions.** Confidence is computed only from `ofi_zscore` at the moment of the transition-triggering snapshot. It does not account for the persistence that triggered the transition (i.e., a regime that took 10 consecutive seconds to trigger is not given more confidence than one that took 3). The confidence number therefore represents instantaneous z-score magnitude, not regime strength.

**Warnings & Constraints.** Because the formula uses the z-score of the snapshot that caused the transition — not the maximum z-score observed during the run-up — a regime triggered by three seconds of z = 2.1, 2.2, 2.0 will have a confidence of `min(1.0, 2.0/3.0) = 0.667`. That is below the push-notification threshold of 0.8. The regime is real but silent. This edge case is worth knowing about when debugging "missed" alerts.

**Scalability.** Confidence is a single arithmetic expression. No scalability concern.

---

## 9.4 BBO Update Integration — Why Spread State Affects OFI

**The data flow.** In `main.py`, `BBOEvent` objects are handled in the same event dispatch loop as `TradeEvent` objects. The routing is:

```python
elif isinstance(event, BBOEvent):
    order_book.update_bbo(event)
    programs.on_bbo_update(
        event.bid, event.bid_size, event.ask, event.ask_size
    )
```

`DetectionManager.on_bbo_update` is a thin pass-through to `FeatureEngine.on_bbo_update`. The order book manager and the detection engine each get the same BBO independently — they do not share state.

**Why the spread state matters.** The OFI formula compares the *change in best-bid size* against the *change in best-ask size*, adjusted for whether the price itself moved. When the spread widens — for example, the ask lifts away during a fast market — the formula treats the old ask volume as fully withdrawn (`self._last_ask_vol` is added to `delta_ask`). This correctly penalises ask-side liquidity withdrawal as a sell-program signal. Similarly, if the bid drops, the old bid volume is treated as cancelled.

This means spread state has an indirect but real effect: a sequence of spread-widening events can generate large OFI readings even in the absence of aggressive trades, simply because one side of the book is being pulled. Whether this reflects genuine program activity or quote-stuffing and refresh artefacts depends on the instrument and venue. For GC (Gold futures on COMEX), where the book is thinner and BBO changes are meaningful, this is appropriate behaviour. For a deep-book instrument like ES, false positives from spread noise are more likely — which is reflected in the higher `buy_threshold` and `consecutive_intervals` in `BuySellConfig.for_es()`.

**Design Decision.** Using BBO-delta OFI rather than full depth-of-book OFI was a deliberate latency trade-off. Full book OFI requires tracking every price level, weighting by distance from mid, and maintaining a running imbalance — the `vwbi` (Volume-Weighted Book Imbalance) field on `_FeatureSnapshot` is designed for exactly this and is already computed in `FeatureEngine`, but it is not yet consumed by the decision logic. BBO OFI is simpler, faster, and robust to incomplete order book state during reconnects.

**Assumptions.** BBO updates arrive frequently relative to the one-second flush cadence. If BBO updates are sparse (e.g., during pre-market or after significant news), `_current_ofi` may be `0.0` for an entire second, injecting a zero into the buffer and compressing the mean toward zero. This temporarily increases z-score sensitivity.

**Warnings & Constraints.** The `on_bbo_update` method does not validate that `bid < ask`. If the feed delivers a crossed market (a known issue during venue transitions or feed reconnects), the delta arithmetic produces garbage that flows into the OFI buffer unchecked. Adding a `bid < ask` guard at the entry point of `on_bbo_update` would prevent this.

**Scalability.** At 10× BBO update rate, `on_bbo_update` is called more frequently but is O(1) per call. The only concern is that rapid BBO updates with large size changes could spike `_current_ofi` to extreme values, causing a z-score outlier that biases the buffer mean. This is self-correcting over 60 seconds but can cause a transient false signal if it coincides with a regime boundary.

---

## 9.5 ProgramDetectionEvent Schema and Downstream Consumers

**The schema.** `ProgramDetectionEvent` is a plain Python `@dataclass` defined in `src/booksmart/core/types.py`:

```python
@dataclass
class ProgramDetectionEvent:
    instrument: str
    timestamp: datetime
    regime: Regime
    confidence: float
    method: str
    cumulative_volume: int = 0
    duration_seconds: float = 0.0
    ofi_zscore: float = 0.0
    previous_regime: Regime = Regime.NEUTRAL
```

All fields are populated by `_emit_detection`. `cumulative_volume` is the sum of all `trade.volume` values accumulated since the *previous* regime started — it resets to zero on every transition. `duration_seconds` is the wall-clock age of the outgoing regime, not the incoming one. On the very first event, `_regime_since` is `None` and `duration_seconds` is `0.0`.

**Serialization to the frontend.** The WebSocket serializer in `src/booksmart/websocket/serializers.py` handles `ProgramDetectionEvent` via a registered handler:

```python
@register(ProgramDetectionEvent)
def serialize_program_detection(event: ProgramDetectionEvent) -> dict:
    return {
        "eventType": "PROGRAM_DETECTION",
        "regime": _serialize_enum(event.regime),
        "confidence": event.confidence,
        "ofi_zscore": event.ofi_zscore,
        "method": event.method,
        "cumulative_volume": event.cumulative_volume,
        "duration_seconds": event.duration_seconds,
        "previous_regime": _serialize_enum(event.previous_regime),
    }
```

Note: `instrument` and `timestamp` from the dataclass are dropped during serialization. If frontend clients need to display per-instrument regime state or event time, this serializer must be extended. The frontend currently infers instrument from WebSocket channel context.

**AI context engine.** The `DetectionManager` instance is injected into `ContextEngine` at startup (`main.py` line ~312):

```python
context_engine = ContextEngine(
    ...
    detection_manager=programs,
    ...
)
```

The context engine calls `programs.get_current_state(instrument)` (an async method) to pull live regime state into AI prompt context. This exposes `regime`, `since`, and `cumulative_volume` — but not `confidence` or `ofi_zscore`. If the AI reasoning layer needs those values (e.g., to weight its bias assessment), `get_current_state` would need to be extended.

**Push notification consumer.** The `on_program` subscriber in `main.py` fires on every `ProgramDetectionEvent` published to the event bus, gates on `confidence >= 0.8`, then formats a plain-text alert. Termination events (regime transitioning *to* `NEUTRAL`) pass through the same path — they will generate a push notification if the OFI z-score at the moment of termination happens to be >= 2.4, which is counterintuitive (termination is characterised by *low* z-scores). The confidence gate is effectively never met for termination events, so they are silently swallowed. If you need to surface termination events explicitly, add a check on `event.regime == Regime.NEUTRAL` before the confidence filter.

**Design Decision.** Publishing to the event bus via `event_bus.publish_sync` (rather than `await event_bus.publish`) keeps the detection path fully synchronous and avoids introducing async cancellation risks inside a tight market-data loop. The trade-off is that slow event bus subscribers block the detection loop. All current subscribers (`on_program`, the WebSocket broadcaster) are fast, but this is a point to watch if heavy subscribers are added.

**Assumptions.** The event bus retains no history. If a consumer subscribes after a regime has already started, it will not receive the originating event and must call `get_current_state` to catch up. The `_recent_detections` deque inside `DetectionManager` (max 50) is available for internal inspection but is not exposed via any public API.

**Warnings & Constraints.** `previous_regime` defaults to `Regime.NEUTRAL` in the dataclass definition, but `_emit_detection` always populates it from `self._current_regime` before updating it. The default is therefore never exercised — it exists as a dataclass sentinel and is harmless, but could mislead someone reading the dataclass definition in isolation.

**Scalability.** The event bus `publish_sync` model means that at 10× event rate, every additional subscriber adds to the per-second synchronous dispatch cost. There are currently three consumers of `ProgramDetectionEvent` (push notification handler, WebSocket broadcaster, and the `_recent_detections` deque). The push notification handler has a 0.8 confidence filter that short-circuits quickly. This is adequate at current volumes. If subscriber count grows significantly, migrating to async publication with a queue would be the right move.

---

*Section 9 complete. Continues in Section 10.*
