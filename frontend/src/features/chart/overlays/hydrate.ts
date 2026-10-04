/**
 * Overlay historical hydrate (backfill plan Phase B, mapped to v2). Merges
 * `get_history` rows for the eight chart-overlay domains into the SAME live overlay
 * rings/maps (`OverlayLiveData`) that `useOverlayData`'s subscribe callbacks mutate,
 * keyed on the SAME identities the live path dedups on (D-H9) — so a hydrated row and
 * its live/replay-buffer twin never double-render.
 *
 * The real backend serializes each row's `ts`/`timestamp` as an ISO-8601 string
 * (history_api `_iso`/`isoformat`); the LIVE tape gets ISO→epoch coercion for free at
 * the worker boundary (`services/ws/protocol` EPOCH_FIELDS), but history-reply rows do
 * NOT — so we run every batch through `lib/historyRow.normalizeHistoryRows` (the same
 * `Math.round(Date.parse/1000)` the worker applies), giving hydrate + live one numeric
 * epoch shape so `(ts, price, side)` identities match. Rows arrive ascending; each ring
 * is bulk-merged, re-sorted by ts, and trimmed newest-at-cap (a >cap window keeps the
 * newest; the caps never grow — D-H5).
 */

import { finiteNumber, isArray, isObject } from '../../../lib/guard';
import { historyRowKey, nextHistoryCursor, normalizeHistoryRows } from '../../../lib/historyRow';
import type { ContractHistoryDomain } from '../../../types/history';
import { parsePriorDay } from '../../../types/guards';
import {
  mergeRingNewest,
  putKeyLevel,
  RING_CAPS,
  sameReaction,
  drawsReactionPin,
  absorptionTs,
  type EventPinLive,
  type LargeTradeLive,
  type MarkerLive,
  type OverlayLiveData,
  type ReactionPinLive,
} from './data';
import { roundToTick } from './format';
import { tapeMark } from './tradeMarks';
import { deriveBinWidth, parseVpBins } from './vpProfile';

/** A key-level history batch reads the widest client cap; the ring domains read their
 *  own ring cap (a full day may exceed it — the newest survive), large trades excepted. */
const KEY_LEVEL_LIMIT = 48;
// 500 rows are about 85 KiB, under half the server's 240 KiB reply trim, so the trim can't
// make a full page look short (D623).
const LARGE_TRADE_PAGE = 500;

export interface OverlayDomainSpec {
  domain: ContractHistoryDomain;
  /** raw wire cursor field (D-H2 raw epoch: `ts` vs `timestamp`). */
  cursor: string;
  /** per-request row cap: the client ring/map cap, or the page size where `maxRows` is set. */
  limit: number;
  /** Set where a window can exceed one request: the hydrate pages older, `limit` rows a
   *  request, until a short page or this many rows (`fetchOverlayPages`). */
  maxRows?: number;
  /** latest-snapshot domain (volume profile) — fetched only on the forward hydrate,
   *  never on an older scroll-back span. */
  latestOnly?: boolean;
  /** D383 — the request MUST carry `params.min_volume` off the MIN PRINT SIZE gear, and
   *  is skipped outright while that gear sits at its OFF sentinel of 0. Every other domain
   *  here is a backend PRODUCT, already floored by the config that mints it; `public.trades`
   *  is the raw tape and has no floor of its own, so an unfloored span is every print of
   *  the session. The server rejects a `trades` request that omits it rather than serving
   *  that (`history_api.get_history`). */
  gearFloored?: boolean;
}

/** The eight overlay-hydrate domains (verified against history_api normalizers +
 *  the `useOverlayData` live parsers). `large_trade_fts` is NOT one of them: the chart's
 *  follow-through star was removed 2026-09-04, and the orderflow tape fetches that domain
 *  on its own path (`useOrderflowHistory`), so the domain itself stays. */
