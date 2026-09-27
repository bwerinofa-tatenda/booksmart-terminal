/**
 * Phase-owned runtime guards for the consumed nested shapes (§4.8 r2). Each takes
 * an `unknown` (the nested field) and returns a typed value or `null`.
 *
 * Discipline: absent object / missing required key / wrong scalar type → `null`
 * (→ the phase's "—" null-state). Nullable wire fields stay `null` (NEVER coerced
 * to 0). Unknown extra keys are ignored. Empty arrays are valid empties, not null.
 *
 * P2 authors the foundation guards for the shapes §4.8 enumerates; later phases
 * bind them at their pinned consumption points.
 */

import { finiteNumber, isArray, isObject, str } from '../lib/guard';
import type {
  AxisR,
  AxisRVerdict,
  CobBalance,
  CobBin,
  CobRegime,
  DeltaTimeframeKey,
  DeltaState,
  DeltaTimeframeRow,
  DeltaTimeframes,
  Hvn,
  LadderBucket,
  LadderBucketKey,
  LadderBuckets,
  LadderHedging,
  LadderRung,
  PriorDay,
  RegimeDetectorAnchor,
  RegimeRow,
  RegimeTimeframeKey,
  RegimeTimeframes,
  WallRef,
  ZeroGammaStatus,
} from './events';
import {
  AXIS_R_VERDICTS,
  DELTA_STATES,
  DELTA_TIMEFRAME_KEYS,
  LADDER_BUCKET_KEYS,
  REGIME_TIMEFRAME_KEYS,
  ZERO_GAMMA_STATUSES,
} from './events';
import type { MarketCalendar, ProductFacts, ServerFacts, SessionSpec } from './hello';

/* -- HELLO.data.product / .server ----------------------------------------- */

function parseSessions(v: unknown): readonly SessionSpec[] | null {
  if (!isArray(v)) return null;
  const out: SessionSpec[] = [];
  for (const raw of v) {
    if (!isObject(raw)) return null;
    const name = str(raw.name);
    const start_utc = str(raw.start_utc);
    const end_utc = str(raw.end_utc);
    if (name === null || start_utc === null || end_utc === null) return null;
    out.push({ name, start_utc, end_utc });
  }
  return out;
}

const ET_TZ = 'America/New_York';
const HM = /^\d{2}:\d{2}$/;
const YMD = /^\d{4}-\d{2}-\d{2}$/;

function parseMarketCalendar(v: unknown): MarketCalendar | null {
  if (!isObject(v)) return null;
  const tz = str(v.tz);
  const open = str(v.open);
  const close = str(v.close);
  if (tz !== ET_TZ || open === null || close === null) return null;
  if (!HM.test(open) || !HM.test(close)) return null;
  if (!isArray(v.holidays)) return null;
  const holidays: string[] = [];
  for (const raw of v.holidays) {
    const day = str(raw);
    if (day === null || !YMD.test(day)) return null;
    holidays.push(day);
  }
  return { tz, open, close, holidays };
}

export function parseProductFacts(v: unknown): ProductFacts | null {
  if (!isObject(v)) return null;
  const tick_size = finiteNumber(v.tick_size);
  const tick_value = finiteNumber(v.tick_value);
  const price_decimals = finiteNumber(v.price_decimals);
  const product_id = str(v.product_id);
  const root_symbol = str(v.root_symbol);
  const exchange = str(v.exchange);
  const name = str(v.name);
  const contract = str(v.contract);
  // NOT in the required set below, deliberately: an older server omits it, and
  // rejecting the whole product block would take the tick size and the sessions
  // down with it over a chart marker. Absent or non-numeric reads as "nothing
  // has rolled", which is the same answer and the safe one.
  const roll_epoch = finiteNumber(v.roll_epoch);
  // Same reasoning as roll_epoch: absent or unusable reads as "no calendar",
  // which disables the presets rather than taking the whole block down.
  const market_hours = parseMarketCalendar(v.market_hours);
  const sessions = parseSessions(v.sessions);
  if (
    tick_size === null ||
    tick_value === null ||
    price_decimals === null ||
    product_id === null ||
    root_symbol === null ||
    exchange === null ||
    name === null ||
    contract === null ||
    sessions === null
  ) {
    return null;
  }
  return {
    product_id,
    root_symbol,
    exchange,
    name,
    tick_size,
    tick_value,
    price_decimals,
    contract,
    roll_epoch,
    market_hours,
    sessions,
  };
}

