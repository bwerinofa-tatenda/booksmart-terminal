import { beforeEach, describe, expect, it, vi } from 'vitest';

/**
 * The shift field crossing the store. A blob written before it holds `version: 2`,
 * which does not migrate while the declared version stays 2, so the field would
 * rehydrate `undefined` rather than `false` (the failure D453 F1 and the heatmap
 * field already showed). This file seeds that blob.
 */

/** A blob written after the heatmap field and before the shift field: the six fields of that slice. */
const PRE_SHIFT = {
  version: 2,
  state: {
    byProduct: {
      gc: { timeframe: '5M', type: 'candles', cursor: 'cross', wheel: 'zoom', markerInfo: true, heatmap: false },
      es: { timeframe: '1H', type: 'line', cursor: 'pointer', wheel: 'pan', markerInfo: false, heatmap: true },
      nq: { timeframe: '15M', type: 'candles', cursor: 'cross', wheel: 'zoom', markerInfo: true, heatmap: false },
    },
  },
};

/** Seed storage, then build the store from scratch so `persist` really rehydrates. */
async function freshStore(blob?: unknown) {
  if (blob !== undefined) localStorage.setItem('bs.chartSettings.v1', JSON.stringify(blob));
  vi.resetModules();
  const mod = await import('./chartSettings');
  return mod.useChartSettingsStore.getState();
}

beforeEach(() => {
  localStorage.clear();
});

describe('bs.chartSettings.v1 - rehydrating a blob written before the shift field', () => {
  it('turns the shift OFF for every product, and not undefined', async () => {
    const s = await freshStore(PRE_SHIFT);
    expect(s.byProduct.gc.shift).toBe(false);
    expect(s.byProduct.es.shift).toBe(false);
    expect(s.byProduct.nq.shift).toBe(false);
  });

  it('keeps every setting the old blob DID carry', async () => {
    // The control: a bump that resets all three products would discard the
    // operator's timeframe and heatmap choice to repair one absent field.
    const s = await freshStore(PRE_SHIFT);
    expect(s.byProduct.es).toEqual({
      timeframe: '1H',
      type: 'line',
      cursor: 'pointer',
      wheel: 'pan',
      markerInfo: false,
      heatmap: true,
      shift: false,
    });
  });

  it('keeps an explicit ON through a fresh store', async () => {
    const s = await freshStore({
      version: 3,
      state: {
        byProduct: { ...PRE_SHIFT.state.byProduct, gc: { timeframe: '5M', shift: true } },
      },
    });
    expect(s.byProduct.gc.shift).toBe(true);
  });

  it('starts OFF when nothing is stored', async () => {
    const s = await freshStore();
    expect(s.byProduct.nq.shift).toBe(false);
  });
});
