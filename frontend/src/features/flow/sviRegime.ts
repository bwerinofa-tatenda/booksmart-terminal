/**
 * SVI flow-regime render map (§5 P5 — LOCKED). The FULL-form map used by the SVI
 * module badge and the FLOW-strip SVI chip. (The peek dock uses the separate
 * `shell/flowRegimeShort` compact map — "TREND"/"DRIFT".)
 *
 * TRENDING_LONG/SHORT → "TRENDING↑/↓" bull/bear · DRIFT_LONG/SHORT → "DRIFT↑/↓"
 * bull/bear · ABSORBING → warn · CHOPPY/NEUTRAL → neut · WARMING_UP → muted.
 */

type SviBadgeVariant = 'bull' | 'bear' | 'neut' | 'warn' | 'muted';

export interface SviRegimeRender {
  /** Word without the arrow (e.g. "TRENDING"). */
  word: string;
  /** Directional arrow, or "" when not directional. */
  arrow: string;
  /** Color class for the inline arrow in the strip chip ('up'|'dn'|''). */
  arrowClass: 'up' | 'dn' | '';
  /** Badge variant ('warn'/'muted' are phase classes on a neut Badge). */
  variant: SviBadgeVariant;
}

const MAP: Record<string, SviRegimeRender> = {
  TRENDING_LONG: { word: 'TRENDING', arrow: '↑', arrowClass: 'up', variant: 'bull' },
  TRENDING_SHORT: { word: 'TRENDING', arrow: '↓', arrowClass: 'dn', variant: 'bear' },
  DRIFT_LONG: { word: 'DRIFT', arrow: '↑', arrowClass: 'up', variant: 'bull' },
  DRIFT_SHORT: { word: 'DRIFT', arrow: '↓', arrowClass: 'dn', variant: 'bear' },
  ABSORBING: { word: 'ABSORBING', arrow: '', arrowClass: '', variant: 'warn' },
  CHOPPY: { word: 'CHOPPY', arrow: '', arrowClass: '', variant: 'neut' },
  NEUTRAL: { word: 'NEUTRAL', arrow: '', arrowClass: '', variant: 'neut' },
  WARMING_UP: { word: 'WARMING UP', arrow: '', arrowClass: '', variant: 'muted' },
};

const UNKNOWN: SviRegimeRender = { word: '—', arrow: '', arrowClass: '', variant: 'muted' };

export function sviRegimeRender(regime: string | null | undefined): SviRegimeRender {
  if (regime == null) return UNKNOWN;
  return MAP[regime] ?? UNKNOWN;
}
