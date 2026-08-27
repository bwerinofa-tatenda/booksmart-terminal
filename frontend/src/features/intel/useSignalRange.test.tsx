/**
 * `useSignalRange` — the RANGE data plane. Pins the session-selection rule (by the `latest`
 * timestamp, never by parsing a date out of the session key), the exact per-card window, the
 * fan-out cap boundary, cross-product scoping, and that LIVE stays a no-request path.
 */

import type { ReactNode } from 'react';
import { renderHook, waitFor } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { DataSourceContext } from '../../app/dataSourceContext';
import type { ConnectionSnapshot, DataSource } from '../../services/datasource/DataSource';
import { createFakeDataSource, type FakeDataSource, type ReplyFn } from '../../test/shellHarness';
import { type TimeContext } from '../../components/RangePicker';
import { RANGE_CARD_CAP, useSignalRange } from './useSignalRange';

/** Tz-LESS ISO, exactly what `normalize_signal_summary` and `list_signal_sessions` put on the
 *  wire (`isoformat()` on a naive datetime) — read back as UTC by `isoToEpochSeconds`. */
const ISO = (epoch: number) => new Date(epoch * 1000).toISOString().slice(0, 19);

const DAY = 86_400;
const END = 1_780_000_000;
const START = END - 7 * DAY;
const RANGE: TimeContext = { mode: 'RANGE', start: new Date(START * 1000), end: new Date(END * 1000) };

function wrapper(ds: DataSource) {
  return ({ children }: { children: ReactNode }) => (
    <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>
  );
}

interface SessionStub {
  session: string;
  latest: number;
  /** Epoch of each signal in the session; the code is `${session}#${index}`. */
  signals: number[];
  instrument?: string;
}

/** Wire up the three-action chain from a session spec, the way the real backend answers it. */
function primeSessions(ds: FakeDataSource, sessions: SessionStub[]): void {
  ds.setReply(
    'list_signal_sessions',
    sessions.map((s) => ({ session: s.session, count: s.signals.length, latest: ISO(s.latest) })),
  );
  const listSignals: ReplyFn = (params) => {
    const spec = sessions.find((s) => s.session === params?.session);
    if (!spec) return [];
    return spec.signals.map((ts, i) => ({
      signal_id: `${spec.session}#${i}`,
      signal_code: `${spec.session}#${i}`,
      signal_type: 'LONG',
      status: 'ACTIVE',
      confidence: 0.5,
      timestamp: ISO(ts),
    }));
  };
  ds.setReply('list_signals', listSignals);
  const getSignal: ReplyFn = (params) => {
    const code = String(params?.code ?? '');
    const spec = sessions.find((s) => code.startsWith(`${s.session}#`));
    const idx = Number(code.split('#')[1]);
    if (!spec || !Number.isFinite(idx)) return null;
    return {
      signal_id: code,
      instrument: spec.instrument ?? 'GCQ6',
      signal_type: 'LONG',
      confidence: 0.5,
      timestamp: ISO(spec.signals[idx]),
      entry_price: 2400,
      targets: [{ label: 'T1', price: 2410, hit: false }],
      stop_loss: 2390,
      status: 'ACTIVE',
    };
  };
  ds.setReply('get_signal', getSignal);
}

const callsTo = (ds: FakeDataSource, action: string) => ds.requests.filter((r) => r.action === action);

