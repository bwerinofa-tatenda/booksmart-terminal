/**
 * Seeded fixture generators for EVERY broadcast event in `ws_contract.json`
 * (§5 P2). Each `build*` returns a FLAT `{eventType, ...fields}` payload whose
 * top-level keys equal exactly the contract's required set (HELLO is delivered
 * pre-unwrapped, matching the worker's `normalizeFrame`). GC-realistic values;
 * ES/NQ variants via `MOCK_PRODUCT_FACTS`.
 */

import type { ProductId } from '../../../products/registry';
import type { ContractEventType } from '../../../types/events';
import { CONTRACT_EVENT_TYPES } from '../../../types/events';
import type { ProductFacts } from '../../../types/hello';
import { pick, randFloat, randInt, roundTo, roundToTick, type Rng } from '../prng';
import { MOCK_SIGNAL_COUNT, mockSignalCode } from '../signalIds';

/* -- product facts (HELLO) ------------------------------------------------- */

const SESSIONS = [
  { name: 'SYDNEY', start_utc: '21:00', end_utc: '00:00' },
  { name: 'ASIA', start_utc: '00:00', end_utc: '07:00' },
  { name: 'LONDON', start_utc: '07:00', end_utc: '13:00' },
  { name: 'NEW_YORK', start_utc: '13:00', end_utc: '21:00' },
] as const;

const RETENTION_DAYS = {
  bars: null,
  volume_profile: null,
  delta: 30,
  svi: 30,
  events: 365,
  hedging: 365,
  uoa: 365,
  level_reactions: 730,
  signal_events: 730,
  options_strikes: 90,
} as const;

// The mock server's HELLO calendar, mirroring products/cme_holidays.py.
const MARKET_HOURS = {
  tz: 'America/New_York',
  open: '18:00',
  close: '17:00',
  holidays: [
    '2026-01-01',
    '2026-01-19',
    '2026-02-16',
    '2026-04-03',
    '2026-05-25',
    '2026-07-03',
    '2026-09-07',
    '2026-11-26',
    '2026-12-25',
  ],
} as const;

export const MOCK_PRODUCT_FACTS: Record<ProductId, ProductFacts> = {
  gc: {
    product_id: 'GC',
    root_symbol: 'GC',
    exchange: 'COMEX',
    name: 'COMEX Gold Futures',
    tick_size: 0.1,
    tick_value: 10.0,
    price_decimals: 1,
    contract: 'GCQ6',
    roll_epoch: null,
    market_hours: MARKET_HOURS,
    sessions: SESSIONS,
  },
  es: {
    product_id: 'ES',
    root_symbol: 'ES',
    exchange: 'CME',
    name: 'E-mini S&P 500',
    tick_size: 0.25,
    tick_value: 12.5,
    price_decimals: 2,
    contract: 'ESU6',
    roll_epoch: null,
    market_hours: MARKET_HOURS,
    sessions: SESSIONS,
  },
  nq: {
    product_id: 'NQ',
    root_symbol: 'NQ',
    exchange: 'CME',
    name: 'E-mini Nasdaq-100',
    tick_size: 0.25,
    tick_value: 5.0,
    price_decimals: 2,
    contract: 'NQU6',
    roll_epoch: null,
    market_hours: MARKET_HOURS,
    sessions: SESSIONS,
  },
};

const BASE_PRICE: Record<ProductId, number> = { gc: 2650, es: 5900, nq: 21000 };

function facts(product: ProductId): ProductFacts {
  return MOCK_PRODUCT_FACTS[product];
}

function basePrice(product: ProductId, rng: Rng): number {
  const f = facts(product);
  const drift = randFloat(rng, -1, 1) * BASE_PRICE[product] * 0.001;
  return roundToTick(BASE_PRICE[product] + drift, f.tick_size);
}

function instrumentOf(product: ProductId): string {
  return facts(product).contract;
}

const SIDES = ['BUY', 'SELL'] as const;
const FLOW_REGIMES = [
  'TRENDING_LONG',
  'TRENDING_SHORT',
  'DRIFT_LONG',
  'DRIFT_SHORT',
  'ABSORBING',
  'CHOPPY',
  'NEUTRAL',
  'WARMING_UP',
] as const;

/* -- HELLO ----------------------------------------------------------------- */

export function buildHello(product: ProductId): Record<string, unknown> {
  return {
    eventType: 'HELLO',
    product: facts(product),
    server: { ws_contract: 2, retention_days: { ...RETENTION_DAYS } },
  };
}

/* -- per-event builders (exact contract keys) ------------------------------ */

function buildTrade(product: ProductId, rng: Rng): Record<string, unknown> {
  const f = facts(product);
  return {
    eventType: 'TRADE',
    instrument: instrumentOf(product),
    exchange_timestamp: new Date().toISOString(),
    price: roundToTick(basePrice(product, rng), f.tick_size),
    volume: randInt(rng, 1, 25),
    side: pick(rng, SIDES),
    trade_id: `T${randInt(rng, 100000, 999999)}`,
  };
}

function buildPriceTick(product: ProductId, rng: Rng): Record<string, unknown> {
  const f = facts(product);
  return {
    eventType: 'PRICE_TICK',
    price: roundToTick(basePrice(product, rng), f.tick_size),
    timestamp: Math.floor(Date.now() / 1000),
  };
}

/**
 * A plausible `axis_r` for the demo stream — NOT an implementation of the
 * verdict. That lives once, in `src/booksmart/indicators/delta/reward.py`, and
 * turns on per-product floors this process does not have. What is reproduced
 * here is only enough for the glyph on screen to agree with the numbers beside
 * it: the sign relation, and a magnitude cut that exercises the dim rendering.
 */
function mockAxisR(delta: number, rp: number | null, fill: number): Record<string, unknown> | null {
  if (fill < 0.5 || rp === null) return null;
  const below_floor = Math.abs(delta) < 400;
  if (delta === 0) return { verdict: 'FLAT', side: null, below_floor };
  const side = delta > 0 ? 'BUY' : 'SELL';
  if (Math.sign(delta) !== Math.sign(rp) && rp !== 0) {
    return { verdict: 'DIVERGENT', side, below_floor };
  }
  return { verdict: Math.abs(rp) >= 4 ? 'REWARDED' : 'UNREWARDED', side, below_floor };
}

function deltaRow(rng: Rng, filled = true): Record<string, unknown> {
  const buy = randInt(rng, 200, 5000);
  const sell = randInt(rng, 200, 5000);
  const returns_points = filled ? roundTo(randFloat(rng, -8, 8), 1) : null;
  const window_fill_pct = roundTo(filled ? randFloat(rng, 0.5, 1) : randFloat(rng, 0, 0.49), 2);
  return {
    delta: buy - sell,
    buy_volume: buy,
    sell_volume: sell,
    imbalance: roundTo((buy - sell) / (buy + sell), 3),
    delta_rate: randInt(rng, -400, 400),
    trade_count: randInt(rng, 50, 2000),
    returns_points,
    returns_pct: filled ? roundTo(randFloat(rng, -0.4, 0.4), 3) : null,
    window_fill_pct,
    window_seconds: 300,
    axis_r: mockAxisR(buy - sell, returns_points, window_fill_pct),
  };
}

/**
 * A plausible `delta_state` for the demo stream, on the same terms as
 * `mockAxisR` above: the real floor is per product and lives in the template,
 * and 200 is gold's. Enough for the header badge to agree with the 30m number
 * printed under it.
 */
