/**
 * Deterministic mock `get_bars` `before` scroll-back form (§5 P4a-0, D-H2). A
 * bounded, seeded 1-min OHLCV series is generated ONCE per product (stable
 * across pages), then paged: bars strictly before `before`, newest `limit`,
 * returned ASCENDING. Paging older (`before = oldest returned bar time`)
 * eventually reaches the start of the bounded series and returns an EMPTY page —
 * a genuine start-of-history. The reply shape matches the real backend and the
 * legacy form: `{instrument, bars}` with each bar
 * `{time, open, high, low, close, volume, bidVolume, askVolume}`.
 */

import type { ProductId } from '../../products/registry';
import { MOCK_PRODUCT_FACTS } from './fixtures/events';
import { randFloat, randInt, roundToTick, seededStream } from './prng';

/** Fixed anchor (epoch s, :00-aligned) — the newest bar of the series. */
const BARS_ANCHOR_S = 1_780_000_000;
/** Bounded length so paging older terminates (~100h of 1-min bars). */
const BARS_SERIES_LEN = 6000;
const CAP = 5000;

function base(product: ProductId): number {
  return { gc: 2650, es: 5900, nq: 21000 }[product];
}

const seriesCache = new Map<ProductId, Record<string, unknown>[]>();

function getBarsSeries(product: ProductId): Record<string, unknown>[] {
  const cached = seriesCache.get(product);
  if (cached) return cached;
  const f = MOCK_PRODUCT_FACTS[product];
  const rng = seededStream(product, 'bars-before');
  const anchor = Math.floor(BARS_ANCHOR_S / 60) * 60;
  const rows: Record<string, unknown>[] = [];
  let price = roundToTick(base(product), f.tick_size);
  for (let i = 0; i < BARS_SERIES_LEN; i++) {
    const time = anchor - (BARS_SERIES_LEN - 1 - i) * 60; // ascending
    const open = price;
    const close = roundToTick(open + randFloat(rng, -5, 5) * f.tick_size, f.tick_size);
    const high = roundToTick(Math.max(open, close) + randFloat(rng, 0, 4) * f.tick_size, f.tick_size);
    const low = roundToTick(Math.min(open, close) - randFloat(rng, 0, 4) * f.tick_size, f.tick_size);
    const volume = randInt(rng, 50, 1500);
    const bidVolume = randInt(rng, 10, volume);
    rows.push({ time, open, high, low, close, volume, bidVolume, askVolume: volume - bidVolume });
    price = close;
  }
  seriesCache.set(product, rows);
  return rows;
}

interface MockBarsReply {
  instrument: string;
  bars: Record<string, unknown>[];
}

/** Deterministic count-based `before` page (see file header for semantics). */
export function getMockBarsBefore(product: ProductId, before: number, limit: number): MockBarsReply {
  const cap = Math.max(1, Math.min(limit, CAP));
  let rows = getBarsSeries(product).filter((b) => (b.time as number) < before);
  if (rows.length > cap) rows = rows.slice(rows.length - cap); // newest `limit`, ascending
  return { instrument: MOCK_PRODUCT_FACTS[product].contract, bars: rows };
}
