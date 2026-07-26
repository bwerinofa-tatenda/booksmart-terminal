/**
 * Regime Monitor cell classification (§5 P5; components.md §Regime-cell-classification).
 * Two ORTHOGONAL per-TF axes:
 *  - Price (signed):  TRENDING_UP / DRIFT_UP / BALANCED / DRIFT_DOWN / TRENDING_DOWN
 *  - Vol (unsigned):  QUIET / ELEVATED / EXPANDED   (EXPANDED renders var(--bear);
 *                     there is NO `--critical` token in v2)
 * `null` on either axis renders the `·` placeholder — NEVER coerced to 0 /
 * BALANCED / QUIET. Cell classes/glyphs are transcribed from the mockup.
 */

import { REGIME_TIMEFRAME_KEYS, type RegimeTimeframeKey, type RegimeTimeframes } from '../../types/events';

export interface RegimeCell {
  cls: string;
  glyph: string;
  label: string;
}

/** The `·` placeholder cell for an unfilled / off-ladder / unknown axis. */
export const NULL_CELL: RegimeCell = { cls: 'rg-null', glyph: '', label: '·' };

const PRICE_CELLS: Record<string, RegimeCell> = {
  TRENDING_UP: { cls: 'rgp-tu', glyph: '▲', label: 'TRENDING_UP' },
  DRIFT_UP: { cls: 'rgp-du', glyph: '▲', label: 'DRIFT_UP' },
  BALANCED: { cls: 'rgp-bal', glyph: '—', label: 'BALANCED' },
  DRIFT_DOWN: { cls: 'rgp-dd', glyph: '▼', label: 'DRIFT_DOWN' },
  TRENDING_DOWN: { cls: 'rgp-td', glyph: '▼', label: 'TRENDING_DOWN' },
};

const VOL_CELLS: Record<string, RegimeCell> = {
  QUIET: { cls: 'rgv-q', glyph: '○', label: 'QUIET' },
  ELEVATED: { cls: 'rgv-e', glyph: '●', label: 'ELEVATED' },
  EXPANDED: { cls: 'rgv-x', glyph: '◆', label: 'EXPANDED' },
};

export function priceCell(regime: string | null): RegimeCell {
  if (regime === null) return NULL_CELL;
  return PRICE_CELLS[regime] ?? NULL_CELL;
}

export function volCell(regime: string | null): RegimeCell {
  if (regime === null) return NULL_CELL;
  return VOL_CELLS[regime] ?? NULL_CELL;
}

/** Inline up/dn/'' color class for the strip + header price word (mockup port). */
export function priceRegimeSign(regime: string | null): 'up' | 'dn' | '' {
  switch (regime) {
    case 'TRENDING_UP':
    case 'DRIFT_UP':
      return 'up';
    case 'TRENDING_DOWN':
    case 'DRIFT_DOWN':
      return 'dn';
    default:
      return '';
  }
}

/**
 * True when at least one rung would RENDER something. Measured through the cell
 * mapping rather than off raw nulls: `priceCell`/`volCell` also fold an
 * unrecognised backend label into `·`, and a ladder of nine dots explained by
 * nothing is the very state this guards against.
 */
export function hasRenderedRung(tfs: RegimeTimeframes | null): boolean {
  if (!tfs) return false;
  return REGIME_TIMEFRAME_KEYS.some((tf) => {
    const row = tfs[tf];
    return (
      priceCell(row?.price_regime ?? null) !== NULL_CELL ||
      volCell(row?.vol_regime ?? null) !== NULL_CELL
    );
  });
}

export interface ShortestRung {
  tf: RegimeTimeframeKey;
  price: string | null;
  vol: string | null;
}

/**
 * The shortest (smallest-TF) non-null rung — the first 5m→24h rung whose
 * `price_regime` is present. Header summary + strip REGIME chip source. `null`
 * when every rung is unfilled.
 */
export function shortestNonNullRung(tfs: RegimeTimeframes | null): ShortestRung | null {
  if (!tfs) return null;
  for (const tf of REGIME_TIMEFRAME_KEYS) {
    const row = tfs[tf];
    if (row && row.price_regime !== null) {
      return { tf, price: row.price_regime, vol: row.vol_regime };
    }
  }
  return null;
}
