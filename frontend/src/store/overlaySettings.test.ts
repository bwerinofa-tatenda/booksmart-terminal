import { beforeEach, describe, expect, it, vi } from 'vitest';
import { defaultOverlayFlags } from '../features/chart/engine/types';
import {
  migrateOverlaySettings,
  OVERLAY_DEFAULTS,
  OVERLAY_DEFAULTS_REV,
  OVERLAY_SCHEMA_REV,
  OVERLAY_STORE_VERSION,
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
    // lqm defaults OFF per operator order 2026-07-18; cob defaults ON per D459,
    // because the ruled resting column reads levels.cob and nothing else.
    expect([s.kl, s.cob, s.lt, s.lqm, s.gex, s.sess]).toEqual([true, true, true, false, true, true]);
    expect(s.pins).toBe(false); // mockup: pins OFF
    expect(s.cobGear).toEqual({ minBlockSize: 0, dedupEpsilonTicks: 3 });
    expect(s.largeTradesGear.sizeMode).toBe('relative'); // D10 default
    expect(s.stackPullGear).toEqual({ lookbackMin: 30, maxMarks: 50, atKeyLevelOnly: false, minSize: 0 });
    expect(s.gexGear).toEqual({ dte: 'follow', showZeroGamma: true, labelWalls: true, labelZeroGamma: true });
  });

  it('defaults the volume bars ON, because shipping the requested feature invisible is shipping nothing', () => {
    // Same reasoning as `vpProfileBand`. It costs no subscription — the volume is
    // already on every bar the chart holds — so the only argument for OFF would be
    // occlusion, and the band is a slice of the plot drawn translucent.
    const s = useOverlaySettingsStore.getState().get('gc');
    expect(s.vol).toBe(true);
    expect(s.volumeGear).toEqual({ colorMode: 'delta' });
  });

  it('allowlists the colour mode, so a junk server blob cannot reach the draw pass', () => {
    expect(withOverlayDefaults({ volumeGear: { colorMode: 'rainbow' as never } }).volumeGear.colorMode).toBe('delta');
    expect(withOverlayDefaults({ volumeGear: { colorMode: 'return' } }).volumeGear.colorMode).toBe('return');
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
    expect(g.minPrintSize).toBe(0); // untouched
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
      keyLevelsGear: { vpLookback: 'junk' },
      largeTradesGear: { sizeMode: 42, staticPx: 'big' },
      stackPullGear: { lookbackMin: NaN, maxMarks: null },
      gexGear: { dte: 'nope' },
    } as never);
    expect(filled.pins).toBe(false); // non-boolean → default
    expect(filled.keyLevelsGear.vpLookback).toBe('SESSION'); // junk enum → default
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
  it('defaults cob ON, so the ruled resting column is fed on a chart nobody has configured', () => {
    // drawRestingBand returns early on !ov.cob and reads levels.cob alone, so a
    // default-off cob rules the 90px column and leaves it permanently empty (D459).
    expect(OVERLAY_DEFAULTS.cob).toBe(true);
  });

  it('defaultOverlayFlags mirrors OVERLAY_DEFAULTS for every master toggle', () => {
    // Two default sites, and types.ts calls itself the mirror. Flipping one
    // alone leaves the pre-store paint disagreeing with the configured chart.
    const d = OVERLAY_DEFAULTS;
    expect(defaultOverlayFlags()).toEqual({
      kl: d.kl, cob: d.cob, lt: d.lt, gex: d.gex, sess: d.sess, pins: d.pins, lqm: d.lqm, vol: d.vol,
      news: d.news,
    });
  });

  it('defaults the news master ON, in the store and in the pre-store flags', () => {
    // News has its own row and draws without the pins master, so shipping it off
    // ships the marks invisible.
    expect(OVERLAY_DEFAULTS.news).toBe(true);
    expect(defaultOverlayFlags().news).toBe(true);
  });

  it('re-bases cob/lqm to the new defaults when defaultsRev is absent (stale localStorage/server blob)', () => {
    // Both stored values are the opposite of the current default, so honoring
    // them and re-basing them give different answers.
    const stale = withOverlayDefaults({ cob: false, lqm: true }); // no defaultsRev
    expect(stale.cob).toBe(true);
    expect(stale.lqm).toBe(false);
    expect(stale.defaultsRev).toBe(OVERLAY_DEFAULTS_REV);
  });

  it('honors stored cob/lqm when defaultsRev is current', () => {
    const fresh = withOverlayDefaults({ defaultsRev: OVERLAY_DEFAULTS_REV, cob: false, lqm: true });
    expect(fresh.cob).toBe(false);
    expect(fresh.lqm).toBe(true);
  });

  it('is NOT swept into the re-base: a stored vol of false outlives a defaults bump', () => {
    // Same rule as vpProfileBand and the label toggles, and it needs its own arm
    // because vol is a MASTER toggle sitting in the same literal as cob and lqm,
    // where sweeping it in is one word. The band is default-ON, so honoring the
    // stored value and re-basing it give different answers; swept in, a trader who
    // turned the band off gets it back at the next bump.
    const stale = withOverlayDefaults({ vol: false, cob: false } as never); // no defaultsRev
    expect(stale.vol).toBe(false);
    expect(stale.cob).toBe(true); // the re-base still fires on the flag it owns
  });

  it('fills bias with false on a gear that predates it, without touching the stored cob', () => {
    // The whole reason a new default-OFF key needs no OVERLAY_DEFAULTS_REV bump: the spread
    // supplies it, and the stored cob survives. A bump would re-base cob here and fail line 2.
    const legacy = withOverlayDefaults({
      defaultsRev: OVERLAY_DEFAULTS_REV,
      cob: false,
      pinsGear: { absorption: true, sweeps: true, reactions: true, signals: false, sizeMode: 'static' },
    } as never);
    expect(legacy.pinsGear.bias).toBe(false);
    expect(legacy.cob).toBe(false);
    expect(legacy.pinsGear.sizeMode).toBe('static'); // the rest of the stored gear is untouched
  });

  it('fills news with TRUE on a blob that predates the row, without re-basing', () => {
    // A top-level field with no stored value takes its default, and the stored cob
    // beside it is honoured: the fill is per-key and re-bases nothing.
    const legacy = withOverlayDefaults({
      defaultsRev: OVERLAY_DEFAULTS_REV,
      cob: false,
      pinsGear: { absorption: true, sweeps: true, reactions: true, signals: false, bias: true, sizeMode: 'static' },
    } as never);
    expect(legacy.news).toBe(true);
    expect(legacy.cob).toBe(false);
    expect(legacy.pinsGear.bias).toBe(true); // the rest of the stored gear is untouched
  });

  it('carries a stored pinsGear.news of false over as the opt-out', () => {
    // The switch lived in the pins gear before it had a row. An untick there is the
    // trader having turned news off, and it has to survive the move.
    const stored = withOverlayDefaults({
      defaultsRev: OVERLAY_DEFAULTS_REV,
      pinsGear: { absorption: true, sweeps: true, reactions: true, signals: true, bias: false, news: false, sizeMode: 'relative' },
    } as never);
    expect(stored.news).toBe(false);
  });

  it('lets a stored top-level news win over the old gear key', () => {
    // The row is the switch now. A blob carrying both took its top-level value from
    // the row, so the old key must not undo it.
    const both = withOverlayDefaults({
      defaultsRev: OVERLAY_DEFAULTS_REV,
      news: true,
      pinsGear: { absorption: true, sweeps: true, reactions: true, signals: true, bias: false, news: false, sizeMode: 'relative' },
    } as never);
    expect(both.news).toBe(true);
  });

  it('drops a stored signals key from the pins gear and keeps the rest of it', () => {
    const stored = withOverlayDefaults({
      defaultsRev: OVERLAY_DEFAULTS_REV,
      pinsGear: { absorption: false, sweeps: true, reactions: true, signals: true, bias: true, sizeMode: 'static' },
    } as never);
    expect(Object.keys(stored.pinsGear)).not.toContain('signals');
    expect(stored.pinsGear.absorption).toBe(false);
    expect(stored.pinsGear.sizeMode).toBe('static');
  });

  it('drops a stored bias key from the pins gear', () => {
    const stored = withOverlayDefaults({
      defaultsRev: OVERLAY_DEFAULTS_REV,
      pinsGear: { absorption: true, sweeps: false, reactions: true, bias: true, sizeMode: 'relative' },
    } as never);
    expect(Object.keys(stored.pinsGear)).not.toContain('bias');
    expect(stored.pinsGear.sweeps).toBe(false);
  });

  it('keeps a stored lqm from rev 2 onward while still re-basing cob (per-flag re-base floor)', () => {
    // lqm was re-based once, at rev 2. A later bump is about cob, so it must not
    // silently switch off stack/pull markers the operator turned on.
    const revTwo = withOverlayDefaults({ defaultsRev: 2, cob: false, lqm: true });
    expect(revTwo.cob).toBe(true);
    expect(revTwo.lqm).toBe(true);
  });

  it('migrateOverlaySettings maps every product through withOverlayDefaults', () => {
    const migrated = migrateOverlaySettings({
      byProduct: {
        gc: { cob: false, lqm: true }, // stale (no defaultsRev) → re-based
        es: { defaultsRev: OVERLAY_DEFAULTS_REV, cob: false }, // current → honored
        nq: {},
      },
    });
    expect(migrated.byProduct.gc.cob).toBe(true);
    expect(migrated.byProduct.gc.lqm).toBe(false);
    expect(migrated.byProduct.es.cob).toBe(false);
    expect(migrated.byProduct.nq).toEqual(OVERLAY_DEFAULTS);
    // a non-object / missing byProduct → fresh defaults
    expect(migrateOverlaySettings('junk').byProduct.gc).toEqual(OVERLAY_DEFAULTS);
  });
});

