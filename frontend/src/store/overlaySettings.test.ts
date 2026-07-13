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
});