export const OVERLAY_DOMAINS: readonly OverlayDomainSpec[] = [
  { domain: 'large_trades', cursor: 'ts', limit: LARGE_TRADE_PAGE, maxRows: RING_CAPS.largeTrade },
  { domain: 'trades', cursor: 'ts', limit: RING_CAPS.ring, gearFloored: true },
  { domain: 'absorption', cursor: 'timestamp', limit: RING_CAPS.ring },
  { domain: 'sweeps', cursor: 'timestamp', limit: RING_CAPS.ring },
  { domain: 'liquidity_markers', cursor: 'timestamp', limit: RING_CAPS.marker },
  { domain: 'level_reactions', cursor: 'ts', limit: RING_CAPS.ring },
  { domain: 'liquidity_levels', cursor: 'timestamp', limit: KEY_LEVEL_LIMIT },
  // limit 2, not 1: this domain resolves by ROOT prefix (`GC%`), so a roll day carries two
  // rows for one date, the retired contract's partial and the active one's. The server
  // picks between them with `_dedup_date_rows` (higher volume wins) AFTER the SQL limit has
  // already truncated, so a limit of 1 hands back an arbitrary one of the pair. Two is the
  // width of the overlap: one roll writes one extra row per date.
  { domain: 'volume_profile', cursor: 'ts', limit: 2, latestOnly: true },
];

/** What the hydrate knows about the session the chart is showing.
 *
 *  Both fields gate the volume-profile snapshot, and the date alone is not enough: a roll
 *  writes a PARTIAL profile for the RETIRED contract stamped with the CURRENT date
 *  (`main.py` `_on_instrument_change`), so a date match is not a session match. */
export interface HydrateSession {
  /** midnight-UTC epoch of the house trade date (18:00 ET) of the chart's newest bar. */
  tradeDate: number;
  /** the active contract, bare (`GCZ6`), which is what `volume_profile_snapshots
   *  .instrument` holds. Null before facts arrive; the contract check is then skipped
   *  rather than failing closed, since an unknown contract cannot tell a match from a
   *  mismatch and refusing on it would blank the band for the whole session. */
  contract: string | null;
}

function sideBS(side: unknown): 'B' | 'S' {
  return typeof side === 'string' && /sell/i.test(side) ? 'S' : 'B';
}

/** STACKING → up/bull mark, PULLING → down/bear mark; any other event_type → skip. */
function markerSide(eventType: unknown): 'stack' | 'pull' | null {
  if (eventType === 'STACKING') return 'stack';
  if (eventType === 'PULLING') return 'pull';
  return null;
}

/** Rows off the wire are objects; the reply's `rows` may be absent/malformed. */
function rowsOf(reply: unknown): Record<string, unknown>[] {
  return isObject(reply) && isArray(reply.rows) ? (reply.rows as Record<string, unknown>[]) : [];
}

/**
 * Page one domain older across its window: `spec.limit` rows a request, until a page comes
 * back short, brings nothing new, or `spec.maxRows` rows are held. The cursor re-reads the
 * boundary second (`nextHistoryCursor`), so repeats are dropped by `historyRowKey`. A page
 * that fails after the first keeps the pages already read.
 */
export async function fetchOverlayPages(
  fetchPage: (before: number) => Promise<unknown>,
  spec: OverlayDomainSpec,
  before: number,
): Promise<{ rows: Record<string, unknown>[] }> {
  const maxRows = spec.maxRows ?? spec.limit;
  const seen = new Set<string>();
  let all: Record<string, unknown>[] = [];
  let cursor = before;
  while (all.length < maxRows) {
    let reply: unknown;
    try {
      reply = await fetchPage(cursor);
    } catch (err) {
      if (all.length === 0) throw err;
      break;
    }
    const page = rowsOf(reply);
    const fresh = page.filter((row) => {
      const key = historyRowKey(row);
      if (seen.has(key)) return false;
      seen.add(key);
      return true;
    });
    all = [...fresh, ...all];
    if (page.length < spec.limit || fresh.length === 0) break;
    const next = nextHistoryCursor(page[0], spec.cursor);
    if (next === null) break;
    cursor = next;
  }
  return { rows: all };
}

/**
 * Merge one domain's history reply into the overlay data. `tickSize` rounds level/naked
 * keys exactly as the live path does. Returns true if any row was applied (drives the
 * one recompose/redraw per batch). Malformed rows are skipped (never coerced), matching
 * the live subscribe guards field-for-field.
 */
