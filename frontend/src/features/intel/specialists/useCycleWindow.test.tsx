import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, renderHook, waitFor } from '@testing-library/react';
import { useConnectionStore } from '../../../store/connection';
import type { FakeDataSource, ReplyFn } from '../../../test/shellHarness';
import { createFakeDataSource } from '../../../test/shellHarness';
import { connect, dropAndReconnect, startDisconnected, wrapper } from '../testSupport';
import { C1000, C1100, findingRow, NOW_S, NY_CAL, serve } from '../testFixtures';
import { useSpecialistCache } from './specialistCache';
import { useCycleWindow } from './useCycleWindow';

/** The clock every test reads, so a read's window is the one the plan worked. */
const clock = () => NOW_S * 1000;

const FINDINGS = [...C1000.findings, ...C1100.findings];
const FUSIONS = [C1000.fusion, C1100.fusion];

/** A rejected reply, the shape the pager's failure log names. */
const REJECTED = () =>
  Promise.reject(
    Object.assign(new Error('boom'), { name: 'RpcTimeoutError', code: 'timeout', reqId: 'r-9' }),
  );

/** A reply the test settles when it chooses, so a read can be held open. */
function parked(): { reply: ReplyFn; release: () => void } {
  let open: (() => void) | null = null;
  const gate = new Promise<unknown>((resolve) => {
    open = () => resolve({ instrument: '', rows: [] });
  });
  return { reply: () => gate, release: () => open?.() };
}

/** The two default domains: the 10:00 and 11:00 cycles, oldest first. */
function defaultReplies(ds: FakeDataSource): void {
  ds.setHistoryReply('specialist_findings', serve(FINDINGS));
  ds.setHistoryReply('fusion_panels', serve(FUSIONS));
}

/** The first domain's read before the 11:00 cycle is stored. */
function c1000Replies(ds: FakeDataSource): void {
  ds.setHistoryReply('specialist_findings', serve(C1000.findings));
  ds.setHistoryReply('fusion_panels', serve([C1000.fusion]));
}

function defaultDs(): FakeDataSource {
  const ds = createFakeDataSource();
  defaultReplies(ds);
  return ds;
}

/** One read of `domain`: the pager's window opens at NOW_S + 300. */
function reads(ds: FakeDataSource, domain: string): number {
  return ds.requests.filter(
    (r) => r.action === 'get_history' && r.params?.domain === domain && r.params?.before === 1790954520,
  ).length;
}

function cycleIds(cycles: readonly { cycleId: string | null }[]): (string | null)[] {
  return cycles.map((c) => c.cycleId);
}

function emitCycle(ds: FakeDataSource): void {
  ds.emit('gc', 'SPECIALIST_CYCLE', {
    eventType: 'SPECIALIST_CYCLE',
    ts: NOW_S,
    cycleId: 'c-1100',
    cycleMode: 'live_bias',
  });
}

function emitOutlook(ds: FakeDataSource): void {
  ds.emit('gc', 'OUTLOOK', {
    eventType: 'OUTLOOK',
    ts: NOW_S,
    id: 2,
    frame: '30m',
    trigger: 'scheduled',
    status: 'answered',
  });
}

/** The hook under test, live on `product`, with the constant calendar. */
function render(ds: FakeDataSource, product: 'gc' | 'es' = 'gc', cal: typeof NY_CAL | null = NY_CAL) {
  return renderHook(() => useCycleWindow(product, cal, clock), { wrapper: wrapper(ds) });
}

beforeEach(() => {
  useSpecialistCache.getState().clear();
});

afterEach(() => {
  useConnectionStore.getState().reset();
  vi.restoreAllMocks();
});

