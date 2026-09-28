import { afterAll, beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { act, fireEvent, render, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes, useLocation } from 'react-router';
import { ToastProvider } from '../../components/Toast';
import { DataSourceContext } from '../../app/dataSourceContext';
import type { DataSource } from '../../services/datasource/DataSource';
import { ProductContext, type ProductContextValue } from '../../products/productContext';
import { tradingDayStartEpoch } from '../../products/tradingDay';
import { fmtClockUtc } from '../../lib/clock';
import { MOCK_PRODUCT_FACTS } from '../../services/mock/fixtures/events';
import { migrateEventFilters, useEventFiltersStore } from '../../store/eventFilters';
import { createFakeDataSource } from '../../test/shellHarness';
import { setVirtualViewport, restoreVirtualViewport } from '../../test/virtualViewport';
import { TapePage } from './TapePage';

// jsdom reports 0 for offsetHeight/offsetWidth; give react-virtual a viewport.
beforeAll(setVirtualViewport);
afterAll(restoreVirtualViewport);

// The filter row is backed by a PERSISTED store now (B10/B11), so it deliberately
// outlives an unmount — the chip-toggle test would otherwise leave ABSORB switched
// off for every test after it, and each one asserts on an absorption row.
beforeEach(() => useEventFiltersStore.setState(migrateEventFilters(undefined) as never));

function LocationProbe() {
  const l = useLocation();
  return <div data-testid="loc">{l.pathname + l.search}</div>;
}

function renderTape(ds: DataSource) {
  const value: ProductContextValue = {
    active: 'gc',
    section: 'orderflow',
    facts: { gc: MOCK_PRODUCT_FACTS.gc },
    closes: {},
  };
  return render(
    <MemoryRouter initialEntries={['/gc/orderflow']}>
      <ToastProvider>
        <DataSourceContext.Provider value={ds}>
          <ProductContext.Provider value={value}>
            <Routes>
              <Route path="/:product/orderflow" element={<TapePage />} />
              <Route path="/:product/chart" element={<LocationProbe />} />
            </Routes>
          </ProductContext.Provider>
        </DataSourceContext.Provider>
      </ToastProvider>
    </MemoryRouter>,
  );
}

function absorption(ts: number) {
  return {
    eventType: 'ABSORPTION',
    timestamp: ts,
    price_level: 2650.5,
    volume: 900,
    side: 'BUY',
    price_impact: 1.2,
  };
}

/** Each row's identifying cells, newest-first. The merge, dedup and mode tests below
 *  need to say WHICH rows are on screen; they used to do it by matching the row's
 *  rendered sentence, which the column split broke up on purpose. */
function rowIds(container: HTMLElement): string[] {
  return [...container.querySelectorAll('.tp-row')].map((r) =>
    ['.tp-side', '.tp-px', '.tp-size'].map((sel) => r.querySelector(sel)?.textContent ?? '').join('/'),
  );
}

const LIVE_ROW = 'BUY/2650.5/900'; // `absorption()`
const HIST_ROW = 'SELL/2600.5/500'; // `absorptionRow()`

/** Live/history fixtures are stamped INSIDE the current trading day. The page treats a
 *  tape whose newest event predates that boundary as the WS replay ring serving a
 *  fossil (GC, 2026-07-26), so 1970-epoch fixtures would exercise that path instead of
 *  the live one they are written for. */
const T0 = tradingDayStartEpoch() + 60;

describe('TapePage — live tape + filter + locate', () => {
  it('renders a live event row across its own columns', () => {
    const ds = createFakeDataSource();
    const { container } = renderTape(ds);
    act(() => ds.emit('gc', 'ABSORPTION', absorption(T0 + 1000)));
    const row = container.querySelector('.tp-row');
    expect(row).not.toBeNull();
    // Cell by cell rather than on the row's rendered sentence. A textContent
    // match passes just as well with every value back in one string, which is
    // the thing this page was changed to stop doing.
    expect(row?.querySelector('.tp-badge')?.textContent).toBe('ABSORB');
    expect(row?.querySelector('.tp-side')?.textContent).toBe('BUY');
    expect(row?.querySelector('.tp-px')?.textContent).toBe('2650.5');
    expect(row?.querySelector('.tp-size')?.textContent).toBe('900');
    expect(row?.querySelector('.tp-detail')?.textContent).toBe('impact 1.20');
  });

  it('type chip toggles the row off', () => {
    const ds = createFakeDataSource();
    const { container } = renderTape(ds);
    act(() => ds.emit('gc', 'ABSORPTION', absorption(T0 + 1000)));
    expect(container.querySelector('.tp-row')).not.toBeNull();

    // click the ABSORB filter chip (inside .tp-types, not the row badge)
    const chip = [...container.querySelectorAll('.tp-types .chip')].find(
      (el) => el.textContent === 'ABSORB',
    ) as HTMLButtonElement;
    act(() => {
      fireEvent.click(chip);
    });
    expect(container.querySelector('.tp-row')).toBeNull();
  });

  it('Locate navigates to /{product}/chart?t=<ts>', () => {
    const ds = createFakeDataSource();
    const { container, getByTestId } = renderTape(ds);
    act(() => ds.emit('gc', 'ABSORPTION', absorption(T0 + 1000)));
    const locate = container.querySelector('.tp-locate') as HTMLButtonElement;
    act(() => {
      fireEvent.click(locate);
    });
    expect(getByTestId('loc').textContent).toBe(`/gc/chart?t=${T0 + 1000}`);
  });

  it('shows the ORDERFLOW strip title + stat-tile labels', () => {
    const ds = createFakeDataSource();
    const { container } = renderTape(ds);
    expect(container.textContent).toContain('ORDERFLOW');
    expect(container.textContent).toContain('HELD / BROKEN');
    expect(container.textContent).toContain('FT FIRE RATE');
    expect(container.textContent).toContain('EVENTS / SESSION');
  });

  // Fix 3 (MINOR): a RANGE get_history error must read distinctly from an empty range.
  it('RANGE query error surfaces a distinct error state (not an empty range)', async () => {
    const ds: DataSource = {
      subscribe: () => () => {},
      request: ((_p: unknown, action: string) =>
        action === 'get_history'
          ? Promise.reject(new Error('rpc timeout'))
          : Promise.resolve({})) as DataSource['request'],
      replaceTopics: (_p, topics) => Promise.resolve(topics),
      connectionState: () => ({ state: 'connected', since: 0, topics: [], lastError: null }),
      destroy: () => {},
    };
    const { container } = renderTape(ds);
    // enter RANGE mode via the 1D preset (LIVE hides the error; RANGE must show it)
    const oneDay = [...container.querySelectorAll('.rangepicker button')].find(
      (b) => b.textContent === '1D',
    ) as HTMLButtonElement;
    await act(async () => {
      fireEvent.click(oneDay);
    });
    await waitFor(() => expect(container.textContent).toContain('range query failed'));
    expect(container.textContent).not.toContain('no rows in range');
  });
});

describe('TapePage — LIVE cold-start history merge (round-3 FIX 4c)', () => {
  function absorptionRow(ts: number, o: Record<string, unknown> = {}) {
    return { timestamp: ts, price_level: 2600.5, volume: 500, side: 'SELL', price_impact: 0.5, ...o };
  }

  it('LIVE body includes current-day history rows older than the first live event', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('absorption', { rows: [absorptionRow(T0 + 1000)] });
    const { container } = renderTape(ds);
    act(() => ds.emit('gc', 'ABSORPTION', absorption(T0 + 2000)));

    // the older-than-oldest-live persisted row merges into the LIVE body
    await waitFor(() => expect(rowIds(container)).toContain(HIST_ROW));
    // newest-first: the live event is T0+2000, the persisted row T0+1000
    expect(rowIds(container)).toEqual([LIVE_ROW, HIST_ROW]);
  });

  it('no duplicate rows at the live/history boundary', async () => {
    const ds = createFakeDataSource();
    // the persisted twin sits at the SAME ts as the oldest live event, plus an older row
    ds.setHistoryReply('absorption', {
      rows: [
        absorptionRow(T0 + 2000, { price_level: 2650.5, volume: 900, side: 'BUY', price_impact: 1.2 }),
        absorptionRow(T0 + 1000),
      ],
    });
    const { container } = renderTape(ds);
    act(() => ds.emit('gc', 'ABSORPTION', absorption(T0 + 2000)));

    await waitFor(() => expect(rowIds(container)).toContain(HIST_ROW));
    // the ts==oldestLive history twin renders the same cells as the live row, so a
    // failed time-partition would show it twice rather than differently.
    const rows = rowIds(container);
    expect(rows).toHaveLength(2);
    expect(rows.filter((r) => r === LIVE_ROW)).toHaveLength(1);
  });

  it('empty current-day history leaves the LIVE body live-only', async () => {
    const ds = createFakeDataSource();
    const { container } = renderTape(ds); // no history replies → pager resolves empty
    act(() => ds.emit('gc', 'ABSORPTION', absorption(T0 + 2000)));

    await waitFor(() => expect(rowIds(container)).toEqual([LIVE_ROW]));
  });

  it('RANGE body unchanged — history-only, live events do not merge', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('absorption', { rows: [absorptionRow(T0 + 1000)] });
    const { container } = renderTape(ds);
    // enter RANGE mode via the 1D preset
    const oneDay = [...container.querySelectorAll('.rangepicker button')].find(
      (b) => b.textContent === '1D',
    ) as HTMLButtonElement;
    await act(async () => {
      fireEvent.click(oneDay);
    });
    await waitFor(() => expect(rowIds(container)).toEqual([HIST_ROW]));

    // a live event must NOT merge into the RANGE body
    act(() => ds.emit('gc', 'ABSORPTION', absorption(T0 + 9000)));
    expect(rowIds(container)).toEqual([HIST_ROW]);
  });
});

