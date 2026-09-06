import { describe, expect, it } from 'vitest';
import {
  DEFAULT_STYLE,
  GROUND_SETS,
  HEAT_RAMPS,
  heatT,
  styleOf,
  styleUniforms,
  type Rgb,
} from './palettes';
import {
  HEAT_PALETTES,
  HEATMAP_DEFAULTS,
  type HeatPalette,
  type ProductHeatmapSettings,
} from '../../../store/heatmapSettings';

const settings = (over: Partial<ProductHeatmapSettings> = {}): ProductHeatmapSettings => ({
  ...HEATMAP_DEFAULTS,
  ...over,
});

/** Rec. 709 luma. Only used to say "this stop is brighter than the last one". */
function luma([r, g, b]: Rgb): number {
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

/** sRGB stop to CIELAB, so adjacent stops can be told apart as colours. */
function lab([r, g, b]: Rgb): [number, number, number] {
  const lin = (c: number): number =>
    c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
  const R = lin(r);
  const G = lin(g);
  const B = lin(b);
  const f = (t: number): number => (t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116);
  const fx = f((R * 0.4124564 + G * 0.3575761 + B * 0.1804375) / 0.95047);
  const fy = f(R * 0.2126729 + G * 0.7151522 + B * 0.072175);
  const fz = f((R * 0.0193339 + G * 0.119192 + B * 0.9503041) / 1.08883);
  return [116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)];
}

/** CIE76 colour distance between two stops. */
function deltaE76(a: Rgb, b: Rgb): number {
  const [l1, a1, b1] = lab(a);
  const [l2, a2, b2] = lab(b);
  return Math.hypot(l1 - l2, a1 - a2, b1 - b2);
}

describe('HEAT_RAMPS', () => {
  it('carries a ramp for every palette the store will accept', () => {
    expect(Object.keys(HEAT_RAMPS).sort()).toEqual([...HEAT_PALETTES].sort());
  });

  it('gives each ramp seven stops of three channels inside 0..1', () => {
    for (const key of HEAT_PALETTES) {
      const stops = HEAT_RAMPS[key];
      expect(stops).toHaveLength(7);
      for (const stop of stops) {
        expect(stop).toHaveLength(3);
        for (const channel of stop) {
          expect(channel).toBeGreaterThanOrEqual(0);
          expect(channel).toBeLessThanOrEqual(1);
        }
      }
    }
  });

  it('keeps every adjacent pair visually distinct', () => {
    for (const [name, stops] of Object.entries(HEAT_RAMPS)) {
      for (let i = 1; i < stops.length; i += 1) {
        const d = deltaE76(stops[i - 1], stops[i]);
        expect(d, `${name} stops ${i - 1}->${i}`).toBeGreaterThanOrEqual(10);
      }
    }
  });

  it('climbs in luma up to its brightest stop', () => {
    // A warm top ends in red, which luma reads as dark, so the old
    // whole-ramp climb cannot hold. What must hold is the climb up to the
    // brightest stop: below it a hotter level still reads as brighter.
    for (const [name, stops] of Object.entries(HEAT_RAMPS)) {
      let peak = 0;
      for (let i = 1; i < stops.length; i += 1) {
        if (luma(stops[i]) > luma(stops[peak])) peak = i;
      }
      for (let i = 1; i <= peak; i += 1) {
        expect(luma(stops[i]), `${name} stops ${i - 1}->${i}`).toBeGreaterThan(luma(stops[i - 1]));
      }
    }
  });

  it('reddens after its brightest stop', () => {
    // Past the peak the tail gets redder as it darkens, so the top still
    // reads as hotter. Vacuous where the brightest stop is the last one.
    for (const [name, stops] of Object.entries(HEAT_RAMPS)) {
      let peak = 0;
      for (let i = 1; i < stops.length; i += 1) {
        if (luma(stops[i]) > luma(stops[peak])) peak = i;
      }
      for (let i = peak + 1; i < stops.length; i += 1) {
        expect(lab(stops[i])[1], `${name} stops ${i - 1}->${i}`).toBeGreaterThan(lab(stops[i - 1])[1]);
      }
    }
  });
});

