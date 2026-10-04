import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { ProductId } from '../products/registry';
import { isObject } from '../lib/guard';

/**
 * Per-product chart-overlay settings (D9–D12). Keyed `{gc,es,nq}` via the persist
 * middleware (store name `bs.overlaySettings.v1`). P4b introduces the slice + the
 * OverlayPopover editors; the chart's overlay draw pass reads the SAME slice.
 *
 * Shape = 7 master toggles (mockup `#ovPop` rows, order verbatim) + one gear
 * object per overlay (the §5 P4b "per-gear inventory" pin). Defaults reproduce the
 * mockup checkbox states (pins OFF) and the pinned gear defaults.
 */

export type SizeMode = 'relative' | 'static';
/** GEX DTE scope — `follow` tracks the header DTE (§1 D9); the rest override it. */
export type GexDte = 'follow' | 'all' | '0dte' | '1dte' | 'weekly' | 'monthly';
/** Volume-profile lookback (round-3 FIX 4, extended round-4 FIX 5). SESSION = the
 *  backend tracker snapshot + live accumulation (unchanged, byte-identical); the rest
 *  recompute the profile CLIENT-SIDE from the loaded minute bars over the window
 *  (VISIBLE = the visible span). Fixed windows anchor to the NEWEST loaded bar, so a
 *  gear change re-derives even with the market closed (round-4 FIX 5). */
export type VpLookback = 'SESSION' | '30M' | '1H' | '4H' | '8H' | '24H' | '72H' | 'VISIBLE';

/** Per-session history layer (2026-07-19): completed sessions render bounded level
 *  segments (S-H/L + POC/VAH/VAL + PDH/PDL-in-effect; `structural_liq` adds dead-zone
 *  liquidity lifespans). Default `structural_liq` (operator 2026-07-20 "switch it on"). */
export type HistoryMode = 'off' | 'structural' | 'structural_liq';

/** What fills a volume bar (operator 2026-09-21). `delta` is `bidVolume -
 *  askVolume`, which on this wire is BUY minus SELL (D578); `return` repeats the
 *  candle's own `close >= open`. */
export type VolumeColorMode = 'delta' | 'return';

export interface KeyLevelsGear {
  showStructural: boolean;
  /** volume-profile lookback (POC/VAH/VAL source window). */
  vpLookback: VpLookback;
  /** per-session history layer; optional — pre-existing persisted gears lack it
   *  (→ the `structural_liq` default). */
  history?: HistoryMode;
  /** VD10: draw the volume + delta profile band. Defaults ON, because it is the
   *  requested feature and defaulting it off ships it invisible. A gear sub-toggle like
   *  `showStructural`, not a new master toggle. Optional, same reason as `history`. */
  vpProfileBand?: boolean;
  /** R8: draw POC, VAH and VAL as name tags inside the band. Defaults ON and is optional
   *  for the same reason `vpProfileBand` is. C3's two greyscale switches used to sit here
   *  and both are gone: `vpDeltaGrey` because operator ruling 8 of 2026-08-18 removed it,
   *  and `vpGrey` because ruling 2 made grey the volume profile's only appearance, which
   *  leaves that switch with the arrangement ruling 2 replaced as its other state. */
  vpTags?: boolean;
  /** DE-42 label-column toggles. These gate the GUTTER CHIP only; the line keeps
   *  drawing, which is what separates them from `showStructural`.
   *  Required rather than optional: `withOverlayDefaults` fills them by gear spread for
   *  every persisted or server blob, so no read site needs a local default to drift. */
  labelStructural: boolean;
  /** The ` +RESTING` suffix a merged COB block adds to the level it merged into. */
  labelResting: boolean;
  /** The ` · NAKED` suffix. */
  labelNaked: boolean;
}
export interface CobGear {
  minBlockSize: number;
  dedupEpsilonTicks: number;
}
export interface LargeTradesGear {
  minPrintSize: number;
  sizeMode: SizeMode;
  staticPx: number;
}
export interface StackPullGear {
  lookbackMin: number;
  maxMarks: number;
  atKeyLevelOnly: boolean;
  /** drop events with `abs(volumeDelta)` below this before the cap (0 = off);
   *  optional — pre-existing persisted gears lack it (→ the `0` default). */
  minSize?: number;
}
export interface GexGear {
  dte: GexDte;
  showZeroGamma: boolean;
  /** DE-42, chip only. Distinct from `showZeroGamma`, which removes the level.
   *  Covers the top-5 field strikes as well: one gutter family, six toggles. */
  labelWalls: boolean;
  labelZeroGamma: boolean;
}
/** Per-session shading toggles, keyed by the HELLO session names. */
export interface SessionsGear {
  SYDNEY: boolean;
  ASIA: boolean;
  LONDON: boolean;
  NEW_YORK: boolean;
}
export interface VolumeGear {
  colorMode: VolumeColorMode;
}
export interface PinsGear {
  absorption: boolean;
  sweeps: boolean;
  reactions: boolean;
  signals: boolean;
  /** P7 bias marks, on the chart and in the signal list. One switch for both, so a trader
   *  can never be shown bias on one surface and not the other (§4.5). */
  bias: boolean;
  sizeMode: SizeMode;
}

