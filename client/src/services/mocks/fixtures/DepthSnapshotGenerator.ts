import type { DataSource } from '../../data-source/DataSource';
import { EventType } from '../../data-source/DataSource';
import type { TradeEventGenerator } from './TradeEventGenerator';
import type { DepthSnapshotEvent, DepthLevel } from '@/types/events';
import { getSessionActivity } from '../sessionActivity';

const TICK_SIZE    = 0.10;
const LEVELS_EACH  = 20;   // bid levels below mid + ask levels above mid
const INTERVAL_MS  = 250;  // 4 FPS
const MAX_RESTING_ORDER_LEVELS = 10;

// Base volume at BBO (decays exponentially away from mid)
const BBO_VOLUME   = 3500;
const DECAY        = 0.72; // volume multiplier per tick away from BBO

// Wall parameters
const WALL_MIN_VOL = 8_000;
const WALL_MAX_VOL = 25_000;
const WALL_MIN_SEC = 10;
const WALL_MAX_SEC = 60;
// Base spawn chance per level per frame at session multiplier = 1.0.
// Scales with activity: more walls appear during the overlap, fewer
// when the tape is quiet.
const BASE_WALL_SPAWN_CHANCE = 0.02;

interface Wall {
  priceOffset: number;   // ticks from mid (negative = bid side, positive = ask side)
  side: 'bid' | 'ask';
  volume: number;
  expiresAt: number;     // Date.now() ms
}

function randInt(min: number, max: number): number {
  return min + Math.floor(Math.random() * (max - min + 1));
}

function roundToTick(price: number): number {
  return Math.round(price / TICK_SIZE) * TICK_SIZE;
}

function totalVolume(level: DepthLevel): number {
  return level.bs + level.as;
}

export function selectTopDepthLevels(
  levels: readonly DepthLevel[],
  maxLevels: number = MAX_RESTING_ORDER_LEVELS,
): DepthLevel[] {
  if (maxLevels <= 0) return [];
  if (levels.length <= maxLevels) {
    return [...levels].sort((a, b) => a.p - b.p);
  }
  return [...levels]
    .sort((a, b) => {
      const byVolume = totalVolume(b) - totalVolume(a);
      if (byVolume !== 0) return byVolume;
      return a.p - b.p;
    })
    .slice(0, maxLevels)
    .sort((a, b) => a.p - b.p);
}

export class DepthSnapshotGenerator {
  private ds: DataSource;
  private tradeGen: TradeEventGenerator;
  private interval: ReturnType<typeof setInterval> | null = null;
  private running = false;
  private walls: Wall[] = [];

  constructor(ds: DataSource, tradeGen: TradeEventGenerator) {
    this.ds = ds;
    this.tradeGen = tradeGen;
  }

  start(): void {
    if (this.running) return;
    this.running = true;
    this.interval = setInterval(() => this.emit(), INTERVAL_MS);
  }

  stop(): void {
    this.running = false;
    if (this.interval) {
      clearInterval(this.interval);
      this.interval = null;
    }
    this.walls = [];
  }

  private pruneWalls(): void {
    const now = Date.now();
    this.walls = this.walls.filter((w) => w.expiresAt > now);
  }

  private maybeSpawnWalls(mid: number): void {
    const activity = getSessionActivity();
    // Clamp so dead-session spawn chance stays non-zero and the peak
    // multiplier doesn't produce a wall at every level every frame.
    const spawnMult = Math.max(0.3, Math.min(2.5, activity.multiplier));
    const spawnChance = BASE_WALL_SPAWN_CHANCE * spawnMult;
    // Attempt to spawn a wall at each bid/ask tick level
    for (let i = 1; i <= LEVELS_EACH; i++) {
      if (Math.random() < spawnChance) {
        const side: 'bid' | 'ask' = Math.random() < 0.5 ? 'bid' : 'ask';
        const offset = side === 'bid' ? -i : i;
        const volume = randInt(WALL_MIN_VOL, WALL_MAX_VOL);
        const lifetimeMs = randInt(WALL_MIN_SEC, WALL_MAX_SEC) * 1000;
        this.walls.push({
          priceOffset: offset,
          side,
          volume,
          expiresAt: Date.now() + lifetimeMs,
        });
      }
    }
    void mid; // suppress unused warning — mid available for future use
  }

  private wallVolumeAt(tickOffset: number): number {
    let v = 0;
    for (const w of this.walls) {
      if (w.priceOffset === tickOffset) v += w.volume;
    }
    return v;
  }

  private emit(): void {
    this.pruneWalls();
    const mid = this.tradeGen.currentPrice;
    this.maybeSpawnWalls(mid);

    const levels: DepthLevel[] = [];

    // Bid levels: below mid
    for (let i = 1; i <= LEVELS_EACH; i++) {
      const price = roundToTick(mid - i * TICK_SIZE);
      const baseVol = Math.round(BBO_VOLUME * Math.pow(DECAY, i - 1));
      const jitter  = 0.80 + Math.random() * 0.40; // 0.80 – 1.20
      const wall    = this.wallVolumeAt(-i);
      const bs      = Math.round(baseVol * jitter) + wall;
      if (bs > 0) levels.push({ p: price, bs, as: 0 });
    }

    // Ask levels: above mid
    for (let i = 1; i <= LEVELS_EACH; i++) {
      const price = roundToTick(mid + i * TICK_SIZE);
      const baseVol = Math.round(BBO_VOLUME * Math.pow(DECAY, i - 1));
      const jitter  = 0.80 + Math.random() * 0.40;
      const wall    = this.wallVolumeAt(i);
      const as_     = Math.round(baseVol * jitter) + wall;
      if (as_ > 0) levels.push({ p: price, bs: 0, as: as_ });
    }

    const event: DepthSnapshotEvent = {
      // Phase 1: float unix-seconds with sub-second precision so the mock's
      // DEPTH_SNAPSHOT shape type-matches the live server contract. The
      // heatmap's adjustTime() monotonic guard needs sub-second resolution.
      t: Date.now() / 1000,
      mid,
      levels: selectTopDepthLevels(levels),
    };

    this.ds.publish(EventType.DEPTH_SNAPSHOT, event);
  }
}
