/**
 * High-resting-order (COB) block composition (§5 P4b "COB blocks draw", D9). Live
 * COB_SNAPSHOT `blocks[{price,size,...}]` → the `cob` slice of `LevelsData`; the
 * engine's (P4a) pre-price pass renders the right-aligned `w=min(90,size/8)` bars
 * + the gutter `cob` chip "RESTING {size}" VERBATIM. Blocks that merged into a key
 * level (D9 dedup, `mergedCobPrices` from `composeKeyLevels`) are NOT drawn again.
 */

import type { CobLevel } from '../engine/types';
import type { CobGear } from '../../../store/overlaySettings';
import type { CobBlockLive } from './data';
import { roundToTick } from './format';

export interface CobInput {
  cobBlocks: readonly CobBlockLive[];
  mergedCobPrices: ReadonlySet<number>;
  tickSize: number;
  gear: CobGear;
}

/** Standalone COB blocks (post ε-dedup, ≥ min block size). */
export function composeCob(input: CobInput): CobLevel[] {
  const { cobBlocks, mergedCobPrices, tickSize, gear } = input;
  const out: CobLevel[] = [];
  const seen = new Set<number>();
  for (const b of cobBlocks) {
    if (!Number.isFinite(b.price) || !Number.isFinite(b.size)) continue;
    if (b.size < gear.minBlockSize) continue;
    const key = roundToTick(b.price, tickSize);
    if (mergedCobPrices.has(key)) continue; // merged into a key level (D9)
    if (seen.has(key)) continue; // one block per tick price (newest wins upstream)
    seen.add(key);
    out.push({ px: b.price, size: b.size, d: `RESTING ${Math.round(b.size)}` });
  }
  return out;
}
