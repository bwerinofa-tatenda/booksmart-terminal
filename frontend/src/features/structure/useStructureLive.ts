/**
 * `useStructureLive` (§5 P7) — one subscription hub for the Structure dashboard.
 * Subscribes the active product's structure events and exposes the latest parsed
 * snapshot for the strip chips + every live module:
 *  - VOLUME_PROFILE → the live kv (POC/VAH/VAL/session hi-lo/value_area_pct/prior_day/hvns).
 *  - COB_SNAPSHOT   → resting blocks (KeyLevels BLK cross-ref).
 *  - LEVEL_REACTION → latest per `level_price` (KeyLevels NAKED cross-ref).
 *  - PRICE_TICK     → widens the 1-min buffer feeding SessionRanges, and carries the
 *                     last price the KeyLevels DIST column is derived against (B12).
 *
 * The 1-min buffer is SEEDED from a connection-gated `get_bars` page and only then
 * widened by live ticks. Accumulating from mount forward was the whole of the
 * operator's "no hi/lo/range" (2026-07-26): with the market shut nothing accumulates,
 * so all four sessions rendered "—" and the module said nothing at all.
 *
 * A 1s clock recomputes the session ranges (moving "now") and drives the KeyLevels
 * AGE re-render. Remounted per product via `key` (clean slate on switch).
 *
 * The snapshot AND the two accumulating buffers live per product OUTSIDE the component
 * (U17, operator 2026-07-27: "struct loads afresh every time it is clicked on"). The
 * rail navigates with `<Link>`, so leaving STRUCT threw away the reaction map and the
 * whole 1-min session buffer and every return re-paid for the `get_bars` seed behind an
 * empty module. Both had to move together: caching only the rendered rows would have
 * shown them for one frame and then had the 1s tick recompute them from an empty buffer.
 */

import { useEffect, useState } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import { finiteNumber, isArray, isObject, str } from '../../lib/guard';
import { normalizeHistoryRows } from '../../lib/historyRow';
import { createViewCache, registerViewCacheReset } from '../../lib/viewCache';
import { onEachConnect, runWhenConnected } from '../../services/datasource/connectionGate';
import { parseHvns, parsePriorDay } from '../../types/guards';
import { normalizeBarRows } from '../chart/aggregate';
import type { Hvn, PriorDay } from '../../types/events';
import type { ProductId } from '../../products/registry';
import type { SessionSpec } from '../../types/hello';
import { tradeDateLabel } from '../../products/tradingDay';
import { computeSessionRanges, type MinuteBar, type SessionRangeRow } from './sessionRanges';

const REACTION_CAP = 40;
const REACTION_SEED_LIMIT = 100;
/**
 * Bars to seed the session buffer with. `get_bars {limit}` is a count query — the
 * newest N stored 1-min bars, gap-aware — so at ONE bar per minute this can never
 * span less than N minutes of tape. 2000 > the 1440 minutes a trading day can hold,
 * which is what makes "the whole rendered day is covered" true by construction
 * rather than by luck: the only way to fall short is to exhaust stored history, and
 * `computeSessionRanges`'s coverage guard already dashes those sessions.
 */
const SESSION_BAR_LIMIT = 2000;
/**
 * Buffer retention, measured back from the NEWEST bar rather than from `now`. Anchoring
 * it to `now` deleted the entire seed the instant it landed on a weekend (Friday's bars
 * are >24h old by Sunday) — the buffer's job is to cover the day being RENDERED, and
 * that day is the newest one with bars. 48h keeps that day plus its predecessor's tail;
 * at one entry per minute the map is bounded at 2880 entries.
 */
const BUFFER_SECONDS = 48 * 3600;

export interface VpView {
  poc: number | null;
  pocVolume: number | null;
  pocDelta: number | null;
  vah: number | null;
  val: number | null;
  valueAreaPct: number | null;
  sessionHigh: number | null;
  sessionLow: number | null;
  hvns: readonly Hvn[];
  priorDay: PriorDay | null;
}

interface CobBlockView {
  price: number;
  size: number | null;
  side: string;
}

export interface ReactionView {
  levelPrice: number;
  kind: string;
  tier: string;
  state: string;
  outcome: string | null;
  naked: boolean;
  ts: number | null;
}

