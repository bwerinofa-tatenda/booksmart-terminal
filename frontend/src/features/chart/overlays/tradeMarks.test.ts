/**
 * D383 - the volume partition that lets the chart draw below the alert gate without
 * drawing anything twice. See `tradeMarks.ts` for why this is a partition on a number
 * rather than a dedup on an identity.
 */

import { describe, expect, it } from 'vitest';
import { partitionMarks } from './tradeMarks';
import type { LargeTradeLive } from './data';

const alert = (ts: number, volume: number, threshold = 20): LargeTradeLive => ({
  ts,
  tradeId: `LT${ts}`,
  price: 2650,
  volume,
  side: 'B',
  threshold,
});

// A tape row carries no threshold, which is the value `overlayFloors.observe` rejects, so
// a tape row can never be mistaken for an observation of the backend's gate.
const tape = (ts: number, volume: number): LargeTradeLive => ({
  ts,
  tradeId: `GCQ6:${ts}:1`,
  price: 2650,
  volume,
  side: 'S',
  threshold: Infinity,
});

const vols = (marks: LargeTradeLive[]) => marks.map((m) => m.volume);

describe('partitionMarks - the boundary', () => {
  it('keeps tape strictly BELOW the floor and drops the rest, so no print is drawn twice', () => {
    // 20 is the alert gate, so the 20 and the 21 already exist in the alert ring.
    const marks = partitionMarks([alert(100, 40)], [tape(10, 19), tape(20, 20), tape(30, 21)], 20);
    expect(vols(marks)).toEqual([19, 40]);
  });

  it('draws every tape row when the floor is unknown, which is the empty-alert-ring case', () => {
    // Unknown means no alert row has ever carried a finite threshold, so in practice the
    // alert ring is empty and there is nothing to double-draw. It self-corrects on the
    // first alert, whose parse publishes the floor before the row can be drawn.
    const marks = partitionMarks([], [tape(10, 5), tape(20, 500)], undefined);
    expect(vols(marks)).toEqual([5, 500]);
  });
});

describe('partitionMarks - the alert ring is never filtered', () => {
  it('returns every alert, including one below the current floor after a config move', () => {
    // #145 may lower a threshold mid-session. A ring row minted under the OLD gate is
    // still a real alert and still carries its own threshold, so filtering the alert ring
    // by the newest floor would erase it from the chart.
    const marks = partitionMarks([alert(100, 12, 10), alert(200, 40)], [], 20);
    expect(vols(marks)).toEqual([12, 40]);
  });

  it('hands back the alert objects themselves, so the size label and the FT star survive', () => {
    // The draw loop reads `m.threshold` for the enlarged label and `m.tradeId` for the
    // star. A partition that rebuilt its output would have to carry both, and a tape row
    // has neither.
    const a = alert(100, 40);
    const marks = partitionMarks([a], [tape(50, 5)], 20);
    expect(marks.find((m) => m.volume === 40)).toBe(a);
  });

  it('returns the alert array itself when the tape adds nothing, so the gear-off path allocates nothing', () => {
    const alerts = [alert(100, 40)];
    expect(partitionMarks(alerts, [], 20)).toBe(alerts);
    expect(partitionMarks(alerts, [tape(10, 99)], 20)).toBe(alerts);
  });
});

describe('partitionMarks - draw order', () => {
  it('is ascending by ts across both rings, which is the order the draw loop assumes', () => {
    const marks = partitionMarks([alert(300, 40), alert(100, 60)], [tape(200, 5), tape(50, 7)], 20);
    expect(marks.map((m) => m.ts)).toEqual([50, 100, 200, 300]);
  });
});
