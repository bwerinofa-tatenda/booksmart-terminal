import type { DataSource } from '../../data-source/DataSource';
import { EventType } from '../../data-source/DataSource';
import type { TradeEventGenerator } from './TradeEventGenerator';
import type { LiquidityMarkerEvent, LiquidityKeyLevelEvent } from '@/types/events';
import { sampleScaledCadence } from '../sessionActivity';

const TICK_SIZE = 0.1;

// Base cadence at session multiplier = 1.0. Actual delay is divided
// by the live session activity multiplier so markers cluster during
// the London/NY overlap and thin out overnight.
const MARKER_BASE_MIN_MS = 8_000;
const MARKER_BASE_MAX_MS = 20_000;

const KEY_LEVEL_BASE_MIN_MS = 45_000;
const KEY_LEVEL_BASE_MAX_MS = 120_000;

const ROLES: LiquidityKeyLevelEvent['role'][] = ['support', 'resistance'];
const KEY_LEVEL_TYPES: LiquidityKeyLevelEvent['event_type'][] = [
  'NEW_LEVEL',
  'LEVEL_REMOVED',
  'LEVEL_STRENGTHENED',
];

function randInt(min: number, max: number): number {
  return min + Math.floor(Math.random() * (max - min + 1));
}

function roundToTick(price: number): number {
  return Math.round(price / TICK_SIZE) * TICK_SIZE;
}

export class LiquidityGenerator {
  private ds: DataSource;
  private tradeGen: TradeEventGenerator;
  private markerTimeout: ReturnType<typeof setTimeout> | null = null;
  private keyLevelTimeout: ReturnType<typeof setTimeout> | null = null;
  private running = false;

  constructor(ds: DataSource, tradeGen: TradeEventGenerator) {
    this.ds = ds;
    this.tradeGen = tradeGen;
  }

  start(): void {
    if (this.running) return;
    this.running = true;
    this.scheduleMarker();
    this.scheduleKeyLevel();
  }

  stop(): void {
    this.running = false;
    if (this.markerTimeout) {
      clearTimeout(this.markerTimeout);
      this.markerTimeout = null;
    }
    if (this.keyLevelTimeout) {
      clearTimeout(this.keyLevelTimeout);
      this.keyLevelTimeout = null;
    }
  }

  /* ── Marker events ────────────────────────────────────── */

  private scheduleMarker(): void {
    if (!this.running) return;
    const delay = sampleScaledCadence(MARKER_BASE_MIN_MS, MARKER_BASE_MAX_MS);
    this.markerTimeout = setTimeout(() => this.emitMarker(), delay);
  }

  private emitMarker(): void {
    const price = this.tradeGen.currentPrice;
    const offsetTicks = randInt(-10, 10);
    const priceLevel = roundToTick(price + offsetTicks * TICK_SIZE);

    const side: 'BUY' | 'SELL' = Math.random() < 0.5 ? 'BUY' : 'SELL';
    const eventType: 'INCREASE' | 'DECREASE' = Math.random() < 0.55 ? 'INCREASE' : 'DECREASE';
    const volumeDelta = (Math.random() < 0.5 ? -1 : 1) * randInt(500, 5000);
    const liquidityBefore = randInt(2000, 15000);
    const liquidityAfter = Math.max(0, liquidityBefore + volumeDelta);

    const event: LiquidityMarkerEvent = {
      price_level: priceLevel,
      volume_delta: volumeDelta,
      event_type: eventType,
      side,
      bbo_distance_ticks: Math.abs(offsetTicks),
      liquidity_before: liquidityBefore,
      liquidity_after: liquidityAfter,
    };

    this.ds.publish(EventType.LIQUIDITY_MARKER, event);
    this.scheduleMarker();
  }

  /* ── Key-level events ─────────────────────────────────── */

  private scheduleKeyLevel(): void {
    if (!this.running) return;
    const delay = sampleScaledCadence(
      KEY_LEVEL_BASE_MIN_MS,
      KEY_LEVEL_BASE_MAX_MS,
    );
    this.keyLevelTimeout = setTimeout(() => this.emitKeyLevel(), delay);
  }

  private emitKeyLevel(): void {
    const price = this.tradeGen.currentPrice;
    const distanceTicks = randInt(2, 20);
    const direction = Math.random() < 0.5 ? 1 : -1;
    const priceZone = roundToTick(price + direction * distanceTicks * TICK_SIZE);

    const role = ROLES[randInt(0, ROLES.length - 1)];
    const eventType = KEY_LEVEL_TYPES[randInt(0, KEY_LEVEL_TYPES.length - 1)];

    const event: LiquidityKeyLevelEvent = {
      price_zone: priceZone,
      zone_width_ticks: randInt(2, 8),
      avg_volume: randInt(1000, 12000),
      role,
      event_type: eventType,
      persistence_pct: Math.round(Math.random() * 100) / 100, // 0.00–1.00
      distance_ticks: distanceTicks,
    };

    this.ds.publish(EventType.LIQUIDITY_KEY_LEVEL, event);
    this.scheduleKeyLevel();
  }
}