export function parseServerFacts(v: unknown): ServerFacts | null {
  if (!isObject(v)) return null;
  const ws_contract = finiteNumber(v.ws_contract);
  if (ws_contract === null || !isObject(v.retention_days)) return null;
  const retention_days: Record<string, number | null> = {};
  for (const [k, raw] of Object.entries(v.retention_days)) {
    retention_days[k] = raw === null ? null : finiteNumber(raw);
  }
  return { ws_contract, retention_days };
}

/* -- DELTA.timeframes ------------------------------------------------------ */

function parseAxisR(v: unknown): AxisR | null {
  if (!isObject(v)) return null;
  const { verdict, side, below_floor } = v;
  if (typeof verdict !== 'string') return null;
  if (!(AXIS_R_VERDICTS as readonly string[]).includes(verdict)) return null;
  if (side !== null && side !== 'BUY' && side !== 'SELL') return null;
  if (typeof below_floor !== 'boolean') return null;
  return { verdict: verdict as AxisRVerdict, side, below_floor };
}

function parseDeltaState(v: unknown): DeltaState | null {
  if (typeof v !== 'string') return null;
  if (!(DELTA_STATES as readonly string[]).includes(v)) return null;
  return v as DeltaState;
}

function parseDeltaRow(v: unknown): DeltaTimeframeRow | null {
  if (!isObject(v)) return null;
  const delta = finiteNumber(v.delta);
  const buy_volume = finiteNumber(v.buy_volume);
  const sell_volume = finiteNumber(v.sell_volume);
  const imbalance = finiteNumber(v.imbalance);
  const delta_rate = finiteNumber(v.delta_rate);
  const trade_count = finiteNumber(v.trade_count);
  const window_fill_pct = finiteNumber(v.window_fill_pct);
  const window_seconds = finiteNumber(v.window_seconds);
  // Required numerics — a missing/wrong core field makes the rung unusable.
  if (
    delta === null ||
    buy_volume === null ||
    sell_volume === null ||
    imbalance === null ||
    delta_rate === null ||
    trade_count === null ||
    window_fill_pct === null ||
    window_seconds === null
  ) {
    return null;
  }
  return {
    delta,
    buy_volume,
    sell_volume,
    imbalance,
    delta_rate,
    trade_count,
    // nullable on the wire — stays null, never 0.
    returns_points: finiteNumber(v.returns_points),
    returns_pct: finiteNumber(v.returns_pct),
    window_fill_pct,
    window_seconds,
    // An unreadable verdict degrades this FIELD, never the row: the numbers
    // beside it are still good, and the cell renders "—".
    axis_r: parseAxisR(v.axis_r),
    // Absent on every row but 30m, and on any server too old to send it.
    // Both land on null, which the header reads as WARMING UP.
    delta_state: parseDeltaState(v.delta_state),
  };
}

export function parseDeltaTimeframes(v: unknown): DeltaTimeframes | null {
  if (!isObject(v)) return null;
  const out: DeltaTimeframes = {};
  for (const key of DELTA_TIMEFRAME_KEYS) {
    const row = parseDeltaRow(v[key]);
    if (row !== null) out[key as DeltaTimeframeKey] = row;
  }
  return out;
}

/* -- REGIME_UPDATE.timeframes ---------------------------------------------- */

function parseRegimeRow(v: unknown): RegimeRow | null {
  if (!isObject(v)) return null;
  return {
    price_regime: str(v.price_regime),
    vol_regime: str(v.vol_regime),
    returns_points: finiteNumber(v.returns_points),
    range_points: finiteNumber(v.range_points),
  };
}

