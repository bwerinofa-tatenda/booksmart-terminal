/**
 * The RANGE-mode history pager, split out of `useSpecialistCycles` so phase 6 can
 * delete the hook without taking the walk with it. The three constants below stay
 * private: nothing outside this file reads them.
 */

import { isObject } from '../../../lib/guard';
import { historyRowKey, nextHistoryCursor, normalizeHistoryRows } from '../../../lib/historyRow';
import type { ContractHistoryDomain } from '../../../types/history';
import type { DataSource } from '../../../services/datasource/DataSource';
import type { ProductId } from '../../../products/registry';

const CURSOR = 'generated_at';
const MAX_PAGES = 5;
const PAGE_LIMIT = 1000;

export interface DomainRows {
  rows: Record<string, unknown>[];
  truncated: boolean;
}

/** Page one domain older over [sinceS, beforeS] via the `generated_at` cursor. */
export async function pageRange(
  ds: DataSource,
  product: ProductId,
  domain: ContractHistoryDomain,
  sinceS: number,
  beforeS: number,
  isAborted: () => boolean,
): Promise<DomainRows> {
  let before = beforeS;
  let all: Record<string, unknown>[] = [];
  const seen = new Set<string>();
  let truncated = false;
  for (let page = 0; page < MAX_PAGES; page++) {
    const reply = await ds.request(product, 'get_history', {
      domain,
      before,
      since: sinceS,
      limit: PAGE_LIMIT,
    });
    if (isAborted()) return { rows: [], truncated: false };
    const rawRows = isObject(reply) && Array.isArray(reply.rows) ? (reply.rows as Record<string, unknown>[]) : [];
    if (rawRows.length === 0) break; // empty page = end of history
    const rows = normalizeHistoryRows(rawRows, CURSOR); // ISO generated_at → epoch
    const fresh: Record<string, unknown>[] = [];
    for (let i = 0; i < rows.length; i++) {
      const key = historyRowKey(rawRows[i]);
      if (seen.has(key)) continue; // re-fetched boundary row → drop
      seen.add(key);
      fresh.push(rows[i]);
    }
    if (fresh.length === 0) break; // page re-read only the boundary → end of history
    all = [...fresh, ...all];
    if (page === MAX_PAGES - 1) {
      truncated = true;
      break;
    }
    const next = nextHistoryCursor(rawRows[0], CURSOR);
    if (next === null) break;
    before = next;
  }
  return { rows: all, truncated };
}
