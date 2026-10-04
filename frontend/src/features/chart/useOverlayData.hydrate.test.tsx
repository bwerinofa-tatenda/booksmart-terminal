/**
 * Overlay historical hydrate (backfill plan Phase B) — the chart-overlay `get_history`
 * fan-out. Proves: each of the eight domains populates its ring/map from mock rows
 * (ISO cursors coerced to epoch); a live/replay frame arriving AFTER hydrate dedups
 * against the hydrated twin; a scroll-back page extends coverage over the new older
 * span without dupes; a product switch clears the rings; a malformed volume-profile
 * row falls back to live-only; and a no-history connect leaves the overlays exactly
 * as today (byte-identity). Inspection is via the DEV `window.__overlayProbe`.
 */

import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, renderHook, waitFor } from '@testing-library/react';
import type { ReactNode } from 'react';
import { ChartController, type ChartControllerOptions } from './ChartController';
import { useOverlayData } from './useOverlayData';
import { DataSourceContext } from '../../app/dataSourceContext';
import type { DrawContext, MinuteBar } from './engine/types';
import type { ProductId } from '../../products/registry';
import { currentSessionAnchor } from '../../products/tradingDay';
import type { ProductFacts } from '../../types/hello';
import type { ConnectionSnapshot, DataSource } from '../../services/datasource/DataSource';
import type { ContractEventType } from '../../types/events';
import { useConnectionStore } from '../../store/connection';
import { useOverlayFloorsStore } from '../../store/overlayFloors';
import { OVERLAY_DEFAULTS, useOverlaySettingsStore } from '../../store/overlaySettings';
import type { RafLike } from './engine/scheduler';

const noopRaf: RafLike = { request: () => 1, cancel: () => undefined };
const ISO = (epoch: number) => new Date(epoch * 1000).toISOString();
const toEpoch = (v: unknown): number =>
  typeof v === 'number' ? v : Math.round(Date.parse(String(v)) / 1000);

/** raw wire cursor field per overlay domain (matches history_api / the mock). */
const CURSOR: Record<string, string> = {
  large_trades: 'ts',
  trades: 'ts',
  absorption: 'timestamp',
  sweeps: 'timestamp',
  liquidity_markers: 'timestamp',
  level_reactions: 'ts',
  liquidity_levels: 'timestamp',
  volume_profile: 'ts',
};

type Row = Record<string, unknown>;

/**
 * A DataSource that windows a per-domain ISO-cursor series exactly like the real
 * backend (`ts_col < before AND >= since`, newest `limit`, ascending) so the forward
 * fan-out and the scroll-back older-span fetch return the right rows. `emit` fires a
 * live frame (already worker-coerced to numeric epochs, as the real subscribe path
 * sees it).
 */
function makeDataSource() {
  const cbs = new Map<string, Set<(p: unknown) => void>>();
  const series = new Map<string, Row[]>();
  const connected: ConnectionSnapshot = { state: 'connected', since: 0, topics: [], lastError: null };
  const historyCalls: { domain: string; since?: number; before?: number; minVolume?: number }[] = [];
  // request resolution mode: 'auto' resolves immediately; 'defer' parks the reply until
  // flushPending() (in-flight simulation); 'reject' fails the request (transport error).
  let mode: 'auto' | 'defer' | 'reject' = 'auto';
  const pending: (() => void)[] = [];
  const dayOf = (e: number) => Math.floor(e / 86400);

  const ds = {
    subscribe: (product: ProductId, event: ContractEventType, cb: (p: unknown) => void) => {
      const key = `${product}:${event}`;
      let set = cbs.get(key);
      if (!set) cbs.set(key, (set = new Set()));
      set.add(cb);
      return () => set.delete(cb);
    },
    request: (_product: ProductId, action: string, params?: Record<string, unknown>) => {
      if (action !== 'get_history') return Promise.resolve({ rows: [] });
      const domain = String(params?.domain);
      // An absent `before` is NOT unbounded: the server defaults it to now
      // (`history_api.get_history`, `int(msg.get("before") or time.time())`). Modelling it
      // as Infinity made a date-keyed domain look reachable here while production hid it.
      const before = typeof params?.before === 'number' ? params.before : Math.floor(Date.now() / 1000);
      const since = typeof params?.since === 'number' ? params.since : null;
      const limit = typeof params?.limit === 'number' ? params.limit : 1000;
      const nested = (params?.params ?? {}) as Record<string, unknown>;
      const minVolume = typeof nested.min_volume === 'number' ? nested.min_volume : undefined;
      historyCalls.push({
        domain,
        since: params?.since as number,
        before: params?.before as number,
        minVolume,
      });
      // D383 - `min_volume` and a bounded `since` are MANDATORY on the trades domain
      // (`history_api.get_history` raises `min_volume_required` / `since_required`). A
      // request missing either is REJECTED, never served empty, so a client that forgot
      // one must fail here rather than look like a quiet day on the tape.
      if (domain === 'trades' && (minVolume === undefined || minVolume <= 0 || since === null)) {
        return Promise.reject(new Error('min_volume_required'));
      }
      const cursor = CURSOR[domain] ?? 'timestamp';
      let rows = (series.get(domain) ?? []).filter((r) => {
        if (domain === 'trades' && Number(r.volume) < (minVolume ?? 0)) return false;
        const c = toEpoch(r[cursor]);
        // volume_profile is DATE-keyed server-side: before/since coerce to a DATE and the
        // filter is `date < before_date AND date >= since_date`, so a `before` anywhere
        // inside today hides today's snapshot (and a same-day since+before returns empty).
        // Omitting `before` does not lift that bound, it substitutes now — the request has
        // to name a `before` on the day AFTER the trade date to reach it (F2).
        if (domain === 'volume_profile') {
          return dayOf(c) < dayOf(before) && (since === null || dayOf(c) >= dayOf(since));
        }
        return c < before && (since === null || c >= since);
      });
      if (rows.length > limit) rows = rows.slice(rows.length - limit);
      if (domain === 'volume_profile') {
        // `_dedup_date_rows`: a root-prefix match on a date-keyed table yields two
        // contracts on one date across a roll, and the higher-volume row wins. Server-side
        // this runs AFTER the SQL limit, so a limit of 1 truncates before it can choose.
        const best = new Map<number, Row>();
        for (const r of rows) {
          const d = dayOf(toEpoch(r[cursor]));
          const prev = best.get(d);
          if (!prev || Number(r.total_volume ?? 0) > Number(prev.total_volume ?? 0)) best.set(d, r);
        }
        rows = [...best.entries()].sort((a, b) => a[0] - b[0]).map(([, r]) => r);
      }
      const reply = { instrument: 'GCQ6', rows };
      if (mode === 'reject') return Promise.reject(new Error('history_unavailable'));
      if (mode === 'defer') return new Promise((resolve) => pending.push(() => resolve(reply)));
      return Promise.resolve(reply);
    },
    replaceTopics: () => Promise.resolve([]),
    connectionState: () => connected,
    destroy: () => undefined,
  } as unknown as DataSource;

  return {
    ds,
    setSeries: (domain: string, rows: Row[]) => series.set(domain, rows),
    emit: (product: ProductId, event: ContractEventType, payload: Row) =>
      cbs.get(`${product}:${event}`)?.forEach((cb) => cb(payload)),
    historyCalls,
    setMode: (m: 'auto' | 'defer' | 'reject') => {
      mode = m;
    },
    flushPending: () => pending.splice(0).forEach((r) => r()),
    pendingCount: () => pending.length,
  };
}

/** Drive a reconnect rising edge through the shared connection store (onEachConnect). */
function reconnect(product: ProductId) {
  const snap = (state: ConnectionSnapshot['state']): ConnectionSnapshot => ({
    state,
    since: 0,
    topics: [],
    lastError: null,
  });
  useConnectionStore.getState().setSnapshot(product, snap('reconnecting'));
  useConnectionStore.getState().setSnapshot(product, snap('connected'));
}

let liveController: ChartController | null = null;
function makeController(): ChartController {
  const canvas = document.createElement('canvas');
  const wrap = document.createElement('div');
  const gutter = document.createElement('div');
  Object.defineProperty(wrap, 'clientWidth', { value: 800, configurable: true });
  Object.defineProperty(wrap, 'clientHeight', { value: 400, configurable: true });
  document.body.append(wrap, canvas, gutter);
  const opts: ChartControllerOptions = { canvas, wrap, gutter, raf: noopRaf, decimals: 1 };
  const controller = new ChartController(opts);
  liveController = controller;
  return controller;
}

