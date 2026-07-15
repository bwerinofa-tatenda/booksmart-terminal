/**
 * GEX walls + zero-γ composition (§5 P4b "GEX walls + zero-γ"). A selected
 * OPTIONS_LADDER DTE bucket → the `gex`/`zg` slices of `LevelsData`; the engine's
 * (P4a) pre-price pass draws walls = 1px dashed [6,4] accent @0.8α and zero-γ =
 * 1px dashed [2,3] ink-mid @0.8α VERBATIM. GEX walls are the ONLY overlay that
 * extends the y-range (§5 P4a pin) via the engine's `levelsYExtras`.
 *
 * y-range inverted-wall GUARD (P4a-review carry-in): a live bucket can emit an
 * inverted `put_wall.strike ≥ call_wall.strike` that, once unioned into the
 * y-range, crushes the price pane. Per the P4a pin ("walls crush the pane → STOP
 * and log; do NOT silently distort") we CLAMP — the inverted walls are excluded
 * from the drawn set (and therefore from the y-range union) and the condition is
 * logged for arbitration. The normal case (call > put) is unaffected.
 */

import type { LadderBucket } from '../../../types/events';
import type { GexGear } from '../../../store/overlaySettings';
import type { LevelLine } from '../engine/types';
import { compactSigned } from './format';

export interface GexResult {
  gex: LevelLine[];
  zg: LevelLine | null;
}

let warnedInverted = false;

export function composeGex(bucket: LadderBucket | null, gear: GexGear): GexResult {
  if (!bucket) return { gex: [], zg: null };
  const call = bucket.call_wall;
  const put = bucket.put_wall;

  const gex: LevelLine[] = [];
  if (call && put && put.strike >= call.strike) {
    // inverted walls — clamp out of the draw + y-range union, log for arbitration.
    if (!warnedInverted) {
      warnedInverted = true;
      console.warn(
        `[gex overlay] inverted walls (put_wall ${put.strike} ≥ call_wall ${call.strike}); ` +
          'excluded from the y-range to avoid crushing the price pane (P4a-review guard).',
      );
    }
  } else {
    if (call) gex.push({ px: call.strike, cls: 'gex', d: `CALL WALL · ${compactSigned(call.gex)}` });
    if (put) gex.push({ px: put.strike, cls: 'gex', d: `PUT WALL · ${compactSigned(put.gex)}` });
  }

  const zg =
    gear.showZeroGamma && bucket.zero_gamma !== null
      ? { px: bucket.zero_gamma, cls: 'zg' as const, d: 'ZERO-Γ' }
      : null;

  return { gex, zg };
}

/** Test-only reset of the one-shot inverted-wall warn latch. */
export function __resetGexWarn(): void {
  warnedInverted = false;
}
