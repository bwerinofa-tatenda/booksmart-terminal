/**
 * `useGatedAttempts` (§5W2 P13) — the #m-gated blocked-attempts data plane.
 *
 * Hydrates the P13-0 `signal_attempts` domain with the `params.outcome="GATED"` filter (the
 * exact orchestrator outcome string, attempts.py `OUTCOME_GATED`), coercing the ISO
 * `created_at` cursor back to epoch seconds via the shared `lib/historyRow` (the D-H2
 * "never assume timestamp" lesson), then folds rows into `GatedAttempt`s newest-first.
 *
 * The on-open hydrate is connection-GATED (D-H1) and re-fires on every reconnect
 * (`onEachConnect`) — the house seam every P7–P12 hook uses; a live `SIGNAL_CREATED` frame
 * triggers a soft re-hydrate (a new emit means the pipeline just ran, so a fresh GATED
 * attempt may exist). Because a GATED attempt returns BEFORE any publish (no frame fires),
 * `SIGNAL_CREATED` alone can miss fresh gated rows — so while the panel is EXPANDED a
 * low-frequency periodic soft-refetch (`EXPANDED_REFRESH_MS`, P6 tile-clock idiom) backstops
 * it; RESIDUAL: a COLLAPSED header badge may lag up to that interval. Status is DISTINCT
 * (idle/loading/error/done) from the empty state (the P12 F3 lesson), and `truncated` marks
 * a full page (more gated attempts exist older).
 *
 * NOTE (deviation, logged for review): the plan named "RANGE pager mechanics", but #m-gated
 * has no RangePicker (it lives under the non-ranged SignalBoard), so this is the LIVE seam —
 * the newest `limit` GATED rows via `{domain, params, limit}` (the P9/P12 `fetchLive` idiom)
 * — with `truncated` standing in for "older pages exist". `cursorField` is `created_at`.
 */

import { useEffect, useRef, useState } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import { isArray, isObject } from '../../lib/guard';
import { normalizeHistoryRows } from '../../lib/historyRow';
import { onEachConnect } from '../../services/datasource/connectionGate';
import type { ProductId } from '../../products/registry';
import { rangeBounds, type TimeContext } from '../../components/RangePicker';
import { type GatedAttempt, parseGatedAttempt } from './gatedAttempt';

const CURSOR = 'created_at';
const GATED_LIMIT = 100;
/** The exact orchestrator outcome (attempts.py `OUTCOME_GATED`). */
const OUTCOME_GATED = 'GATED';
/** Low-frequency soft-refetch cadence while the panel is EXPANDED (P6 tile-clock idiom). */
const EXPANDED_REFRESH_MS = 60_000;

type Status = 'idle' | 'loading' | 'error' | 'done';

export interface GatedAttemptsResult {
  attempts: readonly GatedAttempt[];
  status: Status;
  truncated: boolean;
}

const IDLE: GatedAttemptsResult = { attempts: [], status: 'idle', truncated: false };

export function useGatedAttempts(
  product: ProductId,
  expanded = false,
  ctx: TimeContext = { mode: 'LIVE' },
): GatedAttemptsResult {
  const ds = useDataSource();
  const [result, setResult] = useState<GatedAttemptsResult>(IDLE);
  // Depend on the bounds, not on `ctx`: RangePicker hands back a fresh object every change.
  const { since, before } = rangeBounds(ctx);
  // Bridges the hydrate effect's `run` to the EXPANDED interval effect below, so toggling
  // expanded never re-runs the hydrate (no loading flash on expand/collapse).
  const softRefetchRef = useRef<(() => void) | null>(null);

  useEffect(() => {
    let aborted = false;

    const run = async (soft = false) => {
      if (!soft) setResult({ attempts: [], status: 'loading', truncated: false });
      try {
        const reply = await ds.request(product, 'get_history', {
          domain: 'signal_attempts',
          params: { outcome: OUTCOME_GATED },
          limit: GATED_LIMIT,
          ...(since !== null && before !== null ? { since, before } : {}),
        });
        if (aborted) return;
        const raw = isObject(reply) && isArray(reply.rows) ? (reply.rows as Record<string, unknown>[]) : [];
        const rows = normalizeHistoryRows(raw, CURSOR); // ISO created_at → epoch
        const attempts = rows
          .map(parseGatedAttempt)
          .sort((a, b) => (b.createdAt ?? 0) - (a.createdAt ?? 0)); // newest-first
        setResult({ attempts, status: 'done', truncated: raw.length >= GATED_LIMIT });
      } catch {
        if (!aborted) setResult({ attempts: [], status: 'error', truncated: false });
      }
    };
    softRefetchRef.current = () => {
      if (!aborted) void run(true);
    };

    // Gate the on-open hydrate on connected (D-H1) + re-hydrate on reconnect; a live
    // SIGNAL_CREATED soft-refetches (the pipeline just ran → a new GATED attempt may exist).
    const stopGate = onEachConnect(ds, product, () => void run());
    const unsub = ds.subscribe(product, 'SIGNAL_CREATED', () => void run(true));
    return () => {
      aborted = true;
      softRefetchRef.current = null;
      stopGate();
      unsub();
    };
  }, [ds, product, since, before]);

  // FIX 3: while EXPANDED, a low-frequency periodic SOFT-refetch. A GATED attempt returns
  // before any publish (orchestrator.py:1406), so no frame fires and the SIGNAL_CREATED
  // trigger above only catches EMITTED cycles — the list would otherwise stay stale until an
  // unrelated emit/reconnect. Mirrors the P6 LIVE tile-clock interval; cleared on
  // collapse/unmount. RESIDUAL: the interval runs ONLY while expanded, so a COLLAPSED
  // header badge may lag up to EXPANDED_REFRESH_MS (accepted — no new WS event is in scope).
  useEffect(() => {
    if (!expanded) return;
    const id = setInterval(() => softRefetchRef.current?.(), EXPANDED_REFRESH_MS);
    return () => clearInterval(id);
  }, [expanded]);

  return result;
}
