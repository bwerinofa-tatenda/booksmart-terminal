/**
 * FORWARD-LOG gate (§5 P7) — the ISO-history-path test for EACH domain flipped to
 * ISO cursors in the mock (`liquidity_levels`, `volume_profile`). The real backend
 * serializes these cursors as ISO strings (`_iso`/`row.date.isoformat()`); left
 * un-coerced they read as `null` and the KeyLevels AGE / profile bins die exactly
 * like the P6 dead-RANGE bug that a numeric-only mock hid. These assert the mock now
 * EMITS ISO and the shared `lib/historyRow` coercion the consumers rely on works.
 */

import { describe, expect, it } from 'vitest';
import type { ReactNode } from 'react';
import { renderHook, waitFor } from '@testing-library/react';
import { getMockHistory } from '../../services/mock/history';
import { normalizeHistoryRows } from '../../lib/historyRow';
import { finiteNumber } from '../../lib/guard';
import { DataSourceContext } from '../../app/dataSourceContext';
import { createFakeDataSource } from '../../test/shellHarness';
import { buildKeyLevels, fmtAge } from './keyLevels';
import { useKeyLevelHistory, useVolumeProfileSnapshot, parseBuckets } from './useStructureHistory';

function wrapper(ds: ReturnType<typeof createFakeDataSource>) {
  return ({ children }: { children: ReactNode }) => (
    <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>
  );
}

describe('mock get_history emits ISO cursors for the P7 domains (real-backend parity)', () => {
  it('liquidity_levels `timestamp` is an ISO string that reads as null uncoerced', () => {
    const { rows } = getMockHistory('liquidity_levels', 'gc', { limit: 5 });
    expect(rows.length).toBeGreaterThan(0);
    const raw = rows[0].timestamp;
    expect(typeof raw).toBe('string'); // ISO, not number
    expect(Number.isNaN(Date.parse(raw as string))).toBe(false);
    // the number-only guard would drop it → AGE blank without coercion (the bug class)
    expect(finiteNumber(raw)).toBeNull();
  });

  it('volume_profile `ts` is an ISO string and price_buckets survive', () => {
    const { rows } = getMockHistory('volume_profile', 'gc', { limit: 1 });
    expect(rows.length).toBe(1);
    expect(typeof rows[0].ts).toBe('string');
    expect(finiteNumber(rows[0].ts)).toBeNull();
    expect(Array.isArray(rows[0].price_buckets)).toBe(true);
  });
});

describe('shared lib/historyRow coercion → the P7 consumers read epoch seconds', () => {
  it('KeyLevels: coerced timestamp yields a finite AGE (not "—")', () => {
    const { rows } = getMockHistory('liquidity_levels', 'gc', { limit: 5 });
    const coerced = normalizeHistoryRows(rows, 'timestamp');
    expect(typeof coerced[0].timestamp).toBe('number');
    const built = buildKeyLevels(coerced, [], [], 0.1);
    expect(built[0].ts).not.toBeNull();
    // AGE renders a duration, never the "—" null-state a raw ISO string would force.
    const nowMs = ((built[0].ts as number) + 90) * 1000;
    expect(fmtAge(built[0].ts, nowMs)).not.toBe('—');
  });

  it('VolumeProfile: coerced ts is epoch + bins parse from price_buckets', () => {
    const { rows } = getMockHistory('volume_profile', 'gc', { limit: 1 });
    const coerced = normalizeHistoryRows(rows, 'ts');
    expect(typeof coerced[0].ts).toBe('number');
    expect(parseBuckets(coerced[0].price_buckets).length).toBeGreaterThan(0);
  });
});

