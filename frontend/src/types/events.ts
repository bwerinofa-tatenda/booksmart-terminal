/**
 * Wire event types — generated from `contract/ws_contract.json` (normative) +
 * `serializers.py` field names. NEVER from data-contracts.md (stale).
 *
 * Wire-shape rule (§4.3): broadcast events are FLAT `{eventType, ...fields}`;
 * HELLO alone nests under `data` and is unwrapped by the worker so subscribers
 * see it flat too. REPLY (`{eventType:'REPLY', reqId, ok, data|error}`) is not a
 * subscribe target — it is correlated by `rpc.ts`.
 *
 * Nested objects/arrays cross the seam typed `unknown` (§4.8 r2) and are
 * validated by the guards in `types/guards.ts`; the typed nested SHAPES those
 * guards produce are declared at the bottom of this file.
 */

import type { HelloData } from './hello';

/**
 * Every broadcast event key of `ws_contract.events`, in the file's own order.
 * Deliberately not given a count here: the previous wording said "the exact 29"
 * and would have gone stale the moment P6 appended another, and
 * `services/mock/fixtures/contract.test.ts` already asserts the length against
 * the contract, which a comment cannot.
 */
export const CONTRACT_EVENT_TYPES = [
  'HELLO',
  'TRADE',
  'PRICE_TICK',
  'DELTA',
  'SVI',
  'SVI_ALERT',
  'ABSORPTION',
  'SWEEP',
  'LIQUIDITY_MARKER',
  'LIQUIDITY_KEY_LEVEL',
  'ECONOMIC_CALENDAR',
  'HEDGING_PRESSURE',
  'MARKET_BRIEF',
  'MARKET_HOLIDAY',
  'UOA',
  'DEPTH_SNAPSHOT',
  'OPTIONS_STATUS',
  'UOA_STATUS',
  'LARGE_TRADE',
  'LARGE_TRADE_FT',
  'VOLUME_PROFILE',
  'COB_SNAPSHOT',
  'REGIME_UPDATE',
  'LEVEL_REACTION',
  'OPTIONS_LADDER',
  'KILLZONE_UPDATE',
  'REGIME_TRANSITION',
  'EPISODE',
  'NEWS_STATE',
  'OUTLOOK',
  'SPECIALIST_CYCLE',
] as const;

export type ContractEventType = (typeof CONTRACT_EVENT_TYPES)[number];

const CONTRACT_EVENT_SET: ReadonlySet<string> = new Set(CONTRACT_EVENT_TYPES);

/** @public — contract-mirror guard (parallels `isReplyFrame`): validates a wire
 *  string against the normative contract event set. */
export function isContractEventType(v: unknown): v is ContractEventType {
  return typeof v === 'string' && CONTRACT_EVENT_SET.has(v);
}

type Side = 'BUY' | 'SELL' | string;

/* -- flat wire payloads (nested objects/arrays typed `unknown`) ----------- */

/** @public — flat wire payload; mirrored by WireEventMap (contract surface). */
export interface HelloEvent extends HelloData {
  eventType: 'HELLO';
}

export interface TradeEvent {
  eventType: 'TRADE';
  instrument: string;
  /** ISO string; parsed to epoch ONCE in the worker/consumer (P4a). */
  exchange_timestamp: string;
  price: number;
  volume: number;
  side: Side;
  trade_id: string | number;
}

export interface PriceTickEvent {
  eventType: 'PRICE_TICK';
  price: number;
  timestamp: number;
}

/** @public — flat wire payload; mirrored by WireEventMap (contract surface). */
export interface DeltaEvent {
  eventType: 'DELTA';
  instrument: string;
  timestamp: number;
  /** nested — `DeltaTimeframes` via `parseDeltaTimeframes`. */
  timeframes: unknown;
  /** legacy field: carries killzone CVD (§4.3 quirk) — v2 ignores it. */
  session_cvd: number;
  killzone_cvd: number;
  full_session_cvd: number;
}

