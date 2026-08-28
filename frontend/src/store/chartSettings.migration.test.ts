import { beforeEach, describe, expect, it, vi } from 'vitest';

/**
 * F1 (MH phase review) — a field added to a persisted slice needs a migration, and
 * `markerInfo` shipped without one.
 *
 * `bs.chartSettings.v1` had no `version` and no `migrate`, and zustand's default
 * `merge` is SHALLOW, so a stored `byProduct` replaces the default `byProduct`
 * wholesale instead of merging per product. Every browser that had ever loaded the
 * chart therefore rehydrated `markerInfo === undefined`, not `true`: the engine was
 * told `undefined`, never built the hit index, and the toolbar rendered
 * `aria-pressed={undefined}` so the attribute was omitted entirely. The feature was
 * dead for exactly the population that already uses the product.
 *
 * `chartSettings.test.ts` cannot see it, correctly — it tests `withChartDefaults` in
 * isolation and that function is not the defect. The defect is that nothing calls it
 * on the restore path, so this file drives the REAL persist middleware off a seeded
 * `localStorage` blob. `eventFilters.migration.test.ts` is the precedent.
 */

/**
 * A blob written before MH5: the four fields the slice carried then.
 *
 * `version: 0` is measured, not assumed, and it is the whole reason the fix works.
 * `middleware.js:394` runs `migrate` only when `typeof stored.version === 'number'`,
 * so a version-LESS blob is unmigratable however the store is configured. A store
 * declaring no `version` still writes one, because `0` is the option's own default
 * (`:336`), so every real browser holds `version: 0` and every real browser
 * migrates. Probed against the installed zustand 5.0.14, which wrote
 * `{"state":{...},"version":0}` from a store with no `version` option at all.
 */
const PRE_MH5 = {
  version: 0,
  state: {
    byProduct: {
      gc: { timeframe: '5M', type: 'candles', cursor: 'cross', wheel: 'zoom' },
      es: { timeframe: '1H', type: 'line', cursor: 'pointer', wheel: 'pan' },
      nq: { timeframe: '15M', type: 'candles', cursor: 'cross', wheel: 'zoom' },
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

describe('bs.chartSettings.v1 — rehydrating a blob written before markerInfo existed', () => {
  it('turns marker info ON for every product, per the FILLED default', async () => {
    const s = await freshStore(PRE_MH5);
    expect(s.byProduct.gc.markerInfo).toBe(true);
    expect(s.byProduct.es.markerInfo).toBe(true);
    expect(s.byProduct.nq.markerInfo).toBe(true);
  });

  it('keeps every setting the old blob DID carry', async () => {
    // The control, and it is what stops "reset all three products to defaults"
    // passing the arm above. A migration that discards the operator's timeframe to
    // repair one missing field trades one silent loss for a louder one.
    const s = await freshStore(PRE_MH5);
    expect(s.byProduct.es).toEqual({
      timeframe: '1H',
      type: 'line',
      cursor: 'pointer',
      wheel: 'pan',
      markerInfo: true,
    });
  });

  it('leaves an explicit OFF alone', async () => {
    // The other side: once the toggle exists, `false` is a choice and the migration
    // must not read it as the same absence it exists to repair.
    const s = await freshStore({
      version: 0,
      state: { byProduct: { ...PRE_MH5.state.byProduct, gc: { timeframe: '5M', markerInfo: false } } },
    });
    expect(s.byProduct.gc.markerInfo).toBe(false);
  });

  it.each([
    ['a byProduct that is null', { version: 0, state: { byProduct: null } }],
    ['a byProduct that is a string', { version: 0, state: { byProduct: 'corrupt' } }],
    ['no state at all', { version: 0, state: null }],
  ])('falls back to defaults for %s', async (_label, blob) => {
    // `null` is the one that separates the guard from indexing the value directly:
    // any other non-object answers `undefined` for a product key and coerces to the
    // defaults anyway, while `null[p]` throws and takes the whole store down.
    const s = await freshStore(blob);
    expect(s.byProduct.gc.markerInfo).toBe(true);
    expect(s.byProduct.gc.timeframe).toBe('5M');
  });

  it('still starts at the defaults when nothing is stored', async () => {
    const s = await freshStore();
    expect(s.byProduct.nq.markerInfo).toBe(true);
  });
});
