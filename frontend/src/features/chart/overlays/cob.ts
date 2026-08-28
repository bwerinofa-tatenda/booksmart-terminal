/**
 * High-resting-order (COB) block composition (§5 P4b "COB blocks draw", D9). Live
 * COB_SNAPSHOT `blocks[{price,size,...}]` → the `cob` slice of `LevelsData`, which
 * `engine/restingBand.ts` draws in the ruled 90 px column and labels with the size.
 *
 * This used to compose a `d` description as well, "RESTING {size}", for a chip in the
 * label gutter. G7 removed that chip, so the size reaches the trader once, from the band,
 * and the price is the only other thing a block carries.
 *
 * D9 clause (d) also skipped a block that had merged into a key level. That was a GUTTER
 * dedup, pinned while both surfaces were chips; once G7 moved COB to the band it was
 * suppressing the only place the size was left, so D463 removed it. The merge survives as
 * the level's `+RESTING` suffix and no longer decides what the column holds.
 */

import type { CobLevel } from '../engine/types';
import type { CobGear } from '../../../store/overlaySettings';
import type { CobBlockLive } from './data';
import { roundToTick } from './format';

export interface CobInput {
  cobBlocks: readonly CobBlockLive[];
  tickSize: number;
  gear: CobGear;
}

/** COB blocks for the resting column (one per tick, >= min block size). */
export function composeCob(input: CobInput): CobLevel[] {
  const { cobBlocks, tickSize, gear } = input;
  const out: CobLevel[] = [];
  const seen = new Set<number>();
  for (const b of cobBlocks) {
    if (!Number.isFinite(b.price) || !Number.isFinite(b.size)) continue;
    if (b.size < gear.minBlockSize) continue;
    const key = roundToTick(b.price, tickSize);
    if (seen.has(key)) continue; // one block per tick price (newest wins upstream)
    seen.add(key);
    out.push({ px: b.price, size: b.size });
  }
  return out;
}
