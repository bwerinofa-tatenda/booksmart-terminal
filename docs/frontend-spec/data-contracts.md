# BookSmart — Data Contracts (Spec Transcription)

All real-time data arrives via WebSocket as typed events.
These are the exact field names and types from the spec.
How you architect the WebSocket layer, state management, and subscriptions is YOUR decision — see `rules/open-questions.md`.

---

## History actions (request/reply)

Historical data is pulled via `DataSource.request(action, params)` (client sends `{action, reqId, ...params}`; server replies `{eventType:'REPLY', reqId, ok, data}`). Plan and full action list: `docs/frontend-spec/historical-backfill-plan.md`.

**Paging contract (D-H2, count-based):** every **paged** history action accepts `{ root? | symbol?, before?: epoch_s (default now), since?: epoch_s, limit?: number }` and returns the `limit` **newest rows strictly before `before`**, ordered **ascending by time**. Page older data with `before = oldest_raw_wire_epoch` (never a local-shifted chart-buffer time); an empty page means end-of-history (count semantics make this trustworthy across session gaps). `since` is an optional lower bound used by the chart's windowed overlay fan-out (overlays cover exactly the bar page's span); pure paging omits it. Pages never split a same-timestamp row group. Server caps: bars 5000/page, event tables 1000/page.
Scope: the new actions below plus the new `before` forms of `get_bars`/`get_large_trades`. **Legacy exceptions, unchanged:** `get_bars` `end`/`limit` (fixed time window, NOT a paging form), `get_large_trades` recent-N, `list_briefs`/`list_signals` (newest-first).

**Shape parity (invariant):** a history row has the **same field names as the corresponding live event** below — hydrate and live paths share client merge code. Two qualifications: DELTA/SVI history carries only the persisted field subset (live-only warmth fields — `bucket_count`/`elapsed_seconds`/`window_fill_pct`, `window_seconds`/`sample_count` — are absent; merges must tolerate that), and stable identity fields may be added **to both live and history shapes together** (D-H9: key-level `timestamp`, PK-derived UOA `event_id`).

