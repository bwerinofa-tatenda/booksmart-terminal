/**
 * 1-min → timeframe aggregation (§5 P4a). 5M/15M/1H/4H bucket the shared 1-min
 * buffer by `floor(epoch / tf_seconds)`; 1D is `get_history daily_bars` pages
 * plus a developing last candle aggregated from the current session's 1-min buffer
 * (the house 18:00 ET trade-date convention — `currentSessionAnchor`).
 *
 * CARRY-IN (P3-review): history-row `ts`/`timestamp`/`time` values are normalized
 * to epoch SECONDS here (ISO → epoch, ms → s) so a bar's identity is the SAME
 * whether it arrived via `get_bars`/`get_history` or was bucketed from a live
 * tick — live/backfill dedup keys on that normalized `time`.
 */

import { currentSessionAnchor } from '../../products/tradingDay';
import type { ChartTf, MinuteBar } from './engine/types';

export const TF_SECONDS: Record<ChartTf, number> = {
  // 1M = identity bucketing of the raw 1-min buffer (floor(epoch/60)·60 is already
  // the bar time, so aggregateBars(raw, 60) returns the raw bars unchanged).
  '1M': 60,
  '5M': 300,
  '15M': 900,
  '1H': 3600,
  '4H': 14_400,
  '1D': 86_400,
};

/** Normalize a wire time value to epoch SECONDS (number s/ms or ISO string). */
export function toEpochSeconds(v: unknown): number | null {
  if (typeof v === 'number' && Number.isFinite(v)) {
    // Heuristic: values past ~year 2286 in seconds are actually milliseconds.
    return v > 1e12 ? Math.floor(v / 1000) : Math.floor(v);
  }
  if (typeof v === 'string') {
    const t = Date.parse(v);
    if (Number.isFinite(t)) return Math.floor(t / 1000);
    const n = Number(v);
    if (Number.isFinite(n)) return n > 1e12 ? Math.floor(n / 1000) : Math.floor(n);
  }
  return null;
}

function num(v: unknown): number | null {
  return typeof v === 'number' && Number.isFinite(v) ? v : null;
}

/**
 * Normalize a raw bar row (`get_bars` / `daily_bars`) to a `MinuteBar`. `time` is
 * ISO→epoch normalized; missing bid/ask split defaults to 0. Returns `null` if
 * the row lacks a usable time or close.
 */
export function normalizeBarRow(row: unknown): MinuteBar | null {
  if (typeof row !== 'object' || row === null) return null;
  const r = row as Record<string, unknown>;
  const rawTime = toEpochSeconds(r.time ?? r.ts ?? r.timestamp);
  // Floor to the minute so a history row and a live tick that fall in the same
  // minute share ONE identity (live ticks bucket via floor(epoch/60)·60 in the
  // controller). A non-minute-aligned row would otherwise dup / trip the
  // append-forward out-of-order guard. Daily rows are already minute-aligned
  // (21:00/00:00 UTC), so this is a no-op for them.
  const time = rawTime === null ? null : Math.floor(rawTime / 60) * 60;
  const close = num(r.close);
  if (time === null || close === null) return null;
  const open = num(r.open) ?? close;
  const high = num(r.high) ?? Math.max(open, close);
  const low = num(r.low) ?? Math.min(open, close);
  const volume = num(r.volume) ?? 0;
  const bidVolume = num(r.bidVolume) ?? 0;
  const askVolume = num(r.askVolume) ?? Math.max(0, volume - bidVolume);
  return { time, open, high, low, close, volume, bidVolume, askVolume };
}

/** Normalize + sort ascending + dedup by `time` (newest wins on a collision). */
export function normalizeBarRows(rows: unknown): MinuteBar[] {
  if (!Array.isArray(rows)) return [];
  const byTime = new Map<number, MinuteBar>();
  for (const raw of rows) {
    const bar = normalizeBarRow(raw);
    if (bar) byTime.set(bar.time, bar);
  }
  return [...byTime.values()].sort((a, b) => a.time - b.time);
}

