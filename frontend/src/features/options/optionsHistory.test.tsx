/**
 * FORWARD-LOG gate (§5 P8) — the ISO-history-path + per-domain-cursor + live-mock enum
 * tests for the options domains. The real backend serializes the P8 history cursors as
 * ISO strings (`normalize_hedging_history` `_iso(row.timestamp)`; `normalize_uoa_history`
 * `_iso(row.ts)` → wire field "timestamp"; `normalize_options_snapshot_history`
 * `_iso(row.fetched_at)` → wire field "ts"). Left un-coerced they read as `null` and the
 * RANGE feed / seed / source die like the P5/P6 dead-RANGE bug a numeric-only mock hid.
 * Also verifies the live-mock enum drift (SWEEP/SPLIT, ASK/BID/MID, {obj} details,
 * STRONG_* on the legacy event) was corrected to the real wire shape.
 */

import { describe, expect, it } from 'vitest';
import type { ReactNode } from 'react';
import { must } from '../../test/must';
import { renderHook, waitFor } from '@testing-library/react';
import { getMockHistory } from '../../services/mock/history';
import { normalizeHistoryRows, nextHistoryCursor } from '../../lib/historyRow';
import { finiteNumber } from '../../lib/guard';
import { seededStream } from '../../services/mock/prng';
import { EVENT_BUILDERS } from '../../services/mock/fixtures/events';
import { degradedUoaStatus } from '../../services/mock/fixtures/degraded';
import { DataSourceContext } from '../../app/dataSourceContext';
import { createFakeDataSource } from '../../test/shellHarness';
import { useHedgingScoreSeed, useOptionsSource, useUoaSeed } from './useOptionsHistory';
import { mergeUoaRows, parseUoaRow } from './optionsLogic';

function wrapper(ds: ReturnType<typeof createFakeDataSource>) {
  return ({ children }: { children: ReactNode }) => (
    <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>
  );
}

// domain → the SERIALIZED wire cursor field (verified against history_api.py — the DB
// column may differ, e.g. uoa DB `ts`/wire `timestamp`, options_snapshots DB
// `fetched_at`/wire `ts`).
const CURSORS: [Parameters<typeof getMockHistory>[0], string][] = [
  ['hedging', 'timestamp'],
  ['uoa', 'timestamp'],
  ['options_snapshots', 'ts'],
];

describe('mock get_history emits ISO cursors for the P8 domains (real-backend parity)', () => {
  for (const [domain, field] of CURSORS) {
    it(`${domain} cursor \`${field}\` is an ISO string that reads null uncoerced`, () => {
      const { rows } = getMockHistory(domain, 'gc', { limit: 5 });
      expect(rows.length).toBeGreaterThan(0);
      const raw = rows[0][field];
      expect(typeof raw).toBe('string'); // ISO, not number
      expect(Number.isNaN(Date.parse(raw as string))).toBe(false);
      // the number-only guard would drop it → dead RANGE without coercion (the bug class)
      expect(finiteNumber(raw)).toBeNull();
    });
  }
});

describe('per-domain cursor: coercion + next-page advance use the SERIALIZED field', () => {
  for (const [domain, field] of CURSORS) {
    it(`${domain}: normalizeHistoryRows(_, "${field}") → epoch + nextHistoryCursor advances`, () => {
      const { rows } = getMockHistory(domain, 'gc', { limit: 5 });
      const coerced = normalizeHistoryRows(rows, field);
      expect(typeof coerced[0][field]).toBe('number');
      // the next `before` cursor reads the RAW ISO row's field → floor+1 (never null)
      const cursor = nextHistoryCursor(rows[0], field);
      expect(cursor).not.toBeNull();
      expect(Number.isFinite(cursor)).toBe(true);
    });
  }

  it('a wrong cursor field (the DB column, not the wire field) would stall paging', () => {
    // uoa's DB column is `ts` but the wire field is `timestamp`; reading `ts` finds nothing.
    const { rows } = getMockHistory('uoa', 'gc', { limit: 5 });
    expect(rows[0].ts).toBeUndefined(); // no `ts` on the uoa wire row
    expect(nextHistoryCursor(rows[0], 'ts')).toBeNull(); // would stop paging at page 1
    expect(nextHistoryCursor(rows[0], 'timestamp')).not.toBeNull(); // the correct field
  });
});

