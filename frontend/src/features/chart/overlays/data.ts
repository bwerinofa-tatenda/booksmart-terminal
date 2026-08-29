/**
 * The mutable live-overlay state the chart draw pass reads (§5 P4b "Wire live
 * overlay data"). Held in a ref by `useOverlayData` — NEVER in React state (§0
 * lesson) — and mutated in place by the WS subscribe callbacks. Composition
 * (`compose.ts`) + the registered draw overlays (`largeTrades.ts`/`pins.ts`) read
 * this snapshot each recompose / draw.
 *
 * Rings are bounded newest-last; keyed maps de-dup by rounded price so a live
 * replay/reconnect burst is idempotent (§0 dedup lesson).
 */

import type { LadderBuckets } from '../../../types/events';
import { toEpochSeconds } from '../aggregate';
import { roundToTick } from './format';

/** One resting-size observation of a liquidity zone (heatline sample). */
export interface LiqSample {
  ts: number;
  vol: number;
}

/** A live LIQUIDITY_KEY_LEVEL zone (latest per rounded price). */
export interface KeyLevelLive {
  price: number;
  role: string; // support | resistance | contested
  persistencePct: number; // 0..1
  /** resting size at the zone (wire `avg_volume`); null/absent → label shows %-only. */
  avgVolume?: number | null;
}

/** One bin of a volume profile, ascending by price when it appears in a list.
 *  `volume` is buy + sell and `delta` is buy - sell, converted at whichever boundary
 *  produced the bin, so nothing downstream has to know the wire's two-field shape. */
export interface VpBin {
  price: number;
  volume: number;
  delta: number;
}

/** Latest VOLUME_PROFILE structural levels. */
export interface VpLive {
  /** Null while the tracker withholds the value area below `min_occupied_bins`. The bins are
   *  published ungated, so a null band must not take them with it (`tracker.py:304-306`). */
  poc: number | null;
  vah: number | null;
  val: number | null;
  sessionHigh: number;
  sessionLow: number;
  priorDay: { poc: number; vah: number; val: number } | null;
  /** The per-bin distribution behind the levels above. Always an array, empty when the
   *  producer has none, so a consumer never has to distinguish absent from empty. */
  bins: VpBin[];
}

/** A prior-session daily bar high/low (PDH/PDL/weekly composition). `time` (epoch
 *  seconds) lets the composer drop the current session's row if the server ever
 *  includes it; absent time → treated as a prior completed day (kept). */
export interface DailyLevel {
  high: number;
  low: number;
  time?: number;
}

/** Latest LEVEL_REACTION naked flag per rounded level price. */
export interface NakedEntry {
  ts: number;
  naked: boolean;
}

/** A COB resting block (COB_SNAPSHOT.blocks). */
export interface CobBlockLive {
  price: number;
  size: number;
}

/** A liquidity STACKING/PULLING marker. */
export interface MarkerLive {
  ts: number;
  price: number;
  side: 'stack' | 'pull';
  volumeDelta: number;
  atKeyLevel: boolean;
}

/** A large trade (D10-sized bubble). */
export interface LargeTradeLive {
  ts: number;
  tradeId: string | number;
  price: number;
  volume: number;
  side: 'B' | 'S';
  threshold: number;
}

/** An absorption/sweep event pin (side-colored square/diamond). */
export interface EventPinLive {
  ts: number;
  price: number;
  side: 'B' | 'S';
  volume: number;
}

/** A level-reaction pin (warn flag-triangle). */
export interface ReactionPinLive {
  ts: number;
  price: number;
  /** `A` | `B` | `C`, the level's size tier. */
  tier: string;
  /** `support` | `resistance`, and `unknown` where the level has no side
   *  (`level_reaction.py:359`). The wire calls it `kind`; renamed here because
   *  `MarkHit.kind` already means which mark this is. */
  role: string;
  /** The FSM state verbatim, terminal or in-progress. `reactionBadge` is the only
   *  thing that turns it into a word, so a new state renders rather than crashing. */
  state: string;
}

