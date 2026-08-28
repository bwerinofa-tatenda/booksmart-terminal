/**
 * useSignalFeed: the initial load and the product scope it writes through.
 *
 * F-B4 of tasks/bias-surface-plan-2026-08-28.md. Measured in production on
 * 2026-08-28: an episode emission is stored under the BARE contract (`GCZ6`) and an
 * AI signal under the exchange-qualified one (`GCZ6:COMEX`), with no overlap. Both
 * reach one board only because this scope keys on the ROOT, and nothing tested that.
 * The Python half of the same dependency is in tests/test_signals_product_scope.py.
 */

import { afterEach, describe, expect, it } from 'vitest';
import { act } from '@testing-library/react';
import { createFakeDataSource, renderShell } from '../../test/shellHarness';
import { useSignalStore } from '../../store/signals';
import { belongsToProduct, useSignalFeed } from './useSignalFeed';

const AI = '280826NY';
const EP = 'EP280826NY';

/** The hook writes only to the store, so the host renders nothing. */
function Feed() {
  useSignalFeed('gc', 'GC');
  return null;
}

function signalRow(code: string, entry: number): Record<string, unknown> {
  return {
    signal_id: code,
    signal_code: code,
    instrument: 'GCZ6:COMEX',
    signal_type: 'LONG',
    confidence: 'MEDIUM',
    timestamp: 1_780_000_000,
    entry_price: entry,
    targets: [{ label: 'T1', price: entry + 10, hit: false }],
    stop_loss: entry - 5,
    status: 'ACTIVE',
  };
}

function emissionRow(code: string): Record<string, unknown> {
  return {
    signal_id: code,
    signal_code: code,
    instrument: 'GCZ6',
    signal_type: 'LONG',
    confidence: 'LOW',
    timestamp: 1_780_000_100,
    status: 'EMISSION',
    episode_emission: true,
    level_price: 3408.5,
    conviction: 0.71,
    conviction_threshold: 0.6,
  };
}

/** Both sessions present, the emission one NEWEST, which is what production returns. */
function feedWithBothSessions() {
  const ds = createFakeDataSource();
  const rows: Record<string, Record<string, unknown>> = {
    [`${EP}1`]: emissionRow(`${EP}1`),
    [`${AI}1`]: signalRow(`${AI}1`, 2650),
  };
  ds.setReply('list_signal_sessions', [
    { session: EP, count: 1, latest: '2026-08-26T15:31:48+00:00' },
    { session: AI, count: 1, latest: '2026-08-26T14:10:00+00:00' },
  ]);
  const reply: (p: Record<string, unknown> | undefined) => unknown = (p) => [
    { signal_code: `${String(p?.session)}1` },
  ];
  ds.setReply('list_signals', reply);
  ds.setReply('get_signal', (p: Record<string, unknown> | undefined) => rows[String(p?.code)] ?? null);
  return ds;
}

async function mount(ds: ReturnType<typeof createFakeDataSource>) {
  const rendered = renderShell(<Feed />, { ds });
  // Three awaited legs: sessions, then summaries, then the get_signal fan-out.
  for (let i = 0; i < 4; i += 1) await act(async () => {});
  return rendered;
}

const stored = () => useSignalStore.getState().byProduct.gc ?? [];

// The store's merge is a union, so a pre-populated slice hides this defect entirely.
afterEach(() => useSignalStore.setState({ byProduct: {} }));

describe('a cold load reaches both the AI session and the emission one', () => {
  it('loads both, so the newest session being an emission does not hide the signals', async () => {
    await mount(feedWithBothSessions());
    expect(stored().map((c) => c.signalId).sort()).toEqual([`${AI}1`, `${EP}1`]);
  });

  it('asks for both sessions by name, not for whichever came back first', async () => {
    const ds = feedWithBothSessions();
    await mount(ds);
    const asked = ds.requests
      .filter((r) => r.action === 'list_signals')
      .map((r) => String(r.params?.session))
      .sort();
    expect(asked).toEqual([AI, EP]);
  });

  it('keeps the emission on the board rather than filtering EP out', async () => {
    await mount(feedWithBothSessions());
    expect(stored().filter((c) => c.episodeEmission)).toHaveLength(1);
  });

  it('two emission sessions in front do not crowd the AI one out', async () => {
    // Emissions get a session key per day, so two of them ahead of the newest AI
    // session is the ordinary shape after a quiet day, not an edge case. Taking the
    // first two entries would then load two emission sessions and no signal at all.
    const ds = feedWithBothSessions();
    ds.setReply('list_signal_sessions', [
      { session: 'EP280826NY', count: 1, latest: '2026-08-26T15:31:48+00:00' },
      { session: 'EP270826NY', count: 1, latest: '2026-08-25T15:02:11+00:00' },
      { session: AI, count: 1, latest: '2026-08-24T14:10:00+00:00' },
    ]);
    await mount(ds);
    const asked = ds.requests
      .filter((r) => r.action === 'list_signals')
      .map((r) => String(r.params?.session))
      .sort();
    expect(asked).toEqual([AI, EP]);
  });

  it('a session list with no emission still loads, and asks once', async () => {
    // The control: the fix must not depend on an EP session existing.
    const ds = createFakeDataSource();
    ds.setReply('list_signal_sessions', [{ session: AI, count: 1, latest: null }]);
    ds.setReply('list_signals', () => [{ signal_code: `${AI}1` }]);
    ds.setReply('get_signal', () => signalRow(`${AI}1`, 2650));
    await mount(ds);
    expect(stored().map((c) => c.signalId)).toEqual([`${AI}1`]);
    expect(ds.requests.filter((r) => r.action === 'list_signals')).toHaveLength(1);
  });
});

describe('the product scope spans both stored instrument forms', () => {
  it('keeps an emission stored under the bare contract', () => {
    expect(belongsToProduct('GCZ6', 'GC')).toBe(true);
  });

  it('keeps an AI signal stored under the exchange-qualified contract', () => {
    expect(belongsToProduct('GCZ6:COMEX', 'GC')).toBe(true);
  });

  it('still excludes a sibling product, so the scope is not vacuous', () => {
    // Without this arm every mutation below passes by admitting everything.
    expect(belongsToProduct('NQU6', 'GC')).toBe(false);
    expect(belongsToProduct('NQU6:CME', 'GC')).toBe(false);
  });

  it('keeps what it cannot scope: a blank instrument, or a load before HELLO', () => {
    expect(belongsToProduct('', 'GC')).toBe(true);
    expect(belongsToProduct('GCZ6', null)).toBe(true);
    // '' rather than null is what App.tsx yields for a product with no root fact.
    expect(belongsToProduct('GCZ6', '')).toBe(true);
  });
});
