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
import { reactionBadge } from '../structure/levelReactions';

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

/** The seven terminal states that imply a direction, split by what the level did.
 *  `S4_BALANCE`, `S5_WATCH`, `S6_PHANTOM` and every non-terminal resolve nothing. */
const HELD_STATES: ReadonlySet<string> = new Set([
  'S1_CONFIRMED',
  'S3_CONFIRMED',
  'NAKED_HOLD',
  'VALUE_REJECT_CONFIRMED',
]);
const BROKEN_STATES: ReadonlySet<string> = new Set(['S2_CONFIRMED', 'NAKED_BREAK', 'VALUE_BREAK']);

/**
 * The direction the reaction implies, which is NOT the badge's own variant.
 *
 * `reactionBadge` returns bull for `S1_CONFIRMED` whatever the level, and that is right on
 * the STRUCT page because the row is already labelled by level. On a card floating alone
 * over the chart it is a directional lie: a green RESISTANCE HELD says up when the event
 * means down. `S3_CONFIRMED` is the row to check, because a trap is a break that reversed
 * and so colours like a hold against its own label.
 */
function reactionTone(role: string, state: string): CardTone {
  const held = HELD_STATES.has(state);
  if (!held && !BROKEN_STATES.has(state)) return 'neutral';
  // `level_reaction.py:359` emits `unknown` where the level has no side, and a direction
  // needs a side to be measured against.
  if (role !== 'support' && role !== 'resistance') return 'neutral';
  return tone((role === 'support') === held);
}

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
      // MH3b. `reactionBadge` is the one label map for this vocabulary and the STRUCT
      // detail reads the same one; a second map here would drift from it. A non-terminal
      // state comes back verbatim, which names it as in progress rather than as an outcome.
      const m = hit.mark;
      const badge = reactionBadge(m.state);
      const side = m.role === 'support' || m.role === 'resistance' ? `${m.role.toUpperCase()} ` : '';
      // The naked and value-edge pairs repeat S1/S2's outcome word on purpose (D453), so
      // the qualifier is the whole of what keeps a naked break apart from a value break.
      const lead = [m.tier ? `Tier ${m.tier}` : '', badge.qualifier ?? ''].filter((s) => s !== '').join(' · ');
      return {
        accent: reactionTone(m.role, m.state),
        label: `${side}${badge.label}`,
        rows: [[...(lead ? [{ text: `${lead} ` }] : []), ...at(m.price, decimals)]],
        time: fmtTs(m.ts),
      };
    }
    case 'lqm': {
      // MH4. The two sides keep their own colours whichever of them won, because the
      // losing side is the thing the marker's single triangle cannot show. `count` is what
      // separates one large event from thirty small ones netting to the same number.
      const c = hit.mark;
      const up = stacking(c);
      return {
        accent: tone(up),
        label: up ? 'STACK' : 'PULL',
        rows: [
          [
            { text: 'stack ' },
            { text: fmtDeltaFull(c.stackSum), tone: 'bull' },
            { text: '  pull ' },
            { text: fmtDeltaFull(c.pullSum), tone: 'bear' },
          ],
          [
            { text: 'net ' },
            { text: fmtDeltaFull(c.net), tone: tone(up) },
            { text: ` · ${c.count} event${c.count === 1 ? '' : 's'}` },
          ],
        ],
        // Merged events span time, and how long the cluster took separates one burst from
        // a level worked for three minutes.
        time: c.firstT === c.lastT ? fmtTs(c.lastT) : `${fmtTs(c.firstT)} to ${fmtTs(c.lastT)}`,
      };
    }
  }
}
