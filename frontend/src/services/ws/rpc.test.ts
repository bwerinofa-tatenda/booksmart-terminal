import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { RpcDisconnectedError, RpcManager, RpcServerError, RpcTimeoutError } from './rpc';

describe('RpcManager', () => {
  beforeEach(() => vi.useFakeTimers());
  afterEach(() => vi.useRealTimers());

  it('rejects with RpcTimeoutError after 15s', async () => {
    const sent: string[] = [];
    const rpc = new RpcManager((reqId) => sent.push(reqId));
    const p = rpc.request('get_history');
    const assertion = expect(p).rejects.toBeInstanceOf(RpcTimeoutError);
    await vi.advanceTimersByTimeAsync(15_000);
    await assertion;
  });

  it('resolves the matching pending request on settle', async () => {
    let capturedReqId = '';
    const rpc = new RpcManager((reqId) => (capturedReqId = reqId));
    const p = rpc.request<{ ok: number }>('get_hello');
    rpc.settle(capturedReqId, true, { ok: 1 });
    await expect(p).resolves.toEqual({ ok: 1 });
  });

  it('rejects with RpcServerError on ok:false', async () => {
    let reqId = '';
    const rpc = new RpcManager((r) => (reqId = r));
    const p = rpc.request('subscribe');
    rpc.settle(reqId, false, { extra: 1 }, 'unknown_topic');
    await expect(p).rejects.toMatchObject({ name: 'RpcServerError', code: 'unknown_topic' });
    await expect(p).rejects.toBeInstanceOf(RpcServerError);
  });

  it('drops late/duplicate replies (unknown reqId, no throw)', async () => {
    let reqId = '';
    const rpc = new RpcManager((r) => (reqId = r));
    const p = rpc.request('get_hello');
    rpc.settle(reqId, true, 'first');
    expect(() => rpc.settle(reqId, true, 'second')).not.toThrow(); // already settled → dropped
    rpc.settle('never-issued', true, 'stray'); // unknown → dropped
    await expect(p).resolves.toBe('first');
  });

  it('rejects all pending with RpcDisconnectedError on disconnect', async () => {
    const rpc = new RpcManager(() => undefined);
    const p = rpc.request('get_bars');
    rpc.rejectAllDisconnected();
    await expect(p).rejects.toBeInstanceOf(RpcDisconnectedError);
    expect(rpc.pendingCount).toBe(0);
  });
});
