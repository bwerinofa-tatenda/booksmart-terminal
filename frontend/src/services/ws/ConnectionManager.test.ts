import { beforeEach, describe, expect, it, vi } from 'vitest';
import { ConnectionManager, ManagedConnection, type WorkerHandle } from './ConnectionManager';
import { WebSocketDataSource } from '../datasource/WebSocketDataSource';
import { restoredAsOf, useStalenessStore } from '../../store/staleness';
import type { WorkerCommand, WorkerMessage } from './protocol';
import { RpcDisconnectedError } from './rpc';
import type { ConnectionSnapshot } from '../datasource/DataSource';

function makeFakeWorker() {
  const posted: WorkerCommand[] = [];
  let onMsg: (m: WorkerMessage) => void = () => undefined;
  const handle: WorkerHandle = {
    post: (cmd) => posted.push(cmd),
    onMessage: (cb) => {
      onMsg = cb;
    },
    terminate: () => undefined,
  };
  return { handle, posted, drive: (m: WorkerMessage) => onMsg(m) };
}

function subscribeCommands(posted: WorkerCommand[]): WorkerCommand[] {
  return posted.filter((c) => c.cmd === 'request' && c.action === 'subscribe');
}

describe('ManagedConnection reconnect state machine', () => {
  it('walks connecting → connected → disconnected → reconnecting → connected', () => {
    const fake = makeFakeWorker();
    const states: ConnectionSnapshot['state'][] = [];
    const conn = new ManagedConnection('ws://x', 'tok', {
      workerFactory: () => fake.handle,
      onSnapshot: (s) => states.push(s.state),
    });
    expect(conn.getSnapshot().state).toBe('connecting');

    fake.drive({ type: 'status', status: 'connected' });
    expect(conn.getSnapshot().state).toBe('connected');

    fake.drive({ type: 'status', status: 'disconnected' });
    expect(conn.getSnapshot().state).toBe('disconnected');

    fake.drive({ type: 'status', status: 'reconnecting' });
    fake.drive({ type: 'status', status: 'connected' });
    expect(conn.getSnapshot().state).toBe('connected');

    expect(states).toContain('reconnecting');
    conn.destroy();
    expect(conn.getSnapshot().state).toBe('stopped');
  });

  it('re-issues the subscribe set on every (re)connect', () => {
    const fake = makeFakeWorker();
    const conn = new ManagedConnection('ws://x', 'tok', { workerFactory: () => fake.handle });

    void conn.replaceTopics(['PRICE_TICK', 'DELTA']); // before connect → buffered
    expect(subscribeCommands(fake.posted)).toHaveLength(0);

    fake.drive({ type: 'status', status: 'connected' }); // first connect → re-issue
    expect(subscribeCommands(fake.posted)).toHaveLength(1);

    fake.drive({ type: 'status', status: 'disconnected' });
    fake.drive({ type: 'status', status: 'reconnecting' });
    fake.drive({ type: 'status', status: 'connected' }); // reconnect → re-issue again
    expect(subscribeCommands(fake.posted)).toHaveLength(2);

    const last = subscribeCommands(fake.posted).at(-1);
    expect(last?.cmd === 'request' ? last.params : undefined).toEqual({ topics: ['PRICE_TICK', 'DELTA'] });
  });

  it('routes a rejected upgrade to unauthorized without retry', () => {
    const fake = makeFakeWorker();
    const onUnauthorized = vi.fn();
    const conn = new ManagedConnection('ws://x', 'tok', {
      workerFactory: () => fake.handle,
      onUnauthorized,
    });
    fake.drive({ type: 'unauthorized' });
    expect(conn.getSnapshot().state).toBe('unauthorized');
    expect(onUnauthorized).toHaveBeenCalledTimes(1);
  });
});