function minuteBars(startTs: number, count: number, price = 2650): MinuteBar[] {
  return Array.from({ length: count }, (_, i) => ({
    time: startTs + i * 60,
    open: price,
    high: price + 1,
    low: price - 1,
    close: price,
    volume: 10,
    bidVolume: 5,
    askVolume: 5,
  }));
}

// `contract` is the bare active symbol (`hello.py:61` → `ActiveInstrumentProvider
// .get_symbol()`), which is exactly what `volume_profile_snapshots.instrument` holds.
const FACTS = { tick_size: 0.1, contract: 'GCQ6' } as unknown as ProductFacts;

function wrapper(ds: DataSource) {
  return ({ children }: { children: ReactNode }) => (
    <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>
  );
}

const probe = () => window.__overlayProbe?.() ?? null;

afterEach(() => {
  liveController?.destroy();
  liveController = null;
  document.body.innerHTML = '';
  useConnectionStore.getState().reset();
  useOverlayFloorsStore.getState().reset();
  delete window.__overlayProbe;
});

// Bar window: 60 one-minute bars from T0 → [T0, T0+3540]. History rows sit inside it
// (and < real now, so the forward `before = now` includes them).
// The VP hydrate gates on the trade date of the NEWEST bar, and `T0 + 3540` is 19:59 EST,
// so that date is exactly T0 and a snapshot staged anywhere inside T0's UTC day is
// accepted. Moving the bar count past 23:00 UTC rolls the trade date and drops VP from
// every test that seeds it through `stageOneEach`.
const T0 = 1_704_067_200; // 2024-01-01 00:00:00 UTC

// The tracker ships `price_buckets` UNGATED and withholds only the derived band below
// `min_occupied_bins` (`tracker.py:304-306`, `:359-363`). The live handler cleared the whole
// frame when the band was absent, taking the bars with it. tasks/chart-marker-and-column-diagnosis-2026-08-27.md
describe('volume profile — the bars survive a withheld value area', () => {
  it('keeps the per-bin distribution when the band is null but the session extremes are not', () => {
    const { ds, emit } = makeDataSource();
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    act(() => {
      // Exactly the shape the tracker publishes below the occupied-bin floor: band withheld,
      // session extremes and buckets present.
      emit('gc', 'VOLUME_PROFILE', {
        eventType: 'VOLUME_PROFILE',
        ts: T0,
        instrument: 'GCQ6',
        poc: null,
        vah: null,
        val: null,
        session_high: 2655,
        session_low: 2645,
        price_buckets: [
          { price: 2649, volume: 30, buy_volume: 20, sell_volume: 10 },
          { price: 2650, volume: 50, buy_volume: 20, sell_volume: 30 },
          { price: 2651, volume: 20, buy_volume: 15, sell_volume: 5 },
        ],
      } as unknown as Row);
    });

    expect(probe()?.vpBins.length).toBe(3);
    expect(probe()?.vpBinWidth).toBe(1);
  });
});

/** Stage one row per overlay domain at `cursorEpoch`, with ISO cursors (real-wire shape). */
function stageOneEach(setSeries: (d: string, r: Row[]) => void, cursorEpoch: number, seed = 0) {
  const px = 2650 + seed;
  setSeries('large_trades', [
    { ts: ISO(cursorEpoch), instrument: 'GCQ6', price: px, volume: 40, side: 'BUY', threshold: 20, trade_id: `LT${seed}` },
  ]);
  setSeries('absorption', [
    { timestamp: ISO(cursorEpoch), price_level: px, volume: 500, side: 'SELL' },
  ]);
  setSeries('sweeps', [{ timestamp: ISO(cursorEpoch), price_level: px + 1, volume: 700, side: 'BUY' }]);
  setSeries('liquidity_markers', [
    { timestamp: ISO(cursorEpoch), event_type: 'STACKING', side: 'BUY', price_level: px, volume_delta: 300, at_key_level: true },
  ]);
  setSeries('level_reactions', [
    // `state` is what decides whether the row draws at all, so the one-of-each fixture
    // carries a drawable one.
    { ts: ISO(cursorEpoch), instrument: 'GCQ6', level_price: px, naked: true, state: 'TEST', outcome: null },
  ]);
  setSeries('liquidity_levels', [
    { timestamp: ISO(cursorEpoch), price_zone: px, role: 'support', persistence_pct: 0.8 },
  ]);
  setSeries('volume_profile', [
    {
      ts: ISO(cursorEpoch),
      instrument: 'GCQ6',
      poc: px,
      vah: px + 5,
      val: px - 5,
      session_high: px + 10,
      session_low: px - 10,
      total_volume: 100000,
      price_buckets: [{ price: px, volume: 5000 }],
    },
  ]);
}

describe('overlay hydrate — per-domain populate', () => {
  it('hydrates every overlay domain from mock rows (ISO cursors coerced)', async () => {
    const { ds, setSeries } = makeDataSource();
    stageOneEach(setSeries, T0 + 600);
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });

    await waitFor(() => {
      const p = probe();
      expect(p?.largeTrades).toBe(1);
    });
    const p = probe();
    expect(p?.absorption).toBe(1);
    expect(p?.sweeps).toBe(1);
    expect(p?.markers).toBe(1);
    expect(p?.reactions).toBe(1);
    expect(p?.keyLevels).toBe(1);
    expect(p?.vp).toBe(true);
  });
});

describe('overlay hydrate — dedup against live + replay', () => {
  it('a live frame after hydrate with the SAME identity does not duplicate', async () => {
    const { ds, setSeries, emit } = makeDataSource();
    const cur = T0 + 600;
    stageOneEach(setSeries, cur);
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    await waitFor(() => expect(probe()?.absorption).toBe(1));

    // Live ABSORPTION with the SAME (ts, price, side) the hydrate ingested (worker-coerced
    // numeric epoch) → pushRingUnique drops it. Same for a large trade (trade_id).
    act(() => {
      emit('gc', 'ABSORPTION', { eventType: 'ABSORPTION', timestamp: cur, price_level: 2650, volume: 500, side: 'SELL' });
      emit('gc', 'LARGE_TRADE', { eventType: 'LARGE_TRADE', ts: cur, price: 2650, volume: 40, side: 'BUY', threshold: 20, trade_id: 'LT0' });
    });

    expect(probe()?.absorption).toBe(1);
    expect(probe()?.largeTrades).toBe(1);
  });

  it('a replay-buffer frame (identical to a hydrated row) does not duplicate a marker', async () => {
    const { ds, setSeries, emit } = makeDataSource();
    const cur = T0 + 600;
    stageOneEach(setSeries, cur);
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });
    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    await waitFor(() => expect(probe()?.markers).toBe(1));

    act(() => {
      emit('gc', 'LIQUIDITY_MARKER', { eventType: 'LIQUIDITY_MARKER', timestamp: cur, event_type: 'STACKING', side: 'BUY', price_level: 2650, volume_delta: 300, at_key_level: true });
    });
    expect(probe()?.markers).toBe(1);

    // A genuinely-distinct live marker (different ts) DOES append.
    act(() => {
      emit('gc', 'LIQUIDITY_MARKER', { eventType: 'LIQUIDITY_MARKER', timestamp: cur + 60, event_type: 'STACKING', side: 'BUY', price_level: 2650, volume_delta: 300, at_key_level: true });
    });
    expect(probe()?.markers).toBe(2);
  });
});

// F1: a reaction's history `ts` is created_at (DB-write time) but its live/replay twin's
// `ts` is event.timestamp — the two land ~1-2s apart. The reactions ring must dedup on
// rounded price + a bounded ts tolerance (NOT exact ts) so the twin never double-renders,
// in EITHER arrival order.
describe('overlay hydrate — reaction created_at-vs-event-ts skew (F1)', () => {
  it('a LIVE reaction after hydrate whose ts differs by 2s does NOT duplicate (but a >tolerance one does append)', async () => {
    const { ds, setSeries, emit } = makeDataSource();
    const cur = T0 + 600; // the hydrated (created_at) ts
    stageOneEach(setSeries, cur);
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    await waitFor(() => expect(probe()?.reactions).toBe(1));

    // Live/replay twin of the SAME reaction: same level, event.timestamp = created_at + 2s.
    act(() => {
      emit('gc', 'LEVEL_REACTION', { eventType: 'LEVEL_REACTION', ts: cur + 2, level_price: 2650, naked: true, state: 'TEST' });
    });
    expect(probe()?.reactions).toBe(1); // collapsed onto the hydrated pin

    // A genuinely-distinct reaction (>tolerance apart at the same level) DOES append.
    act(() => {
      emit('gc', 'LEVEL_REACTION', { eventType: 'LEVEL_REACTION', ts: cur + 10, level_price: 2650, naked: true, state: 'TEST' });
    });
    expect(probe()?.reactions).toBe(2);
  });

  it('a HYDRATE row after a live/replay pin whose ts differs by 2s does NOT duplicate', async () => {
    const { ds, setSeries, emit } = makeDataSource();
    const cur = T0 + 600; // the hydrated (created_at) ts
    setSeries('level_reactions', [
      { ts: ISO(cur), instrument: 'GCQ6', level_price: 2650, naked: true, state: 'TEST', outcome: null },
    ]);
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    // Live/replay pin arrives FIRST (event.timestamp = created_at + 2s), before bars load.
    act(() => {
      emit('gc', 'LEVEL_REACTION', { eventType: 'LEVEL_REACTION', ts: cur + 2, level_price: 2650, naked: true, state: 'TEST' });
    });
    expect(probe()?.reactions).toBe(1);

    // Bars load → hydrate merges the created_at row; the tolerance dedup drops the twin.
    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    await waitFor(() => expect(probe()?.reactions).toBe(1));
    expect(probe()?.reactions).toBe(1);
  });
});

