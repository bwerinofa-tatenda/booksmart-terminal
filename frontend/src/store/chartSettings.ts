import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { ProductId } from '../products/registry';

/**
 * Per-product chart defaults (D12). Keyed `{gc,es,nq}` via the persist middleware
 * (store name `bs.chartSettings.v1`). P3 introduces the slice + the Settings-page
 * editors; P4's chart toolbar reads/writes the SAME slice (do not fork it).
 */
export type ChartTf = '5M' | '15M' | '1H' | '4H' | '1D';
export type ChartType = 'candles' | 'line';
export type CursorMode = 'cross' | 'pointer';
export type WheelMode = 'zoom' | 'pan';

export interface ProductChartSettings {
  timeframe: ChartTf;
  type: ChartType;
  cursor: CursorMode;
  wheel: WheelMode;
}

const DEFAULTS: ProductChartSettings = {
  timeframe: '5M',
  type: 'candles',
  cursor: 'cross',
  wheel: 'zoom',
};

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
