import { describe, expect, it } from 'vitest';
import { aggregateBars, assembleDailyBuffer, buildDailyBuffer, normalizeBarRow, normalizeBarRows, TF_SECONDS, toEpochSeconds } from './aggregate';
import type { MinuteBar } from './engine/types';

function minute(time: number, o: number, h: number, l: number, c: number, v = 10): MinuteBar {
  return { time, open: o, high: h, low: l, close: c, volume: v, bidVolume: v, askVolume: 0 };
}

describe('toEpochSeconds (carry-in normalization)', () => {
  it('passes epoch seconds through', () => {
    expect(toEpochSeconds(1_704_067_200)).toBe(1_704_067_200);
  });
  it('converts epoch milliseconds to seconds', () => {
    expect(toEpochSeconds(1_704_067_200_000)).toBe(1_704_067_200);
  });
  it('parses ISO strings to epoch seconds', () => {
    expect(toEpochSeconds('2024-01-01T00:00:00Z')).toBe(1_704_067_200);
  });
  it('returns null for junk', () => {
    expect(toEpochSeconds('nope')).toBeNull();
    expect(toEpochSeconds(null)).toBeNull();
  });
});

describe('normalizeBarRow', () => {
  it('normalizes an ISO-timed wire row + derives defaults', () => {
    const bar = normalizeBarRow({ time: '2024-01-01T00:00:00Z', open: 10, high: 12, low: 9, close: 11, volume: 5 });
    expect(bar).toEqual({ time: 1_704_067_200, open: 10, high: 12, low: 9, close: 11, volume: 5, bidVolume: 0, askVolume: 5 });
  });
  it('accepts ts / timestamp cursor fields', () => {
    expect(normalizeBarRow({ ts: 120, close: 5 })?.time).toBe(120);
    expect(normalizeBarRow({ timestamp: 180, close: 5 })?.time).toBe(180);
  });
  it('floors an off-minute row time to the minute boundary (live/history dedup identity)', () => {
    // 2024-01-01T00:00:30Z (30s past the minute) → floors to 00:00:00.
    expect(normalizeBarRow({ time: 1_704_067_230, close: 5 })?.time).toBe(1_704_067_200);
    expect(normalizeBarRow({ ts: 100, close: 5 })?.time).toBe(60);
  });
  it('rejects rows without a usable time or close', () => {
    expect(normalizeBarRow({ open: 1 })).toBeNull();
  });
});

describe('normalizeBarRows dedup + sort', () => {
  it('dedups by time (newest wins) and sorts ascending', () => {
    const rows = normalizeBarRows([
      { time: 360, close: 2 },
      { time: 120, close: 1 },
      { time: 360, close: 9 }, // duplicate time — later wins
    ]);
    expect(rows.map((r) => [r.time, r.close])).toEqual([
      [120, 1],
      [360, 9],
    ]);
  });
});

describe('aggregateBars', () => {
  it('buckets 1-min bars into 5M OHLCV with summed volume', () => {
    const raw = [
      minute(0, 10, 11, 9, 10, 3),
      minute(60, 10, 15, 10, 14, 4),
      minute(120, 14, 14, 8, 9, 5),
      minute(300, 9, 12, 9, 11, 6), // next 5M bucket
    ];
    const agg = aggregateBars(raw, TF_SECONDS['5M']);
    expect(agg).toHaveLength(2);
    expect(agg[0]).toMatchObject({ time: 0, open: 10, high: 15, low: 8, close: 9, volume: 12 });
    expect(agg[1]).toMatchObject({ time: 300, open: 9, high: 12, low: 9, close: 11, volume: 6 });
  });

  it('is identity when input bars are already tf-aligned (golden-fixture path)', () => {
    const raw = [minute(0, 1, 2, 0, 1), minute(300, 1, 3, 1, 2), minute(600, 2, 2, 1, 1)];
    const agg = aggregateBars(raw, TF_SECONDS['5M']);
    expect(agg).toHaveLength(3);
    expect(agg.map((b) => b.time)).toEqual([0, 300, 600]);
  });
});

describe('buildDailyBuffer', () => {
  const dayS = 86_400;
  it('appends a developing candle from today’s 1-min buffer (21:00 UTC start)', () => {
    // now = 2024-01-01 10:00 UTC → trading day started 2023-12-31 21:00 UTC.
    const nowMs = Date.UTC(2024, 0, 1, 10, 0, 0);
    const boundaryS = Math.floor(Date.UTC(2023, 11, 31, 21, 0, 0) / 1000);
    const daily = [
      { time: boundaryS - 2 * dayS, open: 1, high: 2, low: 1, close: 2, volume: 100 },
      { time: boundaryS - dayS, open: 2, high: 3, low: 2, close: 3, volume: 100 },
    ];
    const raw = [minute(boundaryS + 60, 3, 4, 3, 3.5, 10), minute(boundaryS + 120, 3.5, 5, 3, 4, 20)];
    const buf = buildDailyBuffer(daily, raw, nowMs);
    expect(buf).toHaveLength(3);
    expect(buf[2]).toMatchObject({ time: boundaryS, open: 3, high: 5, low: 3, close: 4, volume: 30 });
  });

  it('returns the daily rows unchanged when there is no live tail', () => {
    const buf = buildDailyBuffer([{ time: 100, close: 5 }], [], Date.UTC(2024, 0, 1, 10, 0, 0));
    expect(buf).toHaveLength(1);
  });
});

describe('assembleDailyBuffer (incremental developing candle)', () => {
  const boundary = 1_704_067_200; // 60-aligned
  const daily = normalizeBarRows([
    { time: boundary - 2 * 86_400, open: 1, high: 2, low: 1, close: 2, volume: 100 },
    { time: boundary - 86_400, open: 2, high: 3, low: 2, close: 3, volume: 100 },
  ]);

  it('aggregates only the raw suffix at/after the boundary (older bars ignored)', () => {
    const raw = [
      minute(boundary - 300, 9, 9, 9, 9, 999), // BEFORE the boundary — must NOT count
      minute(boundary + 60, 3, 4, 3, 3.5, 10),
      minute(boundary + 120, 3.5, 5, 3, 4, 20),
    ];
    const buf = assembleDailyBuffer(daily, raw, boundary);
    expect(buf).toHaveLength(3);
    expect(buf[2]).toMatchObject({ time: boundary, open: 3, high: 5, low: 3, close: 4, volume: 30 });
  });

  it('returns the daily rows unchanged when no raw bar reaches the boundary', () => {
    const raw = [minute(boundary - 120, 9, 9, 9, 9, 5)];
    expect(assembleDailyBuffer(daily, raw, boundary)).toHaveLength(2);
  });
});
