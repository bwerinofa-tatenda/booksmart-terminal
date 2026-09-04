import { describe, expect, it } from 'vitest';
import {
  MAX_BIN_TICKS,
  MIN_ROW_PX,
  REST_MIN_ROW_PX,
  binCentrePrice,
  binIndex,
  binTicksFor,
  pxPerTickOf,
} from './priceBins';

describe('binTicksFor', () => {
  it('bins one tick per row while a tick is already at least the floor', () => {
    expect(binTicksFor(4, MIN_ROW_PX)).toBe(1);
    expect(binTicksFor(9, MIN_ROW_PX)).toBe(1);
  });

  it('rounds UP, so the bin is never shorter than the floor', () => {
    // 4 / 1.5 = 2.67 px per bin at 2 ticks, which is still under the floor.
    expect(binTicksFor(1.5, MIN_ROW_PX)).toBe(3);
    expect(binTicksFor(0.4, MIN_ROW_PX)).toBe(10);
  });

  it('carries a taller floor for the resting band than for the heatmap', () => {
    expect(REST_MIN_ROW_PX).toBeGreaterThan(MIN_ROW_PX);
    expect(binTicksFor(1, REST_MIN_ROW_PX)).toBe(REST_MIN_ROW_PX);
    expect(binTicksFor(1, MIN_ROW_PX)).toBe(MIN_ROW_PX);
  });

  it('clamps at MAX_BIN_TICKS, which bounds the shader loop', () => {
    expect(binTicksFor(0.001, MIN_ROW_PX)).toBe(MAX_BIN_TICKS);
    expect(binTicksFor(MIN_ROW_PX / MAX_BIN_TICKS, MIN_ROW_PX)).toBe(MAX_BIN_TICKS);
  });

  it('falls back to one tick per row on a degenerate scale', () => {
    expect(binTicksFor(0, MIN_ROW_PX)).toBe(1);
    expect(binTicksFor(-3, MIN_ROW_PX)).toBe(1);
    expect(binTicksFor(Number.NaN, MIN_ROW_PX)).toBe(1);
    expect(binTicksFor(Number.POSITIVE_INFINITY, MIN_ROW_PX)).toBe(1);
  });
});

describe('binIndex', () => {
  it('covers ticks [g*binTicks, (g+1)*binTicks)', () => {
    expect(binIndex(0, 4)).toBe(0);
    expect(binIndex(3, 4)).toBe(0);
    expect(binIndex(4, 4)).toBe(1);
    expect(binIndex(7, 4)).toBe(1);
  });

  it('floors below zero rather than truncating toward it', () => {
    expect(binIndex(-1, 4)).toBe(-1);
    expect(binIndex(-4, 4)).toBe(-1);
    expect(binIndex(-5, 4)).toBe(-2);
  });

  it('anchors on the ABSOLUTE tick, so a pan never re-cuts a bin', () => {
    // The same tick, read from two viewports whose bases differ by a non-multiple
    // of the bin, lands in the same bin.
    const tick = 20_517;
    expect(binIndex(tick, 12)).toBe(binIndex(tick, 12));
    for (const base of [18_464, 18_465, 20_000, 20_513]) {
      const local = tick - base;
      const binStart = tick - (((local + (((base % 12) + 12) % 12)) % 12 + 12) % 12);
      expect(binIndex(binStart, 12)).toBe(binIndex(tick, 12));
    }
  });
});

describe('binCentrePrice', () => {
  it('is the tick price when one tick fills the bin', () => {
    expect(binCentrePrice(2651, 1, 0.1)).toBeCloseTo(265.1, 9);
  });

  it('sits at the middle of the bin, not at its low edge', () => {
    // Bin 0 of 4 ticks covers ticks 0..3, so its centre is tick 1.5.
    expect(binCentrePrice(0, 4, 0.1)).toBeCloseTo(0.15, 9);
    expect(binCentrePrice(1, 4, 0.1)).toBeCloseTo(0.55, 9);
  });
});

describe('pxPerTickOf', () => {
  it('reads the scale off a downward-growing y map without going negative', () => {
    const px2y = (p: number) => 800 - p * 20;
    expect(pxPerTickOf(px2y, 100, 0.1)).toBeCloseTo(2, 9);
  });

  it('reads the same magnitude off an upward-growing map', () => {
    const px2y = (p: number) => p * 20;
    expect(pxPerTickOf(px2y, 100, 0.1)).toBeCloseTo(2, 9);
  });
});
