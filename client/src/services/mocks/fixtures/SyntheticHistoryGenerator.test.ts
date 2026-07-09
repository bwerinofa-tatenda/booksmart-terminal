import { describe, expect, it } from "vitest";
import type { TradeEventGenerator } from "./TradeEventGenerator";
import { SyntheticHistoryGenerator } from "./SyntheticHistoryGenerator";

function fakeTradeGen(price: number): TradeEventGenerator {
  return { currentPrice: price } as unknown as TradeEventGenerator;
}

describe("SyntheticHistoryGenerator.bars", () => {
  it("returns `limit` bars ascending by time", () => {
    const gen = new SyntheticHistoryGenerator(fakeTradeGen(4850));
    const bars = gen.bars(120);
    expect(bars).toHaveLength(120);
    for (let i = 1; i < bars.length; i++) {
      expect(bars[i].time).toBeGreaterThan(bars[i - 1].time);
    }
    // Minute-spaced.
    expect(bars[1].time - bars[0].time).toBe(60);
  });

  it("anchors the last bar's close to the live price (seamless join)", () => {
    const price = 4912.3;
    const gen = new SyntheticHistoryGenerator(fakeTradeGen(price));
    const bars = gen.bars(50);
    // close is roundToTick(price); price is already tick-aligned in the mock.
    expect(bars[bars.length - 1].close).toBeCloseTo(price, 6);
  });

  it("produces sane OHLC (high >= max(o,c), low <= min(o,c)) with positive volume", () => {
    const gen = new SyntheticHistoryGenerator(fakeTradeGen(4850));
    for (const b of gen.bars(200)) {
      expect(b.high).toBeGreaterThanOrEqual(Math.max(b.open, b.close) - 1e-9);
      expect(b.low).toBeLessThanOrEqual(Math.min(b.open, b.close) + 1e-9);
      expect(b.volume).toBeGreaterThan(0);
    }
  });
});

describe("SyntheticHistoryGenerator.largeTrades", () => {
  it("returns `limit` rows all at or above the threshold", () => {
    const gen = new SyntheticHistoryGenerator(fakeTradeGen(4850));
    const rows = gen.largeTrades(40, 50);
    expect(rows).toHaveLength(40);
    for (const r of rows) {
      expect(r.volume).toBeGreaterThanOrEqual(50);
    }
  });

  it("uses distinct trade_ids in the mock-hist namespace", () => {
    const gen = new SyntheticHistoryGenerator(fakeTradeGen(4850));
    const rows = gen.largeTrades(40, 20);
    const ids = new Set(rows.map((r) => r.trade_id));
    expect(ids.size).toBe(40);
    for (const r of rows) {
      expect(r.trade_id.startsWith("mock-hist-")).toBe(true);
    }
  });

  it("walks strictly into the past (newest-first, all before now)", () => {
    const now = Date.now();
    const gen = new SyntheticHistoryGenerator(fakeTradeGen(4850));
    const rows = gen.largeTrades(30, 20);
    const times = rows.map((r) => Date.parse(r.exchange_timestamp));
    // All in the past.
    for (const t of times) expect(t).toBeLessThanOrEqual(now);
    // Newest-first: each subsequent row is older.
    for (let i = 1; i < times.length; i++) {
      expect(times[i]).toBeLessThan(times[i - 1]);
    }
  });
});
