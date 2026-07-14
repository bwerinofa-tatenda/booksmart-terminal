/**
 * `useOrderflowHistory` (§4.4 / §5 P6) — pages the six tape `get_history` domains
 * over `[sinceS, beforeS]`, normalizes + merges them into one newest-first
 * `TapeEvent[]`, and (via `computeStats`) feeds the three stat tiles. Follows the
 * P5 `useRangeHistory` pager verbatim (five `before`/`since` pages per domain,
 * empty page terminal, five full pages → `truncated`), with the cursor field
 * resolved per domain (D-H2 raw wire epoch: `ts` vs `timestamp`).
 *
 * Runs in BOTH modes: LIVE queries the default range (today since 21:00 UTC); RANGE
 * queries the picker window — the pin's stat-tile source is NOT deferred. Raw rows
 * are stored so a HELLO `decimals` change re-derives the row strings WITHOUT
 * re-fetching (normalization is a `useMemo`, not part of the fetch effect).
 */

import { useEffect, useMemo, useState } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import { finiteNumber, isObject } from '../../lib/guard';
import { normalizeHistoryRows } from '../../lib/historyRow';
import type { ProductId } from '../../products/registry';
import type { ContractHistoryDomain } from '../../types/history';
import type { DataSource } from '../../services/datasource/DataSource';
import { normalizeTapeEvent, sortTapeNewestFirst, type TapeEvent, type TapeKind } from './tapeEvent';

const MAX_PAGES = 5;
const PAGE_LIMIT = 1000;

interface DomainSpec {
  domain: ContractHistoryDomain;
  kind: TapeKind;
  /** raw wire cursor field (D-H2). */
  cursor: string;
}

const DOMAINS: readonly DomainSpec[] = [
  { domain: 'absorption', kind: 'ABSORPTION', cursor: 'timestamp' },
  { domain: 'sweeps', kind: 'SWEEP', cursor: 'timestamp' },
  { domain: 'large_trades', kind: 'LARGE_TRADE', cursor: 'ts' },
  { domain: 'large_trade_fts', kind: 'LARGE_TRADE_FT', cursor: 'ts' },
  { domain: 'liquidity_markers', kind: 'LIQUIDITY_MARKER', cursor: 'timestamp' },
  { domain: 'level_reactions', kind: 'LEVEL_REACTION', cursor: 'ts' },
];

type HistoryStatus = 'idle' | 'loading' | 'done' | 'error';

interface RawResult {
  /** raw rows keyed by domain kind, tagged with their kind for normalization. */
  rows: { kind: TapeKind; raw: Record<string, unknown> }[];
  status: HistoryStatus;
  truncated: boolean;
}

export interface OrderflowHistory {
  rows: readonly TapeEvent[];
  status: HistoryStatus;
  /** any domain hit the five-page ceiling with a full last page. */
  truncated: boolean;
}

const IDLE: RawResult = { rows: [], status: 'idle', truncated: false };

/** Page one domain older until an empty page, five pages, or abort. */
async function pageDomain(
  ds: DataSource,
  product: ProductId,
  spec: DomainSpec,
  sinceS: number,
  beforeS: number,
  isAborted: () => boolean,
): Promise<{ rows: Record<string, unknown>[]; truncated: boolean }> {
  let before = beforeS;
  let all: Record<string, unknown>[] = [];
  let truncated = false;
  for (let page = 0; page < MAX_PAGES; page++) {
    const reply = await ds.request(product, 'get_history', {
      domain: spec.domain,
      before,
      since: sinceS,
      limit: PAGE_LIMIT,
    });
    if (isAborted()) return { rows: [], truncated: false };
    const rawRows = isObject(reply) && Array.isArray(reply.rows) ? (reply.rows as Record<string, unknown>[]) : [];
    if (rawRows.length === 0) break;
    // Coerce ISO ts → epoch seconds so the number-only normalizer/cursor read the
    // real-backend shape (the mock now emits ISO too — root-cause parity).
    const rows = normalizeHistoryRows(rawRows, spec.cursor);
    all = [...rows, ...all];
    const oldest = finiteNumber(rows[0]?.[spec.cursor]);
    if (oldest === null) break;
    before = oldest;
    if (page === MAX_PAGES - 1 && rows.length >= PAGE_LIMIT) truncated = true;
  }
  return { rows: all, truncated };
}

export function useOrderflowHistory(
  product: ProductId,
  sinceS: number,
  beforeS: number,
  decimals: number,
  enabled: boolean,
): OrderflowHistory {
  const ds = useDataSource();
  const [result, setResult] = useState<RawResult>(IDLE);

  useEffect(() => {
    if (!enabled) return; // disabled → return IDLE below, no fetch, no sync setState
    let aborted = false;
    const isAborted = () => aborted;
    const run = async () => {
      setResult({ rows: [], status: 'loading', truncated: false });
      try {
        const pages = await Promise.all(
          DOMAINS.map((spec) => pageDomain(ds, product, spec, sinceS, beforeS, isAborted)),
        );
        if (aborted) return;
        const rows: { kind: TapeKind; raw: Record<string, unknown> }[] = [];
        let truncated = false;
        pages.forEach((p, i) => {
          truncated = truncated || p.truncated;
          for (const raw of p.rows) rows.push({ kind: DOMAINS[i].kind, raw });
        });
        setResult({ rows, status: 'done', truncated });
      } catch {
        if (!aborted) setResult({ rows: [], status: 'error', truncated: false });
      }
    };
    void run();
    return () => {
      aborted = true;
    };
  }, [ds, product, sinceS, beforeS, enabled]);

  // Normalize + merge + sort separately from the fetch so a decimals change (HELLO)
  // re-derives strings without re-paging.
  const rows = useMemo(() => {
    const out: TapeEvent[] = [];
    for (const { kind, raw } of result.rows) {
      const ev = normalizeTapeEvent(kind, raw, decimals);
      if (ev) out.push(ev);
    }
    return sortTapeNewestFirst(out);
  }, [result.rows, decimals]);

  if (!enabled) return { rows: [], status: 'idle', truncated: false };
  return { rows, status: result.status, truncated: result.truncated };
}
