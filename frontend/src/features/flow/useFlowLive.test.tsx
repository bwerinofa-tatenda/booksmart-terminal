import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { ReactNode } from 'react';
import { act, renderHook } from '@testing-library/react';
import { DataSourceContext } from '../../app/dataSourceContext';
import { createFakeDataSource, type FakeDataSource } from '../../test/shellHarness';
import type { SessionSpec } from '../../types/hello';
import { useFlowLive } from './useFlowLive';

function wrapper(ds: FakeDataSource) {
  return ({ children }: { children: ReactNode }) => (
    <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>
  );
}

const delta = (fullCvd: number) => ({
  eventType: 'DELTA',
  instrument: 'GCQ6',
  timestamp: 1,
  timeframes: {},
  full_session_cvd: fullCvd,
});

describe('useFlowLive — enabled gate (Fix B)', () => {
  it('subscribes only while enabled; toggling LIVE↔RANGE unsubscribes then re-subscribes', () => {
    const ds = createFakeDataSource();
    const { result, rerender } = renderHook(({ enabled }) => useFlowLive('gc', enabled), {
      wrapper: wrapper(ds),
      initialProps: { enabled: true },
    });

    // LIVE: subscribed → the DELTA event flows through.
    act(() => ds.emit('gc', 'DELTA', delta(100)));
    expect(result.current.fullCvd).toBe(100);

    // → RANGE: hook returns the empty snapshot AND the subscription is torn down,
    // so an event emitted while disabled is never received.
    rerender({ enabled: false });
    expect(result.current.fullCvd).toBeNull();
    act(() => ds.emit('gc', 'DELTA', delta(200)));
    expect(result.current.fullCvd).toBeNull();

    // → LIVE again: re-subscribed. The value is the last one seen BEFORE RANGE
    // (100, not 200 — proving the disabled emit was dropped), and a fresh event
    // now flows through again.
    rerender({ enabled: true });
    expect(result.current.fullCvd).toBe(100);
    act(() => ds.emit('gc', 'DELTA', delta(300)));
    expect(result.current.fullCvd).toBe(300);
  });

  it('never subscribes when it starts disabled', () => {
    const ds = createFakeDataSource();
    const { result } = renderHook(() => useFlowLive('gc', false), { wrapper: wrapper(ds) });
    act(() => ds.emit('gc', 'DELTA', delta(500)));
    expect(result.current.fullCvd).toBeNull();
    expect(result.current.delta).toBeNull();
  });
});

describe('useFlowLive — pre-close frames (market closed, last info) + AS OF', () => {
  it('parses each pre-close panel frame and stamps asOf = the newest frame ts', () => {
    const ds = createFakeDataSource();
    const { result } = renderHook(() => useFlowLive('gc'), { wrapper: wrapper(ds) });

    act(() => {
      ds.emit('gc', 'COB_SNAPSHOT', {
        eventType: 'COB_SNAPSHOT',
        ts: 300,
        mid: 4022.85,
        bins: [
          { price: 4022.75, bid: 120, ask: 80 },
          { price: 4022.95, bid: 60, ask: 140 },
        ],
        balance: { bid_pct: 0.51, near_bid_pct: 0.49 },
        regime: { state: 'RANGE', confidence: 0.71 },
      });
      ds.emit('gc', 'DELTA', {
        eventType: 'DELTA',
        timestamp: 299,
        full_session_cvd: 1234,
        killzone_cvd: 200,
        timeframes: {
          '30m': {
            delta: 450,
            buy_volume: 3000,
            sell_volume: 2550,
            imbalance: 0.99,
            delta_rate: 12,
            trade_count: 40,
            returns_points: 3.2,
            returns_pct: 0.1,
            window_fill_pct: 0.99,
            window_seconds: 1800,
          },
        },
      });
      ds.emit('gc', 'SVI', { eventType: 'SVI', timestamp: 100, flow_regime: 'NEUTRAL', signed_pressure_short: 0.12 });
      ds.emit('gc', 'REGIME_UPDATE', {
        eventType: 'REGIME_UPDATE',
        ts: 250,
        timeframes: { '5m': { price_regime: null, vol_regime: null, returns_points: 2.5, range_points: 4 } },
      });
      ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: 300, name: 'NEW_YORK' });
    });

    // ORDER BOOK — bins summed client-side into bid/ask totals; balance present.
    expect(result.current.cob?.balance?.bid_pct).toBe(0.51);
    expect(result.current.cob?.bidTotal).toBe(180);
    expect(result.current.cob?.askTotal).toBe(220);
    expect(result.current.cob?.regime?.state).toBe('RANGE');
    // CUMULATIVE DELTA — per-TF values + returns_points (RET PTS).
    expect(result.current.delta?.['30m']?.delta).toBe(450);
    expect(result.current.delta?.['30m']?.returns_points).toBe(3.2);
    expect(result.current.fullCvd).toBe(1234);
    // SVI · FLOW REGIME.
    expect(result.current.svi?.regime).toBe('NEUTRAL');
    // REGIME MONITOR — warmup: price/vol stay null (→ `·`), returns_points still present.
    expect(result.current.regime?.['5m']?.price_regime).toBeNull();
    expect(result.current.regime?.['5m']?.vol_regime).toBeNull();
    expect(result.current.regime?.['5m']?.returns_points).toBe(2.5);
    expect(result.current.killzone).toBe('NEW_YORK');
    // AS OF = the newest frame ts (COB & killzone at 300), not the older SVI (100).
    expect(result.current.asOf).toBe(300);
  });
});

