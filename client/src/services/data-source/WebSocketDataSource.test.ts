import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { WorkerCommand, WorkerMessage } from './wsWorkerProtocol';

// ---------------------------------------------------------------------------
// Phase 2 — request/reply primitive over the worker.
//
// `WebSocketDataSource` constructs a real `Worker` in its constructor, which
// jsdom does not provide. We install a controllable fake `Worker` that records
// the commands the shim sends and lets the test push `REPLY` frames back so we
// can exercise the reqId promise map (resolve / timeout / no cross-talk)
// without a browser.
// ---------------------------------------------------------------------------

class FakeWorker {
  static last: FakeWorker | null = null;

  onmessage: ((evt: MessageEvent<WorkerMessage>) => void) | null = null;
  onerror: ((err: unknown) => void) | null = null;
  commands: WorkerCommand[] = [];

  constructor() {
    FakeWorker.last = this;
  }

  postMessage(cmd: WorkerCommand): void {
    this.commands.push(cmd);
  }

  terminate(): void {}

  // Test helper: simulate the worker forwarding a decoded frame to the shim.
  emit(event: Record<string, unknown>): void {
    this.onmessage?.({ data: { type: 'event', event } } as MessageEvent<WorkerMessage>);
  }
}

let dataSourceModule: typeof import('./WebSocketDataSource');

beforeEach(async () => {
  FakeWorker.last = null;
  vi.stubGlobal('Worker', FakeWorker as unknown as typeof Worker);
  // Import after the stub so the module-level `new Worker(...)` resolves to
  // the fake. (The class also defers Worker construction to the constructor.)
  dataSourceModule = await import('./WebSocketDataSource');
});

afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

function newDataSource() {
  const ds = new dataSourceModule.WebSocketDataSource('ws://test');
  const worker = FakeWorker.last!;
  return { ds, worker };
}

function lastRequest(worker: FakeWorker): Extract<WorkerCommand, { cmd: 'request' }> {
  const reqs = worker.commands.filter(
    (c): c is Extract<WorkerCommand, { cmd: 'request' }> => c.cmd === 'request',
  );
  return reqs[reqs.length - 1];
}

describe('WebSocketDataSource.request', () => {
  it('sends a request command and resolves on a matching REPLY', async () => {
    const { ds, worker } = newDataSource();

    const promise = ds.request<{ rows: number }>('list_briefs', { limit: 50 });
    const req = lastRequest(worker);
    expect(req.action).toBe('list_briefs');
    expect(req.params).toEqual({ limit: 50 });
    expect(typeof req.reqId).toBe('string');

    worker.emit({ eventType: 'REPLY', reqId: req.reqId, ok: true, data: { rows: 3 } });

    await expect(promise).resolves.toEqual({ rows: 3 });
  });

  it('rejects when the REPLY reports ok:false', async () => {
    const { ds, worker } = newDataSource();

    const promise = ds.request('get_brief', { id: 9 });
    const req = lastRequest(worker);
    worker.emit({ eventType: 'REPLY', reqId: req.reqId, ok: false, error: 'not found' });

    await expect(promise).rejects.toThrow('not found');
  });

  it('rejects on timeout when no REPLY arrives', async () => {
    vi.useFakeTimers();
    const { ds } = newDataSource();

    const promise = ds.request('list_briefs');
    const expectation = expect(promise).rejects.toThrow(/timed out/);
    await vi.advanceTimersByTimeAsync(20_000);
    await expectation;
  });

  it('does not cross-talk between concurrent reqIds', async () => {
    const { ds, worker } = newDataSource();

    const pA = ds.request<string>('a');
    const reqA = lastRequest(worker);
    const pB = ds.request<string>('b');
    const reqB = lastRequest(worker);

    expect(reqA.reqId).not.toBe(reqB.reqId);

    // Reply to B first, then A — each promise must get its own payload.
    worker.emit({ eventType: 'REPLY', reqId: reqB.reqId, ok: true, data: 'B' });
    worker.emit({ eventType: 'REPLY', reqId: reqA.reqId, ok: true, data: 'A' });

    await expect(pA).resolves.toBe('A');
    await expect(pB).resolves.toBe('B');
  });

  it('ignores a REPLY whose reqId has no pending request', async () => {
    const { ds, worker } = newDataSource();

    // Unknown reqId — must be a silent no-op (no throw, no leaked state).
    expect(() =>
      worker.emit({ eventType: 'REPLY', reqId: 'stale', ok: true, data: 1 }),
    ).not.toThrow();

    // A subsequent real request still works.
    const promise = ds.request<number>('x');
    const req = lastRequest(worker);
    worker.emit({ eventType: 'REPLY', reqId: req.reqId, ok: true, data: 42 });
    await expect(promise).resolves.toBe(42);
  });

  it('does not fan a REPLY frame out to event subscribers', () => {
    const { ds, worker } = newDataSource();
    const handler = vi.fn();
    // REPLY is intercepted before subscriber dispatch; subscribing to any
    // event type must never see it.
    ds.subscribe('TRADE' as never, handler);

    worker.emit({ eventType: 'REPLY', reqId: 'none', ok: true, data: 1 });
    expect(handler).not.toHaveBeenCalled();
  });
});