describe('live-mock enum drift corrected to the real wire (P8 FORWARD-LOG d)', () => {
  it('uoa history rows carry SPIKE/BLOCK/UNUSUAL_RATIO · BUY/SELL · string details', () => {
    const { rows } = getMockHistory('uoa', 'gc', { limit: 40 });
    for (const r of rows) {
      expect(['SPIKE', 'BLOCK', 'UNUSUAL_RATIO']).toContain(r.signal_type);
      expect(['BUY', 'SELL']).toContain(r.trade_side);
      expect(typeof r.details).toBe('string'); // NOT { notes: ... }
    }
  });

  it('live UOA fixture matches the real wire enums', () => {
    const rng = seededStream('gc', 'uoa-live');
    for (let i = 0; i < 40; i++) {
      const ev = EVENT_BUILDERS.UOA('gc', rng);
      expect(['SPIKE', 'BLOCK', 'UNUSUAL_RATIO']).toContain(ev.signal_type);
      expect(['BUY', 'SELL']).toContain(ev.trade_side);
      expect(typeof ev.details).toBe('string');
    }
  });

  it('UOA_STATUS supported_signals uses the real signal vocabulary', () => {
    const ev = EVENT_BUILDERS.UOA_STATUS('gc', seededStream('gc', 'uoa-status'));
    for (const s of ev.supported_signals as string[]) {
      expect(['SPIKE', 'BLOCK', 'UNUSUAL_RATIO']).toContain(s);
    }
  });

  it('UOA_STATUS gates message + supported_signals on the degraded flag (server.py:1163-1170)', () => {
    // Real backend: degraded → fixed message + short ['SPIKE'] set; healthy → "" + [].
    const rng = seededStream('gc', 'uoa-status-coupling');
    let sawDegraded = false;
    let sawHealthy = false;
    for (let i = 0; i < 200; i++) {
      const ev = EVENT_BUILDERS.UOA_STATUS('gc', rng);
      if (ev.degraded === true) {
        sawDegraded = true;
        expect(ev.message).toBe('Volume-spike mode: block trades unavailable');
        expect(ev.supported_signals).toEqual(['SPIKE']);
      } else {
        sawHealthy = true;
        expect(ev.message).toBe('');
        expect(ev.supported_signals).toEqual([]);
      }
    }
    expect(sawDegraded).toBe(true); // both branches actually exercised over the seed sweep
    expect(sawHealthy).toBe(true);
  });

  it('degraded UOA_STATUS fixture mirrors the real backend degraded shape (no fictional SWEEP)', () => {
    const ev = degradedUoaStatus();
    expect(ev.degraded).toBe(true);
    expect(ev.message).toBe('Volume-spike mode: block trades unavailable');
    expect(ev.supported_signals).toEqual(['SPIKE']);
    for (const s of ev.supported_signals as string[]) {
      expect(['SPIKE', 'BLOCK', 'UNUSUAL_RATIO']).toContain(s); // real UOA vocabulary
    }
  });

  it('legacy HEDGING_PRESSURE maps STRONG_* away; OPTIONS_LADDER keeps them (engine passthrough)', () => {
    const rng = seededStream('gc', 'hp');
    for (let i = 0; i < 60; i++) {
      const ev = EVENT_BUILDERS.HEDGING_PRESSURE('gc', rng);
      // the legacy event goes through _map_hedging_direction (serializers.py:323-332)
      expect(['BULLISH', 'BEARISH', 'NEUTRAL']).toContain(ev.direction);
    }
    // OPTIONS_LADDER bucket direction is the engine value (unmapped) — STRONG_* is real
    const ladder = EVENT_BUILDERS.OPTIONS_LADDER('gc', seededStream('gc', 'ladder'));
    expect(ladder.basis).toBeNull(); // serializers.py:881 emits null
    const buckets = ladder.buckets as Record<string, { hedging: { direction: string } }>;
    const dirs = Object.values(buckets).map((b) => b.hedging.direction);
    const allowed = ['STRONG_BULLISH', 'BULLISH', 'NEUTRAL', 'BEARISH', 'STRONG_BEARISH'];
    for (const d of dirs) expect(allowed).toContain(d);
  });
});

