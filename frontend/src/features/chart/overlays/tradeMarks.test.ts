/**
 * D383 - the volume partition that lets the chart draw below the alert gate without
 * drawing anything twice. See `tradeMarks.ts` for why this is a partition on a number
 * rather than a dedup on an identity.
 */

import { describe, expect, it } from 'vitest';
import { partitionMarks, tapeMark } from './tradeMarks';
import type { LargeTradeLive } from './data';

const alert = (ts: number, volume: number, threshold = 20): LargeTradeLive => ({
  ts,
  tradeId: `LT${ts}`,
  price: 2650,
  volume,
  side: 'B',
  threshold,
});

// Built by the production factory on purpose, so these fixtures cannot drift away from the
// rows the two producers actually mint.
const tape = (ts: number, volume: number): LargeTradeLive =>
  tapeMark({ ts, tradeId: `GCQ6:${ts}:1`, price: 2650, volume, side: 'S' });

const vols = (marks: LargeTradeLive[]) => marks.map((m) => m.volume);

describe('tapeMark - the tape claims no threshold', () => {
  it('mints a NON-FINITE threshold, which is what both consumers depend on', () => {
    // Two silent failures ride on this. `largeTrades.ts` draws the enlarged size label at
    // `volume >= 3 * threshold`, so a finite value labels the whole tape; and
    // `overlayFloors.observe` rejects a non-finite value, which is what stops a tape row
    // publishing itself as the backend alert gate and moving this module's own cut.
    //
    // The invariant used to be written out twice, once per producer. Mutation killed only
    // the copy a test could reach, which is why it is a factory now.
    const m = tapeMark({ ts: 100, tradeId: 'GCQ6:1:1', price: 2650, volume: 9, side: 'S' });
    expect(m.threshold).toBe(Infinity);
    expect(Number.isFinite(m.threshold)).toBe(false);
  });
});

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
    //
    // The tape argument is non-empty on purpose, and this arm is worthless without it: an
    // empty tape returns the alert ring before anything is composed, so the whole claim
    // would be tested against a branch that never touches an alert. Measured - the mutant
    // that filters the alert ring on the composing path SURVIVED this arm until the row
    // below was added, and the arm read as green the entire time.
    const marks = partitionMarks([alert(100, 12, 10), alert(200, 40)], [tape(150, 5)], 20);
    expect(vols(marks)).toEqual([12, 5, 40]);
  });

  it('hands back the alert objects themselves, so the size label survives', () => {
    // The draw loop reads `m.threshold` for the enlarged label, and a tape row has no
    // threshold. A partition that rebuilt its output would have to carry it across. This
    // also named `m.tradeId` for the follow-through star until that star was removed
    // (2026-09-04); identity still matters to the ring dedup, just not to the draw pass.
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
