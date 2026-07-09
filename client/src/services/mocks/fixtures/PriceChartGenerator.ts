import type { DataSource } from '../../data-source/DataSource';
import { EventType } from '../../data-source/DataSource';
import type { TradeEventGenerator } from './TradeEventGenerator';
import type { PriceTick } from '@/types/events';

const INTERVAL_MS = 1_000; // 1 second

/**
 * Samples the current price from TradeEventGenerator every 1 s and publishes
 * a lightweight PRICE_TICK event for the chart.  This decouples chart update
 * cadence from the trade-event cadence (3 s).
 */
export class PriceChartGenerator {
  private ds: DataSource;
  private tradeGen: TradeEventGenerator;
  private interval: ReturnType<typeof setInterval> | null = null;

  constructor(ds: DataSource, tradeGen: TradeEventGenerator) {
    this.ds = ds;
    this.tradeGen = tradeGen;
  }

  start(): void {
    if (this.interval) return;
    this.emit();
    this.interval = setInterval(() => this.emit(), INTERVAL_MS);
  }

  stop(): void {
    if (this.interval) {
      clearInterval(this.interval);
      this.interval = null;
    }
  }

  private emit(): void {
    const tick: PriceTick = {
      price: this.tradeGen.currentPrice,
      timestamp: new Date().toISOString(),
    };
    this.ds.publish(EventType.PRICE_TICK, tick);
  }
}