function mockDeltaState(delta: number, fill: number): string | null {
  if (fill < 0.5) return null;
  if (delta >= 200) return 'BUYERS_PAYING';
  if (delta <= -200) return 'SELLERS_PAYING';
  return 'BALANCED';
}

function buildDelta(product: ProductId, rng: Rng): Record<string, unknown> {
  const timeframes: Record<string, unknown> = {};
  for (const tf of ['5m', '10m', '15m', '30m', '1h', '4h', '8h']) timeframes[tf] = deltaRow(rng);
  // 30m alone, mirroring the wire: the badge reads that row and the floor was
  // measured on it.
  const half = timeframes['30m'] as Record<string, unknown>;
  half.delta_state = mockDeltaState(half.delta as number, half.window_fill_pct as number);
  const full = randInt(rng, -20000, 20000);
  return {
    eventType: 'DELTA',
    instrument: instrumentOf(product),
    timestamp: Math.floor(Date.now() / 1000),
    timeframes,
    session_cvd: randInt(rng, -8000, 8000), // legacy (killzone cvd) — v2 ignores
    killzone_cvd: randInt(rng, -8000, 8000),
    full_session_cvd: full,
  };
}

function buildSvi(product: ProductId, rng: Rng): Record<string, unknown> {
  return {
    eventType: 'SVI',
    instrument: instrumentOf(product),
    timestamp: Math.floor(Date.now() / 1000),
    bucket_volume: randInt(rng, 100, 800),
    buckets_completed: randInt(rng, 1, 40),
    bucket_duration_seconds: 60,
    signed_imbalance: roundTo(randFloat(rng, -1, 1), 3),
    signed_pressure_short: roundTo(randFloat(rng, -1, 1), 2),
    signed_pressure_long: roundTo(randFloat(rng, -1, 1), 2),
    signed_pressure_ema: roundTo(randFloat(rng, -1, 1), 2),
    // A share in 0..1, not a signed pressure. Kept off the extremes: three
    // consecutive buckets that are 95% one-sided is not a tape mock mode
    // should teach the eye to expect.
    composition_buy_pct: roundTo(randFloat(rng, 0.3, 0.7), 4),
    cum_signed_volume: randInt(rng, -5000, 5000),
    persistence_lag1: roundTo(randFloat(rng, -1, 1), 2),
    persistence_lag_k: roundTo(randFloat(rng, -1, 1), 2),
    run_length: randInt(rng, 0, 20),
    sign_flip_rate: roundTo(randFloat(rng, 0, 1), 2),
    imbalance_dispersion: roundTo(randFloat(rng, 0, 1), 2),
    lead_corr_k: roundTo(randFloat(rng, -1, 1), 2),
    pressure_price_divergence: rng() < 0.2,
    flow_regime: pick(rng, FLOW_REGIMES),
    window_seconds: 1800,
    sample_count: randInt(rng, 10, 400),
    window_fill_pct: roundTo(randFloat(rng, 0.3, 1), 2),
  };
}

function buildSviAlert(product: ProductId, rng: Rng): Record<string, unknown> {
  return {
    eventType: 'SVI_ALERT',
    instrument: instrumentOf(product),
    timestamp: Math.floor(Date.now() / 1000),
    flow_regime: pick(rng, FLOW_REGIMES),
    previous_regime: pick(rng, FLOW_REGIMES),
    signed_pressure_short: roundTo(randFloat(rng, -1, 1), 2),
    persistence_lag1: roundTo(randFloat(rng, -1, 1), 2),
    message: 'Flow regime transition detected',
    window_seconds: 1800,
  };
}

function buildAbsorption(product: ProductId, rng: Rng): Record<string, unknown> {
  const f = facts(product);
  const stamp = Math.floor(Date.now() / 1000);
  return {
    eventType: 'ABSORPTION',
    price_level: roundToTick(basePrice(product, rng), f.tick_size),
    volume: randInt(rng, 300, 3000),
    side: pick(rng, SIDES),
    timestamp: stamp,
    // Held apart from `timestamp` for the same reason the history mock holds them apart:
    // collapsing the two makes the anchor untestable through the mock route (D456).
    last_trade_time: new Date((stamp - randInt(rng, 5, 600)) * 1000).toISOString(),
    time_window_ms: randInt(rng, 500, 5000),
    aggressor_trades: randInt(rng, 5, 120),
    detection_method: 'volume_delta',
    threshold_used: randInt(rng, 200, 800),
    price_impact: roundTo(randFloat(rng, 0, 3), 2),
    volume_delta_ratio: roundTo(randFloat(rng, 0, 5), 2),
    measurement_windows_minutes: [1, 5, 15],
  };
}

function buildSweep(product: ProductId, rng: Rng): Record<string, unknown> {
  const f = facts(product);
  return {
    eventType: 'SWEEP',
    price_level: roundToTick(basePrice(product, rng), f.tick_size),
    volume: randInt(rng, 300, 3000),
    side: pick(rng, SIDES),
    timestamp: Math.floor(Date.now() / 1000),
    time_window_ms: randInt(rng, 200, 3000),
    aggressor_trades: randInt(rng, 5, 120),
    detection_method: 'sweep_detector',
    threshold_used: randInt(rng, 200, 800),
    price_impact: roundTo(randFloat(rng, 0, 4), 2),
    volume_delta_ratio: roundTo(randFloat(rng, 0, 5), 2),
  };
}

export const MARKER_STATES = [
  'DEFENDED_LEVEL',
  'MAGNET_TARGET',
  'ABSORPTION',
  'PULL_UNFILLED',
  'INTEREST_FADING',
] as const;

function buildLiquidityMarker(product: ProductId, rng: Rng): Record<string, unknown> {
  const f = facts(product);
  const eventType = pick(rng, ['STACKING', 'PULLING'] as const);
  const delta = randInt(rng, 50, 2000) * (eventType === 'PULLING' ? -1 : 1);
  return {
    eventType: 'LIQUIDITY_MARKER',
    event_type: eventType,
    side: pick(rng, SIDES),
    price_level: roundToTick(basePrice(product, rng), f.tick_size),
    timestamp: Math.floor(Date.now() / 1000),
    volume_delta: delta,
    volume_before: randInt(rng, 100, 3000),
    volume_after: randInt(rng, 100, 3000),
    at_key_level: rng() < 0.4,
    bucket_start: roundToTick(basePrice(product, rng) - f.tick_size, f.tick_size),
    bucket_end: roundToTick(basePrice(product, rng) + f.tick_size, f.tick_size),
    order_count: randInt(rng, 1, 40),
    stacking_count: randInt(rng, 0, 20),
    pulling_count: randInt(rng, 0, 20),
    dominant: pick(rng, ['BID', 'ASK'] as const),
    // BULLISH/BEARISH/NEUTRAL, which is what the producer emits and what the
    // badge colours on. The old SUPPORT/RESISTANCE pair was the four-way
    // vocabulary and no longer appears anywhere: all 64,050 stored rows carry
    // one of these three.
    implication: pick(rng, ['BULLISH', 'BEARISH', 'NEUTRAL'] as const),
    size_bucket: pick(rng, ['SMALL', 'MEDIUM', 'LARGE'] as const),
    window_seconds: 60,
    marker_state: pick(rng, MARKER_STATES),
    distance_ticks: randInt(rng, 0, 40),
  };
}

