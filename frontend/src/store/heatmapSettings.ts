import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { isObject } from '../lib/guard';
import { PRODUCTS, type ProductId } from '../products/registry';

/**
 * Per-product heatmap settings (D500), keyed `{gc,es,nq}` like `chartSettings`.
 * The on/off toggle stays in `chartSettings.heatmap`: it is chart furniture the
 * toolbar owns, and turning it on is what subscribes the live column.
 */
export type HeatPalette = 'thermal' | 'inferno' | 'viridis' | 'grey';
export type FilterUnit = 'percent' | 'contracts';

export interface ProductHeatmapSettings {
  palette: HeatPalette;
  volumeFilter: boolean;
  filterUnit: FilterUnit;
  /** Percent of the drawable ring's median `scale_ref`, so 100 hides all but the hottest tier. */
  filterPercent: number;
  filterContracts: number;
  hoverInfo: boolean;
  lightMode: boolean;
  /** Hides the price layer, and only while the heatmap is on. */
  hideCandles: boolean;
  /** Linear gain on the raw share, applied before the clamp. */
  exposure: number;
  /** Contrast. Below 1 lifts the mid-tones, above 1 restores a flooded book. */
  gamma: number;
}

export const HEATMAP_DEFAULTS: ProductHeatmapSettings = {
  palette: 'thermal',
  volumeFilter: false,
  filterUnit: 'percent',
  filterPercent: 20,
  filterContracts: 50,
  hoverInfo: false,
  lightMode: false,
  hideCandles: false,
  exposure: 1.0,
  gamma: 1.0,
};

export const HEAT_PALETTES: readonly HeatPalette[] = ['thermal', 'inferno', 'viridis', 'grey'];
const FILTER_UNITS: readonly FilterUnit[] = ['percent', 'contracts'];

function pick<T extends string>(v: unknown, allowed: readonly T[], fallback: T): T {
  return allowed.includes(v as T) ? (v as T) : fallback;
}

function bool(v: unknown, fallback: boolean): boolean {
  return typeof v === 'boolean' ? v : fallback;
}

/** Both thresholds reach a shader uniform, so a non-number has to stop here. */
function int(v: unknown, fallback: number, lo: number, hi: number): number {
  if (typeof v !== 'number' || !Number.isFinite(v)) return fallback;
  return Math.min(hi, Math.max(lo, Math.trunc(v)));
}

/** Both curve controls reach a shader uniform, and a zero gamma paints the
 *  whole map at the top stop, so the floor is above zero rather than at it. */
function num(v: unknown, fallback: number, lo: number, hi: number): number {
  if (typeof v !== 'number' || !Number.isFinite(v)) return fallback;
  return Math.min(hi, Math.max(lo, v));
}

/** Coerce a persisted partial into a valid slice; mirrors `withChartDefaults`. */
export function withHeatmapDefaults(partial?: Partial<ProductHeatmapSettings>): ProductHeatmapSettings {
  const p = partial ?? {};
  return {
    palette: pick(p.palette, HEAT_PALETTES, HEATMAP_DEFAULTS.palette),
    volumeFilter: bool(p.volumeFilter, HEATMAP_DEFAULTS.volumeFilter),
    filterUnit: pick(p.filterUnit, FILTER_UNITS, HEATMAP_DEFAULTS.filterUnit),
    filterPercent: int(p.filterPercent, HEATMAP_DEFAULTS.filterPercent, 0, 100),
    filterContracts: int(p.filterContracts, HEATMAP_DEFAULTS.filterContracts, 0, Number.MAX_SAFE_INTEGER),
    hoverInfo: bool(p.hoverInfo, HEATMAP_DEFAULTS.hoverInfo),
    lightMode: bool(p.lightMode, HEATMAP_DEFAULTS.lightMode),
    hideCandles: bool(p.hideCandles, HEATMAP_DEFAULTS.hideCandles),
    exposure: num(p.exposure, HEATMAP_DEFAULTS.exposure, 0.25, 4.0),
    gamma: num(p.gamma, HEATMAP_DEFAULTS.gamma, 0.2, 3.0),
  };
}

export interface HeatmapSettingsState {
  byProduct: Record<ProductId, ProductHeatmapSettings>;
  get: (product: ProductId) => ProductHeatmapSettings;
  set: (product: ProductId, patch: Partial<ProductHeatmapSettings>) => void;
}

function freshByProduct(): Record<ProductId, ProductHeatmapSettings> {
  const out = {} as Record<ProductId, ProductHeatmapSettings>;
  for (const p of PRODUCTS) out[p.id] = { ...HEATMAP_DEFAULTS };
  return out;
}

/** Bump whenever a FIELD is added: zustand's merge is shallow, so a stored
 *  `byProduct` replaces the default one whole and a missing field rehydrates
 *  `undefined` rather than its default. */
export const HEATMAP_SETTINGS_VERSION = 2;

export function migrateHeatmapSettings(persisted: unknown): Pick<HeatmapSettingsState, 'byProduct'> {
  if (!isObject(persisted) || !isObject(persisted.byProduct)) return { byProduct: freshByProduct() };
  const bp = persisted.byProduct;
  const out = {} as Record<ProductId, ProductHeatmapSettings>;
  for (const p of PRODUCTS) {
    out[p.id] = withHeatmapDefaults(bp[p.id] as Partial<ProductHeatmapSettings>);
  }
  return { byProduct: out };
}

export const useHeatmapSettingsStore = create<HeatmapSettingsState>()(
  persist(
    (set, get) => ({
      byProduct: freshByProduct(),
      get: (product) => get().byProduct[product] ?? HEATMAP_DEFAULTS,
      set: (product, patch) =>
        set((s) => ({
          byProduct: {
            ...s.byProduct,
            [product]: { ...(s.byProduct[product] ?? HEATMAP_DEFAULTS), ...patch },
          },
        })),
    }),
    {
      name: 'bs.heatmapSettings.v1',
      version: HEATMAP_SETTINGS_VERSION,
      migrate: (persisted) => migrateHeatmapSettings(persisted) as HeatmapSettingsState,
      // `migrate` runs only on a version MISMATCH, so it does not cover the path
      // every ordinary reload takes. These values reach shader uniforms, which
      // is why this store coerces on every hydrate where its siblings do not.
      merge: (persisted, current) => ({ ...current, ...migrateHeatmapSettings(persisted) }),
    },
  ),
);
