/**
 * Options `get_history` hydrates (§5 P8, §4.9). On-open + 5-min-refresh reads that
 * seed the three surfaces needing persisted rows (the GEX ladder is LIVE-only — §4.9
 * exclusion — so it has no hydrate):
 *  - `useHedgingScoreSeed` → `hedging` (limit 300): the score sparkline seed; the
 *    module live-appends the ALL bucket's `hedging.score` per OPTIONS_LADDER.
 *  - `useOptionsSource`    → `options_snapshots` (limit 2): Health SOURCE/PROVIDER =
 *    the newest row's `spot_source` + `provider` ("—" when none — the live event has
 *    no spot_source field). The second row is the NET GEX delta's base (B6/D-B6b); it
 *    is the only reason the limit is 2 rather than 1.
 *  - `useUoaSeed`          → `uoa` (limit 250): the UOA feed + the UOA·8H chip. Added
 *    for B15b — the feed was live-only, so it was empty on every cold load.
 *
 * Instrument keying is SERVER-SIDE, not injected by this layer: `fetchRows` sends only
 * `{domain, limit}` (no symbol/underlying/instrument), and the backend resolves it —
 * `HistoryApi._resolve_key` falls back to `_active_root()` (this product process's
 * persisted root/underlying, per the per-product-process model) when the client omits
 * the instrument, so `hedging` keys on the options-analytics `symbol` label without the
 * client naming it (history_api.py:761-799).
 *
 * Both coerce the real-backend ISO cursor via the shared `lib/historyRow` — hedging's
 * wire cursor is `timestamp`, options_snapshots' is `ts` (DB `fetched_at`) — never a
 * hand-rolled parse (the P5/P6 dead-RANGE lesson). Route/product change aborts the
 * in-flight read (late replies dropped).
 */

import { useEffect, useState } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import { finiteNumber, isArray, isObject, str } from '../../lib/guard';
import { normalizeHistoryRows } from '../../lib/historyRow';
import type { DataSource } from '../../services/datasource/DataSource';
import { onEachConnect } from '../../services/datasource/connectionGate';
import type { ProductId } from '../../products/registry';
import { parseUoaRow } from './optionsLogic';
import type { UoaRow } from './optionsLogic';

const REFRESH_MS = 5 * 60_000;
const HEDGING_SEED_LIMIT = 300;
/** Matches `UOA_CAP` in useOptionsLive — seeding more than the live ring holds
 *  would be trimmed away on the first live append anyway. */
const UOA_SEED_LIMIT = 250;

type HydrateStatus = 'loading' | 'done' | 'error';

async function fetchRows(
  ds: DataSource,
  product: ProductId,
  domain: string,
  limit: number,
): Promise<Record<string, unknown>[]> {
  const reply = await ds.request(product, 'get_history', { domain, limit });
  return isObject(reply) && isArray(reply.rows) ? (reply.rows as Record<string, unknown>[]) : [];
}

export interface HedgingSeed {
  /** score series ascending (numeric); the sparkline live-appends per OPTIONS_LADDER. */
  scores: readonly number[];
  /** newest seed-row epoch (s), or null. A live cycle at/older than this is already in the
   *  seed (the 5-min refresh re-fetches it) → the module dedups the sparkline by ts (Fix 8). */
  newestTs: number | null;
  status: HydrateStatus;
}

