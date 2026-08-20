/**
 * SESSION CVD history — the prior-sessions list on #m-cvd (operator design ruling, 2026-07-28).
 *
 * The card printed the session in progress, the one before it, and had a card's worth of empty
 * space under them. What fills it is NOT a chronological dump of past closes: a CVD tally on its
 * own carries neither scale nor outcome. Each line is a session paired with what price did over
 * the same window — `−1.8k` sold into `+17.1 pts` is an absorption reading, and it is the pairing
 * that makes the tally worth printing at all.
 *
 * Two blocks, because the same table answers two different questions:
 *   * THIS TRADING DAY, ascending by start — where the day's flow accumulated and how each
 *     session handed to the next. Time order, because it is a sequence.
 *   * <SESSION> · LAST N, descending — the last few instances of the session you are standing
 *     in. Recency order, because it is a comparison set; same-name because the scale differs
 *     3.5x between sessions (GC 30d: SYDNEY p50 |CVD| 170 vs LONDON 588), so one shared
 *     "typical" would call every SYDNEY quiet.
 *
 * What is deliberately NOT here is a directional base rate. Over GC's retained window the
 * closing CVD agreed with the session's own price direction in 4 of 11 NEW_YORK sessions and
 * 10 of 12 LONDON ones — at that n a fair coin produces either. The rows state what each session
 * did; nothing claims what the next one will do.
 */

import { useEffect, useState } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import { BAR_WIRE_STAMP_OFFSET_S, toWireBarEpoch } from '../chart/aggregate';
import { finiteNumber, isArray, isObject } from '../../lib/guard';
import { normalizeHistoryRows } from '../../lib/historyRow';
import type { ProductId } from '../../products/registry';
import { sessionWindowEpoch, tradingDayStartEpoch } from '../../products/tradingDay';
import { runWhenConnected } from '../../services/datasource/connectionGate';
import type { DataSource } from '../../services/datasource/DataSource';
import type { SessionSpec } from '../../types/hello';

const DAY_S = 86_400;

/** Instances of the live session to SHOW. */
export const PRIOR_COUNT = 4;

/** Trading days walked back to find `PRIOR_COUNT` instances. Weekends and holidays hold no
 *  rows and cannot be predicted from the specs, so the walk is longer than the count and the
 *  empty days are dropped by their own reply rather than by a calendar. */
const PRIOR_LOOKBACK_DAYS = 8;

/**
 * How far the newest retained row may sit below a session's end before its close is reported
 * as PARTIAL. The writer emits on every DELTA event — one row every ~15s on GC, ~3.5s on
 * ES/NQ — so quarter of an hour of silence before a boundary is a feed gap, not cadence, and
 * the "close" is really the CVD as of the moment the feed died. Measured instances in the
 * retained window: 20 Jul NEW_YORK stops at 15:43 of a 21:00 session.
 */
const PARTIAL_TOLERANCE_S = 900;

/** A Δ needs most of its window's minutes. A handful of bars either side of a gap is not a
 *  session, and differencing them would print a move the session did not make. */
const BAR_COVERAGE_FLOOR = 0.5;

export interface SessionWindow {
  name: string;
  /** Epoch seconds, inclusive. */
  startS: number;
  /** Epoch seconds, EXCLUSIVE — the next session's start. */
  endS: number;
}

export interface SessionCvdRow extends SessionWindow {
  /** Stable render key (a session name occurs once per trading day). */
  key: string;
  /** Closing `window_cvd`, or null when no row inside the window was retained. */
  cvd: number | null;
  /** close − open over the same window, or null when the bars do not cover it. */
  deltaPts: number | null;
  /** Contracts traded over the same window, or null when the bars do not cover it. */
  volume: number | null;
  /** The feed went quiet well before the boundary — the close is where it died, not the close. */
  partial: boolean;
  /** The session in force. Its CVD is the live `killzone_cvd`, not a history read. */
  live: boolean;
  /** Start is still ahead — the session has not happened yet on this trading day. */
  pending: boolean;
}

