/**
 * `useTapeLive` (§5 P6) — one subscription hub for the live event tape. Merges the
 * seven wire shapes (ABSORPTION, SWEEP, LARGE_TRADE, LARGE_TRADE_FT,
 * LIQUIDITY_MARKER, LEVEL_REACTION, EPISODE) into a deduped, newest-first `TapeEvent[]`,
 * capped at `CAP`. Dedup is by the D-H9 stable identity (source-local today; once
 * P8-0 lands the same id also collapses hydrate/replay rows). Auto-on-open
 * historical hydration is DEFERRED to backfill Phase D (P5 precedent) — this hook
 * renders ONLY live events (+ any warm-start replay the backend pushes).
 *
 * The caller REMOUNTS via `key={product}` (like useFlowLive), so a product switch
 * starts clean. `decimals` (price formatting) is read through a ref so a HELLO
 * decimals change never churns the subscription.
 */

import { useEffect, useRef, useState } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import { isObject } from '../../lib/guard';
import type { ProductId } from '../../products/registry';
import type { ContractEventType } from '../../types/events';
import { normalizeTapeEvent, type TapeEvent, type TapeKind } from './tapeEvent';

const CAP = 5000; // live ring cap (matches the perf gate)

const SUBSCRIPTIONS: readonly { event: ContractEventType; kind: TapeKind }[] = [
  { event: 'ABSORPTION', kind: 'ABSORPTION' },
  { event: 'SWEEP', kind: 'SWEEP' },
  { event: 'LARGE_TRADE', kind: 'LARGE_TRADE' },
  { event: 'LARGE_TRADE_FT', kind: 'LARGE_TRADE_FT' },
  { event: 'LIQUIDITY_MARKER', kind: 'LIQUIDITY_MARKER' },
  { event: 'LEVEL_REACTION', kind: 'LEVEL_REACTION' },
  { event: 'EPISODE', kind: 'EPISODE' },
];

export function useTapeLive(product: ProductId, decimals: number, enabled = true): readonly TapeEvent[] {
  const ds = useDataSource();
  const [events, setEvents] = useState<TapeEvent[]>([]);
  const seenRef = useRef<Set<string>>(new Set());
  const decimalsRef = useRef(decimals);

  // Keep the decimals ref current WITHOUT re-subscribing (a HELLO decimals change
  // must not churn the subscription); the ref is read only in the event callback.
  useEffect(() => {
    decimalsRef.current = decimals;
  }, [decimals]);

  useEffect(() => {
    if (!enabled) return;
    const push = (kind: TapeKind, raw: Record<string, unknown>) => {
      const ev = normalizeTapeEvent(kind, raw, decimalsRef.current);
      if (!ev || seenRef.current.has(ev.id)) return;
      seenRef.current.add(ev.id);
      setEvents((prev) => {
        // `prev` is newest-first (descending ts). This is a 7-way merge of
        // independently-timed analytics, so an OLDER-ts event can arrive late; insert
        // it at its ordered position rather than blindly prepending (which would pin a
        // stale event to the top). RANGE already sorts (`sortTapeNewestFirst`) — LIVE
        // matches. Common case (ev is the newest) stops at i=0, so this stays O(1).
        let i = 0;
        while (i < prev.length && prev[i].ts > ev.ts) i++;
        const next = prev.slice();
        next.splice(i, 0, ev);
        if (next.length > CAP) {
          for (const dropped of next.splice(CAP)) seenRef.current.delete(dropped.id);
        }
        return next;
      });
    };
    const unsubs = SUBSCRIPTIONS.map(({ event, kind }) =>
      ds.subscribe(product, event, (raw) => {
        if (isObject(raw)) push(kind, raw);
      }),
    );
    return () => {
      for (const u of unsubs) u();
    };
  }, [ds, product, enabled]);

  return events;
}
