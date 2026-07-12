import { describe, expect, it } from 'vitest';
import {
  BACKOFF_BASE_MS,
  BACKOFF_JITTER_MS,
  BACKOFF_MAX_MS,
  computeBackoffMs,
} from './backoff';

describe('computeBackoffMs', () => {
  const noJitter = () => 0;

  it('is exponential from the base with no jitter', () => {
    expect(computeBackoffMs(0, noJitter)).toBe(BACKOFF_BASE_MS);
    expect(computeBackoffMs(1, noJitter)).toBe(BACKOFF_BASE_MS * 2);
    expect(computeBackoffMs(2, noJitter)).toBe(BACKOFF_BASE_MS * 4);
    expect(computeBackoffMs(3, noJitter)).toBe(BACKOFF_BASE_MS * 8);
  });

  it('clamps at the 30s max', () => {
    expect(computeBackoffMs(10, noJitter)).toBe(BACKOFF_MAX_MS);
    expect(computeBackoffMs(100, noJitter)).toBe(BACKOFF_MAX_MS);
  });

  it('adds jitter in [0, 1000)', () => {
    expect(computeBackoffMs(0, () => 0.999)).toBeCloseTo(BACKOFF_BASE_MS + 0.999 * BACKOFF_JITTER_MS, 5);
    expect(computeBackoffMs(0, () => 0)).toBe(BACKOFF_BASE_MS);
  });

  it('is monotonic non-decreasing across attempts (fixed jitter)', () => {
    let prev = -1;
    for (let a = 0; a < 12; a++) {
      const v = computeBackoffMs(a, noJitter);
      expect(v).toBeGreaterThanOrEqual(prev);
      prev = v;
    }
  });
});