describe('heatT', () => {
  // The only definition of the size-to-ramp transfer. FRAGMENT_SRC mirrors
  // it line for line; the headless gate pins the two together.
  const rows: Array<[number, number, number, number, number]> = [
    // size, ref, exposure, gamma, want
    [250, 1000, 1, 1, 0.25],
    [250, 1000, 1, 0.5, 0.5],
    [250, 1000, 2, 1, 0.5],
    [1000, 1000, 1, 1, 1],
    [2000, 1000, 1, 1, 1],
    // Above the reference and turned down. The clamp lands AFTER the gain, so
    // the head room over 1.0 is what exposure spends. Clamping first answers
    // 0.5 for the first row and 0.5 for the second, and the shader did.
    [2000, 1000, 0.5, 1, 1],
    [1500, 1000, 0.5, 1, 0.75],
    [250, 1000, 8, 1, 1],
    [100, 0, 1, 1, 1],
    // An empty row over a zero reference is ground, not a NaN. The row above
    // cannot say so: 100 saturates whether the clamp is there or not, so it
    // is 0 over 0 that separates max(ref, 1) from a bare divide.
    [0, 0, 1, 1, 0],
    [0, 1000, 1, 0.5, 0],
  ];
  it.each(rows)('maps size %s over ref %s at exposure %s gamma %s to t %s', (
    size,
    ref,
    exposure,
    gamma,
    want,
  ) => {
    expect(heatT(size, ref, exposure, gamma)).toBeCloseTo(want, 10);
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

describe('styleUniforms', () => {
  it('draws the shipped map for a style nobody has set', () => {
    // The default has to be the shipped look: thermal on the dark grounds with
    // no filter, so an engine the toolbar never reaches renders as it does now.
    expect(DEFAULT_STYLE).toEqual({
      palette: 'thermal',
      lightMode: false,
      filter: null,
      exposure: 1,
      gamma: 1,
    });

    const u = styleUniforms(DEFAULT_STYLE);
    expect(u.ramp).toEqual(HEAT_RAMPS.thermal.flat());
    expect(u.ground).toEqual(GROUND_SETS.dark.ground);
    expect(u.filterUnit).toBe(0);
  });

  it('flattens the chosen ramp in stop order, since the shader indexes it', () => {
    for (const palette of HEAT_PALETTES) {
      const u = styleUniforms({ palette, lightMode: false, filter: null, exposure: 1, gamma: 1 });
      expect(u.ramp).toHaveLength(21);
      expect(u.ramp).toEqual(HEAT_RAMPS[palette].flat());
    }
  });

  it('swaps all three grounds together in light mode', () => {
    const u = styleUniforms({ palette: 'thermal', lightMode: true, filter: null, exposure: 1, gamma: 1 });

    expect(u.ground).toEqual(GROUND_SETS.light.ground);
    expect(u.unseeded).toEqual(GROUND_SETS.light.unseeded);
    expect(u.scar).toEqual(GROUND_SETS.light.scar);
  });

  it('codes the filter unit, because the shader compares against a different value', () => {
    // Percent is compared against `t * 100`, contracts against the raw size, so
    // the unit is not a label: the wrong code reads a level in the wrong scale.
    const off = styleUniforms({ palette: 'thermal', lightMode: false, filter: null, exposure: 1, gamma: 1 });
    const percent = styleUniforms({
      palette: 'thermal', lightMode: false, filter: { unit: 'percent', level: 20 }, exposure: 1, gamma: 1,
    });
    const contracts = styleUniforms({
      palette: 'thermal', lightMode: false, filter: { unit: 'contracts', level: 50 }, exposure: 1, gamma: 1,
    });

    expect([off.filterUnit, off.filterLevel]).toEqual([0, 0]);
    expect([percent.filterUnit, percent.filterLevel]).toEqual([1, 20]);
    expect([contracts.filterUnit, contracts.filterLevel]).toEqual([2, 50]);
  });

  it('carries both curve controls into the uniforms', () => {
    // The second half of council A3. Every other arm here arranges 1 and 1, so
    // a hardcode or a swap on this hop was invisible too. Different values in
    // each field, for the same reason as the styleOf arm.
    const u = styleUniforms({
      palette: 'thermal',
      lightMode: false,
      filter: null,
      exposure: 2.5,
      gamma: 0.4,
    });

    expect(u.exposure).toBeCloseTo(2.5);
    expect(u.gamma).toBeCloseTo(0.4);
  });

  it('falls back to thermal for a palette this build has never heard of', () => {
    // The rollback vector: a build adds a fifth palette without bumping the
    // store version, the user picks it, deploy.ps1 swaps dist.rollback back in,
    // and the stored name has no ramp here. This runs inside the rAF loop's
    // try/finally, so an unguarded lookup throws once a frame and never draws.
    const u = styleUniforms({
      palette: 'plasma' as HeatPalette,
      lightMode: false,
      filter: null,
      exposure: 1,
      gamma: 1,
    });

    expect(u.ramp).toEqual(HEAT_RAMPS.thermal.flat());
  });
});

describe('styleOf', () => {
  it('drops the filter at a threshold of zero, which the shader cannot express', () => {
    // Council A6, both legs. `smoothstep(edge0, edge1, x)` is UNDEFINED when
    // edge0 >= edge1, and level 0 gives a band of 0, so both edges are 0.0. The
    // slider's min is 0 and the store keeps it, so this is reachable from the
    // panel rather than only from a hand-written style.
    const off = styleOf(settings({ volumeFilter: true, filterUnit: 'percent', filterPercent: 0 }));
    expect(off.filter).toBeNull();

    const contracts = styleOf(
      settings({ volumeFilter: true, filterUnit: 'contracts', filterContracts: 0 }),
    );
    expect(contracts.filter).toBeNull();
  });

  it('carries both curve controls through to the style', () => {
    // Council A3, and it is the W2 failure the plan itself ranked highest: this
    // is the ONLY hop between the stored slice and the uniforms, and nothing
    // held it. Hardcoding gamma to 1, or swapping the two fields, survived tsc,
    // the whole suite and the pixel gate, leaving both sliders inert. The
    // values are deliberately non-identity and different from each other, since
    // 1 and 1 cannot tell a swap from a pass-through.
    const style = styleOf(settings({ exposure: 2.5, gamma: 0.4 }));

    expect(style.exposure).toBeCloseTo(2.5);
    expect(style.gamma).toBeCloseTo(0.4);
  });

  it('reads the threshold belonging to the unit in force', () => {
    // Both persist so switching units keeps the other one, which means picking
    // the wrong field reads a percent as a contract count or the reverse.
    const pct = styleOf(
      settings({ volumeFilter: true, filterUnit: 'percent', filterPercent: 30, filterContracts: 70 }),
    );
    const ctr = styleOf(
      settings({ volumeFilter: true, filterUnit: 'contracts', filterPercent: 30, filterContracts: 70 }),
    );

    expect(pct.filter).toEqual({ unit: 'percent', level: 30 });
    expect(ctr.filter).toEqual({ unit: 'contracts', level: 70 });
  });
});
