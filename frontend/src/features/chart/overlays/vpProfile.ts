/**
 * Client-side volume profile for the non-SESSION lookback (round-3 FIX 4).
 *
 * MIRRORS THE HOUSE MATH — the frozen backend formulas are the source of truth:
 *   • bin grid + per-bar spread → `indicators/volume_profile/tracker.py`
 *     `_round_to_bin` / `_bins_overlapping` / `_bar_requires_close_lump` /
 *     `_spread_side_volume` (each SIDE's volume is spread UNIFORMLY across the grid bins
 *     its [low, high] overlaps — buy and sell divmod SEPARATELY, mirroring seed_bar's two
 *     `_spread_side_volume` calls — with each side's remainder deposited at the close bin);
 *   • POC + value area → `indicators/volume_profile/analytics.py` `compute_poc`
 *     (max total volume, ties → lowest price) and `compute_value_area`
 *     (expand-from-POC to the heavier adjacent side, ties favour UPPER, until
 *     accumulated volume ≥ total × 0.70 — the `value_area_pct` config default).
 *
 * APPROX because bar-range spreading has no per-trade detail — labelled honestly at
 * the call site. Grid rounding is Python round-half-to-even (banker's), not JS half-up,
 * so half-bin prices land on the SAME bin as the backend (round-3 review #6).
 */

import { finiteNumber, isObject } from '../../../lib/guard';
import type { MinuteBar } from '../engine/types';
import type { VpBin, VpLive } from './data';

/** Per-bin accumulator. The two sides are kept apart all the way through the spread
 *  because `delta` is not recoverable from a running total, and because summing them
 *  before the divmod would change the DISTRIBUTION as well as the lean (a bar whose
 *  sides each floor-share to zero puts everything on the close bin; the same volume
 *  summed first spreads across the whole range). */
interface BinAcc {
  buy: number;
  sell: number;
}

// analytics.compute_value_area default `value_area_pct` (config.VolumeProfileConfig).
const VALUE_AREA_PCT = 0.7;
// tracker._bar_requires_close_lump: a bar wider than this ($) lumps at its close bin.
const CLOSE_LUMP_RANGE = 50.0;

/** Python `round(value, ndigits)` — half-to-even (banker's), mirroring CPython's `round`
 *  (JS `Math.round` is half-UP and grids exact half-bin prices one bin off the backend). */
function pyRound(value: number, ndigits: number): number {
  const factor = 10 ** ndigits;
  const scaled = value * factor;
  const floor = Math.floor(scaled);
  const rounded =
    Math.abs(scaled - floor - 0.5) < 1e-9
      ? floor % 2 === 0
        ? floor
        : floor + 1 // exact .5 → nearest even
      : Math.round(scaled);
  return rounded / factor;
}

/** round(x, 6) — mirrors the tracker's `round(..., 6)` grid snapping (banker's). */
function round6(x: number): number {
  return pyRound(x, 6);
}

/** tracker._round_to_bin: round(round(price / bin) * bin, 6) — both rounds banker's. */
function roundToBin(price: number, binSize: number): number {
  return round6(pyRound(price / binSize, 0) * binSize);
}

/** tracker._bar_requires_close_lump. */
function requiresCloseLump(low: number, high: number): boolean {
  return high < low || low <= 0 || high <= 0 || high - low > CLOSE_LUMP_RANGE;
}

/** tracker._bins_overlapping: the grid bins covered by [low, high], ascending. */
function binsOverlapping(low: number, high: number, binSize: number): number[] {
  const start = roundToBin(low, binSize);
  const end = roundToBin(high, binSize);
  if (end < start) return [];
  const steps = Math.round((end - start) / binSize);
  const out: number[] = [];
  for (let i = 0; i <= steps; i++) out.push(round6(start + i * binSize));
  return out;
}

/**
 * Derive the house VP bin width from a hydrated snapshot's `price_buckets` (only bins
 * with volume are present, so the MINIMUM positive consecutive price delta is the grid
 * step = cluster_ticks × tick_size). Returns null when it cannot be established.
 */
export function deriveBinWidth(priceBuckets: unknown): number | null {
  if (!Array.isArray(priceBuckets)) return null;
  const prices: number[] = [];
  for (const b of priceBuckets) {
    if (!isObject(b)) continue;
    const p = finiteNumber(b.price);
    if (p !== null) prices.push(p);
  }
  prices.sort((a, b) => a - b);
  let min = Infinity;
  for (let i = 1; i < prices.length; i++) {
    const d = prices[i] - prices[i - 1];
    if (d > 1e-9 && d < min) min = d;
  }
  return Number.isFinite(min) ? round6(min) : null;
}

/**
 * The wire's `price_buckets` as `VpBin[]`, ascending as the producer sent them.
 *
 * `tracker._price_buckets` writes `{price, volume, buy_volume, sell_volume}` to BOTH the
 * live VOLUME_PROFILE frame and the stored snapshot, and `VpLive` carries a signed
 * `delta` instead, so this is the whole of the conversion and it lives next to
 * `deriveBinWidth` because that is already the one place `price_buckets` is read.
 *
 * `volume` is taken from the producer rather than summed from the two sides. They agree
 * today, since the tracker's `Side` is binary, but the total is the field the producer
 * publishes and the one the snapshot stores; volume with no resolvable aggressor would
 * otherwise be drawn shorter than it is.
 *
 * A bucket missing any of the four, or carrying a non-numeric one, is DROPPED rather than
 * passed through, mirroring `parseBuckets` (`useStructureHistory.ts:89-100`). The payload
 * crosses the wire, and one NaN is enough to break the band's layout at draw time with
 * nothing raising.
 */
