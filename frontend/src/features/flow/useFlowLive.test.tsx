import { describe, expect, it } from 'vitest';
import type { ReactNode } from 'react';
import { act, renderHook } from '@testing-library/react';
import { DataSourceContext } from '../../app/dataSourceContext';
import { createFakeDataSource, type FakeDataSource } from '../../test/shellHarness';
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
    // Scoped to the SVI domain: the markers hydrate (T17) shares the `get_history`
    // action, so an action-only filter would no longer pin what this test pins.
    expect(
      ds.requests.filter((r) => r.action === 'get_history' && r.params?.domain === 'svi'),
    ).toHaveLength(0);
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

/**
 * T17. The COB card's stacking/pulling rows were always empty on load: the hook filled
 * `markers` only from the live `LIQUIDITY_MARKER` subscription, and arrival is bursty
 * (max observed gap 11.9h on ES), so any load inside a gap showed nothing. The backend
 * has served the right shape all along (`liquidity_markers` → the live field names).
 *
 * Unlike the SVI seed this one does NOT stand down when a live event has arrived: the
 * card shows the four NEWEST markers, and one live marker is not four, so history is
 * still needed. The merge is therefore by id and newest-first, not first-writer-wins.
 */
describe('useFlowLive: LIQUIDITY_MARKER history hydrate (T17)', () => {
  /** Wire shape: ISO `timestamp` exactly as `normalize_liquidity_marker_history` emits it. */
  const row = (iso: string, eventType: string, price: number) => ({
    timestamp: iso,
    event_type: eventType,
    side: 'BID',
    price_level: price,
    volume_delta: 40,
    at_key_level: false,
    size_bucket: 'LARGE',
  });

  it('no live marker → hydrates from history, newest first, ISO timestamps coerced', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('liquidity_markers', {
      rows: [
        row('2026-08-12T10:00:00Z', 'STACKING', 4020),
        row('2026-08-12T10:01:00Z', 'PULLING', 4021),
        row('2026-08-12T10:02:00Z', 'STACKING', 4022),
      ],
    });
    const { result } = renderHook(() => useFlowLive('gc'), { wrapper: wrapper(ds) });
    await act(async () => {
      await Promise.resolve();
      await Promise.resolve();
    });

    expect(result.current.markers.map((m) => m.price)).toEqual([4022, 4021, 4020]);
    expect(result.current.markers[0]?.eventType).toBe('STACKING');
    // ISO to epoch seconds, so `fmtAge` gets a number rather than its null-state dash.
    expect(result.current.markers[0]?.ts).toBe(Date.parse('2026-08-12T10:02:00Z') / 1000);
  });

  it('requests the markers domain at the display cap', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('liquidity_markers', { rows: [] });
    renderHook(() => useFlowLive('gc'), { wrapper: wrapper(ds) });
    await act(async () => {
      await Promise.resolve();
    });
    const req = ds.requests.find(
      (r) => r.action === 'get_history' && r.params?.domain === 'liquidity_markers',
    );
    expect(req).toBeDefined();
    expect(req?.params?.limit).toBe(4);
  });

  it('merges a live marker with history: newest four, deduped, live not lost', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('liquidity_markers', {
      rows: [
        row('2026-08-12T10:00:00Z', 'STACKING', 4020),
        row('2026-08-12T10:01:00Z', 'PULLING', 4021),
        row('2026-08-12T10:02:00Z', 'STACKING', 4022),
        row('2026-08-12T10:03:00Z', 'PULLING', 4023),
        row('2026-08-12T10:04:00Z', 'STACKING', 4024),
      ],
    });
    const { result } = renderHook(() => useFlowLive('gc'), { wrapper: wrapper(ds) });

    // A live marker NEWER than every history row, plus a re-delivery of one history row
    // (the persisted row and the live frame carry the same ts/price/type → same id).
    act(() => {
      ds.emit('gc', 'LIQUIDITY_MARKER', {
        eventType: 'LIQUIDITY_MARKER',
        timestamp: Date.parse('2026-08-12T10:05:00Z') / 1000,
        event_type: 'PULLING',
        side: 'ASK',
        price_level: 4025,
        volume_delta: -10,
        at_key_level: true,
        size_bucket: 'HUGE',
      });
      ds.emit('gc', 'LIQUIDITY_MARKER', {
        eventType: 'LIQUIDITY_MARKER',
        timestamp: Date.parse('2026-08-12T10:04:00Z') / 1000,
        event_type: 'STACKING',
        side: 'BID',
        price_level: 4024,
        // The history row for this same event says false. Same id either way, so this
        // field is what distinguishes which of the two survived the collision.
        at_key_level: true,
        volume_delta: 40,
        size_bucket: 'LARGE',
      });
    });
    await act(async () => {
      await Promise.resolve();
      await Promise.resolve();
    });

    // Four newest overall, the live one still first, and 4024 appears ONCE.
    expect(result.current.markers.map((m) => m.price)).toEqual([4025, 4024, 4023, 4022]);
    expect(result.current.markers[0]?.atKeyLevel).toBe(true);
    // The LIVE parse of 4024 won the id collision, not the seeded one.
    expect(result.current.markers[1]?.atKeyLevel).toBe(true);
  });

  /**
   * Both tests below drive the LIVE path with an EMPTY history reply, which is the gap the
   * three above leave: each of them lands a hydrate, and the hydrate is the writer that
   * dedupes and caps. Nothing exercised the live writer on its own, so its cap and its
   * missing dedup were both invisible to a green suite.
   */
  const liveMarker = (iso: string, eventType: string, price: number) => ({
    eventType: 'LIQUIDITY_MARKER',
    timestamp: Date.parse(iso) / 1000,
    event_type: eventType,
    side: 'BID',
    price_level: price,
    volume_delta: 40,
    at_key_level: false,
    size_bucket: 'LARGE',
  });

  it('five live markers and no history: the four newest survive the cap', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('liquidity_markers', { rows: [] });
    const { result } = renderHook(() => useFlowLive('gc'), { wrapper: wrapper(ds) });

    act(() => {
      ds.emit('gc', 'LIQUIDITY_MARKER', liveMarker('2026-08-12T10:00:00Z', 'STACKING', 4020));
      ds.emit('gc', 'LIQUIDITY_MARKER', liveMarker('2026-08-12T10:01:00Z', 'PULLING', 4021));
      ds.emit('gc', 'LIQUIDITY_MARKER', liveMarker('2026-08-12T10:02:00Z', 'STACKING', 4022));
      ds.emit('gc', 'LIQUIDITY_MARKER', liveMarker('2026-08-12T10:03:00Z', 'PULLING', 4023));
      ds.emit('gc', 'LIQUIDITY_MARKER', liveMarker('2026-08-12T10:04:00Z', 'STACKING', 4024));
    });
    await act(async () => {
      await Promise.resolve();
    });

    expect(result.current.markers.map((m) => m.price)).toEqual([4024, 4023, 4022, 4021]);
  });

  it('the same live marker delivered twice appears once', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('liquidity_markers', { rows: [] });
    const { result } = renderHook(() => useFlowLive('gc'), { wrapper: wrapper(ds) });

    // The server replays its LIQUIDITY_MARKER ring to every new client, so a reconnect
    // re-delivers frames the client already holds. Same ts/price/type → same id, and
    // `CobModule` renders these with `key={m.id}`, so a duplicate is a duplicate React key.
    act(() => {
      ds.emit('gc', 'LIQUIDITY_MARKER', liveMarker('2026-08-12T10:00:00Z', 'STACKING', 4020));
      ds.emit('gc', 'LIQUIDITY_MARKER', liveMarker('2026-08-12T10:01:00Z', 'PULLING', 4021));
      ds.emit('gc', 'LIQUIDITY_MARKER', liveMarker('2026-08-12T10:00:00Z', 'STACKING', 4020));
    });
    await act(async () => {
      await Promise.resolve();
    });

    expect(result.current.markers.map((m) => m.price)).toEqual([4021, 4020]);
    expect(new Set(result.current.markers.map((m) => m.id)).size).toBe(2);
  });

  it('a malformed history row is skipped, never coerced into a row', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('liquidity_markers', {
      rows: [{ timestamp: '2026-08-12T10:00:00Z', price_level: 4020 }], // no event_type
    });
    const { result } = renderHook(() => useFlowLive('gc'), { wrapper: wrapper(ds) });
    await act(async () => {
      await Promise.resolve();
      await Promise.resolve();
    });
    expect(result.current.markers).toHaveLength(0);
  });
});
