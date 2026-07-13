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

/** Fill any missing top-level/gear fields from defaults (older persisted blobs). */
export function withOverlayDefaults(partial?: Partial<ProductOverlaySettings>): ProductOverlaySettings {
  if (!partial) return cloneDefaults();
  return {
    ...OVERLAY_DEFAULTS,
    ...partial,
    keyLevelsGear: { ...OVERLAY_DEFAULTS.keyLevelsGear, ...partial.keyLevelsGear },
    cobGear: { ...OVERLAY_DEFAULTS.cobGear, ...partial.cobGear },
    largeTradesGear: { ...OVERLAY_DEFAULTS.largeTradesGear, ...partial.largeTradesGear },
    stackPullGear: { ...OVERLAY_DEFAULTS.stackPullGear, ...partial.stackPullGear },
    gexGear: { ...OVERLAY_DEFAULTS.gexGear, ...partial.gexGear },
    sessionsGear: { ...OVERLAY_DEFAULTS.sessionsGear, ...partial.sessionsGear },
    pinsGear: { ...OVERLAY_DEFAULTS.pinsGear, ...partial.pinsGear },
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
