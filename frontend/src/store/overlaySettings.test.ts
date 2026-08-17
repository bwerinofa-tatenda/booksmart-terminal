import { beforeEach, describe, expect, it } from 'vitest';
import {
  migrateOverlaySettings,
  OVERLAY_DEFAULTS,
  OVERLAY_DEFAULTS_REV,
  useOverlaySettingsStore,
  withOverlayDefaults,
} from './overlaySettings';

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
    // cob/lqm default OFF per operator order 2026-07-18 (not everything-on).
    expect([s.kl, s.cob, s.lt, s.lqm, s.gex, s.sess]).toEqual([true, false, true, false, true, true]);
    expect(s.pins).toBe(false); // mockup: pins OFF
    expect(s.keyLevelsGear.density).toBe('clustered');
    expect(s.cobGear).toEqual({ minBlockSize: 0, dedupEpsilonTicks: 3 });
    expect(s.largeTradesGear.sizeMode).toBe('relative'); // D10 default
    expect(s.stackPullGear).toEqual({ lookbackMin: 30, maxMarks: 50, atKeyLevelOnly: false, minSize: 0 });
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

  it('accepts the new 30M / 1H vpLookback values, coercing junk to SESSION (round-4 FIX 5)', () => {
    // withOverlayDefaults is the persistence/settings-sync coercion path, so a
    // persisted 30M/1H must survive a reload; an unknown value falls back to SESSION.
    expect(withOverlayDefaults({ keyLevelsGear: { vpLookback: '30M' } } as never).keyLevelsGear.vpLookback).toBe('30M');
    expect(withOverlayDefaults({ keyLevelsGear: { vpLookback: '1H' } } as never).keyLevelsGear.vpLookback).toBe('1H');
    expect(withOverlayDefaults({ keyLevelsGear: { vpLookback: 'BOGUS' } } as never).keyLevelsGear.vpLookback).toBe('SESSION');
  });
});

describe('overlaySettings re-base (defaultsRev)', () => {
  it('re-bases cob/lqm to the new defaults when defaultsRev is absent (stale localStorage/server blob)', () => {
    const stale = withOverlayDefaults({ cob: true, lqm: true }); // no defaultsRev
    expect(stale.cob).toBe(false);
    expect(stale.lqm).toBe(false);
    expect(stale.defaultsRev).toBe(OVERLAY_DEFAULTS_REV);
  });

  it('honors stored cob/lqm when defaultsRev is current', () => {
    const fresh = withOverlayDefaults({ defaultsRev: OVERLAY_DEFAULTS_REV, cob: true, lqm: true });
    expect(fresh.cob).toBe(true);
    expect(fresh.lqm).toBe(true);
  });

  it('migrateOverlaySettings maps every product through withOverlayDefaults', () => {
    const migrated = migrateOverlaySettings({
      byProduct: {
        gc: { cob: true, lqm: true }, // stale (no defaultsRev) → forced false
        es: { defaultsRev: OVERLAY_DEFAULTS_REV, cob: true }, // current → honored
        nq: {},
      },
    });
    expect(migrated.byProduct.gc.cob).toBe(false);
    expect(migrated.byProduct.gc.lqm).toBe(false);
    expect(migrated.byProduct.es.cob).toBe(true);
    expect(migrated.byProduct.nq).toEqual(OVERLAY_DEFAULTS);
    // a non-object / missing byProduct → fresh defaults
    expect(migrateOverlaySettings('junk').byProduct.gc).toEqual(OVERLAY_DEFAULTS);
  });
});

describe('stackPullGear.minSize (P1 threshold knob)', () => {
  it('defaults 0, coerces junk / negatives to 0, and keeps a valid value', () => {
    expect(OVERLAY_DEFAULTS.stackPullGear.minSize).toBe(0);
    expect(withOverlayDefaults({}).stackPullGear.minSize).toBe(0);
    expect(withOverlayDefaults({ stackPullGear: { minSize: NaN } } as never).stackPullGear.minSize).toBe(0);
    expect(withOverlayDefaults({ stackPullGear: { minSize: -5 } } as never).stackPullGear.minSize).toBe(0);
    expect(withOverlayDefaults({ stackPullGear: { minSize: 400 } } as never).stackPullGear.minSize).toBe(400);
  });
});

