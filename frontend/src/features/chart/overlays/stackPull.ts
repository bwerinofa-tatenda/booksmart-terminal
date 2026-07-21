/**
 * Liquidity stack/pull EVENT composition (§5 P4b "Stack/pull", D9). Live
 * LIQUIDITY_MARKER events (STACKING → up/bull, PULLING → down/bear — the REAL
 * vocabulary, dynamics.py:255) → the `lqm` slice of `LevelsData`. Compose only
 * FILTERS (lookback, at-key-level, min-size, newest-`maxMarks` cap) and passes raw signed
 * events; the engine's draw pass clusters nearby events in SCREEN space and
 * renders per-cluster NETS (operator design 2026-07-20) — so no per-price dedup
 * here: dropping repeat events at one price would corrupt the cluster net.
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
  // newest-first so the `maxMarks` cap keeps the most recent events.
  for (let i = markers.length - 1; i >= 0 && out.length < gear.maxMarks; i--) {
    const m = markers[i];
    if (m.ts < cutoff) continue;
    if (gear.atKeyLevelOnly && !m.atKeyLevel) continue;
    // skip before push so sub-threshold events never consume a `maxMarks` cap slot.
    // `?? 0` heals un-migrated persisted gears (same-version rehydrate omits minSize).
    if (Math.abs(m.volumeDelta) < (gear.minSize ?? 0)) continue;
    out.push({ px: m.price, side: m.side, dv: m.volumeDelta, t: m.ts });
  }
  return out;
}