/** @public — flat wire payload; mirrored by WireEventMap (contract surface). */
export interface SviEvent {
  eventType: 'SVI';
  instrument: string;
  timestamp: number;
  bucket_volume: number;
  buckets_completed: number;
  bucket_duration_seconds: number;
  signed_imbalance: number;
  signed_pressure_short: number;
  signed_pressure_long: number;
  signed_pressure_ema: number;
  /** Buy share of the last three CLOSED buckets' volume. Every closed bucket
   *  carries the same volume, so this is equally the mean of their three buy
   *  shares; do not read it as volume-weighted in contrast to a mean, because
   *  here the two are the same number. `null` until a bucket has closed, and
   *  absent on a backend predating the field. */
  composition_buy_pct: number | null;
  cum_signed_volume: number;
  persistence_lag1: number;
  persistence_lag_k: number;
  run_length: number;
  sign_flip_rate: number;
  imbalance_dispersion: number;
  lead_corr_k: number;
  pressure_price_divergence: boolean;
  flow_regime: string;
  window_seconds: number;
  sample_count: number;
  window_fill_pct: number;
}

/** @public — flat wire payload; mirrored by WireEventMap (contract surface). */
export interface SviAlertEvent {
  eventType: 'SVI_ALERT';
  instrument: string;
  timestamp: number;
  flow_regime: string;
  previous_regime: string;
  signed_pressure_short: number;
  persistence_lag1: number;
  message: string;
  window_seconds: number;
}

export interface AbsorptionEvent {
  eventType: 'ABSORPTION';
  price_level: number;
  volume: number;
  side: Side;
  timestamp: number;
  /** ISO string, or null on a legacy row; the chart's x-anchor, parsed by `absorptionTs`
   *  (D456). Deliberately outside EPOCH_FIELDS, same as TRADE's `exchange_timestamp`. */
  last_trade_time: string | null;
  time_window_ms: number;
  aggressor_trades: number;
  detection_method: string;
  threshold_used: number;
  price_impact: number;
  volume_delta_ratio: number;
  /** nested array — opaque to P2. */
  measurement_windows_minutes: unknown;
}

export interface SweepEvent {
  eventType: 'SWEEP';
  price_level: number;
  volume: number;
  side: Side;
  timestamp: number;
  time_window_ms: number;
  aggressor_trades: number;
  detection_method: string;
  threshold_used: number;
  price_impact: number;
  volume_delta_ratio: number;
}

export interface LiquidityMarkerEvent {
  eventType: 'LIQUIDITY_MARKER';
  event_type: string;
  side: Side;
  price_level: number;
  timestamp: number;
  volume_delta: number;
  volume_before: number;
  volume_after: number;
  at_key_level: boolean;
  bucket_start: number;
  bucket_end: number;
  order_count: number;
  stacking_count: number;
  pulling_count: number;
  dominant: string;
  implication: string;
  size_bucket: string;
  window_seconds: number;
  // F16's five-state read, and the distance that decides it before fill versus
  // cancel does. Nullable because history serves the field rather than
  // defaulting it: a NULL marker_state marks a row written by the four-way sign
  // flip, so a client can split on the scheme instead of pooling opposite labels.
  marker_state: string | null;
  distance_ticks: number | null;
  // No sample_count. The live marker stopped carrying one when F14 took MBO
  // off this book; history rows keep the field, because old rows have one.
}

export interface LiquidityKeyLevelEvent {
  eventType: 'LIQUIDITY_KEY_LEVEL';
  price_zone: number;
  zone_width_ticks: number;
  avg_volume: number;
  role: string;
  event_type: string;
  persistence_pct: number;
  distance_ticks: number;
}

/** @public — flat wire payload; mirrored by WireEventMap (contract surface). */
export interface EconomicCalendarEvent {
  eventType: 'ECONOMIC_CALENDAR';
  event_date: string;
  event_time: string;
  country: string;
  event_name: string;
  impact: string;
  // The live serializer always emits null (serializers.py — the backend has no
  // actual/forecast/previous yet); mock/live share the nullable shape.
  actual: string | null;
  forecast: string | null;
  previous: string | null;
}

/** @public — flat wire payload; mirrored by WireEventMap (contract surface). */
export interface HedgingPressureEvent {
  eventType: 'HEDGING_PRESSURE';
  score: number;
  direction: string;
  regime: string;
  regime_intensity: number;
  call_wall_strike: number;
  put_wall_strike: number;
  narrative: string;
  timestamp: number;
}

