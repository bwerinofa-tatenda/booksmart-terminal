/**
 * Liquidity stack/pull marker composition (§5 P4b "Stack/pull", D9). Live
 * LIQUIDITY_MARKER events (STACKING → up/bull, PULLING → down/bear — the REAL
 * vocabulary, dynamics.py:255) → the `lqm` slice of `LevelsData`; the engine's
 * (P4a) pre-price pass draws the triangle + signed label AT THE BAR containing
 * the event ts (operator 2026-07-20). ONE mark per tick-rounded price (newest within the lookback wins);
 * ≤ max marks rendered newest-first. (Stack/pull has NO size mode — the gear
 * inventory omits it; magnitude is the label, not the glyph.)
 */

import type { LqmMark } from '../engine/types';
import type { StackPullGear } from '../../../store/overlaySettings';
import type { MarkerLive } from './data';
import { compactSigned, roundToTick } from './format';

export interface StackPullInput {
  markers: readonly MarkerLive[];
  gear: StackPullGear;
  tickSize: number;
  nowSec: number;
}

export function composeStackPull(input: StackPullInput): LqmMark[] {
  const { markers, gear, tickSize, nowSec } = input;
  const cutoff = nowSec - Math.max(0, gear.lookbackMin) * 60;
  const byPrice = new Map<number, MarkerLive>();
  // newest-first so the first mark per rounded price (and the first `maxMarks`) win.
  for (let i = markers.length - 1; i >= 0; i--) {
    const m = markers[i];
    if (m.ts < cutoff) continue;
    if (gear.atKeyLevelOnly && !m.atKeyLevel) continue;
    const key = roundToTick(m.price, tickSize);
    if (byPrice.has(key)) continue;
    byPrice.set(key, m);
    if (byPrice.size >= gear.maxMarks) break;
  }
  return [...byPrice.values()].map((m) => ({
    px: m.price,
    side: m.side,
    lab: compactSigned(m.volumeDelta),
    t: m.ts,
  }));
}
