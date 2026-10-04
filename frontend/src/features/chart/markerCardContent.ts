/**
 * MH3, D453 - one drawn mark to the card that describes it.
 *
 * Pure: a `MarkHit` and the product's `decimals` in, a `MarkerCardContent` out. It runs
 * ONCE per hover rather than per drawn mark per frame, which is why `MarkHit` carries the
 * wire row by reference instead of resolved text (`engine/types.ts:238-241`).
 */

import type { HoverHit, LevelClass, LqmCluster } from './engine/types';
import type { BiasPinLive } from './overlays/data';
import type { CardSpan, CardTone, MarkerCardContent } from './MarkerInfoCard';
import { fmtDeltaFull, fmtPrice } from '../../products/format';
import { axisClockFormatter } from './engine/axes';
import { newsStateAt } from './overlays/pins';
import { reactionBadge } from '../structure/levelReactions';

/**
 * Every stamp on every card, in the AXIS timezone rather than the host's.
 *
 * A card sits over the ruler that dates it and the trader reads one against the other to
 * place the mark, so the two must not answer differently for the same instant. Shared
 * because eight sites each calling a formatter is how the conventions came apart.
 */
const CLOCK = axisClockFormatter();
const cardTs = (epochSeconds: number | null | undefined): string =>
  epochSeconds == null || !Number.isFinite(epochSeconds)
    ? '—'
    : CLOCK.format(epochSeconds * 1000);

const at = (price: number, decimals: number): CardSpan[] => [{ text: `@ ${fmtPrice(price, decimals)}` }];

const sized = (volume: number, price: number, decimals: number): CardSpan[] => [
  { text: `${volume} contracts @ ${fmtPrice(price, decimals)}` },
];

const tone = (bullish: boolean): CardTone => (bullish ? 'bull' : 'bear');

/** One older member of a collapsed bias group. Toned by ITS OWN side, because a bar can
 *  hold a long emission and a short one and a line coloured by the lead would invert it. */
const earlier = (o: BiasPinLive): CardSpan[] => {
  const long = o.side === 'B';
  return [
    { text: `${cardTs(o.ts)} ` },
    { text: long ? 'LONG' : 'SHORT', tone: tone(long) },
    ...(o.conviction === null ? [] : [{ text: ` ${o.conviction.toFixed(2)}` }]),
  ];
};

/** One reading as the feed writes it: an optionally signed number and an optional unit. */
const RELEASE = /^([+-]?\d+(?:\.\d+)?)(%|K|M|B|T)?$/;
const decimalsOf = (n: string): number => (n.split('.')[1] ?? '').length;

/**
 * The surprise span, or null rather than a number that would be wrong.
 *
 * A suffix mismatch is the dangerous shape and the reason this fails closed: both sides
 * parse, so subtracting 0.1% from 227K succeeds silently and prints a reading in no unit
 * at all. The width comes from the wider of the two inputs because the feed's own
 * decimals carry meaning, and because a raw subtraction prints binary floating point.
 * Wording and tone are operator rulings, DECIDED 15 and 16 of the news-mark plan.
 */
export function parseRelease(actual: string | null, forecast: string | null): CardSpan | null {
  if (actual === null || forecast === null) return null;
  const a = RELEASE.exec(actual);
  const f = RELEASE.exec(forecast);
  if (a === null || f === null || (a[2] ?? '') !== (f[2] ?? '')) return null;
  const dp = Math.max(decimalsOf(a[1]), decimalsOf(f[1]));
  const diff = Number((Number(a[1]) - Number(f[1])).toFixed(dp));
  if (diff === 0) return { text: 'in line with fc' };
  // A move from 0.1% to 0.2% is a tenth of a POINT, not a tenth of a percent.
  const unit = a[2] === '%' ? 'pp' : (a[2] ?? '');
  const up = diff > 0;
  return {
    text: `${up ? 'beat' : 'missed'} fc by ${Math.abs(diff).toFixed(dp)}${unit}`,
    tone: tone(up),
  };
}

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

/** What a level's `cls` is called on a card, and which way it leans.
 *  `sup`/`res` are the only two that carry a direction; a contested price and the two
 *  options levels are facts about the book rather than about a side. */
const LEVEL_LABEL: Record<LevelClass, { label: string; accent: CardTone }> = {
  sup: { label: 'SUPPORT', accent: 'bull' },
  res: { label: 'RESISTANCE', accent: 'bear' },
  con: { label: 'CONTESTED', accent: 'neutral' },
  gex: { label: 'GEX WALL', accent: 'neutral' },
  zg: { label: 'ZERO GAMMA', accent: 'neutral' },
};