function buildLiquidityKeyLevel(product: ProductId, rng: Rng): Record<string, unknown> {
  const f = facts(product);
  return {
    eventType: 'LIQUIDITY_KEY_LEVEL',
    price_zone: roundToTick(basePrice(product, rng), f.tick_size),
    zone_width_ticks: randInt(rng, 1, 8),
    avg_volume: randInt(rng, 500, 8000),
    role: pick(rng, ['support', 'resistance', 'contested'] as const),
    event_type: pick(rng, ['NEW_LEVEL', 'STRENGTHENED', 'LEVEL_REMOVED'] as const),
    persistence_pct: roundTo(randFloat(rng, 0, 1), 2),
    distance_ticks: randInt(rng, 0, 200),
  };
}

function buildEconomicCalendar(_product: ProductId, rng: Rng): Record<string, unknown> {
  return {
    eventType: 'ECONOMIC_CALENDAR',
    event_date: new Date().toISOString().slice(0, 10),
    event_time: '13:30',
    country: pick(rng, ['US', 'EU', 'UK'] as const),
    event_name: pick(rng, ['CPI', 'NFP', 'FOMC', 'PPI'] as const),
    impact: pick(rng, ['HIGH', 'MEDIUM', 'LOW'] as const),
    actual: null, // live serializer always emits null (serializers.py:316) — match it
    forecast: `${roundTo(randFloat(rng, 0, 5), 1)}`,
    previous: `${roundTo(randFloat(rng, 0, 5), 1)}`,
  };
}

/** Legacy HEDGING_PRESSURE.direction is passed through `_map_hedging_direction`
 *  (serializers.py:323-332) which collapses STRONG_* → BULLISH/BEARISH — unlike the
 *  OPTIONS_LADDER bucket direction, which the engine passes through UNMAPPED
 *  (serializers.py:830-841, `_ladder_bucket_hedging`), so the strong tiers are the
 *  real wire there. Only this legacy event maps them away. */
function mappedHedgingDirection(score: number): string {
  const d = directionFromScore(score);
  if (d === 'STRONG_BULLISH') return 'BULLISH';
  if (d === 'STRONG_BEARISH') return 'BEARISH';
  return d;
}

function buildHedgingPressure(product: ProductId, rng: Rng): Record<string, unknown> {
  const f = facts(product);
  const score = roundTo(randFloat(rng, -1, 1), 2);
  return {
    eventType: 'HEDGING_PRESSURE',
    score,
    direction: mappedHedgingDirection(score),
    regime: pick(rng, ['PINNED', 'VOLATILE', 'NEUTRAL'] as const),
    regime_intensity: roundTo(randFloat(rng, 0, 1), 2),
    call_wall_strike: roundToTick(basePrice(product, rng) + 20, f.tick_size),
    put_wall_strike: roundToTick(basePrice(product, rng) - 20, f.tick_size),
    narrative: 'Dealers positioned for range',
    timestamp: Math.floor(Date.now() / 1000),
  };
}

function buildSignalCreated(product: ProductId, rng: Rng): Record<string, unknown> {
  // The SIGNAL_CREATED wire contract (ws_contract.json / SignalCreatedEvent) is the
  // MINIMAL shape; the exhaustive card fields + chart-pin price come from the
  // sessions→signals `get_signal` load, not this frame (parseSignalCard reads the full
  // set defensively when a full-branch backend does send it).
  return {
    eventType: 'SIGNAL_CREATED',
    signal_id: `SIG-${randInt(rng, 1000, 9999)}`,
    instrument: instrumentOf(product),
    signal_type: pick(rng, ['LONG', 'SHORT'] as const),
    timestamp: Math.floor(Date.now() / 1000),
  };
}

function buildSignalUpdated(product: ProductId, rng: Rng): Record<string, unknown> {
  // Target a loaded pool signal with the REAL lifecycle vocabulary (SignalUpdated
  // update_type ∈ CONFIRMATION/INVALIDATION/TARGET_HIT/STOP_HIT/REVERSED) so the
  // SignalBoard reducer actually transitions a card live (the pinned §5 P9 gate).
  // REVERSED is emitted by the backend on an opposing signal (ai/orchestrator.py
  // _invalidate_opposite_active) and is terminal → INVALIDATED.
  return {
    eventType: 'SIGNAL_UPDATED',
    signal_id: mockSignalCode(product, randInt(rng, 0, MOCK_SIGNAL_COUNT - 1)),
    update_type: pick(rng, ['CONFIRMATION', 'TARGET_HIT', 'INVALIDATION', 'STOP_HIT', 'REVERSED'] as const),
    target_index: randInt(rng, 0, 2),
  };
}

function buildMarketBrief(_product: ProductId, rng: Rng): Record<string, unknown> {
  // briefId is an INTEGER (serialize_market_brief → briefId=event.brief_id=model.id),
  // so the dedup `id == briefId` against the market_briefs summary ids can fire.
  return {
    eventType: 'MARKET_BRIEF',
    content: LIVE_BRIEF_MD,
    timestamp: Math.floor(Date.now() / 1000),
    briefId: randInt(rng, 100000, 999999),
    isWeekly: rng() < 0.15,
  };
}

/** Live brief markdown with the canonical ALL-CAPS sections (parseBrief happy path). */
const LIVE_BRIEF_MD = `# Market Brief

## PRIMARY HYPOTHESIS
Confidence: MEDIUM · Probability: 0.55

Price is holding the range into the NY session; flow leans constructive.

## KEY LEVELS & TRIGGERS
- Resistance at the session high; support at the developing VAL.
- Trigger on a confirmed break with delta.

## ACTION WINDOW
Valid through the NY session.`;

function buildMarketHoliday(_product: ProductId, rng: Rng): Record<string, unknown> {
  return {
    eventType: 'MARKET_HOLIDAY',
    date: new Date().toISOString().slice(0, 10),
    name: pick(rng, ['Independence Day', 'Thanksgiving', 'Christmas'] as const),
    type: 'FULL_CLOSE',
    reason: 'Exchange holiday',
    exchange: 'COMEX',
  };
}

