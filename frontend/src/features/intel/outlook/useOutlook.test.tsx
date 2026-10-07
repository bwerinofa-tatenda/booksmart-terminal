import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, renderHook, waitFor } from '@testing-library/react';
import { useConnectionStore } from '../../../store/connection';
import type { FakeDataSource, ReplyFn } from '../../../test/shellHarness';
import { createFakeDataSource } from '../../../test/shellHarness';
import { connect, dropAndReconnect, startDisconnected, wrapper } from '../testSupport';
import { fullRun, leanRun, NOW_S, NY_CAL, NY_OPEN, serve } from '../testFixtures';
import { useOutlook, useOutlookRun } from './useOutlook';

/** The clock every test reads, so a read's window is the one the plan worked. */
const clock = () => NOW_S * 1000;

const DEFAULT_RUNS = [leanRun(1, '30m', 1_790_951_400), leanRun(2, '30m', 1_790_953_200)];
const ACCEPTED = { accepted: true, running_frame: null };

/** A rejected reply, the shape the two failure logs name. */
const REJECTED = () =>
  Promise.reject(
    Object.assign(new Error('boom'), { name: 'RpcTimeoutError', code: 'timeout', reqId: 'r-9' }),
  );

/** A reply the test settles when it chooses, so a request can be held open. */
function parked(): { reply: ReplyFn; release: () => void } {
  let open: (() => void) | null = null;
  const gate = new Promise<unknown>((resolve) => {
    open = () => resolve({ instrument: '', rows: [] });
  });
  return { reply: () => gate, release: () => open?.() };
}

/** One read of `domain`: the pager's window opens at NOW_S + 300. */
function reads(ds: FakeDataSource, domain: string): number {
  return ds.requests.filter(
    (r) => r.action === 'get_history' && r.params?.domain === domain && r.params?.before === 1790954520,
  ).length;
}

function runIds(runs: readonly { id: number }[]): number[] {
  return runs.map((r) => r.id);
}

function emitOutlook(ds: FakeDataSource, over: Record<string, unknown> = {}): void {
  ds.emit('gc', 'OUTLOOK', {
    eventType: 'OUTLOOK',
    ts: NOW_S,
    id: 2,
    frame: '30m',
    trigger: 'scheduled',
    status: 'answered',
    ...over,
  });
}

/** The list's default reply: the 10:30 and 11:00 runs, oldest first. */
function defaultDs(generate: unknown = ACCEPTED): FakeDataSource {
  const ds = createFakeDataSource();
  ds.setHistoryReply('outlook_runs', serve(DEFAULT_RUNS));
  ds.setReply('generate_outlook', generate);
  return ds;
}

function render(ds: FakeDataSource, cal: typeof NY_CAL | null = NY_CAL) {
  return renderHook(() => useOutlook('gc', cal, clock), { wrapper: wrapper(ds) });
}

/** `useOutlook` at `done`, so a test about a request starts from a kept list. */
async function renderDone(ds: FakeDataSource) {
  const view = render(ds);
  await waitFor(() => expect(view.result.current.status).toBe('done'));
  return view;
}

afterEach(() => {
  useConnectionStore.getState().reset();
  vi.restoreAllMocks();
});

