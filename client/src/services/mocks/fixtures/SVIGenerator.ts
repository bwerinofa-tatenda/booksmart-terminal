import type { DataSource } from '../../data-source/DataSource';
import { EventType } from '../../data-source/DataSource';
import type { SVIUpdate, SVIAlert } from '@/types/events';

const UPDATE_INTERVAL_MS = 3_000;
const INSTRUMENT = 'GCQ6';
const WINDOW_SECONDS = 300;
const BUCKET_DURATION_SECONDS = 30;

// Regimes the mock walks between. Mirrors the backend FLOW_REGIMES set,
// minus WARMING_UP (driven instead by the bucket warm-up count below).
type Regime = SVIUpdate['flow_regime'];
const REGIMES: Regime[] = [
  'NEUTRAL',
  'CHOPPY',
  'DRIFT_LONG',
  'DRIFT_SHORT',
  'TRENDING_LONG',
  'TRENDING_SHORT',
  'ABSORBING',
];

function regimeSign(regime: Regime): number {
  if (regime.endsWith('_LONG')) return 1;
  if (regime.endsWith('_SHORT')) return -1;
  return 0;
}

export class SVIGenerator {
  private ds: DataSource;
  private interval: ReturnType<typeof setInterval> | null = null;
  private bucketsCompleted = 0;
  private cumSignedVolume = 0;
  private pressureShort = 0;
  private currentRegime: Regime = 'NEUTRAL';

  constructor(ds: DataSource) {
    this.ds = ds;
  }

  start(): void {
    if (this.interval) return;
    this.emit();
    this.interval = setInterval(() => this.emit(), UPDATE_INTERVAL_MS);
  }

  stop(): void {
    if (this.interval) {
      clearInterval(this.interval);
      this.interval = null;
    }
  }

  private emit(): void {
    this.bucketsCompleted++;

    // Random walk the short-horizon signed pressure within [-1, 1], biased
    // toward the active regime's directional sign.
    const bias = regimeSign(this.currentRegime) * 0.15;
    this.pressureShort = Math.max(
      -1,
      Math.min(1, this.pressureShort + bias + (Math.random() - 0.5) * 0.2),
    );
    this.pressureShort = Math.round(this.pressureShort * 1000) / 1000;

    const bucketVolume = 300 + Math.floor(Math.random() * 1200);
    const signedImbalance =
      Math.round((this.pressureShort + (Math.random() - 0.5) * 0.2) * 1000) / 1000;
    this.cumSignedVolume += Math.round(signedImbalance * bucketVolume);

    const pressureLong = Math.round(this.pressureShort * 0.6 * 1000) / 1000;
    const pressureEma = Math.round(this.pressureShort * 0.8 * 1000) / 1000;

    const previousRegime = this.currentRegime;
    const nextRegime = this.pickRegime();
    this.currentRegime = nextRegime;

    const WARMUP_BUCKETS = 10;
    const flowRegime: Regime =
      this.bucketsCompleted < WARMUP_BUCKETS ? 'WARMING_UP' : nextRegime;

    const update: SVIUpdate = {
      instrument: INSTRUMENT,
      timestamp: new Date().toISOString(),
      bucket_volume: bucketVolume,
      buckets_completed: this.bucketsCompleted,
      bucket_duration_seconds: BUCKET_DURATION_SECONDS,
      signed_imbalance: signedImbalance,
      signed_pressure_short: this.pressureShort,
      signed_pressure_long: pressureLong,
      signed_pressure_ema: pressureEma,
      cum_signed_volume: this.cumSignedVolume,
      persistence_lag1: Math.round((Math.random() * 1.6 - 0.4) * 1000) / 1000,
      persistence_lag_k: Math.round((Math.random() * 1.4 - 0.4) * 1000) / 1000,
      run_length: 1 + Math.floor(Math.random() * 6),
      sign_flip_rate: Math.round(Math.random() * 0.5 * 1000) / 1000,
      imbalance_dispersion: Math.round((0.1 + Math.random() * 0.4) * 1000) / 1000,
      lead_corr_k: Math.round((Math.random() * 1.2 - 0.6) * 1000) / 1000,
      pressure_price_divergence: Math.round((Math.random() * 1.4 - 0.7) * 1000) / 1000,
      flow_regime: flowRegime,
      window_seconds: WINDOW_SECONDS,
      sample_count: Math.min(this.bucketsCompleted, WINDOW_SECONDS / BUCKET_DURATION_SECONDS),
      window_fill_pct: Math.min(
        1,
        Math.round(
          ((this.bucketsCompleted * BUCKET_DURATION_SECONDS) / WINDOW_SECONDS) * 1000,
        ) / 1000,
      ),
    };

    this.ds.publish(EventType.SVI, update);

    // Emit an alert only on a confirmed regime transition out of warm-up.
    if (flowRegime !== 'WARMING_UP' && nextRegime !== previousRegime) {
      const alert: SVIAlert = {
        instrument: INSTRUMENT,
        timestamp: update.timestamp,
        flow_regime: nextRegime,
        previous_regime: previousRegime,
        signed_pressure_short: this.pressureShort,
        persistence_lag1: update.persistence_lag1,
        message: `Flow regime ${previousRegime} → ${nextRegime} (pressure ${this.pressureShort.toFixed(2)})`,
        window_seconds: WINDOW_SECONDS,
      };
      this.ds.publish(EventType.SVI_ALERT, alert);
    }
  }

  private pickRegime(): Regime {
    // 75% chance to hold the current regime, otherwise hop to a neighbour.
    if (Math.random() < 0.75) return this.currentRegime;
    return REGIMES[Math.floor(Math.random() * REGIMES.length)];
  }
}
