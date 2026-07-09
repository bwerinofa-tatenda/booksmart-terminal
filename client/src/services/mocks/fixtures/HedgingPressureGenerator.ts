import type { DataSource } from '../../data-source/DataSource';
import { EventType } from '../../data-source/DataSource';
import type { HedgingPressureUpdate } from '@/types/events';
import { isDemoMode } from '../demoMode';

// Normal cadence is 15 min (dealer positioning doesn't whip around
// intraday). In demo mode we collapse it to 30 s so the header regime
// label and walls visibly cycle during the ~10 min demo window.
const SESSION_INTERVAL_MS = 900_000; // 15 minutes
const DEMO_INTERVAL_MS = 30_000;     // 30 seconds
const REGIMES = ['RISK_ON', 'RISK_OFF', 'TRANSITION', 'SQUEEZE'];

const NARRATIVES = [
  'Dealer gamma exposure is net-short; expect amplified moves.',
  'Call wall at $CALL acts as a magnet. Put support at $PUT.',
  'Hedging flows are balanced — no strong directional pressure.',
  'Significant put hedging detected; downside protection building.',
  'Gamma squeeze risk elevated. Call wall proximity increasing.',
  'Options market makers are long gamma — expect mean reversion.',
];

export class HedgingPressureGenerator {
  private ds: DataSource;
  private interval: ReturnType<typeof setInterval> | null = null;
  private score = 0;
  private regime = REGIMES[0];
  private regimeIntensity = 0.5;
  private callWall = 4900;
  private putWall = 4800;

  constructor(ds: DataSource) {
    this.ds = ds;
  }

  start(): void {
    if (this.interval) return;
    this.emit(); // emit immediately so the header shows data on load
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
    // Random walk with mean reversion (very slow: 15 min interval)
    // Larger step size since each tick represents a substantial time jump
    const drift = -this.score * 0.15;
    this.score = Math.max(
      -1,
      Math.min(1, this.score + drift + (Math.random() - 0.5) * 0.5),
    );
    this.score = Math.round(this.score * 100) / 100;

    let direction: HedgingPressureUpdate['direction'] = 'NEUTRAL';
    if (this.score > 0.25) direction = 'BULLISH';
    else if (this.score < -0.25) direction = 'BEARISH';

    // Evolve strikes via drift (±15 per tick — meaningful shift each 15 min)
    this.callWall = Math.round(
      Math.max(4860, Math.min(4970, this.callWall + (Math.random() - 0.5) * 30)),
    );
    this.putWall = Math.round(
      Math.max(4730, Math.min(4840, this.putWall + (Math.random() - 0.5) * 30)),
    );

    // Evolve regime intensity (±0.15 per tick)
    this.regimeIntensity = Math.max(
      0,
      Math.min(1, this.regimeIntensity + (Math.random() - 0.5) * 0.3),
    );
    this.regimeIntensity = Math.round(this.regimeIntensity * 100) / 100;

    // ~25% chance to transition regime each 15-min tick
    if (Math.random() < 0.25) {
      this.regime = REGIMES[Math.floor(Math.random() * REGIMES.length)];
    }

    const narrative = NARRATIVES[Math.floor(Math.random() * NARRATIVES.length)]
      .replace('$CALL', String(this.callWall))
      .replace('$PUT', String(this.putWall));

    const event: HedgingPressureUpdate = {
      score: this.score,
      direction,
      regime: this.regime,
      regime_intensity: this.regimeIntensity,
      call_wall_strike: this.callWall,
      put_wall_strike: this.putWall,
      narrative,
      timestamp: new Date().toISOString(),
    };

    this.ds.publish(EventType.HEDGING_PRESSURE, event);
  }
}
