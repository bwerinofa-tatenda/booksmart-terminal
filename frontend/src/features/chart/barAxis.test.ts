/**
 * Bar-axis contract: a marker anchors to the candle whose price range it came from.
 *
 * `get_bars` stamps a minute bar with its OPENING edge - the row labelled 12:32 covers
 * [12:32, 12:33) - which is the axis the rest of the chart already works on: live-tick
 * bucketing, tf aggregation and the `visibleIndexForTs` marker snap are all written for it.
 *
 * It has not always been. The wire carried Rithmic's closing-edge label until migration 0037
 * re-based the stored rows, and the fixtures below are the same production rows on the
 * corrected axis. So these tests double as the guard against that conversion coming back:
 * a chart that shifts an already-correct stamp is wrong by a minute in the other direction.
 *
 * Every fixture below is a real production row, read out of `public.minute_bars` and
 * `public.trades` for GCZ6. Measurement record:
 * `docs/chart-marker-bar-axis-diagnosis-2026-08-20.md`.
 */

import { describe, expect, it } from 'vitest';
import { normalizeMinuteBarRows } from './aggregate';
import { visibleIndexForTs } from './overlays/format';
import type { MinuteBar } from './engine/types';

/**
 * GCZ6, 2026-08-19 12:29-12:39Z - the rally in the operator's screenshot, labelled exactly
 * as `get_bars` sends it. Each row keeps the OHLCV it always had; only the stamp moved.
 */
const SCREENSHOT_ROWS = [
  { time: '2026-08-19T12:29:00Z', open: 4424.8, high: 4425.1, low: 4423.0, close: 4424.1, volume: 73 },
  { time: '2026-08-19T12:30:00Z', open: 4424.3, high: 4425.7, low: 4423.4, close: 4423.9, volume: 61 },
  { time: '2026-08-19T12:31:00Z', open: 4423.8, high: 4425.8, low: 4423.4, close: 4425.3, volume: 45 },
  { time: '2026-08-19T12:32:00Z', open: 4425.2, high: 4429.4, low: 4424.9, close: 4428.6, volume: 411 },
  { time: '2026-08-19T12:33:00Z', open: 4428.4, high: 4434.5, low: 4428.3, close: 4434.5, volume: 762 },
  { time: '2026-08-19T12:34:00Z', open: 4434.2, high: 4440.0, low: 4433.5, close: 4439.2, volume: 894 },
  { time: '2026-08-19T12:35:00Z', open: 4439.2, high: 4445.0, low: 4437.8, close: 4443.6, volume: 1375 },
  { time: '2026-08-19T12:36:00Z', open: 4443.2, high: 4453.1, low: 4442.2, close: 4452.3, volume: 1359 },
  { time: '2026-08-19T12:37:00Z', open: 4452.3, high: 4465.0, low: 4451.6, close: 4462.4, volume: 2388 },
  { time: '2026-08-19T12:38:00Z', open: 4462.1, high: 4471.6, low: 4460.6, close: 4470.9, volume: 1735 },
];

/** The three large prints stored inside that window. All `backfill_vp`, so all land on :00. */
const SCREENSHOT_PRINTS = [
  { ts: '2026-08-19T12:32:00Z', price: 4428.0, volume: 148 },
  { ts: '2026-08-19T12:37:00Z', price: 4460.0, volume: 153 },
  { ts: '2026-08-19T12:38:00Z', price: 4465.0, volume: 163 },
];

/** GCZ6, 2026-08-18 13:14-13:18Z - real live tape, for a print with a true sub-minute stamp. */
const LIVE_ROWS = [
  { time: '2026-08-18T13:14:00Z', open: 4449.3, high: 4452.2, low: 4449.3, close: 4452.0, volume: 160 },
  { time: '2026-08-18T13:15:00Z', open: 4451.8, high: 4452.4, low: 4449.4, close: 4450.6, volume: 137 },
  { time: '2026-08-18T13:16:00Z', open: 4450.7, high: 4451.1, low: 4445.2, close: 4445.2, volume: 570 },
  { time: '2026-08-18T13:17:00Z', open: 4445.1, high: 4447.6, low: 4444.5, close: 4446.6, volume: 214 },
];

