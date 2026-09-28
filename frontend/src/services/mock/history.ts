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
import { buildMockDecision } from './emissionDecision';
import {
  EPISODE_SHAPES,
  episodeFields,
  MARKER_STATES,
  MOCK_PRODUCT_FACTS,
  REGIME_COMBOS,
  regimeTransitionFields,
} from './fixtures/events';
import { pick, randFloat, randInt, roundTo, roundToTick, seededStream, type Rng } from './prng';
import { MOCK_SIGNAL_COUNT, mockSignalCode } from './signalIds';

/** Fixed anchor (epoch s) so pages are deterministic regardless of wall clock. */
const HISTORY_ANCHOR_S = 1_780_000_000;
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
  trades: 'ts',
  large_trade_fts: 'ts',
  level_reactions: 'ts',
  volume_profile: 'ts',
  options_snapshots: 'ts',
  options_strikes: 'ts',
  coverage: 'end_ts',
  // P12-0 specialist domains: the wire cursor is `generated_at` (verified against the
  // P12-0 serializers — history_api `normalize_specialist_finding_history` /
  // `normalize_fusion_panel_history` / `normalize_staging_market_brief_history`, all
  // `_iso(row.generated_at)`; NOT `created_at` the way the P9 `market_briefs`
  // summary domain renamed it — that was that domain's contract, not this one's).
  specialist_findings: 'generated_at',
  fusion_panels: 'generated_at',
  staging_market_briefs: 'generated_at',
  // P12-1 mech-directive domain shares the per-cycle `generated_at` cursor.
  mech_directives: 'generated_at',
  // P13-0 emission-decision domain: the wire cursor is `created_at` (history_api
  // `normalize_signal_attempt_history` → `_iso(row.created_at)`).
  signal_attempts: 'created_at',
  // P14-0 regime-transitions domain: the wire cursor is `created_at` (history_api
  // `normalize_regime_transition_history` → `_iso(row.created_at)`).
  regime_transitions: 'created_at',
  // P6 pattern-episode domain: the DB column is `resolved_at` but the wire field is
  // `ts` (history_api `normalize_pattern_episode_history` -> `_iso(row.resolved_at)`),
  // renamed so the stamp gets `lib/historyRow`'s unconditional ts/timestamp coercion.
  pattern_episodes: 'ts',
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
 *
 * P12 additions (intel specialists): `specialist_findings` / `fusion_panels` /
 * `staging_market_briefs` all serialize their `generated_at` cursor as an ISO string
 * (`_iso(row.generated_at)`); `useSpecialistCycles` coerces it back via `lib/historyRow`.
 * Left numeric the real-backend ISO reads as NaN and every cycle drops.
 *
 * P12-1 addition: `mech_directives` (cursor `generated_at`; real
 * `normalize_mech_directive_history` → `_iso(row.generated_at)`) feeds the timeline's
 * MECH row; `useSpecialistCycles` coerces it via `lib/historyRow` like the P12-0 trio.
 *
 * P13-0 addition: `signal_attempts` (cursor `created_at`; real
 * `normalize_signal_attempt_history` → `_iso(row.created_at)`) feeds the #m-gated blocked-
 * attempts list; `useGatedAttempts` coerces it back via `lib/historyRow`. Left numeric the
 * real-backend ISO `created_at` reads as NaN and every gated row drops.
 *
 * P14-0 addition: `regime_transitions` (cursor `created_at`; real
 * `normalize_regime_transition_history` → `_iso(row.created_at)`) feeds the
 * #m-regime-transitions ribbon; `useRegimeTransitions` coerces it back via `lib/historyRow`.
 * Left numeric the real-backend ISO `created_at` reads as NaN and every marker drops.
 *
 * P6 addition: `pattern_episodes` (cursor `ts`; real `normalize_pattern_episode_history`
 * -> `_iso(row.resolved_at)`) feeds the EPISODE rows of the event tape;
 * `useOrderflowHistory` coerces it back via `lib/historyRow` like the other six tape
 * domains. Left numeric the real-backend ISO reads as NaN and every episode drops.
 */