/**
 * The re-base above is reachable only through persist's `migrate`, and zustand runs
 * that ONLY when the stored version differs from the configured one. Two counters
 * therefore have to move together, and D459 moved one: `OVERLAY_DEFAULTS_REV` went to
 * 3 while the store version stayed 2, so every browser that already holds a blob kept
 * its stored `cob: false` and the resting column stayed blank for exactly the person
 * who reported it. These arms rehydrate the real store from a seeded blob, which is
 * the only thing that tells the two counters apart; asserting the constants against
 * each other would be a tautology that passes on the broken build.
 */
describe('overlaySettings persistence reachability (D461)', () => {
  const KEY = 'bs.overlaySettings.v1';
  const seed = (version: number, gc: Record<string, unknown>): void => {
    localStorage.setItem(KEY, JSON.stringify({ version, state: { byProduct: { gc } } }));
  };
  const rehydrate = async (): Promise<ReturnType<typeof withOverlayDefaults>> => {
    vi.resetModules();
    const fresh = await import('./overlaySettings');
    await fresh.useOverlaySettingsStore.persist.rehydrate();
    return fresh.useOverlaySettingsStore.getState().get('gc');
  };

  it('re-bases the version-2 blob every existing browser is actually holding', async () => {
    // The literal 2 on purpose, not `OVERLAY_STORE_VERSION - 1`: relative arithmetic
    // moves with the mutant and would pass on the broken build it exists to catch.
    seed(2, { ...OVERLAY_DEFAULTS, cob: false, lqm: true, defaultsRev: 2 });
    const gc = await rehydrate();
    expect(gc.cob).toBe(true); // re-based by the defaults bump
    expect(gc.lqm).toBe(true); // kept: rev 2 is at the lqm floor
    expect(gc.defaultsRev).toBe(OVERLAY_DEFAULTS_REV);
  });

  it('migrates without re-basing when the blob is old but its defaultsRev is current', async () => {
    // The version bump makes the migration RUN for everyone, so this is the arm that
    // says running it is safe: an opt-out at the current defaultsRev survives it.
    // Seeded at 2 so the migration genuinely fires; seeding at the current version
    // would skip it and assert nothing (the shallow merge would install the blob).
    seed(2, { ...OVERLAY_DEFAULTS, cob: false, defaultsRev: OVERLAY_DEFAULTS_REV });
    const gc = await rehydrate();
    expect(gc.cob).toBe(false);
  });

  it('moves the store version with every defaults bump, or the re-base is unreachable', () => {
    // Derived rather than hand-kept: one counter cannot drift from itself.
    expect(OVERLAY_STORE_VERSION).toBe(OVERLAY_DEFAULTS_REV + OVERLAY_SCHEMA_REV);
  });

  /**
   * The mirror of D461, and the arm that tells the two reasons to bump apart. A new
   * FIELD needs the migration to run, because zustand's merge is shallow and a stored
   * `byProduct` replaces the default one whole, so a field absent from the blob
   * rehydrates `undefined` rather than its default. A new field must NOT re-base,
   * though, and re-basing is what bumping `OVERLAY_DEFAULTS_REV` does. Seeded at
   * version 3 with `cob` opted out and no `vol` at all: it fails on the build that
   * bumps nothing (`vol` undefined) AND on the build that bumps the defaults rev
   * (`cob` forced back on), which is the whole reason the two counters had to split.
   */
  it('delivers a newly added field to a blob that predates it, without re-basing', async () => {
    // `vol: undefined` rather than a delete: `seed` stringifies, and JSON drops an
    // undefined value, so the key is genuinely absent from the stored blob. Spelling
    // it out keeps the omission visible — a `vol` that survived here would make the
    // first assertion pass for the wrong reason.
    seed(3, { ...OVERLAY_DEFAULTS, cob: false, defaultsRev: 3, vol: undefined });
    const gc = await rehydrate();
    expect(gc.vol).toBe(OVERLAY_DEFAULTS.vol);
    expect(gc.cob).toBe(false); // an opt-out at the current defaultsRev survives
  });

  it('delivers the news master to the version-4 blob a browser holds today', async () => {
    // The literal 4, for the reason the literal 2 is used above. `news: undefined`
    // keeps the key out of the stored blob once the defaults carry it.
    seed(4, { ...OVERLAY_DEFAULTS, cob: false, defaultsRev: 3, news: undefined });
    const gc = await rehydrate();
    expect(gc.news).toBe(true);
    expect(gc.cob).toBe(false); // delivered by the schema counter, so nothing is re-based
  });
});