// The tracker publishes on every state transition, and four of the fourteen are
// housekeeping moves against the BOOK's mid with no trade at the level, so those pins
// land where price never went. The ring takes a whitelist, so a later state is silent.
describe('overlay reactions — only an interaction draws a pin', () => {
  const react = (over: Record<string, unknown>) => ({
    eventType: 'LEVEL_REACTION',
    ts: T0 + 600,
    instrument: 'GCQ6',
    level_price: 2650,
    naked: true,
    state: 'TRACKING',
    prev_state: 'APPROACH',
    outcome: null,
    ...over,
  });

  const live = () => {
    const { ds, emit } = makeDataSource();
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });
    return emit;
  };

  it('an APPROACH transition draws no pin but still updates the naked shading', () => {
    const emit = live();
    act(() => {
      emit('gc', 'LEVEL_REACTION', react({ state: 'APPROACH', prev_state: 'TRACKING' }));
    });

    expect(probe()?.reactions).toBe(0);
    // The handler writes the naked map BEFORE it pushes the pin, so a filter placed on
    // the handler rather than on the push alone would take the level shading with it.
    expect(probe()?.naked).toBe(1);
  });

  it('an abandon back to TRACKING draws no pin', () => {
    const emit = live();
    act(() => {
      emit('gc', 'LEVEL_REACTION', react({ state: 'TRACKING', prev_state: 'TEST' }));
    });
    expect(probe()?.reactions).toBe(0);
  });

  it('a TEST entry draws one', () => {
    const emit = live();
    act(() => {
      emit('gc', 'LEVEL_REACTION', react({ state: 'TEST', prev_state: 'APPROACH' }));
    });
    expect(probe()?.reactions).toBe(1);
  });

  it('a terminal draws one whatever its state is named', () => {
    // `outcome` IS the scenario (`serializers.py:717`) and is non-null exactly on the
    // terminal transitions, so the whitelist admits every S* without enumerating them
    // and a scenario added later still draws.
    const emit = live();
    act(() => {
      emit('gc', 'LEVEL_REACTION', react({ state: 'S6_PHANTOM', prev_state: 'TEST', outcome: 'S6_PHANTOM' }));
    });
    expect(probe()?.reactions).toBe(1);
  });

  // MH3b. The wire has always carried the tier, the role and the state; the pin
  // constructor threw all three away, which is why every reaction card would have said
  // the same thing about six different events. The count seam cannot see this, hence
  // `reactionsNewest` beside `tradesNewestTs` and `absorptionNewestTs`.
  it('carries the tier, the role and the state onto the pin', () => {
    const emit = live();
    act(() => {
      emit('gc', 'LEVEL_REACTION', react({ state: 'TEST', prev_state: 'APPROACH', tier: 'A', kind: 'resistance' }));
    });
    expect(probe()?.reactionsNewest).toMatchObject({ tier: 'A', role: 'resistance', state: 'TEST' });
  });

  it('an unknown state defaults to silent', () => {
    const emit = live();
    act(() => {
      emit('gc', 'LEVEL_REACTION', react({ state: 'SOME_LATER_STATE', prev_state: 'TEST' }));
    });
    expect(probe()?.reactions).toBe(0);
  });

  it('a hydrated housekeeping row draws no pin either', async () => {
    // `hydrate.ts` is the second pin producer, and the persisted row carries `state` and
    // `outcome` but NOT `prev_state` (`history_api.py:411-413`), so the filter has to
    // decide on those two alone or the two paths disagree on the same reaction.
    const { ds, setSeries } = makeDataSource();
    stageOneEach(setSeries, T0 + 600);
    setSeries('level_reactions', [
      { ts: ISO(T0 + 600), instrument: 'GCQ6', level_price: 2650, naked: true, state: 'APPROACH', outcome: null },
    ]);
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });

    await waitFor(() => expect(probe()?.largeTrades).toBe(1));
    expect(probe()?.reactions).toBe(0);
    // Filtered out of the ring and still shading its level.
    expect(probe()?.naked).toBe(1);
  });
});

describe('overlay hydrate — scroll-back extension', () => {
  it('an older bars page extends overlay coverage over the new span without dupes', async () => {
    const { ds, setSeries, historyCalls } = makeDataSource();
    // Forward window row + an OLDER row (before T0) per ring domain.
    const recent = T0 + 600;
    const older = T0 - 600;
    // large_trades series spans both; the fake windows it by since/before.
    setSeries('large_trades', [
      { ts: ISO(older), instrument: 'GCQ6', price: 2648, volume: 40, side: 'BUY', threshold: 20, trade_id: 'OLD' },
      { ts: ISO(recent), instrument: 'GCQ6', price: 2650, volume: 40, side: 'BUY', threshold: 20, trade_id: 'NEW' },
    ]);
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    await waitFor(() => expect(probe()?.largeTrades).toBe(1)); // only the recent row is in the forward window

    // Scroll-back: prepend older bars → the fan-out re-fires over the NEW older span.
    await act(async () => {
      controller.prependMinuteHistory(minuteBars(T0 - 600, 10, 2648));
    });
    await waitFor(() => expect(probe()?.largeTrades).toBe(2)); // OLD now covered, no dup of NEW

    // The older fetch used the extension window (before = previous oldest = T0).
    const older_lt = historyCalls.filter((c) => c.domain === 'large_trades');
    expect(older_lt.length).toBe(2);
    expect(older_lt[1].before).toBe(T0);
    expect(older_lt[1].since).toBe(T0 - 600);
  });
});

// F2: volume_profile is DATE-keyed; a `before` anywhere inside a day hides that day's
// snapshot, and omitting `before` substitutes now rather than lifting the bound. The
// latest-only VP request must name the day AFTER the chart's trade date.
//
// The bars run to a minute ago so the chart's trade date is the live one, and the snapshot
// is dated off the SAME anchor the hydrate uses, so nothing here turns on when it is run.
const LIVE_BARS = 60;
function liveBarWindow() {
  const newest = Math.floor(Date.now() / 1000) - 60;
  const start = newest - (LIVE_BARS - 1) * 60;
  const tradeDate = currentSessionAnchor(newest * 1000).tradeDateEpoch;
  return { start, tradeDate };
}
/** A date-keyed snapshot row: `ts` is the DATE alone, as `normalize_volume_profile_history`
 *  emits it (`row.date.isoformat()`), never a mid-day timestamp. */
function vpRow(tradeDateEpoch: number, poc: number, instrument = 'GCQ6', total_volume = 100000) {
  return {
    ts: new Date(tradeDateEpoch * 1000).toISOString().slice(0, 10),
    instrument,
    poc,
    vah: poc + 5,
    val: poc - 5,
    session_high: poc + 10,
    session_low: poc - 10,
    total_volume,
    // `tracker._price_buckets` writes all four fields to the snapshot, and `parseVpBins`
    // skips any bucket missing one of them, so a two-field fixture yields NO bins at all
    // while still deriving a bin width. That difference is what a bins assertion turns on.
    price_buckets: [
      { price: poc - 2, volume: 1000, buy_volume: 600, sell_volume: 400 },
      { price: poc, volume: 5000, buy_volume: 3000, sell_volume: 2000 },
    ],
  };
}

describe('overlay hydrate — volume-profile latest-snapshot window (F2)', () => {
  it("seeds VP from the row dated the chart's own trade date", async () => {
    const { ds, setSeries, historyCalls } = makeDataSource();
    const { start, tradeDate } = liveBarWindow();
    setSeries('volume_profile', [vpRow(tradeDate, 2650)]);
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(start, LIVE_BARS));
    });
    await waitFor(() => expect(probe()?.vp).toBe(true));

    const vpCalls = historyCalls.filter((c) => c.domain === 'volume_profile');
    expect(vpCalls.length).toBeGreaterThan(0);
    // No lower bound (an older snapshot still carries the bin width); the upper bound is
    // the day after the trade date, which is what makes that date's own row reachable.
    expect(vpCalls.every((c) => c.since === undefined && c.before === tradeDate + 86400)).toBe(true);
  });
});

