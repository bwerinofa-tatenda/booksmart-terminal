/**
 * MH3, D453 - one drawn mark to the card that describes it.
 *
 * Pure: a `MarkHit` and the product's `decimals` in, a `MarkerCardContent` out. It runs
 * ONCE per hover rather than per drawn mark per frame, which is why `MarkHit` carries the
 * wire row by reference instead of resolved text (`engine/types.ts:238-241`).
 */

import type { LqmCluster, MarkHit } from './engine/types';
import type { CardSpan, CardTone, MarkerCardContent } from './MarkerInfoCard';
import { fmtDeltaFull, fmtPrice, fmtTs } from '../../products/format';

const at = (price: number, decimals: number): CardSpan[] => [{ text: `@ ${fmtPrice(price, decimals)}` }];

const sized = (volume: number, price: number, decimals: number): CardSpan[] => [
  { text: `${volume} contracts @ ${fmtPrice(price, decimals)}` },
];

const tone = (bullish: boolean): CardTone => (bullish ? 'bull' : 'bear');

/**
 * Which of the two trade rings this print came from (D383).
 *
 * A tape row is minted at a non-finite threshold (`overlays/tradeMarks.ts:37`) and both
 * rings reach the draw pass as one array, so this is the only thing that separates a
 * print the backend alerted on from one the trader surfaced by lowering MIN PRINT SIZE.
 * `largeTrades.ts:107` keys its enlarged size label on the same invariant.
 */
const alertGrade = (threshold: number): boolean => Number.isFinite(threshold);

/**
 * Stack or pull, taken from the cluster the way the MARK is taken from it.
 *
 * `levelsOverlay.ts:229` is the definition and the zero case is why this is shared rather
 * than re-derived: a cluster that nets to zero is drawn from `lastSide`, so a card reading
 * only the sign would name it the opposite of the colour it is drawn in.
 */
const stacking = (c: LqmCluster): boolean => c.net > 0 || (c.net === 0 && c.lastSide === 'stack');

export function markerCardContent(hit: MarkHit, decimals: number): MarkerCardContent {
  switch (hit.kind) {
    case 'largeTrade': {
      const m = hit.mark;
      const buy = m.side === 'B';
      const size = alertGrade(m.threshold) ? (buy ? 'LARGE BUY' : 'LARGE SELL') : buy ? 'BUY' : 'SELL';
      return { accent: tone(buy), label: size, rows: [sized(m.volume, m.price, decimals)], time: fmtTs(m.ts) };
    }
    case 'absorption':
    case 'sweep': {
      const m = hit.mark;
      const buy = m.side === 'B';
      const kind = hit.kind === 'absorption' ? 'ABSORPTION' : 'SWEEP';
      return {
        accent: tone(buy),
        label: `${kind} ${buy ? 'BUY' : 'SELL'}`,
        rows: [sized(m.volume, m.price, decimals)],
        time: fmtTs(m.ts),
      };
    }
    case 'signal': {
      const m = hit.mark;
      const long = m.dir === 'B';
      return {
        accent: tone(long),
        label: `SIGNAL ${long ? 'LONG' : 'SHORT'}`,
        rows: [at(m.price, decimals)],
        time: fmtTs(m.ts),
        // D75 draws an invalidated call at reduced alpha rather than erasing it. The card
        // keeps the direction: the trader opened this one deliberately.
        ...(m.invalidated ? { note: 'INVALIDATED' } : {}),
      };
    }
    case 'reaction': {
      // MH3's layer. The wire carries `ts` and `price` alone until MH3b plumbs the tier,
      // the role and the state through both producers; the label is expanded there.
      const m = hit.mark;
      return { accent: 'neutral', label: 'REACTION', rows: [at(m.price, decimals)], time: fmtTs(m.ts) };
    }
    case 'lqm': {
      // MH3's layer. The cluster's composition is added in MH4, which is what makes a net
      // readable; this shows the net the mark itself was drawn from.
      const c = hit.mark;
      const up = stacking(c);
      return {
        accent: tone(up),
        label: up ? 'STACK' : 'PULL',
        rows: [[{ text: 'net ' }, { text: fmtDeltaFull(c.net), tone: tone(up) }]],
        time: fmtTs(c.lastT),
      };
    }
  }
}
