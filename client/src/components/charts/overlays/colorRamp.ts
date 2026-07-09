/**
 * Heatmap color ramps & interpolation.
 *
 * Split out from `LiquidityHeatmap.tsx` so the pure gradient math can be
 * unit-tested in isolation (vitest) without pulling in React / LWC /
 * Zustand / dataSource context. Kept as plain data + pure functions.
 */

// HeatmapColorMap lives here (not in the store): the legacy heatmap store
// fields were pruned in the Phase 5b rebuild, but this pure color math is kept
// for reuse by the Phase 6 Bookmap bars. Keeping the type local also keeps
// colorRamp.ts free of any Zustand / localStorage coupling.
export type HeatmapColorMap = "bookmap" | "grayscale" | "thermal";

export type ColorStop = {
  t: number;
  r: number;
  g: number;
  b: number;
  a: number;
};

export const DARK_COLOR_STOPS: ColorStop[] = [
  { t: 0.0, r: 0, g: 0, b: 0, a: 0.0 }, // transparent/black — empty
  { t: 0.05, r: 10, g: 22, b: 40, a: 0.3 }, // dark blue
  { t: 0.2, r: 10, g: 22, b: 40, a: 0.55 }, // dark blue
  { t: 0.4, r: 26, g: 58, b: 106, a: 0.7 }, // blue
  { t: 0.6, r: 42, g: 122, b: 181, a: 0.82 }, // cyan-blue
  { t: 0.8, r: 212, g: 132, b: 26, a: 0.9 }, // orange
  { t: 0.92, r: 224, g: 85, b: 21, a: 0.95 }, // red-orange
  { t: 1.0, r: 255, g: 51, b: 0, a: 1.0 }, // bright red
];

export const LIGHT_COLOR_STOPS: ColorStop[] = [
  { t: 0.0, r: 0, g: 0, b: 0, a: 0.0 },
  { t: 0.05, r: 30, g: 60, b: 120, a: 0.2 },
  { t: 0.2, r: 20, g: 50, b: 140, a: 0.4 },
  { t: 0.4, r: 10, g: 80, b: 180, a: 0.55 },
  { t: 0.6, r: 20, g: 100, b: 160, a: 0.7 },
  { t: 0.8, r: 180, g: 90, b: 0, a: 0.8 },
  { t: 0.92, r: 200, g: 50, b: 0, a: 0.9 },
  { t: 1.0, r: 220, g: 20, b: 0, a: 1.0 },
];

export const GRAYSCALE_COLOR_STOPS: ColorStop[] = [
  { t: 0.0, r: 0, g: 0, b: 0, a: 0.0 },
  { t: 0.05, r: 20, g: 20, b: 20, a: 0.2 },
  { t: 0.2, r: 60, g: 60, b: 60, a: 0.4 },
  { t: 0.4, r: 110, g: 110, b: 110, a: 0.6 },
  { t: 0.65, r: 170, g: 170, b: 170, a: 0.8 },
  { t: 1.0, r: 240, g: 240, b: 240, a: 1.0 },
];

export const THERMAL_COLOR_STOPS: ColorStop[] = [
  { t: 0.0, r: 0, g: 0, b: 0, a: 0.0 },
  { t: 0.1, r: 20, g: 0, b: 40, a: 0.3 },
  { t: 0.3, r: 80, g: 0, b: 120, a: 0.55 },
  { t: 0.5, r: 180, g: 0, b: 60, a: 0.75 },
  { t: 0.7, r: 220, g: 50, b: 0, a: 0.88 },
  { t: 0.85, r: 255, g: 160, b: 0, a: 0.95 },
  { t: 1.0, r: 255, g: 255, b: 200, a: 1.0 },
];

/**
 * Linearly interpolate an RGBA color from a stop table at position t ∈ [0,1].
 * Clamps out-of-range inputs. RGB components are rounded to integers, alpha
 * stays as a float in [0,1] so callers can multiply by an opacity modifier
 * without double-rounding.
 */
export function lerpColor(
  stops: ColorStop[],
  t: number,
): [number, number, number, number] {
  const clamped = Math.max(0, Math.min(1, t));
  let lo = stops[0];
  let hi = stops[stops.length - 1];
  for (let i = 0; i < stops.length - 1; i++) {
    if (clamped >= stops[i].t && clamped <= stops[i + 1].t) {
      lo = stops[i];
      hi = stops[i + 1];
      break;
    }
  }
  const range = hi.t - lo.t;
  const frac = range === 0 ? 0 : (clamped - lo.t) / range;
  return [
    Math.round(lo.r + (hi.r - lo.r) * frac),
    Math.round(lo.g + (hi.g - lo.g) * frac),
    Math.round(lo.b + (hi.b - lo.b) * frac),
    lo.a + (hi.a - lo.a) * frac,
  ];
}

/**
 * Pick a color stop table for a given colormap + theme combination.
 * Bookmap is theme-sensitive; grayscale/thermal are theme-neutral.
 */
export function resolveColorStops(
  colorMap: HeatmapColorMap,
  theme: "dark" | "light",
): ColorStop[] {
  if (colorMap === "grayscale") return GRAYSCALE_COLOR_STOPS;
  if (colorMap === "thermal") return THERMAL_COLOR_STOPS;
  // 'bookmap'
  return theme === "dark" ? DARK_COLOR_STOPS : LIGHT_COLOR_STOPS;
}
