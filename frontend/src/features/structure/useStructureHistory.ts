/**
 * Structure `get_history` hydrates (§5 P7, §4.9). Two on-open + 5-min-refresh reads
 * that seed the modules whose display needs persisted rows:
 *  - `useKeyLevelHistory`   → `liquidity_levels` (the KeyLevels AGE = now − `timestamp`
 *    ISO field; the LIVE `LIQUIDITY_KEY_LEVEL` event carries NO timestamp).
 *  - `useVolumeProfileSnapshot` → `volume_profile` newest row's `price_buckets`
 *    (the LIVE 30s VOLUME_PROFILE event has NO bins — its only bin source, backfill A4).
 *
 * Both coerce the real-backend ISO cursor (`timestamp`/`ts`) back to epoch seconds via
 * the shared `lib/historyRow` — never a hand-rolled parse (the P5/P6 dead-RANGE lesson).
 * Route/product change aborts the in-flight read (late replies are dropped).
 *
 * Both results live in a `viewCache` keyed by product rather than in local state: the
 * rail navigates with `<Link>`, so every return to STRUCT re-ran both reads behind an
 * empty KeyLevels table and an empty profile (operator 2026-07-27, U17). The reads
 * still happen on every mount and every reconnect — they just no longer blank first.
 */

import { useEffect } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import { finiteNumber, isArray, isObject } from '../../lib/guard';
import { normalizeHistoryRows } from '../../lib/historyRow';
import { createViewCache } from '../../lib/viewCache';
import type { HistogramBin } from '../../components/micro/Histogram';
import type { DataSource } from '../../services/datasource/DataSource';
import { onEachConnect } from '../../services/datasource/connectionGate';
import type { ProductId } from '../../products/registry';

const REFRESH_MS = 5 * 60_000;
const KEY_LEVEL_LIMIT = 60;

export type HydrateStatus = 'loading' | 'done' | 'error';

async function fetchRows(
  ds: DataSource,
  product: ProductId,
  domain: string,
  limit: number,
): Promise<Record<string, unknown>[]> {
  const reply = await ds.request(product, 'get_history', { domain, limit });
  return isObject(reply) && isArray(reply.rows) ? (reply.rows as Record<string, unknown>[]) : [];
}

export interface KeyLevelHistory {
  rows: readonly Record<string, unknown>[];
  status: HydrateStatus;
}

const KEY_LEVELS_COLD: KeyLevelHistory = { rows: [], status: 'loading' };

export const useKeyLevelCache = createViewCache<KeyLevelHistory>();

/** Hydrate + refresh the KeyLevels rows (ISO `timestamp` coerced to epoch). */
export function useKeyLevelHistory(product: ProductId, enabled = true): KeyLevelHistory {
  const ds = useDataSource();
  const cached = useKeyLevelCache((s) => s.entries[product]);

  useEffect(() => {
    if (!enabled) return;
    let aborted = false;
    const setState = (v: KeyLevelHistory) => useKeyLevelCache.getState().put(product, v);
    // Read fresh, never off a closure — the 5-min refresh outlives many cache writes.
    const isCold = () => useKeyLevelCache.getState().entries[product]?.status !== 'done';
    const run = async () => {
      try {
        const raw = await fetchRows(ds, product, 'liquidity_levels', KEY_LEVEL_LIMIT);
        if (aborted) return;
        setState({ rows: normalizeHistoryRows(raw, 'timestamp'), status: 'done' });
      } catch {
        // A refresh that fails over rows already on screen leaves them there; only a
        // hydrate with nothing to fall back on paints the error state (U17).
        if (!aborted && isCold()) setState({ rows: [], status: 'error' });
      }
    };
    // Gate the initial hydrate on connected (D-H1) + re-hydrate on reconnect; the 5-min
    // refresh interval is the periodic backstop once connected.
    const stopGate = onEachConnect(ds, product, () => void run());
    const id = setInterval(() => void run(), REFRESH_MS);
    return () => {
      aborted = true;
      stopGate();
      clearInterval(id);
    };
  }, [ds, product, enabled]);

  return cached ?? KEY_LEVELS_COLD;
}

export function parseBuckets(v: unknown): HistogramBin[] {
  if (!isArray(v)) return [];
  const out: HistogramBin[] = [];
  for (const raw of v) {
    if (!isObject(raw)) continue;
    const price = finiteNumber(raw.price);
    const volume = finiteNumber(raw.volume);
    if (price === null || volume === null) continue;
    out.push({ price, volume });
  }
  return out;
}

export interface VolumeProfileSnapshot {
  bins: readonly HistogramBin[];
  /** snapshot date (epoch s, midnight-keyed) for the label; null when no snapshot. */
  date: number | null;
  /** Level seeds for a closed-market cold start (no live VOLUME_PROFILE frame). */
  poc: number | null;
  vah: number | null;
  val: number | null;
  sessionHigh: number | null;
  sessionLow: number | null;
  status: HydrateStatus;
}

const EMPTY_VP_SNAPSHOT: Omit<VolumeProfileSnapshot, 'status'> = {
  bins: [],
  date: null,
  poc: null,
  vah: null,
  val: null,
  sessionHigh: null,
  sessionLow: null,
};

const VP_COLD: VolumeProfileSnapshot = { ...EMPTY_VP_SNAPSHOT, status: 'loading' };

export const useVolumeProfileCache = createViewCache<VolumeProfileSnapshot>();

/** Hydrate + refresh the newest persisted volume-profile snapshot's bins, date + levels. */
export function useVolumeProfileSnapshot(product: ProductId, enabled = true): VolumeProfileSnapshot {
  const ds = useDataSource();
  const cached = useVolumeProfileCache((s) => s.entries[product]);

  useEffect(() => {
    if (!enabled) return;
    let aborted = false;
    const setState = (v: VolumeProfileSnapshot) => useVolumeProfileCache.getState().put(product, v);
    const isCold = () => useVolumeProfileCache.getState().entries[product]?.status !== 'done';
    const run = async () => {
      try {
        const raw = await fetchRows(ds, product, 'volume_profile', 1);
        if (aborted) return;
        const rows = normalizeHistoryRows(raw, 'ts');
        const newest = rows.length > 0 ? rows[rows.length - 1] : null; // ascending
        setState({
          bins: newest ? parseBuckets(newest.price_buckets) : [],
          date: newest ? finiteNumber(newest.ts) : null,
          poc: newest ? finiteNumber(newest.poc) : null,
          vah: newest ? finiteNumber(newest.vah) : null,
          val: newest ? finiteNumber(newest.val) : null,
          sessionHigh: newest ? finiteNumber(newest.session_high) : null,
          sessionLow: newest ? finiteNumber(newest.session_low) : null,
          status: 'done',
        });
      } catch {
        if (!aborted && isCold()) setState({ ...EMPTY_VP_SNAPSHOT, status: 'error' });
      }
    };
    // Gate the initial hydrate on connected (D-H1) + re-hydrate on reconnect; the 5-min
    // refresh interval is the periodic backstop once connected.
    const stopGate = onEachConnect(ds, product, () => void run());
    const id = setInterval(() => void run(), REFRESH_MS);
    return () => {
      aborted = true;
      stopGate();
      clearInterval(id);
    };
  }, [ds, product, enabled]);

  return cached ?? VP_COLD;
}