// The snapshot is written once a day at 21:00 UTC, so for most of a session the newest one
// available is the LAST session's, at last session's prices. Drawing it as the current
// profile is what put the band out of range on first load until the first live frame
// replaced it. Its bin width is a grid step, not a profile, and still applies.
describe('overlay hydrate — a snapshot from another session is not the profile', () => {
  it('does NOT seed VP from the previous trade date, but still takes the bin width', async () => {
    const { ds, setSeries } = makeDataSource();
    const { start, tradeDate } = liveBarWindow();
    setSeries('volume_profile', [vpRow(tradeDate - 86400, 2600)]);
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(start, LIVE_BARS));
    });
    await waitFor(() => expect(probe()?.vpBinWidth).toBe(2));
    expect(probe()?.vp).toBe(false);
  });
});

// A roll writes a partial snapshot for the RETIRED contract stamped with the CURRENT date
// (`main.py` `_on_instrument_change`), and the domain resolves by root prefix, so both
// contracts match one request. A date match is therefore not a session match.
describe('overlay hydrate — a snapshot from another contract is not the profile', () => {
  it('takes the active contract when the roll date carries both', async () => {
    const { ds, setSeries } = makeDataSource();
    const { start, tradeDate } = liveBarWindow();
    // Two rows on ONE date, so the SQL `order_by(date desc)` cannot separate them and which
    // one survives a `limit` is arbitrary. Staged so the RETIRED contract is the one that
    // survives, because a guard has to hold in the arrangement that goes wrong, not in the
    // one that happens to work. `_dedup_date_rows` would pick the higher-volume row, but it
    // runs AFTER the limit, so at a limit of 1 it never sees the pair.
    setSeries('volume_profile', [
      vpRow(tradeDate, 2650, 'GCQ6', 100000),
      vpRow(tradeDate, 2400, 'GCM6', 37), // the roll's partial
    ]);
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(start, LIVE_BARS));
    });
    await waitFor(() => expect(probe()?.vp).toBe(true));
    expect(probe()?.vpBins.some((b) => b.price === 2650)).toBe(true);
    expect(probe()?.vpBins.some((b) => b.price === 2400)).toBe(false);
  });

  it('does NOT seed VP from the retired contract when it is the only row for the date', async () => {
    const { ds, setSeries } = makeDataSource();
    const { start, tradeDate } = liveBarWindow();
    setSeries('volume_profile', [vpRow(tradeDate, 2400, 'GCM6', 37)]);
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(start, LIVE_BARS));
    });
    await waitFor(() => expect(probe()?.vpBinWidth).toBe(2));
    expect(probe()?.vp).toBe(false);
  });
});

// F3: a coalesced hydrate rerun must carry the forward flag — a reconnect forward-hydrate
// landing mid-flight must still forward-refetch when the in-flight extension settles.
describe('overlay hydrate — coalesced rerun keeps the forward flag (F3)', () => {
  it('a reconnect during an in-flight scroll-back extension still forward-refetches', async () => {
    const { ds, setSeries, historyCalls, setMode, flushPending, pendingCount } = makeDataSource();
    setSeries('large_trades', [
      { ts: ISO(T0 + 600), instrument: 'GCQ6', price: 2650, volume: 40, side: 'BUY', threshold: 20, trade_id: 'LT0' },
    ]);
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    // Initial forward hydrate settles → hydratedOldest = T0.
    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    await waitFor(() => expect(probe()?.largeTrades).toBe(1));

    // Scroll-back extension goes IN-FLIGHT (deferred).
    setMode('defer');
    await act(async () => {
      controller.prependMinuteHistory(minuteBars(T0 - 600, 10, 2648));
    });
    expect(pendingCount()).toBeGreaterThan(0);

    // A reconnect lands mid-flight → forward intent must be carried into the coalesced rerun.
    act(() => reconnect('gc'));

    const mark = historyCalls.length;
    // The in-flight extension settles → the coalesced rerun must be a FORWARD hydrate.
    setMode('auto');
    await act(async () => {
      flushPending();
      await Promise.resolve();
      await Promise.resolve();
    });

    const after = historyCalls.slice(mark);
    expect(after.length).toBeGreaterThan(0); // a rerun actually fired
    // Forward window end (`before` ≈ now) — NOT the "already covered" no-op the bug produced.
    expect(after.some((c) => typeof c.before === 'number' && c.before > T0 + 1)).toBe(true);
  });
});

// F4: if EVERY per-domain request rejected, the cursor must NOT advance — the span stays
// uncovered so a later load re-attempts (server-empty still counts as covered).
describe('overlay hydrate — total-failure retry (F4)', () => {
  it('an all-rejected page leaves the cursor unmoved so a later load re-attempts the span', async () => {
    const { ds, setSeries, historyCalls, setMode } = makeDataSource();
    setSeries('large_trades', [
      { ts: ISO(T0 + 600), instrument: 'GCQ6', price: 2650, volume: 40, side: 'BUY', threshold: 20, trade_id: 'LT0' },
    ]);
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    // Initial forward hydrate settles → hydratedOldest = T0.
    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    await waitFor(() => expect(probe()?.largeTrades).toBe(1));

    // Scroll-back page where EVERY per-domain request rejects → cursor must stay put.
    setMode('reject');
    await act(async () => {
      controller.prependMinuteHistory(minuteBars(T0 - 600, 10, 2648));
    });
    await act(async () => {
      await Promise.resolve();
      await Promise.resolve();
    });

    // A later history load over the SAME older span must RE-ATTEMPT (cursor unmoved).
    setMode('auto');
    const mark = historyCalls.length;
    await act(async () => {
      controller.rehydrateMinuteHistory(minuteBars(T0, 60)); // oldest still T0-600, fires onHistoryChange
    });
    const retry = historyCalls.slice(mark);
    expect(retry.some((c) => c.since === T0 - 600 && c.before === T0)).toBe(true);
  });
});

describe('overlay hydrate — product switch', () => {
  it('clears the rings on product switch', async () => {
    const { ds, setSeries } = makeDataSource();
    stageOneEach(setSeries, T0 + 600);
    const controller = makeController();
    const { rerender } = renderHook(({ p }: { p: ProductId }) => useOverlayData(controller, p, FACTS), {
      wrapper: wrapper(ds),
      initialProps: { p: 'gc' as ProductId },
    });
    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    await waitFor(() => expect(probe()?.largeTrades).toBe(1));

    // Switching product resets the controller buffers (real flow) + re-runs the effect
    // (fresh overlay data). No new bars yet for the new product → empty rings.
    act(() => {
      controller.resetForProduct();
    });
    rerender({ p: 'nq' });
    await waitFor(() => expect(probe()?.largeTrades).toBe(0));
    expect(probe()?.keyLevels).toBe(0);
    expect(probe()?.vp).toBe(false);
  });
});

describe('overlay hydrate — contract roll', () => {
  it('clears the rings when the contract rolls under a stable product', async () => {
    const { ds, setSeries } = makeDataSource();
    stageOneEach(setSeries, T0 + 600);
    const controller = makeController();
    const { rerender } = renderHook(({ f }: { f: ProductFacts }) => useOverlayData(controller, 'gc', f), {
      wrapper: wrapper(ds),
      initialProps: { f: FACTS },
    });
    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    await waitFor(() => expect(probe()?.largeTrades).toBe(1));

    // Phase 5's per-contract overlay re-init. `useChartHistory` resets the controller
    // on a roll exactly as it does on a product switch, so the overlay rings have to
    // go with it: every event in them belongs to the tape that just stopped being
    // front month, and the hydrate that follows EXTENDS coverage rather than replacing
    // it, so a ring left populated is never corrected. The product does not change
    // here, which is the whole point — that is the one thing this hook keyed on.
    act(() => {
      controller.resetForProduct();
    });
    rerender({ f: { ...FACTS, contract: 'GCZ6' } as unknown as ProductFacts });
    await waitFor(() => expect(probe()?.largeTrades).toBe(0));
    expect(probe()?.keyLevels).toBe(0);
    expect(probe()?.vp).toBe(false);
  });
});

