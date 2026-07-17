/**
 * REGIME_TRANSITION fixture coherence (§5W2 P14 review): the real detector derives a PRICE
 * row's `vol_regime` and its `C1_VOL` flag from the SAME `vol_label`
 * (signals/regime_transitions.py `_build_event` event_vol / `_compute_conjunction`
 * `c1 = vol_label ∈ {ELEVATED, EXPANDED}`), so the two can never disagree. The mock must honor
 * that coupling: c1 → vol_regime ∈ {ELEVATED, EXPANDED}; ¬c1 → QUIET; VOL rows → null.
 */

import { describe, expect, it } from 'vitest';
import { mulberry32 } from '../prng';
import { REGIME_COMBOS, regimeTransitionFields } from './events';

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