/** `idle` until the first load lands — the module renders no list at all rather than an empty
 *  one. A RELOAD keeps the previous rows up: they are the same product's and only a session
 *  old, and unmounting the block on every killzone rollover would flicker the card. */
export type SessionCvdStatus = 'idle' | 'ready';

export interface SessionCvdHistory {
  today: readonly SessionCvdRow[];
  prior: readonly SessionCvdRow[];
  status: SessionCvdStatus;
}

const EMPTY_HISTORY: SessionCvdHistory = { today: [], prior: [], status: 'idle' };

/** Minutes spanned by a window. */
export function windowMinutes(win: SessionWindow): number {
  return Math.round((win.endS - win.startS) / 60);
}

/** Every session of the trading day starting `dayStartS`, ascending by start. */
export function dayWindows(
  sessions: readonly SessionSpec[],
  dayStartS: number,
): SessionWindow[] {
  const out: SessionWindow[] = [];
  for (const spec of sessions) {
    const win = sessionWindowEpoch(spec, dayStartS);
    if (win !== null) out.push({ name: spec.name, startS: win.startS, endS: win.endS });
  }
  return out.sort((a, b) => a.startS - b.startS);
}

/** The `days` most recent PRIOR instances of one session, newest first. The trading day is a
 *  flat 86400s from its 21:00 boundary, so stepping the day start steps the window exactly. */
export function priorWindows(
  spec: SessionSpec,
  dayStartS: number,
  days: number = PRIOR_LOOKBACK_DAYS,
): SessionWindow[] {
  const out: SessionWindow[] = [];
  for (let d = 1; d <= days; d += 1) {
    const win = sessionWindowEpoch(spec, dayStartS - d * DAY_S);
    if (win !== null) out.push({ name: spec.name, startS: win.startS, endS: win.endS });
  }
  return out;
}

/**
 * Bar width for one row as a percentage of the half-axis, against `scale` (the largest
 * magnitude on show). Zero and null render nothing; anything else renders at least a sliver,
 * so a small session stays visible beside a large one — that floor is a rendering minimum,
 * not a claim about the number, which is printed beside it either way.
 */
export function barPct(cvd: number | null, scale: number): number {
  if (cvd === null || scale <= 0) return 0;
  const mag = Math.abs(cvd);
  if (mag === 0) return 0;
  return Math.max(2, Math.min(100, (mag / scale) * 100));
}

/**
 * The magnitude the bars are drawn against — the largest on show, over BOTH blocks so the same
 * number is never two lengths on one card.
 *
 * The design called for the 90th percentile with an over-scale clip marker. At the eight rows
 * this card shows, nearest-rank p90 IS the maximum, so the clip could never fire and its marker
 * would be dead code; the maximum is the same scale stated without the machinery.
 */
export function barScale(values: readonly (number | null)[]): number {
  let max = 0;
  for (const v of values) {
    if (v !== null) max = Math.max(max, Math.abs(v));
  }
  return max;
}

/**
 * Closing CVD of one window, from the newest `session_cvd` row STRICTLY BEFORE its end.
 *
 * `window_cvd` is the killzone-window CVD the backend resets at every boundary, and the reset
 * lands ~1s AFTER it, so strictly-before the end returns this session's final figure rather
 * than the next one's opening 0.
 *
 * The row is then required to sit INSIDE the window. `before` does not stop at an empty
 * session: with the feed dark across the whole of one, the newest row before its end belongs
 * to an earlier session entirely — over a weekend, days earlier — and reporting it would put
 * another session's number on this session's line.
 */
async function readClose(
  ds: DataSource,
  product: ProductId,
  win: SessionWindow,
): Promise<{ cvd: number; rowTs: number } | null> {
  const reply = await ds.request(product, 'get_history', {
    domain: 'session_cvd',
    before: win.endS,
    limit: 1,
  });
  if (!isObject(reply) || !isArray(reply.rows) || reply.rows.length === 0) return null;
  const rows = normalizeHistoryRows(reply.rows as Record<string, unknown>[], 'timestamp');
  const newest = rows[rows.length - 1]; // ascending → newest last
  if (!isObject(newest)) return null;
  const cvd = finiteNumber(newest.window_cvd);
  const rowTs = finiteNumber(newest.timestamp);
  if (cvd === null || rowTs === null || rowTs < win.startS) return null;
  return { cvd, rowTs };
}