Existing actions: `list_briefs`, `get_brief`, `list_signal_sessions`, `list_signals`, `get_signal`, `get_bars`, `get_large_trades`.
Planned (Phase A of the backfill plan): `get_absorption_history`, `get_sweep_history`, `get_liquidity_marker_history`, `get_key_level_history`, `get_delta_history`, `get_svi_history`, `get_svi_alert_history`, `get_hedging_history` (options-symbol keyed), `get_uoa_history` (**`underlying`-keyed** — the table's `symbol` column is the individual option contract), `get_volume_profile` (latest snapshot incl. `price_buckets`); `get_bars` and `get_large_trades` gain `before` paging forms.

---

## TradeEvent
```typescript
{
  instrument: string;           // e.g. "GCM5"
  exchange_timestamp: string;   // ISO 8601
  price: number;
  volume: number;
  side: 'BUY' | 'SELL';
  trade_id: string;
}
```
Consumers: price line chart, large trade markers overlay, large trade tracker.

---

## KillzoneActivated
```typescript
{
  killzone: 'ASIA' | 'LON1' | 'LON2' | 'LON3' | 'LON4' | 'NY1' | 'NY2' | 'NY3' | 'NY4' | 'NY5' | 'NY6';
  timestamp: string;
  start: string;      // "HH:mm" UTC
  end: string;        // "HH:mm" UTC
  multiplier: number;
}
```

## KillzoneDeactivated
```typescript
{
  killzone: string;
  timestamp: string;
}
```

## KillzoneScheduler (server-provided methods)
```
get_current_session() → 'ASIA' | 'LONDON' | 'NEW_YORK' | 'OFF_HOURS'
get_current_killzone() → { name, start, end, multiplier } | null
```

---

## HedgingPressureUpdate
```typescript
{
  score: number;                              // float 0–1
  direction: 'BULLISH' | 'BEARISH' | 'NEUTRAL';
  regime: string;
  regime_intensity: number;                   // the Γ value shown in the UI
  call_wall_strike: number;
  put_wall_strike: number;
  narrative: string;                          // shown in hover tooltip
  timestamp: string;
}
```

---

## LiquidityMarkerEvent
```typescript
{
  price_level: number;
  volume_delta: number;
  event_type: 'INCREASE' | 'DECREASE';
  side: 'BUY' | 'SELL';
  bbo_distance_ticks: number;
  liquidity_before: number;
  liquidity_after: number;
}
```

## MaxLiquidityLevelModel
Top-N resting liquidity levels per side.
```typescript
{
  price_level: number;
  total_volume: number;
  side: 'BUY' | 'SELL';
}
```

## LiquidityKeyLevelEvent
```typescript
{
  price_zone: number;
  zone_width_ticks: number;
  avg_volume: number;
  role: 'support' | 'resistance' | 'contested';
  event_type: 'NEW_LEVEL' | 'LEVEL_REMOVED' | 'LEVEL_STRENGTHENED';
  persistence_pct: number;
  distance_ticks: number;
}
```

---

## AbsorptionEvent
```typescript
{
  price_level: number;
  volume: number;
  side: 'BUY' | 'SELL';
  timestamp: string;
  time_window_ms: number;
  aggressor_trades: number;
  detection_method: 'MANUAL' | 'AUTO';
  threshold_used: number;
  price_impact: number;
}
```

---

## LiquidityDynamicsEvent
```typescript
{
  event_type: 'SPOOF' | 'PULLING' | 'STACKING';
  price_level: number;
  timestamp: string;
  side: 'BUY' | 'SELL';
  volume_delta: number;
  volume_before: number;
  volume_after: number;
  at_key_level: boolean;
}
```

---

## EconomicCalendarEvent
```typescript
{
  event_date: string;   // "YYYY-MM-DD"
  event_time: string;   // "HH:mm" UTC
  country: string;
  event_name: string;
  impact: 1 | 2 | 3;
  actual: string | null;
  forecast: string | null;
  previous: string | null;
  // datetime must be derived by combining event_date + event_time, treating as UTC
}
```
Source methods: `get_today()` (all events), `get_upcoming(hours)` (filtered).

---

## DeltaUpdate
Emitted every second.
```typescript
{
  instrument: string;
  timestamp: string;
  timeframes: {
    '5m':  TimeframeData;
    '10m': TimeframeData;
    '15m': TimeframeData;
    '30m': TimeframeData;
    '1h':  TimeframeData;
    '4h':  TimeframeData;
  };
  session_cvd: number;
  alignment: 'ALIGNED_BULLISH' | 'ALIGNED_BEARISH' | 'MIXED';
  alignment_score: number;
}

type TimeframeData = {
  delta: number;
  buy_volume: number;
  sell_volume: number;
  imbalance: number;
  delta_rate: number;
  bias: string;
  trade_count: number;
  returns_pct: number;  // e.g. 0.0012 means +0.12%
}
```

---

## RegimeUpdate
The two per-timeframe regime axes derived from the price stream. Replaces the retired `ProgramDetectionEvent` (the buy/sell program detector was removed — DB table dropped in migration `0019_drop_program_detections`).

> **Backend status:** these axes are computed in `DeltaTracker._compute_state` (`price_regime` / `vol_regime` per timeframe) and today are rendered **only into the AI prompt** — they are not yet on the websocket serializer. Surfacing this panel requires adding `RegimeUpdate` to `src/booksmart/websocket/serializers.py`. The field names below match the tracker rows exactly, so no remapping is needed.

```typescript
{
  instrument: string;
  timestamp: string;
  timeframes: {
    '5m':  RegimeRow;
    '10m': RegimeRow;
    '15m': RegimeRow;
    '30m': RegimeRow;
    '1h':  RegimeRow;
    '4h':  RegimeRow;
    '8h':  RegimeRow;
    '12h': RegimeRow;
    '24h': RegimeRow;
  };
}

type RegimeRow = {
  price_regime: 'BALANCED' | 'DRIFT_UP' | 'DRIFT_DOWN' | 'TRENDING_UP' | 'TRENDING_DOWN' | null;
  vol_regime:   'QUIET' | 'ELEVATED' | 'EXPANDED' | null;
  returns_points: number | null;   // signed displacement driving price_regime
  range_points:   number | null;   // high−low travel driving vol_regime
}
```
Consumer: Regime Monitor (sidebar panel 1). A `null` on either axis means the window is unfilled or off-ladder — render the `·` placeholder, never coerce to 0 or to BALANCED/QUIET.

---

## SVIUpdate
Emitted every bucket close.
```typescript
{
  bucket_volume: number;
  buckets_completed: number;
  bucket_duration_seconds: number;
  signed_imbalance: number;
  signed_pressure_short: number;
  signed_pressure_long: number;
  signed_pressure_ema: number | null;
  cum_signed_volume: number;
  persistence_lag1: number;
  persistence_lag_k: number[];
  run_length: number;
  sign_flip_rate: number;
  imbalance_dispersion: number;
  lead_corr_k: number;
  pressure_price_divergence: boolean;
  flow_regime: string;
}
```

## SVIAlert
```typescript
{
  flow_regime: string;
  previous_regime: string;
  signed_pressure_short: number;
  persistence_lag1: number;
  message: string;
}
```

---

## SignalGenerated
```typescript
{
  signal_id: string;
  instrument: string;
  signal_type: 'LONG' | 'SHORT';
  timestamp: string;
}
```

## AISignalModel
Full signal detail, resolved from `SignalGenerated` via REST or WS query.
```typescript
{
  signal_id: string;
  instrument: string;
  signal_type: 'LONG' | 'SHORT';
  timestamp: string;
  entry_price: number;
  targets: Array<{ label: string; price: number; hit: boolean }>;
  stop_loss: number;
  status: 'ACTIVE' | 'WAITING' | 'INVALIDATED';
  bias_reasoning: string;
  killzone: string;
  ai_provider: string;
  ai_model: string;
}
```

## SignalUpdated
```typescript
{
  signal_id: string;
  update_type: 'CONFIRMATION' | 'INVALIDATION' | 'TARGET_HIT' | 'STOP_HIT';
  target_index?: number;  // index of hit target, present when update_type = TARGET_HIT
}
```

---

## MarketHolidays
Broadcast on client connect. Contains holidays for the next 30 days.
```typescript
{
  type: 'market_holidays';
  data: Array<{
    date: string;           // ISO date "YYYY-MM-DD"
    name: string;           // e.g. "Christmas Day"
    type: 'CLOSED' | 'EARLY_CLOSE' | 'LOW_LIQUIDITY';
    close_time: string | null;  // "13:00" for early close, null otherwise
    reason: string;         // Human-readable explanation
  }>;
}
```

---

## BreakingNews
Fetched after futures session close (DST-aware: 21:00 or 22:00 UTC).
```typescript
{
  type: 'breaking_news';
  data: Array<{
    headline: string;       // News headline
    timestamp: string;      // ISO datetime
    category: string;       // News category
    importance: 1 | 2 | 3;  // 1=low, 2=medium, 3=high
    url: string;            // Link to full article
  }>;
}
```
