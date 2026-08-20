# Section 10 — Liquidity Analytics

The liquidity analytics subsystem is responsible for converting a raw stream of Market-By-Order (MBO) events into structured, time-decayed intelligence about where significant resting volume lives, how that volume is behaving, and what the macro regime of the book looks like. It is split across five modules under `src/booksmart/indicators/liquidity/`:

| Module | Responsibility |
|---|---|
| `marker.py` | Snapshot-diff resting-volume tracker; emits `LiquidityMarkerEvent` |
| `heatmap.py` | Orchestrator: frame buffer, sub-component wiring, ContextEngine API |
| `clustering.py` | Incremental bin-statistics for persistent zone detection |
| `dynamics.py` | Frame-level stacking/pulling + order-level spoof + regime detection |
| `config.py` | `LiquidityConfig` and `HeatmapConfig` dataclasses; instrument presets |

The canonical event types emitted by this subsystem are defined in `src/booksmart/core/types.py`: `LiquidityMarkerEvent`, `LiquidityKeyLevelEvent`, `LiquidityDynamicsEvent`, and `LiquidityRegimeEvent`.

---

## 10.1 `LiquidityMarker` — Real-Time Resting Volume Tracking per Price Level

**File:** `src/booksmart/indicators/liquidity/marker.py`

`LiquidityMarker` answers one question on every book update: *has any price level seen a meaningful change in resting volume over the last five seconds?* It does this without building any statistical model — it's a pure snapshot-diff engine.

### How it works

The class maintains two internal collections:

- `_snapshots: deque[dict]` — a circular buffer capped at `LiquidityConfig.buffer_size` (default `50`) snapshots. At a 100ms capture cadence this represents a 5-second rolling window.
- `_recent_events: deque[LiquidityMarkerEvent]` — the last 200 emitted events, used by `get_recent_markers()` to serve the ContextEngine without querying the event bus.

Every call to `on_book_update(order_book)` triggers `_capture_snapshot()`, which calls `order_book.get_depth(n_levels=20)` and builds a `dict` keyed by `(price, side)` tuples mapping to `total_size`. That snapshot is pushed onto `_snapshots`.

Detection runs in `_detect_changes()`. The comparison is always **current frame vs. the oldest frame** in the buffer — not consecutive frames. That gap is what gives the 5-second sensitivity: a slow, incremental build-up that accumulates 40+ contracts over five seconds will trigger just as reliably as a sudden dump.

For each `(price, side)` key in the union of both snapshots:

```python
delta = vol_now - vol_old
if abs(delta) < self.config.display_threshold:
    continue
```

Two additional gates must pass before an event is emitted:

1. **BBO proximity filter** — computes `ticks_from_bbo = abs(price - mid) / tick_size`. Any level closer than `bbo_filter_ticks` (default `3` ticks) is suppressed. Noise at the top of book is not useful signal.
2. **Per-price cooldown** — `_last_emit: dict[float, datetime]` enforces a 1-second minimum interval per price level. Without this, a persistent imbalance would spam hundreds of identical events per second.

Events that pass both filters are published synchronously via `event_bus.publish_sync(LiquidityMarkerEvent(...))`. The `LiquidityMarkerEvent` datatype (defined in `types.py`) carries `price_level`, `volume_delta`, `event_type` (`"INCREASE"` or `"DECREASE"`), `side`, `bbo_distance_ticks`, `liquidity_before`, and `liquidity_after`.

### Design Decision

The 5-second window was chosen empirically for gold futures (GC): it is long enough to filter out random order book noise (sub-second flickering), but short enough to capture actual repositioning by large participants before price has moved away from the level. A pure tick-by-tick diff would drown in noise; a much longer window (e.g., 30 seconds) would report stale context.

An alternative would have been an exponential moving average of volume per level — but that introduces warm-up lag and makes the detection threshold instrument-dependent in a non-obvious way. The snapshot-diff approach is stateless enough to be understood at a glance.

### Assumptions

- `order_book.get_depth(n_levels=20)` returns a consistent `{"bids": [...], "asks": [...]}` structure where each item has `.price` and `.total_size`.
- `order_book.get_bbo()` returns an object with `.bid` and `.ask`, or `None` when the book is not yet initialised. The `None` guard in `on_book_update()` protects against the startup period.
- The caller invokes `on_book_update()` at approximately 100ms intervals. The design is not sensitive to jitter, but the 5-second window interpretation breaks down if the update cadence is radically different.

