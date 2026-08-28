/**
 * GEX walls + zero-γ composition (§5 P4b "GEX walls + zero-γ"). A selected
 * OPTIONS_LADDER DTE bucket → the `gex`/`zg` slices of `LevelsData`; the engine's
 * (P4a) pre-price pass draws walls = 1px dashed [6,4] accent @0.8α and zero-γ =
 * 1px dashed [2,3] ink-mid @0.8α VERBATIM. Walls no longer touch the y-range (it
 * is candles-fit per operator order 2026-07-18); an off-range wall is simply
 * culled by the draw.
 *
 * Inverted-wall GUARD (P4a-review carry-in): a live bucket can emit an inverted
 * `put_wall.strike ≥ call_wall.strike` — a malformed bucket that would draw a
 * nonsensical wall pair. We exclude BOTH walls from the drawn set and log the
 * condition once for arbitration. The normal case (call > put) is unaffected.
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

export function composeGex(
  bucket: LadderBucket | null,
  gear: GexGear,
  /** the current 18:00 ET session open (epoch s) — walls/zero-γ line anchor
   *  (operator 2026-07-19: options-field lines extend from session start). */
  sessionOpenEpoch?: number | null,
): GexResult {
  if (!bucket) return { gex: [], zg: null };
  const call = bucket.call_wall;
  const put = bucket.put_wall;
  const from = sessionOpenEpoch ?? undefined;

  // DE-42: `chip: false` suppresses the gutter item only; the line still draws. Absent
  // means push, so an unsuppressed level is byte-identical to the pre-toggle output.
  const chip = gear.labelWalls ? {} : { chip: false as const };

  const gex: LevelLine[] = [];
  if (call && put && put.strike >= call.strike) {
    // inverted walls — malformed bucket; exclude from the draw, log for arbitration.
    if (!warnedInverted) {
      warnedInverted = true;
      console.warn(
        `[gex overlay] inverted walls (put_wall ${put.strike} ≥ call_wall ${call.strike}); ` +
          'excluded from the draw (malformed bucket) (P4a-review guard).',
      );
    }
  } else {
    if (call)
      gex.push({
        px: call.strike,
        cls: 'gex',
        gex: 'call',
        d: `CALL WALL · ${compactSigned(call.gex)}`,
        ...(from !== undefined ? { fromTime: from } : {}),
        ...chip,
      });
    if (put)
      gex.push({
        px: put.strike,
        cls: 'gex',
        gex: 'put',
        d: `PUT WALL · ${compactSigned(put.gex)}`,
        ...(from !== undefined ? { fromTime: from } : {}),
        ...chip,
      });
  }

  // Top-5 |GEX| strikes AFTER the walls (operator 2026-07-19): the ladder's
  // largest-magnitude strikes excluding the wall strikes themselves, dimmer than
  // the walls (0.5 vs 0.8) so the hierarchy reads walls > field. Renders even when
  // the inverted-wall guard excluded the walls (the ladder itself is independent).
  const wallStrikes = new Set<number>();
  if (call) wallStrikes.add(call.strike);
  if (put) wallStrikes.add(put.strike);
  const top = [...bucket.ladder]
    .filter((r) => Number.isFinite(r.strike) && Number.isFinite(r.gex) && r.gex !== 0 && !wallStrikes.has(r.strike))
    .sort((a, b) => Math.abs(b.gex) - Math.abs(a.gex))
    .slice(0, 5);
  for (const r of top) {
    gex.push({
      px: r.strike,
      cls: 'gex',
      gex: 'ladder',
      d: `GEX · ${compactSigned(r.gex)}`,
      alpha: 0.5,
      ...(from !== undefined ? { fromTime: from } : {}),
      // rides with the walls: one gutter family, and the operator settled on six toggles.
      ...chip,
    });
  }

  const zg =
    gear.showZeroGamma && bucket.zero_gamma !== null
      ? {
          px: bucket.zero_gamma,
          cls: 'zg' as const,
          d: 'ZERO-Γ',
          ...(from !== undefined ? { fromTime: from } : {}),
          ...(gear.labelZeroGamma ? {} : { chip: false as const }),
        }
      : null;

  return { gex, zg };
}

/** Test-only reset of the one-shot inverted-wall warn latch. */
export function __resetGexWarn(): void {
  warnedInverted = false;
}
