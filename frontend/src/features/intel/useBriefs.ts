/**
 * useBriefs (§5 P9) — the BriefsReader data plane.
 *
 *  - Initial list: `get_history market_briefs {limit 50}` (summaries
 *    `{id, created_at, brief_type, killzone}`, newest-first). The wire cursor is
 *    `created_at` (history_api `normalize_market_brief_summary` → `_iso(generated_at)`),
 *    coerced ISO→epoch via the shared `lib/historyRow` (never a hand parse).
 *  - Content is lazy per selection via `get_brief {id}` (a request/reply, NOT a
 *    get_history domain). Live briefs carry their content inline (no fetch needed).
 *  - Live MARKET_BRIEF prepends (camelCase `briefId`/`isWeekly` bound EXACTLY; dedup
 *    `id == briefId`) and auto-selects when the reader is on the newest brief.
 *
 * `list_briefs` is legacy — NOT used here.
 */

import { useCallback, useEffect, useRef, useState } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import { finiteNumber, isArray, isObject, str } from '../../lib/guard';
import { normalizeHistoryRows } from '../../lib/historyRow';
import { onEachConnect } from '../../services/datasource/connectionGate';
import type { ProductId } from '../../products/registry';

const LIST_LIMIT = 50;
const BRIEFS_CURSOR = 'created_at'; // wire field (renamed from DB generated_at)

export interface BriefSummary {
  id: string;
  createdAt: number | null; // epoch seconds
  briefType: string;
  killzone: string;
  /** Present for LIVE briefs (MARKET_BRIEF carries content) — skips the get_brief fetch. */
  content?: string;
}

export type ContentStatus = 'idle' | 'loading' | 'done' | 'error';

export interface BriefsState {
  list: readonly BriefSummary[];
  selectedId: string | null;
  select: (id: string) => void;
  content: string | null;
  contentStatus: ContentStatus;
}

function summaryFromRow(row: Record<string, unknown>): BriefSummary | null {
  const id = row.id;
  if (id === undefined || id === null) return null;
  return {
    id: String(id),
    createdAt: finiteNumber(row.created_at),
    briefType: str(row.brief_type) ?? '—',
    killzone: str(row.killzone) ?? '',
  };
}

export function useBriefs(product: ProductId): BriefsState {
  const ds = useDataSource();
  const [list, setList] = useState<readonly BriefSummary[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [content, setContent] = useState<string | null>(null);
  const [contentStatus, setContentStatus] = useState<ContentStatus>('idle');

  // Latest head id / selection / list, synced after each commit and read by the live
  // handler + content effect WITHOUT making them dependencies (a live prepend that isn't
  // the selection must not re-subscribe or re-fetch content).
  const headRef = useRef<string | null>(null);
  const selectedRef = useRef<string | null>(null);
  const listRef = useRef<readonly BriefSummary[]>(list);
  useEffect(() => {
    headRef.current = list.length > 0 ? list[0].id : null;
    selectedRef.current = selectedId;
    listRef.current = list;
  });

  const select = useCallback((id: string) => setSelectedId(id), []);

  // Initial list (per product; the component is keyed by product so state is fresh).
  useEffect(() => {
    let aborted = false;
    const run = async () => {
      try {
        const reply = await ds.request(product, 'get_history', {
          domain: 'market_briefs',
          limit: LIST_LIMIT,
        });
        if (aborted) return;
        const raw = isObject(reply) && isArray(reply.rows) ? (reply.rows as Record<string, unknown>[]) : [];
        const rows = normalizeHistoryRows(raw, BRIEFS_CURSOR); // ISO created_at → epoch
        const summaries: BriefSummary[] = [];
        for (const r of rows) {
          const s = summaryFromRow(r);
          if (s) summaries.push(s);
        }
        summaries.sort((a, b) => (b.createdAt ?? 0) - (a.createdAt ?? 0)); // newest-first
        setList(summaries);
        setSelectedId(summaries.length > 0 ? summaries[0].id : null);
      } catch {
        if (!aborted) setList([]);
      }
    };
    // Gate on connected (D-H1) + re-hydrate on reconnect (the live cold-start rejects
    // an ungated on-mount get_history, silently losing the list).
    const stopGate = onEachConnect(ds, product, () => void run());
    return () => {
      aborted = true;
      stopGate();
    };
  }, [ds, product]);

  // Live MARKET_BRIEF → prepend + auto-select when on the newest.
  useEffect(() => {
    const unsub = ds.subscribe(product, 'MARKET_BRIEF', (ev) => {
      if (!isObject(ev)) return;
      const briefId = ev.briefId; // camelCase — bound EXACTLY, not renamed
      if (briefId === undefined || briefId === null) return;
      const id = String(briefId);
      const brief: BriefSummary = {
        id,
        createdAt: finiteNumber(ev.timestamp),
        // Real vocabulary (briefs/repository.py _normalize_brief_type): weekly → 'weekly',
        // else the default intraday brief type 'market' (never the legacy 'session').
        briefType: ev.isWeekly === true ? 'weekly' : 'market',
        killzone: '',
        content: str(ev.content) ?? '',
      };
      // Auto-select when the reader is on the current newest (or nothing selected).
      const onNewest = selectedRef.current === null || selectedRef.current === headRef.current;
      setList((prev) => {
        if (prev.some((b) => b.id === id)) return prev; // dedup id == briefId
        return [brief, ...prev];
      });
      if (onNewest) setSelectedId(id);
    });
    return unsub;
  }, [ds, product]);

  // Lazy content for the selection (inline for live briefs, else get_brief).
  useEffect(() => {
    let aborted = false;
    const run = async () => {
      if (selectedId === null) {
        setContent(null);
        setContentStatus('idle');
        return;
      }
      const inline = listRef.current.find((b) => b.id === selectedId)?.content;
      if (inline !== undefined) {
        setContent(inline);
        setContentStatus('done');
        return;
      }
      setContentStatus('loading');
      try {
        const reply = await ds.request(product, 'get_brief', { id: selectedId });
        if (aborted) return;
        setContent(isObject(reply) ? str(reply.content) : null);
        setContentStatus('done');
      } catch {
        if (!aborted) {
          setContent(null);
          setContentStatus('error');
        }
      }
    };
    void run();
    return () => {
      aborted = true;
    };
  }, [ds, product, selectedId]);

  return { list, selectedId, select, content, contentStatus };
}
