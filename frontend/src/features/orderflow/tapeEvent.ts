/**
 * TapeEvent normalization (§5 P6) — the SEVEN wire shapes collapse into one row
 * model. The `id` fields are the D-H9 dedup identities (stable live == history
 * == warm-start replay), built from RAW wire values so cross-source dedup holds
 * regardless of display formatting. Absent id-critical fields → `null` (skip the
 * row). Detail strings, badge colors, and the LARGE_TRADE 3× bold rule are pinned.
 *
 * Time, side, price and size are COLUMNS on the row, so no normalizer repeats them
 * in prose. That leaves nothing here formatting a price, which is why the whole
 * module is now decimals-free: `TapeList` formats `px` at render.
 */

import { finiteNumber, str } from '../../lib/guard';
import { fmtDeltaFull } from '../../products/format';

export const TAPE_KINDS = [
  'ABSORPTION',
  'SWEEP',
  'LARGE_TRADE',
  'LARGE_TRADE_FT',
  'LIQUIDITY_MARKER',
  'LEVEL_REACTION',
  'EPISODE',
] as const;
export type TapeKind = (typeof TAPE_KINDS)[number];

/**
 * The `EVENT_FILTERS_VERSION` at which each tape kind was introduced. A kind
 * absent from this map predates the persisted store and needs no migration.
 *
 * A persisted filter array is allowlisted against `TAPE_KINDS`, so a kind that
 * did not exist when a blob was stored is indistinguishable from one the operator
 * switched off. `migrateProductEventFilter` unions a kind back in for any blob
 * written before the version that introduced it, which is a PER-KIND rule.
 *
 * It replaced a flat "kinds added after v1" list read behind a literal
 * `version < 2`, which could express only one introduction point: the SECOND kind
 * added would have been unioned into v1 blobs and withheld from v2 ones, so it
 * would have shipped dark for every operator who had loaded the dashboard. The
 * map lives here because this is where a kind is added and the two edits must not
 * drift apart.
 */
export const TAPE_KIND_INTRODUCED_AT: Readonly<Partial<Record<TapeKind, number>>> = {
  EPISODE: 2,
};

/** Short human label per type (rail is abbreviated; tape uses these). */
export const TAPE_KIND_LABEL: Record<TapeKind, string> = {
  ABSORPTION: 'ABSORB',
  SWEEP: 'SWEEP',
  LARGE_TRADE: 'LARGE',
  LARGE_TRADE_FT: 'FT',
  LIQUIDITY_MARKER: 'LIQUIDITY',
  LEVEL_REACTION: 'REACTION',
  EPISODE: 'EPISODE',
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
  /** the DETAIL column: what is left once the five columns have taken their own. */
  detail: string;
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

function normAbsorptionLike(kind: 'ABSORPTION' | 'SWEEP', raw: Record<string, unknown>): TapeEvent | null {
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
    detail: `impact ${impact === null ? '—' : impact.toFixed(2)}`,
    bold: false,
    ftOrig: null,
    terminal: null,
  };
}

