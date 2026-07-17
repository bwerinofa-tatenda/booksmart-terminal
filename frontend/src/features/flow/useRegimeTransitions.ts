/**
 * `useRegimeTransitions` (§5W2 P14) — the #m-regime-transitions ribbon data plane.
 *
 * LIVE (default): a connection-GATED (D-H1) hydrate of the last 24h of the P14-0
 * `regime_transitions` domain (cursor `created_at`, ISO→epoch via `lib/historyRow`) that
 * re-fires on every reconnect (`onEachConnect`, the P7–P13 seam), plus live REGIME_TRANSITION
 * frames appended with the STANDARD dedup guard (`regimeRowKey` — a transition is unique per
 * created_at/axis/window/edge). Hydrated rows are authoritative (they carry the persisted
 * `advisory_sent`), so a live frame duplicating a hydrated transition is dropped at merge; a
 * live-only transition (just fired, not yet in a re-hydrate) still shows.
 *
 * RANGE: the shared `useRangeHistory` pager (cursorField `created_at`) pages older via
 * `before`; no live in RANGE (a historical window is a snapshot). One hook, both modes — the
 * hydrate/live hook and the RANGE pager are BOTH always called (no conditional hooks); the
 * return branches on `ctx.mode`.
 */

import { useEffect, useRef, useState } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import { isArray, isObject } from '../../lib/guard';
import { normalizeHistoryRows } from '../../lib/historyRow';
import { onEachConnect } from '../../services/datasource/connectionGate';
import type { ProductId } from '../../products/registry';
import type { TimeContext } from '../../components/RangePicker';
import { parseRegimeTransition, regimeRowKey, type RegimeTransitionRow } from './regimeTransition';
import { useRangeHistory } from './useRangeHistory';

const CURSOR = 'created_at';
const HYDRATE_LIMIT = 500; // confirmed transitions are rare — 500 spans well beyond 24h

type RegimeTransitionsStatus = 'idle' | 'loading' | 'error' | 'done';

export interface RegimeTransitionsResult {
  rows: readonly RegimeTransitionRow[];
  status: RegimeTransitionsStatus;
  truncated: boolean;
}

const IDLE: RegimeTransitionsResult = { rows: [], status: 'idle', truncated: false };

function byCreatedAt(a: RegimeTransitionRow, b: RegimeTransitionRow): number {
  return (a.createdAt ?? 0) - (b.createdAt ?? 0);
}

interface Hydrated {
  rows: readonly RegimeTransitionRow[];
  status: RegimeTransitionsStatus;
  truncated: boolean;
}

/** LIVE seam: 24h hydrate (gated + reconnect) + live-append with the standard dedup guard. */
function useRegimeLive(product: ProductId, enabled: boolean): RegimeTransitionsResult {
  const ds = useDataSource();
  const [hydrated, setHydrated] = useState<Hydrated>({ rows: [], status: 'idle', truncated: false });
  const [live, setLive] = useState<readonly RegimeTransitionRow[]>([]);
  // Live-frame dedup keys (survives re-renders; reset on product remount via key=).
  const seen = useRef(new Set<string>());

  useEffect(() => {
    if (!enabled) return;
    let aborted = false;

    const run = async () => {
      setHydrated({ rows: [], status: 'loading', truncated: false });
      try {
        // Newest `limit` (no `since`, the P13 fetchLive idiom): the ribbon trims to its 24h
        // window CLIENT-side off the newest transition — robust to a quiet detector and to
        // the fixed-anchor mock series (a wall-clock `since` would drop every mock row).
        const reply = await ds.request(product, 'get_history', {
          domain: 'regime_transitions',
          limit: HYDRATE_LIMIT,
        });
        if (aborted) return;
        const raw = isObject(reply) && isArray(reply.rows) ? (reply.rows as Record<string, unknown>[]) : [];
        const rows = normalizeHistoryRows(raw, CURSOR).map(parseRegimeTransition);
        setHydrated({ rows, status: 'done', truncated: raw.length >= HYDRATE_LIMIT });
      } catch {
        if (!aborted) setHydrated({ rows: [], status: 'error', truncated: false });
      }
    };

    const stopGate = onEachConnect(ds, product, () => void run());
    const unsub = ds.subscribe(product, 'REGIME_TRANSITION', (ev) => {
      if (!isObject(ev)) return;
      // The live frame's `created_at` is ISO (the worker coerces only ts/timestamp) — coerce
      // it exactly as the history rows are coerced, then parse to the SAME ribbon shape.
      const [normalized] = normalizeHistoryRows([ev], CURSOR);
      const row = parseRegimeTransition(normalized);
      const key = regimeRowKey(row);
      if (seen.current.has(key)) return; // standard dedup guard
      seen.current.add(key);
      setLive((prev) => [...prev, row]);
    });
    return () => {
      aborted = true;
      stopGate();
      unsub();
    };
  }, [ds, product, enabled]);

  if (!enabled) return IDLE;

  // Merge: hydrated rows are authoritative; keep only live transitions not already hydrated
  // (a hydrated row carries the correct persisted `advisory_sent`; a live frame carries false).
  const hydratedKeys = new Set(hydrated.rows.map(regimeRowKey));
  const merged = [...hydrated.rows, ...live.filter((r) => !hydratedKeys.has(regimeRowKey(r)))].sort(
    byCreatedAt,
  );
  return { rows: merged, status: hydrated.status, truncated: hydrated.truncated };
}

export function useRegimeTransitions(product: ProductId, ctx: TimeContext): RegimeTransitionsResult {
  const isRange = ctx.mode === 'RANGE';
  // Both hooks are ALWAYS called (each no-ops in the inactive mode) — no conditional hooks.
  const range = useRangeHistory(product, 'regime_transitions', ctx, undefined, CURSOR);
  const live = useRegimeLive(product, !isRange);

  if (isRange) {
    const rows = range.rows.map(parseRegimeTransition).sort(byCreatedAt);
    // useRangeHistory returns 'idle' only before the first RANGE effect run — surface it as
    // loading so the ribbon never flashes the (dark-detector) empty state during a fetch.
    const status: RegimeTransitionsStatus = range.status === 'idle' ? 'loading' : range.status;
    return { rows, status, truncated: range.truncated };
  }
  return live;
}
