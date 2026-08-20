/**
 * SESSION CVD history — the prior-sessions list's data (operator design ruling, 2026-07-28).
 *
 * The pins here are the two ways a session's number can silently become another session's
 * number: reading the wrong side of a boundary, and accepting a row that sits outside the
 * window entirely. Both produce a plausible integer on a plausible line, which is exactly the
 * failure a green render test would not notice.
 */

import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { ReactNode } from 'react';
import { act, renderHook } from '@testing-library/react';
import { DataSourceContext } from '../../app/dataSourceContext';
import { createFakeDataSource, type FakeDataSource, type ReplyFn } from '../../test/shellHarness';
import type { SessionSpec } from '../../types/hello';
import {
  barPct,
  barScale,
  dayWindows,
  priorWindows,
  sessionDelta,
  sessionVolume,
  useSessionCvdHistory,
  windowMinutes,
} from './sessionCvdHistory';

const SESSIONS: readonly SessionSpec[] = [
  { name: 'SYDNEY', start_utc: '21:00', end_utc: '00:00' },
  { name: 'ASIA', start_utc: '00:00', end_utc: '07:00' },
  { name: 'LONDON', start_utc: '07:00', end_utc: '13:00' },
  { name: 'NEW_YORK', start_utc: '13:00', end_utc: '21:00' },
];

const DAY = 86_400;
// now = 2026-07-28T14:06Z, inside NEW_YORK. The trading day started Mon 2026-07-27T21:00Z.
const NOW_ISO = '2026-07-28T14:06:00Z';
const DAY_START = Math.floor(Date.UTC(2026, 6, 27, 21, 0, 0) / 1000);
const H = 3600;

function wrapper(ds: FakeDataSource) {
  return ({ children }: { children: ReactNode }) => (
    <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>
  );
}

/** The load is a chain of awaited requests; flush enough microtasks to drain all of them. */
async function settle() {
  await act(async () => {
    for (let i = 0; i < 300; i += 1) await Promise.resolve();
  });
}

function num(v: unknown): number {
  return typeof v === 'number' ? v : Number.NaN;
}

/** `session_cvd` stub: one row per cursor, stamped just inside the window it closes. */
function closesAt(byCursor: Record<number, number>) {
  return (params: Record<string, unknown> | undefined) => {
    const before = num(params?.before);
    const cvd = byCursor[before];
    if (cvd === undefined) return { rows: [] };
    return { rows: [{ timestamp: before - 10, window_cvd: cvd }] };
  };
}

/**
 * One bar per minute of the trading day, `open` = `close` = minutes since the day start. A
 * session's Δ is then exactly (last minute − first minute) of its own slice, so a Δ that
 * borrowed a neighbouring session's bars would not land on the expected integer.
 *
 * `m` is the minute the bar COVERS and the row carries `m`, because migration 0037 re-based
 * the stored rows onto the opening edge. Every assertion below is written on the minute
 * indices, so none of them move with the stamp:
 * `docs/chart-marker-bar-axis-diagnosis-2026-08-20.md`.
 */
function dayBarsStub(params: Record<string, unknown> | undefined) {
  const before = num(params?.before);
  const limit = num(params?.limit);
  const bars: { time: number; open: number; close: number }[] = [];
  for (let m = 0; m < 1440; m += 1) {
    const time = DAY_START + m * 60;
    if (time >= before) break;
    bars.push({ time, open: m, close: m });
  }
  return { bars: bars.slice(-limit) };
}

