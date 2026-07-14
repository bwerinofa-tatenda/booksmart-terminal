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