describe('ManagedConnection dispatch + rpc', () => {
  it('fans broadcast events to subscribers and dedupes unsub', () => {
    const fake = makeFakeWorker();
    const conn = new ManagedConnection('ws://x', undefined, { workerFactory: () => fake.handle });
    const cb = vi.fn();
    const unsub = conn.subscribe('TRADE', cb);
    fake.drive({ type: 'event', event: { eventType: 'TRADE', price: 1 } });
    expect(cb).toHaveBeenCalledWith({ eventType: 'TRADE', price: 1 });
    unsub();
    fake.drive({ type: 'event', event: { eventType: 'TRADE', price: 2 } });
    expect(cb).toHaveBeenCalledTimes(1);
  });

  it('rejects request() while not connected', async () => {
    const fake = makeFakeWorker();
    const conn = new ManagedConnection('ws://x', undefined, { workerFactory: () => fake.handle });
    await expect(conn.request('get_hello')).rejects.toBeInstanceOf(RpcDisconnectedError);
  });

  it('resolves request() via a correlated REPLY when connected', async () => {
    const fake = makeFakeWorker();
    const conn = new ManagedConnection('ws://x', undefined, { workerFactory: () => fake.handle });
    fake.drive({ type: 'status', status: 'connected' });
    const p = conn.request<{ ok: number }>('get_hello');
    const reqCmd = fake.posted.find((c) => c.cmd === 'request' && c.action === 'get_hello');
    const reqId = reqCmd?.cmd === 'request' ? reqCmd.reqId : '';
    fake.drive({ type: 'event', event: { eventType: 'REPLY', reqId, ok: true, data: { ok: 1 } } });
    await expect(p).resolves.toEqual({ ok: 1 });
  });

  it('caches the last HELLO', () => {
    const fake = makeFakeWorker();
    const conn = new ManagedConnection('ws://x', undefined, { workerFactory: () => fake.handle });
    fake.drive({ type: 'event', event: { eventType: 'HELLO', product: { x: 1 }, server: { y: 2 } } });
    expect(conn.getLastHello()).toEqual({ eventType: 'HELLO', product: { x: 1 }, server: { y: 2 } });
  });
});

describe('ManagedConnection latest-frame cache (Fix 5 — late-subscriber replay)', () => {
  it('replays the cached latest OPTIONS_LADDER frame to a subscriber that arrived AFTER it', () => {
    const fake = makeFakeWorker();
    const conn = new ManagedConnection('ws://x', undefined, { workerFactory: () => fake.handle });
    // A latest-only frame arrives with NO subscriber yet (the ~10-20min connect-only cadence).
    const frame1 = { eventType: 'OPTIONS_LADDER', ts: 1, spot: 2650 };
    fake.drive({ type: 'event', event: frame1 });
    // Late subscribe (e.g. navigating to /options mid-cycle) → immediately gets the cached frame.
    const cb = vi.fn();
    conn.subscribe('OPTIONS_LADDER', cb);
    expect(cb).toHaveBeenCalledTimes(1);
    expect(cb).toHaveBeenCalledWith(frame1);
    // A newer frame supersedes the cache (replace semantics) + reaches the live subscriber.
    const frame2 = { eventType: 'OPTIONS_LADDER', ts: 2, spot: 2660 };
    fake.drive({ type: 'event', event: frame2 });
    expect(cb).toHaveBeenCalledTimes(2);
    // A second late subscriber gets ONLY the newest cached frame (no double-delivery of frame1).
    const cb2 = vi.fn();
    conn.subscribe('OPTIONS_LADDER', cb2);
    expect(cb2).toHaveBeenCalledTimes(1);
    expect(cb2).toHaveBeenCalledWith(frame2);
  });

  it('replays the cached latest COB_SNAPSHOT / DELTA / SVI to a late subscriber (Flow last-info)', () => {
    // The flow snapshot streams are replace-semantics (each frame is the current state);
    // a panel hook subscribing AFTER the connect replay must get the latest frame.
    for (const eventType of ['COB_SNAPSHOT', 'DELTA', 'SVI'] as const) {
      const fake = makeFakeWorker();
      const conn = new ManagedConnection('ws://x', undefined, { workerFactory: () => fake.handle });
      const frame = { eventType, ts: 1, timestamp: 1 };
      fake.drive({ type: 'event', event: frame });
      const cb = vi.fn();
      conn.subscribe(eventType, cb);
      expect(cb).toHaveBeenCalledTimes(1);
      expect(cb).toHaveBeenCalledWith(frame);
    }
  });

  it('replays the cached latest NEWS_STATE to a subscriber that arrived AFTER it', () => {
    // The news mark's DECIDED 13 rests on exactly this replay: NEWS_STATE broadcasts on a
    // 60 s poll AND only when its fingerprint moves, so a client reaching /chart between two
    // changes has no second chance for as long as the window holds still.
    const fake = makeFakeWorker();
    const conn = new ManagedConnection('ws://x', undefined, { workerFactory: () => fake.handle });
    const frame = { eventType: 'NEWS_STATE', events: [{ key: 'usd-cpi', ts: 1 }], headlines: [] };
    fake.drive({ type: 'event', event: frame });
    const cb = vi.fn();
    conn.subscribe('NEWS_STATE', cb);
    expect(cb).toHaveBeenCalledTimes(1);
    expect(cb).toHaveBeenCalledWith(frame);
  });

  it('does NOT replay a high-rate / non-latest-only stream (TRADE) to a late subscriber', () => {
    const fake = makeFakeWorker();
    const conn = new ManagedConnection('ws://x', undefined, { workerFactory: () => fake.handle });
    fake.drive({ type: 'event', event: { eventType: 'TRADE', price: 1 } });
    const cb = vi.fn();
    conn.subscribe('TRADE', cb);
    expect(cb).not.toHaveBeenCalled(); // TRADE is not cached — only forward live frames
  });

  it('does not re-deliver the cached frame to an ALREADY-subscribed callback', () => {
    const fake = makeFakeWorker();
    const conn = new ManagedConnection('ws://x', undefined, { workerFactory: () => fake.handle });
    const cb = vi.fn();
    conn.subscribe('OPTIONS_LADDER', cb); // subscribe BEFORE any frame → nothing to replay
    expect(cb).not.toHaveBeenCalled();
    fake.drive({ type: 'event', event: { eventType: 'OPTIONS_LADDER', ts: 1 } });
    expect(cb).toHaveBeenCalledTimes(1); // the live frame only — not a replay on top
  });
});

