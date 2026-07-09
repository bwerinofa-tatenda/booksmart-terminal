import type { DataSource } from '../../data-source/DataSource';
import { EventType } from '../../data-source/DataSource';
import type { TimeframeData, DeltaUpdate } from '@/types/events';
import { isDemoMode } from '../demoMode';

// Normal cadence is 5 min (each tick represents a meaningful CVD
// refresh). In demo mode we compress to 20 s so the CVD bars and
// alignment label visibly churn during the demo window.
const SESSION_INTERVAL_MS = 300_000; // 5 minutes
const DEMO_INTERVAL_MS = 20_000;     // 20 seconds

const BIASES = ['BULLISH', 'BEARISH', 'NEUTRAL'];

function randInt(min: number, max: number): number {
  return min + Math.floor(Math.random() * (max - min + 1));
}

/** Clamp a number between min and max */
function clamp(val: number, min: number, max: number): number {
  return Math.max(min, Math.min(max, val));
}

function initTimeframe(scale: number): TimeframeData {
  const buyVol = randInt(500, 5000) * scale;
  const sellVol = randInt(500, 5000) * scale;
  const delta = buyVol - sellVol;
  const total = buyVol + sellVol || 1;
  return {
    delta,
    buy_volume: buyVol,
    sell_volume: sellVol,
    imbalance: Math.round((delta / total) * 100) / 100,
    delta_rate: Math.round(delta / (scale * 5)),
    bias: BIASES[randInt(0, 2)],
    trade_count: randInt(50, 500) * scale,
    returns_pct: Math.round((Math.random() - 0.5) * 2 * 100) / 100,
  };
}

/** Evolve an existing timeframe via perturbations.
 *  Delta ticks every 5 min (slow-moving) so perturbations are sized
 *  to produce meaningful change between each update. */
function evolveTimeframe(prev: TimeframeData, scale: number): TimeframeData {
  // Perturb volumes by ±15% per tick (slow data — 1 tick / 5 min)
  const buyVol = clamp(
    Math.round(prev.buy_volume * (1 + (Math.random() - 0.5) * 0.3)),
    100 * scale,
    10000 * scale,
  );
  const sellVol = clamp(
    Math.round(prev.sell_volume * (1 + (Math.random() - 0.5) * 0.3)),
    100 * scale,
    10000 * scale,
  );
  const delta = buyVol - sellVol;
  const total = buyVol + sellVol || 1;

  // Perturb returns_pct by ±0.25 per tick
  const returnsPct = clamp(
    Math.round((prev.returns_pct + (Math.random() - 0.5) * 0.5) * 100) / 100,
    -2,
    2,
  );

  let bias: string;
  if (delta > total * 0.1) bias = 'BULLISH';
  else if (delta < -total * 0.1) bias = 'BEARISH';
  else bias = 'NEUTRAL';

  return {
    delta,
    buy_volume: buyVol,
    sell_volume: sellVol,
    imbalance: Math.round((delta / total) * 100) / 100,
    delta_rate: Math.round(delta / (scale * 5)),
    bias,
    trade_count: prev.trade_count + randInt(-20, 40) * scale,
    returns_pct: returnsPct,
  };
}

const TF_SCALES: Record<string, number> = {
  '5m': 1, '10m': 2, '15m': 3, '30m': 6, '1h': 12, '4h': 48,
};

export class DeltaGenerator {
  private ds: DataSource;
  private interval: ReturnType<typeof setInterval> | null = null;
  private sessionCvd = 0;
  private tfState: Record<string, TimeframeData> | null = null;

  constructor(ds: DataSource) {
    this.ds = ds;
  }

  start(): void {
    if (this.interval) return;
    this.emit();
    const interval = isDemoMode() ? DEMO_INTERVAL_MS : SESSION_INTERVAL_MS;
    this.interval = setInterval(() => this.emit(), interval);
  }

  stop(): void {
    if (this.interval) {
      clearInterval(this.interval);
      this.interval = null;
    }
  }

  private emit(): void {
    // Seed on first call, then evolve
    if (!this.tfState) {
      this.tfState = {} as Record<string, TimeframeData>;
      for (const [key, scale] of Object.entries(TF_SCALES)) {
        this.tfState[key] = initTimeframe(scale);
      }
    } else {
      for (const [key, scale] of Object.entries(TF_SCALES)) {
        this.tfState[key] = evolveTimeframe(this.tfState[key], scale);
      }
    }

    this.sessionCvd += this.tfState['5m'].delta;

    // Derive alignment from majority bias
    const biases = Object.values(this.tfState).map((tf) => tf.bias);
    const bullish = biases.filter((b) => b === 'BULLISH').length;
    const bearish = biases.filter((b) => b === 'BEARISH').length;
    let alignment: DeltaUpdate['alignment'] = 'MIXED';
    if (bullish >= 4) alignment = 'ALIGNED_BULLISH';
    else if (bearish >= 4) alignment = 'ALIGNED_BEARISH';

    const event: DeltaUpdate = {
      instrument: 'GCM5',
      timestamp: new Date().toISOString(),
      timeframes: {
        '5m': this.tfState['5m'],
        '10m': this.tfState['10m'],
        '15m': this.tfState['15m'],
        '30m': this.tfState['30m'],
        '1h': this.tfState['1h'],
        '4h': this.tfState['4h'],
      },
      session_cvd: this.sessionCvd,
      alignment,
      alignment_score: Math.round(Math.random() * 100) / 100,
    };

    this.ds.publish(EventType.DELTA, event);
  }
}