/** A signal pin (direction-colored circle) — populated in P9 (needs a price). */
export interface SignalPinLive {
  ts: number;
  price: number;
  dir: 'B' | 'S';
  /** Terminal-INVALIDATED: still drawn, at reduced alpha (D75). The chart is the
   *  record of what was called and how it resolved, so an invalidated call is
   *  de-emphasised rather than erased. */
  invalidated: boolean;
}

/**
 * An episode-emission bias mark. Drawn in the bottom pad band at a time only, never
 * at a price, because an emission is a reading and not a tradeable call.
 *
 * Separate from `SignalPinLive` rather than a flag on it: the two differ in where they
 * are drawn, what they may be coloured, and whether a trader may act on them.
 */
export interface BiasPinLive {
  ts: number;
  /** the signal code, and the dedup key: unique per emission. */
  code: string;
  side: 'B' | 'S';
  conviction: number | null;
  threshold: number | null;
  /** the confirming level. Feeds the L4 tether ONLY, never a pin price (H7). */
  levelPrice: number | null;
  episodeType: string | null;
  confirmingAt: number | null;
}

const KEY_LEVEL_CAP = 48;
const LIQ_SAMPLE_CAP = 200; // per-zone (ts, vol) ring — heatline + lifespan source
const MARKER_CAP = 400;
const RING_CAP = 250; // per-type pins + large trades (§5 P4b "ring buffer 250/type")
const FT_ID_CAP = 4096; // bound the FT-id dedup set (cleared on product change; capped so a long session can't leak). >> the 250 large-trade ring, so an id is never evicted while its trade is still visible.

export interface OverlayLiveData {
  keyLevels: Map<number, KeyLevelLive>;
  /** Earliest ts (epoch s) each zone (rounded-price key) appeared in the loaded
   *  window — hydrated rows + live frames, min-wins. Anchors the liquidity line's
   *  left end ("first appeared on the chart"); durable book-side first-seen needs
   *  the flagged backend `first_seen_at` field. Kept in lockstep with `keyLevels`
   *  (evicted/cleared together). */
  keyLevelsFirstSeen: Map<number, number>;
  /** Per-zone (rounded-price key) resting-size samples over time — hydrated rows +
   *  live frames, ascending ts, deduped per ts, capped at LIQ_SAMPLE_CAP (oldest
   *  dropped). Feeds the liquidity heatline + the history-layer lifespans. Kept in
   *  lockstep with `keyLevels` (evicted/cleared together). */
  keyLevelsSamples: Map<number, LiqSample[]>;
  vp: VpLive | null;
  /** house VP bin width (cluster_ticks × tick_size), captured from a hydrated snapshot's
   *  price_buckets — feeds the non-SESSION client profile (round-3 FIX 4). */
  vpBinWidth: number | null;
  dailyRows: DailyLevel[];
  naked: Map<number, NakedEntry>;
  cobBlocks: CobBlockLive[];
  /** latest OPTIONS_LADDER DTE buckets (GEX walls/zero-γ per scope). */
  buckets: LadderBuckets | null;
  markers: MarkerLive[];
  largeTrades: LargeTradeLive[];
  /** D383 - raw tape at the trader's drawing floor, which can sit BELOW the alert gate
   *  that fills `largeTrades`. A separate ring rather than a widening of that one: these
   *  rows cleared no gate, carry no threshold, and share no `trade_id` with it. The two
   *  are composed for drawing by `partitionMarks` (`tradeMarks.ts`), never merged. Empty
   *  unless the MIN PRINT SIZE gear is set, which is what keeps the default profile
   *  byte-identical to the pre-D383 chart. */
  trades: LargeTradeLive[];
  ftIds: Set<string | number>;
  absorption: EventPinLive[];
  sweeps: EventPinLive[];
  reactions: ReactionPinLive[];
  signals: SignalPinLive[];
  bias: BiasPinLive[];
}

export function createOverlayData(): OverlayLiveData {
  return {
    keyLevels: new Map(),
    keyLevelsFirstSeen: new Map(),
    keyLevelsSamples: new Map(),
    vp: null,
    vpBinWidth: null,
    dailyRows: [],
    naked: new Map(),
    cobBlocks: [],
    buckets: null,
    markers: [],
    largeTrades: [],
    trades: [],
    ftIds: new Set(),
    absorption: [],
    sweeps: [],
    reactions: [],
    signals: [],
    bias: [],
  };
}