describe('keyLevelsGear.history (session-history layer, 2026-07-19)', () => {
  it('defaults structural_liq (2026-07-20), passes valid modes, and coerces junk to the default', () => {
    expect(OVERLAY_DEFAULTS.keyLevelsGear.history).toBe('structural_liq');
    expect(withOverlayDefaults({}).keyLevelsGear.history).toBe('structural_liq');
    expect(withOverlayDefaults({ keyLevelsGear: { history: 'off' } as never }).keyLevelsGear.history).toBe('off');
    expect(withOverlayDefaults({ keyLevelsGear: { history: 'junk' } as never }).keyLevelsGear.history).toBe(
      'structural_liq',
    );
  });
});

describe('keyLevelsGear VP/DP band toggles (VD10, VD11, C3)', () => {
  it('defaults the band ON and both greyscales OFF', () => {
    // VD10: this is the requested feature, so defaulting it off ships it invisible. It is
    // a gear sub-toggle like showLiquidity, not a new master toggle.
    const g = OVERLAY_DEFAULTS.keyLevelsGear;
    expect([g.vpProfileBand, g.vpGrey, g.vpDeltaGrey]).toEqual([true, false, false]);
    expect(withOverlayDefaults({}).keyLevelsGear.vpProfileBand).toBe(true);
  });

  it('coerces a non-boolean to the default rather than letting it reach the draw pass', () => {
    const kl = (p: unknown) => withOverlayDefaults({ keyLevelsGear: p } as never).keyLevelsGear;
    expect(kl({ vpProfileBand: 'yes' }).vpProfileBand).toBe(true);
    expect(kl({ vpGrey: 'yes' }).vpGrey).toBe(false);
    expect(kl({ vpDeltaGrey: 1 }).vpDeltaGrey).toBe(false);
    expect(kl({ vpProfileBand: false }).vpProfileBand).toBe(false);
  });

  it('holds the two greyscales independently, which is the whole of C3', () => {
    // C3 asks for the volume and delta palettes to be set separately. One shared field
    // reads identically at the defaults and only diverges here, so this is the assertion
    // that pins it.
    const kl = withOverlayDefaults({ keyLevelsGear: { vpGrey: true } as never }).keyLevelsGear;
    expect(kl.vpGrey).toBe(true);
    expect(kl.vpDeltaGrey).toBe(false);

    const kl2 = withOverlayDefaults({ keyLevelsGear: { vpDeltaGrey: true } as never }).keyLevelsGear;
    expect(kl2.vpGrey).toBe(false);
    expect(kl2.vpDeltaGrey).toBe(true);
  });

  it('a stale persisted blob picks the new default up instead of being re-based away', () => {
    // The three fields follow the `history?` / `minSize?` precedent: optional on the gear
    // and defaulted by a literal, so NO store version bump and no `defaultsRev` change.
    // The re-base rule at `withOverlayDefaults` only ignores stored `cob`/`lqm`, so a blob
    // from before this feature must still come back with the band on; a field that got
    // swept into the re-base would ship the feature off to every existing user.
    const stale = withOverlayDefaults({ kl: true } as never);
    delete (stale as { defaultsRev?: number }).defaultsRev;
    delete (stale.keyLevelsGear as { vpProfileBand?: boolean }).vpProfileBand;
    delete (stale.keyLevelsGear as { vpGrey?: boolean }).vpGrey;
    delete (stale.keyLevelsGear as { vpDeltaGrey?: boolean }).vpDeltaGrey;

    const healed = withOverlayDefaults(stale);
    expect(healed.keyLevelsGear.vpProfileBand).toBe(true);
    expect(healed.keyLevelsGear.vpGrey).toBe(false);
    expect(healed.keyLevelsGear.vpDeltaGrey).toBe(false);
  });
});