/** @public — flat wire payload; mirrored by WireEventMap (contract surface). */
export interface MarketBriefEvent {
  eventType: 'MARKET_BRIEF';
  content: string;
  timestamp: number;
  briefId: string;
  isWeekly: boolean;
}

/** @public — flat wire payload; mirrored by WireEventMap (contract surface). */
export interface MarketHolidayEvent {
  eventType: 'MARKET_HOLIDAY';
  date: string;
  name: string;
  type: string;
  reason: string;
  exchange: string;
}

/** @public — flat wire payload; mirrored by WireEventMap (contract surface). */
export interface UoaEvent {
  eventType: 'UOA';
  event_id: string;
  timestamp: number;
  symbol: string;
  underlying: string;
  strike: number;
  strike_display: string;
  expiry: string;
  option_type: string;
  signal_type: string;
  volume: number;
  session_volume: number | null;
  open_interest: number;
  volume_oi_ratio: number | null;
  adv_multiple: number;
  delta: number;
  premium: number;
  trade_side: string;
  dte: number;
  moneyness: string;
  severity: string;
  bias: string;
  /** nested — opaque pass-through to P8. */
  details: unknown;
}

/** @public — flat wire payload; mirrored by WireEventMap (contract surface). */
export interface DepthSnapshotEvent {
  eventType: 'DEPTH_SNAPSHOT';
  t: number;
  mid: number;
  /** nested array — subscribed NOWHERE in v2 (§2.2.1); opaque. */
  levels: unknown;
}

/** @public — flat wire payload; mirrored by WireEventMap (contract surface). */
export interface OptionsStatusEvent {
  eventType: 'OPTIONS_STATUS';
  connected: boolean;
  message: string;
}

/** @public — flat wire payload; mirrored by WireEventMap (contract surface). */
export interface UoaStatusEvent {
  eventType: 'UOA_STATUS';
  degraded: boolean;
  message: string;
  /** nested array — opaque. */
  supported_signals: unknown;
}

export interface LargeTradeEvent {
  eventType: 'LARGE_TRADE';
  ts: number;
  instrument: string;
  price: number;
  volume: number;
  side: Side;
  threshold: number;
  trade_id: string | number;
}

export interface LargeTradeFtEvent {
  eventType: 'LARGE_TRADE_FT';
  ts: number;
  instrument: string;
  side: Side;
  stage: string;
  volume_total: number;
  threshold: number;
  contributing_trades: number;
  originating_trade_id: string | number;
  window_start: number;
  window_end: number;
}

export interface VolumeProfileEvent {
  eventType: 'VOLUME_PROFILE';
  ts: number;
  instrument: string;
  poc: number;
  poc_volume: number;
  poc_delta: number;
  vah: number;
  val: number;
  value_area_pct: number;
  session_high: number;
  session_low: number;
  /** nested array — `Hvn[]` via `parseHvns`. */
  hvns: unknown;
  /** nested object|null — `PriorDay` via `parsePriorDay`. */
  prior_day: unknown;
  /** nested array — `VpBin[]` via `parseVpBins`. Optional because a backend older than
   *  VP/DP V1 sends the frame without it (`serializers.py:728`). */
  price_buckets?: unknown;
}

export interface CobSnapshotEvent {
  eventType: 'COB_SNAPSHOT';
  ts: number;
  instrument: string;
  mid: number;
  /** nested array — `CobBin[]` via `parseCobBins`. */
  bins: unknown;
  /** nested array — opaque to P2 (consumed P4b/P7). */
  blocks: unknown;
  /** #144 — the `block_min_size` gate every block above cleared (`cob.py:108`), so the
   *  COB gear can flag a MIN BLOCK SIZE that excludes nothing. `unknown`: absent on any
   *  backend older than #144, which the consumer reads as "floor unknown". */
  block_min_size: unknown;
  /** The product's signal floor; `+RESTING` and BLK count only blocks at or above it
   *  (D619). Absent on an older backend, which leaves both flags off. */
  signal_block_min_size?: unknown;
  /** nested object — `CobBalance` via `parseCobBalance`. */
  balance: unknown;
  /** nested object — `CobRegime` via `parseCobRegime`. */
  regime: unknown;
}

