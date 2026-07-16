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
 * attempt may exist). Status is DISTINCT (idle/loading/error/done) from the empty state (the
 * P12 F3 lesson), and `truncated` marks a full page (more gated attempts exist older).
 *
 * NOTE (deviation, logged for review): the plan named "RANGE pager mechanics", but #m-gated
 * has no RangePicker (it lives under the non-ranged SignalBoard), so this is the LIVE seam —
 * the newest `limit` GATED rows via `{domain, params, limit}` (the P9/P12 `fetchLive` idiom)
 * — with `truncated` standing in for "older pages exist". `cursorField` is `created_at`.
 */

import { useEffect, useState } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import { isArray, isObject } from '../../lib/guard';
import { normalizeHistoryRows } from '../../lib/historyRow';
import { onEachConnect } from '../../services/datasource/connectionGate';
import type { ProductId } from '../../products/registry';
import { type GatedAttempt, parseGatedAttempt } from './gatedAttempt';

const CURSOR = 'created_at';
const GATED_LIMIT = 100;
/** The exact orchestrator outcome (attempts.py `OUTCOME_GATED`). */
const OUTCOME_GATED = 'GATED';

type Status = 'idle' | 'loading' | 'error' | 'done';

export interface GatedAttemptsResult {
  attempts: readonly GatedAttempt[];
  status: Status;
  truncated: boolean;
}

const IDLE: GatedAttemptsResult = { attempts: [], status: 'idle', truncated: false };

export function useGatedAttempts(product: ProductId): GatedAttemptsResult {
  const ds = useDataSource();
  const [result, setResult] = useState<GatedAttemptsResult>(IDLE);

  useEffect(() => {
    let aborted = false;

    const run = async (soft = false) => {
      if (!soft) setResult({ attempts: [], status: 'loading', truncated: false });
      try {
        const reply = await ds.request(product, 'get_history', {
          domain: 'signal_attempts',
          params: { outcome: OUTCOME_GATED },
          limit: GATED_LIMIT,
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

    // Gate the on-open hydrate on connected (D-H1) + re-hydrate on reconnect; a live
    // SIGNAL_CREATED soft-refetches (the pipeline just ran → a new GATED attempt may exist).
    const stopGate = onEachConnect(ds, product, () => void run());
    const unsub = ds.subscribe(product, 'SIGNAL_CREATED', () => void run(true));
    return () => {
      aborted = true;
      stopGate();
      unsub();
    };
  }, [ds, product]);

  return result;
}