describe('sessionCvdHistory — window arithmetic', () => {
  it('the trading day is its four sessions in start order, each ending at the next start', () => {
    const wins = dayWindows(SESSIONS, DAY_START);
    expect(wins.map((w) => w.name)).toEqual(['SYDNEY', 'ASIA', 'LONDON', 'NEW_YORK']);
    expect(wins.map((w) => w.startS - DAY_START)).toEqual([0, 3 * H, 10 * H, 16 * H]);
    // Every end IS the next start, and the last wraps onto the next trading-day boundary —
    // the property the close read depends on: "strictly before the end" is "this session's
    // last row" only if the end is where the backend resets.
    expect(wins.map((w) => w.endS)).toEqual([
      wins[1].startS,
      wins[2].startS,
      wins[3].startS,
      DAY_START + DAY,
    ]);
    expect(wins.map(windowMinutes)).toEqual([180, 420, 360, 480]);
  });

  it('prior instances step whole trading days, newest first', () => {
    const wins = priorWindows(SESSIONS[3], DAY_START, 3);
    expect(wins.map((w) => w.startS)).toEqual([
      DAY_START - DAY + 16 * H,
      DAY_START - 2 * DAY + 16 * H,
      DAY_START - 3 * DAY + 16 * H,
    ]);
  });
});

describe('sessionCvdHistory — bar-derived Δ', () => {
  const win = { name: 'ASIA', startS: 1000, endS: 2000 };
  const bars = (from: number, to: number, base = 0, vol: number | null = 10) =>
    Array.from({ length: Math.floor((to - from) / 60) }, (_, i) => ({
      time: from + i * 60,
      open: base + i,
      close: base + i,
      volume: vol,
    }));

  it('bars outside the window are not part of the window\'s move', () => {
    // `get_bars` is COUNT-based: a feed gap makes it reach further back than asked, so the
    // page can carry a neighbouring session. Differencing the page instead of the slice
    // would report a move that spans a boundary the session never crossed — here, −85.
    const page = [...bars(0, 1000, 100), ...bars(1000, 2000)];
    expect(sessionDelta(page, win, 16)).toBe(15); // the in-window slice: 16 bars, 0..15
  });

  it('a window covered by a handful of bars gets no Δ at all, rather than a wrong one', () => {
    const sparse = bars(1000, 1240); // 4 minutes of a 16-minute window
    expect(sessionDelta(sparse, win, 16)).toBeNull();
  });

  it('no bars, or no elapsed window, is "—" and never 0', () => {
    expect(sessionDelta([], win, 16)).toBeNull();
    expect(sessionDelta(bars(1000, 2000), win, 0)).toBeNull();
  });

  it('volume is summed from the in-window slice, not the page', () => {
    // Same count-based paging hazard as the Δ. A neighbouring session's contracts added to
    // this row would inflate the very number the CVD is meant to be read against.
    const page = [...bars(0, 1000, 100, 999), ...bars(1000, 2000, 0, 10)];
    expect(sessionVolume(page, win, 16)).toBe(160); // 16 in-window bars x 10, and no 999s
  });

  it('a window the bars do not cover has no volume rather than an understated one', () => {
    // The failure this guards is specific: 4 minutes of a 16-minute session summing to a
    // small number reads as a QUIET session, which is the one wrong answer this column
    // must not give. Null says "not measured"; a small integer would say "barely traded".
    expect(sessionVolume(bars(1000, 1240), win, 16)).toBeNull();
    expect(sessionVolume([], win, 16)).toBeNull();
    expect(sessionVolume(bars(1000, 2000), win, 0)).toBeNull();
  });

  it('one bar missing its volume voids the sum, and does not cost the row its Δ', () => {
    const page = bars(1000, 2000);
    page[5] = { ...page[5], volume: null };
    expect(sessionVolume(page, win, 16)).toBeNull();
    // The same page still yields a Δ — open/close are intact, which is why `volume` is
    // nullable on the bar rather than a parse requirement.
    expect(sessionDelta(page, win, 16)).toBe(15);
  });
});

describe('sessionCvdHistory — bar scale', () => {
  it('one scale spans both blocks, so the same number is never two lengths', () => {
    expect(barScale([-239, -4, -691, 62, -72, 155, 90, -1800])).toBe(1800);
    expect(barPct(-1800, 1800)).toBe(100);
    expect(barPct(-691, 1800)).toBeCloseTo(38.4, 1);
  });

  it('a small session still renders a sliver rather than vanishing', () => {
    // GC's retained window spans 4 to 1800: a strictly proportional bar puts the smallest at
    // 0.2% — sub-pixel — and the row would read as "no flow" instead of "little flow".
    expect(barPct(-4, 1800)).toBe(2);
  });

  it('nothing measurable → no bars at all (never a divide by zero)', () => {
    expect(barScale([null, null])).toBe(0);
    expect(barPct(500, 0)).toBe(0);
    expect(barPct(null, 1800)).toBe(0);
  });
});

