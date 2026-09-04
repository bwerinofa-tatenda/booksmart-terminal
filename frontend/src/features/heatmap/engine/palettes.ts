/**
 * Colour data for the heatmap shader, as uniforms rather than GLSL constants.
 *
 * Five stops instead of D18's three so that all four palettes share one ramp
 * function; thermal's two extra stops are the midpoints of the old segments, so
 * it is the same piecewise-linear function it has always been. D500.
 */

import type {
  FilterUnit,
  HeatPalette,
  ProductHeatmapSettings,
} from '../../../store/heatmapSettings';

export type Rgb = readonly [number, number, number];
export type HeatRamp = readonly [Rgb, Rgb, Rgb, Rgb, Rgb];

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
    [0.05, 0.11, 0.36],
    [0.075, 0.415, 0.57],
    [0.1, 0.72, 0.78],
    [0.55, 0.83, 0.665],
    [1.0, 0.94, 0.55],
  ],
  inferno: [
    [0.0, 0.0, 0.02],
    [0.34, 0.06, 0.42],
    [0.73, 0.21, 0.33],
    [0.97, 0.55, 0.04],
    [0.99, 1.0, 0.64],
  ],
  viridis: [
    [0.27, 0.0, 0.33],
    [0.23, 0.32, 0.55],
    [0.13, 0.57, 0.55],
    [0.37, 0.79, 0.38],
    [0.99, 0.91, 0.14],
  ],
  grey: [
    [0.12, 0.12, 0.14],
    [0.32, 0.32, 0.34],
    [0.52, 0.52, 0.54],
    [0.74, 0.74, 0.76],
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
}

/** The shipped look, so an engine the toolbar never reaches draws as before. */
export const DEFAULT_STYLE: HeatmapStyle = {
  palette: 'thermal',
  lightMode: false,
  filter: null,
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
    filter: settings.volumeFilter ? { unit: settings.filterUnit, level } : null,
  };
}

export interface StyleUniforms {
  /** Five stops of three channels, flat, as `uniform3fv` takes them. */
  ramp: number[];
  ground: Rgb;
  unseeded: Rgb;
  scar: Rgb;
  /** 0 off, 1 percent of the column's own scale_ref, 2 contracts. */
  filterUnit: number;
  filterLevel: number;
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
  };
}