interface Bar {
  time: number;
  open: number;
  close: number;
  /** Nullable on purpose: a bar missing its volume must not cost the row its Δ, which needs
   *  only open/close. The volume sum drops to null instead — see `sessionVolume`. */
  volume: number | null;
}

/**
 * `get_bars` rows reduced to what a session Δ needs; anything malformed is dropped.
 *
 * `time` is restamped from the wire's CLOSING edge onto the minute the bar COVERS, because
 * every window comparison below is written for the opening edge. Kept as its own loop rather
 * than routed through `normalizeMinuteBarRows`: this shape drops high/low and keeps `volume`
 * nullable on purpose, so that a bar missing its volume still yields a Δ.
 */
function parseBars(reply: unknown): Bar[] {
  if (!isObject(reply) || !isArray(reply.bars)) return [];
  const out: Bar[] = [];
  for (const raw of reply.bars) {
    if (!isObject(raw)) continue;
    const time = finiteNumber(raw.time);
    const open = finiteNumber(raw.open);
    const close = finiteNumber(raw.close);
    if (time === null || open === null || close === null) continue;
    out.push({ time: time - BAR_WIRE_STAMP_OFFSET_S, open, close, volume: finiteNumber(raw.volume) });
  }
  return out.sort((a, b) => a.time - b.time);
}

/**
 * close − open across `win`, from bars that fall INSIDE it. `get_bars` is count-based, so a
 * gap makes it reach further back than asked; the filter is what keeps a neighbouring
 * session's price out of this session's Δ, and the coverage floor is what stops three
 * surviving bars from being differenced into a move.
 *
 * `expectedMinutes` is the window for a closed session and the elapsed part of it for the one
 * in force — a session judged against its full length would read "—" for its whole first half.
 */
export function sessionDelta(
  bars: readonly Bar[],
  win: SessionWindow,
  expectedMinutes: number,
): number | null {
  if (expectedMinutes <= 0) return null;
  const inWindow = bars.filter((b) => b.time >= win.startS && b.time < win.endS);
  if (inWindow.length < BAR_COVERAGE_FLOOR * expectedMinutes) return null;
  return inWindow[inWindow.length - 1].close - inWindow[0].open;
}

/**
 * Contracts traded across `win`, summed from the same in-window bars the Δ is taken from.
 *
 * It is the CVD's denominator. `−1.8k` sold is a different reading on a 40k session than on a
 * 4k one — the first is noise inside a busy tape, the second is most of what traded going one
 * way — and the tally alone cannot tell those apart. Same coverage floor as the Δ, and any bar
 * missing its volume voids the sum: a partial total would read as a quiet session, which is the
 * one wrong answer this column must not give.
 */
export function sessionVolume(
  bars: readonly Bar[],
  win: SessionWindow,
  expectedMinutes: number,
): number | null {
  if (expectedMinutes <= 0) return null;
  const inWindow = bars.filter((b) => b.time >= win.startS && b.time < win.endS);
  if (inWindow.length < BAR_COVERAGE_FLOOR * expectedMinutes) return null;
  let total = 0;
  for (const bar of inWindow) {
    if (bar.volume === null) return null;
    total += bar.volume;
  }
  return total;
}

async function readBars(
  ds: DataSource,
  product: ProductId,
  beforeS: number,
  limit: number,
): Promise<Bar[]> {
  return parseBars(await ds.request(product, 'get_bars', { before: beforeS, limit }));
}

/**
 * Fetch both blocks. Closed sessions only: the row for the session in force carries a null
 * `cvd`, which the module fills from the live `killzone_cvd` frame — that keeps the running
 * number fresh without a fetch, and keeps this effect off the per-frame render path.
 */
