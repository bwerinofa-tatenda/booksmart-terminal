/**
 * Deterministic mock `get_history` (§4.4, §5 P2). Rows are generated ONCE per
 * `{domain, product}` from a seeded stream (stable across pages), then paged:
 * rows strictly before `before`, `>= since` when present, newest `limit`,
 * returned ASCENDING. A same-cursor group is never split (mock cursors are
 * unique). An empty page is terminal. Reply is exactly `{instrument, rows}` —
 * NO cursor/next_cursor/truncated.
 */

import type { ProductId } from '../../products/registry';
import type { ContractHistoryDomain } from '../../types/history';
import { MOCK_PRODUCT_FACTS } from './fixtures/events';
import { pick, randFloat, randInt, roundTo, roundToTick, seededStream, type Rng } from './prng';
import { MOCK_SIGNAL_COUNT, mockSignalCode } from './signalIds';

/** Fixed anchor (epoch s) so pages are deterministic regardless of wall clock. */
export const HISTORY_ANCHOR_S = 1_780_000_000;
const DEFAULT_BEFORE = HISTORY_ANCHOR_S + 1;
const SERIES_LEN = 240;

const DEFAULT_LIMIT = 1000;
const CAP = 5000;
const STRIKES_CAP = 2500;

/** Cursor field per domain (ascending sort + `before`/`since` key). */
const CURSOR_FIELD: Partial<Record<ContractHistoryDomain, string>> = {
  daily_bars: 'time',
  market_briefs: 'created_at',
  flow_absorption: 'ts',
  large_trades: 'ts',
  large_trade_fts: 'ts',
  level_reactions: 'ts',
  volume_profile: 'ts',
  options_snapshots: 'ts',
  options_strikes: 'ts',
  coverage: 'end_ts',
};
function cursorField(domain: ContractHistoryDomain): string {
  return CURSOR_FIELD[domain] ?? 'timestamp';
}

/**
 * Domains whose emitted `get_history` cursor timestamp is an ISO-8601 STRING — the
 * real backend shape (history_api `_iso`/`isoformat`). The tape (§5 P6), flow-detail
 * (§5 P5) and structure (§5 P7) RANGE/hydrate consumers coerce it back via
 * `lib/historyRow`, so these gates exercise the true ISO→epoch path (a numeric-only
 * mock is why a dead RANGE feature passed every gate). The internal series stays
 * numeric so `before`/`since` paging math is unchanged; only the emitted rows are ISO.
 * daily_bars + options/etc. keep numeric cursors — their consumers already coerce via
 * `toEpochSeconds` and are out of this fix's scope.
 *
 * P7 additions: `volume_profile` (cursor `ts`; real backend `row.date.isoformat()` — a
 * DATE, mock emits a full ISO datetime, both Date.parse to epoch) feeds the profile
 * histogram date label; `liquidity_levels` (cursor `timestamp`) feeds the KeyLevels
 * table AGE = now − timestamp — left numeric in the mock the real-backend ISO
 * `timestamp` would read as NaN and every AGE would be blank (the class of bug the
 * P5/P6 review flagged). `level_reactions` is already ISO (P6).
 *
 * P8 additions (options): `hedging` (cursor `timestamp`; real backend
 * `normalize_hedging_history` → `_iso(row.timestamp)`) feeds the /options/hedging RANGE
 * score history; `uoa` (cursor `timestamp`; real `_iso(row.ts)` — the DB column is `ts`
 * but the SERIALIZED wire field is `timestamp`) feeds the /options/uoa RANGE feed;
 * `options_snapshots` (cursor `ts`; real `_iso(row.fetched_at)` — DB `fetched_at`,
 * wire `ts`) feeds Health's SOURCE/PROVIDER read. Left numeric, the real-backend ISO
 * cursor reads as NaN and every RANGE row is dropped (the P5/P6 dead-RANGE bug).
 *
 * P9 additions (intel): `market_briefs` (cursor `created_at`; real
 * `normalize_market_brief_summary` → `_iso(row.generated_at)` — DB `generated_at`,
 * wire `created_at`) feeds the BriefsReader list AGE; `signal_events` (cursor
 * `timestamp`; real `normalize_signal_event_history` → `_iso(row.ts)` — DB `ts`, wire
 * `timestamp`) feeds the SignalBoard per-signal timeline. Both consumers coerce the
 * ISO cursor back via `lib/historyRow`; left numeric the real-backend ISO reads as NaN.
 */