export function applyOverlayHistory(
  data: OverlayLiveData,
  domain: ContractHistoryDomain,
  reply: unknown,
  tickSize: number,
  session: HydrateSession,
): boolean {
  const raw = rowsOf(reply);
  if (raw.length === 0) return false;
  switch (domain) {
    case 'large_trades':
      return applyLargeTrades(data, raw);
    case 'trades':
      return applyTrades(data, raw);
    case 'absorption':
      return applyEventPins(data, 'absorption', raw);
    case 'sweeps':
      return applyEventPins(data, 'sweeps', raw);
    case 'liquidity_markers':
      return applyMarkers(data, raw);
    case 'level_reactions':
      return applyReactions(data, raw, tickSize);
    case 'liquidity_levels':
      return applyKeyLevels(data, raw, tickSize);
    case 'volume_profile':
      return applyVolumeProfile(data, raw, session);
    default:
      return false;
  }
}

function applyLargeTrades(data: OverlayLiveData, raw: Record<string, unknown>[]): boolean {
  const rows = normalizeHistoryRows(raw, 'ts');
  const incoming: LargeTradeLive[] = [];
  for (const r of rows) {
    const px = finiteNumber(r.price);
    const vol = finiteNumber(r.volume);
    const ts = finiteNumber(r.ts);
    const tradeId = r.trade_id;
    if (px === null || vol === null || ts === null) continue;
    if (typeof tradeId !== 'string' && typeof tradeId !== 'number') continue;
    incoming.push({
      ts,
      tradeId,
      price: px,
      volume: vol,
      side: sideBS(r.side),
      threshold: finiteNumber(r.threshold) ?? Infinity,
    });
  }
  if (incoming.length === 0) return false;
  // Keyed, not `mergeRingNewest`: its pairwise scan took 195 ms on a 4,151-alert window (D623).
  const ring = data.largeTrades;
  const held = new Set(ring.map((m) => m.tradeId));
  for (const m of incoming) {
    if (held.has(m.tradeId)) continue;
    held.add(m.tradeId);
    ring.push(m);
  }
  ring.sort((a, b) => a.ts - b.ts);
  if (ring.length > RING_CAPS.largeTrade) ring.splice(0, ring.length - RING_CAPS.largeTrade);
  return true;
}

/**
 * D383 — raw tape into its own ring. Same wire shape as a large trade minus `threshold`,
 * because there is no threshold: a `public.trades` row cleared nothing to get there, and the
 * drawing floor was the request's `min_volume`.
 *
 * `threshold` is therefore Infinity rather than the requested floor, and that is the whole
 * of the separation between the two rings. `overlayFloors.observe` rejects a non-finite
 * value, so a tape row cannot publish itself as the backend gate; `largeTrades.ts` sizes its
 * enlarged label on `volume >= 3 * threshold`, so a tape row never claims one.
 */
function applyTrades(data: OverlayLiveData, raw: Record<string, unknown>[]): boolean {
  const rows = normalizeHistoryRows(raw, 'ts');
  const incoming: LargeTradeLive[] = [];
  for (const r of rows) {
    const px = finiteNumber(r.price);
    const vol = finiteNumber(r.volume);
    const ts = finiteNumber(r.ts);
    const tradeId = r.trade_id;
    if (px === null || vol === null || ts === null) continue;
    if (typeof tradeId !== 'string' && typeof tradeId !== 'number') continue;
    incoming.push(tapeMark({ ts, tradeId, price: px, volume: vol, side: sideBS(r.side) }));
  }
  if (incoming.length === 0) return false;
  // `trade_id` is part of the trades PRIMARY KEY, so it is the ring's own identity. It is
  // NOT an identity ACROSS the rings: the two tables mint ids from independent counters and
  // share none, which is why the draw path partitions on volume instead (`tradeMarks.ts`).
  mergeRingNewest(data.trades, incoming, RING_CAPS.ring, (a, b) => a.tradeId === b.tradeId, (m) => m.ts);
  return true;
}

