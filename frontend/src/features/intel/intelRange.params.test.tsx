/**
 * The two `get_history` consumers under the SIGNALS range control. Pins that RANGE sends
 * `since` and `before` as epoch seconds and that LIVE sends neither, and that #m-gated names
 * the range it is showing so a control in one module visibly governs another.
 */

import type { ReactNode } from 'react';
import { render, renderHook, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import { describe, expect, it } from 'vitest';
import { DataSourceContext } from '../../app/dataSourceContext';
import type { DataSource } from '../../services/datasource/DataSource';
import { createFakeDataSource, type FakeDataSource } from '../../test/shellHarness';
import { type TimeContext } from '../../components/RangePicker';
import { GatedAttempts } from './GatedAttempts';
import { useGatedAttempts } from './useGatedAttempts';
import { useSignalEvents } from './useSignalEvents';

const END = 1_780_000_000;
const START = END - 7 * 86_400;
const LIVE: TimeContext = { mode: 'LIVE' };
const RANGE: TimeContext = { mode: 'RANGE', start: new Date(START * 1000), end: new Date(END * 1000) };

function wrapper(ds: DataSource) {
  return ({ children }: { children: ReactNode }) => (
    <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>
  );
}

/** The params of the first `get_history` the hook issued. */
function historyParams(ds: FakeDataSource): Record<string, unknown> {
  const req = ds.requests.find((r) => r.action === 'get_history');
  if (!req) throw new Error('no get_history request was issued');
  return req.params ?? {};
}

function primed(): FakeDataSource {
  const ds = createFakeDataSource();
  ds.setReply('get_history', { instrument: 'GCQ6', rows: [] });
  return ds;
}

describe('useGatedAttempts follows the range', () => {
  it('RANGE sends since + before as epoch seconds', async () => {
    const ds = primed();
    const { result } = renderHook(() => useGatedAttempts('gc', false, RANGE), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    const params = historyParams(ds);
    expect(params.domain).toBe('signal_attempts');
    expect(params.since).toBe(START);
    expect(params.before).toBe(END);
  });

  it('LIVE sends NEITHER bound', async () => {
    const ds = primed();
    const { result } = renderHook(() => useGatedAttempts('gc', false, LIVE), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    const params = historyParams(ds);
    expect('since' in params).toBe(false);
    expect('before' in params).toBe(false);
  });

  it('a range change re-queries with the new bounds', async () => {
    const ds = primed();
    const wider: TimeContext = { mode: 'RANGE', start: new Date((START - 86_400) * 1000), end: new Date(END * 1000) };
    const { result, rerender } = renderHook(({ ctx }: { ctx: TimeContext }) => useGatedAttempts('gc', false, ctx), {
      wrapper: wrapper(ds),
      initialProps: { ctx: RANGE },
    });
    await waitFor(() => expect(result.current.status).toBe('done'));
    rerender({ ctx: wider });
    await waitFor(() => expect(ds.requests.filter((r) => r.action === 'get_history')).toHaveLength(2));
    expect(ds.requests.filter((r) => r.action === 'get_history')[1].params?.since).toBe(START - 86_400);
  });
});

describe('useSignalEvents follows the range', () => {
  it('RANGE sends since + before, so a historical card gets its own timeline', async () => {
    const ds = primed();
    renderHook(() => useSignalEvents('gc', RANGE), { wrapper: wrapper(ds) });
    await waitFor(() => expect(ds.requests.some((r) => r.action === 'get_history')).toBe(true));
    const params = historyParams(ds);
    expect(params.domain).toBe('signal_events');
    expect(params.since).toBe(START);
    expect(params.before).toBe(END);
  });

  it('LIVE sends NEITHER bound', async () => {
    const ds = primed();
    renderHook(() => useSignalEvents('gc', LIVE), { wrapper: wrapper(ds) });
    await waitFor(() => expect(ds.requests.some((r) => r.action === 'get_history')).toBe(true));
    const params = historyParams(ds);
    expect('since' in params).toBe(false);
    expect('before' in params).toBe(false);
  });
});

describe('GatedAttempts names the range it is showing', () => {
  const wrap = (ds: DataSource, ui: ReactNode) =>
    render(<MemoryRouter><DataSourceContext.Provider value={ds}>{ui}</DataSourceContext.Provider></MemoryRouter>);

  it('RANGE puts the window in the header, next to the count', async () => {
    const ds = primed();
    const { container } = wrap(ds, <GatedAttempts product="gc" ctx={RANGE} />);
    await waitFor(() => expect(container.querySelector('#m-gated .gat-range')).not.toBeNull());
    // The bounds in the house display TZ (CAT), the same one the signal cards are stamped in.
    const label = container.querySelector('#m-gated .gat-range')?.textContent ?? '';
    expect(label).toContain('21 May');
    expect(label).toContain('28 May');
  });

  it('LIVE shows no range label', () => {
    const ds = primed();
    const { container } = wrap(ds, <GatedAttempts product="gc" ctx={LIVE} />);
    expect(container.querySelector('#m-gated .gat-range')).toBeNull();
  });
});
