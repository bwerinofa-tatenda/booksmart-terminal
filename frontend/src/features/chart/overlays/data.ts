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

/** A live LIQUIDITY_KEY_LEVEL zone (latest per rounded price). */
export interface KeyLevelLive {
  price: number;
  role: string; // support | resistance | contested
  persistencePct: number; // 0..1
}

/** Latest VOLUME_PROFILE structural levels. */
export interface VpLive {
  poc: number;
  vah: number;
  val: number;
  sessionHigh: number;
  sessionLow: number;
  priorDay: { poc: number; vah: number; val: number } | null;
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
}

/** A signal pin (direction-colored circle) — populated in P9 (needs a price). */
export interface SignalPinLive {
  ts: number;
  price: number;
  dir: 'B' | 'S';
}

const KEY_LEVEL_CAP = 48;
const MARKER_CAP = 400;
const RING_CAP = 250; // per-type pins + large trades (§5 P4b "ring buffer 250/type")
const FT_ID_CAP = 4096; // bound the FT-id dedup set (cleared on product change; capped so a long session can't leak). >> the 250 large-trade ring, so an id is never evicted while its trade is still visible.

export interface OverlayLiveData {
  keyLevels: Map<number, KeyLevelLive>;
  vp: VpLive | null;
  dailyRows: DailyLevel[];
  naked: Map<number, NakedEntry>;
  cobBlocks: CobBlockLive[];
  /** latest OPTIONS_LADDER DTE buckets (GEX walls/zero-γ per scope). */
  buckets: LadderBuckets | null;
  markers: MarkerLive[];
  largeTrades: LargeTradeLive[];
  ftIds: Set<string | number>;
  absorption: EventPinLive[];
  sweeps: EventPinLive[];
  reactions: ReactionPinLive[];
  signals: SignalPinLive[];
}

export function createOverlayData(): OverlayLiveData {
  return {
    keyLevels: new Map(),
    vp: null,
    dailyRows: [],
    naked: new Map(),
    cobBlocks: [],
    buckets: null,
    markers: [],
    largeTrades: [],
    ftIds: new Set(),
    absorption: [],
    sweeps: [],
    reactions: [],
    signals: [],
  };
}

/** Clear all live overlay state (product switch / unmount). */
export function resetOverlayData(d: OverlayLiveData): void {
  d.keyLevels.clear();
  d.vp = null;
  d.dailyRows = [];
  d.naked.clear();
  d.cobBlocks = [];
  d.buckets = null;
  d.markers = [];
  d.largeTrades = [];
  d.ftIds.clear();
  d.absorption = [];
  d.sweeps = [];
  d.reactions = [];
  d.signals = [];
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

/** Add an FT originating-trade id to the bounded dedup set (oldest-evicted at cap). */
export function addFtId(set: Set<string | number>, id: string | number): void {
  if (set.has(id)) return; // already tracked — no-op keeps dedup + insertion order stable
  set.add(id);
  if (set.size > FT_ID_CAP) {
    const oldest = set.values().next().value;
    if (oldest !== undefined) set.delete(oldest);
  }
}

/** Insert a keyed level, evicting the oldest key once the cap is exceeded. */
export function putKeyLevel(map: Map<number, KeyLevelLive>, key: number, v: KeyLevelLive): void {
  map.delete(key); // re-insert to move to newest (Map preserves insertion order)
  map.set(key, v);
  while (map.size > KEY_LEVEL_CAP) {
    const oldest = map.keys().next().value;
    if (oldest === undefined) break;
    map.delete(oldest);
  }
}

export const RING_CAPS = { marker: MARKER_CAP, ring: RING_CAP } as const;