function applyEventPins(
  data: OverlayLiveData,
  key: 'absorption' | 'sweeps',
  raw: Record<string, unknown>[],
): boolean {
  const rows = normalizeHistoryRows(raw, 'timestamp');
  const incoming: EventPinLive[] = [];
  for (const r of rows) {
    const px = finiteNumber(r.price_level);
    const vol = finiteNumber(r.volume);
    // Branch on the DOMAIN, not on which field the row happens to carry, so putting
    // `last_trade_time` on the sweep wire later cannot move the diamond by accident. The
    // sweep control measured no scan lag worth correcting: ES p50 1.58 s (D456).
    const ts = key === 'absorption' ? absorptionTs(r) : finiteNumber(r.timestamp);
    if (px === null || vol === null || ts === null) continue;
    incoming.push({ ts, price: px, side: sideBS(r.side), volume: vol });
  }
  if (incoming.length === 0) return false;
  mergeRingNewest(
    data[key],
    incoming,
    RING_CAPS.ring,
    (a, b) => a.ts === b.ts && a.price === b.price && a.side === b.side,
    (p) => p.ts,
  );
  return true;
}

function applyMarkers(data: OverlayLiveData, raw: Record<string, unknown>[]): boolean {
  const rows = normalizeHistoryRows(raw, 'timestamp');
  const incoming: MarkerLive[] = [];
  for (const r of rows) {
    const side = markerSide(r.event_type);
    const px = finiteNumber(r.price_level);
    const ts = finiteNumber(r.timestamp);
    if (side === null || px === null || ts === null) continue;
    incoming.push({
      ts,
      price: px,
      side,
      volumeDelta: finiteNumber(r.volume_delta) ?? 0,
      atKeyLevel: r.at_key_level === true,
    });
  }
  if (incoming.length === 0) return false;
  mergeRingNewest(
    data.markers,
    incoming,
    RING_CAPS.marker,
    (a, b) => a.ts === b.ts && a.price === b.price && a.side === b.side,
    (m) => m.ts,
  );
  return true;
}

const str = (v: unknown): string => (typeof v === 'string' ? v : '');

function applyReactions(data: OverlayLiveData, raw: Record<string, unknown>[], tickSize: number): boolean {
  const rows = normalizeHistoryRows(raw, 'ts');
  const incoming: ReactionPinLive[] = [];
  // The shading and the ring move independently, so a page of purely housekeeping rows
  // still dressed the naked map and the caller has to hear about it.
  let touched = false;
  for (const r of rows) {
    const px = finiteNumber(r.level_price);
    const ts = finiteNumber(r.ts);
    if (px === null || ts === null) continue;
    // naked map keyed by rounded price (idempotent); never clobber a NEWER live/replay
    // value with an older hydrated one.
    const roundedKey = roundToTick(px, tickSize);
    const cur = data.naked.get(roundedKey);
    if (!cur || ts >= cur.ts) {
      data.naked.set(roundedKey, { ts, naked: r.naked === true });
      touched = true;
    }
    // Same whitelist as the live handler, on the two fields persistence keeps.
    // `kind` is the level's role; renamed on the pin because `MarkHit.kind` already
    // means which mark this is. Blank where the row omitted one: the card drops the
    // segment rather than rendering an empty tier.
    if (drawsReactionPin(r.state, r.outcome)) {
      incoming.push({ ts, price: px, tier: str(r.tier), role: str(r.kind), state: str(r.state) });
    }
  }
  if (incoming.length === 0) return touched;
  // Reactions dedup on rounded price + a bounded ts tolerance (NOT exact ts): the
  // hydrated `ts` (created_at) skews ~1-2s from the live/replay twin's event.timestamp
  // (see sameReaction / REACTION_TS_TOLERANCE_S). ONLY the reactions ring uses this.
  mergeRingNewest(data.reactions, incoming, RING_CAPS.ring, (a, b) => sameReaction(a, b, tickSize), (p) => p.ts);
  return true;
}

