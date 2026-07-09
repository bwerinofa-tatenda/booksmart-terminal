import type { DataSource } from '../../data-source/DataSource';
import { EventType } from '../../data-source/DataSource';
import type { ProgramDetectionEvent } from '@/types/events';

const INTERVAL_MS = 5_000;
const REGIMES: ProgramDetectionEvent['regime'][] = ['BUY_PROGRAM', 'SELL_PROGRAM', 'NEUTRAL'];

function randInt(min: number, max: number): number {
  return min + Math.floor(Math.random() * (max - min + 1));
}

export class ProgramDetectionGenerator {
  private ds: DataSource;
  private interval: ReturnType<typeof setInterval> | null = null;
  private currentRegime: ProgramDetectionEvent['regime'] = 'NEUTRAL';
  private durationSeconds = 0;
  private confidence = 0.15;
  private ofiZscore = 0;
  private cumulativeVolume = 0;

  constructor(ds: DataSource) {
    this.ds = ds;
  }

  start(): void {
    if (this.interval) return;
    this.emit(); // emit immediately
    this.interval = setInterval(() => this.emit(), INTERVAL_MS);
  }

  stop(): void {
    if (this.interval) {
      clearInterval(this.interval);
      this.interval = null;
    }
  }

  private emit(): void {
    const previousRegime = this.currentRegime;

    // ~15% chance to switch regime each tick
    if (Math.random() < 0.15) {
      this.currentRegime = REGIMES[Math.floor(Math.random() * REGIMES.length)];
      this.durationSeconds = 0;
    }

    this.durationSeconds += INTERVAL_MS / 1000;

    // Evolve confidence via ±5% random walk (5 s interval, ~12 ticks/min)
    const confDelta = (Math.random() - 0.5) * 0.10; // ±5%
    if (this.currentRegime === 'NEUTRAL') {
      this.confidence = Math.max(0, Math.min(0.35, this.confidence + confDelta));
    } else {
      this.confidence = Math.max(0.4, Math.min(1, this.confidence + confDelta));
    }
    this.confidence = Math.round(this.confidence * 100) / 100;

    // Evolve OFI Z-score via ±0.15 random walk
    this.ofiZscore += (Math.random() - 0.5) * 0.3; // ±0.15
    this.ofiZscore = Math.max(-3, Math.min(3, this.ofiZscore));
    this.ofiZscore = Math.round(this.ofiZscore * 100) / 100;

    // Accumulate volume instead of randomizing
    this.cumulativeVolume += randInt(200, 5000);

    const event: ProgramDetectionEvent = {
      regime: this.currentRegime,
      confidence: this.confidence,
      ofi_zscore: this.ofiZscore,
      method: 'THRESHOLD',
      cumulative_volume: this.cumulativeVolume,
      duration_seconds: this.durationSeconds,
      previous_regime: previousRegime,
    };

    this.ds.publish(EventType.PROGRAM_DETECTION, event);
  }
}