// Operator item 7 (2026-07-26): the Events page read "no events" on all three products
// over a weekend while the six tape domains held a full Friday. The LIVE window is
// "today since 21:00 UTC" — on a Sunday afternoon that is SATURDAY 21:00, one boundary
// ABOVE Friday's session.
describe('TapePage — closed-market fallback to the last session with data', () => {
  const DAY_S = 86_400;
  const TODAY = tradingDayStartEpoch();
  const FRIDAY = TODAY - 2 * DAY_S; // the weekend gap: two boundaries back

  /** A DataSource that HONOURS `since`/`before`, because a wider `since` is the whole
   *  mechanism under test — the shared fake replies the same rows to every window. */
  function sinceAwareDs(tss: number[]): DataSource {
    const rows = tss
      .slice()
      .sort((a, b) => a - b) // backend order: ascending, so `rawRows[0]` is the page's oldest
      .map((ts) => ({ timestamp: ts, price_level: 2650.5, volume: 900, side: 'BUY', price_impact: 1.2 }));
    return {
      subscribe: () => () => {},
      request: ((_p: unknown, action: string, params?: Record<string, unknown>) => {
        if (action !== 'get_history' || params?.domain !== 'absorption') return Promise.resolve({});
        const since = Number(params?.since ?? 0);
        const before = Number(params?.before ?? Number.MAX_SAFE_INTEGER);
        return Promise.resolve({ rows: rows.filter((r) => r.timestamp >= since && r.timestamp < before) });
      }) as DataSource['request'],
      replaceTopics: (_p, topics) => Promise.resolve(topics),
      connectionState: () => ({ state: 'connected', since: 0, topics: [], lastError: null }),
      destroy: () => {},
    };
  }

  it('widens past an empty trading day and renders the last session that has rows', async () => {
    const { container } = renderTape(sinceAwareDs([FRIDAY + 3600]));
    await waitFor(() => expect(rowIds(container)).toEqual([LIVE_ROW]));
    expect(container.textContent).not.toContain('no events in the last 7 days');
  });

  it('stamps the strip AS OF the last event so the tape is never read as today', async () => {
    const { container } = renderTape(sinceAwareDs([FRIDAY + 3600]));
    await waitFor(() => expect(container.textContent).toContain('AS OF'));
    expect(container.textContent).toContain(fmtClockUtc(FRIDAY + 3600));
  });

  it('shows ONE session — rows from older sessions inside the lookback are trimmed', async () => {
    const { container } = renderTape(sinceAwareDs([FRIDAY + 3600, FRIDAY - DAY_S + 3600]));
    await waitFor(() => expect(container.querySelectorAll('.tp-row')).toHaveLength(1));
  });

  it('says how far the bounded search looked when it comes back dry', async () => {
    const { container } = renderTape(sinceAwareDs([TODAY - 30 * DAY_S]));
    await waitFor(() => expect(container.textContent).toContain('no events in the last 7 days'));
    expect(container.querySelectorAll('.tp-row')).toHaveLength(0);
  });

  it('never engages while the current trading day has rows of its own', async () => {
    const { container } = renderTape(sinceAwareDs([TODAY + 60, FRIDAY + 3600]));
    await waitFor(() => expect(container.querySelectorAll('.tp-row')).toHaveLength(1));
    // today's row won, and no AS OF stamp: the tape IS now.
    expect(container.textContent).not.toContain('AS OF');
  });

  it('a live event drops the fallback straight back to today', async () => {
    const ds = createFakeDataSource();
    const { container } = renderTape(ds); // no history replies → today's window is empty
    await waitFor(() => expect(container.textContent).toContain('no events in the last 7 days'));
    act(() => ds.emit('gc', 'ABSORPTION', absorption(TODAY + 120)));
    await waitFor(() => expect(container.textContent).not.toContain('no events in the last 7 days'));
    expect(container.querySelectorAll('.tp-row')).toHaveLength(1);
  });

  it('a week-old replay ring does not count as live and does not block the fallback', async () => {
    // GC measured 2026-07-26: the WS ring still served the 2026-07-19 state file, so 40
    // liquidity markers arrived as "live" events and pinned the tape to a fossil.
    const ds = createFakeDataSource();
    const fossilTs = TODAY - 7 * DAY_S;
    const { container } = renderTape(ds);
    act(() => ds.emit('gc', 'ABSORPTION', absorption(fossilTs)));
    await waitFor(() => expect(container.textContent).toContain('no events in the last 7 days'));
    expect(container.querySelectorAll('.tp-row')).toHaveLength(0); // the fossil is not shown as now
  });

  it('leaves RANGE mode alone — the picker window is explicit, never widened', async () => {
    // Six days back: inside the 7-day fallback, and beyond any 1D window. 1D is one TRADING
    // day, so on a weekend or a Monday it reaches the Friday session and FRIDAY would be in it.
    const { container } = renderTape(sinceAwareDs([TODAY - 6 * DAY_S + 3600]));
    await waitFor(() => expect(container.querySelectorAll('.tp-row')).toHaveLength(1));
    const oneDay = [...container.querySelectorAll('.rangepicker button')].find(
      (b) => b.textContent === '1D',
    ) as HTMLButtonElement;
    await act(async () => {
      fireEvent.click(oneDay);
    });
    // 1D cannot reach six days back → an honest empty range, not a silent widen
    await waitFor(() => expect(container.querySelectorAll('.tp-row')).toHaveLength(0));
    expect(container.textContent).not.toContain('AS OF');
  });
});
