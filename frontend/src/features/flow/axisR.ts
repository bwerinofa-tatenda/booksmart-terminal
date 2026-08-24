/**
 * AXIS R rendering. The verdict arrives on the DELTA payload as `axis_r`; this
 * file turns it into a glyph and a colour and does nothing else.
 *
 * It used to own a second implementation of the verdict, with its own floor
 * table `{150, 200, 250, 300, 400, 800, 800}` and a flat 2.0-point returns
 * floor, neither of them per product and neither of them calibrated. The
 * backend's floors are the p95 of |net delta| per timeframe per product and
 * were re-seeded for ES and NQ on 2026-08-17 (D262); this table never got that
 * re-seed, so the terminal and the signal prompt disagreed on live data. The
 * predicate now lives once, in `src/booksmart/indicators/delta/reward.py`.
 *
 * Two dimensions, one rule. The WORD says what happened. The COLOUR says
 * whether the flow was big enough to trade: a row under its delta floor keeps
 * its verdict and renders dim, because sign agreement is true whether or not
 * the flow was large. See D-A3 in `tasks/axis-r-alignment-2026-08-24.md`.
 */

import type { AxisR } from '../../types/events';

/** Verdict colour, before the below-floor rule. */
const BASE: Record<AxisR['verdict'], string> = {
  REWARDED: 'up',
  UNREWARDED: 'muted',
  DIVERGENT: 'dn',
  FLAT: 'low',
};

/**
 * `low` for anything that is not a tradeable reading — an unevaluable row, a
 * flat window, or a verdict under its delta floor. Otherwise the verdict
 * colour at weight 700.
 */
function verdictClass(v: AxisR | null): string {
  if (v === null || v.verdict === 'FLAT' || v.below_floor) return 'low';
  return `${BASE[v.verdict]} vd`;
}

/** Long verdict label + colour class for the delta table AXIS R cell. */
export function axisRLong(v: AxisR | null): { text: string; cls: string } {
  const cls = verdictClass(v);
  if (v === null) return { text: '—', cls };
  switch (v.verdict) {
    case 'REWARDED':
      return { text: '✓ REWARDED', cls };
    case 'UNREWARDED':
      return { text: `~ UNREWARDED (${v.side})`, cls };
    case 'DIVERGENT':
      return { text: `✗ DIVERGENT (${v.side})`, cls };
    case 'FLAT':
      return { text: '·', cls };
  }
}

/** Short verdict for the strip Δ chip. No room for the side here. */
export function axisRShort(v: AxisR | null): { text: string; cls: string } {
  const cls = verdictClass(v);
  if (v === null) return { text: '—', cls };
  switch (v.verdict) {
    case 'REWARDED':
      return { text: '✓R', cls };
    case 'UNREWARDED':
      return { text: '~U', cls };
    case 'DIVERGENT':
      return { text: '✗D', cls };
    case 'FLAT':
      return { text: '·', cls };
  }
}
