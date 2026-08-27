import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { ProductId } from '../products/registry';

/**
 * Per-product chart defaults (D12). Keyed `{gc,es,nq}` via the persist middleware
 * (store name `bs.chartSettings.v1`). P3 introduces the slice + the Settings-page
 * editors; P4's chart toolbar reads/writes the SAME slice (do not fork it).
 */
export type ChartTf = '1M' | '5M' | '15M' | '1H' | '4H' | '1D';
export type ChartType = 'candles' | 'line';
export type CursorMode = 'cross' | 'pointer';
export type WheelMode = 'zoom' | 'pan';

export interface ProductChartSettings {
  timeframe: ChartTf;
  type: ChartType;
  cursor: CursorMode;
  wheel: WheelMode;
  /** Marker info on hover (MH5, D453). Sits beside `cursor` and `wheel` because it
   *  is the same kind of setting: how the pointer behaves over the plot. */
  markerInfo: boolean;
}

export const CHART_DEFAULTS: ProductChartSettings = {
  timeframe: '5M',
  type: 'candles',
  cursor: 'cross',
  wheel: 'zoom',
  markerInfo: true,
};
const DEFAULTS = CHART_DEFAULTS;

const CHART_TFS: readonly ChartTf[] = ['1M', '5M', '15M', '1H', '4H', '1D'];
const CHART_TYPES: readonly ChartType[] = ['candles', 'line'];
const CURSOR_MODES: readonly CursorMode[] = ['cross', 'pointer'];
const WHEEL_MODES: readonly WheelMode[] = ['zoom', 'pan'];

function pick<T extends string>(v: unknown, allowed: readonly T[], fallback: T): T {
  return allowed.includes(v as T) ? (v as T) : fallback;
}

/** `pick` allowlists string enums, so a boolean field is not defended by it. A
 *  truthiness test would let `"no"` through as ON; only `false` turns this off. */
function bool(v: unknown, fallback: boolean): boolean {
  return typeof v === 'boolean' ? v : fallback;
}

/**
 * Coerce a (possibly server-supplied, possibly malformed) partial into a valid
 * `ProductChartSettings`: every field is allowlisted to its enum and any
 * invalid/missing field falls back to `CHART_DEFAULTS`. Prevents a bogus
 * `timeframe` (e.g. `"HACK"`) from reaching `TF_SECONDS[...]` → NaN bar times.
 * Mirrors `withOverlayDefaults`.
 */
export function withChartDefaults(partial?: Partial<ProductChartSettings>): ProductChartSettings {
  const p = partial ?? {};
  return {
    timeframe: pick(p.timeframe, CHART_TFS, CHART_DEFAULTS.timeframe),
    type: pick(p.type, CHART_TYPES, CHART_DEFAULTS.type),
    cursor: pick(p.cursor, CURSOR_MODES, CHART_DEFAULTS.cursor),
    wheel: pick(p.wheel, WHEEL_MODES, CHART_DEFAULTS.wheel),
    markerInfo: bool(p.markerInfo, CHART_DEFAULTS.markerInfo),
  };
}

export interface ChartSettingsState {
  byProduct: Record<ProductId, ProductChartSettings>;
  get: (product: ProductId) => ProductChartSettings;
  set: (product: ProductId, patch: Partial<ProductChartSettings>) => void;
}

export const useChartSettingsStore = create<ChartSettingsState>()(
  persist(
    (set, get) => ({
      byProduct: {
        gc: { ...DEFAULTS },
        es: { ...DEFAULTS },
        nq: { ...DEFAULTS },
      },
      get: (product) => get().byProduct[product] ?? DEFAULTS,
      set: (product, patch) =>
        set((s) => ({
          byProduct: {
            ...s.byProduct,
            [product]: { ...(s.byProduct[product] ?? DEFAULTS), ...patch },
          },
        })),
    }),
    { name: 'bs.chartSettings.v1' },
  ),
);
