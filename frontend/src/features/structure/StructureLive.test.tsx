import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { ReactNode } from 'react';
import { act, renderHook } from '@testing-library/react';
import { DataSourceContext } from '../../app/dataSourceContext';
import { createFakeDataSource } from '../../test/shellHarness';
import type { SessionSpec } from '../../types/hello';
import { useStructureLive } from './useStructureLive';

// STABLE empty sessions ref — an inline `[]` re-runs the sessions-dep effect every
// render (its `tick()` sets state → new `[]` → re-render → infinite loop).
const NO_SESSIONS: readonly SessionSpec[] = [];

function wrapper(ds: ReturnType<typeof createFakeDataSource>) {
  return ({ children }: { children: ReactNode }) => (
    <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>
  );
}

function reactionRow(price: number, state: string, ts: number) {
  return { ts, level_price: price, tier: 'A', kind: 'support', state, outcome: null, naked: false };
}
function liveReaction(price: number, state: string, ts: number) {
  return { eventType: 'LEVEL_REACTION', level_price: price, tier: 'A', kind: 'support', state, outcome: null, naked: false, ts };
}
const byLevel = (rs: readonly { levelPrice: number; state: string }[]) =>
  Object.fromEntries(rs.map((r) => [r.levelPrice, r.state]));

describe('useStructureLive — level-reaction seed (round-3 FIX 4b)', () => {
  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2026-07-19T13:00:00Z'));
  });
  afterEach(() => {
    vi.useRealTimers();
  });

  const flush = () =>
    act(async () => {
      for (let i = 0; i < 5; i++) await Promise.resolve();
    });

  it('reaction seed fills only absent levels and live replaces by level price', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('level_reactions', {
      rows: [reactionRow(2650, 'SEED_2650', 100), reactionRow(2640, 'SEED_2640', 200)],
    });
    const { result } = renderHook(() => useStructureLive('gc', NO_SESSIONS), { wrapper: wrapper(ds) });

    // A live reaction for 2650 arrives BEFORE the seed reply lands.
    act(() => ds.emit('gc', 'LEVEL_REACTION', liveReaction(2650, 'LIVE_2650', 300)));
    await flush();

    let map = byLevel(result.current.reactions);
    expect(map[2650]).toBe('LIVE_2650'); // seed did NOT overwrite the live level
    expect(map[2640]).toBe('SEED_2640'); // absent level filled from the seed

    // A later live reaction replaces the seed by level price (live-always-wins).
    act(() => ds.emit('gc', 'LEVEL_REACTION', liveReaction(2640, 'LIVE_2640', 400)));
    map = byLevel(result.current.reactions);
    expect(map[2640]).toBe('LIVE_2640');
    expect(map[2650]).toBe('LIVE_2650');
  });
});

