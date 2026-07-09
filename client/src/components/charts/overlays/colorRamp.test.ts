/**
 * Phase 2 — unit tests for the heatmap color ramp.
 *
 * Guards against gradient regressions during the compositing migration:
 * - Each stop table preserves its boundary colors exactly at t=0 and t=1.
 * - Interpolation is linear and monotonic inside every segment.
 * - resolveColorStops routes (colorMap, theme) to the correct table.
 * - RGB channels are clamped to integer values; alpha remains a float so
 *   the caller can multiply by an opacity modifier without double-rounding.
 */

import { describe, it, expect } from 'vitest';
import {
  lerpColor,
  resolveColorStops,
  DARK_COLOR_STOPS,
  LIGHT_COLOR_STOPS,
  GRAYSCALE_COLOR_STOPS,
  THERMAL_COLOR_STOPS,
  type ColorStop,
} from './colorRamp';

describe('lerpColor', () => {
  it('returns the first stop exactly at t=0', () => {
    const [r, g, b, a] = lerpColor(DARK_COLOR_STOPS, 0);
    expect(r).toBe(0);
    expect(g).toBe(0);
    expect(b).toBe(0);
    expect(a).toBe(0);
  });

  it('returns the last stop exactly at t=1', () => {
    const [r, g, b, a] = lerpColor(DARK_COLOR_STOPS, 1);
    const last = DARK_COLOR_STOPS[DARK_COLOR_STOPS.length - 1];
    expect(r).toBe(last.r);
    expect(g).toBe(last.g);
    expect(b).toBe(last.b);
    expect(a).toBeCloseTo(last.a, 5);
  });

  it('clamps negative t to the first stop', () => {
    const [r, g, b, a] = lerpColor(DARK_COLOR_STOPS, -5);
    expect(r).toBe(0);
    expect(g).toBe(0);
    expect(b).toBe(0);
    expect(a).toBe(0);
  });

  it('clamps t > 1 to the last stop', () => {
    const [r, g, b, a] = lerpColor(DARK_COLOR_STOPS, 99);
    const last = DARK_COLOR_STOPS[DARK_COLOR_STOPS.length - 1];
    expect(r).toBe(last.r);
    expect(g).toBe(last.g);
    expect(b).toBe(last.b);
    expect(a).toBeCloseTo(last.a, 5);
  });

  it('returns exact stop colors at each keyframe', () => {
    for (const stop of DARK_COLOR_STOPS) {
      const [r, g, b, a] = lerpColor(DARK_COLOR_STOPS, stop.t);
      expect(r).toBe(stop.r);
      expect(g).toBe(stop.g);
      expect(b).toBe(stop.b);
      expect(a).toBeCloseTo(stop.a, 5);
    }
  });

  it('interpolates linearly at the midpoint between two stops', () => {
    // Craft a tiny stop table so the expected result is trivially predictable.
    const stops: ColorStop[] = [
      { t: 0.0, r: 0, g: 0, b: 0, a: 0.0 },
      { t: 1.0, r: 200, g: 100, b: 50, a: 1.0 },
    ];
    const [r, g, b, a] = lerpColor(stops, 0.5);
    expect(r).toBe(100);
    expect(g).toBe(50);
    expect(b).toBe(25);
    expect(a).toBeCloseTo(0.5, 5);
  });

  it('produces monotonically increasing alpha along DARK stops (empty → bright)', () => {
    const alphas: number[] = [];
    for (let i = 0; i <= 10; i++) {
      const [, , , a] = lerpColor(DARK_COLOR_STOPS, i / 10);
      alphas.push(a);
    }
    for (let i = 1; i < alphas.length; i++) {
      expect(alphas[i]).toBeGreaterThanOrEqual(alphas[i - 1]);
    }
  });

  it('RGB components are always integers', () => {
    for (let i = 0; i <= 100; i++) {
      const [r, g, b] = lerpColor(DARK_COLOR_STOPS, i / 100);
      expect(Number.isInteger(r)).toBe(true);
      expect(Number.isInteger(g)).toBe(true);
      expect(Number.isInteger(b)).toBe(true);
    }
  });

  it('alpha stays a float in [0,1] (not rounded)', () => {
    // A non-keyframe t must produce a fractional alpha.
    const [, , , a] = lerpColor(DARK_COLOR_STOPS, 0.33);
    expect(a).toBeGreaterThan(0);
    expect(a).toBeLessThan(1);
    expect(a).not.toBe(Math.round(a));
  });

  it('handles degenerate stop tables with zero-width segments', () => {
    const stops: ColorStop[] = [
      { t: 0.0, r: 10, g: 20, b: 30, a: 0.1 },
      { t: 0.5, r: 10, g: 20, b: 30, a: 0.1 },
      { t: 0.5, r: 200, g: 210, b: 220, a: 0.9 },
      { t: 1.0, r: 200, g: 210, b: 220, a: 0.9 },
    ];
    // At t=0.5 the function must not divide by zero.
    const [, , , a] = lerpColor(stops, 0.5);
    expect(Number.isFinite(a)).toBe(true);
  });
});

describe('resolveColorStops', () => {
  it('picks DARK stops for bookmap + dark theme', () => {
    expect(resolveColorStops('bookmap', 'dark')).toBe(DARK_COLOR_STOPS);
  });

  it('picks LIGHT stops for bookmap + light theme', () => {
    expect(resolveColorStops('bookmap', 'light')).toBe(LIGHT_COLOR_STOPS);
  });

  it('grayscale is theme-invariant', () => {
    expect(resolveColorStops('grayscale', 'dark')).toBe(GRAYSCALE_COLOR_STOPS);
    expect(resolveColorStops('grayscale', 'light')).toBe(GRAYSCALE_COLOR_STOPS);
  });

  it('thermal is theme-invariant', () => {
    expect(resolveColorStops('thermal', 'dark')).toBe(THERMAL_COLOR_STOPS);
    expect(resolveColorStops('thermal', 'light')).toBe(THERMAL_COLOR_STOPS);
  });

  it('all four tables start at t=0 and end at t=1', () => {
    const tables = [
      DARK_COLOR_STOPS,
      LIGHT_COLOR_STOPS,
      GRAYSCALE_COLOR_STOPS,
      THERMAL_COLOR_STOPS,
    ];
    for (const table of tables) {
      expect(table[0].t).toBe(0);
      expect(table[table.length - 1].t).toBe(1);
    }
  });

  it('all tables have monotonically non-decreasing stop positions', () => {
    const tables = [
      DARK_COLOR_STOPS,
      LIGHT_COLOR_STOPS,
      GRAYSCALE_COLOR_STOPS,
      THERMAL_COLOR_STOPS,
    ];
    for (const table of tables) {
      for (let i = 1; i < table.length; i++) {
        expect(table[i].t).toBeGreaterThanOrEqual(table[i - 1].t);
      }
    }
  });
});