/** @public — flat wire payload; mirrored by WireEventMap (contract surface). */
export interface RegimeUpdateEvent {
  eventType: 'REGIME_UPDATE';
  ts: number;
  instrument: string;
  /** nested — `RegimeTimeframes` via `parseRegimeTimeframes`. */
  timeframes: unknown;
  /** nested array — `RegimeDetectorAnchor[]` via `parseRegimeAnchors`. Absent on any
   *  backend older than #109, which the consumer reads as "fall back to history". */
  anchors: unknown;
}

export interface LevelReactionEvent {
  eventType: 'LEVEL_REACTION';
  ts: number;
  instrument: string;
  level_price: number;
  tier: string;
  kind: string;
  state: string;
  prev_state: string;
  outcome: string | null;
  naked: boolean;
}

export interface OptionsLadderEvent {
  eventType: 'OPTIONS_LADDER';
  ts: number;
  instrument: string;
  spot: number;
  basis: number;
  oi_coverage: number | null;
  gex_basis: string;
  /** nested object — `LadderBuckets` via `parseLadderBuckets`. */
  buckets: unknown;
}

/** @public — flat wire payload; mirrored by WireEventMap (contract surface). */
export interface KillzoneUpdateEvent {
  eventType: 'KILLZONE_UPDATE';
  ts: number;
  /** current trading session (SYDNEY|ASIA|LONDON|NEW_YORK) — always present. */
  name: string;
  /** market tristate (#112): `"open"` | `"break"`. There is no `"closed"` frame —
   *  an extended closure publishes nothing, which is what the client already reads
   *  as closed. `useMarketState` still tolerates it being ABSENT (a pre-#112 backend
   *  under a partial rollout) and reads that as `"open"`: the old loop only ever
   *  published while the gate was open. */
  phase: string;
  /** ISO — end of the CURRENT scheduled break; null unless `phase === "break"`.
   *  Stays an ISO string on the wire: the worker's `normalizeFrame` coerces only
   *  `ts`/`timestamp`. */
  resumesAt: string | null;
}

/** @public — flat wire payload; mirrored by WireEventMap (contract surface). */
export interface RegimeTransitionEvent {
  eventType: 'REGIME_TRANSITION';
  /** ISO string; the P14 ribbon coerces it to epoch via `lib/historyRow` (the worker's
   *  normalizeFrame coerces only `ts`/`timestamp`, so `created_at` stays ISO on the wire —
   *  identical to the `regime_transitions` history cursor). */
  created_at: string;
  axis: string;
  window: string;
  previous_label: string;
  new_label: string;
  kind: string;
  magnitude: number | null;
  vol_regime: string | null;
  window_fill_pct: number | null;
  confirmed_minutes: number;
  /** How long the PREVIOUS label was held, in minutes — the detector's constant K lives in
   *  `confirmed_minutes` and is NOT a hold. null wherever the backend cannot know it: out of
   *  a label seeded at boot or after a NO-READ gap, and on every row predating migration
   *  0027 (no backfill is possible). Render "—"; never substitute a client-side value. */
  held_minutes: number | null;
  grade: string | null;
  /** JSON STRING (the C1_VOL/C3_FLOW/C4_BRIEF/grade record) or null; client parses. */
  conjunction_json: string | null;
  /** Always false on the LIVE wire (the advisory decision is made downstream of this
   *  read-only bridge, at persist time) — the ✉ tick surfaces on history reload. */
  advisory_sent: boolean;
}