async function loadHistory(
  ds: DataSource,
  product: ProductId,
  sessions: readonly SessionSpec[],
  killzone: string,
  nowS: number,
): Promise<SessionCvdHistory> {
  const dayStartS = tradingDayStartEpoch(nowS * 1000);
  const windows = dayWindows(sessions, dayStartS);

  // One bars call spans the whole trading day so far; every today-row's Δ is a filter over it.
  // `nowS + 60` is a WALL CLOCK past the newest stored bar, not a bar epoch: the server pages
  // on the stored closing-edge stamp, whose newest value is the current minute's opening edge.
  // So this cursor is already clear of it and must NOT also go through `toWireBarEpoch`.
  const elapsedMin = Math.ceil((nowS - dayStartS) / 60);
  const dayBars =
    elapsedMin > 0
      ? await readBars(ds, product, nowS + 60, Math.min(1440, elapsedMin + 5)).catch(() => [])
      : [];

  const today: SessionCvdRow[] = [];
  for (const win of windows) {
    const live = win.name === killzone;
    const pending = !live && win.startS > nowS;
    const closed = !live && !pending;
    const close = closed ? await readClose(ds, product, win).catch(() => null) : null;
    const expected = live
      ? Math.min(windowMinutes(win), Math.ceil((nowS - win.startS) / 60))
      : windowMinutes(win);
    today.push({
      ...win,
      key: `today:${win.name}`,
      cvd: close?.cvd ?? null,
      deltaPts: pending ? null : sessionDelta(dayBars, win, expected),
      volume: pending ? null : sessionVolume(dayBars, win, expected),
      partial: close !== null && close.rowTs < win.endS - PARTIAL_TOLERANCE_S,
      live,
      pending,
    });
  }

  const spec = sessions.find((s) => s.name === killzone);
  const prior: SessionCvdRow[] = [];
  if (spec !== undefined) {
    // Two phases on purpose: the CVD read is one row per call and cheap enough to spend on
    // days that turn out empty, the bars read is not. Walk the calendar with the cheap call,
    // then buy bars only for the instances that survive.
    for (const win of priorWindows(spec, dayStartS)) {
      if (prior.length >= PRIOR_COUNT) break;
      const close = await readClose(ds, product, win).catch(() => null);
      if (close === null) continue;
      // The bar covering this session's LAST minute is stored at `endS`, and paging is
      // strictly before the cursor, so `endS` itself would never return it.
      const bars = await readBars(ds, product, toWireBarEpoch(win.endS), windowMinutes(win)).catch(
        () => [],
      );
      prior.push({
        ...win,
        key: `prior:${win.startS}`,
        cvd: close.cvd,
        deltaPts: sessionDelta(bars, win, windowMinutes(win)),
        volume: sessionVolume(bars, win, windowMinutes(win)),
        partial: close.rowTs < win.endS - PARTIAL_TOLERANCE_S,
        live: false,
        pending: false,
      });
    }
  }

  return { today, prior, status: 'ready' };
}

/**
 * The list's data. Re-reads on a killzone change — which IS the rollover: the session that was
 * live a moment ago becomes a closed row, and the comparison set changes with it. Connection-
 * gated (D-H1 pull-only), and `enabled` is false in RANGE mode, where a live-anchored list of
 * "the session you are in" has no session to anchor to.
 */
export function useSessionCvdHistory(
  product: ProductId,
  enabled: boolean,
  sessions: readonly SessionSpec[],
  killzone: string | null,
): SessionCvdHistory {
  const ds = useDataSource();
  const [history, setHistory] = useState<SessionCvdHistory>(EMPTY_HISTORY);
  const active = enabled && killzone !== null && sessions.length > 0;

  useEffect(() => {
    if (!active || killzone === null) return;
    let aborted = false;
    const stop = runWhenConnected(ds, product, () => {
      void loadHistory(ds, product, sessions, killzone, Math.floor(Date.now() / 1000))
        .then((next) => {
          if (!aborted) setHistory(next);
        })
        .catch(() => {});
    });
    return () => {
      aborted = true;
      stop();
    };
  }, [ds, product, active, killzone, sessions]);

  return active ? history : EMPTY_HISTORY;
}