describe('useOutlook', () => {
  it('the list is read over the grid\'s window', async () => {
    const ds = defaultDs();
    const { result } = render(ds);
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(ds.requests[0]).toEqual({
      product: 'gc',
      action: 'get_history',
      params: { domain: 'outlook_runs', before: 1790954520, since: 1790613900, limit: 1000 },
    });
    expect(runIds(result.current.runs)).toEqual([1, 2]);
    expect(result.current.truncated).toBe(false);
  });

  it('a row the page cannot place is left out', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply(
      'outlook_runs',
      serve([...DEFAULT_RUNS, leanRun(3, '30m', 1_790_949_600, { frame: '1h' })]),
    );
    const { result } = render(ds);
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(runIds(result.current.runs)).toEqual([1, 2]);
  });

  it('the read stops at five pages and says so', async () => {
    let n = 0;
    const ds = createFakeDataSource();
    ds.setHistoryReply('outlook_runs', (params: Record<string, unknown> | undefined) => {
      n += 1;
      return { instrument: '', rows: [leanRun(n, '30m', Number(params?.before) - 3600)] };
    });
    const { result } = render(ds);
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.truncated).toBe(true);
    expect(ds.requests.filter((r) => r.params?.domain === 'outlook_runs')).toHaveLength(5);
  });

  it('an OUTLOOK event re-reads the list', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('outlook_runs', serve([DEFAULT_RUNS[0]]));
    const { result } = render(ds);
    await waitFor(() => expect(runIds(result.current.runs)).toEqual([1]));
    ds.setHistoryReply('outlook_runs', serve(DEFAULT_RUNS));
    act(() => emitOutlook(ds));
    await waitFor(() => expect(runIds(result.current.runs)).toEqual([1, 2]));
  });

  it('a SPECIALIST_CYCLE event starts no bias read', async () => {
    const ds = defaultDs();
    const { result } = render(ds);
    await waitFor(() => expect(result.current.status).toBe('done'));
    await act(async () => {});
    act(() => {
      ds.emit('gc', 'SPECIALIST_CYCLE', {
        eventType: 'SPECIALIST_CYCLE',
        ts: NOW_S,
        cycleId: 'c-1100',
        cycleMode: 'live_bias',
      });
    });
    await act(async () => {});
    expect(reads(ds, 'outlook_runs')).toBe(1);
  });

  it('nothing is read until the product is connected', async () => {
    const ds = defaultDs();
    startDisconnected(ds);
    const { result } = render(ds);
    await act(async () => {});
    expect(ds.requests).toHaveLength(0);
    expect(result.current.status).toBe('idle');
    await act(async () => {
      connect('gc');
    });
    await waitFor(() => expect(runIds(result.current.runs)).toEqual([1, 2]));
  });

  it('with no calendar nothing is read', async () => {
    const ds = defaultDs();
    const { result } = render(ds, null);
    await act(async () => {});
    expect(ds.requests).toHaveLength(0);
    expect(result.current.status).toBe('idle');
    expect(result.current.runs).toEqual([]);
  });

  it('a first load that fails shows an error', async () => {
    const spy = vi.spyOn(console, 'error').mockImplementation(() => {});
    const ds = createFakeDataSource();
    ds.setHistoryReply('outlook_runs', REJECTED);
    const { result } = render(ds);
    await waitFor(() => expect(result.current.status).toBe('error'));
    expect(spy).toHaveBeenCalledWith(
      '[outlook] query failed',
      expect.objectContaining({ product: 'gc', name: 'RpcTimeoutError', code: 'timeout', reqId: 'r-9' }),
    );
  });

  it('a failed re-read keeps the runs', async () => {
    const spy = vi.spyOn(console, 'error').mockImplementation(() => {});
    const ds = defaultDs();
    const { result } = await renderDone(ds);
    ds.setHistoryReply('outlook_runs', REJECTED);
    act(() => emitOutlook(ds));
    await waitFor(() => expect(spy).toHaveBeenCalled());
    expect(result.current.status).toBe('done');
    expect(runIds(result.current.runs)).toEqual([1, 2]);
  });

  it('generate marks the frame at the click and sends the request', async () => {
    const ds = defaultDs();
    const { result } = await renderDone(ds);
    await act(async () => {
      result.current.generate('4h');
    });
    expect(result.current.generating).toBe('4h');
    expect(result.current.generatingSinceMs).toBe(1790954220000);
    expect(ds.requests).toContainEqual({
      product: 'gc',
      action: 'generate_outlook',
      params: { frame: '4h' },
    });
    await act(async () => {});
    expect(result.current.generating).toBe('4h');
  });

  it('the run\'s own event ends the wait', async () => {
    const ds = defaultDs();
    const { result } = await renderDone(ds);
    await act(async () => {
      result.current.generate('4h');
    });
    act(() => emitOutlook(ds, { trigger: 'on_demand', frame: '4h' }));
    expect(result.current.generating).toBeNull();
    expect(result.current.generatingSinceMs).toBeNull();
  });

  it('a scheduled run\'s event does not end the wait', async () => {
    const ds = defaultDs();
    const { result } = await renderDone(ds);
    await act(async () => {
      result.current.generate('4h');
    });
    act(() => emitOutlook(ds, { trigger: 'scheduled' }));
    await waitFor(() => expect(reads(ds, 'outlook_runs')).toBe(2));
    expect(result.current.generating).toBe('4h');
  });

  it('a refusal names the frame in flight', async () => {
    const ds = defaultDs({ accepted: false, running_frame: '30m' });
    const { result } = await renderDone(ds);
    await act(async () => {
      result.current.generate('4h');
    });
    await act(async () => {});
    expect(result.current.generating).toBeNull();
    expect(result.current.busyFrame).toBe('30m');
    expect(result.current.requestFailed).toBe(false);
  });

  it.each(['session', 'day'] as const)('a refusal can name the %s frame', async (running) => {
    const ds = defaultDs({ accepted: false, running_frame: running });
    const { result } = await renderDone(ds);
    await act(async () => {
      result.current.generate('30m');
    });
    await act(async () => {});
    expect(result.current.busyFrame).toBe(running);
    expect(result.current.requestFailed).toBe(false);
  });

  it('a session run is asked for by its frame and kept in the list', async () => {
    const ds = defaultDs();
    ds.setHistoryReply('outlook_runs', serve([...DEFAULT_RUNS, leanRun(3, 'session', NY_OPEN)]));
    const { result } = await renderDone(ds);
    expect(runIds(result.current.runs)).toEqual([3, 1, 2]);
    await act(async () => {
      result.current.generate('session');
    });
    expect(ds.requests).toContainEqual({
      product: 'gc',
      action: 'generate_outlook',
      params: { frame: 'session' },
    });
  });

  it.each([
    { reply: { accepted: false, running_frame: null }, case: 'a refusal that names no frame' },
    { reply: {}, case: 'a reply that carries neither field' },
  ])('a refusal that names no frame reads as a request that did not go through ($case)', async ({ reply }) => {
    const ds = defaultDs(reply);
    const { result } = await renderDone(ds);
    await act(async () => {
      result.current.generate('4h');
    });
    await act(async () => {});
    expect(result.current.generating).toBeNull();
    expect(result.current.busyFrame).toBeNull();
    expect(result.current.requestFailed).toBe(true);
  });

  it('a rejected request reads the same way', async () => {
    const ds = defaultDs(REJECTED);
    const { result } = await renderDone(ds);
    await act(async () => {
      result.current.generate('4h');
    });
    await act(async () => {});
    expect(result.current.generating).toBeNull();
    expect(result.current.requestFailed).toBe(true);
  });

  it('the next event clears a busy frame', async () => {
    const ds = defaultDs({ accepted: false, running_frame: '30m' });
    const { result } = await renderDone(ds);
    await act(async () => {
      result.current.generate('4h');
    });
    await act(async () => {});
    act(() => emitOutlook(ds));
    expect(result.current.busyFrame).toBeNull();
  });

  it('the next event clears a failed request', async () => {
    const ds = defaultDs(REJECTED);
    const { result } = await renderDone(ds);
    await act(async () => {
      result.current.generate('4h');
    });
    await act(async () => {});
    act(() => emitOutlook(ds));
    expect(result.current.requestFailed).toBe(false);
  });

  it('a new request clears a failed request at the click', async () => {
    const ds = defaultDs(REJECTED);
    const { result } = await renderDone(ds);
    await act(async () => {
      result.current.generate('4h');
    });
    await act(async () => {});
    ds.setReply('generate_outlook', parked().reply);
    await act(async () => {
      result.current.generate('30m');
    });
    expect(result.current.requestFailed).toBe(false);
    expect(result.current.generating).toBe('30m');
  });

  it('a second generate while one waits sends nothing', async () => {
    const ds = defaultDs(parked().reply);
    const { result } = await renderDone(ds);
    act(() => {
      result.current.generate('4h');
      result.current.generate('30m');
    });
    expect(ds.requests.filter((r) => r.action === 'generate_outlook')).toHaveLength(1);
    expect(result.current.generating).toBe('4h');
  });

  it('a reconnect re-reads the list and ends the wait', async () => {
    const ds = defaultDs();
    const { result } = await renderDone(ds);
    await act(async () => {
      result.current.generate('4h');
    });
    await act(async () => {
      dropAndReconnect('gc');
    });
    await waitFor(() => expect(reads(ds, 'outlook_runs')).toBe(2));
    expect(result.current.generating).toBeNull();
  });
});

