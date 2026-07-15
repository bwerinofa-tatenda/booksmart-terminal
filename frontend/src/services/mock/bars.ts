/**
 * Deterministic mock `get_bars` series (§5 P4a-0, D-H2). ONE bounded, seeded 1-min
 * OHLCV timeline is generated per product (stable across pages) and serves BOTH
 * request forms from the SAME canonical series so they are contiguous — the newest
 * page (no `before`) and any `before` scroll-back page share one anchor, so paging
 * before the oldest returned bar yields the immediately-preceding minute (no gap).
 *
 * The anchor is captured ONCE per JS session at `now` (minute-aligned), so the
 * newest bar sits at ~now — matching the live TRADE/PRICE_TICK stream (which stamps
 * `Date.now()`), instead of a fixed epoch ~weeks in the past. Paging older
 * eventually reaches the start of the bounded series → an EMPTY page (genuine
 * start-of-history). Reply shape matches the real backend: `{instrument, bars}`
 * with each bar `{time, open, high, low, close, volume, bidVolume, askVolume}`.
 */

import type { ProductId } from '../../products/registry';
import { MOCK_PRODUCT_FACTS } from './fixtures/events';
import { randFloat, randInt, roundToTick, seededStream } from './prng';

/** Session anchor (epoch s, minute-aligned): the newest bar of the series ≈ now. */
const BARS_ANCHOR_S = Math.floor(Date.now() / 60_000) * 60;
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

/** Newest `limit` bars of the canonical series (no-`before` / initial-load form). */
export function getMockBarsLatest(product: ProductId, limit: number): MockBarsReply {
  const cap = Math.max(1, Math.min(limit, CAP));
  const series = getBarsSeries(product);
  const rows = series.slice(Math.max(0, series.length - cap)); // newest `limit`, ascending
  return { instrument: MOCK_PRODUCT_FACTS[product].contract, bars: rows };
}

/** Deterministic count-based `before` page (see file header for semantics). */
export function getMockBarsBefore(product: ProductId, before: number, limit: number): MockBarsReply {
  const cap = Math.max(1, Math.min(limit, CAP));
  let rows = getBarsSeries(product).filter((b) => (b.time as number) < before);
  if (rows.length > cap) rows = rows.slice(rows.length - cap); // newest `limit`, ascending
  return { instrument: MOCK_PRODUCT_FACTS[product].contract, bars: rows };
}