const ISO_CURSOR_DOMAINS: ReadonlySet<ContractHistoryDomain> = new Set([
  'absorption',
  'sweeps',
  'large_trades',
  'trades',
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
  'specialist_findings',
  'fusion_panels',
  'staging_market_briefs',
  'mech_directives',
  'signal_attempts',
  'regime_transitions',
  'pattern_episodes',
]);

/** Regime transitions are rare — space the synthetic series hourly (24 markers span the
 *  ribbon's 24h window, ⇒ two full passes of the 12-combo cycle → every kind/grade shows). */
const REGIME_STEP = 3600;

/** Resolved episodes are rarer than the six per-print tape domains but far commoner than
 *  a regime transition — space them at 15 minutes, so a 240-row series spans ~60h and any
 *  13 consecutive rows cover the whole shape table. */
const EPISODE_STEP = 900;

/** Cursor step (seconds) per domain — spaces the synthetic series. */
const STEP: Partial<Record<ContractHistoryDomain, number>> = {
  daily_bars: 86_400,
  volume_profile: 86_400,
  market_briefs: 3_600,
  // Specialist cycles run hourly; the three domains SHARE the anchor + step so a
  // cycle's findings / fusion / brief land on the same cursor (⇒ same cycle_id).
  specialist_findings: 3_600,
  fusion_panels: 3_600,
  staging_market_briefs: 3_600,
  // The mech directive shares the hourly cycle anchor/step so it lands on the same
  // cursor (⇒ same cycle_id) as that cycle's findings/fusion/brief.
  mech_directives: 3_600,
  // Signal attempts fire per signal-loop tick — spaced ~15m so ~240 rows span ~2.5 days.
  signal_attempts: 900,
  regime_transitions: REGIME_STEP,
  pattern_episodes: EPISODE_STEP,
};
function step(domain: ContractHistoryDomain): number {
  return STEP[domain] ?? 300;
}

const SIDES = ['BUY', 'SELL'] as const;

// The six specialist keys per cycle (backend fusion._FLOW_LEGS + _DIM_OF_KEY):
// svi + cumulative_delta are the collinear FLOW fold; the rest are the four
// dimension cards. Order is stable so a cycle's panel is deterministic.
const SPECIALIST_KEYS = [
  'svi',
  'cumulative_delta',
  'liquidity',
  'options',
  'large_trades',
  'volume_profile',
] as const;

// Per-key STATE enums (contract.py STATE_ENUMS) — the mock draws real states so the
// Panel Now `state` label is faithful.
const SPECIALIST_STATES: Record<(typeof SPECIALIST_KEYS)[number], readonly string[]> = {
  svi: ['TRENDING_LONG', 'TRENDING_SHORT', 'DRIFT_LONG', 'DRIFT_SHORT', 'ABSORBING', 'CHOPPY', 'NEUTRAL'],
  cumulative_delta: ['TRENDING', 'DIVERGENT', 'UNREWARDED', 'BALANCED'],
  liquidity: ['CONTINUATION', 'ABSORPTION_WALL', 'BREAKOUT', 'TWO_SIDED'],
  options: ['CONTINUATION', 'REVERSAL', 'BALANCE'],
  large_trades: ['CONTINUATION', 'ABSORBED', 'CLIMAX', 'TWO_SIDED', 'NEUTRAL'],
  volume_profile: ['CONTINUATION', 'REVERSAL', 'BALANCE'],
};