describe('useOutlookRun', () => {
  /** One full run per id, so a test can tell whose run came back. */
  function fullRuns(ds: FakeDataSource, held?: { reply: ReplyFn }): void {
    ds.setReply('get_outlook_run', (params: Record<string, unknown> | undefined) => {
      const id = Number(params?.id);
      if (held !== undefined && id !== 7) return held.reply(params);
      return { run: fullRun(id, '30m', 1_790_949_600) };
    });
  }

  it('fetches the full run by id', async () => {
    const ds = createFakeDataSource();
    fullRuns(ds);
    const { result } = renderHook(() => useOutlookRun('gc', 7), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.run?.id).toBe(7);
    expect(result.current.run?.answer?.summary).toBe('Buyers hold the 30m.');
    expect(ds.requests).toContainEqual({
      product: 'gc',
      action: 'get_outlook_run',
      params: { id: 7 },
    });
  });

  it('asks once for a run it already holds', async () => {
    const ds = createFakeDataSource();
    fullRuns(ds);
    const { result, rerender } = renderHook(({ id }: { id: number }) => useOutlookRun('gc', id), {
      initialProps: { id: 7 },
      wrapper: wrapper(ds),
    });
    await waitFor(() => expect(result.current.status).toBe('done'));
    rerender({ id: 8 });
    await waitFor(() => expect(result.current.run?.id).toBe(8));
    rerender({ id: 7 });
    await waitFor(() => expect(result.current.run?.id).toBe(7));
    expect(ds.requests.filter((r) => r.params?.id === 7)).toHaveLength(1);
  });

  it('a new id never shows the run of the id before', async () => {
    const held = parked();
    const ds = createFakeDataSource();
    fullRuns(ds, held);
    const seen: (number | null)[][] = [];
    const { result, rerender } = renderHook(
      ({ id }: { id: number }) => {
        const view = useOutlookRun('gc', id);
        seen.push([id, view.run?.id ?? null]);
        return view;
      },
      { initialProps: { id: 7 }, wrapper: wrapper(ds) },
    );
    await waitFor(() => expect(result.current.status).toBe('done'));
    rerender({ id: 8 });
    expect(seen.filter(([asked, got]) => asked === 8 && got === 7)).toEqual([]);
    expect(seen[seen.length - 1]).toEqual([8, null]);
    expect(result.current.status).toBe('loading');
  });

  it.each([
    { reply: { run: null }, case: 'a run that is null' },
    { reply: { run: { id: 'x' } }, case: 'a run the page cannot place' },
  ])('a reply with no usable run reads as an error ($case)', async ({ reply }) => {
    const ds = createFakeDataSource();
    ds.setReply('get_outlook_run', reply);
    const { result } = renderHook(() => useOutlookRun('gc', 7), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('error'));
    expect(result.current.run).toBeNull();
  });

  it('a rejected fetch shows an error', async () => {
    vi.spyOn(console, 'error').mockImplementation(() => {});
    const ds = createFakeDataSource();
    ds.setReply('get_outlook_run', REJECTED);
    const { result } = renderHook(() => useOutlookRun('gc', 7), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('error'));
    expect(result.current.run).toBeNull();
  });

  it('no id, no request', async () => {
    const ds = createFakeDataSource();
    fullRuns(ds);
    const { result } = renderHook(() => useOutlookRun('gc', null), { wrapper: wrapper(ds) });
    await act(async () => {});
    expect(result.current.status).toBe('idle');
    expect(result.current.run).toBeNull();
    expect(ds.requests).toHaveLength(0);
  });
});
