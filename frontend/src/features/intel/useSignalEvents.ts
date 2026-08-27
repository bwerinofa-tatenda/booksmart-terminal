/**
 * useSignalEvents (§5 P9) — the per-signal lifecycle timeline. Fetches the
 * `signal_events` history domain and groups rows by `signal_id` (newest-first)
 * for the SignalBoard cards.
 *
 * The wire cursor is `timestamp` (history_api `normalize_signal_event_history` →
 * `_iso(row.ts)`; the DB column `ts` is SERIALIZED as `timestamp`), coerced
 * ISO→epoch via the shared `lib/historyRow`. The one-shot history seed is gated on
 * connected (D-H1); while Intel is mounted, live `SIGNAL_UPDATED` frames are appended
 * to the matching signal's timeline so a `TARGET_HIT` shows immediately (§5 P9).
 */

import { useEffect, useState } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import { finiteNumber, isArray, isObject, str } from '../../lib/guard';
import { normalizeHistoryRows } from '../../lib/historyRow';
import { onEachConnect } from '../../services/datasource/connectionGate';
import type { ProductId } from '../../products/registry';
import { rangeBounds, type TimeContext } from '../../components/RangePicker';

const EVENTS_LIMIT = 500;
const EVENTS_CURSOR = 'timestamp';

export interface SignalEventRow {
  timestamp: number | null; // epoch seconds
  updateType: string;
  targetIndex: number | null;
}

export type SignalEventsMap = ReadonlyMap<string, readonly SignalEventRow[]>;

const EMPTY: SignalEventsMap = new Map();

export function useSignalEvents(product: ProductId, ctx: TimeContext = { mode: 'LIVE' }): SignalEventsMap {
  const ds = useDataSource();
  const [map, setMap] = useState<SignalEventsMap>(EMPTY);
  // Depend on the bounds, not on `ctx`: RangePicker hands back a fresh object every change.
  const { since, before } = rangeBounds(ctx);

  useEffect(() => {
    let aborted = false;
    const run = async () => {
      try {
        const reply = await ds.request(product, 'get_history', {
          domain: 'signal_events',
          limit: EVENTS_LIMIT,
          ...(since !== null && before !== null ? { since, before } : {}),
        });
        if (aborted) return;
        const raw = isObject(reply) && isArray(reply.rows) ? (reply.rows as Record<string, unknown>[]) : [];
        const rows = normalizeHistoryRows(raw, EVENTS_CURSOR); // ISO timestamp → epoch
        const grouped = new Map<string, SignalEventRow[]>();
        for (const r of rows) {
          const sid = r.signal_id;
          if (sid === undefined || sid === null) continue;
          const updateType = str(r.update_type);
          if (updateType === null) continue;
          const key = String(sid);
          const list = grouped.get(key) ?? [];
          list.push({
            timestamp: finiteNumber(r.timestamp),
            updateType,
            targetIndex: finiteNumber(r.target_index),
          });
          grouped.set(key, list);
        }
        // newest-first within each signal
        for (const list of grouped.values()) list.sort((a, b) => (b.timestamp ?? 0) - (a.timestamp ?? 0));
        setMap(grouped);
      } catch {
        if (!aborted) setMap(EMPTY);
      }
    };
    // Seed gated on connected (D-H1); a reconnect re-hydrates (authoritative replace,
    // which subsumes any live rows appended since the prior seed).
    const stopGate = onEachConnect(ds, product, () => void run());

    // Live SIGNAL_UPDATED → prepend to the matching signal's timeline while Intel is
    // mounted (the seed is one-shot), so a TARGET_HIT / STOP_HIT surfaces immediately.
    // The wire frame carries no ts (serialize_signal_updated), so stamp the client receive
    // time — it sorts newest-first to the top of the card timeline.
    const unsub = ds.subscribe(product, 'SIGNAL_UPDATED', (ev) => {
      if (!isObject(ev)) return;
      const sid = ev.signal_id;
      const updateType = str(ev.update_type);
      if (sid === undefined || sid === null || updateType === null) return;
      const key = String(sid);
      const row: SignalEventRow = {
        timestamp: finiteNumber(ev.timestamp) ?? Math.floor(Date.now() / 1000),
        updateType,
        targetIndex: finiteNumber(ev.target_index),
      };
      setMap((prev) => {
        const next = new Map(prev);
        next.set(key, [row, ...(next.get(key) ?? [])]); // newest-first
        return next;
      });
    });

    return () => {
      aborted = true;
      stopGate();
      unsub();
    };
  }, [ds, product, since, before]);

  return map;
}
