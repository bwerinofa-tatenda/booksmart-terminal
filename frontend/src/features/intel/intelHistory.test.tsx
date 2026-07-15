/**
 * FORWARD-LOG gate (§5 P9) — the ISO-history-path + per-domain-cursor test for the two
 * domains flipped to ISO cursors (`market_briefs` cursor `created_at`; `signal_events`
 * cursor `timestamp`). The real backend serializes these cursors as ISO strings
 * (`normalize_market_brief_summary`/`normalize_signal_event_history` → `_iso(...)`);
 * left un-coerced they read as `null` and the brief AGE / timeline die like the P6
 * dead-RANGE bug. The wire cursor is NOT `timestamp` for market_briefs — asserting the
 * per-domain cursor here is the "never assume timestamp" lesson (D-H2).
 */

import { describe, expect, it } from 'vitest';
import type { ReactNode } from 'react';
import { renderHook, waitFor } from '@testing-library/react';
import { DataSourceContext } from '../../app/dataSourceContext';
import { finiteNumber } from '../../lib/guard';
import { normalizeHistoryRows } from '../../lib/historyRow';
import { getMockHistory } from '../../services/mock/history';
import { createFakeDataSource } from '../../test/shellHarness';
import { useBriefs } from './useBriefs';
import { useSignalEvents } from './useSignalEvents';

function wrapper(ds: ReturnType<typeof createFakeDataSource>) {
  return ({ children }: { children: ReactNode }) => (
    <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>
  );
}

describe('mock get_history emits ISO cursors for the P9 domains (real-backend parity)', () => {
  it('market_briefs `created_at` is an ISO string that reads as null uncoerced', () => {
    const { rows } = getMockHistory('market_briefs', 'gc', { limit: 5 });
    expect(rows.length).toBeGreaterThan(0);
    expect(typeof rows[0].created_at).toBe('string');
    expect(Number.isNaN(Date.parse(rows[0].created_at as string))).toBe(false);
    expect(finiteNumber(rows[0].created_at)).toBeNull(); // the number-only guard drops it → AGE blank
  });

  it('signal_events `timestamp` is an ISO string that reads as null uncoerced', () => {
    const { rows } = getMockHistory('signal_events', 'gc', { limit: 5 });
    expect(rows.length).toBeGreaterThan(0);
    expect(typeof rows[0].timestamp).toBe('string');
    expect(finiteNumber(rows[0].timestamp)).toBeNull();
  });
});

describe('per-domain cursor field (never assume `timestamp`)', () => {
  it('market_briefs coerces on `created_at` — the WRONG `timestamp` cursor leaves it an ISO string', () => {
    const { rows } = getMockHistory('market_briefs', 'gc', { limit: 3 });
    // Correct wire cursor for this domain:
    expect(typeof normalizeHistoryRows(rows, 'created_at')[0].created_at).toBe('number');
    // The default `timestamp` assumption would NOT coerce created_at (the D-H2 bug):
    expect(typeof normalizeHistoryRows(rows, 'timestamp')[0].created_at).toBe('string');
  });

  it('signal_events coerces on `timestamp` (the DB `ts` is serialized as `timestamp`)', () => {
    const { rows } = getMockHistory('signal_events', 'gc', { limit: 3 });
    expect(typeof normalizeHistoryRows(rows, 'timestamp')[0].timestamp).toBe('number');
  });
});

describe('P9 hooks consume the ISO real-backend shape', () => {
  it('useBriefs coerces the ISO `created_at` to epoch seconds', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', {
      instrument: 'GCQ6',
      rows: [
        { id: 7, created_at: new Date(1_780_000_000 * 1000).toISOString(), brief_type: 'session', killzone: 'NEW_YORK' },
      ],
    });
    const { result } = renderHook(() => useBriefs('gc'), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.list.length).toBe(1));
    expect(result.current.list[0].createdAt).toBe(1_780_000_000);
    expect(result.current.selectedId).toBe('7'); // newest auto-selected
  });

  it('useSignalEvents coerces the ISO `timestamp` and groups by signal_id', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', {
      instrument: 'GCQ6',
      rows: [
        { signal_id: 'SIG-1', timestamp: new Date(1_780_000_000 * 1000).toISOString(), update_type: 'TARGET_HIT', target_index: 0 },
        { signal_id: 'SIG-1', timestamp: new Date(1_780_000_600 * 1000).toISOString(), update_type: 'CONFIRMATION', target_index: null },
      ],
    });
    const { result } = renderHook(() => useSignalEvents('gc'), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.size).toBe(1));
    const rows = result.current.get('SIG-1') ?? [];
    expect(rows).toHaveLength(2);
    expect(typeof rows[0].timestamp).toBe('number');
    expect(rows[0].timestamp).toBe(1_780_000_600); // newest-first
  });
});