### Warnings & Constraints

- **`_last_emit` is never pruned.** Over a long session, every price level that has ever seen an event accumulates an entry in this dict. For instruments with wide price ranges or sessions lasting many hours, this is a slow memory leak. For GC with its narrow intraday range it's inconsequential; for instruments like NQ with 100+ tick daily ranges it warrants a TTL prune.
- **The BBO filter suppresses the first 3 ticks from mid.** In fast markets where the inside bid/ask is itself being repositioned, legitimate signals at levels 2–3 ticks from BBO are silently dropped. This is intentional for noise reduction but means the marker is not suitable for scalper-style near-book analysis.
- **`publish_sync` is blocking.** If downstream event bus subscribers have slow handlers, the feed processing loop stalls. This is a systemic constraint, not specific to `LiquidityMarker`, but it's most likely to bite here because stacking events can fire in rapid bursts.

### Scalability

At 10× data volume (1000+ MBO events/second), `on_book_update()` itself is not the bottleneck — the snapshot capture and deque push are O(depth_levels). The real pressure is on `event_bus.publish_sync()` during bursts where many price levels cross the threshold simultaneously. The per-price 1-second cooldown significantly dampens this, but a high-volatility session with 20+ active levels could still produce sustained event throughput that blocks the loop. Consider making `publish_sync` non-blocking (fire-and-forget into an asyncio queue) if this becomes an issue.

---

## 10.2 Max Liquidity Levels — Aggregation Logic and Refresh Cadence

**File:** `src/booksmart/indicators/liquidity/marker.py` — `get_max_levels()`

`get_max_levels()` is a ContextEngine-facing async method that answers: *which price levels are holding the most resting volume right now?* It does not produce events; it returns a snapshot summary on demand.

### How it works

The method reads the single most recent entry in `_snapshots` (the `[-1]` element) and separates levels by side:

```python
bids = sorted(
    [{"price_level": p, "volume": v, "side": s}
     for (p, s), v in levels.items() if s == "BUY"],
    key=lambda x: -x["volume"],
)[:5]
```

Bids and asks are each sorted descending by volume, truncated to top 5 (`LiquidityConfig.top_n_levels`), and ranked with an integer `rank` field starting at 1. Both lists are merged and returned.

### Design Decision

The deliberate separation into top-5 per side (rather than a unified top-10) ensures the ContextEngine always gets both-sided context. A naive global top-10 in a skewed book could return 9 bid levels and 1 ask level, which would mislead the model about resistance structure.

Refresh cadence is driven entirely by the caller — `get_max_levels()` reads from whatever is currently in `_snapshots[-1]`. This means it will return the same data as the last `on_book_update()` call that captured a snapshot. At 100ms cadence, the data is at most 100ms stale when the ContextEngine reads it, which is acceptable for a 1-second+ decision cycle.

### Assumptions

- `_snapshots` is non-empty. The method guards with `if not self._snapshots: return []`.
- The snapshot's `levels` dict includes both BUY and SELL entries in the same structure built by `_capture_snapshot()`.

### Warnings & Constraints

- `top_n_levels` is hardcoded via `LiquidityConfig.top_n_levels = 5`. If you need more levels for a wider instrument, update the config — but note that `get_depth(n_levels=20)` in `_capture_snapshot()` also bounds how many levels are available.
- The method is `async` for API consistency with other ContextEngine methods, but it does no I/O and contains no `await`. This is intentional — it runs synchronously inside an async call.

### Scalability

Trivially fast at any data volume — it reads one dict and sorts up to 20 elements. There is no accumulation path here that grows with time.

---

## 10.3 `LiquidityHeatmap` — MBO-Level Spoof / Pull / Stack Detection Algorithms

**File:** `src/booksmart/indicators/liquidity/heatmap.py`

`LiquidityHeatmap` is the central coordinator of the heatmap subsystem. It owns the rolling `DepthFrame` buffer and wires together `LiquidityClusterer` and `LiquidityDynamics`. Its public interface is the `get_*` async methods consumed by the ContextEngine.

### `DepthFrame` — the unit of storage

