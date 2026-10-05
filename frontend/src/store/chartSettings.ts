import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { isObject } from '../lib/guard';
import { PRODUCTS, type ProductId } from '../products/registry';

/**
 * Per-product chart defaults (D12). Keyed `{gc,es,nq}` via the persist middleware
 * (store name `bs.chartSettings.v1`). P3 introduces the slice + the Settings-page
 * editors; P4's chart toolbar reads/writes the SAME slice (do not fork it).
 */
export type ChartTf = '1M' | '5M' | '15M' | '30M' | '1H' | '4H' | '1D';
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
  /** The liquidity heatmap behind the candles (F12). A chart layer, like `type`,
   *  and OFF by default because ON also subscribes the live column. */
  heatmap: boolean;
  /** Room to the right of the newest bar, at least a tenth of the plot (D629). */
  shift: boolean;
}

export const CHART_DEFAULTS: ProductChartSettings = {
  timeframe: '5M',
  type: 'candles',
  cursor: 'cross',
  wheel: 'zoom',
  markerInfo: true,
  heatmap: false,
  shift: false,
};
const DEFAULTS = CHART_DEFAULTS;

const CHART_TFS: readonly ChartTf[] = ['1M', '5M', '15M', '30M', '1H', '4H', '1D'];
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
    heatmap: bool(p.heatmap, CHART_DEFAULTS.heatmap),
    shift: bool(p.shift, CHART_DEFAULTS.shift),
  };
}

export interface ChartSettingsState {
  byProduct: Record<ProductId, ProductChartSettings>;
  get: (product: ProductId) => ProductChartSettings;
  set: (product: ProductId, patch: Partial<ProductChartSettings>) => void;
}

function freshByProduct(): Record<ProductId, ProductChartSettings> {
  const out = {} as Record<ProductId, ProductChartSettings>;
  for (const p of PRODUCTS) out[p.id] = { ...DEFAULTS };
  return out;
}

/** Current persist version. Bump it whenever a FIELD is added to
 *  `ProductChartSettings`, because zustand's default merge is shallow: a stored
 *  `byProduct` replaces the default one whole, so a field absent from the blob
 *  rehydrates `undefined` and not its default (D453 F1). */
export const CHART_SETTINGS_VERSION = 3;

/**
 * Map every persisted product through the coercion; a shapeless blob to defaults.
 *
 * Takes no `version`, unlike `migrateEventFilters`, and the asymmetry is real
 * rather than an omission: every field here is a scalar the coercion can tell
 * apart from absence, so a missing `markerInfo` always means "written before the
 * field existed" and a stored `false` always means the operator turned it off.
 * `kinds` there is a set, where absence and deselection look identical.
 */
export function migrateChartSettings(persisted: unknown): Pick<ChartSettingsState, 'byProduct'> {
  if (!isObject(persisted) || !isObject(persisted.byProduct)) return { byProduct: freshByProduct() };
  const bp = persisted.byProduct;
  const out = {} as Record<ProductId, ProductChartSettings>;
  for (const p of PRODUCTS) out[p.id] = withChartDefaults(bp[p.id] as Partial<ProductChartSettings>);
  return { byProduct: out };
}

export const useChartSettingsStore = create<ChartSettingsState>()(
  persist(
    (set, get) => ({
      byProduct: freshByProduct(),
      get: (product) => get().byProduct[product] ?? DEFAULTS,
      set: (product, patch) =>
        set((s) => ({
          byProduct: {
            ...s.byProduct,
            [product]: { ...(s.byProduct[product] ?? DEFAULTS), ...patch },
          },
        })),
    }),
    {
      name: 'bs.chartSettings.v1',
      version: CHART_SETTINGS_VERSION,
      migrate: (persisted) => migrateChartSettings(persisted) as ChartSettingsState,
    },
  ),
);
