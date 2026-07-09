// Request/reply envelope returned by the server for a `request(action, params)`
// call. Correlated to the originating request by `reqId`; carries `data` on
// success or `error` on failure.
export interface ReplyEnvelope<T = unknown> {
  eventType: 'REPLY';
  reqId: string;
  ok: boolean;
  data?: T;
  error?: string;
}

export interface TradeEvent {
  instrument: string;
  exchange_timestamp: string;
  price: number;
  volume: number;
  side: 'BUY' | 'SELL';
  trade_id: string;
}

export interface KillzoneActivated {
  killzone: 'ASIA1' | 'ASIA2' | 'LON1' | 'LON2' | 'LON3' | 'LON4' | 'NY1' | 'NY2' | 'NY3' | 'NY4' | 'NY5' | 'NY6';
  timestamp: string;
  start: string;
  end: string;
}

export interface KillzoneDeactivated {
  killzone: string;
  timestamp: string;
}

export interface HedgingPressureUpdate {
  score: number;
  direction: 'BULLISH' | 'BEARISH' | 'NEUTRAL';
  regime: string;
  regime_intensity: number;
  call_wall_strike: number;
  put_wall_strike: number;
  narrative: string;
  timestamp: string;
}

export interface LiquidityMarkerEvent {
  price_level: number;
  volume_delta: number;
  event_type: 'INCREASE' | 'DECREASE';
  side: 'BUY' | 'SELL';
  bbo_distance_ticks: number;
  liquidity_before: number;
  liquidity_after: number;
}

export interface LiquidityKeyLevelEvent {
  price_zone: number;
  zone_width_ticks: number;
  avg_volume: number;
  role: 'support' | 'resistance';
  event_type: 'NEW_LEVEL' | 'LEVEL_REMOVED' | 'LEVEL_STRENGTHENED';
  persistence_pct: number;
  distance_ticks: number;
  bucket_start?: number;
  bucket_end?: number;
}

