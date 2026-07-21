/**
 * Liquidity stack/pull EVENT composition (§5 P4b "Stack/pull", D9). Live
 * LIQUIDITY_MARKER events (STACKING → up/bull, PULLING → down/bear — the REAL
 * vocabulary, dynamics.py:255) → the `lqm` slice of `LevelsData`. Compose only
 * FILTERS by lookback + at-key-level and passes raw signed events; the engine's
 * draw pass clusters nearby events in SCREEN space and renders per-cluster NETS
 * (operator design 2026-07-20) — so no per-price dedup here: dropping repeat events
 * at one price would corrupt the cluster net.
 *
 * BOTH the MIN SIZE threshold (on the cluster net) and the maxMarks cap (on the
 * number of drawn clusters) are applied DRAW-side (operator 2026-07-21): capping raw
 * events here would let a burst of tiny events evict the large marks the cap/threshold
 * exist to surface, and could split an offsetting pair across the cap boundary so its
 * displayed net becomes a directional lie instead of the intended ~0.
 */

import type { LqmMark } from '../engine/types';
import type { StackPullGear } from '../../../store/overlaySettings';
import type { MarkerLive } from './data';

export interface StackPullInput {
  markers: readonly MarkerLive[];
  gear: StackPullGear;
  nowSec: number;
}

export function composeStackPull(input: StackPullInput): LqmMark[] {
  const { markers, gear, nowSec } = input;
  const cutoff = nowSec - Math.max(0, gear.lookbackMin) * 60;
  const out: LqmMark[] = [];
  // every in-lookback event is emitted (bounded by the upstream marker buffer); the
  // maxMarks cap is applied to CLUSTERS in the draw pass, not to raw events here.
  for (let i = markers.length - 1; i >= 0; i--) {
    const m = markers[i];
    if (m.ts < cutoff) continue;
    if (gear.atKeyLevelOnly && !m.atKeyLevel) continue;
    out.push({ px: m.price, side: m.side, dv: m.volumeDelta, t: m.ts });
  }
  return out;
}