const SPECIALIST_BIASES = ['LONG', 'SHORT', 'NEUTRAL'] as const;
const FLOW_AGREEMENTS = ['COHERENT', 'INTERNAL_DISAGREE', 'INCONCLUSIVE', 'WARMING', 'STALE_CLOCK', 'EMERGING'] as const;
// REAL writer vocabularies (parity with the backend so the gates exercise the values
// the UI must render): dominant_side ← ai/specialists/fusion.py:164-169; flow_vote.quality
// ← fusion.py:280-290 (_flow_quality bits); cycle_mode ← ai/orchestrator.py:1922,2026;
// failure_class ← the ai/specialists/runtime.py `_defer_finding` call sites.
const DOMINANT_SIDES = ['LONG', 'SHORT', 'TIE', 'NONE'] as const;
const FLOW_QUALITIES = ['NONE', 'EXHAUSTION(svi_absorbing)'] as const;
const CYCLE_MODES = ['live_bias', 'shadow_compare'] as const;
const FAILURE_CLASSES = ['timeout', 'error', 'empty', 'loop', 'parse', 'no_call', 'warmup'] as const;

// Deterministic per-cursor cycle_id so a cycle's findings/fusion/brief AGREE (they are
// generated by independent seeded streams). ~1 in 13 cycles carries a null cycle_id —
// the client then falls back to panel_id grouping (`PAN-${ts}`, always aligned).
function mockCycleId(ts: number): string | null {
  return ts % (3600 * 13) < 3600 ? null : `CYC-${ts}`;
}

