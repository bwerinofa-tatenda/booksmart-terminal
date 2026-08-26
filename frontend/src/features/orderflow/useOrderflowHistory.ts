/**
 * `useOrderflowHistory` (§4.4 / §5 P6) — pages the seven tape `get_history` domains
 * over `[sinceS, beforeS]`, normalizes + merges them into one newest-first
 * `TapeEvent[]`, and (via `computeStats`) feeds the three stat tiles. Follows the
 * P5 `useRangeHistory` pager verbatim (five `before`/`since` pages per domain,
 * empty/no-fresh page terminal, five non-empty pages → `truncated`), with the cursor
 * field resolved per domain (D-H2 raw wire epoch: `ts` vs `timestamp`).
 *
 * Runs in BOTH modes: LIVE queries the default range (today since 21:00 UTC); RANGE
 * queries the picker window — the pin's stat-tile source is NOT deferred. Raw rows
 * are stored so a HELLO `decimals` change re-derives the row strings WITHOUT
 * re-fetching (normalization is a `useMemo`, not part of the fetch effect).
 *
 * Gated on `connected` (D-H1) like every other hydrate in the app. This pager was the
 * one that missed it: `ConnectionManager.request` rejects INSTANTLY while connecting,
 * and the empty catch below has no retry — so a cold load of /{product}/orderflow lost
 * all six domains permanently and the page fell back to whatever the live/replay ring
 * happened to hold. Measured on 2026-07-26: not one tape-domain `get_history` reached
 * the server on any product (operator item 7).
 *
 * The result lives in `orderflowHistoryCache`, keyed `{product}|{since}-{before}`, NOT
 * in local component state: the rail navigates with `<Link>`, so leaving EVENTS threw
 * six domains of paging away and every return re-paged them behind an empty tape
 * (operator 2026-07-27, U17).
 */

import { useEffect, useMemo } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import { isObject } from '../../lib/guard';
import { historyRowKey, nextHistoryCursor, normalizeHistoryRows } from '../../lib/historyRow';
import { createViewCache } from '../../lib/viewCache';
import type { ProductId } from '../../products/registry';
import type { ContractHistoryDomain } from '../../types/history';
import type { DataSource } from '../../services/datasource/DataSource';
import { onEachConnect } from '../../services/datasource/connectionGate';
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
  // `ts` carries the row's `resolved_at`; the server renames it so the stamp gets
  // `lib/historyRow`'s unconditional ISO-to-epoch coercion. Declaring the cursor
  // as `resolved_at` here would page on a field the rows do not carry.
  { domain: 'pattern_episodes', kind: 'EPISODE', cursor: 'ts' },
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
  /** any domain hit the five-page cap with a still-non-empty last page. */
  truncated: boolean;
}

const IDLE: RawResult = { rows: [], status: 'idle', truncated: false };

/** Keyed `{product}|{since}-{before}`: cached LIVE rows must never satisfy a RANGE
 *  mount, or the picker would look as though it had been ignored. */
export const useOrderflowHistoryCache = createViewCache<RawResult>();

/**
 * Page one domain older until an empty page, a page with no NEW rows, the five-page
 * cap, or abort. The `before` cursor is `floor(oldest)+1` (`nextHistoryCursor`) — it
 * over-fetches the boundary second so nothing is ever skipped — and re-fetched rows
 * are dropped by their `historyRowKey`. A page that yields zero fresh rows means the
 * over-fetch only re-read the boundary → end-of-history (NOT truncation). Truncation
 * = consumed all `MAX_PAGES` with the last page still bringing fresh rows (§2.3: five
 * non-empty pages consumed; the byte-budget means a short page is NOT terminal).
 */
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
  const seen = new Set<string>();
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
    if (rawRows.length === 0) break; // empty page = end of history
    // Coerce ISO ts → epoch seconds so the number-only normalizer/cursor read the
    // real-backend shape (the mock now emits ISO too — root-cause parity).
    const rows = normalizeHistoryRows(rawRows, spec.cursor);
    const fresh: Record<string, unknown>[] = [];
    for (let i = 0; i < rows.length; i++) {
      const key = historyRowKey(rawRows[i]);
      if (seen.has(key)) continue; // re-fetched boundary row → drop (no dup)
      seen.add(key);
      fresh.push(rows[i]);
    }
    if (fresh.length === 0) break; // page re-read only the boundary → end of history
    all = [...fresh, ...all];
    if (page === MAX_PAGES - 1) {
      truncated = true; // hit the page cap with fresh rows → likely more remain
      break;
    }
    const next = nextHistoryCursor(rawRows[0], spec.cursor);
    if (next === null) break;
    before = next;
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
  const key = `${product}|${sinceS}-${beforeS}`;
  const cached = useOrderflowHistoryCache((s) => s.entries[key]);
  const result = cached ?? IDLE;

  useEffect(() => {
    if (!enabled) return; // disabled → return IDLE below, no fetch, no sync setState
    let aborted = false;
    const isAborted = () => aborted;
    const setResult = (value: RawResult) => useOrderflowHistoryCache.getState().put(key, value);
    // Loading is entered on the WINDOW change, not per run: the gate may hold the fetch
    // until the handshake lands, and a reconnect re-hydrate must not flash the tiles
    // back to `—` over rows that are still on screen. Over a WARM cache it is not
    // entered at all — blanking a remount is the cold reload the cache exists to
    // remove — and the same flag decides whether a failure may repaint `error`, so a
    // refresh that fails over rows already on screen leaves them there (U17, U12's rule).
    // Read fresh, never off a closure — the effect outlives many cache writes.
    const isCold = () => useOrderflowHistoryCache.getState().entries[key]?.status !== 'done';
    if (isCold()) setResult({ rows: [], status: 'loading', truncated: false });
    const run = async () => {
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
        if (!aborted && isCold()) setResult({ rows: [], status: 'error', truncated: false });
      }
    };
    // D-H1: fire once connected, and again on every reconnect so a WS outage self-heals
    // instead of leaving the tape permanently empty.
    const stopGate = onEachConnect(ds, product, () => void run());
    return () => {
      aborted = true;
      stopGate();
    };
  }, [ds, product, sinceS, beforeS, enabled, key]);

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
