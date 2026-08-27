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
 *
 * Cross-product scoping (Fix 6): on the shared `booksmart_data` DB the backend signal
 * queries (`list_signals`/`get_signal`) carry NO instrument filter, so a product's load
 * can include a SIBLING product's signals (an NQ pin on the ES axis). `instrument` is the
 * active product's root symbol (HELLO facts) — cards + live SIGNAL_CREATED whose instrument
 * doesn't match are dropped at the store WRITE, scoping BOTH the board and the chart pins
 * (both read the product-keyed slice). Best-effort: a card with no instrument, or a load
 * before HELLO facts arrive (`instrument === null`), cannot be scoped and is kept — the
 * REAL fix is a backend instrument filter (FLAGGED for the shared-spine cutover).
 */

import { useEffect } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import { finiteNumber, isArray, isObject, str } from '../../lib/guard';
import { onEachConnect } from '../../services/datasource/connectionGate';
import type { ProductId } from '../../products/registry';
import { type SignalCard, useSignalStore } from '../../store/signals';
import { parseSignalCard } from './signalCard';

const SESSION_LIMIT = 30;
const SIGNAL_LIMIT = 20; // cap the get_signal fan-out for the newest session

/** A card belongs to the active product when its instrument matches the product root
 *  (full contract "GCQ6" and the bare root "GC" both start with "GC"). A null root (pre-
 *  HELLO) or a card with no instrument can't be scoped → kept. Heuristic — see FLAG. */
export function belongsToProduct(cardInstrument: string, root: string | null): boolean {
  if (root === null || root === '' || cardInstrument === '') return true;
  return cardInstrument === root || cardInstrument.startsWith(root);
}

export function useSignalFeed(product: ProductId, instrument: string | null): void {
  const ds = useDataSource();
  const loadInitial = useSignalStore((s) => s.loadInitial);
  const upsertCreated = useSignalStore((s) => s.upsertCreated);
  const applyUpdated = useSignalStore((s) => s.applyUpdated);

  // sessions → signals initial load. Gated on connected (D-H1) — the ungated on-mount
  // request rejected on a live cold start, silently losing the board.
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
          if (c && belongsToProduct(c.instrument, instrument)) cards.push(c);
        }
        if (cards.length > 0) loadInitial(product, cards);
      } catch {
        // board stays empty on error (honest empty-state)
      }
    };
    const stopGate = onEachConnect(ds, product, () => void run());
    return () => {
      aborted = true;
      stopGate();
    };
  }, [ds, product, instrument, loadInitial]);

  // live lifecycle.
  useEffect(() => {
    const unsubs = [
      ds.subscribe(product, 'SIGNAL_CREATED', (ev) => {
        const card = parseSignalCard(ev);
        if (card && belongsToProduct(card.instrument, instrument)) upsertCreated(product, card);
      }),
      ds.subscribe(product, 'SIGNAL_UPDATED', (ev) => {
        if (!isObject(ev)) return;
        const sid = ev.signal_id;
        const updateType = str(ev.update_type);
        if (sid === undefined || sid === null || updateType === null) return;
        // No instrument on the wire frame; applyUpdated matches by id within the already
        // instrument-scoped product slice, so it can't touch a sibling product's card.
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
  }, [ds, product, instrument, upsertCreated, applyUpdated]);
}