describe('overlay hydrate — roll marker wiring (D13)', () => {
  /** Only the fields the roll marker touches; every other overlay is left undrawn. */
  function markerDc(ctx: CanvasRenderingContext2D): DrawContext {
    return {
      ctx,
      W: 800,
      H: 400,
      gut: 100,
      padT: 18,
      padB: 26,
      FS: 9.5,
      i2x: (i: number) => i * 10,
      vb: minuteBars(T0, 3),
      colors: { mid: '#999999' },
    } as unknown as DrawContext;
  }

  function textSpy() {
    const texts: string[] = [];
    const ctx = {
      save() {}, restore() {}, beginPath() {},
      moveTo() {}, lineTo() {}, stroke() {}, setLineDash() {},
      fillText(t: string) { texts.push(t); },
      measureText: (t: string) => ({ width: t.length * 5 }),
      fillStyle: '', strokeStyle: '', lineWidth: 0, font: '', textAlign: '',
    };
    return { ctx: ctx as unknown as CanvasRenderingContext2D, texts };
  }

  it('registers a marker that reads the epoch off the controller', async () => {
    const { ds } = makeDataSource();
    const controller = makeController();
    const registered: { draw: (dc: DrawContext) => void }[] = [];
    const realRegister = controller.registerOverlay.bind(controller);
    controller.registerOverlay = (o) => {
      registered.push(o);
      return realRegister(o);
    };

    renderHook(
      () =>
        useOverlayData(controller, 'gc', {
          ...FACTS,
          roll_epoch: T0 + 60,
        } as unknown as ProductFacts),
      { wrapper: wrapper(ds) },
    );

    // Registration order is z-order and the engine draws the array front to back: the
    // marker is background context and must sit under the prints and pins rather than
    // over them. Index 1 rather than 0 since the volume band went in under it.
    const spy = textSpy();
    registered[1].draw(markerDc(spy.ctx));

    expect(spy.texts).toContain('ROLL');
  });

  it('draws nothing when HELLO carries no roll epoch', async () => {
    const { ds } = makeDataSource();
    const controller = makeController();
    const registered: { draw: (dc: DrawContext) => void }[] = [];
    const realRegister = controller.registerOverlay.bind(controller);
    controller.registerOverlay = (o) => {
      registered.push(o);
      return realRegister(o);
    };

    // `FACTS` has no `roll_epoch` at all, which is also what an older server sends.
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    const spy = textSpy();
    registered[1].draw(markerDc(spy.ctx));

    expect(spy.texts).toEqual([]);
  });
});

describe('overlay z-order — large trades under the pins', () => {
  /** Records only the two shapes that separate the two overlays, in draw order: a
   *  large-trade bubble is an `arc`, an absorption pin is a `rect`. */
  function shapeSpy() {
    const shapes: string[] = [];
    const ctx = {
      save() {}, restore() {}, beginPath() {}, closePath() {}, clip() {}, fill() {},
      moveTo() {}, lineTo() {}, stroke() {}, setLineDash() {}, fillText() {},
      arc() { shapes.push('arc'); },
      rect() { shapes.push('rect'); },
      measureText: (t: string) => ({ width: t.length * 5 }),
      fillStyle: '', strokeStyle: '', lineWidth: 0, font: '', textAlign: '', globalAlpha: 1,
    };
    return { ctx: ctx as unknown as CanvasRenderingContext2D, shapes };
  }

  /** Both master toggles on and identity price/index maps, so a mark at 2650 in the
   *  eleventh visible bar lands at the same pixel for either overlay. */
  function stackDc(ctx: CanvasRenderingContext2D): DrawContext {
    return {
      ctx,
      W: 800, H: 400, gut: 100, padT: 18, padB: 26, FS: 9.5,
      hi: 3000, lo: 2000, vo: 0, lastPx: 2650, lastTs: T0 + 3600,
      px2y: (v: number) => v,
      i2x: (i: number) => i * 10,
      y2px: (y: number) => y,
      x2i: (px: number) => px / 10,
      vb: minuteBars(T0, 60),
      colors: {
        bg: '#000000', line: '#111111', ink: '#ffffff', mid: '#999999', low: '#555555',
        bull: '#00ff00', bear: '#ff0000', acc: '#ffaa00', bg3: '#222222', warn: '#cc8800',
      },
      decimals: 1, tickSize: 0.1, levels: null,
      ov: { lt: true, pins: true },
      mix: (hex: string, a: number) => `rgba(${hex},${a})`,
      fmt: (v: number) => String(v),
      pushGutter: () => {},
      pushHit: () => {},
    } as unknown as DrawContext;
  }

  it('registers the prints BEFORE the pins, so a square covers a bubble on its price', async () => {
    // The visible consequence of dropping D77's two-layer split. That split registered the
    // large-trade overlay twice so a follow-through bubble drew OVER an absorption square
    // on the same price; with the star gone every bubble draws under, uniformly.
    //
    // Asserted through the hook's OWN registerOverlay rather than by composing a draw
    // order in the test body: registration order IS the z-order, it lives in
    // `useOverlayData.ts`, and a test that calls the overlays itself asserts the order it
    // just chose. Swapping the two `registerOverlay` lines has to fail here.
    const { ds, setSeries } = makeDataSource();
    // Only the two domains that draw the two shapes, so nothing else can add one.
    setSeries('large_trades', [
      { ts: ISO(T0 + 600), instrument: 'GCQ6', price: 2650, volume: 40, side: 'BUY', threshold: 20, trade_id: 'LT0' },
    ]);
    setSeries('absorption', [
      { timestamp: ISO(T0 + 600), price_level: 2650, volume: 500, side: 'SELL' },
    ]);
    const controller = makeController();
    const registered: { draw: (dc: DrawContext) => void }[] = [];
    const realRegister = controller.registerOverlay.bind(controller);
    controller.registerOverlay = (o) => {
      registered.push(o);
      return realRegister(o);
    };

    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });
    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    await waitFor(() => expect(probe()?.largeTrades).toBe(1));
    await waitFor(() => expect(probe()?.absorption).toBe(1));

    const spy = shapeSpy();
    const ctx = stackDc(spy.ctx);
    for (const o of registered) o.draw(ctx);

    // Four registrations: the volume band, the roll marker, the prints, the pins. A
    // fifth means the two-layer split came back.
    expect(registered).toHaveLength(4);
    // Both marks drew, and the bubble went down first — later registration paints on top.
    expect(spy.shapes).toEqual(['arc', 'rect']);
  });

  it('registers the volume band FIRST, so it sits under every mark', async () => {
    // The band is a backdrop with no data of its own, so it goes in ahead of everything
    // that has to stay readable through it. Nothing else here can catch a move: every
    // other arm leaves `ov.vol` off, so a band registered last would draw over the
    // candles and still pass all of them.
    const { ds } = makeDataSource();
    const controller = makeController();
    const registered: { draw: (dc: DrawContext) => void }[] = [];
    const realRegister = controller.registerOverlay.bind(controller);
    controller.registerOverlay = (o) => {
      registered.push(o);
      return realRegister(o);
    };

    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    // Only the volume master is on, so the index that fills a rect IS the band.
    const filled: number[] = [];
    registered.forEach((o, i) => {
      const dc = stackDc({
        save() {}, restore() {}, beginPath() {}, closePath() {}, clip() {}, fill() {},
        moveTo() {}, lineTo() {}, stroke() {}, setLineDash() {}, fillText() {},
        arc() {}, rect() {},
        fillRect() { filled.push(i); },
        measureText: (t: string) => ({ width: t.length * 5 }),
        fillStyle: '', strokeStyle: '', lineWidth: 0, font: '', textAlign: '', globalAlpha: 1,
      } as unknown as CanvasRenderingContext2D);
      o.draw({ ...dc, ov: { vol: true } } as unknown as DrawContext);
    });

    expect(new Set(filled)).toEqual(new Set([0]));
  });

  it('carries the stored volume master through to the engine flags', async () => {
    // The overlay's own guard reads `dc.ov.vol`, so this one line of the settings
    // effect is the whole of the toggle: pin it to a literal and the master goes dead
    // with every other arm on the feature still green. Asserted as a FOLLOW in both
    // directions rather than against the default, so it says nothing about which way
    // the toggle ships.
    const { ds } = makeDataSource();
    const controller = makeController();
    const pushed: boolean[] = [];
    const realSet = controller.setOverlayFlags.bind(controller);
    controller.setOverlayFlags = (f) => {
      pushed.push(f.vol);
      return realSet(f);
    };

    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    act(() => {
      useOverlaySettingsStore.getState().set('gc', { vol: false });
    });
    await waitFor(() => expect(pushed.at(-1)).toBe(false));

    act(() => {
      useOverlaySettingsStore.getState().set('gc', { vol: true });
    });
    await waitFor(() => expect(pushed.at(-1)).toBe(true));

    useOverlaySettingsStore.getState().set('gc', { vol: OVERLAY_DEFAULTS.vol });
  });

  it('carries the stored news master through to the engine flags', async () => {
    // The tablets read `dc.ov.news` and nothing else, so this line of the settings
    // effect is the whole of the News row. A follow in both directions, as for volume.
    const { ds } = makeDataSource();
    const controller = makeController();
    const pushed: boolean[] = [];
    const realSet = controller.setOverlayFlags.bind(controller);
    controller.setOverlayFlags = (f) => {
      pushed.push(f.news);
      return realSet(f);
    };

    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    act(() => {
      useOverlaySettingsStore.getState().set('gc', { news: false });
    });
    await waitFor(() => expect(pushed.at(-1)).toBe(false));

    act(() => {
      useOverlaySettingsStore.getState().set('gc', { news: true });
    });
    await waitFor(() => expect(pushed.at(-1)).toBe(true));

    useOverlaySettingsStore.getState().set('gc', { news: OVERLAY_DEFAULTS.news });
  });
});