const ISO_CURSOR_DOMAINS: ReadonlySet<ContractHistoryDomain> = new Set([
  'absorption',
  'sweeps',
  'large_trades',
  'large_trade_fts',
  'liquidity_markers',
  'level_reactions',
  'liquidity_levels',
  'volume_profile',
  'delta',
  'svi',
  'svi_alerts',
  'hedging',
  'uoa',
  'options_snapshots',
  'market_briefs',
  'signal_events',
]);

/** Cursor step (seconds) per domain — spaces the synthetic series. */
const STEP: Partial<Record<ContractHistoryDomain, number>> = {
  daily_bars: 86_400,
  volume_profile: 86_400,
  market_briefs: 3_600,
};
function step(domain: ContractHistoryDomain): number {
  return STEP[domain] ?? 300;
}

const SIDES = ['BUY', 'SELL'] as const;

type RowBuilder = (product: ProductId, rng: Rng, cursor: number) => Record<string, unknown>;

function base(product: ProductId): number {
  return { gc: 2650, es: 5900, nq: 21000 }[product];
}
function tick(product: ProductId): number {
  return MOCK_PRODUCT_FACTS[product].tick_size;
}
function contract(product: ProductId): string {
  return MOCK_PRODUCT_FACTS[product].contract;
}
function px(product: ProductId, rng: Rng): number {
  return roundToTick(base(product) + randFloat(rng, -30, 30), tick(product));
}