/** Seed the hedging score sparkline (`hedging` wire cursor = `timestamp`). */
export function useHedgingScoreSeed(product: ProductId, enabled = true): HedgingSeed {
  const ds = useDataSource();
  const [state, setState] = useState<HedgingSeed>({ scores: [], newestTs: null, status: 'loading' });

  useEffect(() => {
    if (!enabled) return;
    let aborted = false;
    const run = async () => {
      try {
        const raw = await fetchRows(ds, product, 'hedging', HEDGING_SEED_LIMIT);
        if (aborted) return;
        const rows = normalizeHistoryRows(raw, 'timestamp'); // wire cursor = timestamp
        const scores: number[] = [];
        let newestTs: number | null = null;
        for (const r of rows) {
          const s = finiteNumber(r.score);
          if (s !== null) scores.push(s);
          const t = finiteNumber(r.timestamp);
          if (t !== null && (newestTs === null || t > newestTs)) newestTs = t;
        }
        setState({ scores, newestTs, status: 'done' });
      } catch {
        if (!aborted) setState({ scores: [], newestTs: null, status: 'error' });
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

  return state;
}

export interface OptionsSource {
  spotSource: string | null;
  provider: string | null;
  /** Summary-strip / Health seeds for a closed-market cold start (no live ladder). */
  spot: number | null;
  netGex: number | null;
  zeroGamma: number | null;
  pcRatio: number | null;
  ts: number | null;
  /** Second-newest snapshot: the NET GEX delta's base and its tooltip time (B6). Both
   *  null until a second row exists, which is what keeps the delta unrendered. */
  netGexPrev: number | null;
  prevTs: number | null;
  status: HydrateStatus;
}

const EMPTY_OPTIONS_SOURCE: Omit<OptionsSource, 'status'> = {
  spotSource: null,
  provider: null,
  spot: null,
  netGex: null,
  zeroGamma: null,
  pcRatio: null,
  ts: null,
  netGexPrev: null,
  prevTs: null,
};

/**
 * Hydrate the newest options_snapshots row (wire cursor = `ts`): SOURCE/PROVIDER for
 * Health, plus the summary-strip + Health seeds (spot, net GEX = `total_gex_weighted`,
 * zero-γ, P/C, ts) so a closed-market cold start with no live ladder still renders the
 * header cells. A live ladder always wins downstream.
 */
export function useOptionsSource(product: ProductId, enabled = true): OptionsSource {
  const ds = useDataSource();
  const [state, setState] = useState<OptionsSource>({ ...EMPTY_OPTIONS_SOURCE, status: 'loading' });

  useEffect(() => {
    if (!enabled) return;
    let aborted = false;
    const run = async () => {
      try {
        const raw = await fetchRows(ds, product, 'options_snapshots', 2);
        if (aborted) return;
        const rows = normalizeHistoryRows(raw, 'ts'); // wire cursor = ts (DB fetched_at)
        const newest = rows.length > 0 ? rows[rows.length - 1] : null; // ascending
        const prev = rows.length > 1 ? rows[rows.length - 2] : null;
        setState({
          spotSource: newest ? str(newest.spot_source) : null,
          provider: newest ? str(newest.provider) : null,
          spot: newest ? finiteNumber(newest.spot_price) : null,
          netGex: newest ? finiteNumber(newest.total_gex_weighted) : null,
          zeroGamma: newest ? finiteNumber(newest.zero_gamma) : null,
          pcRatio: newest ? finiteNumber(newest.pc_ratio) : null,
          ts: newest ? finiteNumber(newest.ts) : null,
          netGexPrev: prev ? finiteNumber(prev.total_gex_weighted) : null,
          prevTs: prev ? finiteNumber(prev.ts) : null,
          status: 'done',
        });
      } catch {
        if (!aborted) setState({ ...EMPTY_OPTIONS_SOURCE, status: 'error' });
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

  return state;
}

export interface UoaSeed {
  /** Persisted UOA prints, newest-first to match the live ring's ordering. */
  rows: readonly UoaRow[];
  status: HydrateStatus;
}

/**
 * Seed the UOA feed (`uoa` wire cursor = `timestamp`) — bug register B15b.
 *
 * `live.uoa` was a pure WS subscription that starts EMPTY on every mount, and no
 * hydrate existed for it, so a cold page load always rendered "no UOA prints yet"
 * and the UOA·8H chip always read 0 — regardless of how much UOA the backend had
 * detected. It had detected plenty: 18,030 rows in `uoa_events`, non-zero every
 * session. The label "8H" is unbackable from a live-only buffer by construction.
 *
 * `normalizeHistoryRows(raw, 'timestamp')` is MANDATORY here, not decorative:
 * `normalize_uoa_history` emits `timestamp` as an ISO STRING while `parseUoaRow`
 * reads it with `finiteNumber`. Skip the coercion and every seeded row lands with
 * `ts: null`, which silently drops it from the 8H count — the module would look
 * populated while the chip still read 0.
 */
export function useUoaSeed(product: ProductId, enabled = true): UoaSeed {
  const ds = useDataSource();
  const [state, setState] = useState<UoaSeed>({ rows: [], status: 'loading' });

  useEffect(() => {
    if (!enabled) return;
    let aborted = false;
    const run = async () => {
      try {
        const raw = await fetchRows(ds, product, 'uoa', UOA_SEED_LIMIT);
        if (aborted) return;
        const rows = normalizeHistoryRows(raw, 'timestamp'); // wire cursor = timestamp
        const parsed: UoaRow[] = [];
        for (const r of rows) {
          const row = parseUoaRow(r);
          if (row !== null) parsed.push(row);
        }
        parsed.reverse(); // history is ascending; the live ring is newest-first
        setState({ rows: parsed, status: 'done' });
      } catch {
        if (!aborted) setState({ rows: [], status: 'error' });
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

  return state;
}
