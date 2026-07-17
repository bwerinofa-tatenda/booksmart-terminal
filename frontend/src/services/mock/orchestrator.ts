/**
 * Drives live mock emission across products (§5 P2). Emits EVERY contract event
 * type on a cadence, occasionally emitting the pinned degraded variants. Seeded
 * per `{product, event}` for reproducibility. `start`/`stop` are idempotent
 * (StrictMode double-mount safe).
 *
 * Serves GC + NQ (full) and ES (peek) under mock, regardless of registry
 * `enabled` (§5 P2). `VITE_MOCK_DEMO_MODE` accelerates cadence.
 */

import type { ProductId } from '../../products/registry';
import type { ContractEventType } from '../../types/events';
import type { MockDataSource } from '../datasource/MockDataSource';
import {
  degradedCobSnapshot,
  degradedDelta,
  degradedOptionsLadder,
  degradedOptionsStatus,
  degradedRegimeUpdate,
  degradedUoaStatus,
} from './fixtures/degraded';
import { buildEvent, buildHello } from './fixtures/events';
import { seededStream, type Rng } from './prng';

const FAST_EVENTS: ContractEventType[] = ['PRICE_TICK', 'TRADE'];
const MID_EVENTS: ContractEventType[] = [
  'DELTA',
  'SVI',
  'COB_SNAPSHOT',
  'OPTIONS_LADDER',
  'REGIME_UPDATE',
  'LIQUIDITY_MARKER',
  'LIQUIDITY_KEY_LEVEL',
];
const SLOW_EVENTS: ContractEventType[] = [
  'SVI_ALERT',
  'ABSORPTION',
  'SWEEP',
  'LARGE_TRADE',
  'LARGE_TRADE_FT',
  'VOLUME_PROFILE',
  'LEVEL_REACTION',
  'SIGNAL_CREATED',
  'SIGNAL_UPDATED',
  'MARKET_BRIEF',
  'MARKET_HOLIDAY',
  'UOA',
  'DEPTH_SNAPSHOT',
  'OPTIONS_STATUS',
  'UOA_STATUS',
  'ECONOMIC_CALENDAR',
  'HEDGING_PRESSURE',
  'KILLZONE_UPDATE',
  // P14: confirmed regime transitions are rare — emit on the slow cadence so the ribbon
  // shows live appends (dedup against the hydrated 24h) without flooding.
  'REGIME_TRANSITION',
];

/** Under mock, serve the active-eligible products + the ES peek sibling. */
export const MOCK_SERVED_PRODUCTS: readonly ProductId[] = ['gc', 'nq', 'es'];

export interface MockOrchestratorOptions {
  products?: readonly ProductId[];
  demo?: boolean;
}

export class MockOrchestrator {
  private readonly ds: MockDataSource;
  private readonly products: readonly ProductId[];
  private readonly demo: boolean;
  private readonly rngs = new Map<string, Rng>();
  private timers: ReturnType<typeof setInterval>[] = [];
  private degradedTick = 0;
  private started = false;

  constructor(ds: MockDataSource, options: MockOrchestratorOptions = {}) {
    this.ds = ds;
    this.products = options.products ?? MOCK_SERVED_PRODUCTS;
    this.demo = options.demo ?? false;
  }

  private rng(product: ProductId, event: string): Rng {
    const key = `${product}:${event}`;
    let r = this.rngs.get(key);
    if (!r) {
      r = seededStream(product, event);
      this.rngs.set(key, r);
    }
    return r;
  }

  private emit(product: ProductId, event: ContractEventType): void {
    this.ds.emit(product, event, buildEvent(event, product, this.rng(product, event)));
  }

  private emitMid(product: ProductId): void {
    for (const event of MID_EVENTS) {
      // Occasionally surface degraded nested states (exercise the "—" paths).
      const r = this.rng(product, event);
      const degraded = this.degradedTick % 7 === 0;
      if (degraded && event === 'OPTIONS_LADDER') {
        this.ds.emit(product, event, degradedOptionsLadder(product, r));
      } else if (degraded && event === 'REGIME_UPDATE') {
        this.ds.emit(product, event, degradedRegimeUpdate(product, r));
      } else if (degraded && event === 'COB_SNAPSHOT') {
        this.ds.emit(product, event, degradedCobSnapshot(product, r));
      } else if (degraded && event === 'DELTA') {
        this.ds.emit(product, event, degradedDelta(product, r));
      } else {
        this.emit(product, event);
      }
    }
    this.degradedTick += 1;
  }

  private emitSlow(product: ProductId): void {
    for (const event of SLOW_EVENTS) {
      if (this.degradedTick % 5 === 0 && event === 'UOA_STATUS') {
        this.ds.emit(product, event, degradedUoaStatus());
      } else if (this.degradedTick % 5 === 0 && event === 'OPTIONS_STATUS') {
        this.ds.emit(product, event, degradedOptionsStatus());
      } else {
        this.emit(product, event);
      }
    }
  }

  start(): void {
    if (this.started) return;
    this.started = true;

    const fastMs = this.demo ? 120 : 250;
    const midMs = this.demo ? 400 : 1000;
    const slowMs = this.demo ? 1200 : 3000;

    for (const product of this.products) {
      this.ds.emit(product, 'HELLO', buildHello(product));
    }

    this.timers.push(
      setInterval(() => {
        for (const product of this.products) for (const event of FAST_EVENTS) this.emit(product, event);
      }, fastMs),
    );
    this.timers.push(
      setInterval(() => {
        for (const product of this.products) this.emitMid(product);
      }, midMs),
    );
    this.timers.push(
      setInterval(() => {
        for (const product of this.products) this.emitSlow(product);
      }, slowMs),
    );
  }

  stop(): void {
    for (const t of this.timers) clearInterval(t);
    this.timers = [];
    this.started = false;
  }
}
