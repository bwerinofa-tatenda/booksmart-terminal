/**
 * useSignalFeed (§5 P9, ★ cross-feature) — POPULATES the shared `useSignalStore`
 * that BOTH the SignalBoard and the chart's P4b pins overlay consume.
 *
 *  - Initial load: `list_signal_sessions` → newest session → `list_signals` →
 *    `get_signal {code}` per summary → full cards → `loadInitial` (the existing
 *    v1 `sessions → signals` action chain; `signal_code` feeds `get_signal`).
 *  - Live SIGNAL_CREATED → `upsertCreated`; SIGNAL_UPDATED → `applyUpdated`
 *    (the pinned lifecycle reducer lives in the store).
 *
 * Pure side-effect hook: it writes only to the store (no React state) so mounting
 * it never re-renders its host — safe for the chart hot path if ever colocated.
 */

import { useEffect } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import { finiteNumber, isArray, isObject, str } from '../../lib/guard';
import type { ProductId } from '../../products/registry';
import { type SignalCard, useSignalStore } from '../../store/signals';
import { parseSignalCard } from './signalCard';

const SESSION_LIMIT = 30;
const SIGNAL_LIMIT = 20; // cap the get_signal fan-out for the newest session

export function useSignalFeed(product: ProductId): void {
  const ds = useDataSource();
  const loadInitial = useSignalStore((s) => s.loadInitial);
  const upsertCreated = useSignalStore((s) => s.upsertCreated);
  const applyUpdated = useSignalStore((s) => s.applyUpdated);

  // sessions → signals initial load.
  useEffect(() => {
    let aborted = false;
    const run = async () => {
      try {
        const sessionsReply = await ds.request(product, 'list_signal_sessions', { limit: SESSION_LIMIT });
        if (aborted || !isArray(sessionsReply) || sessionsReply.length === 0) return;
        const first = sessionsReply[0];
        const session = isObject(first) ? str(first.session) : null;
        if (session === null) return;

        const summariesReply = await ds.request(product, 'list_signals', { session, limit: SIGNAL_LIMIT });
        if (aborted || !isArray(summariesReply)) return;
        const codes: string[] = [];
        for (const s of summariesReply) {
          if (!isObject(s)) continue;
          const code = s.signal_code ?? s.signal_id; // signal_code feeds get_signal
          if (code !== undefined && code !== null) codes.push(String(code));
        }
        const fulls = await Promise.all(
          codes.map((code) => ds.request(product, 'get_signal', { code }).catch(() => null)),
        );
        if (aborted) return;
        const cards: SignalCard[] = [];
        for (const f of fulls) {
          const c = parseSignalCard(f);
          if (c) cards.push(c);
        }
        if (cards.length > 0) loadInitial(product, cards);
      } catch {
        // board stays empty on error (honest empty-state)
      }
    };
    void run();
    return () => {
      aborted = true;
    };
  }, [ds, product, loadInitial]);

  // live lifecycle.
  useEffect(() => {
    const unsubs = [
      ds.subscribe(product, 'SIGNAL_CREATED', (ev) => {
        const card = parseSignalCard(ev);
        if (card) upsertCreated(product, card);
      }),
      ds.subscribe(product, 'SIGNAL_UPDATED', (ev) => {
        if (!isObject(ev)) return;
        const sid = ev.signal_id;
        const updateType = str(ev.update_type);
        if (sid === undefined || sid === null || updateType === null) return;
        applyUpdated(product, {
          signalId: String(sid),
          updateType,
          targetIndex: finiteNumber(ev.target_index),
        });
      }),
    ];
    return () => {
      for (const u of unsubs) u();
    };
  }, [ds, product, upsertCreated, applyUpdated]);
}
