import { beforeEach, describe, expect, it, vi } from 'vitest';

/**
 * The heatmap field crossing the store, which is where the last added field
 * failed (D453 F1, and D461 one store over).
 *
 * `chartSettings.migration.test.ts` seeds `version: 0`, the shape written before
 * `markerInfo` existed. Every browser that has loaded the chart since holds
 * `version: 1`, and that is the blob this file seeds: it is the one that does
 * NOT migrate while the declared version stays 1, so the field rehydrates
 * `undefined` rather than `false`. Nothing at the call site would say so.
 * `undefined` reaches `enabled` as falsy, so the mount looks correct and the
 * toolbar renders `aria-pressed` omitted, exactly the MH5 failure again.
 */

/** A blob written after MH5 and before the heatmap field: the five fields of that slice. */
const PRE_HEATMAP = {
  version: 1,
  state: {
    byProduct: {
      gc: { timeframe: '5M', type: 'candles', cursor: 'cross', wheel: 'zoom', markerInfo: true },
      es: { timeframe: '1H', type: 'line', cursor: 'pointer', wheel: 'pan', markerInfo: false },
      nq: { timeframe: '15M', type: 'candles', cursor: 'cross', wheel: 'zoom', markerInfo: true },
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

describe('bs.chartSettings.v1 - rehydrating a blob written before the heatmap field', () => {
  it('turns the heatmap OFF for every product, and not undefined', async () => {
    const s = await freshStore(PRE_HEATMAP);
    expect(s.byProduct.gc.heatmap).toBe(false);
    expect(s.byProduct.es.heatmap).toBe(false);
    expect(s.byProduct.nq.heatmap).toBe(false);
  });

  it('keeps every setting the old blob DID carry', async () => {
    // The control: repairing one absent field must not discard the operator's
    // timeframe, and a bump that resets all three products would do exactly that.
    const s = await freshStore(PRE_HEATMAP);
    expect(s.byProduct.es).toEqual({
      timeframe: '1H',
      type: 'line',
      cursor: 'pointer',
      wheel: 'pan',
      markerInfo: false,
      heatmap: false,
      shift: false,
    });
  });

  it('keeps an explicit ON through a fresh store', async () => {
    // The other side. Once the toggle exists, `true` is a choice, and a trader
    // who leaves it on pays for a book walk twenty times a second either way.
    const s = await freshStore({
      version: 1,
      state: {
        byProduct: { ...PRE_HEATMAP.state.byProduct, gc: { timeframe: '5M', heatmap: true } },
      },
    });
    expect(s.byProduct.gc.heatmap).toBe(true);
  });

  it('starts OFF when nothing is stored', async () => {
    const s = await freshStore();
    expect(s.byProduct.nq.heatmap).toBe(false);
  });
});