function epoch(iso: string): number {
  return Math.floor(Date.parse(iso) / 1000);
}

/** The candle a marker actually draws on, via the production snap. Culled marks throw. */
function anchoredBar(bars: readonly MinuteBar[], ts: number): MinuteBar {
  const idx = visibleIndexForTs(bars, ts);
  if (idx < 0) throw new Error(`no candle anchored for ${ts} (marker culled)`);
  return bars[idx];
}

describe('normalizeMinuteBarRows: the wire stamp is the chart stamp', () => {
  it('keeps a bar on the opening edge of the interval it covers', () => {
    const bars = normalizeMinuteBarRows(SCREENSHOT_ROWS);
    // The row carrying the 12:32-12:33 interval arrives labelled 12:32 and stays there.
    const b = bars.find((x) => x.close === 4428.6);
    expect(b).toBeDefined();
    expect(b?.time).toBe(epoch('2026-08-19T12:32:00Z'));
  });

  it('preserves OHLCV, count and ascending order', () => {
    const bars = normalizeMinuteBarRows(SCREENSHOT_ROWS);
    expect(bars).toHaveLength(SCREENSHOT_ROWS.length);
    expect(bars.map((b) => b.time)).toEqual([...bars.map((b) => b.time)].sort((a, b) => a - b));
    expect(bars[0]).toMatchObject({ open: 4424.8, high: 4425.1, low: 4423.0, close: 4424.1, volume: 73 });
  });
});

describe('a marker anchors to the candle that contains its own print', () => {
  it('backfill print at 12:32:00, 4428.0', () => {
    // Only the candle covering [12:32, 12:33) - the row labelled 12:32, ranged 4424.9-4429.4 -
    // can hold 4428.0. The row before it tops out at 4425.8.
    const bars = normalizeMinuteBarRows(SCREENSHOT_ROWS);
    const bar = anchoredBar(bars, epoch('2026-08-19T12:32:00Z'));
    expect(bar.low).toBeLessThanOrEqual(4428.0);
    expect(bar.high).toBeGreaterThanOrEqual(4428.0);
  });

  it('live print at 13:16:43, 4447.5', () => {
    // A true sub-minute stamp, so this cannot be dismissed as a backfill artefact. The print
    // belongs to [13:16, 13:17) - the row labelled 13:16, ranged 4445.2-4451.1. The row before
    // it bottoms out at 4449.4 and cannot hold it.
    const bars = normalizeMinuteBarRows(LIVE_ROWS);
    const bar = anchoredBar(bars, epoch('2026-08-18T13:16:43Z'));
    // The ROW is identified as well as the price contained, and that is what makes this test
    // load-bearing. The next row is ranged 4444.5-4447.6 and holds 4447.5 as well, so a
    // one-minute shift anchors to the wrong candle at the right stamp and the containment
    // check alone passes. `close` is what tells the two apart.
    expect(bar.close).toBe(4445.2);
    expect(bar.low).toBeLessThanOrEqual(4447.5);
    expect(bar.high).toBeGreaterThanOrEqual(4447.5);
  });

  it('every large print in the screenshot window lands inside its own candle', () => {
    const bars = normalizeMinuteBarRows(SCREENSHOT_ROWS);
    for (const p of SCREENSHOT_PRINTS) {
      const bar = anchoredBar(bars, epoch(p.ts));
      const inside = p.price >= bar.low && p.price <= bar.high;
      expect(inside, `${p.volume} lots at ${p.price} (${p.ts}) drew on a candle ranged ${bar.low}-${bar.high}`).toBe(true);
    }
  });

  it('a print on a minute boundary anchors to the interval it opens, not the one it closes', () => {
    const bars = normalizeMinuteBarRows(SCREENSHOT_ROWS);
    const bar = anchoredBar(bars, epoch('2026-08-19T12:37:00Z'));
    expect(bar.time).toBe(epoch('2026-08-19T12:37:00Z'));
    expect(bar.close).toBe(4462.4);
  });
});
