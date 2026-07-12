import { describe, expect, it, vi } from 'vitest';
import { ManagedConnection, type WorkerHandle } from './ConnectionManager';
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