describe('B15b: the UOA feed is hydrated, not live-only', () => {
  const isoRow = (epoch: number, strike: string, seq: number) => ({
    event_id: `GLD_${epoch}.0_${seq}`,
    timestamp: new Date(epoch * 1000).toISOString(), // ISO, exactly as the backend serializes
    strike_display: strike,
    option_type: 'CALL',
    signal_type: 'BLOCK',
    severity: 'HIGH',
    dte: 3,
    volume: 900,
    open_interest: 100,
    volume_oi_ratio: 9,
    premium: 120000,
    bias: 'BULLISH',
    moneyness: 'OTM',
  });

  it('useUoaSeed coerces the ISO `timestamp` so rows carry a usable ts', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', {
      instrument: 'GLD',
      rows: [isoRow(1_780_000_000, '300', 1), isoRow(1_780_000_300, '305', 2)],
    });
    const { result } = renderHook(() => useUoaSeed('gc'), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));

    expect(result.current.rows).toHaveLength(2);
    // Newest-first, matching the live ring.
    expect(result.current.rows[0].ts).toBe(1_780_000_300);
    // THE trap: skip normalizeHistoryRows and every ts is null, which silently
    // drops every seeded row from the 8H count while the feed still looks full.
    for (const r of result.current.rows) expect(r.ts).not.toBeNull();
  });

  it('a seeded row is not dropped by the 8H window filter', async () => {
    const now = Math.floor(Date.now() / 1000);
    const ds = createFakeDataSource();
    ds.setReply('get_history', {
      instrument: 'GLD',
      rows: [isoRow(now - 3600, '300', 1)], // 1h ago → inside the 8h window
    });
    const { result } = renderHook(() => useUoaSeed('gc'), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    const within = result.current.rows.filter((r) => r.ts !== null && r.ts >= now - 8 * 3600);
    expect(within).toHaveLength(1);
  });

  it('mergeUoaRows dedups the same print across the two id schemes', () => {
    // History ids are symbol_ts_event_seq; live ids use a process-local counter,
    // so the SAME print carries different ids (D-H9). Keying on id would double it.
    // Through the SAME coercion the hook applies — an ISO `timestamp` handed
    // straight to parseUoaRow yields ts: null and would not dedup at all.
    // `must` subsumes the two `expect(...).not.toBeNull()` calls that stood here: it
    // throws on null, so reaching the assertions below already proves both parsed.
    const hist = must(parseUoaRow(normalizeHistoryRows([isoRow(1_780_000_000, '300', 7)], 'timestamp')[0]), 'history row');
    const live = must(parseUoaRow({ ...isoRow(1_780_000_000, '300', 7), event_id: 'GLD_1780000000.0_counter42', timestamp: 1_780_000_000 }), 'live row');
    expect(hist.id).not.toBe(live.id); // precondition: ids genuinely differ

    const merged = mergeUoaRows([live], [hist]);
    expect(merged).toHaveLength(1);
    expect(merged[0].id).toBe(live.id); // live wins
  });

  it('mergeUoaRows keeps distinct prints and orders newest-first', () => {
    const a = must(parseUoaRow({ ...isoRow(1_780_000_000, '300', 1), timestamp: 1_780_000_000 }));
    const b = must(parseUoaRow({ ...isoRow(1_780_000_300, '305', 2), timestamp: 1_780_000_300 }));
    const merged = mergeUoaRows([b], [a]);
    expect(merged.map((r) => r.ts)).toEqual([1_780_000_300, 1_780_000_000]);
  });
});

describe('P8 hydrate hooks consume the ISO real-backend shape', () => {
  it('useHedgingScoreSeed coerces the ISO `timestamp` + reads the score series', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', {
      instrument: 'GLD',
      rows: [
        { timestamp: new Date(1_780_000_000 * 1000).toISOString(), score: 0.31, direction: 'BULLISH', regime: 'PINNED', regime_intensity: 0.4 },
        { timestamp: new Date(1_780_000_300 * 1000).toISOString(), score: -0.12, direction: 'BEARISH', regime: 'VOLATILE', regime_intensity: 0.6 },
      ],
    });
    const { result } = renderHook(() => useHedgingScoreSeed('gc'), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.scores).toEqual([0.31, -0.12]);
  });

  it('useOptionsSource reads spot_source + provider from the newest ISO `ts` row', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', {
      instrument: 'GLD',
      rows: [
        { ts: new Date(1_780_000_000 * 1000).toISOString(), spot_source: 'future', provider: 'rithmic' },
      ],
    });
    const { result } = renderHook(() => useOptionsSource('gc'), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.spotSource).toBe('future');
    expect(result.current.provider).toBe('rithmic');
  });

  it('useOptionsSource retains the snapshot summary fields (spot, net GEX, zero-γ, P/C, ts)', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', {
      instrument: 'GLD',
      rows: [
        {
          ts: new Date(1_780_000_000 * 1000).toISOString(),
          spot_source: 'future',
          provider: 'rithmic',
          spot_price: 2648.5,
          total_gex_weighted: 250_000,
          zero_gamma: 2646,
          pc_ratio: 0.87,
        },
      ],
    });
    const { result } = renderHook(() => useOptionsSource('gc'), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.spot).toBe(2648.5);
    expect(result.current.netGex).toBe(250_000); // total_gex_weighted == live ALL net_gex
    expect(result.current.zeroGamma).toBe(2646);
    expect(result.current.pcRatio).toBe(0.87);
    expect(result.current.ts).toBe(1_780_000_000); // ISO `ts` coerced to epoch seconds
  });
});