// A builder returns ONE row per cursor, EXCEPT `specialist_findings` which returns
// the whole 6-specialist panel for a cycle (all sharing the cycle's generated_at
// cursor) — the real table writes one row PER specialist PER cycle.
type RowBuilder = (
  product: ProductId,
  rng: Rng,
  cursor: number,
) => Record<string, unknown> | Record<string, unknown>[];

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
  // Killzone-window CVD, so the magnitude is a session's net signed volume — not the
  // trading-day total. Measured on GC's retained window: |close| runs ~170 (SYDNEY median)
  // to 1800 (the largest NEW_YORK in 30 days). The old ±20000 draw put the SESSION CVD
  // list's bars an order of magnitude off what the live card shows.
  session_cvd: (p, rng, ts) => ({
    timestamp: ts,
    instrument: contract(p),
    window_cvd: randInt(rng, -1800, 1800),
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
    composition_buy_pct: roundTo(randFloat(rng, 0.3, 0.7), 4),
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
    // Deliberately NOT equal to `timestamp`: the anchor and the detector stamp differ by
    // a measured p50 of 116 s on ES, and a mock that collapsed them would draw the same
    // square whether the fix worked or not (D456).
    last_trade_time: new Date((ts - randInt(rng, 5, 600)) * 1000).toISOString(),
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
  // D383 — the raw tape below the alert gate. No `threshold`: these rows never
  // cleared one, which is the whole reason the domain exists.
  trades: (p, rng, ts) => ({
    ts,
    instrument: contract(p),
    price: px(p, rng),
    volume: randInt(rng, 1, 24),
    side: pick(rng, SIDES),
    trade_id: `${contract(p)}:${ts}:${randInt(rng, 1, 999)}`,
  }),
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
      // BULLISH/BEARISH/NEUTRAL, the vocabulary the producer emits and the badge
      // colours on. SUPPORT/RESISTANCE was the four-way scheme and appears in no
      // stored row.
      implication: pick(rng, ['BULLISH', 'BEARISH', 'NEUTRAL'] as const),
      size_bucket: pick(rng, ['SMALL', 'MEDIUM', 'LARGE'] as const),
      window_seconds: 60,
      sample_count: randInt(rng, 5, 200),
      // History serves both rather than defaulting them, and a pre-F16 row has
      // neither, so the mock produces that row too.
      marker_state: rng() < 0.1 ? null : pick(rng, MARKER_STATES),
      distance_ticks: rng() < 0.1 ? null : randInt(rng, 0, 40),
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
    // Real wire enums (normalize_uoa_history): signal_type ∈ SPIKE/BLOCK/OTM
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
  // One cycle → the whole 6-specialist panel (one row per key), all sharing this
  // cycle's cycle_id/panel_id/generated_at. ~8% of cycles carry a null cycle_id
  // (the client falls back to panel_id grouping); ~12% of findings degrade with a
  // failure_class (dims the card). svi + cumulative_delta are always present (the
  // FLOW fold). Fields are EXACTLY the P12-0 specialist_findings contract set.
  specialist_findings: (p, rng, ts) => {
    const cycleId = mockCycleId(ts);
    const panelId = `PAN-${ts}`;
    return SPECIALIST_KEYS.map((key) => {
      const degraded = rng() < 0.12;
      const bias = pick(rng, SPECIALIST_BIASES);
      return {
        generated_at: ts,
        cycle_id: cycleId,
        panel_id: panelId,
        specialist_key: key,
        bias: degraded ? null : bias,
        state: pick(rng, SPECIALIST_STATES[key]),
        trajectory: pick(rng, ['STRENGTHENING', 'STEADY', 'FADING'] as const),
        confidence: degraded ? null : roundTo(randFloat(rng, 0.2, 0.95), 2),
        one_line: `${key.replace(/_/g, ' ')} reads ${degraded ? 'insufficient evidence' : bias.toLowerCase()}`,
        primary_level: rng() < 0.55 ? px(p, rng) : null,
        primary_level_role: rng() < 0.55 ? pick(rng, ['support', 'resistance'] as const) : null,
        degraded,
        failure_class: degraded ? pick(rng, FAILURE_CLASSES) : null,
        retry_count: degraded ? randInt(rng, 1, 3) : 0,
        latency_ms: randInt(rng, 400, 4200),
        provider: 'anthropic',
        model: pick(rng, ['claude-opus-4', 'claude-sonnet-4'] as const),
      };
    });
  },
  // One fused panel per cycle (aligned cycle_id via the shared cursor). Fields are
  // EXACTLY the P12-0 fusion_panels contract set; `flow_vote` is a JSON STRING
  // (matching the Text column the backend passes through verbatim).
  fusion_panels: (_p, rng, ts) => {
    const dominant = pick(rng, SPECIALIST_BIASES);
    const longScore = roundTo(randFloat(rng, 0, 5), 1);
    const shortScore = roundTo(randFloat(rng, 0, 5), 1);
    const vote = dominant === 'LONG' ? 1 : dominant === 'SHORT' ? -1 : 0;
    const flowVote = JSON.stringify({
      direction: dominant,
      vote,
      agreement: pick(rng, FLOW_AGREEMENTS),
      quality: pick(rng, FLOW_QUALITIES),
    });
    return {
      generated_at: ts,
      cycle_id: mockCycleId(ts),
      panel_id: `PAN-${ts}`,
      alignment_score: roundTo(Math.max(longScore, shortScore), 1),
      dimensions_aligned: randInt(rng, 0, 5),
      long_alignment_score: longScore,
      short_alignment_score: shortScore,
      dominant_side: pick(rng, DOMINANT_SIDES),
      shared_level_weight: rng() < 0.4 ? 1.5 : 1.0,
      flow_vote: flowVote,
      cycle_mode: pick(rng, CYCLE_MODES),
      cycle_complete: rng() < 0.9,
    };
  },
  // One canonical brief per cycle. Fields are EXACTLY the P12-0 staging_market_briefs
  // contract set; `content` carries a real `<brief_directive>` block (parsed for the
  // DIRECTIVE row bias) + a narrative. ~15% are REPAIRED; ~20% show an LLM/code
  // dimensions divergence (directive_ok false) so the fusion-strip badge exercises red.
  staging_market_briefs: (_p, rng, ts) => {
    const bias = pick(rng, SPECIALIST_BIASES);
    const repaired = rng() < 0.15;
    const dims = randInt(rng, 0, 5);
    const diverged = rng() < 0.2;
    const codeDims = diverged ? Math.min(5, dims + 1) : dims;
    const content =
      `<brief_directive>\n` +
      `regime: ${pick(rng, ['TREND', 'RANGE', 'SQUEEZE'] as const)}\n` +
      `bias: ${bias}\n` +
      `conviction: ${pick(rng, ['HIGH', 'MEDIUM', 'LOW'] as const)}\n` +
      `primary_p: 0.${randInt(rng, 45, 75)}\n` +
      `</brief_directive>\n\n` +
      `## PRIMARY HYPOTHESIS\nStanding ${bias} while the fused panel holds.\n`;
    return {
      generated_at: ts,
      cycle_id: mockCycleId(ts),
      panel_id: `PAN-${ts}`,
      session: pick(rng, ['ASIA', 'LONDON', 'NEW_YORK'] as const),
      dimensions_aligned: dims,
      code_dimensions_aligned: codeDims,
      directive_ok: !repaired && !diverged,
      directive_repaired: repaired,
      content,
    };
  },
  // One mech directive per cycle, aligned to that cycle's cycle_id/panel_id via the
  // shared hourly cursor. Fields are EXACTLY the P12-1 mech_directives contract set.
  // ~15% of cycles run llm-mode (no mech directive) → NO row (the timeline's "absent"
  // case). `brief_mode` mixes shadow / mech_shadow. The brain diff mirrors the backend
  // rule `match_bias = (bias == brain_bias) if brain_bias is not None else None`:
  // ~20% of referenced rows DISAGREE (brain_bias differs ⇒ match_bias false, the ✕
  // marker), ~15% have NO brain reference (brain_bias null ⇒ match_bias null, the
  // mech-mode / reference-miss case), the rest AGREE (match_bias true).
  mech_directives: (_p, rng, ts) => {
    if (rng() < 0.15) return []; // llm-mode cycle → no mech row
    const bias = pick(rng, SPECIALIST_BIASES);
    const roll = rng();
    let brainBias: string | null;
    let matchBias: boolean | null;
    if (roll < 0.15) {
      brainBias = null;
      matchBias = null;
    } else if (roll < 0.35) {
      brainBias = pick(rng, SPECIALIST_BIASES.filter((b) => b !== bias));
      matchBias = false;
    } else {
      brainBias = bias;
      matchBias = true;
    }
    return {
      generated_at: ts,
      cycle_id: mockCycleId(ts),
      panel_id: `PAN-${ts}`,
      brief_mode: pick(rng, ['shadow', 'mech_shadow'] as const),
      bias,
      brain_bias: brainBias,
      match_bias: matchBias,
    };
  },
  // One signal-pipeline attempt per tick. Real outcomes (attempts.py VALID_OUTCOMES:
  // EMITTED / NO_SIGNAL / VETOED / PIPELINE_ERROR / GATED) weighted toward the two the
  // #m-gated list + card decision section exercise (GATED, EMITTED). `decision_json` is a
  // REAL-shape `EmissionDecision.to_json()` STRING (shared builder), null for ~30% of
  // EMITTED (pre-shadow-mode / legacy attempts) and for NO_SIGNAL/VETOED. `failed_gate` ==
  // the decision's primary_reason for GATED (orchestrator.py:1384). `confidence` is the
  // Text TIER label (HIGH/MEDIUM/LOW), NOT numeric. Fields are EXACTLY the P13-0 contract set.
  signal_attempts: (p, rng, ts) => {
    const outcome = pick(rng, ['GATED', 'GATED', 'EMITTED', 'EMITTED', 'NO_SIGNAL', 'VETOED'] as const);
    const sigType = outcome === 'NO_SIGNAL' ? 'NO_SIGNAL' : pick(rng, ['LONG', 'SHORT'] as const);
    let decisionJson: string | null = null;
    let failedGate: string | null = null;
    let confidence: string | null = null;
    let signalId: string | null = null;
    let vetoReason: string | null = null;
    if (outcome === 'GATED') {
      const d = buildMockDecision(rng, { emit: false, mode: 'enforce' });
      decisionJson = JSON.stringify(d.json);
      failedGate = d.primaryReason; // the attempt row's failed_gate == the primary reason
      confidence = d.finalTier;
      // A gated attempt never reached the store's id-assignment step → no signal_id.
      if (failedGate === 'B1_CORROBORATED_OPPOSITION') vetoReason = 'corroborated opposition';
    } else if (outcome === 'EMITTED') {
      signalId = mockSignalCode(p, randInt(rng, 0, MOCK_SIGNAL_COUNT - 1));
      if (rng() < 0.7) {
        const d = buildMockDecision(rng, { emit: true, mode: pick(rng, ['shadow', 'enforce'] as const) });
        decisionJson = JSON.stringify(d.json);
        confidence = d.finalTier;
      } else {
        // pre-shadow-mode (legacy) attempt: no decision ran → decision_json null.
        confidence = pick(rng, ['HIGH', 'MEDIUM', 'LOW'] as const);
      }
    } else if (outcome === 'VETOED') {
      signalId = mockSignalCode(p, randInt(rng, 0, MOCK_SIGNAL_COUNT - 1));
      confidence = pick(rng, ['MEDIUM', 'LOW'] as const);
      vetoReason = pick(rng, ['opposing dealer flow', 'brief bias conflict', 'exhaustion signature'] as const);
    }
    return {
      created_at: ts,
      outcome,
      signal_id: signalId,
      signal_type: sigType,
      confidence,
      failed_gate: failedGate,
      veto_reason: vetoReason,
      bias_status: pick(rng, ['HOLDS', 'FLIPPED', 'INVALIDATED_AMBIGUOUS'] as const),
      suppressed_duplicate: rng() < 0.08,
      decision_json: decisionJson,
    };
  },
  // One confirmed transition per hourly cursor, cycling the SHARED 12-combo set
  // DETERMINISTICALLY by cursor index so any 12 consecutive rows (⊂ the ribbon's 24h/24-row
  // window) cover ALL SIX kinds × the three grades + nulls, ONSET ▲/▼, and a ✉ advisory mix.
  // Fields are EXACTLY the P14-0 regime_transitions contract set (magnitude/vol_regime jittered
  // per-row; conjunction_json in the REAL C1_VOL/C3_FLOW/C4_BRIEF shape).
  regime_transitions: (_p, rng, ts) => {
    const idx = Math.round((HISTORY_ANCHOR_S - ts) / REGIME_STEP);
    const combo = REGIME_COMBOS[((idx % REGIME_COMBOS.length) + REGIME_COMBOS.length) % REGIME_COMBOS.length];
    return { created_at: ts, ...regimeTransitionFields(combo, rng) };
  },
  // One resolved episode per cursor, cycling the SHARED shape table DETERMINISTICALLY by
  // cursor index so any 13 consecutive rows cover all six episode types, both sides, all
  // three verdicts, and a single-phase chain. Fields are EXACTLY the P6 pattern_episodes
  // contract set; `ts` is the resolve stamp, which is what the phase chain is spread back
  // from, so a row's `opened_at` + duration agree with its own transitions.
  pattern_episodes: (p, rng, ts) => {
    const idx = Math.round((HISTORY_ANCHOR_S - ts) / EPISODE_STEP);
    const shape = EPISODE_SHAPES[((idx % EPISODE_SHAPES.length) + EPISODE_SHAPES.length) % EPISODE_SHAPES.length];
    return { ts, ...episodeFields(p, shape, rng, ts) };
  },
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
    const built = build(product, rng, cursor);
    // A cycle may emit multiple rows (specialist_findings) that SHARE the cursor;
    // the real backend never splits a same-generated_at group, and the client
    // groups by cycle_id, so a shared cursor is faithful.
    const group = Array.isArray(built) ? built : [built];
    for (const row of group) {
      // ensure the cursor field carries the ascending cursor
      row[field] = cursor;
      rows.push(row);
    }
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

  let rows = getSeries(domain, product);
  // signal_attempts carries an optional exact-match `params.outcome` filter (mirrors the
  // backend server-side filter, history_api §_load_rows) — applied BEFORE before/since/limit
  // so a `{outcome:"GATED"}` request pages the newest GATED rows, not the newest-of-all.
  if (domain === 'signal_attempts' && typeof params.outcome === 'string') {
    const outcome = params.outcome;
    rows = rows.filter((r) => r.outcome === outcome);
  }
  rows = rows.filter((r) => (r[field] as number) < before);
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