export interface StructureLive {
  vp: VpView | null;
  cobBlocks: readonly CobBlockView[];
  reactions: readonly ReactionView[];
  /** Newest known traded price — live PRICE_TICK, else the newest seeded bar's
   *  close. Feeds the key-level DIST derivation (B12). Null before either lands. */
  lastPrice: number | null;
  sessions: readonly SessionRangeRow[];
  /** Trade date the `sessions` rows describe, `YYYY-MM-DD`, ONLY when it is not the
   *  current trading day (the module labels it); null while it is. */
  sessionsFallbackDate: string | null;
  nowMs: number;
}

function parseVp(ev: Record<string, unknown>): VpView {
  return {
    poc: finiteNumber(ev.poc),
    pocVolume: finiteNumber(ev.poc_volume),
    pocDelta: finiteNumber(ev.poc_delta),
    vah: finiteNumber(ev.vah),
    val: finiteNumber(ev.val),
    valueAreaPct: finiteNumber(ev.value_area_pct),
    sessionHigh: finiteNumber(ev.session_high),
    sessionLow: finiteNumber(ev.session_low),
    hvns: parseHvns(ev.hvns) ?? [],
    priorDay: parsePriorDay(ev.prior_day),
  };
}

function parseBlocks(v: unknown): CobBlockView[] {
  if (!isArray(v)) return [];
  const out: CobBlockView[] = [];
  for (const raw of v) {
    if (!isObject(raw)) continue;
    const price = finiteNumber(raw.price);
    if (price === null) continue;
    out.push({ price, size: finiteNumber(raw.size), side: str(raw.side) ?? '' });
  }
  return out;
}

function parseReaction(ev: Record<string, unknown>): ReactionView | null {
  const levelPrice = finiteNumber(ev.level_price);
  const state = str(ev.state);
  if (levelPrice === null || state === null) return null;
  return {
    levelPrice,
    kind: str(ev.kind) ?? '—',
    tier: str(ev.tier) ?? '—',
    state,
    outcome: str(ev.outcome),
    naked: ev.naked === true,
    ts: finiteNumber(ev.ts),
  };
}

const EMPTY: StructureLive = {
  vp: null,
  cobBlocks: [],
  reactions: [],
  lastPrice: null,
  sessions: [],
  sessionsFallbackDate: null,
  nowMs: Date.now(),
};

/** Everything the modules render, minus the clock. Cached per product (U17). */
interface LiveSnapshot {
  vp: VpView | null;
  cobBlocks: readonly CobBlockView[];
  reactions: readonly ReactionView[];
  lastPrice: number | null;
  ranges: readonly SessionRangeRow[];
  fallbackDate: string | null;
}

const COLD: LiveSnapshot = {
  vp: null,
  cobBlocks: [],
  reactions: [],
  lastPrice: null,
  ranges: [],
  fallbackDate: null,
};

export const useStructureLiveCache = createViewCache<LiveSnapshot>();

function patchSnapshot(product: ProductId, p: Partial<LiveSnapshot>): void {
  const c = useStructureLiveCache.getState();
  c.put(product, { ...(c.entries[product] ?? COLD), ...p });
}

/**
 * The two accumulating buffers, per product. Plain Maps rather than cache entries
 * because they are mutated in place by every tick and every reaction frame — putting
 * them through a store would allocate a copy per PRICE_TICK for nothing, and nothing
 * renders off them directly.
 */
interface Buffers {
  /** latest reaction per `level_price`, insertion-ordered, capped. */
  reactions: Map<number, ReactionView>;
  /** minute epoch → extremes, feeding SessionRanges. */
  minutes: Map<number, { hi: number; lo: number }>;
  /**
   * Newest known price and the epoch SECONDS it is as of, feeding the key-level DIST
   * derivation (B12). Carried here rather than in the snapshot because a store write
   * per PRICE_TICK would re-render the whole dashboard several times a second; the 1s
   * clock publishes it, on the same cadence that already re-renders the AGE column.
   * Stamped so the two writers can be ordered: a live tick beats the bar seed on a
   * tie (the seed's stamp is the minute START, so any tick inside that minute is ≥ it).
   */
  price: { value: number; ts: number } | null;
}

