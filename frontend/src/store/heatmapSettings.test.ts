import { describe, expect, it } from 'vitest';
import {
  HEATMAP_DEFAULTS,
  migrateHeatmapSettings,
  useHeatmapSettingsStore,
  withHeatmapDefaults,
} from './heatmapSettings';

describe('HEATMAP_DEFAULTS', () => {
  it('starts thermal with every switch off, so nothing changes until it is asked for', () => {
    expect(HEATMAP_DEFAULTS).toEqual({
      palette: 'thermal',
      volumeFilter: false,
      filterUnit: 'percent',
      filterPercent: 20,
      filterContracts: 50,
      hoverInfo: false,
      lightMode: false,
      hideCandles: false,
    });
  });
});

describe('withHeatmapDefaults', () => {
  it('keeps every valid palette', () => {
    for (const p of ['thermal', 'inferno', 'viridis', 'grey'] as const) {
      expect(withHeatmapDefaults({ palette: p }).palette).toBe(p);
    }
  });

  it('falls back to thermal for a palette that is not one of the four', () => {
    expect(withHeatmapDefaults({ palette: 'HACK' as never }).palette).toBe('thermal');
  });

  it('keeps both filter units and rejects anything else', () => {
    expect(withHeatmapDefaults({ filterUnit: 'contracts' }).filterUnit).toBe('contracts');
    expect(withHeatmapDefaults({ filterUnit: 'percent' }).filterUnit).toBe('percent');
    expect(withHeatmapDefaults({ filterUnit: 'lots' as never }).filterUnit).toBe('percent');
  });

  it('clamps the percent threshold into 0..100 and to a whole number', () => {
    expect(withHeatmapDefaults({ filterPercent: 0 }).filterPercent).toBe(0);
    expect(withHeatmapDefaults({ filterPercent: 100 }).filterPercent).toBe(100);
    expect(withHeatmapDefaults({ filterPercent: 140 }).filterPercent).toBe(100);
    expect(withHeatmapDefaults({ filterPercent: -5 }).filterPercent).toBe(0);
    expect(withHeatmapDefaults({ filterPercent: 33.7 }).filterPercent).toBe(33);
  });

  it('clamps the contract threshold at zero and to a whole number', () => {
    expect(withHeatmapDefaults({ filterContracts: 0 }).filterContracts).toBe(0);
    expect(withHeatmapDefaults({ filterContracts: -9 }).filterContracts).toBe(0);
    expect(withHeatmapDefaults({ filterContracts: 12.9 }).filterContracts).toBe(12);
  });

  it('falls back rather than passing a non-number through to the shader uniform', () => {
    for (const bad of ['20', null, {}, Number.NaN]) {
      expect(withHeatmapDefaults({ filterPercent: bad as never }).filterPercent).toBe(20);
      expect(withHeatmapDefaults({ filterContracts: bad as never }).filterContracts).toBe(50);
    }
  });

  it('keeps an explicit false and refuses a truthy non-boolean', () => {
    expect(withHeatmapDefaults({ volumeFilter: true }).volumeFilter).toBe(true);
    expect(withHeatmapDefaults({ hideCandles: true }).hideCandles).toBe(true);
    for (const bad of ['yes', 1, null, {}]) {
      expect(withHeatmapDefaults({ hoverInfo: bad as never }).hoverInfo).toBe(false);
      expect(withHeatmapDefaults({ lightMode: bad as never }).lightMode).toBe(false);
    }
  });
});

describe('migrateHeatmapSettings', () => {
  it('gives every product a full default slice from a shapeless blob', () => {
    const out = migrateHeatmapSettings({ nonsense: true });
    for (const id of ['gc', 'es', 'nq'] as const) {
      expect(out.byProduct[id]).toEqual(HEATMAP_DEFAULTS);
    }
  });

  it('fills a field the stored blob predates instead of rehydrating undefined', () => {
    const out = migrateHeatmapSettings({ byProduct: { gc: { palette: 'viridis' } } });
    expect(out.byProduct.gc.palette).toBe('viridis');
    expect(out.byProduct.gc.filterPercent).toBe(20);
    expect(out.byProduct.es).toEqual(HEATMAP_DEFAULTS);
  });
});

describe('useHeatmapSettingsStore', () => {
  it('writes one product without touching the others', () => {
    useHeatmapSettingsStore.getState().set('gc', { palette: 'inferno', hideCandles: true });
    expect(useHeatmapSettingsStore.getState().byProduct.gc.palette).toBe('inferno');
    expect(useHeatmapSettingsStore.getState().byProduct.gc.hideCandles).toBe(true);
    expect(useHeatmapSettingsStore.getState().byProduct.nq).toEqual(HEATMAP_DEFAULTS);
    useHeatmapSettingsStore.getState().set('gc', HEATMAP_DEFAULTS);
  });
});
