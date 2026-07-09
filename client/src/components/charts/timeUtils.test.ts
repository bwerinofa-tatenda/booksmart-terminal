/**
 * Phase 1 — Unit tests for PriceChart's time helpers.
 *
 * Verifies:
 * - `timeToLocal` preserves sub-second (millisecond) precision through the
 *   Date round-trip. Without this the Phase 1 depth-streamer float timestamps
 *   would silently re-collapse to integer seconds at the chart layer.
 * - `adjustTimeMonotonic` accepts float sub-second inputs, enforces strict
 *   monotonicity, and never coerces to int.
 */

import { describe, it, expect } from 'vitest';
import { timeToLocal, adjustTimeMonotonic } from './timeUtils';

describe('timeToLocal', () => {
  it('accepts integer unix-seconds without regression', () => {
    const raw = 1_744_780_800;
    const local = timeToLocal(raw);
    // Result is shifted by the local timezone offset but must remain numeric
    // and non-zero.
    expect(typeof local).toBe('number');
    expect(Number.isFinite(local)).toBe(true);
  });

  it('preserves sub-second fractional component (ms precision)', () => {
    const raw = 1_744_780_800 + 0.125; // 125 ms into the second
    const local = timeToLocal(raw);
    // The fractional part must survive the Date -> Date.UTC round-trip.
    // Use millisecond tolerance to guard against float drift only.
    const fraction = local - Math.floor(local);
    expect(fraction).toBeGreaterThanOrEqual(0.124);
    expect(fraction).toBeLessThanOrEqual(0.126);
  });

  it('preserves a different sub-second fraction end-to-end', () => {
    const raw = 1_744_780_800 + 0.75; // 750 ms
    const local = timeToLocal(raw);
    const fraction = local - Math.floor(local);
    expect(fraction).toBeGreaterThanOrEqual(0.749);
    expect(fraction).toBeLessThanOrEqual(0.751);
  });

  it('does not silently floor inputs', () => {
    const rawWhole = 1_744_780_800;
    const rawFloat = 1_744_780_800.5;
    const localWhole = timeToLocal(rawWhole);
    const localFloat = timeToLocal(rawFloat);
    expect(localFloat).toBeGreaterThan(localWhole);
    expect(localFloat - localWhole).toBeCloseTo(0.5, 3);
  });
});

describe('adjustTimeMonotonic', () => {
  it('returns the local-shifted time when it exceeds lastLocal', () => {
    const raw = 1_744_780_800 + 0.125;
    const last = 0;
    const out = adjustTimeMonotonic(raw, last);
    expect(out).toBe(timeToLocal(raw));
  });

  it('clamps to lastLocal when the new value would decrease', () => {
    const raw = 1_744_780_800;
    const last = timeToLocal(1_744_780_810); // 10s in the future
    const out = adjustTimeMonotonic(raw, last);
    expect(out).toBe(last);
  });

  it('clamps when new equals lastLocal (strict monotonicity)', () => {
    const raw = 1_744_780_800.25;
    const local = timeToLocal(raw);
    const out = adjustTimeMonotonic(raw, local);
    expect(out).toBe(local);
  });

  it('does not coerce float outputs to int', () => {
    // A sub-second increment must advance the returned value by the same
    // fractional amount — NOT be rounded to the next integer second.
    const baseRaw = 1_744_780_800;
    const base = timeToLocal(baseRaw);
    const next = adjustTimeMonotonic(baseRaw + 0.25, base);
    expect(next).toBeGreaterThan(base);
    expect(next - base).toBeCloseTo(0.25, 3);
    // Must have a non-zero fractional component (would be 0 if coerced to int)
    expect(next - Math.floor(next)).toBeGreaterThan(0);
  });

  it('preserves monotonicity across a sequence of float inputs', () => {
    const start = 1_744_780_800;
    let last = 0;
    const outputs: number[] = [];
    for (let i = 0; i < 8; i++) {
      const raw = start + i * 0.25; // 0ms, 250ms, 500ms, ...
      const out = adjustTimeMonotonic(raw, last);
      outputs.push(out);
      last = out;
    }
    // Strictly increasing
    for (let i = 1; i < outputs.length; i++) {
      expect(outputs[i]).toBeGreaterThan(outputs[i - 1]);
    }
    // Eight samples spanning 1.75 seconds must produce eight distinct columns
    expect(new Set(outputs).size).toBe(outputs.length);
  });

  it('handles backward jumps from lastLocal by returning lastLocal unchanged', () => {
    const raw = 1_744_780_800;
    const last = timeToLocal(1_744_780_900); // 100s in the future
    const out = adjustTimeMonotonic(raw, last);
    // Function returns last VALUE verbatim (not a new copy / transform)
    expect(out).toBe(last);
    expect(Number.isFinite(out)).toBe(true);
  });
});
