/**
 * buildMockPlacement TERMINAL coherence (§5W2 P15 review): every emitted TERMINAL fixture must be
 * a mutually-possible snapshot of the REAL sampler (signals/path_metrics.py), across many seeds:
 *  - TARGET_LADDER_COMPLETE terminates on the current sample, which the sampler folds into the
 *    extrema in the SAME observe ⇒ the favorable terminal extremum EQUALS terminal_price (max_price
 *    for LONG / min_price for SHORT); a value beyond the extremum is unreachable, and every target
 *    is crossed.
 *  - ENTRY_NOT_TOUCHED never activated ⇒ last_sample_price / terminal_price stay STRICTLY OUTSIDE
 *    the inclusive entry zone [entry_zone_low, entry_zone_high] (an in-zone print activates), and
 *    the two are the SAME sampled price (activation_price stays null).
 */

import { describe, expect, it } from 'vitest';
import { mulberry32 } from './prng';
import { buildMockPlacement, type MockPlacementOpts } from './placement';

const LONG: MockPlacementOpts = {
  side: 'LONG',
  entry: 2650,
  stop: 2640,
  targets: [2660, 2670, 2680],
  tick: 0.1,
  emittedAtEpochS: 1_780_000_000,
  state: 'TERMINAL',
};
const SHORT: MockPlacementOpts = {
  side: 'SHORT',
  entry: 2650,
  stop: 2660,
  targets: [2640, 2630, 2620],
  tick: 0.1,
  emittedAtEpochS: 1_780_000_000,
  state: 'TERMINAL',
};

const num = (v: unknown): number => {
  expect(typeof v).toBe('number');
  return v as number;
};

describe('buildMockPlacement — TERMINAL coherence (many seeds, both sides)', () => {
  for (const opts of [LONG, SHORT]) {
    const isLong = opts.side === 'LONG';

    it(`${opts.side}: TARGET_LADDER_COMPLETE ⇒ favorable extremum === terminal_price, all targets crossed`, () => {
      let seen = 0;
      for (let seed = 1; seed <= 200; seed++) {
        const p = buildMockPlacement(mulberry32(seed), opts);
        if (p.terminal_reason !== 'TARGET_LADDER_COMPLETE') continue;
        seen++;
        const extremum = num(isLong ? p.max_price : p.min_price);
        expect(extremum).toBe(num(p.terminal_price)); // never beyond the extremum
        for (const c of p.target_crosses as { first_cross_at: string | null }[]) {
          expect(c.first_cross_at).not.toBeNull(); // ladder complete ⇒ every target crossed
        }
      }
      expect(seen).toBeGreaterThan(0); // coverage: the state is actually exercised
    });

    it(`${opts.side}: ENTRY_NOT_TOUCHED ⇒ last/terminal price strictly OUTSIDE the entry zone and equal`, () => {
      let seen = 0;
      for (let seed = 1; seed <= 200; seed++) {
        const p = buildMockPlacement(mulberry32(seed), opts);
        if (p.terminal_reason !== 'ENTRY_NOT_TOUCHED') continue;
        seen++;
        const low = num(p.entry_zone_low);
        const high = num(p.entry_zone_high);
        const last = num(p.last_sample_price);
        const term = num(p.terminal_price);
        expect(last).toBe(term); // one sampled price at the timeout observe
        expect(last < low || last > high).toBe(true); // an in-zone print would have activated
        expect(p.activation_price).toBeNull();
      }
      expect(seen).toBeGreaterThan(0);
    });
  }
});