/** Clear all live overlay state (product switch / unmount). */
export function resetOverlayData(d: OverlayLiveData): void {
  d.keyLevels.clear();
  d.keyLevelsFirstSeen.clear();
  d.keyLevelsSamples.clear();
  d.vp = null;
  d.vpBinWidth = null;
  d.dailyRows = [];
  d.naked.clear();
  d.cobBlocks = [];
  d.buckets = null;
  d.markers = [];
  d.largeTrades = [];
  d.trades = [];
  d.ftIds.clear();
  d.absorption = [];
  d.sweeps = [];
  d.reactions = [];
  d.signals = [];
  d.bias = [];
}

/**
 * Push onto a bounded ring only if no item with the same identity is already
 * present (§0 dedup lesson) — so a reconnect ring-buffer REPLAY doesn't double
 * insert visible marks / consume the ring cap with duplicates. Scans the ring
 * (bounded, small caps) newest-first. Returns true if inserted, false on a dup.
 */
export function pushRingUnique<T>(
  ring: T[],
  item: T,
  cap: number,
  sameKey: (a: T, b: T) => boolean,
): boolean {
  for (let i = ring.length - 1; i >= 0; i--) {
    if (sameKey(ring[i], item)) return false;
  }
  ring.push(item);
  if (ring.length > cap) ring.splice(0, ring.length - cap);
  return true;
}

/**
 * Bulk-merge a historical batch into a bounded ring (D-H5 "bulk seed, never replay").
 * Union by identity — an item already present (a live/replay-buffer twin of a hydrated
 * row, same D-H9 identity) is dropped, so hydrate + live never double-render — then
 * re-sort ascending by `ts` and keep the NEWEST `cap` (a >cap window keeps the newest;
 * the caps never grow). In-place, mirroring `pushRingUnique`'s mutate style. `incoming`
 * is a fresh batch (no self-duplicates), so the O(n·m) identity scan stays small.
 */
export function mergeRingNewest<T>(
  ring: T[],
  incoming: readonly T[],
  cap: number,
  sameKey: (a: T, b: T) => boolean,
  tsOf: (item: T) => number,
): void {
  for (const item of incoming) {
    let dup = false;
    for (let i = ring.length - 1; i >= 0; i--) {
      if (sameKey(ring[i], item)) {
        dup = true;
        break;
      }
    }
    if (!dup) ring.push(item);
  }
  ring.sort((a, b) => tsOf(a) - tsOf(b));
  if (ring.length > cap) ring.splice(0, ring.length - cap);
}

/** Add an FT originating-trade id to the bounded dedup set (oldest-evicted at cap). */
export function addFtId(set: Set<string | number>, id: string | number): void {
  if (set.has(id)) return; // already tracked — no-op keeps dedup + insertion order stable
  set.add(id);
  if (set.size > FT_ID_CAP) {
    const oldest = set.values().next().value;
    if (oldest !== undefined) set.delete(oldest);
  }
}

/** Insert a keyed level, evicting the oldest key once the cap is exceeded. With
 *  `firstSeen`/`ts`, records the zone's earliest appearance (min-wins) and keeps the
 *  first-seen map in lockstep on eviction. */
export function putKeyLevel(
  map: Map<number, KeyLevelLive>,
  key: number,
  v: KeyLevelLive,
  firstSeen?: Map<number, number>,
  ts?: number | null,
  samples?: Map<number, LiqSample[]>,
): void {
  map.delete(key); // re-insert to move to newest (Map preserves insertion order)
  map.set(key, v);
  if (firstSeen && ts !== undefined && ts !== null) {
    const cur = firstSeen.get(key);
    if (cur === undefined || ts < cur) firstSeen.set(key, ts);
  }
  if (samples && ts !== undefined && ts !== null && v.avgVolume != null && Number.isFinite(v.avgVolume)) {
    let ring = samples.get(key);
    if (!ring) {
      ring = [];
      samples.set(key, ring);
    }
    // ascending-ts insert, dedup per ts (hydrate + live twins of one snapshot).
    if (ring.length === 0 || ts > ring[ring.length - 1].ts) {
      ring.push({ ts, vol: v.avgVolume });
    } else if (!ring.some((s) => s.ts === ts)) {
      ring.push({ ts, vol: v.avgVolume });
      ring.sort((a, b) => a.ts - b.ts);
    }
    if (ring.length > LIQ_SAMPLE_CAP) ring.splice(0, ring.length - LIQ_SAMPLE_CAP);
  }
  while (map.size > KEY_LEVEL_CAP) {
    const oldest = map.keys().next().value;
    if (oldest === undefined) break;
    map.delete(oldest);
    firstSeen?.delete(oldest);
    samples?.delete(oldest);
  }
}