describe('useSessionCvdHistory', () => {
  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date(NOW_ISO));
  });
  afterEach(() => {
    vi.useRealTimers();
  });

  const cvdCalls = (ds: FakeDataSource) =>
    ds.requests.filter((r) => r.action === 'get_history' && r.params?.domain === 'session_cvd');

  const render = (ds: FakeDataSource, killzone: string | null = 'NEW_YORK') =>
    renderHook(() => useSessionCvdHistory('gc', true, SESSIONS, killzone), { wrapper: wrapper(ds) });

  it("each row reads its OWN session's close — the cursor is the session's END", async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply(
      'session_cvd',
      closesAt({
        [DAY_START + 3 * H]: 62, // SYDNEY closes when ASIA opens
        [DAY_START + 10 * H]: -691, // ASIA closes when LONDON opens
        [DAY_START + 16 * H]: -4, // LONDON closes when NEW_YORK opens
      }),
    );
    ds.setReply('get_bars', dayBarsStub);
    const { result } = render(ds);
    await settle();

    // The shipped PRIOR SESSION stat asked `before: <this session's START>`, which answers
    // "the session before this one". A list has to ask each row about ITSELF, and the two
    // cursors differ by a whole session — asking the wrong one silently shifts every row up
    // by one line (SYDNEY's close would print against ASIA and still look like data).
    expect(cvdCalls(ds).slice(0, 3).map((r) => r.params?.before)).toEqual([
      DAY_START + 3 * H,
      DAY_START + 10 * H,
      DAY_START + 16 * H,
    ]);
    expect(result.current.today.map((r) => [r.name, r.cvd])).toEqual([
      ['SYDNEY', 62],
      ['ASIA', -691],
      ['LONDON', -4],
      ['NEW_YORK', null], // live — its CVD is the frame's killzone_cvd, not a read
    ]);
    expect(result.current.status).toBe('ready');
  });

  it('the live session is not read from history at all', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('session_cvd', closesAt({}));
    ds.setReply('get_bars', dayBarsStub);
    const { result } = render(ds);
    await settle();

    // NEW_YORK ends at DAY_START+24h, which is in the future; a `before` cursor there would
    // return the row from a second ago and print the running total as a close.
    expect(cvdCalls(ds).map((r) => r.params?.before)).not.toContain(DAY_START + DAY);
    expect(result.current.today.find((r) => r.live)?.name).toBe('NEW_YORK');
  });

  it('a row from OUTSIDE the window is not that session\'s close', async () => {
    const ds = createFakeDataSource();
    // `before` does not stop at an empty session. With the feed dark across the whole of
    // LONDON, the newest row before LONDON's end belongs to ASIA — or, over a weekend, to
    // the previous Friday. It is a real number from a real row and completely wrong here.
    // One surviving row, three days back. The stub honours `before` the way the backend does
    // (strictly-before, and it does NOT stop at an empty session) — so every cursor above the
    // row returns it, and only the client-side window check can reject it.
    const ROW_TS = DAY_START - 3 * DAY;
    ds.setHistoryReply('session_cvd', ((params) => ({
      rows: num(params?.before) > ROW_TS ? [{ timestamp: ROW_TS, window_cvd: 1234 }] : [],
    })) satisfies ReplyFn);
    ds.setReply('get_bars', dayBarsStub);
    const { result } = render(ds);
    await settle();

    expect(result.current.today.map((r) => r.cvd)).toEqual([null, null, null, null]);
    expect(result.current.prior).toHaveLength(0);
  });

  it('a close written well before the boundary is flagged PARTIAL', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('session_cvd', ((params) => {
      const before = num(params?.before);
      // LONDON's newest row lands 2h before its end — the feed died mid-session (the shape of
      // 20 Jul NEW_YORK, whose rows stop at 15:43 of a 21:00 session). Every other session
      // closes on the boundary.
      const lag = before === DAY_START + 16 * H ? 7200 : 10;
      return { rows: [{ timestamp: before - lag, window_cvd: -100 }] };
    }) satisfies ReplyFn);
    ds.setReply('get_bars', dayBarsStub);
    const { result } = render(ds);
    await settle();

    expect(result.current.today.map((r) => [r.name, r.partial])).toEqual([
      ['SYDNEY', false],
      ['ASIA', false],
      ['LONDON', true],
      ['NEW_YORK', false],
    ]);
  });

  it('Δ PTS comes from each session\'s own slice of the day', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply(
      'session_cvd',
      closesAt({ [DAY_START + 3 * H]: 1, [DAY_START + 10 * H]: 2, [DAY_START + 16 * H]: 3 }),
    );
    ds.setReply('get_bars', dayBarsStub);
    const { result } = render(ds);
    await settle();

    // Minute-indexed bars: SYDNEY holds 0..179, ASIA 180..599, LONDON 600..959, and the live
    // NEW_YORK 960..1025. One page, four disjoint slices.
    //
    // The live session reads 65 rather than the 66 this asserted before 2026-08-20, and the
    // one it lost is a minute no server ever had. 14:06:00Z is minute 1026 of the trading day
    // and it is still IN PROGRESS, so the newest bar that can exist covers minute 1025. The
    // day cursor is now `nowS` rather than `nowS + 60`, which is what stops the stub serving
    // a row for the running minute; the old 66 was measuring against an impossible fixture.
    expect(result.current.today.map((r) => r.deltaPts)).toEqual([179, 419, 359, 65]);
  });

  it('the prior walk skips days with no rows and stops at four instances', async () => {
    const ds = createFakeDataSource();
    const priorEnd = (d: number) => DAY_START - (d - 1) * DAY;
    ds.setHistoryReply(
      'session_cvd',
      closesAt({
        [DAY_START + 3 * H]: 1,
        [DAY_START + 10 * H]: 2,
        [DAY_START + 16 * H]: 3,
        [priorEnd(1)]: -72, // Mon
        [priorEnd(2)]: -1, // Sun — kept: the stub says a row exists
        // days 3 and 4 empty (the weekend), so the walk must reach further back
        [priorEnd(5)]: 155,
        [priorEnd(6)]: 90,
        [priorEnd(7)]: -1800,
      }),
    );
    ds.setReply('get_bars', dayBarsStub);
    const { result } = render(ds);
    await settle();

    expect(result.current.prior.map((r) => r.cvd)).toEqual([-72, -1, 155, 90]);
    // The walk stopped once four were found — the eighth candidate was never asked for.
    expect(cvdCalls(ds).map((r) => r.params?.before)).not.toContain(priorEnd(7));
  });

  it('no killzone frame yet → no reads and an idle list, not an empty-looking one', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('session_cvd', closesAt({}));
    const { result } = render(ds, null);
    await settle();
    expect(cvdCalls(ds)).toHaveLength(0);
    expect(result.current.status).toBe('idle');
  });

  it('a rollover re-reads — the session that was live becomes a closed row', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('session_cvd', closesAt({}));
    ds.setReply('get_bars', dayBarsStub);
    const { rerender } = renderHook(
      ({ kz }) => useSessionCvdHistory('gc', true, SESSIONS, kz),
      { wrapper: wrapper(ds), initialProps: { kz: 'LONDON' } },
    );
    await settle();
    const afterLondon = cvdCalls(ds).length;
    rerender({ kz: 'NEW_YORK' });
    await settle();

    // Standing in LONDON, LONDON is live and is not read; standing in NEW_YORK it is a
    // closed row and must be.
    expect(cvdCalls(ds).slice(0, afterLondon).map((r) => r.params?.before)).not.toContain(
      DAY_START + 16 * H,
    );
    expect(cvdCalls(ds).slice(afterLondon).map((r) => r.params?.before)).toContain(
      DAY_START + 16 * H,
    );
  });

  /**
   * The bars this card reads arrive on the WIRE's axis, and the window filters are written for
   * the chart's. `minute_bars.timestamp` is the bar's CLOSING edge, so the row stamped `startS`
   * is the record of the PREVIOUS session's last minute and the row covering this session's
   * last minute is stamped `endS`. Filtering `[startS, endS)` on the raw stamp therefore takes
   * one minute from the session before and drops this session's own final minute.
   *
   * `docs/chart-marker-bar-axis-diagnosis-2026-08-20.md`.
   */
  describe('the wire bar axis', () => {
    const barCalls = (ds: FakeDataSource) => ds.requests.filter((r) => r.action === 'get_bars');
    const NOW_S = Math.floor(Date.parse(NOW_ISO) / 1000);
    const priorEnd = (d: number) => DAY_START - (d - 1) * DAY;

    /**
     * The same trading day as `dayBarsStub`, and priced as a STEP at ASIA's boundaries rather
     * than as a ramp.
     *
     * The step is the whole point. A ramp cannot detect a uniform shift: `last − first` over a
     * linear series is the same number whichever end the window borrows a minute from, which is
     * why the existing `dayBarsStub` assertions read 419 under both axes. Everything outside
     * ASIA prices at 0 and carries 1000 lots, so a window that reaches one minute early picks
     * up both a price cliff and a volume spike.
     */
    function steppedWireBarsStub(params: Record<string, unknown> | undefined) {
      const before = num(params?.before);
      const limit = num(params?.limit);
      const bars: { time: number; open: number; close: number; volume: number }[] = [];
      for (let m = 0; m < 1440; m += 1) {
        const time = DAY_START + m * 60; // the minute this bar is the record of, and its stamp
        if (time >= before) break;
        const inAsia = m >= 180 && m < 600; // ASIA is 00:00-07:00Z = minutes 180..599
        const price = inAsia ? 100 + (m - 180) : 0;
        bars.push({ time, open: price, close: price, volume: inAsia ? 1 : 1000 });
      }
      return { bars: bars.slice(-limit) };
    }

    it("a session's Δ and volume come from its OWN minutes, not the minute before it", async () => {
      const ds = createFakeDataSource();
      ds.setHistoryReply('session_cvd', closesAt({}));
      ds.setReply('get_bars', steppedWireBarsStub);
      const { result } = render(ds);
      await settle();

      const asia = result.current.today.find((r) => r.name === 'ASIA');
      // ASIA owns minutes 180..599, priced 100..519 at one lot each. Reaching a minute early
      // instead opens at the 0 outside the session and closes a minute short: Δ 518, vol 1419.
      expect(asia?.deltaPts).toBe(419);
      expect(asia?.volume).toBe(420);
    });

    it('a prior session is paged on the STORED stamp, so its last minute is fetched at all', async () => {
      const ds = createFakeDataSource();
      ds.setHistoryReply('session_cvd', closesAt({ [priorEnd(1)]: -72 }));
      ds.setReply('get_bars', steppedWireBarsStub);
      const { result } = render(ds);
      await settle();
      expect(result.current.prior.map((r) => r.cvd)).toEqual([-72]);

      const cursors = barCalls(ds).map((r) => r.params?.before);
      // The bar covering the session's last minute is STORED at `endS - 60`, and the server
      // pages strictly before the cursor, so the cursor is `endS` itself. Asking for that bar's
      // own stamp would page it away. Written as literals, so a converter reintroduced on this
      // path cannot agree with the assertion meant to catch it.
      expect(cursors).toContain(priorEnd(1));
      expect(cursors).not.toContain(priorEnd(1) - 60);
      // The day block's cursor is a wall clock, and on this axis the newest bar that can exist
      // is stamped a minute behind it, so the clock itself reaches every complete minute. The
      // old `NOW_S + 60` was the closing-edge compensation and must not come back.
      expect(cursors).toContain(NOW_S);
      expect(cursors).not.toContain(NOW_S + 60);
    });
  });
});
