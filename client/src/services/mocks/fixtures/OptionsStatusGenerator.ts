import type { DataSource } from '../../data-source/DataSource';
import { EventType } from '../../data-source/DataSource';

const KEEPALIVE_INTERVAL_MS = 30_000;

interface OptionsStatusPayload {
  connected: boolean;
  message: string;
}

export class OptionsStatusGenerator {
  private ds: DataSource;
  private interval: ReturnType<typeof setInterval> | null = null;

  constructor(ds: DataSource) {
    this.ds = ds;
  }

  start(): void {
    if (this.interval) return;
    this.emit();
    this.interval = setInterval(() => this.emit(), KEEPALIVE_INTERVAL_MS);
  }

  stop(): void {
    if (this.interval) {
      clearInterval(this.interval);
      this.interval = null;
    }
  }

  private emit(): void {
    const payload: OptionsStatusPayload = {
      connected: true,
      message: 'Mock options feed',
    };
    this.ds.publish(EventType.OPTIONS_STATUS, payload);
  }
}
