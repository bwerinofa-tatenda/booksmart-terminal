import type { DataSource } from '../../data-source/DataSource';
import { EventType } from '../../data-source/DataSource';
import type { TradeEvent, PriceTick } from '@/types/events';
import { getSessionActivity } from '../sessionActivity';

// GBM parameters for GC (Gold Futures). Exported so the historical-backfill
// fixture (SyntheticHistoryGenerator) walks the same GBM from the same base.
export const BASE_PRICE = 4850;
export const BASE_SIGMA = 0.3; // annualized volatility at session multiplier = 1.0
export const YEAR_SECONDS = 252 * 6.5 * 3600; // seconds in a trading year
export const TICK_SIZE = 0.1;

// Trade cadence is session-aware — actual interval =
// sample(BASE_MIN_INTERVAL_MS..BASE_MAX_INTERVAL_MS) / activity.multiplier.
// At peak activity (2.5x) this yields ~280–520 ms between prints; in the
// daily break (0.15x) it stretches to ~5–10 s.
const BASE_MIN_INTERVAL_MS = 700;
const BASE_MAX_INTERVAL_MS = 1300;

// Probability that a given tick is a "large" trade (20–150 lots) at
// multiplier = 1.0. Scaled linearly with session activity, capped so
// even the peak doesn't flood the chart with block prints.
const BASE_LARGE_TRADE_PROB = 0.04;
const LARGE_TRADE_PROB_CAP = 0.12;

/** Box-Muller transform — returns a standard normal variate */
export function randn(): number {
  let u = 0;
  let v = 0;
  while (u === 0) u = Math.random();
  while (v === 0) v = Math.random();
  return Math.sqrt(-2.0 * Math.log(u)) * Math.cos(2.0 * Math.PI * v);
}

/** Round price to nearest tick */
export function roundToTick(price: number): number {
  return Math.round(price / TICK_SIZE) * TICK_SIZE;
}

export class TradeEventGenerator {
  private ds: DataSource;
  private timeout: ReturnType<typeof setTimeout> | null = null;
  private running = false;
  private lastPrice: number = BASE_PRICE;
  private lastTickMs = 0;
  private tradeSeq = 0;

  constructor(ds: DataSource) {
    this.ds = ds;
  }

  start(): void {
    if (this.running) return;
    this.running = true;
    this.lastTickMs = Date.now();
    this.tick();
    this.scheduleNext();
  }

  stop(): void {
    this.running = false;
    if (this.timeout) {
      clearTimeout(this.timeout);
      this.timeout = null;
    }
  }

  /** Schedule the next tick with a session-aware, jittered delay. */
  private scheduleNext(): void {
    if (!this.running) return;
    const activity = getSessionActivity();
    const m = Math.max(0.1, Math.min(3.0, activity.multiplier));
    const baseDelay =
      BASE_MIN_INTERVAL_MS +
      Math.random() * (BASE_MAX_INTERVAL_MS - BASE_MIN_INTERVAL_MS);
    const delay = baseDelay / m;
    this.timeout = setTimeout(() => {
      this.tick();
      this.scheduleNext();
    }, delay);
  }

  /** Produce a single trade event from the current lastPrice via GBM step. */
  private tick(): void {
    const now = Date.now();
    // Use the actual wall-clock gap so GBM stays consistent even though
    // the cadence varies with session activity.
    const dtSec = Math.max(0.05, (now - this.lastTickMs) / 1000);
    this.lastTickMs = now;

    const activity = getSessionActivity();
    // Effective sigma rises in active sessions and falls in quiet ones,
    // clamped so we don't produce absurd moves at the 2.5x overlap peak.
    const sigmaMult = Math.max(0.3, Math.min(1.8, activity.multiplier));
    const effectiveSigma = BASE_SIGMA * sigmaMult;

    const dtYear = dtSec / YEAR_SECONDS;
    const sqrtDt = Math.sqrt(dtYear);
    const dPrice = this.lastPrice * effectiveSigma * sqrtDt * randn();
    this.lastPrice = roundToTick(this.lastPrice + dPrice);

    // Prevent price from going non-positive
    if (this.lastPrice <= 0) {
      this.lastPrice = TICK_SIZE;
    }

    this.tradeSeq++;

    const side: 'BUY' | 'SELL' = Math.random() < 0.5 ? 'BUY' : 'SELL';
    // Long-tail volume: most trades are small (1–3 lots). Large-trade
    // probability scales with session activity so block prints cluster
    // around the London/NY overlap and settle, and go quiet overnight.
    const largeProb = Math.min(
      LARGE_TRADE_PROB_CAP,
      BASE_LARGE_TRADE_PROB * Math.max(0.3, activity.multiplier),
    );
    const volume = Math.random() < largeProb
      ? 20 + Math.floor(Math.random() * 131)   // 20–150
      : 1 + Math.floor(Math.random() * 3);     // 1–3

    const timestamp = new Date().toISOString();

    // Publish PRICE_TICK FIRST so any synchronous subscribers that use the
    // last known midpoint to position TRADE-driven visuals (e.g. large trade
    // markers' Y coordinate) see the new price before the TRADE event fires.
    // In the mock, TRADE.price and PRICE_TICK.price are always identical, so
    // this also guarantees markers sit exactly on the price line.
    const priceTick: PriceTick = {
      price: this.lastPrice,
      timestamp,
    };
    this.ds.publish(EventType.PRICE_TICK, priceTick);

    const event: TradeEvent = {
      instrument: 'GCM5',
      exchange_timestamp: timestamp,
      price: this.lastPrice,
      volume,
      side,
      trade_id: `mock-${this.tradeSeq}`,
    };

    this.ds.publish(EventType.TRADE, event);
  }

  /** Expose current price for other generators that need it */
  get currentPrice(): number {
    return this.lastPrice;
  }
}