export interface ProductOverlaySettings {
  // master toggles (mockup #ovPop order: kl, cob, lt, lqm, gex, sess, pins)
  kl: boolean;
  cob: boolean;
  lt: boolean;
  lqm: boolean;
  gex: boolean;
  sess: boolean;
  pins: boolean;
  vol: boolean;
  /** News marks in the time-axis band. Its own master, so they draw with `pins` off. */
  news: boolean;
  /** re-base marker: bumped when the default-on set changes so stale persisted
   *  cob/lqm can be forced to the new defaults (operator order 2026-07-18). */
  defaultsRev: number;
  // per-overlay gears
  keyLevelsGear: KeyLevelsGear;
  cobGear: CobGear;
  largeTradesGear: LargeTradesGear;
  stackPullGear: StackPullGear;
  gexGear: GexGear;
  sessionsGear: SessionsGear;
  pinsGear: PinsGear;
  volumeGear: VolumeGear;
}

/** The gear-object keys (used by the popover's typed `setGear`). */
export type GearKey =
  | 'keyLevelsGear'
  | 'cobGear'
  | 'largeTradesGear'
  | 'stackPullGear'
  | 'gexGear'
  | 'sessionsGear'
  | 'pinsGear'
  | 'volumeGear';

/** Current default-on set revision (bumped 2026-08-28: cob default ON, D459). */
export const OVERLAY_DEFAULTS_REV = 3;

/** Revision that re-based `lqm`; a later bump must not disturb a stored one. */
const LQM_REBASE_REV = 2;

/** Bumped when a FIELD is added to `ProductOverlaySettings` (1: `vol` + `volumeGear`,
 *  2026-09-21; 2: `news`). Separate from `OVERLAY_DEFAULTS_REV` because the two bumps do
 *  different work: this one only has to make `migrate` run, while that one also
 *  re-bases `cob`/`lqm` and would undo an opt-out nobody asked to undo. */
export const OVERLAY_SCHEMA_REV = 2;

/** persist store version. Derived from both counters, because zustand runs `migrate`
 *  only on a version mismatch: a defaults bump that leaves this behind re-bases
 *  nothing (D461), and a new field that leaves it behind rehydrates as `undefined`,
 *  since the merge is shallow and a stored `byProduct` replaces the default one
 *  whole. A sum moves on either, and neither counter can drift from itself. */
export const OVERLAY_STORE_VERSION = OVERLAY_DEFAULTS_REV + OVERLAY_SCHEMA_REV;

