/**
 * REGIME_TRANSITION fixture coherence (§5W2 P14 review): the real detector derives a PRICE
 * row's `vol_regime` and its `C1_VOL` flag from the SAME `vol_label`
 * (signals/regime_transitions.py `_build_event` event_vol / `_compute_conjunction`
 * `c1 = vol_label ∈ {ELEVATED, EXPANDED}`), so the two can never disagree. The mock must honor
 * that coupling: c1 → vol_regime ∈ {ELEVATED, EXPANDED}; ¬c1 → QUIET; VOL rows → null.
 */

import { describe, expect, it } from 'vitest';
import {
  MONITORED_PRICE_WINDOWS,
  MONITORED_VOL_WINDOWS,
} from '../../../features/flow/regimeTransition';
import { mulberry32 } from '../prng';
import { ANCHOR_LADDER, REGIME_COMBOS, regimeTransitionFields } from './events';

/** The monitored pairs, read from the PRODUCTION constants rather than restated here — so a
 *  change to the detector's monitored set surfaces as a mock failure, not as a blank card. */
const MONITORED: readonly (readonly ['PRICE' | 'VOL', readonly string[]])[] = [
  ['PRICE', MONITORED_PRICE_WINDOWS],
  ['VOL', MONITORED_VOL_WINDOWS],
];

function pinnedLabel(axis: 'PRICE' | 'VOL', window: string): string | undefined {
  return axis === 'PRICE' ? ANCHOR_LADDER[window]?.price : ANCHOR_LADDER[window]?.vol;
}

describe('regimeTransitionFields — C1_VOL ⇔ vol_regime coupling', () => {
  it('c1 true → ELEVATED/EXPANDED; c1 false → QUIET; VOL rows → null (all combos, many seeds)', () => {
    for (const combo of REGIME_COMBOS) {
      for (let seed = 1; seed <= 16; seed++) {
        const fields = regimeTransitionFields(combo, mulberry32(seed));
        if (combo.axis === 'VOL') {
          expect(fields.vol_regime).toBeNull();
        } else if (combo.conj) {
          if (combo.conj.c1) {
            expect(['ELEVATED', 'EXPANDED']).toContain(fields.vol_regime);
          } else {
            expect(fields.vol_regime).toBe('QUIET');
          }
        }
      }
    }
  });

  it('the conjunction_json C1_VOL flag agrees with the row vol_regime for every PRICE conjunction combo', () => {
    for (const combo of REGIME_COMBOS.filter((c) => c.axis === 'PRICE' && c.conj)) {
      const fields = regimeTransitionFields(combo, mulberry32(42));
      const conj = JSON.parse(fields.conjunction_json as string) as { C1_VOL: boolean };
      const volElevated = fields.vol_regime === 'ELEVATED' || fields.vol_regime === 'EXPANDED';
      expect(conj.C1_VOL).toBe(volElevated);
    }
  });
});

/**
 * #110. The signature table defaults to the current label's EXITS, so a mock ladder drawn at
 * random per frame left it empty: the pinned label had to be some combo's `previous_label` on
 * the same pair for any row to exist at all. These pin that coupling from both ends — a combo
 * edit that orphans a rung fails here, rather than silently emptying the card offline.
 */
describe('ANCHOR_LADDER ⇔ REGIME_COMBOS — the pinned ladder has somewhere to go', () => {
  it('pins a label on every monitored rung', () => {
    for (const [axis, windows] of MONITORED) {
      for (const window of windows) {
        expect(pinnedLabel(axis, window), `${axis} ${window} is monitored but unpinned`).toBeTypeOf(
          'string',
        );
      }
    }
  });

  it('every pinned label is exited by at least one combo on the SAME (axis, window)', () => {
    for (const [axis, windows] of MONITORED) {
      for (const window of windows) {
        const pinned = pinnedLabel(axis, window);
        const exits = REGIME_COMBOS.filter(
          (c) => c.axis === axis && c.window === window && c.previous_label === pinned,
        );
        expect(exits.length, `${axis} ${window} pinned ${pinned} — no combo exits it`).toBeGreaterThan(0);
      }
    }
  });

  it('the exits-from-current set OVERFLOWS the 5-row fold, so the expand path is exercised', () => {
    const signatures = new Set(
      REGIME_COMBOS.filter((c) => c.previous_label === pinnedLabel(c.axis, c.window)).map(
        (c) => `${c.axis}|${c.window}|${c.previous_label}→${c.new_label}`,
      ),
    );
    expect(signatures.size).toBeGreaterThan(5);
  });
});