function normLargeTrade(raw: Record<string, unknown>): TapeEvent | null {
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
    detail: `≥${n(threshold)}`,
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
    detail: `${stage} · from #${origStr}`,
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
  // The delta keeps its SIGN here even though SIZE now has a column, because that
  // column shows `Math.abs(volume_delta)` so the MIN SIZE filter can rank it.
  // Without the sign nothing on the row separates liquidity added from pulled.
  let detail = `Δ${vd === null ? '—' : fmtDeltaFull(vd)} · ${sizeBucket ?? '—'}`;
  if (atLevel) detail += ' · AT LEVEL';
  return {
    id: `${String(raw.timestamp)}+${String(raw.price_level)}+${eventType}`,
    kind: 'LIQUIDITY_MARKER',
    ts,
    px,
    size: vd === null ? null : Math.abs(vd),
    side,
    badgeLabel: eventType,
    badgeVariant: variant,
    detail,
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
  // Unchanged by the column split: a reaction is side-less, size-less and carries a
  // constant badge, so its whole identity is the level kind, the tier and the state
  // transition. Nothing here duplicates a column.
  let detail = `${kind ?? '—'} ${tier ?? '—'} · ${prev ?? '—'}→${state}`;
  if (outcome !== null) detail += ` · ${outcome}`;
  if (naked) detail += ' · NAKED';
  return {
    id: `${String(raw.ts)}+${String(raw.level_price)}+${state}`,
    kind: 'LEVEL_REACTION',
    ts,
    px,
    size: null, // size-less → always passes the MIN SIZE filter
    side: null,
    badgeLabel: TAPE_KIND_LABEL.LEVEL_REACTION,
    badgeVariant: variant,
    detail,
    bold: false,
    ftOrig: null,
    terminal: state === 'S1_CONFIRMED' ? 'HELD' : state === 'S2_CONFIRMED' ? 'BROKEN' : null,
  };
}

/** `180` → `3m00s`, `45` → `45s`, `null` → `—`. Two branches, no hours case. */
function dur(seconds: number | null): string {
  if (seconds === null) return '—';
  const whole = Math.round(seconds);
  if (whole < 60) return `${whole}s`;
  return `${Math.floor(whole / 60)}m${String(whole % 60).padStart(2, '0')}s`;
}

/**
 * `[[phase, iso], ...]` → `SWEPT→RECLAIMED`; anything else → `—`. The empty-array
 * case needs no clause of its own: it falls out of the name count below, which
 * also covers a chain of malformed pairs.
 */
function phaseChain(raw: unknown): string {
  if (!Array.isArray(raw)) return '—';
  const names = raw.map((t) => (Array.isArray(t) ? str(t[0]) : null)).filter((n): n is string => n !== null);
  return names.length === 0 ? '—' : names.join('→');
}

function normEpisode(raw: Record<string, unknown>): TapeEvent | null {
  const ts = finiteNumber(raw.ts);
  const px = finiteNumber(raw.level_price);
  const episodeType = str(raw.episode_type);
  if (ts === null || raw.level_price === undefined || episodeType === null) return null;
  const side = str(raw.side);
  const verdict = str(raw.verdict);
  // The verdict decides the colour and the side only picks which way. `side` is
  // LONG/SHORT here, so `sideVariant` (which regexes buy/sell) would return neut
  // for every episode ever emitted and render the whole kind grey. INVALIDATED
  // and EXPIRED stay neutral on purpose: episodes/events.py rules that an
  // invalidated pattern counts AGAINST itself, not in favour of the other side,
  // so painting an invalidated LONG bear would show a short the detector never
  // gave.
  let variant: BadgeVariant = 'neut';
  if (verdict === 'PROMOTED') {
    if (side === 'LONG') variant = 'bull';
    else if (side === 'SHORT') variant = 'bear';
  }
  return {
    id: `${String(raw.ts)}+${String(raw.level_price)}+${episodeType}`,
    kind: 'EPISODE',
    ts,
    px,
    size: null, // size-less → always passes the MIN SIZE filter
    side,
    badgeLabel: episodeType,
    badgeVariant: variant,
    detail: `${verdict ?? '—'} · ${dur(finiteNumber(raw.duration_seconds))} · ${phaseChain(raw.transitions)}`,
    bold: false,
    ftOrig: null,
    terminal: null,
  };
}

/**
 * Normalize one wire shape (live event or history row) into a `TapeEvent`.
 * Display-independent: no price decimals, so a HELLO decimals change re-renders
 * the PRICE column and re-derives nothing here.
 */
export function normalizeTapeEvent(kind: TapeKind, raw: Record<string, unknown>): TapeEvent | null {
  switch (kind) {
    case 'ABSORPTION':
    case 'SWEEP':
      return normAbsorptionLike(kind, raw);
    case 'LARGE_TRADE':
      return normLargeTrade(raw);
    case 'LARGE_TRADE_FT':
      return normLargeTradeFt(raw);
    case 'LIQUIDITY_MARKER':
      return normLiquidityMarker(raw);
    case 'LEVEL_REACTION':
      return normLevelReaction(raw);
    case 'EPISODE':
      return normEpisode(raw);
  }
}

/** Newest-first by ts epoch (stable). */
export function sortTapeNewestFirst(rows: TapeEvent[]): TapeEvent[] {
  return rows.sort((a, b) => b.ts - a.ts);
}