export const OVERLAY_DEFAULTS: ProductOverlaySettings = {
  kl: true,
  cob: true,
  lt: true,
  lqm: false,
  gex: true,
  sess: true,
  pins: false,
  // ON, on the `vpProfileBand` precedent: it is the requested feature, and shipping
  // it off ships it invisible. It subscribes nothing — the volume is already on
  // every bar the chart holds — so occlusion is the only cost, and the band is a
  // slice of the plot drawn translucent.
  vol: true,
  // ON for the reason `vol` is: a trader who never opens this menu would otherwise
  // never see a release on the chart.
  news: true,
  defaultsRev: OVERLAY_DEFAULTS_REV,
  keyLevelsGear: { showStructural: true, vpLookback: 'SESSION', history: 'structural_liq', vpProfileBand: true, vpTags: true, labelStructural: true, labelResting: true, labelNaked: true },
  cobGear: { minBlockSize: 0, dedupEpsilonTicks: 3 },
  largeTradesGear: { minPrintSize: 0, sizeMode: 'relative', staticPx: 8 },
  stackPullGear: { lookbackMin: 30, maxMarks: 50, atKeyLevelOnly: false, minSize: 0 },
  gexGear: { dte: 'follow', showZeroGamma: true, labelWalls: true, labelZeroGamma: true },
  sessionsGear: { SYDNEY: true, ASIA: true, LONDON: true, NEW_YORK: true },
  pinsGear: { absorption: true, sweeps: true, reactions: true, signals: true, bias: false, sizeMode: 'relative' },
  // DELTA rather than RETURN: the candle body already says what the return was, so
  // that mode is the redundant one and this is the mode that adds information.
  volumeGear: { colorMode: 'delta' },
};

const SIZE_MODES: readonly SizeMode[] = ['relative', 'static'];
const GEX_DTES: readonly GexDte[] = ['follow', 'all', '0dte', '1dte', 'weekly', 'monthly'];
const VP_LOOKBACKS: readonly VpLookback[] = ['SESSION', '30M', '1H', '4H', '8H', '24H', '72H', 'VISIBLE'];
const HISTORY_MODES: readonly HistoryMode[] = ['off', 'structural', 'structural_liq'];
const VOLUME_COLOR_MODES: readonly VolumeColorMode[] = ['delta', 'return'];

function bool(v: unknown, fallback: boolean): boolean {
  return typeof v === 'boolean' ? v : fallback;
}
/** Finite `>= 0` (threshold / count gears where zero is a meaningful value). */
function nonNeg(v: unknown, fallback: number): number {
  return typeof v === 'number' && Number.isFinite(v) && v >= 0 ? v : fallback;
}
/** Finite `> 0` (a drawable pixel size — zero is not a valid static marker size). */
function positive(v: unknown, fallback: number): number {
  return typeof v === 'number' && Number.isFinite(v) && v > 0 ? v : fallback;
}
function enumOf<T extends string>(v: unknown, allowed: readonly T[], fallback: T): T {
  return allowed.includes(v as T) ? (v as T) : fallback;
}

/**
 * Coerce a (possibly server-supplied, possibly malformed) partial into a valid
 * `ProductOverlaySettings`: every enum is allowlisted and every numeric gear field
 * is domain-validated (finite, plus `>= 0` for thresholds/counts and `> 0` for the
 * drawable static px), falling back to `OVERLAY_DEFAULTS`. This runs on the D17
 * settings-sync server blob, so a junk `sizeMode` or non-numeric gear must not reach
 * the draw pass (`Math.max(1, NaN)` radii → silent no-draw). Mirrors
 * `withChartDefaults`.
 *
 * Re-base rule (2026-07-18): a partial whose `defaultsRev` is not current has its
 * `cob`/`lqm` toggles IGNORED and forced to the current defaults, so stale
 * persisted/server state can't keep a retired default; the output always carries the
 * current `defaultsRev`. `lqm` has its own floor from the rev that re-based it.
 */