export function parseRegimeTimeframes(v: unknown): RegimeTimeframes | null {
  if (!isObject(v)) return null;
  const out: RegimeTimeframes = {};
  for (const key of REGIME_TIMEFRAME_KEYS) {
    const row = parseRegimeRow(v[key]);
    if (row !== null) out[key as RegimeTimeframeKey] = row;
  }
  return out;
}

/* -- REGIME_UPDATE.anchors ------------------------------------------------- */

const REGIME_AXES: readonly string[] = ['PRICE', 'VOL'];

/**
 * One detector anchor (#109). `axis` and `window` are validated against the closed sets
 * rather than taken on trust, because a bad pair would key an anchor no consumer looks up
 * and vanish silently; dropping the entry keeps the array's length honest.
 *
 * `label_started` and `label_seeded_at` are coerced ISO → epoch SECONDS here so they share a
 * unit with the history path's `createdAt`. Only a string is accepted: `null` renders as
 * "cannot be stated", which is a safe null-state, while guessing at seconds-vs-milliseconds
 * for some other shape would put a confidently wrong duration on the page.
 */
function isoSeconds(v: unknown): number | null {
  const s = str(v);
  if (s === null) return null;
  const ms = Date.parse(s);
  return Number.isNaN(ms) ? null : Math.round(ms / 1000);
}

function parseRegimeAnchor(v: unknown): RegimeDetectorAnchor | null {
  if (!isObject(v)) return null;
  const axis = str(v.axis);
  const window = str(v.window);
  const confirmed_label = str(v.confirmed_label);
  if (axis === null || !REGIME_AXES.includes(axis)) return null;
  if (window === null || !(REGIME_TIMEFRAME_KEYS as readonly string[]).includes(window)) return null;
  if (confirmed_label === null) return null;
  return {
    axis: axis as RegimeDetectorAnchor['axis'],
    window: window as RegimeTimeframeKey,
    confirmed_label,
    label_started: isoSeconds(v.label_started),
    // Absent on a pre-#127 backend → null, and the anchor falls back to "—" exactly as before.
    label_seeded_at: isoSeconds(v.label_seeded_at),
  };
}

/** `[]` for absent/non-array — an older backend simply does not send the key, and that is
 *  the signal the consumer uses to fall back to the published history. */
export function parseRegimeAnchors(v: unknown): readonly RegimeDetectorAnchor[] {
  if (!isArray(v)) return [];
  const out: RegimeDetectorAnchor[] = [];
  for (const raw of v) {
    const anchor = parseRegimeAnchor(raw);
    if (anchor !== null) out.push(anchor);
  }
  return out;
}

/* -- OPTIONS_LADDER.buckets ------------------------------------------------ */

function parseWall(v: unknown): WallRef | null {
  if (!isObject(v)) return null;
  const strike = finiteNumber(v.strike);
  const gex = finiteNumber(v.gex);
  if (strike === null || gex === null) return null;
  return { strike, gex };
}

function parseLadderRungs(v: unknown): readonly LadderRung[] {
  if (!isArray(v)) return [];
  const out: LadderRung[] = [];
  for (const raw of v) {
    if (!isObject(raw)) continue;
    const strike = finiteNumber(raw.strike);
    const gex = finiteNumber(raw.gex);
    if (strike === null || gex === null) continue;
    out.push({ strike, gex });
  }
  return out;
}

function parseHedging(v: unknown): LadderHedging | null {
  if (!isObject(v)) return null;
  const score = finiteNumber(v.score);
  const regime_intensity = finiteNumber(v.regime_intensity);
  const direction = str(v.direction);
  const regime = str(v.regime);
  if (score === null || regime_intensity === null || direction === null || regime === null) {
    return null;
  }
  // components: opaque pass-through — rendered dynamically (§4.3).
  const components: Record<string, unknown> = isObject(v.components) ? { ...v.components } : {};
  return { score, direction, regime, regime_intensity, components };
}