describe('useFlowLive — closed-market restart SVI seed (round-3 FIX 7)', () => {
  const sviRow = { flow_regime: 'DRIFT_LONG', signed_pressure_short: 0.42, timestamp: 1712345678 };

  it('no frame → seeds SVI from the newest history row (renders + AS OF stamp)', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { rows: [sviRow] });
    const { result } = renderHook(() => useFlowLive('gc'), { wrapper: wrapper(ds) });
    await act(async () => {
      await Promise.resolve();
    });
    expect(result.current.svi?.regime).toBe('DRIFT_LONG');
    expect(result.current.svi?.pressShort).toBe(0.42);
    expect(result.current.asOf).toBe(1712345678); // AS-OF from the seeded row
  });

  it('a synchronously-replayed cached SVI frame → NO history fetch (no double-fire)', () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { rows: [sviRow] });
    const origSub = ds.subscribe.bind(ds);
    ds.subscribe = ((p, ev, cb) => {
      const un = origSub(p, ev, cb);
      // The connect-replay cache delivers the last SVI frame synchronously on subscribe.
      if (ev === 'SVI') (cb as (x: unknown) => void)({ eventType: 'SVI', timestamp: 5, flow_regime: 'CHOPPY', signed_pressure_short: 0.1 });
      return un;
    }) as typeof ds.subscribe;
    const { result } = renderHook(() => useFlowLive('gc'), { wrapper: wrapper(ds) });
    expect(result.current.svi?.regime).toBe('CHOPPY');
    expect(ds.requests.filter((r) => r.action === 'get_history')).toHaveLength(0);
  });

  it('a live frame that arrives before the seed lands wins (no overwrite)', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { rows: [{ flow_regime: 'SEEDED', signed_pressure_short: 0.99, timestamp: 1 }] });
    const { result } = renderHook(() => useFlowLive('gc'), { wrapper: wrapper(ds) });
    act(() => ds.emit('gc', 'SVI', { eventType: 'SVI', timestamp: 9, flow_regime: 'LIVE', signed_pressure_short: 0.2 }));
    await act(async () => {
      await Promise.resolve();
      await Promise.resolve();
    });
    expect(result.current.svi?.regime).toBe('LIVE'); // the live frame, not the seed
  });
});