/**
 * Six per-category label toggles, operator 2026-08-28: *"add to this a setting in the
 * overlay settings for switching on/off certain labels"*. They live on the two existing
 * gears rather than a seventh, so `composeGex` needs no new parameter, and they are new
 * gear FIELDS, so they follow the `history` / `minSize` precedent: filled by the gear
 * spread, no `defaultsRev` change and no store version bump.
 */
describe('label-column toggles (DE-42)', () => {
  it('defaults the five surviving label toggles ON', () => {
    const kl = OVERLAY_DEFAULTS.keyLevelsGear;
    expect([kl.labelStructural, kl.labelResting, kl.labelNaked]).toEqual([true, true, true]);
    expect([OVERLAY_DEFAULTS.gexGear.labelWalls, OVERLAY_DEFAULTS.gexGear.labelZeroGamma]).toEqual([true, true]);
  });

  it('fills all five from defaults for a gear persisted before they existed', () => {
    const kl = withOverlayDefaults({ keyLevelsGear: { showStructural: true } } as never).keyLevelsGear;
    expect(kl.labelStructural).toBe(true);
    expect(kl.labelNaked).toBe(true);
    expect(withOverlayDefaults({ gexGear: { dte: 'all' } } as never).gexGear.labelWalls).toBe(true);
  });

  it('keeps a stored choice and coerces a non-boolean back to the default', () => {
    const kl = (p: unknown) => withOverlayDefaults({ keyLevelsGear: p } as never).keyLevelsGear;
    expect(kl({ labelStructural: false }).labelStructural).toBe(false);
    expect(kl({ labelResting: 'yes' }).labelResting).toBe(true);
    expect(kl({ labelNaked: 0 }).labelNaked).toBe(true);
    const gx = (p: unknown) => withOverlayDefaults({ gexGear: p } as never).gexGear;
    expect(gx({ labelWalls: false }).labelWalls).toBe(false);
    expect(gx({ labelZeroGamma: 'no' }).labelZeroGamma).toBe(true);
  });

  it('is NOT swept into the defaultsRev re-base', () => {
    // Same reason `vpProfileBand` is not: the re-base exists to strip retired cob/lqm
    // state, and a new field swept into it would ship a stored choice back to default
    // on every bump. A stale blob still picks the new fields up from the spread.
    const stale = withOverlayDefaults({ keyLevelsGear: { labelStructural: false } } as never);
    delete (stale as { defaultsRev?: number }).defaultsRev;
    expect(withOverlayDefaults(stale).keyLevelsGear.labelStructural).toBe(false);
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

describe('keyLevelsGear VP/DP band toggles (VD10, R8)', () => {
  it('defaults the band ON and the name tags ON', () => {
    // VD10: this is the requested feature, so defaulting it off ships it invisible. It is
    // a gear sub-toggle like showStructural, not a new master toggle. R8's tag toggle
    // defaults on for the same reason, and it is the only one of the two that has changed
    // meaning: C3's `vpGrey` and `vpDeltaGrey` were here and are gone with ruling 8.
    const g = OVERLAY_DEFAULTS.keyLevelsGear;
    expect([g.vpProfileBand, g.vpTags]).toEqual([true, true]);
    expect(withOverlayDefaults({}).keyLevelsGear.vpProfileBand).toBe(true);
  });

  it('coerces a non-boolean to the default rather than letting it reach the draw pass', () => {
    const kl = (p: unknown) => withOverlayDefaults({ keyLevelsGear: p } as never).keyLevelsGear;
    expect(kl({ vpProfileBand: 'yes' }).vpProfileBand).toBe(true);
    expect(kl({ vpTags: 'yes' }).vpTags).toBe(true);
    expect(kl({ vpTags: 0 }).vpTags).toBe(true);
    expect(kl({ vpProfileBand: false }).vpProfileBand).toBe(false);
    expect(kl({ vpTags: false }).vpTags).toBe(false);
  });

  it('drops a retired greyscale field rather than carrying it in the stored gear', () => {
    // Every existing user has one or both of these in local storage, and there is no
    // migration for them. There does not need to be: the coercer rebuilds the gear field
    // by field from a literal set, so an unlisted key is gone on the first read. This is
    // the assertion that keeps that true if the rebuild is ever turned into a spread.
    const kl = withOverlayDefaults({
      keyLevelsGear: { vpGrey: true, vpDeltaGrey: true } as never,
    }).keyLevelsGear as unknown as Record<string, unknown>;
    expect(kl.vpGrey).toBeUndefined();
    expect(kl.vpDeltaGrey).toBeUndefined();
    expect(kl.vpTags).toBe(true);
  });

  it('drops the two retired liquidity-zone fields from a persisted gear (DE-42)', () => {
    // Same route as the greyscale fields above: `withOverlayDefaults` rebuilds the gear
    // field by field, so a blob carrying either key comes back without it and no store
    // version bump is needed to retire them.
    const kl = withOverlayDefaults({
      keyLevelsGear: { showLiquidity: true, labelLiquidity: true } as never,
    }).keyLevelsGear as unknown as Record<string, unknown>;
    expect(kl.showLiquidity).toBeUndefined();
    expect(kl.labelLiquidity).toBeUndefined();
    expect(kl.showStructural).toBe(true); // the neighbouring switch is untouched
  });

  it('a stale persisted blob picks the new default up instead of being re-based away', () => {
    // Both fields follow the `history?` / `minSize?` precedent: optional on the gear and
    // defaulted by a literal, so NO store version bump and no `defaultsRev` change. The
    // re-base rule at `withOverlayDefaults` only ignores stored `cob`/`lqm`, so a blob
    // from before this feature must still come back with the band on; a field that got
    // swept into the re-base would ship the feature off to every existing user.
    const stale = withOverlayDefaults({ kl: true } as never);
    delete (stale as { defaultsRev?: number }).defaultsRev;
    delete (stale.keyLevelsGear as { vpProfileBand?: boolean }).vpProfileBand;
    delete (stale.keyLevelsGear as { vpTags?: boolean }).vpTags;

    const healed = withOverlayDefaults(stale);
    expect(healed.keyLevelsGear.vpProfileBand).toBe(true);
    expect(healed.keyLevelsGear.vpTags).toBe(true);
  });
});

describe('largeTradesGear (follow-through star removed 2026-09-04)', () => {
  it('drops the retired ftBadges field from a persisted gear', () => {
    // `largeTradesGear` is its own rebuild block, so the greyscale and DE-42 arms above
    // prove nothing about it. Every user who ever opened the overlay popover has
    // `ftBadges` in local storage, and the star it controlled went with no migration and
    // no `defaultsRev` bump. This is what makes that safe: the coercer rebuilds the gear
    // from a literal set, so an unlisted key is gone on the first read.
    const lt = withOverlayDefaults({
      largeTradesGear: { ftBadges: true } as never,
    }).largeTradesGear as unknown as Record<string, unknown>;
    expect(lt.ftBadges).toBeUndefined();
    expect(lt.sizeMode).toBe('relative'); // the neighbouring field is untouched
  });
});