/** @public — flat wire payload; mirrored by WireEventMap (contract surface). */
export interface EpisodeEvent {
  eventType: 'EPISODE';
  /** ISO string, carrying the row's `resolved_at`. The name is `ts` on purpose:
   *  the worker's `normalizeFrame` and `lib/historyRow` coerce `ts`/`timestamp`
   *  UNCONDITIONALLY, and `tapeEvent` reads the stamp through `finiteNumber`,
   *  which returns null for a string and SKIPS the row. Shipped as
   *  `resolved_at` the tape would silently drop every episode. The
   *  `pattern_episodes` history domain ships the identical field. */
  ts: string;
  instrument: string;
  /** STOP_RUN_RECLAIM, FAILED_BREAKOUT, LOADING_AGGRESSIVE, ... — the badge. */
  episode_type: string;
  /** LONG or SHORT, NOT buy/sell; the tape's shared side rule does not apply. */
  side: string;
  level_price: number | null;
  /** PROMOTED, INVALIDATED or EXPIRED — the `EpisodeVerdict` value. */
  verdict: string;
  /** ISO; stays a string on the wire (only `ts`/`timestamp` are coerced). */
  opened_at: string;
  duration_seconds: number | null;
  session_bucket: string | null;
  instant_regime: string | null;
  confirmed_regime: string | null;
  /**
   * `[[phase, iso], ...]` — the JSONB shape the writer already stores.
   *
   * Nullable, and it is the only one of the five nullable `pattern_episodes`
   * columns that was declared otherwise. `core/models.py:298` is a bare
   * `Column(JSONB)` with no `nullable=False`, `phaseChain` is written for a null,
   * and the suite asserts that a null renders an em dash — so the runtime already
   * handles a value the type said could not arrive. No stored row is null today,
   * because the writer at `core/models.py:792` always builds a list; the type is
   * the contract a later consumer reads before writing a `.map()` over it.
   */
  transitions: [string, string][] | null;
}

/**
 * The news store's whole window in one frame, not an event.
 *
 * Both lists are authoritative and replace what the chart holds: a released print
 * arrives under the natural key it was scheduled with, and a row that has left the
 * window is expressed by its absence. Nested arrays cross the wire as `unknown`
 * (§4.8 r2), parsed by `applyNewsState`.
 *
 * @public — flat wire payload; mirrored by WireEventMap (contract surface).
 */
export interface NewsStateEvent {
  eventType: 'NEWS_STATE';
  /** `[{key, name, country, ts, actual, forecast, previous, impact}, ...]`, ascending. */
  events: unknown;
  /** `[{key, title, ts}, ...]`, newest first. */
  headlines: unknown;
}

/** @public — flat wire payload; mirrored by WireEventMap (contract surface). */
export interface OutlookEvent {
  eventType: 'OUTLOOK';
  ts: number;
  /** `outlook_runs.id`; null until the run row is written. */
  id: number | null;
  frame: '30m' | '4h';
  trigger: 'scheduled' | 'on_demand';
  status: 'answered' | 'no_answer' | 'unavailable' | 'failed';
}

/** @public — flat wire payload; mirrored by WireEventMap (contract surface). */
export interface SpecialistCycleEvent {
  eventType: 'SPECIALIST_CYCLE';
  ts: number;
  cycleId: string;
  cycleMode: string;
}

/**
 * Maps each contract event type to its flat wire payload.
 * @public — the contract-mirror mapped type; anchors the `*Event` interface
 * surface (each is referenced here) as intentional public contract API.
 */
export interface WireEventMap {
  HELLO: HelloEvent;
  TRADE: TradeEvent;
  PRICE_TICK: PriceTickEvent;
  DELTA: DeltaEvent;
  SVI: SviEvent;
  SVI_ALERT: SviAlertEvent;
  ABSORPTION: AbsorptionEvent;
  SWEEP: SweepEvent;
  LIQUIDITY_MARKER: LiquidityMarkerEvent;
  LIQUIDITY_KEY_LEVEL: LiquidityKeyLevelEvent;
  ECONOMIC_CALENDAR: EconomicCalendarEvent;
  HEDGING_PRESSURE: HedgingPressureEvent;
  MARKET_BRIEF: MarketBriefEvent;
  MARKET_HOLIDAY: MarketHolidayEvent;
  UOA: UoaEvent;
  DEPTH_SNAPSHOT: DepthSnapshotEvent;
  OPTIONS_STATUS: OptionsStatusEvent;
  UOA_STATUS: UoaStatusEvent;
  LARGE_TRADE: LargeTradeEvent;
  LARGE_TRADE_FT: LargeTradeFtEvent;
  VOLUME_PROFILE: VolumeProfileEvent;
  COB_SNAPSHOT: CobSnapshotEvent;
  REGIME_UPDATE: RegimeUpdateEvent;
  LEVEL_REACTION: LevelReactionEvent;
  OPTIONS_LADDER: OptionsLadderEvent;
  KILLZONE_UPDATE: KillzoneUpdateEvent;
  REGIME_TRANSITION: RegimeTransitionEvent;
  EPISODE: EpisodeEvent;
  NEWS_STATE: NewsStateEvent;
  OUTLOOK: OutlookEvent;
  SPECIALIST_CYCLE: SpecialistCycleEvent;
}