```python
@dataclass
class DepthFrame:
    timestamp: datetime
    bid_levels: dict[float, int]   # price -> total_size
    ask_levels: dict[float, int]
    mid_price: float
    spread: float
    bid_order_counts: dict[float, int] | None  # price -> order_count
    ask_order_counts: dict[float, int] | None
```

The `order_counts` fields are the MBO advantage: because BookSmart receives individual order-level data, it knows not just that a level has 300 contracts resting but that those 300 contracts are spread across 2 orders (or 150). This order count data feeds iceberg detection and resilience scoring in the clusterer, and the `get_absorption_at_levels()` institutional-vs-retail classifier.

### Frame capture rate-limiting

Both `on_mbo_event()` and `on_book_update()` are called on every MBO event, which for GC can reach 1000+ events/second during liquid sessions. Frame capture is protected by a monotonic clock check:

```python
now_mono = time.monotonic()
if now_mono - self._last_capture_mono < self._frame_interval_s:
    return
```

Using `time.monotonic()` rather than `datetime.now()` avoids system clock jitter and is meaningfully cheaper at high call rates. A separate path, `on_mbo_event()`, forwards MBO events to `LiquidityDynamics.on_mbo_event()` *without* rate-limiting, because order-level spoof detection needs to see every individual order ADD/DELETE to track lifecycles by `order_id`.

### Frame buffer eviction

The `_frames` deque has a maximum length of `HeatmapConfig.max_frames` (default `36000` — 60 minutes at 100ms). When the buffer is full and a new frame arrives, the oldest frame must be removed from the clusterer's incremental statistics. The heatmap handles this explicitly:

```python
if len(self._frames) == self._frames.maxlen:
    old = self._frames[0]
    self._clusterer.remove_binned_frame(old.bid_bins, old.ask_bins)
```

This is important: the clusterer does not poll the deque — it maintains its own running sums. Without this explicit eviction call, the clusterer would accumulate stats indefinitely, and persistence percentages would become increasingly diluted and meaningless.

### What a retained frame holds, and why it is not the book

A `DepthFrame` carries the clusterer's **bins**, not the raw level maps. It used to carry four raw `dict[float, int]` maps, and at 36,000 frames per product that is what exhausted the WSL VM: three product processes reached 11,610 MB against a 10,954 MB VM. Decision D290, 2026-08-20.

The change was available because nothing downstream ever read the window at raw resolution. The clusterer bins on the way in, so eviction was re-aggregating exactly what entry had already computed. `add_frame()` now returns the bins it applied, the heatmap retains those, and `remove_binned_frame()` takes them back. The raw book survives for exactly one capture, on `LiquidityHeatmap._latest_book`, which is all `get_absorption_at_levels()` ever looked at.

Two consequences that are easy to trip over:

- `remove_binned_frame()` is a rename, not a signature tweak. Handing it raw levels fails **silently**: a price that misses `_bins` is skipped by the `continue`, and one that coincides with a real bin decrements a bin it never contributed to. Nothing raises and nothing logs.
- `set_cluster_ticks()` therefore **clears** the window rather than replaying it. Retained bins are on the old grid, so a replay would be that silent corruption 36,000 times. The cold start is bounded by `min_persistence_frames` (300 frames, so ~30 seconds at 100ms), and it fails closed: no key levels means no nearest level and no stop-hunt key. `persistence_pct` is inflated inside that window, exactly as it already was after every `reset()` and every CME daily boundary.

### Cluster refresh cadence

`_cluster_refresh_every` is computed as `max(1, 1000 // frame_interval_ms)` — at 100ms that's 10 frames, giving a ~1-second refresh cycle. Key-level cache invalidation and `LiquidityKeyLevelEvent` emission happen here.

### Design Decision

The decision to separate `LiquidityHeatmap` (orchestrator) from `LiquidityClusterer` and `LiquidityDynamics` (workers) keeps each class focused on a single concern. An alternative monolithic approach would have been simpler to wire but much harder to test in isolation — the clusterer's incremental-statistics contract, in particular, is subtle enough that isolated unit testing is non-negotiable.

### Assumptions