const ROW_BUILDERS: Record<ContractHistoryDomain, RowBuilder> = {
  delta: (p, rng, ts) => {
    const buy = randInt(rng, 200, 5000);
    const sell = randInt(rng, 200, 5000);
    return {
      timestamp: ts,
      instrument: contract(p),
      timeframe: pick(rng, ['5m', '15m', '1h'] as const),
      delta: buy - sell,
      buy_volume: buy,
      sell_volume: sell,
      imbalance: roundTo((buy - sell) / (buy + sell), 3),
      delta_rate: randInt(rng, -400, 400),
      trade_count: randInt(rng, 50, 2000),
    };
  },
  session_cvd: (p, rng, ts) => ({
    timestamp: ts,
    instrument: contract(p),
    window_cvd: randInt(rng, -20000, 20000),
  }),
  daily_bars: (p, rng, t) => {
    const o = px(p, rng);
    const c = roundToTick(o + randFloat(rng, -15, 15), tick(p));
    const hi = roundToTick(Math.max(o, c) + randFloat(rng, 0, 10), tick(p));
    const lo = roundToTick(Math.min(o, c) - randFloat(rng, 0, 10), tick(p));
    const vol = randInt(rng, 50000, 300000);
    const bidVolume = randInt(rng, 20000, vol);
    return { time: t, open: o, high: hi, low: lo, close: c, volume: vol, bidVolume, askVolume: vol - bidVolume };
  },
  svi: (p, rng, ts) => ({
    timestamp: ts,
    instrument: contract(p),
    bucket_volume: randInt(rng, 100, 800),
    buckets_completed: randInt(rng, 1, 40),
    bucket_duration_seconds: 60,
    signed_imbalance: roundTo(randFloat(rng, -1, 1), 3),
    signed_pressure_short: roundTo(randFloat(rng, -1, 1), 2),
    signed_pressure_long: roundTo(randFloat(rng, -1, 1), 2),
    signed_pressure_ema: roundTo(randFloat(rng, -1, 1), 2),
    cum_signed_volume: randInt(rng, -5000, 5000),
    persistence_lag1: roundTo(randFloat(rng, -1, 1), 2),
    persistence_lag_k: roundTo(randFloat(rng, -1, 1), 2),
    run_length: randInt(rng, 0, 20),
    sign_flip_rate: roundTo(randFloat(rng, 0, 1), 2),
    imbalance_dispersion: roundTo(randFloat(rng, 0, 1), 2),
    lead_corr_k: roundTo(randFloat(rng, -1, 1), 2),
    pressure_price_divergence: rng() < 0.2,
    flow_regime: pick(rng, ['DRIFT_LONG', 'CHOPPY', 'NEUTRAL'] as const),
  }),
  svi_alerts: (p, rng, ts) => ({
    timestamp: ts,
    instrument: contract(p),
    flow_regime: pick(rng, ['TRENDING_LONG', 'ABSORBING'] as const),
    previous_regime: pick(rng, ['NEUTRAL', 'CHOPPY'] as const),
    signed_pressure_short: roundTo(randFloat(rng, -1, 1), 2),
    persistence_lag1: roundTo(randFloat(rng, -1, 1), 2),
    message: 'regime change',
  }),
  absorption: (p, rng, ts) => ({
    timestamp: ts,
    price_level: px(p, rng),
    volume: randInt(rng, 300, 3000),
    side: pick(rng, SIDES),
    time_window_ms: randInt(rng, 500, 5000),
    aggressor_trades: randInt(rng, 5, 120),
    detection_method: 'volume_delta',
    threshold_used: randInt(rng, 200, 800),
    price_impact: roundTo(randFloat(rng, 0, 3), 2),
    volume_delta_ratio: roundTo(randFloat(rng, 0, 5), 2),
    measurement_windows_minutes: [1, 5, 15],
  }),
  sweeps: (p, rng, ts) => ({
    timestamp: ts,
    price_level: px(p, rng),
    volume: randInt(rng, 300, 3000),
    side: pick(rng, SIDES),
    time_window_ms: randInt(rng, 200, 3000),
    aggressor_trades: randInt(rng, 5, 120),
    detection_method: 'sweep_detector',
    threshold_used: randInt(rng, 200, 800),
    price_impact: roundTo(randFloat(rng, 0, 4), 2),
    volume_delta_ratio: roundTo(randFloat(rng, 0, 5), 2),
  }),
  flow_absorption: (p, rng, ts) => ({
    ts,
    instrument: contract(p),
    detection_method: 'volume_delta',
    timeframe: pick(rng, ['5m', '15m'] as const),
    window_seconds: 300,
    side: pick(rng, SIDES),
    returns_points: roundTo(randFloat(rng, -8, 8), 1),
    directional_return_points: roundTo(randFloat(rng, -8, 8), 1),
    returns_floor_points: roundTo(randFloat(rng, 0, 4), 1),
    delta: randInt(rng, -4000, 4000),
    delta_threshold: randInt(rng, 200, 800),
    ft_volume_total: randInt(rng, 100, 4000),
    originating_trade_id: `LT${randInt(rng, 100000, 999999)}`,
    signal_horizon: randInt(rng, 60, 900),
  }),
  large_trades: (p, rng, ts) => {
    const threshold = randInt(rng, 20, 60);
    return {
      ts,
      instrument: contract(p),
      price: px(p, rng),
      volume: randInt(rng, threshold, threshold * 4),
      side: pick(rng, SIDES),
      threshold,
      trade_id: `LT${randInt(rng, 100000, 999999)}`,
    };
  },
  large_trade_fts: (p, rng, ts) => {
    const threshold = randInt(rng, 20, 60);
    return {
      ts,
      instrument: contract(p),
      side: pick(rng, SIDES),
      stage: pick(rng, ['1m', '5m'] as const),
      volume_total: randInt(rng, threshold * 2, threshold * 8),
      threshold,
      contributing_trades: randInt(rng, 2, 20),
      originating_trade_id: `LT${randInt(rng, 100000, 999999)}`,
      window_start: ts - randInt(rng, 60, 300),
      window_end: ts,
    };
  },
  liquidity_levels: (p, rng, ts) => ({
    timestamp: ts,
    price_zone: px(p, rng),
    zone_width_ticks: randInt(rng, 1, 8),
    avg_volume: randInt(rng, 500, 8000),
    role: pick(rng, ['support', 'resistance', 'contested'] as const),
    event_type: pick(rng, ['NEW_LEVEL', 'STRENGTHENED', 'LEVEL_REMOVED'] as const),
    persistence_pct: roundTo(randFloat(rng, 0, 1), 2),
    distance_ticks: randInt(rng, 0, 200),
  }),
  liquidity_markers: (p, rng, ts) => {
    const et = pick(rng, ['STACKING', 'PULLING'] as const);
    return {
      timestamp: ts,
      event_type: et,
      side: pick(rng, SIDES),
      price_level: px(p, rng),
      volume_delta: randInt(rng, 50, 2000) * (et === 'PULLING' ? -1 : 1),
      volume_before: randInt(rng, 100, 3000),
      volume_after: randInt(rng, 100, 3000),
      at_key_level: rng() < 0.4,
      bucket_start: px(p, rng),
      bucket_end: px(p, rng),
      order_count: randInt(rng, 1, 40),
      stacking_count: randInt(rng, 0, 20),
      pulling_count: randInt(rng, 0, 20),
      dominant: pick(rng, ['BID', 'ASK'] as const),
      implication: pick(rng, ['SUPPORT', 'RESISTANCE', 'NEUTRAL'] as const),
      mbo_add_count: randInt(rng, 0, 50),
      mbo_delete_count: randInt(rng, 0, 50),
      mbo_modify_count: randInt(rng, 0, 50),
      size_bucket: pick(rng, ['SMALL', 'MEDIUM', 'LARGE'] as const),
      window_seconds: 60,
      sample_count: randInt(rng, 5, 200),
    };
  },
  liquidity_regimes: (p, rng, ts) => ({
    timestamp: ts,
    instrument: contract(p),
    regime: pick(rng, ['STACKING', 'PULLING', 'BALANCED'] as const),
    previous_regime: pick(rng, ['BALANCED', 'STACKING'] as const),
    bid_imbalance_ratio: roundTo(randFloat(rng, 0, 2), 2),
    near_imbalance_ratio: roundTo(randFloat(rng, 0, 2), 2),
    confidence: roundTo(randFloat(rng, 0, 1), 2),
  }),
  level_reactions: (p, rng, ts) => ({
    ts,
    instrument: contract(p),
    level_price: px(p, rng),
    tier: pick(rng, ['A', 'B', 'C'] as const),
    kind: pick(rng, ['TEST', 'BREAK', 'RECLAIM'] as const),
    state: pick(rng, ['S1_CONFIRMED', 'S2_CONFIRMED', 'APPROACH'] as const),
    outcome: rng() < 0.5 ? pick(rng, ['S1_CONFIRMED', 'S2_CONFIRMED'] as const) : null,
    naked: rng() < 0.3,
  }),
  volume_profile: (p, rng, t) => {
    const poc = px(p, rng);
    const buckets = Array.from({ length: 12 }, (_, i) => ({
      price: roundToTick(poc + (i - 6) * 4 * tick(p), tick(p)),
      volume: randInt(rng, 1000, 20000),
    }));
    return {
      ts: t,
      instrument: contract(p),
      poc,
      vah: roundToTick(poc + 20 * tick(p), tick(p)),
      val: roundToTick(poc - 20 * tick(p), tick(p)),
      session_high: roundToTick(poc + 50 * tick(p), tick(p)),
      session_low: roundToTick(poc - 50 * tick(p), tick(p)),
      total_volume: randInt(rng, 100000, 500000),
      price_buckets: buckets,
    };
  },
  hedging: (p, rng, ts) => {
    const score = roundTo(randFloat(rng, -1, 1), 2);
    return {
      timestamp: ts,
      score,
      direction:
        score >= 0.15 ? 'BULLISH' : score <= -0.15 ? 'BEARISH' : 'NEUTRAL',
      regime: pick(rng, ['PINNED', 'VOLATILE', 'NEUTRAL'] as const),
      regime_intensity: roundTo(randFloat(rng, 0, 1), 2),
      call_wall_strike: roundToTick(base(p) + 20, tick(p)),
      put_wall_strike: roundToTick(base(p) - 20, tick(p)),
      narrative: 'range-bound dealers',
    };
  },
  options_snapshots: (p, rng, ts) => ({
    ts,
    id: randInt(rng, 1, 999999),
    symbol: MOCK_PRODUCT_FACTS[p].root_symbol,
    provider: 'mock',
    spot_price: px(p, rng),
    spot_source: pick(rng, ['future', 'index'] as const),
    total_gex_oi: randInt(rng, -500000, 500000),
    total_gex_weighted: randInt(rng, -500000, 500000),
    gross_gex: randInt(rng, 100000, 900000),
    gex_basis: pick(rng, ['oi', 'volume_fallback'] as const),
    oi_coverage: roundTo(randFloat(rng, 0.5, 1), 2),
    zero_gamma: roundToTick(base(p), tick(p)),
    call_wall_strike: roundToTick(base(p) + 20, tick(p)),
    call_wall_gex: randInt(rng, 10000, 90000),
    put_wall_strike: roundToTick(base(p) - 20, tick(p)),
    put_wall_gex: randInt(rng, -90000, -10000),
    pc_ratio: roundTo(randFloat(rng, 0.4, 2.2), 2),
    top_5_gex: Array.from({ length: 5 }, () => ({
      strike: roundToTick(base(p) + randInt(rng, -40, 40), tick(p)),
      gex: randInt(rng, -80000, 80000),
    })),
  }),
  options_strikes: (p, rng, ts) => ({
    ts,
    snapshot_id: randInt(rng, 1, 999999),
    strike: roundToTick(base(p) + randInt(rng, -60, 60), tick(p)),
    expiration: new Date((ts + 86400 * randInt(rng, 0, 30)) * 1000).toISOString().slice(0, 10),
    option_type: pick(rng, ['CALL', 'PUT'] as const),
    bid: roundTo(randFloat(rng, 0, 50), 2),
    ask: roundTo(randFloat(rng, 0, 50), 2),
    volume: randInt(rng, 0, 8000),
    open_interest: randInt(rng, 0, 30000),
    delta: roundTo(randFloat(rng, -1, 1), 2),
    gamma: roundTo(randFloat(rng, 0, 0.05), 4),
    iv: roundTo(randFloat(rng, 0.1, 0.9), 3),
    gex_oi: randInt(rng, -50000, 50000),
    gex_vol: randInt(rng, -50000, 50000),
    oi_change_1d: randInt(rng, -5000, 5000),
    vol_change_20m: randInt(rng, -2000, 2000),
  }),
  uoa: (p, rng, ts) => {
    const optionType = pick(rng, ['CALL', 'PUT'] as const);
    const strike = roundToTick(base(p) + randInt(rng, -50, 50), tick(p));
    const dte = randInt(rng, 0, 30);
    const moneyness = pick(rng, ['ITM', 'ATM', 'OTM'] as const);
    // Real wire enums (normalize_uoa_history): signal_type ∈ SPIKE/BLOCK/UNUSUAL_RATIO
    // (the _UOA_SIGNAL_TYPE_MAP image), trade_side ∈ BUY/SELL, details a STRING.
    const tradeSide = pick(rng, ['BUY', 'SELL'] as const);
    const bias =
      tradeSide === 'BUY'
        ? optionType === 'CALL' ? 'BULLISH' : 'BEARISH'
        : optionType === 'CALL' ? 'BEARISH' : 'BULLISH';
    return {
      event_id: `UOA-${randInt(rng, 100000, 999999)}`,
      timestamp: ts,
      symbol: `${MOCK_PRODUCT_FACTS[p].root_symbol} ${optionType} ${strike}`,
      underlying: MOCK_PRODUCT_FACTS[p].root_symbol,
      strike,
      strike_display: `${strike}`,
      expiry: new Date((ts + 86400 * randInt(rng, 0, 30)) * 1000).toISOString().slice(0, 10),
      option_type: optionType,
      signal_type: pick(rng, ['SPIKE', 'BLOCK', 'UNUSUAL_RATIO'] as const),
      volume: randInt(rng, 200, 8000),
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
  },
  signal_events: (p, rng, ts) => ({
    timestamp: ts,
    // Draw from the shared per-product signal-code pool so the events match the signals
    // loaded via list_signals/get_signal (the per-signal timeline actually renders).
    signal_id: mockSignalCode(p, randInt(rng, 0, MOCK_SIGNAL_COUNT - 1)),
    update_type: pick(rng, ['CONFIRMATION', 'TARGET_HIT', 'INVALIDATION', 'STOP_HIT', 'REVERSED'] as const),
    target_index: randInt(rng, 0, 2),
    instrument: contract(p),
    signal_type: pick(rng, ['LONG', 'SHORT'] as const),
    confidence: roundTo(randFloat(rng, 0, 1), 2),
  }),
  market_briefs: (_p, rng, createdAt) => ({
    id: randInt(rng, 1, 999999),
    created_at: createdAt,
    // Real backend vocabulary (briefs/repository.py): market / daily / weekly.
    brief_type: pick(rng, ['market', 'daily', 'weekly'] as const),
    killzone: pick(rng, ['NY1', 'LONDON', 'ASIA'] as const),
  }),
  coverage: (p, rng, endTs) => ({
    data_type: pick(rng, ['bars', 'delta', 'options'] as const),
    instrument: contract(p),
    start_ts: endTs - 86400 * randInt(rng, 30, 365),
    end_ts: endTs,
    source: 'mock',
  }),
};

/* -- deterministic series cache -------------------------------------------- */

const seriesCache = new Map<string, Record<string, unknown>[]>();

function getSeries(domain: ContractHistoryDomain, product: ProductId): Record<string, unknown>[] {
  const key = `${domain}:${product}`;
  const cached = seriesCache.get(key);
  if (cached) return cached;
  const rng = seededStream(product, domain);
  const field = cursorField(domain);
  const stepS = step(domain);
  const build = ROW_BUILDERS[domain];
  const rows: Record<string, unknown>[] = [];
  for (let i = 0; i < SERIES_LEN; i++) {
    const cursor = HISTORY_ANCHOR_S - (SERIES_LEN - 1 - i) * stepS;
    const row = build(product, rng, cursor);
    // ensure the cursor field carries the unique ascending cursor
    row[field] = cursor;
    rows.push(row);
  }
  seriesCache.set(key, rows);
  return rows;
}

function capFor(domain: ContractHistoryDomain): number {
  return domain === 'options_strikes' ? STRIKES_CAP : CAP;
}

function resolveInstrument(domain: ContractHistoryDomain, product: ProductId): string {
  const f = MOCK_PRODUCT_FACTS[product];
  // options-analytics families key on the underlying/symbol, not the front month.
  if (domain === 'hedging' || domain === 'options_snapshots' || domain === 'options_strikes' || domain === 'uoa') {
    return f.root_symbol;
  }
  return f.contract;
}

export interface HistoryParams {
  before?: number;
  since?: number | null;
  limit?: number;
  [k: string]: unknown;
}

export interface MockHistoryReply {
  instrument: string;
  rows: Record<string, unknown>[];
}

/** Deterministic paged history for a domain (see file header for semantics). */
export function getMockHistory(
  domain: ContractHistoryDomain,
  product: ProductId,
  params: HistoryParams = {},
): MockHistoryReply {
  const field = cursorField(domain);
  const before = typeof params.before === 'number' ? params.before : DEFAULT_BEFORE;
  const since = typeof params.since === 'number' ? params.since : null;
  const limit = Math.max(1, Math.min(params.limit ?? DEFAULT_LIMIT, capFor(domain)));

  let rows = getSeries(domain, product).filter((r) => (r[field] as number) < before);
  if (since !== null) rows = rows.filter((r) => (r[field] as number) >= since);
  // newest `limit`, still ascending
  if (rows.length > limit) rows = rows.slice(rows.length - limit);
  // Emit the real-backend ISO cursor shape for the P5/P6 RANGE domains (copy-on-write,
  // never mutating the cached numeric series used for `before`/`since` filtering).
  if (ISO_CURSOR_DOMAINS.has(domain)) {
    rows = rows.map((r) => ({ ...r, [field]: new Date((r[field] as number) * 1000).toISOString() }));
  }
  return { instrument: resolveInstrument(domain, product), rows };
}
