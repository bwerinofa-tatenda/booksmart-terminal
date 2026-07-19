/**
 * `useStructureLive` (§5 P7) — one subscription hub for the Structure dashboard.
 * Subscribes the active product's structure events and exposes the latest parsed
 * snapshot for the strip chips + every live module:
 *  - VOLUME_PROFILE → the live kv (POC/VAH/VAL/session hi-lo/value_area_pct/prior_day/hvns).
 *  - COB_SNAPSHOT   → resting blocks (KeyLevels BLK cross-ref).
 *  - LEVEL_REACTION → latest per `level_price` (LevelReactions list + KeyLevels NAKED).
 *  - PRICE_TICK     → a live 1-min buffer feeding SessionRanges (client-computed).
 *
 * A 1s clock recomputes the session ranges (moving "now") and drives the KeyLevels
 * AGE re-render. Remounted per product via `key` (clean slate on switch).
 */

import { useEffect, useRef, useState } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import { finiteNumber, isArray, isObject, str } from '../../lib/guard';
import { normalizeHistoryRows } from '../../lib/historyRow';
import { runWhenConnected } from '../../services/datasource/connectionGate';
import { parseHvns, parsePriorDay } from '../../types/guards';
import type { Hvn, PriorDay } from '../../types/events';
import type { ProductId } from '../../products/registry';
import type { SessionSpec } from '../../types/hello';
import { computeSessionRanges, type MinuteBar, type SessionRangeRow } from './sessionRanges';

const REACTION_CAP = 40;
const REACTION_SEED_LIMIT = 100;
const BUFFER_SECONDS = 24 * 3600; // 24h 1-min buffer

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
  sessions: readonly SessionRangeRow[];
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

const EMPTY: StructureLive = { vp: null, cobBlocks: [], reactions: [], sessions: [], nowMs: Date.now() };

export function useStructureLive(
  product: ProductId,
  sessions: readonly SessionSpec[],
  enabled = true,
): StructureLive {
  const ds = useDataSource();
  const [vp, setVp] = useState<VpView | null>(null);
  const [cobBlocks, setCobBlocks] = useState<readonly CobBlockView[]>([]);
  const [reactions, setReactions] = useState<readonly ReactionView[]>([]);
  const [ranges, setRanges] = useState<readonly SessionRangeRow[]>([]);
  const [nowMs, setNowMs] = useState(() => Date.now());

  // Latest reaction per level_price (insertion-ordered map, capped). In a ref so the
  // subscribe callback mutates without a stale closure; state carries the snapshot.
  const reactionMap = useRef(new Map<number, ReactionView>());
  // Live 1-min buffer (minute epoch → extremes) for SessionRanges.
  const minuteBuf = useRef(new Map<number, { hi: number; lo: number }>());

  useEffect(() => {
    if (!enabled) return;
    const unsubs = [
      ds.subscribe(product, 'VOLUME_PROFILE', (ev) => {
        if (isObject(ev)) setVp(parseVp(ev));
      }),
      ds.subscribe(product, 'COB_SNAPSHOT', (ev) => {
        if (isObject(ev)) setCobBlocks(parseBlocks(ev.blocks));
      }),
      ds.subscribe(product, 'LEVEL_REACTION', (ev) => {
        if (!isObject(ev)) return;
        const r = parseReaction(ev);
        if (!r) return;
        const map = reactionMap.current;
        map.delete(r.levelPrice); // re-insert to move newest-last
        map.set(r.levelPrice, r);
        while (map.size > REACTION_CAP) {
          const oldest = map.keys().next().value;
          if (oldest === undefined) break;
          map.delete(oldest);
        }
        // newest reaction first
        setReactions([...map.values()].sort((a, b) => (b.ts ?? 0) - (a.ts ?? 0)));
      }),
      ds.subscribe(product, 'PRICE_TICK', (ev) => {
        if (!isObject(ev)) return;
        const price = finiteNumber(ev.price);
        if (price === null) return;
        const ts = finiteNumber(ev.timestamp) ?? Math.floor(Date.now() / 1000);
        const minute = Math.floor(ts / 60) * 60;
        const cur = minuteBuf.current.get(minute);
        if (cur === undefined) minuteBuf.current.set(minute, { hi: price, lo: price });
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
          const map = reactionMap.current;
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
          setReactions([...map.values()].sort((a, b) => (b.ts ?? 0) - (a.ts ?? 0)));
        })
        .catch(() => {});
    });

    return () => {
      aborted = true;
      for (const u of unsubs) u();
      stopSeed();
    };
  }, [ds, product, enabled]);

  // 1s clock: prune the buffer, recompute session ranges, advance the AGE clock.
  useEffect(() => {
    if (!enabled) return;
    const tick = () => {
      const now = Date.now();
      const cutoff = Math.floor(now / 1000) - BUFFER_SECONDS;
      const buf = minuteBuf.current;
      for (const key of buf.keys()) if (key < cutoff) buf.delete(key);
      const bars: MinuteBar[] = [...buf.entries()]
        .sort((a, b) => a[0] - b[0])
        .map(([t, v]) => ({ t, hi: v.hi, lo: v.lo }));
      setRanges(computeSessionRanges(sessions, bars, now));
      setNowMs(now);
    };
    tick();
    const id = setInterval(tick, 1000);
    return () => clearInterval(id);
  }, [enabled, sessions]);

  if (!enabled) return EMPTY;
  return { vp, cobBlocks, reactions, sessions: ranges, nowMs };
}
