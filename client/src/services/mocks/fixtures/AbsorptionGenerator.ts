import type { DataSource } from '../../data-source/DataSource';
import { EventType } from '../../data-source/DataSource';
import type { TradeEventGenerator } from './TradeEventGenerator';
import type { AbsorptionEvent } from '@/types/events';
import { sampleScaledCadence } from '../sessionActivity';

// Base cadence at session multiplier = 1.0. Absorption is rare in
// real markets (a handful per hour on a liquid instrument); session
// activity modulates the cooldown so clusters appear around peak hours.
const BASE_MIN_COOLDOWN_MS = 30_000; // 30 seconds
const BASE_MAX_COOLDOWN_MS = 90_000; // 90 seconds

export class AbsorptionGenerator {
  private ds: DataSource;
  private tradeGen: TradeEventGenerator;
  private timeout: ReturnType<typeof setTimeout> | null = null;
  private running = false;

  constructor(ds: DataSource, tradeGen: TradeEventGenerator) {
    this.ds = ds;
    this.tradeGen = tradeGen;
  }

  start(): void {
    if (this.running) return;
    this.running = true;
    this.scheduleNext();
  }

  stop(): void {
    this.running = false;
    if (this.timeout) {
      clearTimeout(this.timeout);
      this.timeout = null;
    }
  }

  private scheduleNext(): void {
    if (!this.running) return;
    const delay = sampleScaledCadence(
      BASE_MIN_COOLDOWN_MS,
      BASE_MAX_COOLDOWN_MS,
    );
    this.timeout = setTimeout(() => this.emit(), delay);
  }

  private emit(): void {
    const price = this.tradeGen.currentPrice;
    const side: 'BUY' | 'SELL' = Math.random() < 0.5 ? 'BUY' : 'SELL';
    const volume = 50 + Math.floor(Math.random() * 450); // 50–500 lots
    const aggressorTrades = 5 + Math.floor(Math.random() * 45); // 5–50
    const timeWindowMs = 500 + Math.floor(Math.random() * 4500); // 0.5–5s
    const priceImpact =
      Math.round((Math.random() * 2 - 1) * 10) / 10; // ±1.0 in 0.1 steps

    const event: AbsorptionEvent = {
      price_level: price,
      volume,
      side,
      timestamp: new Date().toISOString(),
      time_window_ms: timeWindowMs,
      aggressor_trades: aggressorTrades,
      detection_method: 'AUTO',
      threshold_used: 0.7 + Math.random() * 0.25, // 0.70–0.95
      price_impact: priceImpact,
    };

    this.ds.publish(EventType.ABSORPTION, event);
    this.scheduleNext();
  }
}