describe('overlay hydrate — volume-profile guard + byte-identity', () => {
  it('a malformed volume-profile row leaves vp unseeded (falls back to live-only)', async () => {
    const { ds, setSeries } = makeDataSource();
    stageOneEach(setSeries, T0 + 600);
    // Drop a session extreme. A withheld BAND leaves the row usable, but the extremes are
    // what frame the profile, so losing one of those still rejects the whole row.
    setSeries('volume_profile', [
      { ts: ISO(T0 + 600), instrument: 'GCQ6', poc: 2650, vah: 2655, val: 2645, session_high: 2660, session_low: null },
    ]);
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });
    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    await waitFor(() => expect(probe()?.largeTrades).toBe(1));
    expect(probe()?.vp).toBe(false);
  });

  // V3. `VpLive.bins` has TWO producers writing the same field, and they run in the other
  // order from the one the code reads in: hydrate fills it first from the stored snapshot,
  // then every live frame overwrites it. So both are pinned, with the same fixture, because
  // a boundary conversion done on one side and not the other shows up as a band that is
  // correct for thirty seconds after a page load and wrong from then on.
  const VP_LEVELS = { poc: 2650, vah: 2655, val: 2645, session_high: 2660, session_low: 2640 };
  const VP_BUCKETS = [
    { price: 2649, volume: 10, buy_volume: 2, sell_volume: 8 },
    { price: 2650, volume: 30, buy_volume: 25, sell_volume: 5 },
  ];
  const VP_BINS = [
    { price: 2649, volume: 10, delta: -6 },
    { price: 2650, volume: 30, delta: 20 },
  ];

  it('hydrate maps the snapshot price_buckets into signed bins', async () => {
    const { ds, setSeries } = makeDataSource();
    stageOneEach(setSeries, T0 + 600);
    setSeries('volume_profile', [
      { ts: ISO(T0 + 600), instrument: 'GCQ6', ...VP_LEVELS, price_buckets: VP_BUCKETS },
    ]);
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });
    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });

    await waitFor(() => expect(probe()?.vp).toBe(true));
    expect(probe()?.vpBins).toEqual(VP_BINS);
  });

  it('a stored row with a withheld band still seeds its bins', async () => {
    // `hydrate.ts` is the OTHER writer of `data.vp` and carried a copy of the live guard, so
    // it needs the same split pinned: the extremes gate the row, the band alone does not.
    const { ds, setSeries } = makeDataSource();
    stageOneEach(setSeries, T0 + 600);
    setSeries('volume_profile', [
      {
        ts: ISO(T0 + 600),
        instrument: 'GCQ6',
        poc: null,
        vah: null,
        val: null,
        session_high: 2660,
        session_low: 2640,
        price_buckets: VP_BUCKETS,
      },
    ]);
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });
    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });

    await waitFor(() => expect(probe()?.vp).toBe(true));
    expect(probe()?.vpBins).toEqual(VP_BINS);
  });

  it('a live VOLUME_PROFILE frame maps its own price_buckets the same way', async () => {
    const { ds, emit } = makeDataSource();
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });
    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });

    await act(async () => {
      emit('gc', 'VOLUME_PROFILE', {
        eventType: 'VOLUME_PROFILE',
        ...VP_LEVELS,
        price_buckets: VP_BUCKETS,
      });
    });

    expect(probe()?.vp).toBe(true);
    expect(probe()?.vpBins).toEqual(VP_BINS);
  });

  it('a live frame ALONE carries the band its bin width, with no stored snapshot (M1)', async () => {
    // The band needs two things from the profile: the bins and the grid step. V1 put the
    // bins on the live frame but left the step derived only in `applyVolumeProfile`, so a
    // session with no stored snapshot -- the first session after a contract roll, since
    // `history_api.py:831` keys the domain by instrument -- had a full `bins` array and a
    // null `vpBinWidth`, which composes to `vpBand: null` and a band that is dark all day.
    // The frame carries `price_buckets`, so the step is derivable from the live payload and
    // the stored artifact is not load-bearing (VD8).
    const { ds, emit } = makeDataSource(); // no volume_profile series staged -> no snapshot
    const controller = makeController();
    const levels = vi.spyOn(controller, 'setLevels');
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });
    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });

    await act(async () => {
      emit('gc', 'VOLUME_PROFILE', {
        eventType: 'VOLUME_PROFILE',
        ...VP_LEVELS,
        price_buckets: VP_BUCKETS,
      });
    });

    const last = levels.mock.calls[levels.mock.calls.length - 1]?.[0];
    expect(last?.vpBand).not.toBeNull();
    expect(last?.vpBand?.binSize).toBe(1);
    expect(last?.vpBand?.bins).toEqual(VP_BINS);
  });

  it('a live frame whose buckets give no step leaves the prior width alone (M1)', async () => {
    // Mirror of the hydrate guard at `hydrate.ts:285`: one bucket has no consecutive delta,
    // so `deriveBinWidth` returns null, and null must not erase a width already established.
    const { ds, setSeries, emit } = makeDataSource();
    setSeries('volume_profile', [
      { ts: ISO(T0 + 600), instrument: 'GCQ6', ...VP_LEVELS, price_buckets: VP_BUCKETS },
    ]);
    const controller = makeController();
    const levels = vi.spyOn(controller, 'setLevels');
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });
    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    await waitFor(() => expect(probe()?.vp).toBe(true));

    await act(async () => {
      emit('gc', 'VOLUME_PROFILE', {
        eventType: 'VOLUME_PROFILE',
        ...VP_LEVELS,
        price_buckets: [{ price: 2650, volume: 30, buy_volume: 25, sell_volume: 5 }],
      });
    });

    const last = levels.mock.calls[levels.mock.calls.length - 1]?.[0];
    expect(last?.vpBand?.binSize).toBe(1);
  });

  it('a frame below the participation floor drops the band and keeps the bars', async () => {
    // Not a malformed frame. `tracker.py:359-363` withholds poc, vah and val until the
    // session holds `min_occupied_bins` occupied bins, so a reopen sits below the floor for
    // $16 of GC range, while `:304-306` ships the buckets ungated the whole time.
    const { ds, setSeries, emit } = makeDataSource();
    setSeries('volume_profile', [
      { ts: ISO(T0 + 600), instrument: 'GCQ6', ...VP_LEVELS, price_buckets: VP_BUCKETS },
    ]);
    const controller = makeController();
    const levels = vi.spyOn(controller, 'setLevels');
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });
    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    await waitFor(() => expect(probe()?.vp).toBe(true));

    await act(async () => {
      emit('gc', 'VOLUME_PROFILE', {
        eventType: 'VOLUME_PROFILE',
        poc: null,
        vah: null,
        val: null,
        session_high: 2660,
        session_low: 2640,
        price_buckets: VP_BUCKETS,
      });
    });

    // Asserted on what the CHART was handed, not on the hook's own state: dropping the
    // recompose leaves the stale band on screen with the data behind it already replaced.
    const last = levels.mock.calls[levels.mock.calls.length - 1]?.[0];
    // The wrong-session symptom the original clear closed STAYS closed. The hydrated
    // 2650/2655/2645 must not survive a frame that withheld the band.
    expect(last?.vpBand?.poc).toBeNull();
    expect(last?.vpBand?.vah).toBeNull();
    expect(last?.vpBand?.val).toBeNull();
    // ...and the bars the tracker did publish are drawn rather than discarded alongside it.
    expect(last?.vpBand?.bins).toEqual(VP_BINS);
  });

  it('a live frame with no price_buckets leaves an empty band, never undefined', async () => {
    // A backend older than VP/DP V1 sends the frame without the field. `bins` is typed as
    // an array precisely so no consumer has to test for absence, so the producer owes it
    // one even when the wire carries nothing.
    const { ds, emit } = makeDataSource();
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });
    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });

    await act(async () => {
      emit('gc', 'VOLUME_PROFILE', { eventType: 'VOLUME_PROFILE', ...VP_LEVELS });
    });

    expect(probe()?.vp).toBe(true);
    expect(probe()?.vpBins).toEqual([]);
  });

  it('a no-history connect leaves every overlay ring empty (behaves exactly as today)', async () => {
    const { ds } = makeDataSource(); // no series staged → every domain returns empty
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });
    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    // let the fan-out settle
    await act(async () => {
      await Promise.resolve();
    });
    const p = probe();
    expect(p?.largeTrades).toBe(0);
    expect(p?.absorption).toBe(0);
    expect(p?.sweeps).toBe(0);
    expect(p?.markers).toBe(0);
    expect(p?.reactions).toBe(0);
    expect(p?.keyLevels).toBe(0);
    expect(p?.vp).toBe(false);
  });
});