describe('useCycleWindow', () => {
  it('the first page of each domain asks for the whole window', async () => {
    const ds = defaultDs();
    const { result } = render(ds);
    await waitFor(() => expect(result.current.status).toBe('done'));
    const history = ds.requests.filter((r) => r.action === 'get_history');
    expect(history[0].params).toEqual({
      domain: 'specialist_findings',
      before: 1790954520,
      since: 1790613900,
      limit: 1000,
    });
    expect(history.find((r) => r.params?.domain === 'fusion_panels')?.params).toEqual({
      domain: 'fusion_panels',
      before: 1790954520,
      since: 1790613900,
      limit: 1000,
    });
    expect(new Set(history.map((r) => r.params?.domain))).toEqual(
      new Set(['specialist_findings', 'fusion_panels']),
    );
  });

  it('the rows become cycles, oldest first', async () => {
    const { result } = render(defaultDs());
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(cycleIds(result.current.cycles)).toEqual(['c-1000', 'c-1100']);
    for (const cycle of result.current.cycles) {
      expect(cycle.findings.size).toBe(6);
      expect(cycle.fusion).not.toBeNull();
    }
    expect(result.current.truncated).toBe(false);
  });

  it('an older page is read until the window is covered', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('specialist_findings', serve(FINDINGS, 7));
    ds.setHistoryReply('fusion_panels', serve(FUSIONS));
    const { result } = render(ds);
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.cycles.find((c) => c.cycleId === 'c-1000')?.findings.size).toBe(6);
  });

  it('the read stops at five pages and says so', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('specialist_findings', (params: Record<string, unknown> | undefined) => ({
      instrument: '',
      rows: [findingRow('c-p', Number(params?.before) - 3600, 'svi')],
    }));
    ds.setHistoryReply('fusion_panels', serve([]));
    const { result } = render(ds);
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.truncated).toBe(true);
    expect(ds.requests.filter((r) => r.params?.domain === 'specialist_findings')).toHaveLength(5);
  });

  it('a SPECIALIST_CYCLE event brings the new cycle in', async () => {
    const ds = createFakeDataSource();
    c1000Replies(ds);
    const { result } = render(ds);
    await waitFor(() => expect(cycleIds(result.current.cycles)).toEqual(['c-1000']));
    defaultReplies(ds);
    act(() => emitCycle(ds));
    expect(result.current.status).toBe('done');
    await waitFor(() => expect(cycleIds(result.current.cycles)).toEqual(['c-1000', 'c-1100']));
  });

  it('an OUTLOOK event starts no read', async () => {
    const ds = defaultDs();
    const { result } = render(ds);
    await waitFor(() => expect(result.current.status).toBe('done'));
    await act(async () => {});
    act(() => emitOutlook(ds));
    await act(async () => {});
    expect(reads(ds, 'specialist_findings')).toBe(1);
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
    await waitFor(() => expect(cycleIds(result.current.cycles)).toEqual(['c-1000', 'c-1100']));
  });

  it('a reconnect reads again', async () => {
    const ds = createFakeDataSource();
    c1000Replies(ds);
    const { result } = render(ds);
    await waitFor(() => expect(cycleIds(result.current.cycles)).toEqual(['c-1000']));
    defaultReplies(ds);
    await act(async () => {
      dropAndReconnect('gc');
    });
    await waitFor(() => expect(cycleIds(result.current.cycles)).toEqual(['c-1000', 'c-1100']));
  });

  it('with no calendar nothing is read', async () => {
    const ds = defaultDs();
    const { result } = render(ds, 'gc', null);
    await act(async () => {});
    expect(ds.requests).toHaveLength(0);
    expect(result.current.status).toBe('idle');
  });

  it('a first read that fails shows the error state', async () => {
    const spy = vi.spyOn(console, 'error').mockImplementation(() => {});
    const ds = createFakeDataSource();
    ds.setHistoryReply('specialist_findings', REJECTED);
    ds.setHistoryReply('fusion_panels', serve(FUSIONS));
    const { result } = render(ds);
    await waitFor(() => expect(result.current.status).toBe('error'));
    expect(result.current.cycles).toEqual([]);
    expect(spy).toHaveBeenCalledWith(
      '[specialists] query failed',
      expect.objectContaining({ product: 'gc', name: 'RpcTimeoutError', code: 'timeout', reqId: 'r-9' }),
    );
  });

  it('a later read that fails keeps the cycles', async () => {
    const spy = vi.spyOn(console, 'error').mockImplementation(() => {});
    const ds = defaultDs();
    const { result } = render(ds);
    await waitFor(() => expect(result.current.status).toBe('done'));
    ds.setHistoryReply('specialist_findings', REJECTED);
    act(() => emitCycle(ds));
    await waitFor(() => expect(spy).toHaveBeenCalled());
    expect(result.current.status).toBe('done');
    expect(cycleIds(result.current.cycles)).toEqual(['c-1000', 'c-1100']);
  });

  it('a return to the page shows the cached cycles at once', async () => {
    const ds = defaultDs();
    const first = render(ds);
    await waitFor(() => expect(first.result.current.status).toBe('done'));
    first.unmount();
    const held = parked();
    ds.setHistoryReply('specialist_findings', held.reply);
    ds.setHistoryReply('fusion_panels', held.reply);
    const second = render(ds);
    expect(second.result.current.status).toBe('done');
    expect(cycleIds(second.result.current.cycles)).toEqual(['c-1000', 'c-1100']);
    second.unmount();
  });

  it('another product starts empty', async () => {
    const ds = defaultDs();
    const { result } = render(ds);
    await waitFor(() => expect(result.current.status).toBe('done'));
    const held = parked();
    ds.setHistoryReply('specialist_findings', held.reply);
    ds.setHistoryReply('fusion_panels', held.reply);
    const other = render(ds, 'es');
    expect(other.result.current.cycles).toEqual([]);
    expect(other.result.current.status).not.toBe('done');
    other.unmount();
  });

  it('events that land during a read give one more read, not one each', async () => {
    const held = parked();
    const ds = createFakeDataSource();
    ds.setHistoryReply('specialist_findings', held.reply);
    ds.setHistoryReply('fusion_panels', serve(FUSIONS));
    const { result } = render(ds);
    await waitFor(() => expect(reads(ds, 'specialist_findings')).toBe(1));
    act(() => emitCycle(ds));
    act(() => emitCycle(ds));
    act(() => emitCycle(ds));
    await act(async () => {
      held.release();
    });
    await waitFor(() => expect(reads(ds, 'fusion_panels')).toBe(2));
    expect(result.current.status).toBe('done');
    expect(reads(ds, 'specialist_findings')).toBe(2);
  });
});
