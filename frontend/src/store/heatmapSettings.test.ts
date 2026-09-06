import { afterEach, describe, expect, it } from 'vitest';
import {
  HEATMAP_DEFAULTS,
  HEATMAP_SETTINGS_VERSION,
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
      exposure: 1.0,
      gamma: 1.0,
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

  it('keeps a fractional gamma instead of truncating it to zero', () => {
    // Validating gamma through int() stores 0.5 as 0, and pow(t, 0)
    // is 1 for every t, painting the whole book at the top stop.
    const out = withHeatmapDefaults({ gamma: 0.5 } as never) as unknown as { gamma: number };
    expect(out.gamma).toBe(0.5);
  });

  it('clamps a zero gamma to the floor above zero', () => {
    const out = withHeatmapDefaults({ gamma: 0 } as never) as unknown as { gamma: number };
    expect(out.gamma).toBe(0.2);
  });

  it('clamps exposure into 0.25..4 and gamma into 0.2..3', () => {
    const lo = withHeatmapDefaults({ exposure: 0, gamma: 100 } as never) as unknown as {
      exposure: number;
      gamma: number;
    };
    expect(lo.exposure).toBe(0.25);
    expect(lo.gamma).toBe(3);
    const hi = withHeatmapDefaults({ exposure: 9, gamma: -1 } as never) as unknown as {
      exposure: number;
      gamma: number;
    };
    expect(hi.exposure).toBe(4);
    expect(hi.gamma).toBe(0.2);
  });

  it('falls back rather than passing a non-number curve through', () => {
    for (const bad of ['0.5', null, {}, Number.NaN]) {
      const out = withHeatmapDefaults({ exposure: bad, gamma: bad } as never) as unknown as {
        exposure: number;
        gamma: number;
      };
      expect(out.exposure).toBe(1);
      expect(out.gamma).toBe(1);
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

describe('useHeatmapSettingsStore, the hydrate', () => {
  afterEach(async () => {
    localStorage.clear();
    await useHeatmapSettingsStore.persist.rehydrate();
  });

  /*
   * The arms above run the coercion as a pure function, which is not where it
   * has to hold. zustand calls `migrate` only when the stored version DIFFERS
   * (middleware.js:394), so a blob this build wrote reaches the store raw and
   * the coercion never runs on the path every ordinary reload takes.
   *
   * That matters here and not in the sibling stores because these values reach
   * a shader uniform. The vector is a rollback: a build adds a palette without
   * bumping the version, since the docstring says to bump on a new FIELD, the
   * user picks it, deploy.ps1 swaps `dist.rollback` in, and the stored name is
   * one the served bundle has no ramp for.
   */
  it('coerces a stored blob at the current version, not only on a bump', async () => {
    localStorage.setItem(
      'bs.heatmapSettings.v1',
      JSON.stringify({
        version: HEATMAP_SETTINGS_VERSION,
        state: { byProduct: { gc: { palette: 'plasma', filterPercent: '80' } } },
      }),
    );

    await useHeatmapSettingsStore.persist.rehydrate();

    const gc = useHeatmapSettingsStore.getState().byProduct.gc;
    expect(gc.palette).toBe('thermal');
    expect(gc.filterPercent).toBe(20);
  });

  it('gives the products the blob does not name a full slice', async () => {
    // The shallow merge replaces `byProduct` whole, so a blob naming only `gc`
    // rehydrates `nq` as undefined and every read of it reaches the `??` in
    // `get`. The panel reads `byProduct` directly.
    localStorage.setItem(
      'bs.heatmapSettings.v1',
      JSON.stringify({
        version: HEATMAP_SETTINGS_VERSION,
        state: { byProduct: { gc: { palette: 'viridis' } } },
      }),
    );

    await useHeatmapSettingsStore.persist.rehydrate();

    expect(useHeatmapSettingsStore.getState().byProduct.gc.palette).toBe('viridis');
    expect(useHeatmapSettingsStore.getState().byProduct.nq).toEqual(HEATMAP_DEFAULTS);
  });
});
