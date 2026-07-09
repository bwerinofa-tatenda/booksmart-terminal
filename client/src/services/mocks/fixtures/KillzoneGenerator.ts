import type { DataSource } from '../../data-source/DataSource';
import { EventType } from '../../data-source/DataSource';
import type { KillzoneActivated, KillzoneDeactivated } from '@/types/events';

// Killzone schedule (UTC times).  The generator checks every 30 s whether a
// new killzone should be activated or an existing one deactivated based on
// wall-clock time.  For demo purposes, if no real killzone is active we emit
// a synthetic one so the header always shows something.

interface KillzoneSpec {
  name: string;
  startHour: number;
  startMin: number;
  endHour: number;
  endMin: number;
}

const KILLZONES: KillzoneSpec[] = [
  { name: 'ASIA1', startHour: 0,  startMin: 0,  endHour: 0,  endMin: 40 },
  { name: 'ASIA2', startHour: 1,  startMin: 30, endHour: 2,  endMin: 50 },
  { name: 'LON1',  startHour: 7,  startMin: 0,  endHour: 8,  endMin: 0  },
  { name: 'LON2',  startHour: 8,  startMin: 0,  endHour: 9,  endMin: 0  },
  { name: 'LON3',  startHour: 9,  startMin: 0,  endHour: 10, endMin: 0  },
  { name: 'LON4',  startHour: 10, startMin: 0,  endHour: 11, endMin: 0  },
  { name: 'NY1',   startHour: 13, startMin: 30, endHour: 14, endMin: 30 },
  { name: 'NY2',   startHour: 14, startMin: 30, endHour: 15, endMin: 30 },
  { name: 'NY3',   startHour: 15, startMin: 30, endHour: 16, endMin: 30 },
  { name: 'NY4',   startHour: 16, startMin: 30, endHour: 17, endMin: 30 },
  { name: 'NY5',   startHour: 17, startMin: 30, endHour: 18, endMin: 30 },
  { name: 'NY6',   startHour: 18, startMin: 30, endHour: 19, endMin: 30 },
];

function pad2(n: number): string {
  return String(n).padStart(2, '0');
}

function toHHMM(h: number, m: number): string {
  return `${pad2(h)}:${pad2(m)}`;
}

const CHECK_INTERVAL_MS = 600_000; // 10 minutes

export class KillzoneGenerator {
  private ds: DataSource;
  private interval: ReturnType<typeof setInterval> | null = null;
  private activeKillzone: string | null = null;
  private emittedFallback = false;

  constructor(ds: DataSource) {
    this.ds = ds;
  }

  start(): void {
    if (this.interval) return;
    this.check(); // immediate
    this.interval = setInterval(() => this.check(), CHECK_INTERVAL_MS);
  }

  stop(): void {
    if (this.interval) {
      clearInterval(this.interval);
      this.interval = null;
    }
  }

  private check(): void {
    const now = new Date();
    const nowMin = now.getUTCHours() * 60 + now.getUTCMinutes();

    let found: KillzoneSpec | null = null;
    for (const kz of KILLZONES) {
      const startMin = kz.startHour * 60 + kz.startMin;
      const endMin = kz.endHour * 60 + kz.endMin;
      if (nowMin >= startMin && nowMin < endMin) {
        found = kz;
        break;
      }
    }

    if (found) {
      if (this.activeKillzone !== found.name) {
        // Deactivate previous if any
        if (this.activeKillzone) {
          this.ds.publish(EventType.KILLZONE_DEACTIVATED, {
            killzone: this.activeKillzone,
            timestamp: now.toISOString(),
          } as KillzoneDeactivated);
        }

        this.activeKillzone = found.name;
        this.ds.publish(EventType.KILLZONE_ACTIVATED, {
          killzone: found.name,
          timestamp: now.toISOString(),
          start: toHHMM(found.startHour, found.startMin),
          end: toHHMM(found.endHour, found.endMin),
        } as KillzoneActivated);
      }
    } else {
      // No real killzone active
      if (this.activeKillzone) {
        this.ds.publish(EventType.KILLZONE_DEACTIVATED, {
          killzone: this.activeKillzone,
          timestamp: now.toISOString(),
        } as KillzoneDeactivated);
        this.activeKillzone = null;
      }

      // Emit a fallback killzone once so the header isn't empty on demo
      if (!this.emittedFallback) {
        this.emittedFallback = true;
        // Find the *next* killzone
        let nextKz = KILLZONES[0];
        for (const kz of KILLZONES) {
          const startMin = kz.startHour * 60 + kz.startMin;
          if (startMin > nowMin) {
            nextKz = kz;
            break;
          }
        }
        this.activeKillzone = nextKz.name;
        this.ds.publish(EventType.KILLZONE_ACTIVATED, {
          killzone: nextKz.name,
          timestamp: now.toISOString(),
          start: toHHMM(nextKz.startHour, nextKz.startMin),
          end: toHHMM(nextKz.endHour, nextKz.endMin),
        } as KillzoneActivated);
      }
    }
  }
}
