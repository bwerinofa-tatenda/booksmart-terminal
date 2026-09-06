/**
 * Colour data for the heatmap shader, as uniforms rather than GLSL constants.
 *
 * Seven stops so thermal can carry a warm top without losing its cool half;
 * every palette shares one ramp function (D500).
 */

import type {
  FilterUnit,
  HeatPalette,
  ProductHeatmapSettings,
} from '../../../store/heatmapSettings';

export type Rgb = readonly [number, number, number];
export type HeatRamp = readonly [Rgb, Rgb, Rgb, Rgb, Rgb, Rgb, Rgb];

export interface GroundSet {
  /** A price with no resting size. */
  ground: Rgb;
  /** Outside the ring, or a column with no band to draw. */
  unseeded: Rgb;
  /** A column that never arrived. */
  scar: Rgb;
}

export const HEAT_RAMPS: Record<HeatPalette, HeatRamp> = {
  thermal: [
    [0.04, 0.09, 0.30],
    [0.06, 0.30, 0.55],
    [0.08, 0.55, 0.72],
    [0.20, 0.75, 0.62],
    [0.85, 0.88, 0.35],
    [0.98, 0.58, 0.10],
    [0.92, 0.16, 0.10],
  ],
  inferno: [
    [0.001, 0.0, 0.014],
    [0.129, 0.047, 0.291],
    [0.341, 0.063, 0.430],
    [0.553, 0.148, 0.372],
    [0.759, 0.255, 0.246],
    [0.930, 0.472, 0.098],
    [0.988, 0.998, 0.645],
  ],
  viridis: [
    [0.267, 0.005, 0.329],
    [0.269, 0.219, 0.500],
    [0.190, 0.407, 0.556],
    [0.128, 0.567, 0.551],
    [0.209, 0.718, 0.472],
    [0.565, 0.842, 0.263],
    [0.993, 0.906, 0.144],
  ],
  grey: [
    [0.10, 0.10, 0.12],
    [0.22, 0.22, 0.24],
    [0.35, 0.35, 0.37],
    [0.48, 0.48, 0.50],
    [0.63, 0.63, 0.65],
    [0.79, 0.79, 0.81],
    [0.96, 0.96, 0.97],
  ],
};

export const GROUND_SETS: Record<'dark' | 'light', GroundSet> = {
  dark: {
    ground: [0.02, 0.02, 0.03],
    unseeded: [0.13, 0.13, 0.16],
    scar: [0.34, 0.06, 0.12],
  },
  light: {
    ground: [0.97, 0.97, 0.98],
    unseeded: [0.9, 0.9, 0.92],
    scar: [0.95, 0.8, 0.84],
  },
};

/** How the map is painted. A null filter draws every level. */
export interface HeatmapStyle {
  palette: HeatPalette;
  lightMode: boolean;
  filter: { unit: FilterUnit; level: number } | null;
  exposure: number;
  gamma: number;
}

/** The shipped look, so an engine the toolbar never reaches draws as before. */
export const DEFAULT_STYLE: HeatmapStyle = {
  palette: 'thermal',
  lightMode: false,
  filter: null,
  exposure: 1,
  gamma: 1,
};

/**
 * The stored slice as the engine wants it.
 *
 * Both thresholds persist so switching units keeps the other one, which is why
 * the unit in force has to pick between them here rather than in the shader.
 */
export function styleOf(settings: ProductHeatmapSettings): HeatmapStyle {
  const level =
    settings.filterUnit === 'contracts' ? settings.filterContracts : settings.filterPercent;
  return {
    palette: settings.palette,
    lightMode: settings.lightMode,
    // Level 0 is off, not a threshold: the shader's fade band would be
    // smoothstep(0.0, 0.0, x), which GLSL leaves undefined (D507, W3).
    filter: settings.volumeFilter && level > 0 ? { unit: settings.filterUnit, level } : null,
    exposure: settings.exposure,
    gamma: settings.gamma,
  };
}

export interface StyleUniforms {
  /** Seven stops of three channels, flat, as `uniform3fv` takes them. */
  ramp: number[];
  ground: Rgb;
  unseeded: Rgb;
  scar: Rgb;
  /** 0 off, 1 percent of the column's own scale_ref, 2 contracts. */
  filterUnit: number;
  filterLevel: number;
  exposure: number;
  gamma: number;
}

const FILTER_CODE: Record<FilterUnit, number> = { percent: 1, contracts: 2 };

/** Resolve a style into what the shader takes, leaving the GL calls as effects. */
export function styleUniforms(style: HeatmapStyle): StyleUniforms {
  return {
    // Defaulted because this runs inside the rAF loop: a rollback to a bundle
    // that predates a palette leaves that name stored, and an unguarded lookup
    // throws once a frame rather than drawing the map in the shipped ramp.
    ramp: (HEAT_RAMPS[style.palette] ?? HEAT_RAMPS.thermal).flat(),
    ...GROUND_SETS[style.lightMode ? 'light' : 'dark'],
    filterUnit: style.filter === null ? 0 : FILTER_CODE[style.filter.unit],
    filterLevel: style.filter?.level ?? 0,
    exposure: style.exposure,
    gamma: style.gamma,
  };
}

/**
 * Size to ramp position, and the reference definition of it.
 *
 * `FRAGMENT_SRC` mirrors this line for line, and B2.9 keeps `sampleAt` off it,
 * so nothing in production calls this. jsdom has no WebGL2, so no unit test can
 * execute the shader copy either; the headless gate compares the shader against
 * colours computed independently, which is not the same as pinning the two
 * together, and an edit here alone would be caught by this file's arms only.
 *
 * The filter is deliberately NOT applied here: it compares the RAW share, so
 * that the threshold means what its label says whatever the curve controls
 * are set to.
 */
export function heatT(size: number, ref: number, exposure: number, gamma: number): number {
  const raw = size / Math.max(ref, 1);
  return Math.pow(Math.min(1, Math.max(0, raw * exposure)), gamma);
}

// Fade width as a fraction of the threshold.
export const FILTER_BAND = 0.15;

/** The share the volume filter compares, before either curve control. */
export function rawShare(size: number, ref: number): number {
  return Math.min(1, size / Math.max(ref, 1));
}