export const RING_CAPS = { marker: MARKER_CAP, ring: RING_CAP } as const;

/**
 * LEVEL_REACTION dedup ts tolerance, seconds. The history normalizer serializes a
 * reaction's `ts` from the DB-WRITE time (`level_reactions.created_at`, stamped
 * `datetime.now()` at persist), while the live/replay frame carries `ts =
 * event.timestamp`. The two twins of ONE reaction therefore land ~1-2s apart
 * (created_at-vs-event-ts skew), so the reactions ring must NOT dedup on exact ts:
 * a hydrated pin and its live/replay twin at the same rounded level within this
 * window are the SAME reaction and must collapse to one. Reactions are terminal and
 * sparse, so two genuinely-distinct reactions at one rounded level inside this window
 * don't occur in practice. Applies ONLY to the reactions ring — every other overlay
 * domain keeps exact-identity dedup (their history/live `ts` share one event source).
 */
const REACTION_TS_TOLERANCE_S = 5;

/** Reactions-ring dedup identity (see {@link REACTION_TS_TOLERANCE_S}): same rounded
 *  level price AND |Δts| ≤ tolerance. `tickSize ≤ 0` falls back to raw-price equality. */
export function sameReaction(a: ReactionPinLive, b: ReactionPinLive, tickSize: number): boolean {
  return (
    Math.abs(a.ts - b.ts) <= REACTION_TS_TOLERANCE_S &&
    roundToTick(a.price, tickSize) === roundToTick(b.price, tickSize)
  );
}

/** The states whose ENTRY is a trade interacting with the level. The tracker's other
 *  transitions are housekeeping against the book's mid, so they move the level's own
 *  state without price having traded there. */
const DRAWN_REACTION_STATES = new Set(['TEST', 'REVERSAL_WATCH', 'BREAK_TEST']);

/**
 * Whether a level-reaction transition earns a pin on the chart.
 *
 * A whitelist rather than a blacklist, so a state added to the tracker later draws
 * nothing until it is named here. `outcome` carries the terminal S* scenario and is
 * null on every non-terminal transition (`serializers.py:717`), which admits all six
 * without enumerating them. Both fields survive persistence, unlike `prev_state`
 * (`history_api.py:411-413`), so the live and hydrate producers agree on the same row.
 */
export function drawsReactionPin(state: unknown, outcome: unknown): boolean {
  if (typeof outcome === 'string' && outcome.length > 0) return true;
  return typeof state === 'string' && DRAWN_REACTION_STATES.has(state);
}

/**
 * The x-anchor for an absorption square: the last aggressive print of the episode, with
 * the detector's own stamp as the fallback (D456).
 *
 * `timestamp` records when `_scan_deadlines` finalised the candidate, which trails the
 * tape by a median of 116 s on ES and by up to 1.8 h on three of four contracts, so it
 * put the square to the right of the event it marks. `last_trade_time` is NOT in
 * EPOCH_FIELDS on either wire boundary, so it arrives as an ISO string on the live path
 * and the hydrate path alike; `toEpochSeconds` is the same helper the chart already uses
 * for TRADE's `exchange_timestamp`, for the same reason. Both callers pass the raw row,
 * so this is the single place the fallback is decided.
 */
export function absorptionTs(row: { last_trade_time?: unknown; timestamp?: unknown }): number | null {
  return toEpochSeconds(row.last_trade_time) ?? toEpochSeconds(row.timestamp);
}