export function withOverlayDefaults(partial?: Partial<ProductOverlaySettings>): ProductOverlaySettings {
  if (!partial) return cloneDefaults();
  const d = OVERLAY_DEFAULTS;
  const p = partial as Record<string, unknown> & Partial<ProductOverlaySettings>;
  const revCurrent = p.defaultsRev === OVERLAY_DEFAULTS_REV;
  const lqmRebased = typeof p.defaultsRev === 'number' && p.defaultsRev >= LQM_REBASE_REV;
  const kl = { ...d.keyLevelsGear, ...partial.keyLevelsGear };
  const cob = { ...d.cobGear, ...partial.cobGear };
  const lt = { ...d.largeTradesGear, ...partial.largeTradesGear };
  const sp = { ...d.stackPullGear, ...partial.stackPullGear };
  const gx = { ...d.gexGear, ...partial.gexGear };
  const pn = { ...d.pinsGear, ...partial.pinsGear };
  const vg = { ...d.volumeGear, ...partial.volumeGear };
  return {
    kl: bool(p.kl, d.kl),
    // An outdated `defaultsRev` ignores the stored value. lqm has its own floor,
    // since it was re-based at rev 2 and a later bump must leave a stored one be.
    cob: revCurrent ? bool(p.cob, d.cob) : d.cob,
    lt: bool(p.lt, d.lt),
    lqm: lqmRebased ? bool(p.lqm, d.lqm) : d.lqm,
    gex: bool(p.gex, d.gex),
    sess: bool(p.sess, d.sess),
    pins: bool(p.pins, d.pins),
    // Deliberately outside the `defaultsRev` re-base above, which exists to strip the
    // retired everything-on cob/lqm state. `OVERLAY_SCHEMA_REV` is what makes this
    // reach a stored blob at all; sweeping it into the re-base as well would tie a
    // field addition to an opt-out reset.
    vol: bool(p.vol, d.vol),
    // The switch lived at `pinsGear.news` before it had a row, so a stored untick there
    // is the opt-out this field inherits. The gear rebuild below drops the old key.
    news: bool(p.news, bool((partial.pinsGear as { news?: unknown } | undefined)?.news, d.news)),
    defaultsRev: OVERLAY_DEFAULTS_REV,
    keyLevelsGear: {
      showStructural: bool(kl.showStructural, d.keyLevelsGear.showStructural),
      vpLookback: enumOf(kl.vpLookback, VP_LOOKBACKS, d.keyLevelsGear.vpLookback),
      history: enumOf(kl.history, HISTORY_MODES, 'structural_liq'),
      // Both VP/DP fields are optional on the gear (same reason as `history` and
      // `stackPullGear.minSize`), so each takes a LITERAL fallback to satisfy `bool`'s
      // `fallback: boolean` param. Deliberately NOT in the `defaultsRev` re-base above,
      // which exists to strip the retired everything-on cob/lqm state: a new default-on
      // field swept into it would ship the band OFF to every persisted gear.
      //
      // A persisted gear carrying the retired `vpGrey` or `vpDeltaGrey` needs no migration
      // of its own: this function rebuilds the gear field by field from a literal set, so an
      // unlisted key is dropped wherever it runs. The `?? true` at the two read sites
      // (`compose.ts`, `OverlayPopover.tsx`) is what carried R8's default-on for a user the
      // migration had not yet reached, and it stays as the belt for a server blob.
      vpProfileBand: bool(kl.vpProfileBand, true),
      vpTags: bool(kl.vpTags, true),
      labelStructural: bool(kl.labelStructural, d.keyLevelsGear.labelStructural),
      labelResting: bool(kl.labelResting, d.keyLevelsGear.labelResting),
      labelNaked: bool(kl.labelNaked, d.keyLevelsGear.labelNaked),
    },
    cobGear: {
      minBlockSize: nonNeg(cob.minBlockSize, d.cobGear.minBlockSize),
      dedupEpsilonTicks: nonNeg(cob.dedupEpsilonTicks, d.cobGear.dedupEpsilonTicks),
    },
    largeTradesGear: {
      minPrintSize: nonNeg(lt.minPrintSize, d.largeTradesGear.minPrintSize),
      sizeMode: enumOf(lt.sizeMode, SIZE_MODES, d.largeTradesGear.sizeMode),
      staticPx: positive(lt.staticPx, d.largeTradesGear.staticPx),
    },
    stackPullGear: {
      lookbackMin: nonNeg(sp.lookbackMin, d.stackPullGear.lookbackMin),
      maxMarks: nonNeg(sp.maxMarks, d.stackPullGear.maxMarks),
      atKeyLevelOnly: bool(sp.atKeyLevelOnly, d.stackPullGear.atKeyLevelOnly),
      // `minSize` is optional on the gear (pre-existing persisted gears lack it), so a
      // literal `0` fallback keeps `nonNeg`'s `fallback: number` param satisfied —
      // mirrors the `history` field's literal default above.
      minSize: nonNeg(sp.minSize, 0),
    },
    gexGear: {
      dte: enumOf(gx.dte, GEX_DTES, d.gexGear.dte),
      showZeroGamma: bool(gx.showZeroGamma, d.gexGear.showZeroGamma),
      labelWalls: bool(gx.labelWalls, d.gexGear.labelWalls),
      labelZeroGamma: bool(gx.labelZeroGamma, d.gexGear.labelZeroGamma),
    },
    sessionsGear: {
      SYDNEY: bool(partial.sessionsGear?.SYDNEY, d.sessionsGear.SYDNEY),
      ASIA: bool(partial.sessionsGear?.ASIA, d.sessionsGear.ASIA),
      LONDON: bool(partial.sessionsGear?.LONDON, d.sessionsGear.LONDON),
      NEW_YORK: bool(partial.sessionsGear?.NEW_YORK, d.sessionsGear.NEW_YORK),
    },
    pinsGear: {
      absorption: bool(pn.absorption, d.pinsGear.absorption),
      sweeps: bool(pn.sweeps, d.pinsGear.sweeps),
      reactions: bool(pn.reactions, d.pinsGear.reactions),
      signals: bool(pn.signals, d.pinsGear.signals),
      // What delivers false to a gear persisted before this key is the `pn` spread above, not
      // this fallback, so no OVERLAY_DEFAULTS_REV bump is needed to ship it (D461).
      bias: bool(pn.bias, d.pinsGear.bias),
      sizeMode: enumOf(pn.sizeMode, SIZE_MODES, d.pinsGear.sizeMode),
    },
    volumeGear: {
      colorMode: enumOf(vg.colorMode, VOLUME_COLOR_MODES, d.volumeGear.colorMode),
    },
  };
}