/* -- consumed nested shapes (produced by the `types/guards.ts` guards) ----- */

/** DELTA timeframe keys (tracker.py TIMEFRAMES; §5 P2 DELTA-types pin). */
export const DELTA_TIMEFRAME_KEYS = [
  '5m',
  '10m',
  '15m',
  '30m',
  '1h',
  '4h',
  '8h',
] as const;
export type DeltaTimeframeKey = (typeof DELTA_TIMEFRAME_KEYS)[number];

/**
 * Axis-R verdict words, from `src/booksmart/indicators/delta/reward.py`.
 *
 * REWARDED    delta and returns share a sign and the move cleared the
 *             timeframe's returns floor.
 * UNREWARDED  same sign, but under the returns floor or exactly flat: the
 *             aggressors are right so far and price has not paid yet.
 * DIVERGENT   opposite signs, which is the absorption or exhaustion read.
 * FLAT        the window nets exactly zero, so there is no aggressor side and
 *             `side` is null.
 */
export const AXIS_R_VERDICTS = ['REWARDED', 'UNREWARDED', 'DIVERGENT', 'FLAT'] as const;
export type AxisRVerdict = (typeof AXIS_R_VERDICTS)[number];

/**
 * One timeframe's reward verdict, computed by the backend.
 *
 * The terminal renders this and does not recompute it. The delta floor it
 * turns on is the p95 of |net delta| per timeframe and per product, resolved
 * from `config/templates/*.yaml` in the process that owns the tape; a browser
 * has no way to know it. `below_floor` says the reading is real but under that
 * bar — an intensity marker, not a reason to withhold the verdict.
 */
export interface AxisR {
  verdict: AxisRVerdict;
  side: 'BUY' | 'SELL' | null;
  below_floor: boolean;
}

/**
 * The CUMULATIVE DELTA header badge's read of net aggressor pressure, computed
 * by the backend and carried on the 30m row alone.
 *
 * The threshold it turns on is the two-thirds quantile of |30m net delta| on
 * each product's own front month, measured over 2026-08-04 to 2026-08-24 and
 * resolved from `config/templates/*.yaml`: gold 200, ES 480, NQ 290. A browser
 * has no way to know that, which is why the badge used to compare against a
 * hardcoded product-blind 300 that no decision ever stood behind. D386.
 */
export const DELTA_STATES = ['BUYERS_PAYING', 'SELLERS_PAYING', 'BALANCED'] as const;
export type DeltaState = (typeof DELTA_STATES)[number];

export interface DeltaTimeframeRow {
  delta: number;
  buy_volume: number;
  sell_volume: number;
  imbalance: number;
  delta_rate: number;
  trade_count: number;
  returns_points: number | null;
  returns_pct: number | null;
  window_fill_pct: number;
  window_seconds: number;
  /** null when the axis cannot be evaluated on this row. */
  axis_r: AxisR | null;
  /**
   * null on the six rows that never carry it, and on the 30m row whenever the
   * window is too thin for the backend to judge. The header reads the second
   * case as WARMING UP; it never guesses BALANCED from a null.
   */
  delta_state: DeltaState | null;
}

export type DeltaTimeframes = Partial<Record<DeltaTimeframeKey, DeltaTimeframeRow>>;

/** REGIME_UPDATE rungs — nine fixed keys; either axis `null` = unfilled/off-ladder. */
export const REGIME_TIMEFRAME_KEYS = [
  '5m',
  '10m',
  '15m',
  '30m',
  '1h',
  '4h',
  '8h',
  '12h',
  '24h',
] as const;
export type RegimeTimeframeKey = (typeof REGIME_TIMEFRAME_KEYS)[number];