export interface AbsorptionEvent {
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

// SweepEvent — serialized by the backend (serializers.py:serialize_sweep) and
// subscribed via server.py EVENT_TYPES, but previously absent from the client
// EventType. Mirrors the wire shape; folds into the liquidity suite readout.
export interface SweepEvent {
  price_level: number;
  volume: number;
  side: 'BUY' | 'SELL';
  timestamp: string;
  time_window_ms: number;
  aggressor_trades: number;
  detection_method: 'MANUAL' | 'AUTO';
  threshold_used: number;
  price_impact: number;
  volume_delta_ratio: number;
}

export interface EconomicCalendarEvent {
  event_date: string;
  event_time: string;
  country: string;
  event_name: string;
  impact: 1 | 2 | 3;
  actual: string | null;
  forecast: string | null;
  previous: string | null;
}

export interface TimeframeData {
  delta: number;
  buy_volume: number;
  sell_volume: number;
  imbalance: number;
  delta_rate: number;
  bias: string;
  trade_count: number;
  returns_pct: number;
}

export interface DeltaUpdate {
  instrument: string;
  timestamp: string;
  timeframes: {
    '5m': TimeframeData;
    '10m': TimeframeData;
    '15m': TimeframeData;
    '30m': TimeframeData;
    '1h': TimeframeData;
    '4h': TimeframeData;
  };
  session_cvd: number;
  alignment: 'ALIGNED_BULLISH' | 'ALIGNED_BEARISH' | 'MIXED';
  alignment_score: number;
}

export interface ProgramDetectionEvent {
  regime: 'BUY_PROGRAM' | 'SELL_PROGRAM' | 'NEUTRAL';
  confidence: number;
  ofi_zscore: number;
  method: 'THRESHOLD' | 'BOCPD' | 'HYBRID' | 'CUMULATIVE';
  cumulative_volume: number;
  duration_seconds: number;
  previous_regime: 'BUY_PROGRAM' | 'SELL_PROGRAM' | 'NEUTRAL';
}

export interface SVIUpdate {
  instrument: string;
  timestamp: string;
  bucket_volume: number;
  buckets_completed: number;
  bucket_duration_seconds: number;
  signed_imbalance: number;
  signed_pressure_short: number;
  signed_pressure_long: number;
  signed_pressure_ema: number;
  cum_signed_volume: number;
  persistence_lag1: number;
  persistence_lag_k: number;
  run_length: number;
  sign_flip_rate: number;
  imbalance_dispersion: number;
  lead_corr_k: number;
  pressure_price_divergence: number;
  flow_regime: string;
  window_seconds: number;
  sample_count: number;
  window_fill_pct: number;
}

export interface SVIAlert {
  instrument: string;
  timestamp: string;
  flow_regime: string;
  previous_regime: string;
  signed_pressure_short: number;
  persistence_lag1: number;
  message: string;
  window_seconds: number;
}

export interface SignalModel {
  signal_id: string;
  instrument: string;
  signal_type: 'LONG' | 'SHORT';
  // Tier emitted by the live SIGNAL_CREATED frame (HIGH/MEDIUM/LOW/...). May be
  // absent on history rows whose persisted payload predates the confidence
  // field, so the Signal Lab treats it as optional.
  confidence?: string;
  timestamp: string;
  entry_price: number | null;
  targets: Array<{ label: string; price: number; hit: boolean }>;
  stop_loss: number | null;
  status: 'ACTIVE' | 'WAITING' | 'INVALIDATED';
  bias_reasoning: string;
  killzone: string;
  ai_provider: string;
  ai_model: string;
}

export interface SignalUpdated {
  signal_id: string;
  update_type: 'CONFIRMATION' | 'INVALIDATION' | 'TARGET_HIT' | 'STOP_HIT';
  target_index?: number;
}

export interface MarketBrief {
  content: string;
  timestamp: string;
  killzone?: string | null;
  briefId?: number | null;
  session?: string | null;
  isWeekly?: boolean;
}

// Summary row returned by the `list_signal_sessions` history action: one entry
// per DDMMYY+ABBR signal-code group, newest-first.
export interface SignalSessionSummary {
  session: string;
  killzone: string | null;
  count: number;
  latest: string | null;
}

// Lightweight signal row returned by the `list_signals` history action. The
// full record (targets, reasoning, …) is fetched on demand via `get_signal`.
export interface SignalSummary {
  signal_id: string;
  signal_code: string;
  signal_type: 'LONG' | 'SHORT';
  status: SignalModel['status'];
  killzone: string | null;
  confidence?: string | null;
  timestamp: string | null;
}

export interface MarketHolidayEvent {
  date: string;           // "YYYY-MM-DD"
  name: string;           // e.g. "Good Friday"
  type: string;           // e.g. "CLOSED", "EARLY_CLOSE", "LOW_LIQUIDITY"
  reason: string;         // e.g. "US markets closed for Good Friday"
  exchange: string;       // exchange identifier
}

export interface PriceTick {
  price: number;
  timestamp: string;
}

export interface DepthLevel {
  p: number;
  bs: number;
  as: number;
}

export interface DepthSnapshotEvent {
  t: number;
  mid: number | null;
  levels: DepthLevel[];
}

export type UOASeverity = 'LOW' | 'MEDIUM' | 'HIGH' | 'EXTREME';
export type UOASignalType = 'BLOCK' | 'SPIKE' | 'UNUSUAL_RATIO' | 'ACCUMULATION';
export type UOABias = 'BULLISH' | 'BEARISH' | 'NEUTRAL';

export interface UOAEvent {
  event_id: string;
  timestamp: string;
  strike: number | null;
  strike_display: string;
  option_type: 'CALL' | 'PUT';
  signal_type: UOASignalType;
  volume: number;
  delta: number;
  bias: UOABias;
  premium: number;
  severity: UOASeverity;
  adv_multiple: number;
  dte: number;
  details?: string;
}