function buildUoa(product: ProductId, rng: Rng): Record<string, unknown> {
  const f = facts(product);
  const optionType = pick(rng, ['CALL', 'PUT'] as const);
  const strike = roundToTick(basePrice(product, rng) + randInt(rng, -50, 50), f.tick_size);
  const dte = randInt(rng, 0, 30);
  const moneyness = pick(rng, ['ITM', 'ATM', 'OTM'] as const);
  // Real wire enums (serialize_uoa_event): signal_type ∈ SPIKE/BLOCK/OTM
  // (the _UOA_SIGNAL_TYPE_MAP image), trade_side ∈ BUY/SELL, bias derived from
  // option_type+trade_side, details a STRING — NOT SWEEP/SPLIT, ASK/BID/MID, {obj}.
  const tradeSide = pick(rng, ['BUY', 'SELL'] as const);
  const bias =
    tradeSide === 'BUY'
      ? optionType === 'CALL' ? 'BULLISH' : 'BEARISH'
      : optionType === 'CALL' ? 'BEARISH' : 'BULLISH';
  return {
    eventType: 'UOA',
    event_id: `UOA-${randInt(rng, 100000, 999999)}`,
    timestamp: Math.floor(Date.now() / 1000),
    symbol: `${f.root_symbol} ${optionType} ${strike}`,
    underlying: f.root_symbol,
    strike,
    strike_display: `${strike}`,
    expiry: new Date(Date.now() + 86400000 * randInt(rng, 0, 30)).toISOString().slice(0, 10),
    option_type: optionType,
    signal_type: pick(rng, ['SPIKE', 'BLOCK', 'OTM'] as const),
    volume: randInt(rng, 200, 8000),
    session_volume: randInt(rng, 200, 8000),
    open_interest: randInt(rng, 100, 20000),
    volume_oi_ratio: roundTo(randFloat(rng, 0.1, 8), 2),
    adv_multiple: roundTo(randFloat(rng, 1, 20), 1),
    delta: roundTo(randFloat(rng, -1, 1), 2),
    premium: randInt(rng, 50000, 5000000),
    trade_side: tradeSide,
    dte,
    moneyness,
    severity: pick(rng, ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL'] as const),
    bias,
    details: `${optionType} @ ${strike} | DTE: ${dte} | Moneyness: ${moneyness}`,
  };
}

function buildDepthSnapshot(product: ProductId, rng: Rng): Record<string, unknown> {
  const f = facts(product);
  const mid = roundToTick(basePrice(product, rng), f.tick_size);
  const levels = Array.from({ length: 10 }, (_, i) => ({
    price: roundToTick(mid + (i - 5) * f.tick_size, f.tick_size),
    bid: randInt(rng, 0, 500),
    ask: randInt(rng, 0, 500),
  }));
  return { eventType: 'DEPTH_SNAPSHOT', t: Math.floor(Date.now() / 1000), mid, levels };
}

function buildOptionsStatus(_product: ProductId, rng: Rng): Record<string, unknown> {
  return {
    eventType: 'OPTIONS_STATUS',
    connected: rng() > 0.1,
    message: 'Options feed nominal',
  };
}

function buildUoaStatus(_product: ProductId, rng: Rng): Record<string, unknown> {
  // Real backend (server.py:1160-1170) gates BOTH fields on `degraded`: degraded →
  // the fixed degraded message + the short ['SPIKE'] set; healthy → "" + [] (no
  // "scanner running" prose, no full signal list). Mirror it so the module's degraded
  // warn banner (which lists supported_signals) is wire-faithful in either state.
  const degraded = rng() < 0.15;
  return {
    eventType: 'UOA_STATUS',
    degraded,
    message: degraded ? 'Volume-spike mode: block trades unavailable' : '',
    supported_signals: degraded ? ['SPIKE'] : [],
  };
}

function buildLargeTrade(product: ProductId, rng: Rng): Record<string, unknown> {
  const f = facts(product);
  const threshold = randInt(rng, 20, 60);
  return {
    eventType: 'LARGE_TRADE',
    ts: Math.floor(Date.now() / 1000),
    instrument: instrumentOf(product),
    price: roundToTick(basePrice(product, rng), f.tick_size),
    volume: randInt(rng, threshold, threshold * 4),
    side: pick(rng, SIDES),
    threshold,
    trade_id: `LT${randInt(rng, 100000, 999999)}`,
  };
}

function buildLargeTradeFt(product: ProductId, rng: Rng): Record<string, unknown> {
  const start = Math.floor(Date.now() / 1000) - randInt(rng, 60, 300);
  const threshold = randInt(rng, 20, 60);
  return {
    eventType: 'LARGE_TRADE_FT',
    ts: Math.floor(Date.now() / 1000),
    instrument: instrumentOf(product),
    side: pick(rng, SIDES),
    stage: pick(rng, ['1m', '5m'] as const),
    volume_total: randInt(rng, threshold * 2, threshold * 8),
    threshold,
    contributing_trades: randInt(rng, 2, 20),
    originating_trade_id: `LT${randInt(rng, 100000, 999999)}`,
    window_start: start,
    window_end: start + randInt(rng, 60, 300),
  };
}

function buildVolumeProfile(product: ProductId, rng: Rng): Record<string, unknown> {
  const f = facts(product);
  const poc = roundToTick(basePrice(product, rng), f.tick_size);
  return {
    eventType: 'VOLUME_PROFILE',
    ts: Math.floor(Date.now() / 1000),
    instrument: instrumentOf(product),
    poc,
    poc_volume: randInt(rng, 5000, 40000),
    poc_delta: randInt(rng, -5000, 5000),
    vah: roundToTick(poc + randInt(rng, 5, 30) * f.tick_size, f.tick_size),
    val: roundToTick(poc - randInt(rng, 5, 30) * f.tick_size, f.tick_size),
    value_area_pct: 0.7,
    session_high: roundToTick(poc + randInt(rng, 20, 60) * f.tick_size, f.tick_size),
    session_low: roundToTick(poc - randInt(rng, 20, 60) * f.tick_size, f.tick_size),
    hvns: Array.from({ length: 3 }, () => ({
      price: roundToTick(poc + randInt(rng, -40, 40) * f.tick_size, f.tick_size),
      volume: randInt(rng, 2000, 15000),
      delta: randInt(rng, -3000, 3000),
    })),
    prior_day: {
      date: new Date(Date.now() - 86400000).toISOString().slice(0, 10),
      poc: roundToTick(poc - randInt(rng, -20, 20) * f.tick_size, f.tick_size),
      vah: roundToTick(poc + randInt(rng, 10, 40) * f.tick_size, f.tick_size),
      val: roundToTick(poc - randInt(rng, 10, 40) * f.tick_size, f.tick_size),
    },
  };
}

/**
 * The live `cob.block_min_size` per product (`LOCKED_PRODUCT_PARAMS`, `construction.py`).
 *
 * The mock carries the real spread rather than one shared number because the 100x gap IS
 * the thing #144's floor field exists for: on ES a MIN BLOCK SIZE of 500 excludes nothing,
 * on GC it excludes almost everything, and a mock that declared the same floor everywhere
 * could never show the inert-value warning behaving differently per product.
 *
 * Mock-only. The chart reads its floor off the wire (`overlayFloors.ts`), never from here,
 * so #145 leg 3 moving these leaves the live path correct and only makes the OFFLINE
 * harness optimistic — the direction that cannot cause a wrong on-screen claim.
 */
const COB_BLOCK_MIN_SIZE: Record<ProductId, number> = { gc: 20, es: 2000, nq: 50 };

function buildCobSnapshot(product: ProductId, rng: Rng): Record<string, unknown> {
  const f = facts(product);
  const mid = roundToTick(basePrice(product, rng), f.tick_size);
  const blockMinSize = COB_BLOCK_MIN_SIZE[product];
  const bins = Array.from({ length: 20 }, (_, i) => ({
    price: roundToTick(mid + (i - 10) * f.tick_size, f.tick_size),
    bid: randInt(rng, 0, 400),
    ask: randInt(rng, 0, 400),
  }));
  // Sizes are drawn FROM the floor up: `cob.py:108` cannot emit a block below it, so a
  // mock that declared 2000 while emitting 100-1500 would contradict its own payload
  // (the #110 incoherence class — a harness that shows a state live can never produce).
  const blocks = Array.from({ length: randInt(rng, 1, 4) }, () => ({
    price: roundToTick(mid + randInt(rng, -20, 20) * f.tick_size, f.tick_size),
    size: randInt(rng, blockMinSize, blockMinSize * 8),
    side: pick(rng, ['BID', 'ASK'] as const),
    age_s: randInt(rng, 1, 300),
  }));
  const bidPct = roundTo(randFloat(rng, 0.3, 0.7), 2);
  const regimeState = pick(
    rng,
    ['UNKNOWN', 'RANGE', 'UPTREND', 'DOWNTREND', 'BREAKOUT_IMMINENT', 'TRANSITIONAL'] as const,
  );
  // Basis and sign follow the label, per D490 §3.2: the shift published beside a
  // label is the statistic that label's own confidence formula consumed, so
  // 'max' is unsigned and 'avg' is signed. UNKNOWN precedes any evaluation, so
  // all three are null there, which is also the older-backend shape.
  const usesMax = regimeState === 'RANGE' || regimeState === 'BREAKOUT_IMMINENT';
  const shiftMagnitude = roundTo(randFloat(rng, 0.2, 7), 2);
  // UPTREND needs BOTH shifts above +trend_shift and DOWNTREND both below it,
  // so those two labels have a determined sign. TRANSITIONAL has an arm each way.
  const signedSign =
    regimeState === 'UPTREND' ? 1 : regimeState === 'DOWNTREND' ? -1 : pick(rng, [1, -1] as const);
  return {
    eventType: 'COB_SNAPSHOT',
    ts: Math.floor(Date.now() / 1000),
    instrument: instrumentOf(product),
    mid,
    bins,
    blocks,
    block_min_size: blockMinSize,
    signal_block_min_size: blockMinSize,
    balance: { bid_pct: bidPct, near_bid_pct: roundTo(randFloat(rng, 0.3, 0.7), 2) },
    regime: {
      // Real LiquidityDynamics regime axis (serializers.serialize_cob_snapshot →
      // dynamics `_current_regime`); NOT the book-balance labels this once used.
      state: regimeState,
      confidence: roundTo(randFloat(rng, 0.3, 1), 2),
      shift_ticks:
        regimeState === 'UNKNOWN'
          ? null
          : usesMax
            ? shiftMagnitude
            : shiftMagnitude * signedSign,
      shift_basis: regimeState === 'UNKNOWN' ? null : usesMax ? 'max' : 'avg',
      dwell_s: regimeState === 'UNKNOWN' ? null : randInt(rng, 30, 5400),
    },
  };
}

const PRICE_REGIMES = [
  'TRENDING_UP',
  'DRIFT_UP',
  'BALANCED',
  'DRIFT_DOWN',
  'TRENDING_DOWN',
] as const;
const VOL_REGIMES = ['QUIET', 'ELEVATED', 'EXPANDED'] as const;

/**
 * The ladder label the mock PINS on each monitored rung (#110). Drawing these at random per
 * frame made the offline harness incoherent in two ways: the ladder wandered while the
 * transition series said otherwise, and — the reason it blocks the signature table — the
 * current label rarely matched any combo's `previous_label`, so the exits-from-current filter
 * had nothing to show.
 *
 * Every value here MUST be the `previous_label` of some REGIME_COMBOS entry on the same
 * (axis, window); `regimeCoherence.test.ts` asserts exactly that, so a combo edit that orphans
 * a rung fails there instead of silently emptying the table. The spread is chosen to yield
 * SEVEN exit signatures — past the table's 5-row fold, so the expand path is exercised too.
 *
 * Only the monitored rungs are pinned. Every other timeframe stays random, which is what keeps
 * the Regime Monitor beside it visually varied.
 */
export const ANCHOR_LADDER: Record<string, { price?: string; vol?: string }> = {
  '15m': { price: 'DRIFT_UP' }, // exits: →TRENDING_UP (ESCALATION), →BALANCED (FLAP_RESOLVE)
  '30m': { price: 'BALANCED', vol: 'QUIET' }, // exits: →DRIFT_DOWN, →TRENDING_DOWN; →ELEVATED
  '1h': { price: 'BALANCED', vol: 'ELEVATED' }, // exits: →DRIFT_UP; →EXPANDED
};

function regimeRow(rng: Rng, tf: string, filled = true): Record<string, unknown> {
  if (!filled) return { price_regime: null, vol_regime: null, returns_points: null, range_points: null };
  const pinned = ANCHOR_LADDER[tf];
  return {
    price_regime: pinned?.price ?? pick(rng, PRICE_REGIMES),
    vol_regime: pinned?.vol ?? pick(rng, VOL_REGIMES),
    returns_points: roundTo(randFloat(rng, -10, 10), 1),
    range_points: roundTo(randFloat(rng, 1, 20), 1),
  };
}

/** The detector's monitored pairs — mirrors `signals/regime_transitions.py`
 *  MONITORED_PRICE_WINDOWS / MONITORED_VOL_WINDOWS. */
const ANCHOR_PAIRS: readonly (readonly ['PRICE' | 'VOL', string])[] = [
  ['PRICE', '15m'],
  ['PRICE', '30m'],
  ['PRICE', '1h'],
  ['VOL', '30m'],
  ['VOL', '1h'],
];

/**
 * Anchors echo the SAME frame's rungs, so `confirmed_label` always agrees with the ladder
 * the consumer gates it against. Drawing labels independently would disagree on nearly every
 * frame, every hold would render "—", and the offline harness would never exercise the live
 * anchor path at all — precisely the mock/live drift the contract exists to kill.
 *
 * An unfilled rung is omitted rather than emitted with nulls, as the real detector omits a
 * pair it has not read.
 */
function regimeAnchors(timeframes: Record<string, unknown>, rng: Rng): Record<string, unknown>[] {
  const out: Record<string, unknown>[] = [];
  for (const [axis, window] of ANCHOR_PAIRS) {
    const rung = timeframes[window] as Record<string, unknown> | undefined;
    const label = axis === 'PRICE' ? rung?.price_regime : rung?.vol_regime;
    if (typeof label !== 'string') continue;
    const agoMin = Math.floor(randFloat(rng, 4, 300));
    const iso = new Date(Date.now() - agoMin * 60_000).toISOString();
    // VOL 1h is the SEEDED pair — exactly one, and always the same one, so the offline
    // harness renders the "≥" lower bound beside four exact holds instead of leaving that
    // branch (every pair, for hours after every restart) unexercised.
    const seeded = axis === 'VOL' && window === '1h';
    out.push({
      axis,
      window,
      confirmed_label: label,
      label_started: seeded ? null : iso,
      label_seeded_at: seeded ? iso : null,
    });
  }
  return out;
}

function buildRegimeUpdate(product: ProductId, rng: Rng): Record<string, unknown> {
  const timeframes: Record<string, unknown> = {};
  const keys = ['5m', '10m', '15m', '30m', '1h', '4h', '8h', '12h', '24h'];
  keys.forEach((tf, i) => {
    // longer windows are more likely unfilled early in the session
    timeframes[tf] = regimeRow(rng, tf, i < 6 || rng() < 0.5);
  });
  return {
    eventType: 'REGIME_UPDATE',
    ts: Math.floor(Date.now() / 1000),
    instrument: instrumentOf(product),
    timeframes,
    anchors: regimeAnchors(timeframes, rng),
  };
}

// Real level-reaction FSM labels (indicators/liquidity/level_reaction.py). Non-terminal
// transition states + the S1..S6 terminals; the serializer emits `state`/`prev_state`
// verbatim and sets `outcome` = the terminal scenario (null on non-terminal). Emitting
// S1_CONFIRMED/S2_CONFIRMED here is what exercises the live tape's HELD/BROKEN path.
const LR_NON_TERMINAL_STATES = ['TRACKING', 'APPROACH', 'TEST', 'REVERSAL_WATCH', 'BREAK_TEST'] as const;
const LR_TERMINAL_STATES = [
  'S1_CONFIRMED',
  'S2_CONFIRMED',
  'S3_CONFIRMED',
  'S4_BALANCE',
  'S5_WATCH',
  'S6_PHANTOM',
] as const;
const LR_STATES = [...LR_NON_TERMINAL_STATES, ...LR_TERMINAL_STATES] as const;

function buildLevelReaction(product: ProductId, rng: Rng): Record<string, unknown> {
  const f = facts(product);
  const state = pick(rng, LR_STATES);
  const terminal = (LR_TERMINAL_STATES as readonly string[]).includes(state);
  return {
    eventType: 'LEVEL_REACTION',
    ts: Math.floor(Date.now() / 1000),
    instrument: instrumentOf(product),
    level_price: roundToTick(basePrice(product, rng), f.tick_size),
    tier: pick(rng, ['A', 'B', 'C'] as const),
    kind: pick(rng, ['support', 'resistance'] as const),
    state,
    prev_state: pick(rng, LR_NON_TERMINAL_STATES),
    outcome: terminal ? state : null, // serializer's `scenario` is set only on terminals
    naked: rng() < 0.3,
  };
}

/* -- OPTIONS_LADDER + buckets ---------------------------------------------- */

function directionFromScore(score: number): string {
  if (score >= 0.5) return 'STRONG_BULLISH';
  if (score >= 0.15) return 'BULLISH';
  if (score > -0.15) return 'NEUTRAL';
  if (score > -0.5) return 'BEARISH';
  return 'STRONG_BEARISH';
}

function buildBucket(
  product: ProductId,
  rng: Rng,
  spot: number,
  withZeroGamma: boolean,
): Record<string, unknown> {
  const f = facts(product);
  const score = roundTo(randFloat(rng, -1, 1), 2);
  const ladder = Array.from({ length: 12 }, (_, i) => ({
    strike: roundToTick(spot + (i - 6) * 10 * f.tick_size, f.tick_size),
    gex: randInt(rng, -50000, 50000),
  }));
  return {
    net_gex: randInt(rng, -200000, 200000),
    gross_gex: randInt(rng, 100000, 800000),
    call_wall: { strike: roundToTick(spot + 20, f.tick_size), gex: randInt(rng, 10000, 90000) },
    put_wall: { strike: roundToTick(spot - 20, f.tick_size), gex: randInt(rng, -90000, -10000) },
    zero_gamma: withZeroGamma ? roundToTick(spot + randInt(rng, -10, 10), f.tick_size) : null,
    // withZeroGamma IS the mock's stand-in for the all/0dte gate, so the status
    // it implies is the engine's own not_computed.
    zero_gamma_status: withZeroGamma ? 'ok' : 'not_computed',
    pc_ratio: roundTo(randFloat(rng, 0.4, 2.2), 2),
    ladder,
    hedging: {
      score,
      direction: directionFromScore(score),
      regime: pick(rng, ['PINNED', 'VOLATILE', 'NEUTRAL'] as const),
      regime_intensity: roundTo(randFloat(rng, 0, 1), 2),
      components: {
        wall_gravity: roundTo(randFloat(rng, -1, 1), 2),
        zero_gamma: roundTo(randFloat(rng, -1, 1), 2),
        pc_trend: roundTo(randFloat(rng, -1, 1), 2),
        oi_shift_score: roundTo(randFloat(rng, -1, 1), 2),
      },
    },
  };
}

function buildOptionsLadder(product: ProductId, rng: Rng): Record<string, unknown> {
  const f = facts(product);
  const spot = roundToTick(basePrice(product, rng), f.tick_size);
  return {
    eventType: 'OPTIONS_LADDER',
    ts: Math.floor(Date.now() / 1000),
    instrument: f.root_symbol,
    spot,
    // Real serializer emits `basis: None` today (serializers.py:881) — the CBOE
    // index→futures basis is not surfaced by the engine. Null exercises the GEX-kv
    // "BASIS —" degradation path (was a numeric mock value = never-degraded gate).
    basis: null,
    oi_coverage: roundTo(randFloat(rng, 0.5, 1), 2),
    gex_basis: pick(rng, ['oi', 'volume', 'volume_fallback'] as const),
    buckets: {
      all: buildBucket(product, rng, spot, true),
      '0dte': buildBucket(product, rng, spot, true),
      '1dte': buildBucket(product, rng, spot, false),
      weekly: buildBucket(product, rng, spot, false),
      monthly: buildBucket(product, rng, spot, false),
    },
  };
}

/* -- KILLZONE_UPDATE (current session; P3-0) ------------------------------- */

/**
 * Current trading session by wall-clock UTC — matches the backend scheduler
 * boundaries (SYDNEY 21:00–00:00, ASIA 00:00–07:00, LONDON 07:00–13:00,
 * NEW_YORK 13:00–21:00). Product-agnostic (the session is global), so the
 * builder ignores product/rng.
 */
function currentSessionUtc(): string {
  const h = new Date().getUTCHours();
  if (h >= 21) return 'SYDNEY';
  if (h < 7) return 'ASIA';
  if (h < 13) return 'LONDON';
  return 'NEW_YORK';
}

function buildKillzoneUpdate(): Record<string, unknown> {
  return {
    eventType: 'KILLZONE_UPDATE',
    ts: Math.floor(Date.now() / 1000),
    name: currentSessionUtc(),
    // The mock feed never halts, so it is always `open` with no resume time (#112).
    // Carried explicitly because the contract shape is matched EXACTLY, not as a subset.
    phase: 'open',
    resumesAt: null,
  };
}

/* -- REGIME_TRANSITION (P14) ----------------------------------------------- */

/**
 * A coherent confirmed transition (mirrors `signals/regime_transitions.py`): the
 * previous→new label pair is consistent with its `kind` per `price_kind`, ONSET/REVERSAL
 * carry a conjunction record (REAL C1_VOL/C3_FLOW/C4_BRIEF keys) whose grade follows the
 * detector's rule, every other kind has a null grade + null conjunction_json. The set covers
 * ALL SIX kinds × the three grades + nulls, ONSET ▲/▼ (both directions), a ✉ advisory mix,
 * and both axes — so the ribbon renders one of each. SHARED by the live emitter and the mock
 * history domain so the two never drift.
 */
interface RegimeCombo {
  axis: 'PRICE' | 'VOL';
  window: string;
  previous_label: string;
  new_label: string;
  kind: string;
  conj?: { c1: boolean; c3: boolean; c4: boolean };
  advisory: boolean;
}

export const REGIME_COMBOS: readonly RegimeCombo[] = [
  { axis: 'PRICE', window: '15m', previous_label: 'BALANCED', new_label: 'TRENDING_UP', kind: 'ONSET', conj: { c1: true, c3: true, c4: true }, advisory: true },
  { axis: 'PRICE', window: '30m', previous_label: 'BALANCED', new_label: 'DRIFT_DOWN', kind: 'ONSET', conj: { c1: true, c3: true, c4: false }, advisory: true },
  { axis: 'PRICE', window: '1h', previous_label: 'BALANCED', new_label: 'DRIFT_UP', kind: 'ONSET', conj: { c1: false, c3: false, c4: false }, advisory: false },
  { axis: 'PRICE', window: '15m', previous_label: 'TRENDING_UP', new_label: 'TRENDING_DOWN', kind: 'REVERSAL', conj: { c1: true, c3: true, c4: true }, advisory: true },
  { axis: 'PRICE', window: '30m', previous_label: 'DRIFT_DOWN', new_label: 'DRIFT_UP', kind: 'REVERSAL', conj: { c1: true, c3: false, c4: true }, advisory: false },
  { axis: 'PRICE', window: '1h', previous_label: 'TRENDING_DOWN', new_label: 'TRENDING_UP', kind: 'REVERSAL', conj: { c1: false, c3: true, c4: false }, advisory: false },
  { axis: 'PRICE', window: '15m', previous_label: 'DRIFT_UP', new_label: 'TRENDING_UP', kind: 'ESCALATION', advisory: false },
  { axis: 'PRICE', window: '30m', previous_label: 'TRENDING_UP', new_label: 'DRIFT_UP', kind: 'FADE', advisory: false },
  { axis: 'PRICE', window: '15m', previous_label: 'DRIFT_UP', new_label: 'BALANCED', kind: 'FLAP_RESOLVE', advisory: false },
  { axis: 'VOL', window: '30m', previous_label: 'QUIET', new_label: 'ELEVATED', kind: 'VOL_SHIFT', advisory: false },
  { axis: 'VOL', window: '1h', previous_label: 'ELEVATED', new_label: 'EXPANDED', kind: 'VOL_SHIFT', advisory: true },
  { axis: 'PRICE', window: '30m', previous_label: 'BALANCED', new_label: 'TRENDING_DOWN', kind: 'ONSET', conj: { c1: true, c3: true, c4: true }, advisory: true },
];

/** Detector grade rule (`_compute_conjunction`): ALIGNED = C1∧C3∧C4; WATCH = C1∧(C3≠C4); else MUTE. */
function gradeFromConj(c1: boolean, c3: boolean, c4: boolean): string {
  if (c1 && c3 && c4) return 'ALIGNED';
  if (c1 && c3 !== c4) return 'WATCH';
  return 'MUTE';
}

/** The 12 non-cursor / non-eventType wire fields for one transition (jittered magnitude etc.). */
export function regimeTransitionFields(combo: RegimeCombo, rng: Rng): Record<string, unknown> {
  const isVol = combo.axis === 'VOL';
  let grade: string | null = null;
  let conjunctionJson: string | null = null;
  if (combo.conj) {
    grade = gradeFromConj(combo.conj.c1, combo.conj.c3, combo.conj.c4);
    conjunctionJson = JSON.stringify({
      C1_VOL: combo.conj.c1,
      C3_FLOW: combo.conj.c3,
      C4_BRIEF: combo.conj.c4,
      grade,
    });
  }
  return {
    axis: combo.axis,
    window: combo.window,
    previous_label: combo.previous_label,
    new_label: combo.new_label,
    kind: combo.kind,
    // PRICE: returns_points (signed); VOL: range_points (positive).
    magnitude: roundTo(isVol ? randFloat(rng, 1, 20) : randFloat(rng, -8, 8), 1),
    // The same `vol_label` feeds BOTH the row's vol_regime and C1_VOL in the real detector
    // (`_build_event` event_vol / `_compute_conjunction` c1 = vol_label ∈ {ELEVATED,EXPANDED}),
    // so a PRICE conjunction row's C1 and vol_regime cannot disagree: c1 → ELEVATED/EXPANDED,
    // ¬c1 → QUIET. VOL rows carry no vol_regime; non-conjunction kinds are unconstrained.
    vol_regime: isVol
      ? null
      : combo.conj
        ? combo.conj.c1
          ? pick(rng, ['ELEVATED', 'EXPANDED'] as const)
          : 'QUIET'
        : pick(rng, ['QUIET', 'ELEVATED', 'EXPANDED'] as const),
    window_fill_pct: roundTo(randFloat(rng, 0.6, 1), 2),
    confirmed_minutes: 3,
    // The REAL hold of the label this row ended. Deliberately spread wide and deliberately
    // never 3, so a surface that sourced "held" from the `confirmed_minutes` constant above
    // looks obviously wrong under the mock instead of plausibly right. ~15% null: out of a
    // seeded label the detector genuinely does not know, and that path needs exercising too.
    held_minutes: randFloat(rng, 0, 1) < 0.15 ? null : roundTo(randFloat(rng, 4, 900), 1),
    grade,
    conjunction_json: conjunctionJson,
    advisory_sent: combo.advisory,
  };
}

/* -- EPISODE (§5 P6) ------------------------------------------------------- */

/**
 * One resolved pattern episode. `phases` is the REAL chain the matching detector
 * records — the `open_candidate(phase=...)` opener followed by that detector's own
 * `advance(...)` routes in `episodes/detectors/*.py` — and the verdict rides with the
 * chain rather than being drawn separately, because the two are not independent: a
 * break that never reclaims expires on the opener alone, and a `RESOLVED_HOLD` is
 * PROMOTED by construction.
 *
 * The set covers all six shipped `episode_type` values, both sides, all three
 * `EpisodeVerdict` values and a single-phase chain, so the tape row's badge, its
 * LONG/SHORT tint (PROMOTED only) and its `→` chain each render one of every case.
 * SHARED by the live emitter and the `pattern_episodes` history domain so the two
 * never drift.
 */
interface EpisodeShape {
  episode_type: string;
  side: 'LONG' | 'SHORT';
  verdict: 'PROMOTED' | 'INVALIDATED' | 'EXPIRED';
  phases: readonly string[];
}

export const EPISODE_SHAPES: readonly EpisodeShape[] = [
  { episode_type: 'STOP_RUN_RECLAIM', side: 'LONG', verdict: 'PROMOTED', phases: ['BROKEN', 'RECLAIMED', 'CONFIRMED_MARKER'] },
  { episode_type: 'STOP_RUN_RECLAIM', side: 'SHORT', verdict: 'PROMOTED', phases: ['BROKEN_VACUUM', 'RECLAIMED', 'CONFIRMED_ABSORPTION'] },
  { episode_type: 'STOP_RUN_RECLAIM', side: 'SHORT', verdict: 'INVALIDATED', phases: ['BROKEN_VACUUM', 'RECLAIMED'] },
  { episode_type: 'STOP_RUN_RECLAIM', side: 'LONG', verdict: 'EXPIRED', phases: ['BROKEN'] },
  { episode_type: 'BREAK_ACCEPT', side: 'LONG', verdict: 'PROMOTED', phases: ['EXCURSION', 'ACCEPTED'] },
  { episode_type: 'BREAK_ACCEPT', side: 'SHORT', verdict: 'INVALIDATED', phases: ['EXCURSION'] },
  // The opener is the absorption event's own `detection_method`, so FLOW_DELTA and
  // LARGE_TRADE_FT are phase names here rather than episode types.
  { episode_type: 'FLOW_ABSORPTION', side: 'LONG', verdict: 'PROMOTED', phases: ['FLOW_DELTA', 'EARLY_WITH'] },
  { episode_type: 'FLOW_ABSORPTION', side: 'SHORT', verdict: 'INVALIDATED', phases: ['LARGE_TRADE_FT', 'EARLY_AGAINST'] },
  { episode_type: 'LEVEL_RESOLUTION', side: 'LONG', verdict: 'PROMOTED', phases: ['CONTESTED', 'DEFENDED_ONCE', 'RESOLVED_HOLD'] },
  { episode_type: 'LEVEL_RESOLUTION', side: 'SHORT', verdict: 'PROMOTED', phases: ['CONTESTED', 'RESOLVED_BREAK'] },
  { episode_type: 'LOADING_AGGRESSIVE', side: 'LONG', verdict: 'PROMOTED', phases: ['BURST_ONE', 'ARMED'] },
  { episode_type: 'LOADING_AGGRESSIVE', side: 'SHORT', verdict: 'EXPIRED', phases: ['BURST_ONE'] },
  { episode_type: 'LOADING_PASSIVE', side: 'SHORT', verdict: 'PROMOTED', phases: ['ABSORB_ONE', 'ARMED_PASSIVE'] },
];

/**
 * The scheduler's four-session model (`killzones/scheduler.py get_current_session`),
 * which is what stamps the real column. DERIVED from the resolve stamp rather than
 * picked, so a surface that grouped episodes by session under the mock gets a real
 * grouping instead of noise. Same UTC boundaries as the `SESSIONS` table above.
 */
function sessionBucketOf(epochS: number): string {
  const hour = new Date(epochS * 1000).getUTCHours();
  if (hour >= 21) return 'SYDNEY';
  if (hour < 7) return 'ASIA';
  if (hour < 13) return 'LONDON';
  return 'NEW_YORK';
}

/**
 * The 11 non-cursor / non-eventType wire fields for one resolved episode.
 *
 * Phase stamps are spread backwards from the resolve, so `opened_at` IS the first
 * transition's stamp and `duration_seconds` IS their span. A surface that derived
 * either from anything else disagrees with the chain it is rendering beside.
 */
export function episodeFields(
  product: ProductId,
  shape: EpisodeShape,
  rng: Rng,
  resolvedAtS: number,
): Record<string, unknown> {
  const f = facts(product);
  const perPhase = randInt(rng, 20, 240);
  const openedAtS = resolvedAtS - perPhase * shape.phases.length;
  return {
    instrument: instrumentOf(product),
    episode_type: shape.episode_type,
    side: shape.side,
    level_price: roundToTick(basePrice(product, rng), f.tick_size),
    verdict: shape.verdict,
    opened_at: new Date(openedAtS * 1000).toISOString(),
    duration_seconds: roundTo(resolvedAtS - openedAtS, 2),
    session_bucket: sessionBucketOf(resolvedAtS),
    instant_regime: pick(rng, FLOW_REGIMES),
    confirmed_regime: pick(rng, FLOW_REGIMES),
    transitions: shape.phases.map((phase, i) => [
      phase,
      new Date((openedAtS + perPhase * i) * 1000).toISOString(),
    ]),
  };
}

// Mock live REGIME_TRANSITION frames land in the hour just AFTER the mock history series'
// newest cursor (== mock/history HISTORY_ANCHOR_S) so the ribbon's 24h axis shows the
// hydrated history + the live appends in ONE era. A wall-clock `new Date()` cursor would jump
// the axis ~50 days past every history marker (the mock history is anchored in the fixed
// past) — mirrors the mock bars' single-contiguous-series design. Real backends serialize
// `created_at` as an ISO string ≈ now; the ribbon coerces it back via lib/historyRow either
// way. EPISODE shares the anchor for the same reason one era down: the tape merges its
// live frames with the `pattern_episodes` hydrate in one newest-first list.
const MOCK_LIVE_BASE_S = 1_780_000_000; // == mock/history HISTORY_ANCHOR_S

function buildRegimeTransition(_product: ProductId, rng: Rng): Record<string, unknown> {
  const combo = pick(rng, REGIME_COMBOS);
  return {
    eventType: 'REGIME_TRANSITION',
    created_at: new Date((MOCK_LIVE_BASE_S + 3600 + randInt(rng, 0, 3600)) * 1000).toISOString(),
    ...regimeTransitionFields(combo, rng),
  };
}

function buildEpisode(product: ProductId, rng: Rng): Record<string, unknown> {
  const resolvedAtS = MOCK_LIVE_BASE_S + 3600 + randInt(rng, 0, 3600);
  return {
    eventType: 'EPISODE',
    // ISO, and named `ts` on purpose — see the `EpisodeEvent` note in types/events.
    ts: new Date(resolvedAtS * 1000).toISOString(),
    ...episodeFields(product, pick(rng, EPISODE_SHAPES), rng, resolvedAtS),
  };
}

/* -- NEWS_STATE (the news store's window) ---------------------------------- */

/**
 * Rows spanning every state the axis mark can render: a released print, one still
 * scheduled, one that aged past the no-print grace, and a headline.
 *
 * Wall-clock anchored like KILLZONE_UPDATE rather than to `MOCK_LIVE_BASE_S`,
 * because the three states are derived against `Date.now()` in the draw pass, and
 * a fixed-era anchor would render all of them no-print for the rest of time.
 */
function buildNewsState(_product: ProductId, rng: Rng): Record<string, unknown> {
  const nowS = Math.floor(Date.now() / 1000);
  const name = pick(rng, ['CPI m/m', 'Non-Farm Employment Change', 'FOMC Statement'] as const);
  return {
    eventType: 'NEWS_STATE',
    events: [
      { key: `${nowS - 7200}|USD|${name}`, name, country: 'USD', ts: nowS - 7200, actual: '0.3%', forecast: '0.1%', previous: '0.2%' },
      { key: `${nowS - 86400}|GBP|Retail Sales m/m`, name: 'Retail Sales m/m', country: 'GBP', ts: nowS - 86400, actual: null, forecast: '0.4%', previous: '-0.3%' },
      { key: `${nowS + 5400}|EUR|Main Refinancing Rate`, name: 'Main Refinancing Rate', country: 'EUR', ts: nowS + 5400, actual: null, forecast: '2.15%', previous: '2.15%' },
    ],
    headlines: [
      { key: `https://example.invalid/${nowS}`, title: 'Fed officials signal patience on further cuts', ts: nowS - 1800 },
    ],
  };
}

/* -- dispatch -------------------------------------------------------------- */

export type EventBuilder = (product: ProductId, rng: Rng) => Record<string, unknown>;

export const EVENT_BUILDERS: Record<ContractEventType, EventBuilder> = {
  HELLO: (product) => buildHello(product),
  TRADE: buildTrade,
  PRICE_TICK: buildPriceTick,
  DELTA: buildDelta,
  SVI: buildSvi,
  SVI_ALERT: buildSviAlert,
  ABSORPTION: buildAbsorption,
  SWEEP: buildSweep,
  LIQUIDITY_MARKER: buildLiquidityMarker,
  LIQUIDITY_KEY_LEVEL: buildLiquidityKeyLevel,
  ECONOMIC_CALENDAR: buildEconomicCalendar,
  HEDGING_PRESSURE: buildHedgingPressure,
  SIGNAL_CREATED: buildSignalCreated,
  SIGNAL_UPDATED: buildSignalUpdated,
  MARKET_BRIEF: buildMarketBrief,
  MARKET_HOLIDAY: buildMarketHoliday,
  UOA: buildUoa,
  DEPTH_SNAPSHOT: buildDepthSnapshot,
  OPTIONS_STATUS: buildOptionsStatus,
  UOA_STATUS: buildUoaStatus,
  LARGE_TRADE: buildLargeTrade,
  LARGE_TRADE_FT: buildLargeTradeFt,
  VOLUME_PROFILE: buildVolumeProfile,
  COB_SNAPSHOT: buildCobSnapshot,
  REGIME_UPDATE: buildRegimeUpdate,
  LEVEL_REACTION: buildLevelReaction,
  OPTIONS_LADDER: buildOptionsLadder,
  KILLZONE_UPDATE: buildKillzoneUpdate,
  REGIME_TRANSITION: buildRegimeTransition,
  EPISODE: buildEpisode,
  NEWS_STATE: buildNewsState,
};

export function buildEvent(
  eventType: ContractEventType,
  product: ProductId,
  rng: Rng,
): Record<string, unknown> {
  return EVENT_BUILDERS[eventType](product, rng);
}

/** Every contract event type (for orchestrator iteration + contract tests).
 *  @public — contract-mirror enumeration (alias of CONTRACT_EVENT_TYPES). */
export const ALL_EVENT_TYPES: readonly ContractEventType[] = CONTRACT_EVENT_TYPES;