export function parseVpBins(priceBuckets: unknown): VpBin[] {
  if (!Array.isArray(priceBuckets)) return [];
  const out: VpBin[] = [];
  for (const raw of priceBuckets) {
    if (!isObject(raw)) continue;
    const price = finiteNumber(raw.price);
    const volume = finiteNumber(raw.volume);
    const buy = finiteNumber(raw.buy_volume);
    const sell = finiteNumber(raw.sell_volume);
    if (price === null || volume === null || buy === null || sell === null) continue;
    out.push({ price, volume, delta: buy - sell });
  }
  return out;
}

/** A client profile always carries its band. Unlike the live wire frame, which withholds the
 *  band below the occupied-bin floor and keeps the bins, a failed value area here returns null
 *  for the whole profile, so the three levels are never null while the object exists. */
export type ClientVp = VpLive & { poc: number; vah: number; val: number };

/**
 * Compute the client-side profile (POC/VAH/VAL + window extremes) from minute bars,
 * mirroring the house math. Returns null when the window is empty or the bin width is
 * unknown (the caller then falls back to the SESSION profile).
 */
export function computeClientVp(bars: readonly MinuteBar[], binSize: number | null): ClientVp | null {
  if (binSize === null || !(binSize > 0) || bars.length === 0) return null;

  const bins = new Map<number, BinAcc>(); // bin price → per-side volume
  let sessionHigh = -Infinity;
  let sessionLow = Infinity;

  for (const bar of bars) {
    if (bar.close <= 0) continue;
    // seed_bar spreads each SIDE separately (bid=buy, ask=sell), skipping a bar with no
    // classified volume — mirror that rather than distributing one combined total.
    const buy = Math.max(0, Math.round(bar.bidVolume));
    const sell = Math.max(0, Math.round(bar.askVolume));
    if (buy === 0 && sell === 0) continue;
    if (bar.high > sessionHigh) sessionHigh = bar.high;
    if (bar.low < sessionLow) sessionLow = bar.low;

    const list = requiresCloseLump(bar.low, bar.high) ? [] : binsOverlapping(bar.low, bar.high, binSize);
    if (list.length === 0) {
      // tracker._lump_bar_at_close deposits each side separately at the close bin, so the
      // lump carries a lean like every other bin rather than an anonymous total.
      addVolume(bins, roundToBin(bar.close, binSize), buy, sell);
      continue;
    }
    // _spread_side_volume × 2: each side floor-shares to every bin, its remainder to the
    // clamped close bin (buy and sell divmod independently — their remainders may differ).
    const closeBin = Math.min(Math.max(roundToBin(bar.close, binSize), list[0]), list[list.length - 1]);
    spreadSide(bins, list, closeBin, buy, 'buy');
    spreadSide(bins, list, closeBin, sell, 'sell');
  }

  if (bins.size === 0) return null;
  // Ascending by price, which both the POC tie-break below and the band layout depend on.
  const ordered: VpBin[] = [...bins.entries()]
    .sort((a, b) => a[0] - b[0])
    .map(([price, acc]) => ({ price, volume: acc.buy + acc.sell, delta: acc.buy - acc.sell }));
  const profile = computePocValueArea(ordered);
  if (profile === null) return null;
  return {
    poc: profile.poc,
    vah: profile.vah,
    val: profile.val,
    sessionHigh,
    sessionLow,
    // Client window has no prior-day reference (it's a rolling lookback, not a session).
    priorDay: null,
    bins: ordered,
  };
}

function addVolume(bins: Map<number, BinAcc>, price: number, buy: number, sell: number): void {
  const acc = bins.get(price);
  if (acc === undefined) bins.set(price, { buy, sell });
  else {
    acc.buy += buy;
    acc.sell += sell;
  }
}

/** tracker._spread_side_volume: floor share to every bin, the remainder to the close bin.
 *  Called once per side so the two divmods stay independent, exactly as seed_bar does. */
function spreadSide(
  bins: Map<number, BinAcc>,
  list: number[],
  closeBin: number,
  volume: number,
  side: 'buy' | 'sell',
): void {
  if (volume <= 0) return;
  const share = Math.floor(volume / list.length);
  const remainder = volume % list.length;
  const isBuy = side === 'buy';
  if (share > 0) for (const bp of list) addVolume(bins, bp, isBuy ? share : 0, isBuy ? 0 : share);
  if (remainder > 0) addVolume(bins, closeBin, isBuy ? remainder : 0, isBuy ? 0 : remainder);
}

/** analytics.compute_poc + compute_value_area over the ascending bin list. Reads `volume`
 *  only: the value area is a share of TOTAL traded volume and the lean plays no part. */
function computePocValueArea(bins: readonly VpBin[]): { poc: number; vah: number; val: number } | null {
  const total = bins.reduce((s, b) => s + b.volume, 0);
  if (total === 0) return null;

  // POC: highest volume; ties → lowest price. Ascending price + strict `>` keeps the
  // FIRST (lowest-price) maximum, matching compute_poc's (-volume, price) key.
  let pocIndex = 0;
  for (let i = 1; i < bins.length; i++) if (bins[i].volume > bins[pocIndex].volume) pocIndex = i;

  const target = total * VALUE_AREA_PCT;
  const last = bins.length - 1;
  let lo = pocIndex;
  let hi = pocIndex;
  let va = bins[pocIndex].volume;
  while (va < target && (lo > 0 || hi < last)) {
    const below = lo > 0 ? bins[lo - 1].volume : -1;
    const above = hi < last ? bins[hi + 1].volume : -1;
    if (above >= below) {
      hi += 1; // ties favour the upper side
      va += above;
    } else {
      lo -= 1;
      va += below;
    }
  }
  return { poc: bins[pocIndex].price, val: bins[lo].price, vah: bins[hi].price };
}