export function markerCardContent(hit: HoverHit, decimals: number): MarkerCardContent {
  switch (hit.kind) {
    case 'largeTrade': {
      const m = hit.mark;
      const buy = m.side === 'B';
      const size = alertGrade(m.threshold) ? (buy ? 'LARGE BUY' : 'LARGE SELL') : buy ? 'BUY' : 'SELL';
      return { accent: tone(buy), label: size, rows: [sized(m.volume, m.price, decimals)], time: cardTs(m.ts) };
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
        time: cardTs(m.ts),
      };
    }
    case 'signal': {
      const m = hit.mark;
      const long = m.dir === 'B';
      return {
        accent: tone(long),
        label: `SIGNAL ${long ? 'LONG' : 'SHORT'}`,
        rows: [at(m.price, decimals)],
        time: cardTs(m.ts),
        // D75 draws an invalidated call at reduced alpha rather than erasing it. The card
        // keeps the direction: the trader opened this one deliberately.
        ...(m.invalidated ? { note: 'INVALIDATED' } : {}),
      };
    }
    case 'bias': {
      // L3 step 11. The one card that must be unable to read like a trade: an emission
      // has no entry, no stop and no target, so the confirming LEVEL is the only price
      // here, and it is the same number L4's tether points at.
      const group = hit.mark;
      const m = group[0];
      const long = m.side === 'B';
      // Printed, not recomposed. `EpisodeEmission.reasoning` already names the confirming
      // limb, the delta and the contributions, and two of those have no field on the wire
      // to rebuild them from; a second sentence here could also disagree with Telegram's.
      const narrative = m.reasoning === '' ? [] : m.reasoning.split('\n');
      const oldest = group[group.length - 1];
      return {
        accent: tone(long),
        label: `BIAS ${long ? 'LONG' : 'SHORT'}`,
        rows: [
          ...(m.levelPrice === null ? [] : [at(m.levelPrice, decimals)]),
          ...narrative.map((line) => [{ text: line }]),
          // L3 step 12, and one line each rather than a narrative each: three narratives
          // is a card taller than the chart, and what the older readings are here for is
          // the direction of travel. Each one is on the L2 list in full.
          ...group.slice(1).map(earlier),
          // D482. The capsule covers this bar's tablet whole, so it draws no glyph and
          // pushes no entry: these lines are the only place the release is legible. Last,
          // because a release is context for the reading above and not the reading itself.
          // The surprise rides along because cover is set by the zoom, so without it one
          // wheel notch silently drops the number that says whether the print mattered.
          ...(hit.under === undefined
            ? []
            : [
                [{ text: 'release this bar' }],
                ...hit.under.map((o) => {
                  const name = `${cardTs(o.ts)} ${o.name}`;
                  const surprise = parseRelease(o.actual, o.forecast);
                  return surprise === null
                    ? [{ text: name }]
                    : [{ text: `${name} · ` }, surprise];
                }),
              ]),
        ],
        time: group.length === 1 ? cardTs(m.ts) : `${cardTs(oldest.ts)} to ${cardTs(m.ts)}`,
        // The gate travels with the value or not at all. The predicate has two limbs, so
        // 0.71 on its own cannot say whether this one fired.
        ...(m.conviction !== null && m.threshold !== null
          ? { meter: { value: m.conviction, gate: m.threshold, tone: tone(long) } }
          : {}),
      };
    }
    case 'news': {
      // The one card whose content depends on the clock as well as on the mark: a release
      // still due and one that never printed are the same wire row half an hour apart, and
      // the state is read from the same function the tablet draws itself from.
      const group = hit.mark;
      const m = group[0];
      const rows: CardSpan[][] = [];
      if (m.kind === 'headline') {
        rows.push([{ text: 'FF breaking news' }]);
      } else {
        // High unless the wire row said Medium. A Medium release is stored for the chart
        // only (S41), and `newsStateAt` keeps the two print rows below off its card.
        const level = m.medium === true ? 'Medium' : 'High';
        rows.push([{ text: [m.country, level].filter((s) => s !== null).join(' · ') }]);
        const release = [
          m.actual === null ? null : `Actual ${m.actual}`,
          m.forecast === null ? null : `Fc ${m.forecast}`,
          m.previous === null ? null : `Prev ${m.previous}`,
        ]
          .filter((s) => s !== null)
          .join(' · ');
        if (release !== '') rows.push([{ text: release }]);
        const surprise = parseRelease(m.actual, m.forecast);
        if (surprise !== null) rows.push([surprise]);
        const state = newsStateAt(m, Date.now() / 1000);
        if (state === 'scheduled') rows.push([{ text: 'awaiting print' }]);
        if (state === 'noprint') rows.push([{ text: 'no print recorded' }]);
      }
      // The tablet is one mark for the whole bar, so this card is where the rest of the
      // bar exists at all. One line each, on the bias card's pattern.
      if (group.length > 1) {
        rows.push([{ text: `+${group.length - 1} more this bar` }]);
        for (const o of group.slice(1)) rows.push([{ text: `${cardTs(o.ts)} ${o.name}` }]);
      }
      // Neutral and named by the release, per operator rulings 1 and 2: a release is
      // context, so nothing on this card may read as a call.
      return { accent: 'neutral', label: m.name, rows, time: cardTs(m.ts) };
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
        time: cardTs(m.ts),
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
        time: c.firstT === c.lastT ? cardTs(c.lastT) : `${cardTs(c.firstT)} to ${cardTs(c.lastT)}`,
      };
    }
    case 'level': {
      // MH7. `d` is the descriptor the right-gutter chip already prints, composed in
      // `keyLevels.ts` as persistence over resting size and appended to by the COB-merge
      // and naked passes. Read rather than recomposed, so the card and the chip agree.
      const l = hit.mark;
      const { label, accent } = LEVEL_LABEL[l.cls];
      return {
        accent,
        // Five of the seven `gex` lines are ladder strikes rather than walls (MH9 C2).
        label: l.gex === 'ladder' ? 'GEX STRIKE' : label,
        rows: [at(l.px, decimals), ...(l.d === '' ? [] : [[{ text: l.d }]])],
      };
    }
    case 'cob': {
      // Neutral, deliberately: the bar's own colour says which side of the last price it
      // sits on, which is a fact about the chart rather than about the block.
      const b = hit.mark;
      return { accent: 'neutral', label: 'RESTING BLOCK', rows: [sized(b.size, b.px, decimals)] };
    }
    case 'roll': {
      // The one band that IS a moment. Which contract it rolled FROM is not on the wire,
      // so the card says what the line means and stops rather than inventing the pair.
      return {
        accent: 'neutral',
        label: 'CONTRACT ROLL',
        rows: [[{ text: 'front month changed' }]],
        time: cardTs(hit.mark.t),
      };
    }
  }
}
