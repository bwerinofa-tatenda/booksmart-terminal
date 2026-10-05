/**
 * FORWARD-LOG gate (§5 P9) — the ISO-history-path + per-domain-cursor test for the
 * `market_briefs` domain, whose cursor is `created_at` and is serialized as an ISO string.
 * The real backend serializes this cursor as an ISO string
 * (`normalize_market_brief_summary` → `_iso(...)`);
 * left un-coerced it reads as `null` and the brief AGE dies like the P6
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
});

describe('per-domain cursor field (never assume `timestamp`)', () => {
  it('market_briefs coerces on `created_at` — the WRONG `timestamp` cursor leaves it an ISO string', () => {
    const { rows } = getMockHistory('market_briefs', 'gc', { limit: 3 });
    // Correct wire cursor for this domain:
    expect(typeof normalizeHistoryRows(rows, 'created_at')[0].created_at).toBe('number');
    // The default `timestamp` assumption would NOT coerce created_at (the D-H2 bug):
    expect(typeof normalizeHistoryRows(rows, 'timestamp')[0].created_at).toBe('string');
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
});