describe('useSignalRange session selection', () => {
  it('selects a session by its `latest`, NOT by parsing a date out of the session key', async () => {
    // The mock's current session is `GC0001NY` (services/mock/signalIds.ts) — it does not match
    // the backend's DDMMYY+killzone shape, so key-parsing silently drops the newest session.
    const ds = createFakeDataSource();
    primeSessions(ds, [
      { session: 'GC0001NY', latest: END - DAY, signals: [END - DAY] },
      { session: '200826NY', latest: START - 5 * DAY, signals: [START - 5 * DAY] },
    ]);
    const { result } = renderHook(() => useSignalRange('gc', 'GC', RANGE), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));

    const listed = callsTo(ds, 'list_signals').map((r) => r.params?.session);
    expect(listed).toContain('GC0001NY');
    expect(listed).not.toContain('200826NY'); // out of range on `latest`
    expect(result.current.cards.map((c) => c.signalId)).toEqual(['GC0001NY#0']);
    expect(result.current.sessionsInRange).toBe(1);
  });

  it('keeps a session that straddles the range end and drops only its out-of-window cards', async () => {
    // `latest` is the session's NEWEST signal, so a session running past `end` still holds
    // in-window cards. Coarse by session, exact by card.
    const ds = createFakeDataSource();
    primeSessions(ds, [
      { session: 'STRADDLE', latest: END + 3 * 3600, signals: [END + 3 * 3600, END - 3600] },
    ]);
    const { result } = renderHook(() => useSignalRange('gc', 'GC', RANGE), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));

    expect(callsTo(ds, 'list_signals')).toHaveLength(1);
    expect(result.current.cards.map((c) => c.signalId)).toEqual(['STRADDLE#1']); // the in-window one
    expect(callsTo(ds, 'get_signal')).toHaveLength(1); // the out-of-window card is never fetched
  });

  it('returns cards newest-first', async () => {
    const ds = createFakeDataSource();
    primeSessions(ds, [{ session: 'S1', latest: END - DAY, signals: [END - 5 * DAY, END - DAY, END - 3 * DAY] }]);
    const { result } = renderHook(() => useSignalRange('gc', 'GC', RANGE), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.cards.map((c) => c.timestamp)).toEqual([END - DAY, END - 3 * DAY, END - 5 * DAY]);
  });

  it('drops a sibling product`s cards (the Fix 6 cross-product guard)', async () => {
    const ds = createFakeDataSource();
    primeSessions(ds, [
      { session: 'S1', latest: END - DAY, signals: [END - DAY] },
      { session: 'S2', latest: END - 2 * DAY, signals: [END - 2 * DAY], instrument: 'NQZ6' },
    ]);
    const { result } = renderHook(() => useSignalRange('gc', 'GC', RANGE), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.cards.map((c) => c.signalId)).toEqual(['S1#0']);
  });
});

describe('useSignalRange fan-out cap', () => {
  const spread = (n: number): number[] => Array.from({ length: n }, (_, i) => END - i * 60);

  it(`exactly ${RANGE_CARD_CAP} in range is NOT truncated`, async () => {
    const ds = createFakeDataSource();
    primeSessions(ds, [{ session: 'S1', latest: END, signals: spread(RANGE_CARD_CAP) }]);
    const { result } = renderHook(() => useSignalRange('gc', 'GC', RANGE), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.truncated).toBe(false);
    expect(result.current.cards).toHaveLength(RANGE_CARD_CAP);
    expect(callsTo(ds, 'get_signal')).toHaveLength(RANGE_CARD_CAP);
  });

  it(`one past ${RANGE_CARD_CAP} truncates and keeps the NEWEST ${RANGE_CARD_CAP}`, async () => {
    const ds = createFakeDataSource();
    primeSessions(ds, [{ session: 'S1', latest: END, signals: spread(RANGE_CARD_CAP + 1) }]);
    const { result } = renderHook(() => useSignalRange('gc', 'GC', RANGE), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.truncated).toBe(true);
    expect(result.current.cards).toHaveLength(RANGE_CARD_CAP);
    expect(callsTo(ds, 'get_signal')).toHaveLength(RANGE_CARD_CAP); // the fan-out is capped, not the display
    expect(result.current.cards[0].timestamp).toBe(END); // newest kept
    expect(result.current.cards.map((c) => c.timestamp)).not.toContain(END - RANGE_CARD_CAP * 60);
  });
});

describe('useSignalRange LIVE', () => {
  it('issues NO requests and reports idle', async () => {
    const ds = createFakeDataSource();
    primeSessions(ds, [{ session: 'S1', latest: END, signals: [END] }]);
    const { result } = renderHook(() => useSignalRange('gc', 'GC', { mode: 'LIVE' }), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('idle'));
    expect(ds.requests).toHaveLength(0);
    expect(result.current.cards).toHaveLength(0);
  });
});

describe('useSignalRange failure + depth', () => {
  it('a rejected request → status error (DISTINCT from an empty range)', async () => {
    const ds: DataSource = {
      subscribe: () => () => {},
      request: () => Promise.reject(new Error('ws cold start')),
      replaceTopics: (_p, t) => Promise.resolve(t),
      connectionState: (): ConnectionSnapshot => ({ state: 'connected', since: 0, topics: [], lastError: null }),
      destroy: () => {},
    };
    const { result } = renderHook(() => useSignalRange('gc', 'GC', RANGE), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('error'));
    expect(result.current.cards).toHaveLength(0);
  });

  it('reports the oldest session the server knows about, even when out of range', async () => {
    const ds = createFakeDataSource();
    primeSessions(ds, [
      { session: 'S1', latest: END - DAY, signals: [END - DAY] },
      { session: 'OLD', latest: START - 30 * DAY, signals: [START - 30 * DAY] },
    ]);
    const { result } = renderHook(() => useSignalRange('gc', 'GC', RANGE), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.oldestAvailableMs).toBe((START - 30 * DAY) * 1000);
  });
});
