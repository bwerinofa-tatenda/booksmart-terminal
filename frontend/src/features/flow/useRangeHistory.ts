/**
 * `useRangeHistory` (§2.3 / §4.4) — ranged `get_history` for a flow detail domain.
 * On a RANGE TimeContext it pages older (`before` = the oldest returned wire epoch,
 * `since` = the range start) up to five pages, accumulating rows ascending; an
 * empty page is terminal; five full pages → `truncated` (§2.3, no cursor fields on
 * the wire). A route/ctx change aborts in-flight pages (late replies are dropped).
 * All flow domains key on `timestamp`.
 */

import { useEffect, useState } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import { finiteNumber, isObject } from '../../lib/guard';
import { normalizeHistoryRows } from '../../lib/historyRow';
import type { ProductId } from '../../products/registry';
import type { ContractHistoryDomain } from '../../types/history';
import type { TimeContext } from '../../components/RangePicker';

const MAX_PAGES = 5;
const PAGE_LIMIT = 1000;
const TS_FIELD = 'timestamp';

type RangeStatus = 'idle' | 'loading' | 'done' | 'error';

export interface RangeResult {
  rows: readonly Record<string, unknown>[];
  status: RangeStatus;
  truncated: boolean;
}

const IDLE: RangeResult = { rows: [], status: 'idle', truncated: false };

export function useRangeHistory(
  product: ProductId,
  domain: ContractHistoryDomain,
  ctx: TimeContext,
  extraParams?: Record<string, unknown>,
): RangeResult {
  const ds = useDataSource();
  const [result, setResult] = useState<RangeResult>(IDLE);

  const isRange = ctx.mode === 'RANGE';
  const startMs = isRange ? ctx.start.getTime() : 0;
  const endMs = isRange ? ctx.end.getTime() : 0;
  // Serialize so the effect re-pages on a content change (e.g. a delta TF switch)
  // without churning on the object identity of a fresh `extraParams` literal.
  const extraKey = JSON.stringify(extraParams ?? null);

  useEffect(() => {
    if (!isRange) return;
    let aborted = false;
    const since = Math.floor(startMs / 1000);
    const extra = JSON.parse(extraKey) as Record<string, unknown> | null;

    // Page older until an empty page, five pages, or abort. All setState happens
    // inside this async runner (never synchronously in the effect body).
    const run = async () => {
      setResult({ rows: [], status: 'loading', truncated: false });
      let before = Math.floor(endMs / 1000);
      let all: Record<string, unknown>[] = [];
      let truncated = false;
      for (let page = 0; page < MAX_PAGES; page++) {
        let reply: unknown;
        try {
          reply = await ds.request(product, 'get_history', {
            domain,
            before,
            since,
            limit: PAGE_LIMIT,
            ...(extra ?? {}),
          });
        } catch {
          if (!aborted) setResult({ rows: all, status: 'error', truncated: false });
          return;
        }
        if (aborted) return;
        const rawRows =
          isObject(reply) && Array.isArray(reply.rows)
            ? (reply.rows as Record<string, unknown>[])
            : [];
        if (rawRows.length === 0) break; // empty page = end of history
        // Coerce ISO ts → epoch seconds so the TS column + cumsum + `before` cursor
        // read the real-backend shape (history rows bypass normalizeFrame).
        const rows = normalizeHistoryRows(rawRows, TS_FIELD);
        all = [...rows, ...all]; // older page prepends (rows ascending)
        const oldest = finiteNumber(rows[0]?.[TS_FIELD]);
        if (oldest === null) break;
        before = oldest;
        // Five full pages consumed and more likely remain → truncated (§2.3).
        if (page === MAX_PAGES - 1 && rows.length >= PAGE_LIMIT) truncated = true;
      }
      if (!aborted) setResult({ rows: all, status: 'done', truncated });
    };
    void run();

    return () => {
      aborted = true;
    };
  }, [ds, product, domain, isRange, startMs, endMs, extraKey]);

  return isRange ? result : IDLE;
}