/**
 * Seconds to subtract from a wire minute-bar stamp to get the bar's OPENING edge.
 *
 * `minute_bars.timestamp` is the bar's CLOSING edge: the row labelled 12:38 covers the
 * window [12:37, 12:38). Both bar writers do this — `feeds/bars/feed.py:149` and
 * `backfill/orchestrator.py:584` store the plant's stamp unchanged — and it is the only
 * timestamp in the system on that axis. A trade's `ts`, a live tick and the synthetic
 * backfill print at `orchestrator.py:1216` are all opening-edge.
 *
 * The chart is written throughout for the opening edge: live ticks bucket to
 * `floor(ts/60)·60` (`ChartController.applyToBuffer`), `aggregateBars` stamps the bucket
 * START, and `visibleIndexForTs` snaps a marker to the greatest bar whose time is <= ts.
 * So the conversion happens once, here, and the rest of the pipeline is left alone.
 *
 * Measurement: 13.9M live prints across GC, ES and NQ land inside the bar labelled M+1
 * in 99.3 to 99.6 percent of cases. `docs/chart-marker-bar-axis-diagnosis-2026-08-20.md`.
 */
export const BAR_WIRE_STAMP_OFFSET_S = 60;

/**
 * The MINUTE-bar ingest seam. Every `get_bars` reply enters the chart through this and
 * nothing else, so the wire's closing-edge convention is dealt with in exactly one place.
 *
 * Kept separate from `normalizeBarRows`, which the `daily_bars` path also uses: a daily row
 * is keyed on its trade DATE (`history_api._date_epoch`), not on a bar-close instant, so it
 * is not on this axis and must not be shifted.
 *
 * A uniform shift preserves both the ascending order and the dedup identity, so nothing
 * downstream of `normalizeBarRows` changes behaviour.
 */
export function normalizeMinuteBarRows(rows: unknown): MinuteBar[] {
  return normalizeBarRows(rows).map((b) => ({ ...b, time: b.time - BAR_WIRE_STAMP_OFFSET_S }));
}

/**
 * The inverse, for a `get_bars` scroll-back cursor. The server pages on the STORED stamp
 * ("the newest rows STRICTLY BEFORE `before`", `websocket/server.py:1354-1364`), so a cursor
 * taken from the chart's axis has to go back onto the wire's or every page seam loses the
 * oldest minute.
 */
export function toWireBarEpoch(chartEpoch: number): number {
  return chartEpoch + BAR_WIRE_STAMP_OFFSET_S;
}

/**
 * Aggregate ascending 1-min bars into `tfSeconds` buckets (bucket = `floor(time /
 * tf) · tf`; bar time = bucket start). o = first open, h/l = extremes, c = last
 * close, v/bid/ask = sums. Boundary-deduped by construction (one bar per bucket).
 */
export function aggregateBars(rawBars: readonly MinuteBar[], tfSeconds: number): MinuteBar[] {
  if (tfSeconds <= 0 || rawBars.length === 0) return [];
  const out: MinuteBar[] = [];
  let cur: MinuteBar | null = null;
  let curBucket = NaN;
  for (const b of rawBars) {
    const bucket = Math.floor(b.time / tfSeconds) * tfSeconds;
    if (!cur || bucket !== curBucket) {
      cur = {
        time: bucket,
        open: b.open,
        high: b.high,
        low: b.low,
        close: b.close,
        volume: b.volume,
        bidVolume: b.bidVolume,
        askVolume: b.askVolume,
      };
      out.push(cur);
      curBucket = bucket;
    } else {
      if (b.high > cur.high) cur.high = b.high;
      if (b.low < cur.low) cur.low = b.low;
      cur.close = b.close;
      cur.volume += b.volume;
      cur.bidVolume += b.bidVolume;
      cur.askVolume += b.askVolume;
    }
  }
  return out;
}