export interface RegimeRow {
  price_regime: string | null;
  vol_regime: string | null;
  returns_points: number | null;
  range_points: number | null;
}

export type RegimeTimeframes = Partial<Record<RegimeTimeframeKey, RegimeRow>>;

/**
 * REGIME_UPDATE.anchors — one entry per monitored (axis, window) pair, straight from
 * `RegimeTransitionDetector.confirmed_anchors()` (#109). Distinct from the ribbon's rendered
 * `RegimeAnchor`: this is what the DETECTOR has confirmed, which during a pending streak
 * legitimately differs from the ladder's live label — hence `confirmed_label` travelling
 * beside the stamp, so a consumer can refuse to date the wrong label.
 *
 * Pairs the detector has not read yet are ABSENT from the array, never present-with-nulls.
 */
export interface RegimeDetectorAnchor {
  axis: 'PRICE' | 'VOL';
  window: RegimeTimeframeKey;
  confirmed_label: string;
  /**
   * Epoch SECONDS — the wire sends ISO and `parseRegimeAnchors` coerces, so it shares a unit
   * with `RegimeTransitionRow.createdAt` and the two paths cannot drift on it. `null` = the
   * label was SEEDED (boot / NO-READ recovery) and its start is genuinely unknown.
   */
  label_started: number | null;
  /**
   * Epoch SECONDS, and present ONLY while `label_started` is null: when the label was seeded
   * (boot / NO-READ recovery). A LOWER BOUND on the hold, never the hold — the label was
   * already in force when the detector started looking. Render it as a bound ("≥3h"); a bare
   * "—" after every restart reads the same as a pair the detector cannot speak about at all.
   */
  label_seeded_at: number | null;
}

export interface WallRef {
  strike: number;
  gex: number;
}

export interface LadderRung {
  strike: number;
  gex: number;
}

export interface LadderHedging {
  score: number;
  direction: string;
  regime: string;
  regime_intensity: number;
  /** opaque component dict — rendered dynamically from whatever keys arrive (§4.3). */
  components: Record<string, unknown>;
}

/** Why a `zero_gamma` is null. `one_sided` is a fact about the book (the profile
 * ran and found no sign change); the rest are facts about the code path. */
export const ZERO_GAMMA_STATUSES = [
  'ok',
  'one_sided',
  'no_contribs',
  'not_computed',
  'bad_spot',
] as const;
export type ZeroGammaStatus = (typeof ZERO_GAMMA_STATUSES)[number];

export interface LadderBucket {
  net_gex: number;
  gross_gex: number;
  call_wall: WallRef | null;
  put_wall: WallRef | null;
  zero_gamma: number | null;
  zero_gamma_status: ZeroGammaStatus | null;
  pc_ratio: number | null;
  ladder: readonly LadderRung[];
  hedging: LadderHedging;
  /** Non-null when the bucket has no weighable basis (B3); the page shows it. */
  unavailable_reason: string | null;
}

/** Overlapping DTE scopes (§4.3); empty scopes are OMITTED (absent = honest "—"). */
export const LADDER_BUCKET_KEYS = ['all', '0dte', '1dte', 'weekly', 'monthly'] as const;
export type LadderBucketKey = (typeof LADDER_BUCKET_KEYS)[number];
export type LadderBuckets = Partial<Record<LadderBucketKey, LadderBucket>>;

export interface CobBin {
  price: number;
  bid: number;
  ask: number;
}

export interface CobBalance {
  bid_pct: number | null;
  near_bid_pct: number | null;
}

export interface CobRegime {
  state: string | null;
  confidence: number | null;
  /** Ticks of book centre-of-mass drift; the statistic that decided `state`. */
  shiftTicks: number | null;
  /** Which statistic that is: 'avg' (signed) or 'max' (unsigned). */
  shiftBasis: string | null;
  /** Seconds `state` has held, measured server-side on the feed clock so the
   *  browser never subtracts its own. Null on an older backend. */
  dwellSeconds: number | null;
}

export interface Hvn {
  price: number;
  volume: number;
  delta: number;
}

export interface PriorDay {
  date: string;
  poc: number;
  vah: number;
  val: number;
}
