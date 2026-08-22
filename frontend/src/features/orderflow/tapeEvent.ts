/**
 * TapeEvent normalization (§5 P6) — the SIX wire shapes collapse into one row
 * model. The `id` fields are the D-H9 dedup identities (stable live == history
 * == warm-start replay), built from RAW wire values so cross-source dedup holds
 * regardless of display formatting. Absent id-critical fields → `null` (skip the
 * row). Field strings, badge colors, and the LARGE_TRADE 3× bold rule are pinned.
 */

import { finiteNumber, str } from '../../lib/guard';
import { fmtDeltaFull, fmtPrice } from '../../products/format';

export const TAPE_KINDS = [
  'ABSORPTION',
  'SWEEP',
  'LARGE_TRADE',
  'LARGE_TRADE_FT',
  'LIQUIDITY_MARKER',
  'LEVEL_REACTION',
] as const;
export type TapeKind = (typeof TAPE_KINDS)[number];

/** Short human label per type (rail is abbreviated; tape uses these). */
export const TAPE_KIND_LABEL: Record<TapeKind, string> = {
  ABSORPTION: 'ABSORB',
  SWEEP: 'SWEEP',
  LARGE_TRADE: 'LARGE',
  LARGE_TRADE_FT: 'FT',
  LIQUIDITY_MARKER: 'LIQUIDITY',
  LEVEL_REACTION: 'REACTION',
};

export type BadgeVariant = 'bull' | 'bear' | 'neut';

export interface TapeEvent {
  /** D-H9 stable identity (dedups live vs hydrate vs replay). */
  id: string;
  kind: TapeKind;
  /** epoch SECONDS (sort key, Locate cursor). */
  ts: number;
  px: number | null;
  /** normalized size for the MIN SIZE filter; `null` = size-less → always passes. */
  size: number | null;
  side: string | null;
  badgeLabel: string;
  badgeVariant: BadgeVariant;
  /** the row's key-fields string per the normalization table. */
  fields: string;
  /** LARGE_TRADE bold when `volume >= 3 × threshold`. */
  bold: boolean;
  /** FT originating trade id (distinct-count for FT FIRE RATE); `null` otherwise. */
  ftOrig: string | null;
  /** LEVEL_REACTION terminal outcome (S1→HELD, S2→BROKEN); `null` otherwise. */
  terminal: 'HELD' | 'BROKEN' | null;
}

/** BUY → bull, SELL → bear, anything else → neut. */
function sideVariant(side: string | null): BadgeVariant {
  if (side === null) return 'neut';
  if (/buy/i.test(side)) return 'bull';
  if (/sell/i.test(side)) return 'bear';
  return 'neut';
}

/** Plain integer with thousands separators, or `—`. */
function n(v: number | null): string {
  return v === null ? '—' : Math.round(v).toLocaleString('en-US');
}

function normAbsorptionLike(kind: 'ABSORPTION' | 'SWEEP', raw: Record<string, unknown>, decimals: number): TapeEvent | null {
  const ts = finiteNumber(raw.timestamp);
  const px = finiteNumber(raw.price_level);
  const side = str(raw.side);
  if (ts === null || raw.price_level === undefined || side === null) return null;
  const size = finiteNumber(raw.volume);
  const impact = finiteNumber(raw.price_impact);
  const label = TAPE_KIND_LABEL[kind];
  return {
    id: `${String(raw.timestamp)}+${String(raw.price_level)}+${side}`,
    kind,
    ts,
    px,
    size,
    side,
    badgeLabel: label,
    badgeVariant: sideVariant(side),
    fields: `${label} ${side} · ${n(size)} @ ${fmtPrice(px, decimals)} · impact ${impact === null ? '—' : impact.toFixed(2)}`,
    bold: false,
    ftOrig: null,
    terminal: null,
  };
}

function normLargeTrade(raw: Record<string, unknown>, decimals: number): TapeEvent | null {
  const ts = finiteNumber(raw.ts);
  const tradeId = raw.trade_id;
  if (ts === null || (typeof tradeId !== 'string' && typeof tradeId !== 'number')) return null;
  const px = finiteNumber(raw.price);
  const size = finiteNumber(raw.volume);
  const side = str(raw.side);
  const threshold = finiteNumber(raw.threshold);
  return {
    id: String(tradeId),
    kind: 'LARGE_TRADE',
    ts,
    px,
    size,
    side,
    badgeLabel: TAPE_KIND_LABEL.LARGE_TRADE,
    badgeVariant: sideVariant(side),
    fields: `${side ?? '—'} ${n(size)} @ ${fmtPrice(px, decimals)} (≥${n(threshold)})`,
    bold: size !== null && threshold !== null && size >= 3 * threshold,
    ftOrig: null,
    terminal: null,
  };
}