// An unrecognised status degrades to null rather than reaching the render, so a
// server that grows a sixth value shows the em dash instead of a raw token.
function parseZeroGammaStatus(v: unknown): ZeroGammaStatus | null {
  return typeof v === 'string' && (ZERO_GAMMA_STATUSES as readonly string[]).includes(v)
    ? (v as ZeroGammaStatus)
    : null;
}

function parseLadderBucket(v: unknown): LadderBucket | null {
  if (!isObject(v)) return null;
  const net_gex = finiteNumber(v.net_gex);
  const gross_gex = finiteNumber(v.gross_gex);
  const pc_ratio = finiteNumber(v.pc_ratio);
  const hedging = parseHedging(v.hedging);
  // pc_ratio is nullable from B2: absent means no call traded, not a bad payload.
  if (net_gex === null || gross_gex === null || hedging === null) {
    return null;
  }
  return {
    net_gex,
    gross_gex,
    call_wall: parseWall(v.call_wall),
    put_wall: parseWall(v.put_wall),
    // nullable — null outside all/0dte is correct, not a bug (§4.3), and the
    // status below says which kind of null this is.
    zero_gamma: finiteNumber(v.zero_gamma),
    zero_gamma_status: parseZeroGammaStatus(v.zero_gamma_status),
    pc_ratio,
    ladder: parseLadderRungs(v.ladder),
    hedging,
    unavailable_reason:
      typeof v.unavailable_reason === 'string' ? v.unavailable_reason : null,
  };
}

export function parseLadderBuckets(v: unknown): LadderBuckets | null {
  if (!isObject(v)) return null;
  const out: LadderBuckets = {};
  for (const key of LADDER_BUCKET_KEYS) {
    if (!(key in v)) continue; // empty buckets are OMITTED — absent is honest.
    const bucket = parseLadderBucket(v[key]);
    if (bucket !== null) out[key as LadderBucketKey] = bucket;
  }
  return out;
}

/* -- COB_SNAPSHOT.bins / .balance / .regime -------------------------------- */

export function parseCobBins(v: unknown): CobBin[] | null {
  if (!isArray(v)) return null;
  const out: CobBin[] = [];
  for (const raw of v) {
    if (!isObject(raw)) continue;
    const price = finiteNumber(raw.price);
    const bid = finiteNumber(raw.bid);
    const ask = finiteNumber(raw.ask);
    if (price === null || bid === null || ask === null) continue;
    out.push({ price, bid, ask });
  }
  return out;
}

export function parseCobBalance(v: unknown): CobBalance | null {
  if (!isObject(v)) return null;
  // Both fields are nullable on the wire — null stays null (book-empty → "—").
  return { bid_pct: finiteNumber(v.bid_pct), near_bid_pct: finiteNumber(v.near_bid_pct) };
}

export function parseCobRegime(v: unknown): CobRegime | null {
  if (!isObject(v)) return null;
  return {
    state: str(v.state),
    confidence: finiteNumber(v.confidence),
    shiftTicks: finiteNumber(v.shift_ticks),
    shiftBasis: str(v.shift_basis),
    dwellSeconds: finiteNumber(v.dwell_s),
  };
}

/* -- VOLUME_PROFILE.hvns / .prior_day -------------------------------------- */

export function parseHvns(v: unknown): Hvn[] | null {
  if (!isArray(v)) return null;
  const out: Hvn[] = [];
  for (const raw of v) {
    if (!isObject(raw)) continue;
    const price = finiteNumber(raw.price);
    const volume = finiteNumber(raw.volume);
    const delta = finiteNumber(raw.delta);
    if (price === null || volume === null || delta === null) continue;
    out.push({ price, volume, delta });
  }
  return out;
}

export function parsePriorDay(v: unknown): PriorDay | null {
  // prior_day is nullable on the wire (§4.3) — null/absent → null.
  if (!isObject(v)) return null;
  const date = str(v.date);
  const poc = finiteNumber(v.poc);
  const vah = finiteNumber(v.vah);
  const val = finiteNumber(v.val);
  if (date === null || poc === null || vah === null || val === null) return null;
  return { date, poc, vah, val };
}