describe('ManagedConnection restore-staleness observation (S43)', () => {
  const FRI = 1_753_030_000;

  it('reports the restore epoch of a frame the server served from saved state', () => {
    const fake = makeFakeWorker();
    const onRestored = vi.fn();
    new ManagedConnection('ws://x', undefined, { workerFactory: () => fake.handle, onRestored });
    fake.drive({ type: 'event', event: { eventType: 'DELTA', restored_from: FRI } });
    expect(onRestored).toHaveBeenCalledWith('DELTA', FRI);
  });

  it('reports LIVE frames too — a live frame is what CLEARS a stale type', () => {
    const fake = makeFakeWorker();
    const onRestored = vi.fn();
    new ManagedConnection('ws://x', undefined, { workerFactory: () => fake.handle, onRestored });
    fake.drive({ type: 'event', event: { eventType: 'DELTA', restored_from: FRI } });
    fake.drive({ type: 'event', event: { eventType: 'DELTA', cvd: 1 } });
    expect(onRestored).toHaveBeenLastCalledWith('DELTA', null);
  });

  it('never fires for a REPLY frame (settled by rpc, not a rendered surface)', () => {
    const fake = makeFakeWorker();
    const onRestored = vi.fn();
    new ManagedConnection('ws://x', undefined, { workerFactory: () => fake.handle, onRestored });
    fake.drive({ type: 'event', event: { eventType: 'REPLY', reqId: 'r', ok: true } });
    expect(onRestored).not.toHaveBeenCalled();
  });
});

describe('restore-staleness reaches the store (S43 end-to-end wiring)', () => {
  const FRI = 1_753_030_000;
  beforeEach(() => useStalenessStore.getState().reset());

  it('ConnectionManager tags the observation with the OWNING product', () => {
    const fake = makeFakeWorker();
    const onRestored = vi.fn();
    const mgr = new ConnectionManager({
      workerFactory: () => fake.handle,
      urlFor: () => 'ws://x',
      onRestored,
    });
    mgr.subscribe('es', 'DELTA', () => undefined); // opens the es connection
    fake.drive({ type: 'event', event: { eventType: 'DELTA', restored_from: FRI } });
    expect(onRestored).toHaveBeenCalledWith('es', 'DELTA', FRI);
    mgr.destroy();
  });

  it('WebSocketDataSource mirrors a restored frame into the staleness store', () => {
    // The seam the badge depends on: without this wiring the marker arrives and is
    // silently dropped, which is indistinguishable from a live screen.
    const fake = makeFakeWorker();
    const ds = new WebSocketDataSource({ workerFactory: () => fake.handle });
    ds.subscribe('gc', 'DELTA', () => undefined);
    fake.drive({ type: 'event', event: { eventType: 'DELTA', restored_from: FRI } });
    expect(restoredAsOf(useStalenessStore.getState().byProduct, 'gc')).toBe(FRI);

    // …and teardown (logout) clears it, so the next session never inherits a stale badge.
    ds.destroy();
    expect(restoredAsOf(useStalenessStore.getState().byProduct, 'gc')).toBeNull();
  });
});