function normLargeTradeFt(raw: Record<string, unknown>): TapeEvent | null {
  const ts = finiteNumber(raw.ts);
  const orig = raw.originating_trade_id;
  const stage = str(raw.stage);
  if (ts === null || (typeof orig !== 'string' && typeof orig !== 'number') || stage === null) return null;
  const size = finiteNumber(raw.volume_total);
  const side = str(raw.side);
  const origStr = String(orig);
  return {
    id: `${origStr}+${stage}`,
    kind: 'LARGE_TRADE_FT',
    ts,
    px: null,
    size,
    side,
    badgeLabel: TAPE_KIND_LABEL.LARGE_TRADE_FT,
    badgeVariant: sideVariant(side),
    fields: `FT ${stage} · ${side ?? '—'} ${n(size)} (from #${origStr})`,
    bold: false,
    ftOrig: origStr,
    terminal: null,
  };
}

function normLiquidityMarker(raw: Record<string, unknown>): TapeEvent | null {
  const ts = finiteNumber(raw.timestamp);
  const px = finiteNumber(raw.price_level);
  const eventType = str(raw.event_type);
  if (ts === null || raw.price_level === undefined || eventType === null) return null;
  const vd = finiteNumber(raw.volume_delta);
  const side = str(raw.side);
  const sizeBucket = str(raw.size_bucket);
  const atLevel = raw.at_key_level === true;
  // Colour from the producer's own read, not from the direction of the size
  // change. Stacking near price and stacking forty ticks away mean opposite
  // things, and liquidity pulled off a level that keeps refilling is bullish
  // absorption rather than a bearish pull. The producer resolves all of that in
  // _classify_marker_state and ships the answer as implication; anything else,
  // including a payload that carries none, stays neutral rather than guessing.
  const implication = str(raw.implication);
  const variant: BadgeVariant =
    implication === 'BULLISH' ? 'bull' : implication === 'BEARISH' ? 'bear' : 'neut';
  let fields = `${eventType} ${side ?? '—'} · Δ${vd === null ? '—' : fmtDeltaFull(vd)} · ${sizeBucket ?? '—'}`;
  if (atLevel) fields += ' · AT LEVEL';
  return {
    id: `${String(raw.timestamp)}+${String(raw.price_level)}+${eventType}`,
    kind: 'LIQUIDITY_MARKER',
    ts,
    px,
    size: vd === null ? null : Math.abs(vd),
    side,
    badgeLabel: eventType,
    badgeVariant: variant,
    fields,
    bold: false,
    ftOrig: null,
    terminal: null,
  };
}

function normLevelReaction(raw: Record<string, unknown>): TapeEvent | null {
  const ts = finiteNumber(raw.ts);
  const px = finiteNumber(raw.level_price);
  const state = str(raw.state);
  if (ts === null || raw.level_price === undefined || state === null) return null;
  const kind = str(raw.kind);
  const tier = str(raw.tier);
  const prev = str(raw.prev_state);
  const outcome = str(raw.outcome);
  const naked = raw.naked === true;
  const variant: BadgeVariant = state === 'S1_CONFIRMED' ? 'bull' : state === 'S2_CONFIRMED' ? 'bear' : 'neut';
  let fields = `${kind ?? '—'} ${tier ?? '—'} · ${prev ?? '—'}→${state}`;
  if (outcome !== null) fields += ` · ${outcome}`;
  if (naked) fields += ' · NAKED';
  return {
    id: `${String(raw.ts)}+${String(raw.level_price)}+${state}`,
    kind: 'LEVEL_REACTION',
    ts,
    px,
    size: null, // size-less → always passes the MIN SIZE filter
    side: null,
    badgeLabel: TAPE_KIND_LABEL.LEVEL_REACTION,
    badgeVariant: variant,
    fields,
    bold: false,
    ftOrig: null,
    terminal: state === 'S1_CONFIRMED' ? 'HELD' : state === 'S2_CONFIRMED' ? 'BROKEN' : null,
  };
}

/**
 * Normalize one wire shape (live event or history row) into a `TapeEvent`.
 * `decimals` formats prices in the field strings; the `id` never uses it.
 */
export function normalizeTapeEvent(
  kind: TapeKind,
  raw: Record<string, unknown>,
  decimals: number,
): TapeEvent | null {
  switch (kind) {
    case 'ABSORPTION':
    case 'SWEEP':
      return normAbsorptionLike(kind, raw, decimals);
    case 'LARGE_TRADE':
      return normLargeTrade(raw, decimals);
    case 'LARGE_TRADE_FT':
      return normLargeTradeFt(raw);
    case 'LIQUIDITY_MARKER':
      return normLiquidityMarker(raw);
    case 'LEVEL_REACTION':
      return normLevelReaction(raw);
  }
}

/** Newest-first by ts epoch (stable). */
export function sortTapeNewestFirst(rows: TapeEvent[]): TapeEvent[] {
  return rows.sort((a, b) => b.ts - a.ts);
}
