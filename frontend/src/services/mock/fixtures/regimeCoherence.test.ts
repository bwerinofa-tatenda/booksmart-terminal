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
import { mulberry32, seededStream } from '../prng';
import { ANCHOR_LADDER, REGIME_COMBOS, buildEvent, regimeTransitionFields } from './events';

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

/**
 * D490 F2. The COB regime's sign is not free: `dynamics.py:677-704` reaches UPTREND only
 * when BOTH shifts exceed +trend_shift, so its `avg` is strictly positive, and DOWNTREND
 * only when both fall below -trend_shift, so its `avg` is strictly negative. A `max` basis
 * is `max(abs, abs)` and can never be negative at all. The mock drew its sign from the RNG
 * independently of the label and could therefore render `UPTREND -4.2t`, a frame the live
 * detector cannot produce, which is worse than a wrong number: it teaches the offline reader
 * that the sign carries no meaning, when the sign IS the direction.
 *
 * Seeds are swept rather than pinned because the label is itself drawn, and the coverage
 * assertion is load-bearing: without it a sweep that happened to produce no UPTREND would
 * pass having asserted nothing.
 */
describe('buildCobSnapshot — the shift sign follows the label (D490 F2)', () => {
  type Regime = {
    state: string;
    shift_ticks: number | null;
    shift_basis: string | null;
    dwell_s: number | null;
  };

  const SIGNED = new Set(['UPTREND', 'DOWNTREND', 'TRANSITIONAL']);

  function regimes(): Regime[] {
    const out: Regime[] = [];
    for (let seed = 1; seed <= 200; seed++) {
      const ev = buildEvent('COB_SNAPSHOT', 'gc', seededStream('gc', 'f2', seed));
      out.push(ev.regime as Regime);
    }
    return out;
  }

  it('every label on the axis is drawn, so no arm below passes vacuously', () => {
    const seen = new Set(regimes().map((r) => r.state));
    for (const label of [
      'UNKNOWN',
      'RANGE',
      'UPTREND',
      'DOWNTREND',
      'BREAKOUT_IMMINENT',
      'TRANSITIONAL',
    ]) {
      expect(seen, `${label} never drawn in 200 seeds`).toContain(label);
    }
  });

  it('UPTREND is positive and DOWNTREND is negative, because the sign is the direction', () => {
    for (const r of regimes()) {
      if (r.state === 'UPTREND') {
        expect(r.shift_ticks, 'UPTREND with a non-positive shift is unreachable live').toBeGreaterThan(0);
      }
      if (r.state === 'DOWNTREND') {
        expect(r.shift_ticks, 'DOWNTREND with a non-negative shift is unreachable live').toBeLessThan(0);
      }
    }
  });

  it('a max basis is never negative, because it is max(abs, abs)', () => {
    for (const r of regimes()) {
      if (r.shift_basis === 'max') {
        expect(r.shift_ticks).toBeGreaterThanOrEqual(0);
      }
    }
  });

  // Leg 2 V6. The `Regime` type above declares dwell_s and nothing asserted on
  // it, so the mock was a third way to reach the value the serializer and the
  // guard each bought an arm against: an epoch read as a duration is silent.
  it('dwell_s is a duration and not an epoch, which is what makes it silent', () => {
    for (const r of regimes()) {
      if (r.state === 'UNKNOWN') {
        expect(r.dwell_s, 'no label means no dwell to hold').toBeNull();
        continue;
      }
      expect(typeof r.dwell_s, `${r.state} drew a non-numeric dwell`).toBe('number');
      expect(r.dwell_s as number).toBeGreaterThanOrEqual(0);
      // A day is generous for a regime and five orders short of an epoch, so
      // this separates the two without pinning the fixture's own range.
      expect(r.dwell_s as number, 'an epoch under a duration key renders as 20324d').toBeLessThan(
        86400,
      );
    }
  });

  it('the basis follows the label the same way the detector picks its statistic', () => {
    for (const r of regimes()) {
      if (r.state === 'UNKNOWN') {
        expect(r.shift_basis).toBeNull();
      } else if (SIGNED.has(r.state)) {
        expect(r.shift_basis, `${r.state} consumes the average`).toBe('avg');
      } else {
        expect(r.shift_basis, `${r.state} consumes the max`).toBe('max');
      }
    }
  });

  it('UNKNOWN precedes any evaluation, so all three fields are absent together', () => {
    for (const r of regimes()) {
      if (r.state !== 'UNKNOWN') continue;
      expect(r.shift_ticks).toBeNull();
      expect(r.shift_basis).toBeNull();
      expect(r.dwell_s).toBeNull();
    }
  });
});
