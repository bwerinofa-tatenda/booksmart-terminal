import type { DataSource } from '../../data-source/DataSource';
import { EventType } from '../../data-source/DataSource';
import type {
  UOAEvent,
  UOASeverity,
  UOASignalType,
  UOABias,
} from '@/types/events';
import type { TradeEventGenerator } from './TradeEventGenerator';
import { sampleScaledCadence } from '../sessionActivity';

// Base cadence at session multiplier = 1.0. Options prints cluster
// around the US equity session — overlap/settle windows on GC track
// that, so we just reuse the same multiplier.
const UOA_BASE_EMIT_MIN_MS = 4_000;
const UOA_BASE_EMIT_MAX_MS = 8_000;
const STATUS_EMIT_INTERVAL_MS = 120_000;
const STRIKE_STEP = 5;
const MAX_STRIKE_OFFSET = 15;

const SEVERITY_WEIGHTS: Array<[UOASeverity, number]> = [
  ['LOW', 40],
  ['MEDIUM', 35],
  ['HIGH', 20],
  ['EXTREME', 5],
];

const SIGNAL_TYPE_WEIGHTS: Array<[UOASignalType, number]> = [
  ['BLOCK', 25],
  ['SPIKE', 35],
  ['UNUSUAL_RATIO', 25],
  ['ACCUMULATION', 15],
];

const DTE_WEIGHTS: Array<[number, number]> = [
  [0, 20],
  [1, 25],
  [2, 20],
  [3, 15],
  [4, 8],
  [5, 5],
  [6, 4],
  [7, 3],
];

function weightedPick<T>(weights: Array<[T, number]>): T {
  const total = weights.reduce((acc, [, w]) => acc + w, 0);
  let roll = Math.random() * total;
  for (const [value, w] of weights) {
    roll -= w;
    if (roll <= 0) return value;
  }
  return weights[weights.length - 1][0];
}

function randomRange(min: number, max: number): number {
  return min + Math.random() * (max - min);
}

function roundToStep(value: number, step: number): number {
  return Math.round(value / step) * step;
}

export class UOAGenerator {
  private ds: DataSource;
  private tradeGen: TradeEventGenerator;
  private emitTimer: ReturnType<typeof setTimeout> | null = null;
  private statusTimer: ReturnType<typeof setInterval> | null = null;
  private seq = 0;
  private degraded = false;

  constructor(ds: DataSource, tradeGen: TradeEventGenerator) {
    this.ds = ds;
    this.tradeGen = tradeGen;
  }

  start(): void {
    if (this.emitTimer || this.statusTimer) return;
    this.scheduleNext();
    this.statusTimer = setInterval(
      () => this.emitStatus(),
      STATUS_EMIT_INTERVAL_MS,
    );
  }

  stop(): void {
    if (this.emitTimer) {
      clearTimeout(this.emitTimer);
      this.emitTimer = null;
    }
    if (this.statusTimer) {
      clearInterval(this.statusTimer);
      this.statusTimer = null;
    }
  }

  private scheduleNext(): void {
    const delay = sampleScaledCadence(
      UOA_BASE_EMIT_MIN_MS,
      UOA_BASE_EMIT_MAX_MS,
    );
    this.emitTimer = setTimeout(() => {
      this.emitUOA();
      this.scheduleNext();
    }, delay);
  }

  private emitUOA(): void {
    this.seq++;
    const spot = this.tradeGen.currentPrice;
    const offsetSteps = Math.floor(
      (Math.random() * 2 - 1) * MAX_STRIKE_OFFSET,
    );
    const strike = roundToStep(spot, STRIKE_STEP) + offsetSteps * STRIKE_STEP;

    const optionType: UOAEvent['option_type'] =
      Math.random() < 0.5 ? 'CALL' : 'PUT';
    const signalType = weightedPick(SIGNAL_TYPE_WEIGHTS);
    const severity = weightedPick(SEVERITY_WEIGHTS);
    const dte = weightedPick(DTE_WEIGHTS);

    // Delta scales with ITM-ness. For calls, ITM when strike < spot.
    const itmness =
      optionType === 'CALL'
        ? (spot - strike) / (spot * 0.02)
        : (strike - spot) / (spot * 0.02);
    const clampedItmness = Math.max(-1, Math.min(1, itmness));
    const deltaMagnitude = 0.1 + (clampedItmness + 1) * 0.4;
    const delta =
      optionType === 'CALL' ? deltaMagnitude : -deltaMagnitude;

    // Bias: calls typically bullish, puts typically bearish, but small chance of neutral.
    let bias: UOABias;
    const biasRoll = Math.random();
    if (biasRoll < 0.15) {
      bias = 'NEUTRAL';
    } else if (optionType === 'CALL') {
      bias = biasRoll < 0.9 ? 'BULLISH' : 'BEARISH';
    } else {
      bias = biasRoll < 0.9 ? 'BEARISH' : 'BULLISH';
    }

    // Volume scales with severity.
    const severityMultiplier: Record<UOASeverity, number> = {
      LOW: 1,
      MEDIUM: 3,
      HIGH: 8,
      EXTREME: 20,
    };
    const baseVolume = 50 + Math.floor(Math.random() * 400);
    const volume = Math.floor(baseVolume * severityMultiplier[severity]);

    // Premium: rough approximation using volume × per-contract cost (strike × 0.005).
    const perContract = Math.max(5, strike * 0.005 * (1 + Math.random()));
    const premium = Math.round(volume * perContract * 100);

    const advMultiple =
      severity === 'EXTREME'
        ? randomRange(8, 25)
        : severity === 'HIGH'
          ? randomRange(4, 10)
          : severity === 'MEDIUM'
            ? randomRange(2, 5)
            : randomRange(1, 2.5);

    const event: UOAEvent = {
      event_id: `mock-uoa-${this.seq}`,
      timestamp: new Date().toISOString(),
      strike,
      strike_display: strike.toFixed(0),
      option_type: optionType,
      signal_type: signalType,
      volume,
      delta: Math.round(delta * 100) / 100,
      bias,
      premium,
      severity,
      adv_multiple: Math.round(advMultiple * 10) / 10,
      dte,
      details: this.buildDetails(signalType, severity, advMultiple),
    };

    this.ds.publish(EventType.UOA, event);
  }

  private buildDetails(
    signalType: UOASignalType,
    severity: UOASeverity,
    advMultiple: number,
  ): string {
    const advLabel = `${advMultiple.toFixed(1)}x ADV`;
    switch (signalType) {
      case 'BLOCK':
        return `${severity} block print at ${advLabel}`;
      case 'SPIKE':
        return `${severity} volume spike (${advLabel})`;
      case 'UNUSUAL_RATIO':
        return `Unusual volume/OI ratio — ${advLabel}`;
      case 'ACCUMULATION':
        return `Sustained accumulation detected (${advLabel})`;
    }
  }

  private emitStatus(): void {
    this.degraded = !this.degraded;
    this.ds.publish(EventType.UOA_STATUS, {
      degraded: this.degraded,
      message: this.degraded
        ? 'Volume-spike mode: block trades unavailable'
        : 'All UOA signal paths online',
    });
  }
}