/**
 * #144 — the LARGE TRADES gear's MIN PRINT SIZE filters a volume the backend already
 * floored at `threshold_contracts`, so the gear has to know that floor to flag a value
 * that can exclude nothing. Every mark carries the threshold it cleared
 * (`serializers.py:641` / `history_api.py:310`), so the floor is read off the wire —
 * the only source that stays right when the config moves.
 */
describe('overlay hydrate — the large-trade floor reaches the gear (#144)', () => {
  const floorOf = (product: ProductId) => useOverlayFloorsStore.getState().byProduct[product]?.largeTrades;

  it('hydrate publishes the threshold the historical marks cleared', async () => {
    const { ds, setSeries } = makeDataSource();
    stageOneEach(setSeries, T0 + 600); // stages large_trades with threshold: 20
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    expect(floorOf('gc')).toBeUndefined(); // nothing claimed before any data arrives
    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    await waitFor(() => expect(probe()?.largeTrades).toBe(1));
    expect(floorOf('gc')).toBe(20);
  });

  it('a live frame publishes its threshold, and a config move overwrites the old floor', async () => {
    const { ds, setSeries, emit } = makeDataSource();
    stageOneEach(setSeries, T0 + 600); // threshold: 20
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });
    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    await waitFor(() => expect(floorOf('gc')).toBe(20));

    // A retune deploys (#145 may do exactly this) and the next mark carries the new floor.
    act(() => {
      emit('gc', 'LARGE_TRADE', {
        eventType: 'LARGE_TRADE', ts: T0 + 700, price: 2651, volume: 90, side: 'BUY', threshold: 25, trade_id: 'LT-NEW',
      });
    });
    expect(floorOf('gc')).toBe(25);
  });

  it('claims no floor from a mark that carries no threshold', async () => {
    const { ds, setSeries, emit } = makeDataSource();
    setSeries('large_trades', []); // hydrate contributes nothing
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });
    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    act(() => {
      emit('gc', 'LARGE_TRADE', {
        eventType: 'LARGE_TRADE', ts: T0 + 700, price: 2651, volume: 90, side: 'BUY', trade_id: 'LT-NOTHR',
      });
    });
    expect(probe()?.largeTrades).toBe(1); // the mark itself still renders
    expect(floorOf('gc')).toBeUndefined(); // ...but no floor is invented for it
  });
});

/**
 * #144, COB half — the same defect one gear over. MIN BLOCK SIZE filters a size the
 * backend already floored at `block_min_size` (`cob.py:108`), and on ES that floor is
 * 2000, so every plausible small value a user types excludes nothing.
 *
 * The gate is per-SNAPSHOT rather than per-element — one config value filters every block
 * on the frame — so it rides the frame itself (`serializers.py serialize_cob_snapshot`),
 * which is why the observation hangs off the COB_SNAPSHOT handler and not off a parsed
 * block. COB has no history domain, so live frames are the only source.
 */
describe('overlay live — the COB block floor reaches the gear (#144)', () => {
  const floorOf = (product: ProductId) => useOverlayFloorsStore.getState().byProduct[product]?.cobBlock;

  /** A real-shaped COB_SNAPSHOT frame (worker-coerced, as `subscribe` sees it). */
  const cobFrame = (extra: Row): Row => ({
    eventType: 'COB_SNAPSHOT',
    ts: T0 + 700,
    instrument: 'GCQ6',
    mid: 2650,
    bins: [{ price: 2650, bid: 40, ask: 38 }],
    blocks: [{ price: 2651, size: 640, side: 'BID', age_s: 12 }],
    balance: { bid_pct: 0.5, near_bid_pct: 0.5 },
    regime: { state: 'RANGE', confidence: 0.6 },
    ...extra,
  });

  async function mounted(ds: DataSource) {
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });
    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
  }

  it('a live frame publishes the floor its blocks cleared', async () => {
    const { ds, emit } = makeDataSource();
    await mounted(ds);

    expect(floorOf('gc')).toBeUndefined(); // nothing claimed before any frame arrives
    act(() => {
      emit('gc', 'COB_SNAPSHOT', cobFrame({ block_min_size: 20 }));
    });
    expect(floorOf('gc')).toBe(20);
  });

  it('claims no floor from a frame that carries none, but still renders its blocks', async () => {
    const { ds, emit } = makeDataSource();
    await mounted(ds);

    // A pre-#144 backend: `blocks` present, no `block_min_size`. The distinction matters —
    // "frame ignored" and "floor withheld" are different failures and the block count
    // separates them, so this cannot pass by the handler simply dropping the frame.
    act(() => {
      emit('gc', 'COB_SNAPSHOT', cobFrame({}));
    });
    expect(probe()?.cobBlocks).toBe(1);
    expect(floorOf('gc')).toBeUndefined();
  });

  it('a retune overwrites the old floor', async () => {
    const { ds, emit } = makeDataSource();
    await mounted(ds);
    act(() => {
      emit('gc', 'COB_SNAPSHOT', cobFrame({ block_min_size: 20 }));
    });
    expect(floorOf('gc')).toBe(20);

    // #145 leg 3 is a live proposal to move exactly this value; the newest frame wins.
    act(() => {
      emit('gc', 'COB_SNAPSHOT', cobFrame({ ts: T0 + 800, block_min_size: 45 }));
    });
    expect(floorOf('gc')).toBe(45);
  });
});

/**
 * D383 — the raw tape at a drawing floor BELOW the alert gate. The framing the whole task
 * turns on: one number gated a phone alert and a chart mark, and only the phone was ever
 * calibrated. `threshold_contracts` is unchanged and stays the alert gate; this is a
 * second ring, fetched on its own domain, and composed for drawing by `partitionMarks`.
 *
 * The MIN PRINT SIZE gear is what drives it, and its default of 0 is the OFF sentinel, so
 * every arm here that leaves the gear alone is also pinning that the pre-D383 chart is
 * unchanged.
 */
