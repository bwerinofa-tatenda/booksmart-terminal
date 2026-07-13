import { beforeEach, describe, expect, it } from 'vitest';
import { OVERLAY_DEFAULTS, useOverlaySettingsStore, withOverlayDefaults } from './overlaySettings';

function reset(): void {
  useOverlaySettingsStore.setState({
    byProduct: {
      gc: withOverlayDefaults({}),
      es: withOverlayDefaults({}),
      nq: withOverlayDefaults({}),
    },
  });
}

beforeEach(reset);

describe('overlaySettings defaults', () => {
  it('reproduce the mockup checkbox states + pinned gear defaults', () => {
    const s = useOverlaySettingsStore.getState().get('gc');
    expect([s.kl, s.cob, s.lt, s.lqm, s.gex, s.sess]).toEqual([true, true, true, true, true, true]);
    expect(s.pins).toBe(false); // mockup: pins OFF
    expect(s.keyLevelsGear.density).toBe('clustered');
    expect(s.cobGear).toEqual({ minBlockSize: 0, dedupEpsilonTicks: 3 });
    expect(s.largeTradesGear.sizeMode).toBe('relative'); // D10 default
    expect(s.stackPullGear).toEqual({ lookbackMin: 30, maxMarks: 50, atKeyLevelOnly: false });
    expect(s.gexGear).toEqual({ dte: 'follow', showZeroGamma: true });
  });
});

describe('overlaySettings mutations (per product)', () => {
  it('set patches master toggles for ONE product only', () => {
    useOverlaySettingsStore.getState().set('gc', { pins: true });
    expect(useOverlaySettingsStore.getState().get('gc').pins).toBe(true);
    expect(useOverlaySettingsStore.getState().get('nq').pins).toBe(false);
  });
  it('setGear shallow-merges a gear object', () => {
    useOverlaySettingsStore.getState().setGear('gc', 'largeTradesGear', { sizeMode: 'static' });
    const g = useOverlaySettingsStore.getState().get('gc').largeTradesGear;
    expect(g.sizeMode).toBe('static');
    expect(g.staticPx).toBe(8); // untouched
    expect(g.ftBadges).toBe(true);
  });
});

describe('withOverlayDefaults', () => {
  it('fills missing top-level + gear fields from defaults', () => {
    const filled = withOverlayDefaults({ pins: true, cobGear: { minBlockSize: 500 } } as never);
    expect(filled.pins).toBe(true);
    expect(filled.cobGear.minBlockSize).toBe(500);
    expect(filled.cobGear.dedupEpsilonTicks).toBe(3); // filled
    expect(filled.keyLevelsGear).toEqual(OVERLAY_DEFAULTS.keyLevelsGear);
  });
  it('undefined → a fresh default clone', () => {
    expect(withOverlayDefaults()).toEqual(OVERLAY_DEFAULTS);
  });

  it('coerces junk enums + non-numeric gear fields back to defaults (settings-sync blob)', () => {
    const filled = withOverlayDefaults({
      pins: 'yes',
      keyLevelsGear: { density: 'junk' },
      largeTradesGear: { sizeMode: 42, staticPx: 'big' },
      stackPullGear: { lookbackMin: NaN, maxMarks: null },
      gexGear: { dte: 'nope' },
    } as never);
    expect(filled.pins).toBe(false); // non-boolean → default
    expect(filled.keyLevelsGear.density).toBe('clustered'); // junk enum → default
    expect(filled.largeTradesGear.sizeMode).toBe('relative'); // junk enum → default
    expect(filled.largeTradesGear.staticPx).toBe(8); // non-numeric → default (no NaN radius)
    expect(filled.stackPullGear.lookbackMin).toBe(30); // NaN → default
    expect(filled.stackPullGear.maxMarks).toBe(50); // null → default
    expect(filled.gexGear.dte).toBe('follow'); // junk enum → default
  });

  it('rejects negative / non-drawable numeric gears (domain-constrained fallback)', () => {
    const filled = withOverlayDefaults({
      cobGear: { minBlockSize: -1, dedupEpsilonTicks: -2 },
      largeTradesGear: { minPrintSize: -3, staticPx: 0 }, // staticPx 0 is not a drawable size
      stackPullGear: { lookbackMin: -4, maxMarks: -5 },
    } as never);
    expect(filled.cobGear.minBlockSize).toBe(OVERLAY_DEFAULTS.cobGear.minBlockSize); // -1 → default
    expect(filled.cobGear.dedupEpsilonTicks).toBe(3); // -2 → default
    expect(filled.largeTradesGear.minPrintSize).toBe(OVERLAY_DEFAULTS.largeTradesGear.minPrintSize);
    expect(filled.largeTradesGear.staticPx).toBe(8); // 0 → default (must be > 0)
    expect(filled.stackPullGear.lookbackMin).toBe(30); // -4 → default
    expect(filled.stackPullGear.maxMarks).toBe(50); // -5 → default
    // an infinite static px is also non-drawable → default
    expect(withOverlayDefaults({ largeTradesGear: { staticPx: Infinity } } as never).largeTradesGear.staticPx).toBe(8);
  });

  it('keeps zero for threshold / count gears (zero is a meaningful value)', () => {
    const filled = withOverlayDefaults({
      cobGear: { minBlockSize: 0, dedupEpsilonTicks: 0 },
      largeTradesGear: { minPrintSize: 0 },
      stackPullGear: { lookbackMin: 0, maxMarks: 0 },
    } as never);
    expect(filled.cobGear.minBlockSize).toBe(0);
    expect(filled.cobGear.dedupEpsilonTicks).toBe(0);
    expect(filled.largeTradesGear.minPrintSize).toBe(0);
    expect(filled.stackPullGear.lookbackMin).toBe(0);
    expect(filled.stackPullGear.maxMarks).toBe(0);
  });

  it('keeps valid supplied values (does not clobber good input)', () => {
    const filled = withOverlayDefaults({
      largeTradesGear: { sizeMode: 'static', staticPx: 12 },
      stackPullGear: { lookbackMin: 5 },
    } as never);
    expect(filled.largeTradesGear.sizeMode).toBe('static');
    expect(filled.largeTradesGear.staticPx).toBe(12);
    expect(filled.stackPullGear.lookbackMin).toBe(5);
  });
});
