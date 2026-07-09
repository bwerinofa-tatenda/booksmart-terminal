import type { DataSource } from '../../data-source/DataSource';
import { EventType } from '../../data-source/DataSource';
import type { TradeEventGenerator } from './TradeEventGenerator';
import type { SignalModel, SignalUpdated } from '@/types/events';

const NEW_SIGNAL_MIN_MS = 20_000;
const NEW_SIGNAL_MAX_MS = 60_000;
const UPDATE_MIN_MS = 8_000;
const UPDATE_MAX_MS = 25_000;

const KILLZONES = ['NY1', 'NY2', 'NY3', 'LON1', 'LON2', 'ASIA1', 'ASIA2'];
const REASONING = [
  'Delta divergence detected with strong buy-side absorption at key support.',
  'VPIN spike + sell-program regime suggests short-term downside.',
  'Liquidity stacking above resistance with bullish hedging pressure alignment.',
  'Multi-timeframe delta alignment bearish. Key level broken with momentum.',
  'Absorption event at put wall with rising VPIN — expecting reversal.',
  'Program detection flipped to buy. Gamma squeeze conditions forming.',
];

let signalSeq = 0;

export class SignalGenerator {
  private ds: DataSource;
  private tradeGen: TradeEventGenerator;
  private newSignalTimeout: ReturnType<typeof setTimeout> | null = null;
  private updateTimeout: ReturnType<typeof setTimeout> | null = null;
  private running = false;
  private activeSignalIds: string[] = [];

  constructor(ds: DataSource, tradeGen: TradeEventGenerator) {
    this.ds = ds;
    this.tradeGen = tradeGen;
  }

  start(): void {
    if (this.running) return;
    this.running = true;
    // Emit a first signal quickly so the panel isn't empty
    this.newSignalTimeout = setTimeout(() => this.emitNewSignal(), 2_000);
    this.scheduleUpdate();
  }

  stop(): void {
    this.running = false;
    if (this.newSignalTimeout) {
      clearTimeout(this.newSignalTimeout);
      this.newSignalTimeout = null;
    }
    if (this.updateTimeout) {
      clearTimeout(this.updateTimeout);
      this.updateTimeout = null;
    }
  }

  private scheduleNewSignal(): void {
    if (!this.running) return;
    const delay = NEW_SIGNAL_MIN_MS + Math.random() * (NEW_SIGNAL_MAX_MS - NEW_SIGNAL_MIN_MS);
    this.newSignalTimeout = setTimeout(() => this.emitNewSignal(), delay);
  }

  private scheduleUpdate(): void {
    if (!this.running) return;
    const delay = UPDATE_MIN_MS + Math.random() * (UPDATE_MAX_MS - UPDATE_MIN_MS);
    this.updateTimeout = setTimeout(() => this.emitUpdate(), delay);
  }

  private emitNewSignal(): void {
    signalSeq++;
    const price = this.tradeGen.currentPrice;
    const signalType: 'LONG' | 'SHORT' = Math.random() < 0.5 ? 'LONG' : 'SHORT';
    const dir = signalType === 'LONG' ? 1 : -1;

    const signal: SignalModel = {
      signal_id: `sig-${signalSeq}`,
      instrument: 'GCM5',
      signal_type: signalType,
      timestamp: new Date().toISOString(),
      entry_price: price,
      targets: [
        { label: 'T1', price: Math.round((price + dir * 2) * 10) / 10, hit: false },
        { label: 'T2', price: Math.round((price + dir * 5) * 10) / 10, hit: false },
        { label: 'T3', price: Math.round((price + dir * 10) * 10) / 10, hit: false },
      ],
      stop_loss: Math.round((price - dir * 4) * 10) / 10,
      status: 'ACTIVE',
      bias_reasoning: REASONING[Math.floor(Math.random() * REASONING.length)],
      killzone: KILLZONES[Math.floor(Math.random() * KILLZONES.length)],
      ai_provider: 'OpenAI',
      ai_model: 'gpt-4o',
    };

    this.activeSignalIds.push(signal.signal_id);
    // Keep pool manageable
    if (this.activeSignalIds.length > 10) {
      this.activeSignalIds = this.activeSignalIds.slice(-10);
    }

    this.ds.publish(EventType.SIGNAL_CREATED, signal);
    this.scheduleNewSignal();
  }

  private emitUpdate(): void {
    if (this.activeSignalIds.length > 0) {
      const idx = Math.floor(Math.random() * this.activeSignalIds.length);
      const signalId = this.activeSignalIds[idx];

      const updateTypes: SignalUpdated['update_type'][] = [
        'CONFIRMATION',
        'TARGET_HIT',
        'INVALIDATION',
        'STOP_HIT',
      ];
      const updateType = updateTypes[Math.floor(Math.random() * updateTypes.length)];

      const event: SignalUpdated = {
        signal_id: signalId,
        update_type: updateType,
      };

      if (updateType === 'TARGET_HIT') {
        event.target_index = Math.floor(Math.random() * 3);
      }

      // Remove from active pool if invalidated or stopped
      if (updateType === 'INVALIDATION' || updateType === 'STOP_HIT') {
        this.activeSignalIds.splice(idx, 1);
      }

      this.ds.publish(EventType.SIGNAL_UPDATED, event);
    }

    this.scheduleUpdate();
  }
}