function applyKeyLevels(data: OverlayLiveData, raw: Record<string, unknown>[], tickSize: number): boolean {
  // Ascending → newest history rows inserted last (putKeyLevel moves a re-set key to
  // newest and evicts the oldest at cap), same rounding/tick idiom as the live path.
  const rows = normalizeHistoryRows(raw, 'timestamp');
  let any = false;
  for (const r of rows) {
    const px = finiteNumber(r.price_zone);
    if (px === null) continue;
    putKeyLevel(
      data.keyLevels,
      roundToTick(px, tickSize),
      {
        price: px,
        role: typeof r.role === 'string' ? r.role : 'contested',
        persistencePct: finiteNumber(r.persistence_pct) ?? 0,
        // history normalizer carries avg_volume (history_api normalize_key_level_history).
        avgVolume: finiteNumber(r.avg_volume),
      },
      // hydrated rows carry the cursor ts — the zone's earliest in-window appearance
      // (min-wins) anchors the liquidity line's left end.
      data.keyLevelsFirstSeen,
      finiteNumber(r.timestamp),
      data.keyLevelsSamples,
    );
    any = true;
  }
  return any;
}

function applyVolumeProfile(
  data: OverlayLiveData,
  raw: Record<string, unknown>[],
  session: HydrateSession,
): boolean {
  const rows = normalizeHistoryRows(raw, 'ts');
  const newest = rows.length > 0 ? rows[rows.length - 1] : null; // ascending → last is newest
  if (!newest) return false;
  // The house VP bin width, from the snapshot's per-bin distribution. It was the ONLY
  // frontend source of the grid step until VP/DP V1 put `price_buckets` on the live
  // VOLUME_PROFILE frame too, and the snapshot is still the source used here because
  // hydrate runs before the first live frame arrives. Feeds the non-SESSION client profile
  // (round-3 FIX 4); a null keeps the prior value.
  // Taken BEFORE the two checks below, and from the newest row whatever session or contract
  // it belongs to. The step is the VOLUME PROFILE's own `cluster_ticks * tick_size` per
  // PRODUCT, so every contract of one product shares it. It no longer moves under a running
  // session: a bucket width typed into the Telegram key-levels thread re-tunes the heatmap's
  // clustering and SKIPS a profile that owns its width (D267), and all three products own
  // theirs (D268). It still changes on a template edit plus a restart, so a refused row gives
  // the step the backend last published rather than a constant.
  const binWidth = deriveBinWidth(newest.price_buckets);
  if (binWidth !== null) data.vpBinWidth = binWidth;
  // A snapshot is written once a day, so for most of a session the newest one available is
  // the LAST session's, at last session's prices. Drawing that as the current profile put
  // the band out of range on first load until the live frame replaced it seconds later.
  // The row is date-keyed, so truncating its epoch to the UTC day reads its date back.
  const rowTs = finiteNumber(newest.ts);
  if (rowTs === null || Math.floor(rowTs / 86400) * 86400 !== session.tradeDate) {
    return binWidth !== null;
  }
  // And the date is not the whole of it. A roll writes a partial profile for the RETIRED
  // contract stamped with the CURRENT date, so a row can pass the check above and still be
  // the wrong instrument. The PER-ROW `instrument` is the contract; the reply's top-level
  // one is the root (`GC`) and cannot answer this.
  if (session.contract !== null && newest.instrument !== session.contract) {
    return binWidth !== null;
  }
  const poc = finiteNumber(newest.poc);
  const vah = finiteNumber(newest.vah);
  const val = finiteNumber(newest.val);
  const sh = finiteNumber(newest.session_high);
  const sl = finiteNumber(newest.session_low);
  // Match the live VOLUME_PROFILE guard exactly: the extremes frame the profile and a frame
  // without them is unusable, but a withheld band still has honest bins, so the band alone
  // going null must not cost the distribution. History omits `prior_day`; that stays tolerated.
  if (sh === null || sl === null) return false;
  const prior = parsePriorDay(newest.prior_day);
  data.vp = {
    poc,
    vah,
    val,
    sessionHigh: sh,
    sessionLow: sl,
    priorDay: prior ? { poc: prior.poc, vah: prior.vah, val: prior.val } : null,
    bins: parseVpBins(newest.price_buckets),
  };
  return true;
}