- `order_book.get_bbo()` returns `None` or a `BBO` object. The `None` guard fires frequently at startup while the book is warming up.
- `lv.order_count` is populated in `AggregatedLevel` (defined in `types.py`). If the underlying feed does not provide per-level order count, `order_counts` will be all-zero dicts, and iceberg/resilience features will silently degrade to zeros.

### Warnings & Constraints

- `get_absorption_at_levels()` has a hardcoded threshold: `vol_per_order > 20.0 and order_count_at_level < 5` for the `"institutional"` classification. This number is based on GC book characteristics and has not been independently validated for ES or NQ. Treat it as a rough heuristic.
- `get_heatmap_summary()` calls `get_key_levels()`, `get_liquidity_targets()`, and `get_dynamics_summary()` sequentially within a single async call. In low-frame conditions (e.g., feed just connected), `get_key_levels()` returns `[]` because `LiquidityClusterer` requires at least 10 frames, which means `get_liquidity_targets()` will also return `[]`. Callers should handle empty lists gracefully.

### Scalability

The orchestrator itself is lightweight — the heavy work is delegated. The 36,000-frame buffer at `dict[float, int]` per frame is the main memory consideration. With 20 levels per side and float + int per entry, that's roughly 36,000 × 40 entries × ~100 bytes = ~144MB for the frame deque alone, before Python object overhead. At 10× event volume the frame capture rate doesn't change (it's rate-limited to 100ms), so the buffer size stays constant. The clusterer and dynamics are the actual compute bottlenecks at scale.

---

## 10.4 `LiquidityDynamicsEvent` — Detection Method Distinction (SPOOF vs. PULLING vs. STACKING)

**Files:** `src/booksmart/indicators/liquidity/dynamics.py`, `src/booksmart/core/types.py`

All three detection types emit the same `LiquidityDynamicsEvent` dataclass — they are distinguished only by the `event_type` field. But the detection mechanisms are fundamentally different.

### STACKING and PULLING — frame-level comparison

Stacking and pulling are detected in `_detect_stacking_pulling()`, which is called once per second (every `_frames_per_second` frames). The comparison is between the current frame and a snapshot taken exactly one second ago (stored in `_comparison_bid` / `_comparison_ask`):

```python
if delta >= self.config.stacking_threshold:
    # emit STACKING
elif delta <= -self.config.pulling_threshold:
    # emit PULLING
```

Both thresholds default to `30` contracts for GC. The `at_key_level` flag is set by checking proximity to the `key_level_prices` set passed in from `LiquidityHeatmap._known_key_level_prices` — a level is "at key" if it falls within one `cluster_ticks`-wide zone of any known key level.

### SPOOF — two independent detection paths

Spoof detection has two modes, both implemented in `LiquidityDynamics`:

**1. Volume-based fallback (`_detect_spoofs()`, runs every frame)**

Tracks aggregate volume at `(rounded_price, side)` tuples in `_spoof_candidates`. When a level that previously held `>= spoof_min_size` contracts drops below threshold within `spoof_detect_window_ms`, it fires a SPOOF event. This works with any feed type, but it has false positives: a large order being absorbed by aggressive fills looks identical to a pulled order at this resolution.

**2. Order-ID tracking (`on_mbo_event()`, primary path)**

The high-accuracy path. Individual `ADD` events for orders `>= spoof_min_size` at `>= _SPOOF_MIN_BBO_DISTANCE_TICKS` from mid create `_TrackedOrder` entries keyed by `order_id`. A subsequent `DELETE` within `spoof_detect_window_ms` (default 3000ms) without a corresponding fill event confirms a pulled order and emits a SPOOF event with `method="ORDER_ID"`.

```python
elif event.action == "DELETE":
    tracked = self._tracked_orders.pop(event.order_id, None)
    if tracked is not None:
        elapsed = now_mono - tracked.added_mono
        if elapsed < window_s:
            self._emit_spoof(..., order_id=tracked.order_id)
```

The `_emit_spoof()` method sets `method="ORDER_ID"` vs `method="VOLUME"` in the event payload — downstream consumers can filter for the higher-confidence signal.

### Design Decision

The dual-mode spoof detection is an explicit trade-off: the volume-based path provides coverage when the feed is MBP-only; the order-ID path is the preferred signal when the full MBO feed is active. This means the system is not broken by a feed degradation — it degrades gracefully to lower-confidence detection.

Running stacking/pulling at 1-second cadence while spoof runs every frame is also intentional: spoofs are by definition short-lived (measured in seconds), so every frame matters. Stacking and pulling are meaningful only after a second of sustained change; a within-second burst looks the same as a spoof at that resolution.

### Assumptions

- MBO `event.action` values are exactly `"ADD"`, `"DELETE"`, `"MODIFY"`. Any other string is silently ignored.
- `event.order_id` is a stable, unique string for the lifetime of an order. If the upstream feed reuses IDs across sessions (which some exchanges do after midnight resets), stale tracked orders could produce false positive spoof signals. The 2× window expiry cleanup mitigates this.
- MODIFY events that reduce size below `spoof_min_size` cause the tracked order to be deleted from the candidate set, which means a gradual size reduction followed by cancellation is not classified as a spoof. This is a known limitation.

### Warnings & Constraints

- `_tracked_orders` is never bounded in size. In a pathological market (hundreds of large orders simultaneously active), this dict grows until orders are cancelled or expire. The 2× window cleanup (`window_s * 2`) caps lifetime, but during the window the dict can be large.
- The `_SPOOF_MIN_BBO_DISTANCE_TICKS = 3` constant is module-level, not configurable via `HeatmapConfig`. To change the BBO distance filter for spoof tracking, you must modify the source constant directly.
- `at_key_level` is hardcoded to `False` for SPOOF events in `_emit_spoof()`. This is a known gap — spoof events do not cross-reference the key level set. Only STACKING/PULLING events carry accurate `at_key_level` data.

### Scalability

At 10× MBO event volume, `on_mbo_event()` is called thousands of times per second. The dict lookup and insertion in `_tracked_orders` is O(1), but the stale-order expiry scan at the end of each call is O(len(_tracked_orders)). On a normal session this is bounded by the number of concurrent large orders, which is small. In a quote-stuffing scenario it could grow, but that scenario would itself indicate a compromised feed.

---

## 10.5 `KeyLevelClustering` — How Persistent Liquidity Zones Become Key Levels

**File:** `src/booksmart/indicators/liquidity/clustering.py`

`LiquidityClusterer` turns the rolling frame buffer into a map of *persistent* price zones — levels where significant resting volume appears consistently over time, not just in one snapshot. The core design constraint is that this must work incrementally: it cannot afford to reprocess all 36,000 frames every second.

### Binning

All price levels are rounded to `cluster_ticks`-wide bins via `_round_to_bin()`:

```python
def _round_to_bin(self, price: float) -> float:
    return round(round(price / self._bin_size) * self._bin_size, 6)
```

For GC with `cluster_ticks=5` and `tick_size=0.10`, each bin is `$0.50` wide. This tolerates minor price drift: a large bid sitting at 2310.40 and later at 2310.45 both fall into the 2310.50 bin and their statistics are merged.

### Incremental statistics via `BinStats`

Rather than storing frames and recomputing, `LiquidityClusterer` maintains `_bins: dict[float, BinStats]` — one `BinStats` per active bin. `BinStats` tracks:

- `bid_count` / `ask_count` — number of frames where volume > 0 at this bin
- `bid_sum` / `ask_sum` — cumulative volume
- `bid_max` / `ask_max` — peak volume seen in any single frame
- `bid_order_count_sum` / `ask_order_count_sum` — cumulative order counts (MBO-derived)

`add_frame()` increments these counters. `remove_binned_frame()` decrements them when an old frame is evicted from the ring buffer. Empty bins (both counts == 0) are pruned to keep the dict lean.

The update complexity per frame is O(active_levels) — approximately O(20) for the default 20-level depth capture — regardless of how many total frames have been processed.

### Persistence calculation

```python
def _persistence(self, stats: BinStats) -> float:
    return max(stats.bid_count, stats.ask_count) / self._total_frames
```

A bin with `bid_count=270` out of 300 total frames has a persistence of 0.90 — it has been reliably populated for 90% of the observation window. Bins below `min_cluster_persistence_pct` (default 0.30) are excluded from key levels.

### Scoring and filtering in `compute_key_levels()`

Qualifying bins are scored:

```python
recency_weight = min(1.0, persistence * 1.5)
score = avg_vol * persistence * recency_weight
```

The `recency_weight` amplifies high-persistence bins because persistence itself correlates with recency (a zone that appeared only in old frames will have lower count). The formula effectively squares persistence for the most stable levels.

A result cache (`_cached_levels`, `_cache_valid`) avoids rerunning this filter on every ContextEngine poll. The cache is invalidated on every `add_frame()` or `remove_binned_frame()` call. Distance fields are always recalculated on top of cached levels because mid-price changes between calls.

### Design Decision

The incremental BinStats approach was chosen specifically to avoid the O(N×M) recompute (N bins × M frames) that a naive "reprocess everything" approach would require. At 36,000 frames and 40 active bins, a recompute would be ~1.4M operations per refresh cycle — feasible in C, punishing in Python at 1Hz.

An alternative would have been a time-decaying exponential average per bin (no frame removal needed). That was rejected because exponential decay loses the "persistence fraction" metric, which is semantically important: a level that appears in 90% of frames carries different structural meaning than one that appeared intensely in 20% of frames.

### Assumptions

- Prices from the order book are tick-aligned. Floating-point imprecision is handled by `_round_to_bin()`, but only up to the 6-decimal precision of the `round()` call.
- `remove_binned_frame()` is always called with the exact bins `add_frame()` returned for the departing frame. If a caller passes a different representation (raw levels, or bins computed at a different width), the decrement does not cancel the increment, leaving corrupted stats. This was the "brittle contract" noted here before D290; the parameter name is now the guard, and it is the only one available, since a wrong-grid price either misses `_bins` or silently decrements the wrong bin.

### Warnings & Constraints

- `_compute_trend()` requires at least 100 frames in `_trend_frames` before returning a non-`"stable"` result. Before that threshold, all levels are tagged `trend="stable"` regardless of actual volume dynamics. This warm-up period is approximately 10 seconds at 100ms cadence.
- `_total_frames` is never reset. If the instrument switches (e.g., a contract roll) and a new `LiquidityClusterer` instance is not created, the persistence percentages become diluted because old frames from the previous contract's price range are still counted in `_total_frames`. Contract rolls should trigger a full heatmap re-instantiation.
- Bin pruning only happens in `remove_binned_frame()` (frame eviction). A bin that accumulates volume and then goes quiet stays unpruned until its frame ages out of the 60-minute window. During that period it may appear as a key level with decreasing persistence that is still over the 0.30 threshold.

### Scalability

At 10× data volume the clusterer's per-frame cost is unchanged — it's bounded by depth levels, not event rate, because frames are rate-limited upstream. The `_trend_frames` deque grows to `trend_shift_lookback_frames * 10` entries (3,000 at default settings), each being two `dict[float, int]` objects. The `_compute_trend()` method iterates all 3,000 entries on each call — this is the most CPU-intensive path in the clusterer and runs every `compute_key_levels()` invocation. At high call rates from the ContextEngine, this warrants profiling.

---

## 10.6 Key Level Role Assignment (Support / Resistance) and Persistence Scoring

**File:** `src/booksmart/indicators/liquidity/clustering.py` — `compute_key_levels()`

Role assignment is determined by price position relative to the current mid-price:

```python
above_price = bin_p > mid_price
role = "resistance" if above_price else "support"
```

This is computed at query time inside `compute_key_levels()`, so roles update dynamically as price moves. A level that was support can become resistance if price drops below it, without any bid/ask ratio analysis.

- **Support** — level is at or below the current mid-price
- **Resistance** — level is above the current mid-price

`LiquidityKeyLevelEvent` (in `types.py`) carries `role` as a plain string, not an enum, which means downstream consumers must handle it as a string and cannot rely on type safety for role comparisons.

### MBO-derived enrichment

Two additional fields are computed for each key level using order count data:

```python
iceberg_flag = vol_per_order > 20.0 and avg_oc > 0 and avg_oc < 5
resilience = min(1.0, avg_oc / 20.0) if avg_oc > 0 else 0.0
```

- **`iceberg_flag`** — set when average volume per order exceeds 20 contracts and there are fewer than 5 distinct orders. This pattern is consistent with large institutional resting orders with hidden reserve size. The flag has a 60-second time window via `last_iceberg_ts`.
- **`resilience`** — normalized score from 0.0 to 1.0. A level with 20+ distinct resting orders scores 1.0 because distributed order flow is harder to pull all at once. A single large order scores near zero because it can be cancelled in a single event.

### Distance tagging

`_enrich_distances()` adds three fields to every level dict:
- `distance_ticks` — absolute distance from current mid-price
- `distance_category` — `"near"` (< 10 ticks), `"medium"` (10–29 ticks), or `"far"` (≥ 30 ticks)
- `above_price` — boolean

`compute_targets()` filters for `distance_category in ("medium", "far")`, sorts by `distance_ticks` ascending, and returns the result as an ordered list of take-profit magnet zones (T1, T2, T3...).

### `LiquidityKeyLevelEvent` emission

Events are emitted in `LiquidityHeatmap._refresh_key_levels()` by diffing `current_prices` (from the latest `compute_key_levels()`) against `_known_key_level_prices`. New prices get `event_type="NEW_LEVEL"`; prices that disappeared get `event_type="LEVEL_REMOVED"` with `avg_volume=0` and `persistence_pct=0.0`.

### Design Decision

Role is derived from price position (`above_price = bin_p > mid_price`), not from bid/ask volume ratios. This replaced an earlier `side_ratio` approach that classified levels as support/resistance/contested based on bid vs ask volume proportions. The price-position approach is simpler and aligns with the standard market structure convention: levels above price are resistance, levels below are support.

### Assumptions

- The role is recomputed on every `compute_key_levels()` call from the current `mid_price`. A level's role flips instantly when price crosses it — the ContextEngine should not cache role values between calls.
- `iceberg_flag` and `resilience` are meaningless if `bid_order_counts` / `ask_order_counts` are not populated by the feed. The system silently returns 0.0 for resilience and `False` for `iceberg_flag` in that case, rather than raising an error.

### Warnings & Constraints

- The `"LEVEL_REMOVED"` event is emitted with `zone_width_ticks=self.config.cluster_ticks` (not the original zone's width). If a level was previously emitted with a non-default width, the removal event carries a potentially inconsistent width. This is cosmetic but could confuse consumers that store zone width per level.
- There is no `"LEVEL_STRENGTHENED"` event type emitted in the current code, despite it being listed as a valid `event_type` in the `LiquidityKeyLevelEvent` docstring in `types.py`. The infrastructure exists but the emission path has not been implemented.

### Scalability

Role assignment is O(1) per bin. The distance enrichment is O(len(levels)), which is bounded by `top_n_clusters` (default 10). These are both trivially fast at any data volume. The bottleneck, as noted in 10.5, is `_compute_trend()` inside `compute_key_levels()`.

---

## 10.7 `HeatmapConfig.for_gold()` — Instrument-Specific Tuning Defaults

**File:** `src/booksmart/indicators/liquidity/config.py`

Two config classes govern the subsystem: `LiquidityConfig` (for `LiquidityMarker`) and `HeatmapConfig` (for `LiquidityHeatmap` and its sub-components). Each provides `for_gold()`, `for_es()`, and `for_nq()` class methods.

### `HeatmapConfig.for_gold()`

```python
@classmethod
def for_gold(cls) -> "HeatmapConfig":
    """GC: thin book, $0.10 ticks, 5-tick ($0.50) cluster zones."""
    return cls(
        tick_size=0.10,
        depth_levels=20,
        cluster_ticks=5,
        min_cluster_volume=80,
        stacking_threshold=30,
        pulling_threshold=30,
        spoof_min_size=50,
    )
```

The key GC-specific tuning decisions:

| Parameter | GC (Gold) | ES (S&P) | NQ (Nasdaq) | Rationale |
|---|---|---|---|---|
| `tick_size` | `0.10` | `0.25` | `0.25` | Exchange minimum for each instrument |
| `cluster_ticks` | `5` | `6` | `6` | Zone width in ticks — $0.50 for GC, $1.50 for ES/NQ |
| `min_cluster_volume` | `80` | `200` | `150` | GC book is thin; 80 contracts is significant. ES/NQ have deep books |
| `stacking_threshold` | `30` | `80` | `60` | 30 contracts in 1 second is notable on GC; noise on ES |
| `spoof_min_size` | `50` | `150` | `100` | Minimum order size worth tracking for spoof patterns |
| `depth_levels` | `20` | `30` | `25` | ES carries more meaningful depth further from BBO |

The `LiquidityHeatmap` constructor defaults to `HeatmapConfig.for_gold()` and instrument `"GCM5"`. This means instantiating a `LiquidityHeatmap` without arguments gives you a GC-configured instance — a sensible default given that BookSmart's primary instrument is gold futures.

### Design Decision

Class methods for instrument presets (rather than, say, a YAML config file) was chosen for type safety and discoverability. A developer can jump-to-definition on `for_gold()` and immediately see every parameter with its rationale in the docstring. A YAML approach would require a separate schema document and runtime validation.

The `LiquidityConfig` class (for `LiquidityMarker`) has its own parallel `for_gold()`, `for_es()`, `for_nq()` methods with their own tuning values — these are not shared with `HeatmapConfig`. The reason is that `LiquidityMarker` and `LiquidityHeatmap` are separately instantiated and serve different purposes. If you wire them both to the same instrument, ensure both configs use the same `tick_size` — there is no cross-validation between them.

### Assumptions

- Callers pass `tick_size` consistent with the actual instrument. `tick_size` is used in floating-point arithmetic throughout (bin rounding, BBO distance calculation, regime detection). An incorrect `tick_size` will not raise an error — it will silently shift all tick-based thresholds by the ratio of the wrong to correct value.
- `frame_interval_ms=100` is left at the class default for all instrument presets. The heatmap is tested at 100ms cadence. Changing this value also changes the effective time window of `buffer_minutes` (since `max_frames` is fixed at 36,000) and the 1-second stacking/pulling comparison interval.

### Warnings & Constraints

- `max_frames = 36000` is hardcoded as a class-level default, not computed from `buffer_minutes` and `frame_interval_ms`. If you override `frame_interval_ms` to 50ms (2× frame rate), the buffer will still hold 36,000 frames, but those frames now represent only 30 minutes of history, not 60. You must manually adjust `max_frames` to match.
- There is no validation that the preset's `min_cluster_volume` is meaningful relative to `depth_levels` and `tick_size`. Setting `min_cluster_volume` too high for a thin book will result in zero key levels being reported. The system will not warn — `compute_key_levels()` will simply return an empty list after the warm-up period.
- Adding a new instrument requires duplicating the class method pattern in both `LiquidityConfig` and `HeatmapConfig`. There is no shared base class or abstract interface enforcing this contract, so it is easy to add `for_cl()` (crude oil) in one config and forget the other.

### Scalability

Config is a dataclass — reads are free. There is no shared mutable state in config objects, so multiple instruments running in the same process each with their own config instance have no contention.

---

## Cross-Cutting Notes

**Event bus coupling.** All five indicators call `event_bus.publish_sync()` from within feed-processing callbacks. This creates a tight coupling between feed throughput and downstream handler speed. If you add a slow subscriber to `LiquidityDynamicsEvent` (e.g., a database write), the entire MBO processing loop stalls. Consider wrapping `publish_sync` in an async fire-and-forget pattern for latency-sensitive paths.

**Warm-up period.** The heatmap subsystem is not useful until it has accumulated at least 10 frames (`LiquidityClusterer` guard), and trend detection requires 100 frames. This means the first ~10 seconds after startup produce empty or incomplete responses from all `get_*` methods. The ContextEngine must handle empty lists gracefully and not treat them as bearish or bullish signals.

**No persistence across restarts.** All state — frame buffers, bin statistics, tracked orders, regime — is in-memory only. A process restart clears everything and restarts the warm-up period. For sessions where the feed reconnects mid-day (e.g., after a network drop), a `FeedReconnected` event is emitted but the heatmap does not replay history. The first 10–30 seconds after reconnection should be treated as unreliable for liquidity analytics.

**Float precision.** Price keys in dicts are raw floats from the order book feed. `_round_to_bin()` in the clusterer and `_round_price()` in dynamics both apply explicit rounding to mitigate precision mismatch, but this protection is not applied uniformly in `LiquidityMarker._detect_changes()`. If the feed produces prices with more than 2 decimal places for GC (which should not happen but can due to exchange data quirks), the `(price, side)` tuple key in `_snapshots` may not match across frames, generating phantom INCREASE/DECREASE events.