describe('P7 hydrate hooks consume the ISO real-backend shape', () => {
  it('useKeyLevelHistory coerces the ISO `timestamp` to epoch seconds', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', {
      instrument: 'GCQ6',
      rows: [
        { timestamp: new Date(1_780_000_000 * 1000).toISOString(), price_zone: 2650, role: 'support', event_type: 'NEW_LEVEL', avg_volume: 5000, persistence_pct: 0.8, distance_ticks: 5, zone_width_ticks: 3 },
      ],
    });
    const { result } = renderHook(() => useKeyLevelHistory('gc'), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.rows).toHaveLength(1);
    expect(typeof result.current.rows[0].timestamp).toBe('number');
    expect(result.current.rows[0].timestamp).toBe(1_780_000_000);
  });

  it('useVolumeProfileSnapshot reads bins + a coerced date from the ISO snapshot', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', {
      instrument: 'GCQ6',
      rows: [
        { ts: '2026-07-14', instrument: 'GCQ6', poc: 2650, vah: 2655, val: 2645, session_high: 2660, session_low: 2640, total_volume: 250000, price_buckets: [{ price: 2650, volume: 100 }, { price: 2651, volume: 200 }] },
      ],
    });
    const { result } = renderHook(() => useVolumeProfileSnapshot('gc'), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.bins).toHaveLength(2);
    expect(typeof result.current.date).toBe('number');
    // "2026-07-14" (a DATE, the real backend's row.date.isoformat()) → midnight-UTC epoch
    expect(result.current.date).toBe(Math.floor(Date.UTC(2026, 6, 14) / 1000));
  });

  it('useVolumeProfileSnapshot retains persisted poc/vah/val and session extremes', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', {
      instrument: 'GCQ6',
      rows: [
        { ts: '2026-07-14', instrument: 'GCQ6', poc: 2650, vah: 2655, val: 2645, session_high: 2660, session_low: 2640, total_volume: 250000, price_buckets: [] },
      ],
    });
    const { result } = renderHook(() => useVolumeProfileSnapshot('gc'), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.poc).toBe(2650);
    expect(result.current.vah).toBe(2655);
    expect(result.current.val).toBe(2645);
    expect(result.current.sessionHigh).toBe(2660);
    expect(result.current.sessionLow).toBe(2640);
  });
});

/**
 * U17 (operator 2026-07-27: "struct loads afresh every time it is clicked on"). The
 * rail navigates with `<Link>`, so every return to STRUCT re-ran both reads behind an
 * empty KeyLevels table and an empty profile.
 */
describe('P7 hydrate hooks — the tab-switch cache (U17)', () => {
  const LEVEL_ROW = {
    timestamp: new Date(1_780_000_000 * 1000).toISOString(),
    price_zone: 2650, role: 'support', event_type: 'NEW_LEVEL',
    avg_volume: 5000, persistence_pct: 0.8, distance_ticks: 5, zone_width_ticks: 3,
  };
  const VP_ROW = {
    ts: '2026-07-14', instrument: 'GCQ6', poc: 2650, vah: 2655, val: 2645,
    session_high: 2660, session_low: 2640, total_volume: 250000,
    price_buckets: [{ price: 2650, volume: 100 }],
  };

  it('a KeyLevels remount renders the cached rows on the FIRST frame', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GCQ6', rows: [LEVEL_ROW] });
    const a = renderHook(() => useKeyLevelHistory('gc'), { wrapper: wrapper(ds) });
    await waitFor(() => expect(a.result.current.status).toBe('done'));
    a.unmount(); // ← what <Link> does to the STRUCT page

    // The remount's own read answers with NOTHING, so anything rendered is the cache.
    const empty = createFakeDataSource();
    const b = renderHook(() => useKeyLevelHistory('gc'), { wrapper: wrapper(empty) });
    expect(b.result.current.status).toBe('done'); // first frame, not 'loading'
    expect(b.result.current.rows).toHaveLength(1);
    // …and the refresh really did run behind it — nothing was made lazier.
    await waitFor(() => expect(empty.requests.some((r) => r.action === 'get_history')).toBe(true));
  });

  it('a VolumeProfile remount renders the cached bins on the FIRST frame', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GCQ6', rows: [VP_ROW] });
    const a = renderHook(() => useVolumeProfileSnapshot('gc'), { wrapper: wrapper(ds) });
    await waitFor(() => expect(a.result.current.status).toBe('done'));
    a.unmount();

    const empty = createFakeDataSource();
    const b = renderHook(() => useVolumeProfileSnapshot('gc'), { wrapper: wrapper(empty) });
    expect(b.result.current.status).toBe('done');
    expect(b.result.current.bins).toHaveLength(1);
    expect(b.result.current.poc).toBe(2650);
  });

  it('a DIFFERENT product does not read the cached rows', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GCQ6', rows: [LEVEL_ROW] });
    const a = renderHook(() => useKeyLevelHistory('gc'), { wrapper: wrapper(ds) });
    await waitFor(() => expect(a.result.current.status).toBe('done'));
    a.unmount();

    const empty = createFakeDataSource();
    const b = renderHook(() => useKeyLevelHistory('es'), { wrapper: wrapper(empty) });
    expect(b.result.current.status).toBe('loading');
    expect(b.result.current.rows).toHaveLength(0);
  });
});