function cloneDefaults(): ProductOverlaySettings {
  return withOverlayDefaults({});
}

export interface OverlaySettingsState {
  byProduct: Record<ProductId, ProductOverlaySettings>;
  get: (product: ProductId) => ProductOverlaySettings;
  /** Patch top-level master toggles. */
  set: (product: ProductId, patch: Partial<ProductOverlaySettings>) => void;
  /** Patch a single gear object (shallow-merge). */
  setGear: <K extends GearKey>(product: ProductId, gear: K, patch: Partial<ProductOverlaySettings[K]>) => void;
}

/**
 * Persist migration (localStorage `bs.overlaySettings.v1`, store version
 * `OVERLAY_STORE_VERSION`): map every persisted product through
 * `withOverlayDefaults`, which re-bases stale `cob`/`lqm` toggles carrying an
 * outdated `defaultsRev`. A blob without a `byProduct` map gets fresh defaults.
 */
export function migrateOverlaySettings(persisted: unknown): Pick<OverlaySettingsState, 'byProduct'> {
  if (isObject(persisted) && isObject(persisted.byProduct)) {
    const bp = persisted.byProduct;
    return {
      byProduct: {
        gc: withOverlayDefaults(bp.gc as Partial<ProductOverlaySettings>),
        es: withOverlayDefaults(bp.es as Partial<ProductOverlaySettings>),
        nq: withOverlayDefaults(bp.nq as Partial<ProductOverlaySettings>),
      },
    };
  }
  return { byProduct: { gc: cloneDefaults(), es: cloneDefaults(), nq: cloneDefaults() } };
}

export const useOverlaySettingsStore = create<OverlaySettingsState>()(
  persist(
    (set, get) => ({
      byProduct: {
        gc: cloneDefaults(),
        es: cloneDefaults(),
        nq: cloneDefaults(),
      },
      get: (product) => get().byProduct[product] ?? OVERLAY_DEFAULTS,
      set: (product, patch) =>
        set((s) => ({
          byProduct: {
            ...s.byProduct,
            [product]: { ...(s.byProduct[product] ?? cloneDefaults()), ...patch },
          },
        })),
      setGear: (product, gear, patch) =>
        set((s) => {
          const cur = s.byProduct[product] ?? cloneDefaults();
          return {
            byProduct: {
              ...s.byProduct,
              [product]: { ...cur, [gear]: { ...cur[gear], ...patch } },
            },
          };
        }),
    }),
    {
      name: 'bs.overlaySettings.v1',
      version: OVERLAY_STORE_VERSION,
      migrate: (persisted) => migrateOverlaySettings(persisted) as OverlaySettingsState,
    },
  ),
);
