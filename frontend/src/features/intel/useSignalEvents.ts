/**
 * useSignalEvents (§5 P9) — the per-signal lifecycle timeline. Fetches the
 * `signal_events` history domain and groups rows by `signal_id` (newest-first)
 * for the SignalBoard cards.
 *
 * The wire cursor is `timestamp` (history_api `normalize_signal_event_history` →
 * `_iso(row.ts)`; the DB column `ts` is SERIALIZED as `timestamp`), coerced
 * ISO→epoch via the shared `lib/historyRow`.
 */

import { useEffect, useState } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import { finiteNumber, isArray, isObject, str } from '../../lib/guard';
import { normalizeHistoryRows } from '../../lib/historyRow';
import type { ProductId } from '../../products/registry';

const EVENTS_LIMIT = 500;
const EVENTS_CURSOR = 'timestamp';

export interface SignalEventRow {
  timestamp: number | null; // epoch seconds
  updateType: string;
  targetIndex: number | null;
}

export type SignalEventsMap = ReadonlyMap<string, readonly SignalEventRow[]>;

const EMPTY: SignalEventsMap = new Map();

export function useSignalEvents(product: ProductId): SignalEventsMap {
  const ds = useDataSource();
  const [map, setMap] = useState<SignalEventsMap>(EMPTY);

  useEffect(() => {
    let aborted = false;
    const run = async () => {
      try {
        const reply = await ds.request(product, 'get_history', {
          domain: 'signal_events',
          limit: EVENTS_LIMIT,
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
    void run();
    return () => {
      aborted = true;
    };
  }, [ds, product]);

  return map;
}
