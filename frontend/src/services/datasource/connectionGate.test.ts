/**
 * Fix 2 (D-H1) — the shared connection gate defers a hydrate until the product's
 * connection reports `connected` and re-fires on reconnect. A hydrate that fired
 * ungated on mount would hit `ConnectionManager.request`'s instant reject on a live
 * cold start and be silently lost.
 */

import { afterEach, describe, expect, it, vi } from 'vitest';
import { useConnectionStore } from '../../store/connection';
import type { ConnectionSnapshot, ConnectionState, DataSource } from './DataSource';
import { onEachConnect, runWhenConnected } from './connectionGate';

function snap(state: ConnectionState): ConnectionSnapshot {
  return { state, since: 0, topics: [], lastError: null };
}

/** Minimal DataSource whose `connectionState` reads a mutable current state. */
function fakeDs(initial: ConnectionState): { ds: DataSource; set: (s: ConnectionState) => void } {
  let state = initial;
  const ds = {
    connectionState: () => snap(state),
  } as unknown as DataSource;
  return { ds, set: (s) => (state = s) };
}

/** Drive the store the gate subscribes to (mirrors the ConnectionManager snapshot push). */
function pushStore(state: ConnectionState) {
  useConnectionStore.getState().setSnapshot('gc', snap(state));
}

afterEach(() => {
  useConnectionStore.getState().reset();
  vi.restoreAllMocks();
});

describe('runWhenConnected', () => {
  it('fires immediately when already connected', () => {
    const { ds } = fakeDs('connected');
    const fn = vi.fn();
    runWhenConnected(ds, 'gc', fn);
    expect(fn).toHaveBeenCalledTimes(1);
  });

  it('DEFERS when not connected, then fires ONCE on the first connect', () => {
    const { ds, set } = fakeDs('connecting');
    const fn = vi.fn();
    runWhenConnected(ds, 'gc', fn);
    expect(fn).not.toHaveBeenCalled(); // deferred — no ungated fetch on a cold start

    set('connected');
    pushStore('connected');
    expect(fn).toHaveBeenCalledTimes(1);

    // A later reconnect does NOT re-fire the one-shot gate.
    pushStore('disconnected');
    pushStore('connected');
    expect(fn).toHaveBeenCalledTimes(1);
  });
});

describe('onEachConnect', () => {
  it('defers, fires the initial hydrate on connect, then re-hydrates on each reconnect', () => {
    const { ds, set } = fakeDs('connecting');
    const fn = vi.fn();
    onEachConnect(ds, 'gc', fn);
    expect(fn).not.toHaveBeenCalled();

    set('connected');
    pushStore('connected');
    expect(fn).toHaveBeenCalledTimes(1);
    expect(fn).toHaveBeenLastCalledWith(false); // first connect = initial hydration

    pushStore('disconnected');
    pushStore('connected');
    expect(fn).toHaveBeenCalledTimes(2);
    expect(fn).toHaveBeenLastCalledWith(true); // subsequent rising edge = reconnect
  });

  it('fires the initial hydrate immediately when mounted already-connected', () => {
    const { ds } = fakeDs('connected');
    const fn = vi.fn();
    onEachConnect(ds, 'gc', fn);
    expect(fn).toHaveBeenCalledTimes(1);
    expect(fn).toHaveBeenLastCalledWith(false);
  });
});
