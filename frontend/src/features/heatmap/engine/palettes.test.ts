import { describe, expect, it } from 'vitest';
import { GROUND_SETS, HEAT_RAMPS, type Rgb } from './palettes';
import { HEAT_PALETTES } from '../../../store/heatmapSettings';

/** Rec. 709 luma. Only used to say "this stop is brighter than the last one". */
function luma([r, g, b]: Rgb): number {
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

describe('HEAT_RAMPS', () => {
  it('carries a ramp for every palette the store will accept', () => {
    expect(Object.keys(HEAT_RAMPS).sort()).toEqual([...HEAT_PALETTES].sort());
  });

  it('gives each ramp five stops of three channels inside 0..1', () => {
    for (const key of HEAT_PALETTES) {
      const stops = HEAT_RAMPS[key];
      expect(stops).toHaveLength(5);
      for (const stop of stops) {
        expect(stop).toHaveLength(3);
        for (const channel of stop) {
          expect(channel).toBeGreaterThanOrEqual(0);
          expect(channel).toBeLessThanOrEqual(1);
        }
      }
    }
  });

  it('climbs in brightness, so a hotter level is never painted darker', () => {
    for (const key of HEAT_PALETTES) {
      const stops = HEAT_RAMPS[key];
      for (let i = 1; i < stops.length; i++) {
        expect(luma(stops[i])).toBeGreaterThan(luma(stops[i - 1]));
      }
    }
  });

  it('reproduces the shipped three-stop thermal ramp exactly', () => {
    // The five-stop form is the same piecewise-linear function only if the two
    // new stops are the midpoints of the old segments. Both halves stay linear,
    // so equality at these five points is equality everywhere.
    const low: Rgb = [0.05, 0.11, 0.36];
    const mid: Rgb = [0.1, 0.72, 0.78];
    const high: Rgb = [1.0, 0.94, 0.55];
    const half = (a: Rgb, b: Rgb): Rgb => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2];
    const t = HEAT_RAMPS.thermal;
    expect(t[0]).toEqual(low);
    expect(t[2]).toEqual(mid);
    expect(t[4]).toEqual(high);
    for (let c = 0; c < 3; c++) {
      expect(t[1][c]).toBeCloseTo(half(low, mid)[c], 9);
      expect(t[3][c]).toBeCloseTo(half(mid, high)[c], 9);
    }
  });
});

describe('GROUND_SETS', () => {
  it('keeps the shipped shader constants as the dark set', () => {
    expect(GROUND_SETS.dark).toEqual({
      ground: [0.02, 0.02, 0.03],
      unseeded: [0.13, 0.13, 0.16],
      scar: [0.34, 0.06, 0.12],
    });
  });

  it('inverts the light set, so every ground is brighter than its dark twin', () => {
    for (const key of ['ground', 'unseeded', 'scar'] as const) {
      expect(luma(GROUND_SETS.light[key])).toBeGreaterThan(luma(GROUND_SETS.dark[key]));
    }
  });

  it('keeps the scar apart from the ground in both modes, since it means a hole', () => {
    for (const mode of ['dark', 'light'] as const) {
      expect(GROUND_SETS[mode].scar).not.toEqual(GROUND_SETS[mode].ground);
      expect(GROUND_SETS[mode].scar).not.toEqual(GROUND_SETS[mode].unseeded);
      expect(GROUND_SETS[mode].unseeded).not.toEqual(GROUND_SETS[mode].ground);
    }
  });
});
