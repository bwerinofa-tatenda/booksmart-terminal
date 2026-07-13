import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { ProductId } from '../products/registry';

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
export type LabelDensity = 'all' | 'clustered' | 'minimal';
/** GEX DTE scope — `follow` tracks the header DTE (§1 D9); the rest override it. */
export type GexDte = 'follow' | 'all' | '0dte' | '1dte' | 'weekly' | 'monthly';

/** Display caps for the CLUSTERED / MINIMAL label densities (composition-table pin). */
export const DENSITY_CAP: Record<LabelDensity, number> = { all: Infinity, clustered: 12, minimal: 6 };

export interface KeyLevelsGear {
  density: LabelDensity;
  showLiquidity: boolean;
  showStructural: boolean;
}
export interface CobGear {
  minBlockSize: number;
  dedupEpsilonTicks: number;
}
export interface LargeTradesGear {
  minPrintSize: number;
  sizeMode: SizeMode;
  staticPx: number;
  ftBadges: boolean;
}
export interface StackPullGear {
  lookbackMin: number;
  maxMarks: number;
  atKeyLevelOnly: boolean;
}
export interface GexGear {
  dte: GexDte;
  showZeroGamma: boolean;
}
/** Per-session shading toggles, keyed by the HELLO session names. */
export interface SessionsGear {
  SYDNEY: boolean;
  ASIA: boolean;
  LONDON: boolean;
  NEW_YORK: boolean;
}
export interface PinsGear {
  absorption: boolean;
  sweeps: boolean;
  reactions: boolean;
  signals: boolean;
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
  // per-overlay gears
  keyLevelsGear: KeyLevelsGear;
  cobGear: CobGear;
  largeTradesGear: LargeTradesGear;
  stackPullGear: StackPullGear;
  gexGear: GexGear;
  sessionsGear: SessionsGear;
  pinsGear: PinsGear;
}

/** The gear-object keys (used by the popover's typed `setGear`). */
export type GearKey =
  | 'keyLevelsGear'
  | 'cobGear'
  | 'largeTradesGear'
  | 'stackPullGear'
  | 'gexGear'
  | 'sessionsGear'
  | 'pinsGear';

export const OVERLAY_DEFAULTS: ProductOverlaySettings = {
  kl: true,
  cob: true,
  lt: true,
  lqm: true,
  gex: true,
  sess: true,
  pins: false,
  keyLevelsGear: { density: 'clustered', showLiquidity: true, showStructural: true },
  cobGear: { minBlockSize: 0, dedupEpsilonTicks: 3 },
  largeTradesGear: { minPrintSize: 0, sizeMode: 'relative', staticPx: 8, ftBadges: true },
  stackPullGear: { lookbackMin: 30, maxMarks: 50, atKeyLevelOnly: false },
  gexGear: { dte: 'follow', showZeroGamma: true },
  sessionsGear: { SYDNEY: true, ASIA: true, LONDON: true, NEW_YORK: true },
  pinsGear: { absorption: true, sweeps: true, reactions: true, signals: true, sizeMode: 'relative' },
};

const DENSITIES: readonly LabelDensity[] = ['all', 'clustered', 'minimal'];
const SIZE_MODES: readonly SizeMode[] = ['relative', 'static'];
const GEX_DTES: readonly GexDte[] = ['follow', 'all', '0dte', '1dte', 'weekly', 'monthly'];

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
 * settings-sync server blob, so a junk `density`/`sizeMode`/non-numeric gear must
 * not reach the draw pass (`DENSITY_CAP[undefined]`, `Math.max(1, NaN)` radii →
 * silent no-draw). Mirrors `withChartDefaults`.
 */
export function withOverlayDefaults(partial?: Partial<ProductOverlaySettings>): ProductOverlaySettings {
  if (!partial) return cloneDefaults();
  const d = OVERLAY_DEFAULTS;
  const p = partial as Record<string, unknown> & Partial<ProductOverlaySettings>;
  const kl = { ...d.keyLevelsGear, ...partial.keyLevelsGear };
  const cob = { ...d.cobGear, ...partial.cobGear };
  const lt = { ...d.largeTradesGear, ...partial.largeTradesGear };
  const sp = { ...d.stackPullGear, ...partial.stackPullGear };
  const gx = { ...d.gexGear, ...partial.gexGear };
  const pn = { ...d.pinsGear, ...partial.pinsGear };
  return {
    kl: bool(p.kl, d.kl),
    cob: bool(p.cob, d.cob),
    lt: bool(p.lt, d.lt),
    lqm: bool(p.lqm, d.lqm),
    gex: bool(p.gex, d.gex),
    sess: bool(p.sess, d.sess),
    pins: bool(p.pins, d.pins),
    keyLevelsGear: {
      density: enumOf(kl.density, DENSITIES, d.keyLevelsGear.density),
      showLiquidity: bool(kl.showLiquidity, d.keyLevelsGear.showLiquidity),
      showStructural: bool(kl.showStructural, d.keyLevelsGear.showStructural),
    },
    cobGear: {
      minBlockSize: nonNeg(cob.minBlockSize, d.cobGear.minBlockSize),
      dedupEpsilonTicks: nonNeg(cob.dedupEpsilonTicks, d.cobGear.dedupEpsilonTicks),
    },
    largeTradesGear: {
      minPrintSize: nonNeg(lt.minPrintSize, d.largeTradesGear.minPrintSize),
      sizeMode: enumOf(lt.sizeMode, SIZE_MODES, d.largeTradesGear.sizeMode),
      staticPx: positive(lt.staticPx, d.largeTradesGear.staticPx),
      ftBadges: bool(lt.ftBadges, d.largeTradesGear.ftBadges),
    },
    stackPullGear: {
      lookbackMin: nonNeg(sp.lookbackMin, d.stackPullGear.lookbackMin),
      maxMarks: nonNeg(sp.maxMarks, d.stackPullGear.maxMarks),
      atKeyLevelOnly: bool(sp.atKeyLevelOnly, d.stackPullGear.atKeyLevelOnly),
    },
    gexGear: {
      dte: enumOf(gx.dte, GEX_DTES, d.gexGear.dte),
      showZeroGamma: bool(gx.showZeroGamma, d.gexGear.showZeroGamma),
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
      sizeMode: enumOf(pn.sizeMode, SIZE_MODES, d.pinsGear.sizeMode),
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
    { name: 'bs.overlaySettings.v1' },
  ),
);