/**
 * 1D buffer: the `daily_bars` rows (ascending) plus a developing last candle
 * aggregated from the CURRENT session's 1-min buffer. The session opens at the most
 * recent 18:00 ET (`currentSessionAnchor.openEpoch` — the minute-selection cutoff) and
 * the candle is stamped at its trade date's midnight-UTC (`tradeDateEpoch`), one daily
 * grid step above the last server daily so it appends cleanly without double-counting.
 */
export function buildDailyBuffer(
  dailyRows: unknown,
  rawBars: readonly MinuteBar[],
  nowMs: number = Date.now(),
): MinuteBar[] {
  const { openEpoch, tradeDateEpoch } = currentSessionAnchor(nowMs);
  return assembleDailyBuffer(normalizeBarRows(dailyRows), rawBars, openEpoch, tradeDateEpoch);
}

/** First index of `bars` (ascending by time) with `time >= boundary`, or length. */
function firstIndexAtOrAfter(bars: readonly MinuteBar[], boundary: number): number {
  let lo = 0;
  let hi = bars.length;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (bars[mid].time < boundary) lo = mid + 1;
    else hi = mid;
  }
  return lo;
}

/**
 * Assemble the 1D buffer from PRE-NORMALIZED daily rows + the raw 1-min buffer.
 * `boundary` = the session-open cutoff (raw bars at/after it form the developing candle);
 * `stamp` = the candle's bar time (defaults to `boundary` for callers that share one
 * epoch, e.g. tests). Production passes the house 18:00 ET anchor: `boundary` =
 * `currentSessionAnchor.openEpoch`, `stamp` = its `tradeDateEpoch`, so the candle sits on
 * the daily grid one step above the last server daily and the prior session's final
 * (sub-18:00-ET) bar is NOT re-counted. The developing candle is aggregated ONLY over the
 * current-session minute slice (binary-searched suffix — never re-normalizes the daily
 * rows nor allocates a filter over the whole raw buffer), so it is cheap enough to call on
 * every live tick on 1D. No live tail → the daily rows unchanged; a developing candle not
 * strictly newer than the last daily row merges into it rather than mis-ordering.
 */
export function assembleDailyBuffer(
  dailyNormalized: readonly MinuteBar[],
  rawBars: readonly MinuteBar[],
  boundary: number,
  stamp: number = boundary,
): MinuteBar[] {
  // No server dailies yet (Rithmic daily ceiling / the daily_bars reply still in
  // flight): render NOTHING rather than collapsing the whole 24h minute buffer into a
  // single developing mega-bar (the round-3 FIX 1 "one large bar" root cause). 1D shows
  // its loading state until the aggregated dailies land, then developing appends below.
  if (dailyNormalized.length === 0) return [];
  const start = firstIndexAtOrAfter(rawBars, boundary);
  if (start >= rawBars.length) return dailyNormalized.slice();

  const first = rawBars[start];
  let high = first.high;
  let low = first.low;
  let close = first.close;
  let volume = 0;
  let bidVolume = 0;
  let askVolume = 0;
  for (let i = start; i < rawBars.length; i++) {
    const b = rawBars[i];
    if (b.high > high) high = b.high;
    if (b.low < low) low = b.low;
    close = b.close;
    volume += b.volume;
    bidVolume += b.bidVolume;
    askVolume += b.askVolume;
  }
  const developing: MinuteBar = {
    time: stamp,
    open: first.open,
    high,
    low,
    close,
    volume,
    bidVolume,
    askVolume,
  };
  const lastDaily = dailyNormalized.length ? dailyNormalized[dailyNormalized.length - 1] : null;
  if (lastDaily && developing.time <= lastDaily.time) {
    // Developing candle not strictly newer (mock daily anchor differs from the
    // live clock) — merge into the last daily row instead of mis-ordering.
    const merged = { ...lastDaily };
    if (developing.high > merged.high) merged.high = developing.high;
    if (developing.low < merged.low) merged.low = developing.low;
    merged.close = developing.close;
    return [...dailyNormalized.slice(0, -1), merged];
  }
  return [...dailyNormalized, developing];
}