describe('overlay hydrate — the raw tape below the alert gate (D383)', () => {
  const setFloor = (v: number) =>
    useOverlaySettingsStore.getState().setGear('gc', 'largeTradesGear', { minPrintSize: v });

  afterEach(() => {
    setFloor(OVERLAY_DEFAULTS.largeTradesGear.minPrintSize);
  });

  /** Raw tape rows, ISO cursors, no `threshold` — the six wire keys and no more. */
  function stageTape(setSeries: (d: string, r: Row[]) => void, at: number, volumes: number[]) {
    setSeries(
      'trades',
      volumes.map((volume, i) => ({
        ts: ISO(at + i),
        instrument: 'GCQ6',
        price: 2650 + i,
        volume,
        side: i % 2 === 0 ? 'BUY' : 'SELL',
        trade_id: `GCQ6:${at + i}:${i}`,
      })),
    );
  }

  async function mounted(ds: DataSource) {
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });
    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    return controller;
  }

  it('sends the gear as params.min_volume and merges the reply into its own ring', async () => {
    const { ds, setSeries, historyCalls } = makeDataSource();
    stageOneEach(setSeries, T0 + 600);
    stageTape(setSeries, T0 + 610, [6, 12, 40]);
    setFloor(5);
    await mounted(ds);

    await waitFor(() => expect(probe()?.trades).toBe(3));
    const call = historyCalls.find((c) => c.domain === 'trades');
    // Not just "a trades request happened": the mock REJECTS one without `min_volume`,
    // exactly as the backend does, so three rows in the ring already proves it was sent.
    // Asserting the value as well is what pins it to the gear rather than to a constant.
    expect(call?.minVolume).toBe(5);
    expect(probe()?.largeTrades).toBe(1); // the alert ring is untouched by any of this
  });

  it('asks for no tape at all while the gear is 0, so the default chart is unchanged', async () => {
    const { ds, setSeries, historyCalls } = makeDataSource();
    stageOneEach(setSeries, T0 + 600);
    stageTape(setSeries, T0 + 610, [6, 12]);
    await mounted(ds);

    await waitFor(() => expect(probe()?.largeTrades).toBe(1));
    // 0 is the OFF sentinel and the backend REJECTS it (`min_volume_required`), so the
    // domain has to be skipped outright. Sending 0 would turn every hydrate on a fresh
    // profile into a rejected request.
    expect(historyCalls.some((c) => c.domain === 'trades')).toBe(false);
    expect(probe()?.trades).toBe(0);
  });

  it('fetches the tape as soon as the gear is raised, without waiting for the next bar load', async () => {
    const { ds, setSeries, historyCalls } = makeDataSource();
    stageOneEach(setSeries, T0 + 600);
    stageTape(setSeries, T0 + 610, [6, 12]);
    await mounted(ds);
    await waitFor(() => expect(probe()?.largeTrades).toBe(1));
    expect(historyCalls.some((c) => c.domain === 'trades')).toBe(false);

    // The hydrate otherwise runs only on a bar load or a reconnect. In the Asian session,
    // which is the session this task exists for, prints are sparse enough that waiting for
    // either would read as the gear doing nothing.
    await act(async () => {
      setFloor(5);
    });
    await waitFor(() => expect(probe()?.trades).toBe(2));
  });

  it('coerces a live TRADE frame ISO timestamp to epoch seconds', async () => {
    const { ds, emit } = makeDataSource();
    setFloor(5);
    await mounted(ds);

    // `exchange_timestamp` is an ISO STRING on the wire and is NOT in the worker's
    // EPOCH_FIELDS, unlike `ts` on LARGE_TRADE. Reading it with `finiteNumber` would give
    // null and land the row at ts 0, which the count alone cannot see.
    act(() => {
      emit('gc', 'TRADE', {
        eventType: 'TRADE',
        instrument: 'GCQ6',
        exchange_timestamp: ISO(T0 + 900),
        price: 2651,
        volume: 8,
        side: 'SELL',
        trade_id: 'GCQ6:900:7',
      });
    });
    expect(probe()?.trades).toBe(1);
    expect(probe()?.tradesNewestTs).toBe(T0 + 900);
  });

  it('drops a live print under the gear, so the live floor equals the fetched one', async () => {
    const { ds, emit } = makeDataSource();
    setFloor(10);
    await mounted(ds);

    // The server floors the hydrate at `min_volume`; nothing floors the live stream but
    // this. Without it the ring holds every tick of the tape and the 250 cap evicts the
    // window in seconds.
    act(() => {
      emit('gc', 'TRADE', {
        eventType: 'TRADE', instrument: 'GCQ6', exchange_timestamp: ISO(T0 + 900),
        price: 2651, volume: 9, side: 'BUY', trade_id: 'GCQ6:900:1',
      });
      emit('gc', 'TRADE', {
        eventType: 'TRADE', instrument: 'GCQ6', exchange_timestamp: ISO(T0 + 901),
        price: 2652, volume: 10, side: 'BUY', trade_id: 'GCQ6:901:1',
      });
    });
    expect(probe()?.trades).toBe(1);
    expect(probe()?.tradesNewestTs).toBe(T0 + 901);
  });

  it('claims no backend floor from the tape ring', async () => {
    const { ds, setSeries } = makeDataSource();
    stageTape(setSeries, T0 + 610, [6, 12]);
    setFloor(5);
    await mounted(ds);

    await waitFor(() => expect(probe()?.trades).toBe(2));
    // The floor published to the gear is the ALERT gate, read off `large_trades.threshold`.
    // A tape row carries no threshold and parses to Infinity, so a partition that observed
    // the tape ring would either invent a floor or poison the one already observed.
    expect(useOverlayFloorsStore.getState().byProduct.gc?.largeTrades).toBeUndefined();
  });

  it('anchors a live ABSORPTION frame on its ISO `last_trade_time` (D456)', async () => {
    const { ds, emit } = makeDataSource();
    await mounted(ds);

    // The live path has the same blind spot the tape ring has: `last_trade_time` is not in
    // the worker's EPOCH_FIELDS, so `finiteNumber` reads it as null and the square silently
    // keeps the detector stamp. Live and hydrate would then agree by both being wrong.
    act(() => {
      emit('gc', 'ABSORPTION', {
        eventType: 'ABSORPTION',
        timestamp: T0 + 1200,
        last_trade_time: ISO(T0 + 900),
        price_level: 2650,
        volume: 500,
        side: 'SELL',
      });
    });
    expect(probe()?.absorption).toBe(1);
    expect(probe()?.absorptionNewestTs).toBe(T0 + 900);
  });

  it('clears the tape ring on a product switch', async () => {
    const { ds, setSeries } = makeDataSource();
    stageOneEach(setSeries, T0 + 600);
    stageTape(setSeries, T0 + 610, [6, 12]);
    setFloor(5);
    const controller = makeController();
    const { rerender } = renderHook(({ p }: { p: ProductId }) => useOverlayData(controller, p, FACTS), {
      wrapper: wrapper(ds),
      initialProps: { p: 'gc' as ProductId },
    });
    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    await waitFor(() => expect(probe()?.trades).toBe(2));

    // Same reason as every other ring: each row belongs to the tape that just stopped
    // being front month.
    act(() => {
      controller.resetForProduct();
    });
    rerender({ p: 'nq' });
    await waitFor(() => expect(probe()?.trades).toBe(0));
  });
});

// The probe enumerates OverlayLiveData for the headless gate, so a field that reaches the
// draw pass and not the probe is invisible to it. `news` joined the struct with the axis
// mark; this is what keeps the two in step.
describe('overlay live - the news snapshot reaches the DEV probe', () => {
  it('counts both kinds of news row', () => {
    const { ds, emit } = makeDataSource();
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    act(() => {
      emit('gc', 'NEWS_STATE', {
        eventType: 'NEWS_STATE',
        events: [{ key: 'usd-cpi-2024-01-01', ts: T0, name: 'CPI m/m', country: 'USD' }],
        headlines: [{ key: 'hl-1', ts: T0 + 60, title: 'Tape headline' }],
      });
    });

    expect(probe()?.news).toBe(2);
  });
});

// A busy ES session stores over 1,000 alerts (1,118 on 2026-09-30) and the chart kept the
// newest 250, so its large trades stopped a few hours back from the live edge.
describe('overlay hydrate — large trades cover the whole loaded window', () => {
  const alertRow = (i: number): Row => ({
    ts: ISO(T0 + i * 5),
    instrument: 'ESZ6',
    price: 7700 + (i % 40),
    volume: 30,
    side: 'BUY',
    threshold: 25,
    trade_id: `LT${i}`,
  });
  const alerts = (count: number) => Array.from({ length: count }, (_, i) => alertRow(i));

  it('holds every alert in the window across history and live', async () => {
    const { ds, setSeries, emit } = makeDataSource();
    setSeries('large_trades', alerts(700));
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    await waitFor(() =>
      expect(probe()?.largeTrades, 'large trades held after hydrating a 700-alert window').toBe(700),
    );

    act(() => {
      for (let i = 0; i < 10; i++) {
        emit('gc', 'LARGE_TRADE', {
          eventType: 'LARGE_TRADE',
          ts: T0 + 3500 + i,
          price: 7700,
          volume: 30,
          side: 'SELL',
          threshold: 25,
          trade_id: `LIVE${i}`,
        });
      }
    });
    expect(probe()?.largeTrades, 'large trades held after 10 live alerts on top of 700').toBe(710);
  });

  it('a reconnect re-reads the window and adds only the alert it missed', async () => {
    const { ds, setSeries } = makeDataSource();
    setSeries('large_trades', alerts(700));
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    await waitFor(() =>
      expect(probe()?.largeTrades, 'large trades held after hydrating a 700-alert window').toBe(700),
    );

    // One alert printed while the socket was down; the reconnect hydrate has to bring it.
    setSeries('large_trades', alerts(701));
    act(() => reconnect('gc'));
    await waitFor(() =>
      expect(probe()?.largeTrades, 'large trades held after a reconnect over a 701-alert window').toBe(701),
    );
  });

  it('reads no alert older than the loaded window, however many pages it takes', async () => {
    const { ds, setSeries } = makeDataSource();
    // 100 alerts sit before the first loaded bar, and the window's own 700 need two pages.
    setSeries('large_trades', Array.from({ length: 800 }, (_, i) => alertRow(i - 100)));
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    await waitFor(() =>
      expect(probe()?.largeTrades, 'large trades held from a window with 100 older alerts before it').toBe(700),
    );
  });
});
