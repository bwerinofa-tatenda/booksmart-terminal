/**
 * Degraded fixtures (§5 P2 pin) + generic nested-degrade helpers for the §4.8 r2
 * nested-schema fixture matrix. Used by the mock orchestrator (occasional
 * degraded emission) and the guard tests.
 */

import type { ProductId } from '../../../products/registry';
import { pick, randFloat, randInt, roundTo, roundToTick, type Rng } from '../prng';
import { buildEvent, MOCK_PRODUCT_FACTS } from './events';

/* -- pinned degraded EVENT fixtures ---------------------------------------- */

/** OPTIONS_LADDER: an ABSENT bucket (`1dte` omitted); `zero_gamma` null outside
 *  all/0dte; components include `oi_shift_score` (all already true in the normal
 *  builder — here `1dte` is dropped to exercise the missing-bucket "—" path). */
export function degradedOptionsLadder(product: ProductId, rng: Rng): Record<string, unknown> {
  const ev = buildEvent('OPTIONS_LADDER', product, rng);
  const buckets = { ...(ev.buckets as Record<string, unknown>) };
  delete buckets['1dte'];
  return { ...ev, buckets };
}

/** REGIME_UPDATE with null rungs (unfilled windows). */
export function degradedRegimeUpdate(product: ProductId, rng: Rng): Record<string, unknown> {
  const ev = buildEvent('REGIME_UPDATE', product, rng);
  const timeframes = { ...(ev.timeframes as Record<string, unknown>) };
  timeframes['4h'] = { price_regime: null, vol_regime: null, returns_points: null, range_points: null };
  timeframes['8h'] = { price_regime: null, vol_regime: null, returns_points: null, range_points: null };
  return { ...ev, timeframes };
}

/** COB_SNAPSHOT with null balance fields (book-empty → "—"). */
export function degradedCobSnapshot(product: ProductId, rng: Rng): Record<string, unknown> {
  const ev = buildEvent('COB_SNAPSHOT', product, rng);
  return { ...ev, balance: { bid_pct: null, near_bid_pct: null } };
}

/** DELTA with `returns_points` null across rungs (warming up). */
export function degradedDelta(product: ProductId, rng: Rng): Record<string, unknown> {
  const f = MOCK_PRODUCT_FACTS[product];
  const timeframes: Record<string, unknown> = {};
  for (const tf of ['5m', '10m', '15m', '30m', '1h', '4h', '8h']) {
    const buy = randInt(rng, 200, 5000);
    const sell = randInt(rng, 200, 5000);
    timeframes[tf] = {
      delta: buy - sell,
      buy_volume: buy,
      sell_volume: sell,
      imbalance: roundTo((buy - sell) / (buy + sell), 3),
      delta_rate: randInt(rng, -400, 400),
      trade_count: randInt(rng, 50, 2000),
      returns_points: null,
      returns_pct: null,
      window_fill_pct: roundTo(randFloat(rng, 0, 0.49), 2),
      window_seconds: 300,
    };
  }
  return {
    eventType: 'DELTA',
    instrument: f.contract,
    timestamp: Math.floor(Date.now() / 1000),
    timeframes,
    session_cvd: randInt(rng, -8000, 8000),
    killzone_cvd: randInt(rng, -8000, 8000),
    full_session_cvd: randInt(rng, -20000, 20000),
  };
}

/** UOA_STATUS degraded — mirrors the real backend degraded shape (server.py:1163-1170):
 *  the fixed degraded message + the short ['SPIKE'] set. SWEEP is not a UOA signal type
 *  (the real vocabulary is SPIKE/BLOCK/UNUSUAL_RATIO; degraded emits exactly ['SPIKE']). */
export function degradedUoaStatus(): Record<string, unknown> {
  return {
    eventType: 'UOA_STATUS',
    degraded: true,
    message: 'Volume-spike mode: block trades unavailable',
    supported_signals: ['SPIKE'],
  };
}

/** OPTIONS_STATUS disconnected. */
export function degradedOptionsStatus(): Record<string, unknown> {
  return { eventType: 'OPTIONS_STATUS', connected: false, message: 'Options feed disconnected' };
}

/** A degraded COB block within ε of a level.
 *  @public — forward-looking fixture (a base for later phases; not yet wired). */
export function degradedCobBlock(product: ProductId, rng: Rng): Record<string, unknown> {
  const f = MOCK_PRODUCT_FACTS[product];
  return {
    price: roundToTick(2650 + randInt(rng, -20, 20) * f.tick_size, f.tick_size),
    size: randInt(rng, 100, 1500),
    side: pick(rng, ['BID', 'ASK'] as const),
    age_s: randInt(rng, 1, 300),
  };
}

/* -- generic nested-degrade helpers (§4.8 r2 matrix) ----------------------- */

export function omitKey(
  obj: Record<string, unknown>,
  key: string,
): Record<string, unknown> {
  const rest: Record<string, unknown> = {};
  for (const k of Object.keys(obj)) if (k !== key) rest[k] = obj[k];
  return rest;
}

export function withUnknownKey(obj: Record<string, unknown>): Record<string, unknown> {
  return { ...obj, __unknown_extra__: 'ignored' };
}

/**
 * The six §4.8 degrade variants for a valid nested OBJECT sample. `missingKey`
 * removes `keyToOmit`. Feed each to the shape's guard and assert the documented
 * result (object guards: all → null except `unknownExtraKey` → valid).
 */
export function nestedDegradeVariants(
  valid: Record<string, unknown>,
  keyToOmit: string,
): {
  missingObject: undefined;
  missingKey: Record<string, unknown>;
  nullValue: null;
  wrongScalar: string;
  emptyArray: unknown[];
  unknownExtraKey: Record<string, unknown>;
} {
  return {
    missingObject: undefined,
    missingKey: omitKey(valid, keyToOmit),
    nullValue: null,
    wrongScalar: 'not-an-object',
    emptyArray: [],
    unknownExtraKey: withUnknownKey(valid),
  };
}