// PRIOR SESSION CVD (operator 2026-07-27: "prior session cvd is not working"). It used
// to be captured client-side — the page had to be OPEN across a killzone rollover, in one
// unbroken app session, with nothing persisting it — so it was blank essentially always,
// and mislabelled when it did fire (`full_session_cvd` is the TRADING-DAY total, not the
// session's). It is now READ from the `session_cvd` table, whose `window_cvd` column is
// the killzone-window CVD the backend resets at each boundary.
describe('useFlowLive — PRIOR SESSION CVD from history', () => {
  const SESSIONS: readonly SessionSpec[] = [
    { name: 'SYDNEY', start_utc: '21:00', end_utc: '00:00' },
    { name: 'ASIA', start_utc: '00:00', end_utc: '07:00' },
    { name: 'LONDON', start_utc: '07:00', end_utc: '13:00' },
    { name: 'NEW_YORK', start_utc: '13:00', end_utc: '21:00' },
  ];
  // now = 2026-07-20T09:00Z (a Monday) → the trading day started Sun 2026-07-19T21:00Z.
  const DAY_START = Math.floor(Date.UTC(2026, 6, 19, 21, 0, 0) / 1000);

  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2026-07-20T09:00:00Z'));
  });
  afterEach(() => {
    vi.useRealTimers();
  });

  const killzoneUpdate = (name: string) => ({ eventType: 'KILLZONE_UPDATE', ts: 1, name });
  const historyCalls = (ds: FakeDataSource) =>
    ds.requests.filter((r) => r.action === 'get_history' && r.params?.domain === 'session_cvd');

  it("asks for the newest row before THIS session's start and renders its window_cvd", async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('session_cvd', { rows: [{ timestamp: '2026-07-20T06:59:50Z', window_cvd: -525 }] });
    const { result } = renderHook(() => useFlowLive('gc', true, SESSIONS), { wrapper: wrapper(ds) });

    act(() => ds.emit('gc', 'KILLZONE_UPDATE', killzoneUpdate('LONDON')));
    await act(async () => {
      await Promise.resolve();
    });

    // LONDON opens 07:00 UTC = 10h after the 21:00 boundary. `before` is STRICTLY
    // before, which is the safe direction: the backend's per-killzone reset lands ~1s
    // AFTER the boundary (measured on the live DB), so including the boundary second
    // would return the NEW session's opening 0 instead of the old session's close.
    expect(historyCalls(ds)).toHaveLength(1);
    expect(historyCalls(ds)[0].params?.before).toBe(DAY_START + 10 * 3600);
    expect(historyCalls(ds)[0].params?.limit).toBe(1);
    expect(result.current.priorSessionCvd).toBe(-525);
  });

  it('SYDNEY reads back across the trading-day boundary (the prior day\'s NEW_YORK close)', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('session_cvd', { rows: [{ window_cvd: 1400 }] });
    const { result } = renderHook(() => useFlowLive('gc', true, SESSIONS), { wrapper: wrapper(ds) });

    act(() => ds.emit('gc', 'KILLZONE_UPDATE', killzoneUpdate('SYDNEY')));
    await act(async () => {
      await Promise.resolve();
    });

    // SYDNEY's start IS the trading-day boundary, so the row that answers is on the
    // day before — the wrap must not fold it onto the current day's 21:00.
    expect(historyCalls(ds)[0].params?.before).toBe(DAY_START);
    expect(result.current.priorSessionCvd).toBe(1400);
  });

  it('a rollover re-reads at the new boundary — the live session becomes the prior one', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('session_cvd', { rows: [{ window_cvd: 10 }] });
    renderHook(() => useFlowLive('gc', true, SESSIONS), { wrapper: wrapper(ds) });

    act(() => ds.emit('gc', 'KILLZONE_UPDATE', killzoneUpdate('LONDON')));
    await act(async () => {
      await Promise.resolve();
    });
    act(() => ds.emit('gc', 'KILLZONE_UPDATE', killzoneUpdate('NEW_YORK')));
    await act(async () => {
      await Promise.resolve();
    });

    expect(historyCalls(ds).map((r) => r.params?.before)).toEqual([
      DAY_START + 10 * 3600, // LONDON 07:00
      DAY_START + 16 * 3600, // NEW_YORK 13:00
    ]);
  });

  it('a repeated KILLZONE_UPDATE for the same session does not re-read', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('session_cvd', { rows: [{ window_cvd: 10 }] });
    renderHook(() => useFlowLive('gc', true, SESSIONS), { wrapper: wrapper(ds) });

    act(() => {
      ds.emit('gc', 'KILLZONE_UPDATE', killzoneUpdate('LONDON'));
      ds.emit('gc', 'KILLZONE_UPDATE', killzoneUpdate('LONDON'));
    });
    await act(async () => {
      await Promise.resolve();
    });

    // KILLZONE_UPDATE ticks continuously; only a CHANGE of session is a rollover.
    expect(historyCalls(ds)).toHaveLength(1);
  });

  it('no session specs (the detail pages) → no read, and "—" rather than a wrong number', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('session_cvd', { rows: [{ window_cvd: 999 }] });
    const { result } = renderHook(() => useFlowLive('gc'), { wrapper: wrapper(ds) });

    act(() => ds.emit('gc', 'KILLZONE_UPDATE', killzoneUpdate('LONDON')));
    await act(async () => {
      await Promise.resolve();
    });

    expect(historyCalls(ds)).toHaveLength(0);
    expect(result.current.priorSessionCvd).toBeNull();
  });

  it('no killzone frame yet → nothing to read back from', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('session_cvd', { rows: [{ window_cvd: 999 }] });
    const { result } = renderHook(() => useFlowLive('gc', true, SESSIONS), { wrapper: wrapper(ds) });
    await act(async () => {
      await Promise.resolve();
    });
    expect(historyCalls(ds)).toHaveLength(0);
    expect(result.current.priorSessionCvd).toBeNull();
  });

  it('an empty page (start of history) leaves the stat at "—", never 0', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('session_cvd', { rows: [] });
    const { result } = renderHook(() => useFlowLive('gc', true, SESSIONS), { wrapper: wrapper(ds) });
    act(() => ds.emit('gc', 'KILLZONE_UPDATE', killzoneUpdate('ASIA')));
    await act(async () => {
      await Promise.resolve();
    });
    expect(historyCalls(ds)).toHaveLength(1);
    expect(result.current.priorSessionCvd).toBeNull();
  });
});