// Bug B (operator 2026-07-26): the session buffer accumulated from live PRICE_TICK
// from MOUNT forward, so a shut market rendered four dashes. It is now seeded from a
// `get_bars` page — these cover the seed itself, the widen-not-replace merge, and the
// retention rule that used to delete the whole seed the instant it landed.
describe('useStructureLive — session-range bar seed', () => {
  const SESSIONS: readonly SessionSpec[] = [
    { name: 'SYDNEY', start_utc: '21:00', end_utc: '00:00' },
    { name: 'ASIA', start_utc: '00:00', end_utc: '07:00' },
  ];
  // now = 2026-07-19T13:00Z (a Sunday) → trading day started Sat 2026-07-18T21:00Z.
  const DAY_START = Math.floor(Date.UTC(2026, 6, 18, 21, 0, 0) / 1000);

  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2026-07-19T13:00:00Z'));
  });
  afterEach(() => {
    vi.useRealTimers();
  });

  const flush = () =>
    act(async () => {
      for (let i = 0; i < 5; i++) await Promise.resolve();
      vi.advanceTimersByTime(1100); // the 1s clock recomputes off the buffer
    });

  /**
   * A `get_bars` row. `t` is the minute the bar COVERS — its opening edge, which is the
   * axis every assertion below is written against, the one the live TRADE / PRICE_TICK
   * buckets land on, and, since migration 0037, the one the wire stamps as well. The seed
   * and the live stream share a minute key only because those three agree:
   * `docs/chart-marker-bar-axis-diagnosis-2026-08-20.md`.
   */
  const bar = (t: number, high: number, low: number) => ({ time: t, high, low, close: high, open: high });

  it('seeds hi/lo from get_bars with no live tick at all', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_bars', {
      bars: [bar(DAY_START, 100, 90), bar(DAY_START + 3600, 110, 95)],
    });
    const { result } = renderHook(() => useStructureLive('gc', SESSIONS, false), { wrapper: wrapper(ds) });
    await flush();

    const sydney = result.current.sessions.find((s) => s.name === 'SYDNEY');
    expect(sydney?.high).toBe(110);
    expect(sydney?.low).toBe(90);
    expect(sydney?.range).toBe(20);
    expect(result.current.sessionsFallbackDate).toBeNull(); // bars ARE the current day
    expect(ds.requests.some((r) => r.action === 'get_bars' && r.params?.limit === 2000)).toBe(true);
  });

  it('a live tick WIDENS a seeded minute instead of replacing it', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_bars', { bars: [bar(DAY_START, 100, 90)] });
    const { result } = renderHook(() => useStructureLive('gc', SESSIONS, false), { wrapper: wrapper(ds) });
    await flush();

    // A tick inside the SAME minute as the seeded bar, above its high.
    act(() => ds.emit('gc', 'PRICE_TICK', { eventType: 'PRICE_TICK', price: 130, timestamp: DAY_START + 10 }));
    await flush();

    const sydney = result.current.sessions.find((s) => s.name === 'SYDNEY');
    expect(sydney?.high).toBe(130); // the tick widened it
    expect(sydney?.low).toBe(90); // the bar's low survived
  });

  it('keeps a seed the current trading day cannot hold, and labels the trade date', async () => {
    // Bars from FRIDAY's trading day (Thu 21:00Z → Fri 21:00Z) read on Sunday: >24h
    // old, so a now-anchored retention cutoff deleted every one of them on the first
    // tick — the seed landed and vanished before it could be rendered.
    const ds = createFakeDataSource();
    const friStart = Math.floor(Date.UTC(2026, 6, 16, 21, 0, 0) / 1000);
    ds.setReply('get_bars', { bars: [bar(friStart, 100, 90), bar(friStart + 3600, 110, 95)] });
    const { result } = renderHook(() => useStructureLive('gc', SESSIONS, false), { wrapper: wrapper(ds) });
    await flush();

    const sydney = result.current.sessions.find((s) => s.name === 'SYDNEY');
    expect(sydney?.high).toBe(110);
    expect(sydney?.status).toBe('CLOSED');
    expect(result.current.sessionsFallbackDate).toBe('2026-07-17');
  });

  /**
   * U17 (operator 2026-07-27: "struct loads afresh every time it is clicked on").
   * The rail navigates with `<Link>`, so leaving STRUCT unmounts the hook.
   */
  it('a remount keeps the ranges through the 1s tick — snapshot AND buffer survive', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_bars', { bars: [bar(DAY_START, 100, 90), bar(DAY_START + 3600, 110, 95)] });
    const a = renderHook(() => useStructureLive('gc', SESSIONS, false), { wrapper: wrapper(ds) });
    await flush();
    expect(a.result.current.sessions.find((s) => s.name === 'SYDNEY')?.high).toBe(110);
    a.unmount();

    // The remount's own seed answers with NOTHING, so anything rendered is the cache.
    const empty = createFakeDataSource();
    empty.setReply('get_bars', { bars: [] });
    const b = renderHook(() => useStructureLive('gc', SESSIONS, false), { wrapper: wrapper(empty) });
    expect(b.result.current.sessions.find((s) => s.name === 'SYDNEY')?.high).toBe(110); // first frame

    // …and it SURVIVES the 1s tick. Caching only the rendered rows would show them for
    // one frame and then have the clock recompute them from an empty minute buffer —
    // which is why the buffers had to be hoisted out of the component too.
    await flush();
    expect(b.result.current.sessions.find((s) => s.name === 'SYDNEY')?.high).toBe(110);
  });

  /**
   * B12 — the hook is also the source of the live price the KeyLevels DIST column is
   * derived against. The bar-seed half is what makes DIST correct with the market
   * shut, which is precisely when the wire's frozen `distance_ticks` is furthest out.
   */
  describe('last price for the DIST derivation', () => {
    // `t` is the minute COVERED, which is also its stamp. See `bar` above.
    const ohlc = (t: number, close: number) => ({ time: t, high: close, low: close, open: close, close });

    it('publishes the newest seeded bar close when no tick has ever arrived', async () => {
      const ds = createFakeDataSource();
      ds.setReply('get_bars', { bars: [ohlc(DAY_START, 100), ohlc(DAY_START + 3600, 118)] });
      const { result } = renderHook(() => useStructureLive('gc', SESSIONS, false), { wrapper: wrapper(ds) });
      await flush();

      expect(result.current.lastPrice).toBe(118); // newest bar, not the first
    });

    it('a live tick supersedes the seeded close', async () => {
      const ds = createFakeDataSource();
      ds.setReply('get_bars', { bars: [ohlc(DAY_START, 100)] });
      const { result } = renderHook(() => useStructureLive('gc', SESSIONS, false), { wrapper: wrapper(ds) });
      await flush();
      expect(result.current.lastPrice).toBe(100);

      act(() => ds.emit('gc', 'PRICE_TICK', { eventType: 'PRICE_TICK', price: 137, timestamp: DAY_START + 70 }));
      await flush();
      expect(result.current.lastPrice).toBe(137);
    });

    it('a seed landing AFTER a newer tick does not walk the price backwards', async () => {
      // The reconnect case: `onEachConnect` re-issues `get_bars`, and its newest bar is
      // stamped at the minute START, so an un-ordered write would replace a live price
      // with a value up to a minute stale every time the socket bounced.
      const ds = createFakeDataSource();
      ds.setReply('get_bars', { bars: [ohlc(DAY_START + 60, 100)] });
      const { result } = renderHook(() => useStructureLive('gc', SESSIONS, false), { wrapper: wrapper(ds) });

      // Tick inside that same minute, emitted before the seed reply resolves.
      act(() => ds.emit('gc', 'PRICE_TICK', { eventType: 'PRICE_TICK', price: 137, timestamp: DAY_START + 70 }));
      await flush();

      expect(result.current.lastPrice).toBe(137);
    });

    it('is null before anything lands', () => {
      const ds = createFakeDataSource();
      ds.setReply('get_bars', { bars: [] });
      const { result } = renderHook(() => useStructureLive('gc', SESSIONS, false), { wrapper: wrapper(ds) });
      expect(result.current.lastPrice).toBeNull();
    });
  });

  /**
   * Part 3 of the 2026-07-24 spec — the DELTA column's source. The extremes come from
   * PRICE_TICK and the bar seed; the signed volume can only come from TRADE (a tick
   * carries no size) and from the seed's bid/ask split.
   */
  describe('session volume delta', () => {
    const trade = (t: number, volume: number, side: string, id: string, price = 100) => ({
      eventType: 'TRADE',
      exchange_timestamp: t,
      price,
      volume,
      side,
      trade_id: id,
    });
    // `t` is the minute COVERED, which is also its stamp. See `bar` above.
    const volBar = (t: number, high: number, low: number, bidVolume: number, askVolume: number) => ({
      time: t,
      high,
      low,
      open: high,
      close: high,
      volume: bidVolume + askVolume,
      bidVolume,
      askVolume,
    });

    it('sums live TRADE volume into the session, signed by side', async () => {
      const ds = createFakeDataSource();
      ds.setReply('get_bars', { bars: [] });
      const { result } = renderHook(() => useStructureLive('gc', SESSIONS, false), { wrapper: wrapper(ds) });
      await flush();

      act(() => {
        ds.emit('gc', 'TRADE', trade(DAY_START + 10, 500, 'BUY', 't1'));
        ds.emit('gc', 'TRADE', trade(DAY_START + 70, 200, 'SELL', 't2'));
      });
      await flush();

      expect(result.current.sessions.find((s) => s.name === 'SYDNEY')?.delta).toBe(300);
    });

    it('a replayed trade_id is not counted twice', async () => {
      // The WS ring re-delivers its buffered TRADEs on every reconnect, and a delta is
      // a SUM — undeduped, one bounce inflates the session by a whole replay window.
      const ds = createFakeDataSource();
      ds.setReply('get_bars', { bars: [] });
      const { result } = renderHook(() => useStructureLive('gc', SESSIONS, false), { wrapper: wrapper(ds) });
      await flush();

      act(() => {
        ds.emit('gc', 'TRADE', trade(DAY_START + 10, 500, 'BUY', 't1'));
        ds.emit('gc', 'TRADE', trade(DAY_START + 10, 500, 'BUY', 't1')); // replay
      });
      await flush();

      expect(result.current.sessions.find((s) => s.name === 'SYDNEY')?.delta).toBe(500);
    });

    it('the bar seed fills a blind minute but never overwrites one we were live for', async () => {
      // hi/lo merge by widening, which is order-free. A delta cannot: the bar carries a
      // COMPLETE minute's sum, so adding it to a minute TRADE already summed would
      // double-count. Gap-fill only — under-count a reconnect's sub-minute slice at
      // worst, never invent volume.
      const ds = createFakeDataSource();
      ds.setReply('get_bars', {
        bars: [
          volBar(DAY_START, 100, 90, 400, 100), // blind minute → +300 from the seed
          volBar(DAY_START + 60, 100, 90, 900, 0), // a minute we were live for
        ],
      });
      const { result } = renderHook(() => useStructureLive('gc', SESSIONS, false), { wrapper: wrapper(ds) });

      // Lands before the seed reply resolves — the live sum owns that minute.
      act(() => ds.emit('gc', 'TRADE', trade(DAY_START + 70, 50, 'BUY', 't1')));
      await flush();

      // 300 (seeded gap) + 50 (live), NOT 300 + 900 (overwritten) or 300 + 950 (added).
      expect(result.current.sessions.find((s) => s.name === 'SYDNEY')?.delta).toBe(350);
    });

    it('the seed signs delta the way the live tape does — a buy-heavy bar reads positive', async () => {
      // `bidVolume` is the BUY aggressor here, not the conventional at-the-bid sell
      // (D578). Two writers fill this one field, so the seed must carry the same sign
      // as a live BUY or a session flips per minute on which one covered it.
      const ds = createFakeDataSource();
      ds.setReply('get_bars', { bars: [volBar(DAY_START, 100, 90, 400, 100)] });
      const { result } = renderHook(() => useStructureLive('gc', SESSIONS, false), { wrapper: wrapper(ds) });
      await flush();

      const sydney = () => result.current.sessions.find((s) => s.name === 'SYDNEY');
      expect(sydney()?.delta).toBe(300); // buy − sell, per sessionRanges.ts

      // A live BUY must ADD to that, not cancel it — the agreement is the assertion.
      act(() => ds.emit('gc', 'TRADE', trade(DAY_START + 70, 300, 'BUY', 's1')));
      await flush();
      expect(sydney()?.delta).toBe(600);
    });

    it('a PRICE_TICK-only session has extremes but no delta', async () => {
      const ds = createFakeDataSource();
      ds.setReply('get_bars', { bars: [] });
      const { result } = renderHook(() => useStructureLive('gc', SESSIONS, false), { wrapper: wrapper(ds) });
      await flush();

      act(() => ds.emit('gc', 'PRICE_TICK', { eventType: 'PRICE_TICK', price: 130, timestamp: DAY_START + 10 }));
      await flush();

      const sydney = result.current.sessions.find((s) => s.name === 'SYDNEY');
      expect(sydney?.high).toBe(130); // the price is known
      expect(sydney?.delta).toBeNull(); // the size is not — "—", not a flat 0
    });
  });

  it('a DIFFERENT product does not read the cached ranges', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_bars', { bars: [bar(DAY_START, 100, 90)] });
    const a = renderHook(() => useStructureLive('gc', SESSIONS, false), { wrapper: wrapper(ds) });
    await flush();
    a.unmount();

    const empty = createFakeDataSource();
    empty.setReply('get_bars', { bars: [] });
    const b = renderHook(() => useStructureLive('es', SESSIONS, false), { wrapper: wrapper(empty) });
    expect(b.result.current.sessions.find((s) => s.name === 'SYDNEY')?.high).toBeNull();
  });
});