const buffers = new Map<ProductId, Buffers>();

function buffersFor(product: ProductId): Buffers {
  let b = buffers.get(product);
  if (!b) {
    b = { reactions: new Map(), minutes: new Map(), price: null };
    buffers.set(product, b);
  }
  return b;
}

// The buffers now outlive an unmount by design, so a leftover would seed the next
// test. Cleared with the caches themselves, not by hand in each suite.
registerViewCacheReset(() => buffers.clear());

export function useStructureLive(
  product: ProductId,
  sessions: readonly SessionSpec[],
  /** `useMarketState().open` — only `false` demotes a clock-live session to CLOSED. */
  marketOpen: boolean | null = null,
  enabled = true,
): StructureLive {
  const ds = useDataSource();
  const snap = useStructureLiveCache((s) => s.entries[product]) ?? COLD;
  const [nowMs, setNowMs] = useState(() => Date.now());

  useEffect(() => {
    if (!enabled) return;
    const { reactions: reactionMap } = buffersFor(product);
    const unsubs = [
      ds.subscribe(product, 'VOLUME_PROFILE', (ev) => {
        if (isObject(ev)) patchSnapshot(product, { vp: parseVp(ev) });
      }),
      ds.subscribe(product, 'COB_SNAPSHOT', (ev) => {
        if (isObject(ev)) patchSnapshot(product, { cobBlocks: parseBlocks(ev.blocks) });
      }),
      ds.subscribe(product, 'LEVEL_REACTION', (ev) => {
        if (!isObject(ev)) return;
        const r = parseReaction(ev);
        if (!r) return;
        const map = reactionMap;
        map.delete(r.levelPrice); // re-insert to move newest-last
        map.set(r.levelPrice, r);
        while (map.size > REACTION_CAP) {
          const oldest = map.keys().next().value;
          if (oldest === undefined) break;
          map.delete(oldest);
        }
        // newest reaction first
        patchSnapshot(product, {
          reactions: [...map.values()].sort((a, b) => (b.ts ?? 0) - (a.ts ?? 0)),
        });
      }),
      ds.subscribe(product, 'PRICE_TICK', (ev) => {
        if (!isObject(ev)) return;
        const price = finiteNumber(ev.price);
        if (price === null) return;
        const ts = finiteNumber(ev.timestamp) ?? Math.floor(Date.now() / 1000);
        const minute = Math.floor(ts / 60) * 60;
        const b = buffersFor(product);
        if (b.price === null || ts >= b.price.ts) b.price = { value: price, ts };
        const buf = b.minutes;
        const cur = buf.get(minute);
        if (cur === undefined) buf.set(minute, { hi: price, lo: price });
        else {
          if (price > cur.hi) cur.hi = price;
          if (price < cur.lo) cur.lo = price;
        }
      }),
    ];

    // Closed-market cold start: with no live LEVEL_REACTION frames the list would be
    // empty. One-shot connection-gated seed of the newest persisted reactions, filling
    // ONLY level prices a live frame does not already own (live-always-wins) and never
    // evicting a live entry (pick the newest up to the cap, insert oldest-first so cap
    // eviction drops oldest-seeded first). Discarded on unmount.
    let aborted = false;
    const stopSeed = runWhenConnected(ds, product, () => {
      void ds
        .request(product, 'get_history', { domain: 'level_reactions', limit: REACTION_SEED_LIMIT })
        .then((reply) => {
          if (aborted) return;
          if (!isObject(reply) || !isArray(reply.rows) || reply.rows.length === 0) return;
          const rows = normalizeHistoryRows(reply.rows as Record<string, unknown>[], 'ts');
          const map = reactionMap;
          // Pick the newest persisted reactions (backend rows are oldest→newest,
          // so iterate from the end) up to the remaining cap, skipping level
          // prices a live frame already owns (live-always-wins) and keeping the
          // newest row per level price.
          const picked: ReactionView[] = [];
          const pickedLevels = new Set<number>();
          for (let i = rows.length - 1; i >= 0; i--) {
            if (map.size + picked.length >= REACTION_CAP) break; // never evict a live entry
            const r = parseReaction(rows[i]);
            if (!r || map.has(r.levelPrice) || pickedLevels.has(r.levelPrice)) continue;
            pickedLevels.add(r.levelPrice);
            picked.push(r);
          }
          if (picked.length === 0) return;
          // Insert OLDEST-first (reverse of the newest-first pick) so the map's
          // insertion-order front holds the oldest seeded reaction; a later live
          // frame pushing past the cap then evicts oldest-seeded first, matching
          // the live LEVEL_REACTION path's move-newest-to-back eviction order.
          for (let i = picked.length - 1; i >= 0; i--) {
            map.set(picked[i].levelPrice, picked[i]);
          }
          patchSnapshot(product, {
            reactions: [...map.values()].sort((a, b) => (b.ts ?? 0) - (a.ts ?? 0)),
          });
        })
        .catch(() => {});
    });

    // Session-range buffer seed. One page of 1-min bars, gated on connected and
    // re-issued on each reconnect (a WS outage otherwise leaves a permanent hole in
    // the day's extremes). Bars WIDEN the buffer instead of replacing it: a live tick
    // may already own the minute, and both describe the same minute of the same tape,
    // so min/max of the pair is strictly better than either alone — which also makes
    // the reconnect re-issue idempotent.
    const stopBars = onEachConnect(ds, product, () => {
      void ds
        .request(product, 'get_bars', { limit: SESSION_BAR_LIMIT })
        .then((reply) => {
          if (aborted || !isObject(reply)) return;
          const bars = normalizeBarRows(reply.bars ?? reply.rows);
          const buffer = buffersFor(product);
          const buf = buffer.minutes;
          for (const b of bars) {
            const cur = buf.get(b.time);
            if (cur === undefined) buf.set(b.time, { hi: b.high, lo: b.low });
            else {
              if (b.high > cur.hi) cur.hi = b.high;
              if (b.low < cur.lo) cur.lo = b.low;
            }
          }
          // Seed the DIST price from the newest bar's close (B12). Without this the
          // key-level distances would sit on the stale wire value until the first live
          // tick — i.e. permanently while the market is shut, which is exactly when the
          // frozen value is furthest from the truth. `>` not `>=`: the stamp is the
          // minute START, so a live tick already inside that minute stays authoritative.
          const newest = bars.length > 0 ? bars[bars.length - 1] : null;
          if (newest !== null && (buffer.price === null || newest.time > buffer.price.ts)) {
            buffer.price = { value: newest.close, ts: newest.time };
          }
          // The 1s clock recomputes off the buffer — no state to set here.
        })
        .catch(() => {});
    });

    return () => {
      aborted = true;
      for (const u of unsubs) u();
      stopSeed();
      stopBars();
    };
  }, [ds, product, enabled]);

  // 1s clock: prune the buffer, recompute session ranges, advance the AGE clock.
  useEffect(() => {
    if (!enabled) return;
    const tick = () => {
      const now = Date.now();
      const buffer = buffersFor(product);
      const buf = buffer.minutes;
      const newest = buf.size > 0 ? Math.max(...buf.keys()) : null;
      if (newest !== null) {
        const cutoff = newest - BUFFER_SECONDS;
        for (const key of buf.keys()) if (key < cutoff) buf.delete(key);
      }
      const bars: MinuteBar[] = [...buf.entries()]
        .sort((a, b) => a[0] - b[0])
        .map(([t, v]) => ({ t, hi: v.hi, lo: v.lo }));
      const computed = computeSessionRanges(sessions, bars, now, marketOpen);
      patchSnapshot(product, {
        ranges: computed.rows,
        fallbackDate: computed.fallback ? tradeDateLabel(computed.dayStartS) : null,
        lastPrice: buffer.price?.value ?? null,
      });
      setNowMs(now);
    };
    tick();
    const id = setInterval(tick, 1000);
    return () => clearInterval(id);
  }, [enabled, product, sessions, marketOpen]);

  if (!enabled) return EMPTY;
  return {
    vp: snap.vp,
    cobBlocks: snap.cobBlocks,
    reactions: snap.reactions,
    lastPrice: snap.lastPrice,
    sessions: snap.ranges,
    sessionsFallbackDate: snap.fallbackDate,
    nowMs,
  };
}
