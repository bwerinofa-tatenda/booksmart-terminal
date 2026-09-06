/**
 * D17's CPU ring: two minutes of columns at 20 Hz, with a per-slot generation.
 *
 * Every slot is reused every `capacity` columns, so the question a read has to
 * answer is not "is there something here" but "is what is here the column I
 * asked for". Rev 1 answered the first question with a fill value in the flags
 * array and never re-armed a slot on wrap, so a skipped index left the previous
 * cycle's payload in place and the renderer drew two-minute-old liquidity where
 * the scar belongs. The generation answers the second question instead: a slot
 * contributes only when the absolute index it holds is the one being asked for.
 *
 * D25 derives both the slot and the generation from the column's own `ts`, so
 * the arithmetic on write is the arithmetic on read and the two cannot drift.
 * The generation lives in a `Float64Array` because an absolute index is about
 * 3.4e10 today and a JS number holds that exactly where an `Int32Array` would
 * not.
 */

import type { HeatmapHistoryColumn } from '../column';
import { NO_BAND_FLAGS } from './renderState';

export const COLUMN_PERIOD_MS = 50;
export const RING_CAPACITY = 2400;

/**
 * The column's absolute index: monotonic, never wraps, and the slot comes from it.
 *
 * The period is a parameter because history arrives at a tier, and a page at any
 * tier above the live one placed on the live grid lands ten columns in 721 slots
 * with the rest drawn unseeded. The default is the live period, so every caller
 * that predates the mount is unaffected.
 */
export function absIdxOf(ts: number, periodMs: number = COLUMN_PERIOD_MS): number {
  return Math.floor(ts / periodMs);
}

/**
 * An arriving column's absolute index, whose `ts` is its bucket CLOSE.
 *
 * The sampler reports a close on both paths: the stored tier writes
 * `(bucket + 1) * period * 1000` and the wire frame carries `_live_stamp_ms`,
 * which is the same arithmetic on the sample grid. Flooring a close therefore
 * indexes every column one bucket late, which draws the whole heatmap one
 * column right of the candles.
 */
export function absIdxOfClose(ts: number, periodMs: number = COLUMN_PERIOD_MS): number {
  return Math.ceil(ts / periodMs) - 1;
}

export interface RingSlot {
  absIdx: number;
  ts: number;
  baseTick: number;
  flags: number;
  scaleRef: number;
  /**
   * A view into the ring, not a copy. It is valid until this slot is written
   * again, which is what makes the upload zero-copy.
   */
  dense: Uint16Array;
}

export class ColumnRing {
  /** Slots, which is also the texture's width: the two index the same column. */
  readonly capacity: number;
  private readonly rowCount: number;
  private readonly stride: number;

  private readonly dense: Uint16Array;
  private readonly baseTicks: Int32Array;
  private readonly epochs: Float64Array;
  private readonly flags: Uint8Array;
  private readonly scaleRefs: Uint16Array;
  private readonly slotIdx: Float64Array;

  private lastAbsIdx: number | null = null;
  private periodMs: number;

  constructor({ capacity = RING_CAPACITY, rowCount = 1024, periodMs = COLUMN_PERIOD_MS } = {}) {
    this.capacity = capacity;
    this.rowCount = rowCount;
    this.stride = rowCount * 2;
    this.periodMs = periodMs;

    this.dense = new Uint16Array(capacity * this.stride);
    this.baseTicks = new Int32Array(capacity);
    this.epochs = new Float64Array(capacity);
    this.flags = new Uint8Array(capacity);
    // Per-column, and it is a correctness field rather than a size tweak: raw
    // sizes are normalised by one uniform, so a slot that lost its own
    // scale_ref would be re-coloured by whatever the current one happens to be.
    this.scaleRefs = new Uint16Array(capacity);
    this.slotIdx = new Float64Array(capacity).fill(-1);
  }

  /** The grid the slots are placed on, in milliseconds per column. */
  get columnPeriodMs(): number {
    return this.periodMs;
  }

  /**
   * Move onto another grid, discarding everything the old one held.
   *
   * A generation is an absolute index, and the same index addresses a different
   * instant at a different period, so a slot survives a period change only by
   * coincidence. The case that makes this load-bearing is the return trip: coming
   * back to 50 ms, an untouched slot's old generation matches again while its
   * payload has been overwritten by a coarse column that shared the slot.
   *
   * Unconditional, because the caller decides whether the period moved. A guard
   * here as well was a mutant nothing could kill.
   */
  rebase(periodMs: number): void {
    this.periodMs = periodMs;
    this.slotIdx.fill(-1);
    this.lastAbsIdx = null;
  }

  write(column: HeatmapHistoryColumn): void {
    if (column.dense.length !== this.stride) {
      throw new Error(
        `column has ${column.dense.length / 2} rows, ring holds ${this.rowCount}`,
      );
    }

    const absIdx = absIdxOfClose(column.ts, this.periodMs);
    if (this.lastAbsIdx !== null) {
      const delta = absIdx - this.lastAbsIdx;
      // Forward past a full cycle and everything still held is older than the
      // ring can reach; backwards and everything ahead belongs to a timeline
      // this column has just replaced. Either way the generations are lies.
      if (delta >= this.capacity || delta < 0) {
        this.slotIdx.fill(-1);
      }
    }
    this.lastAbsIdx = absIdx;

    const slot = absIdx % this.capacity;
    this.dense.set(column.dense, slot * this.stride);
    this.baseTicks[slot] = column.header.base_tick;
    this.epochs[slot] = column.ts;
    this.flags[slot] = column.header.flags;
    this.scaleRefs[slot] = column.header.scale_ref;
    this.slotIdx[slot] = absIdx;
  }

  /** The column at `absIdx`, or `null` for a hole. */
  read(absIdx: number): RingSlot | null {
    const slot = absIdx % this.capacity;
    if (this.slotIdx[slot] !== absIdx) {
      return null;
    }
    const start = slot * this.stride;
    return {
      absIdx,
      ts: this.epochs[slot],
      baseTick: this.baseTicks[slot],
      flags: this.flags[slot],
      scaleRef: this.scaleRefs[slot],
      dense: this.dense.subarray(start, start + this.stride),
    };
  }

  /**
   * The `scale_ref` of every live slot in `[from, to]` that measured one,
   * appended to `out`.
   *
   * A dedicated reader rather than a loop over `read()`: that allocates a slot
   * object and a subarray view per column, and the caller wants 2,400 numbers.
   *
   * Columns with no band are skipped, because their `scale_ref` is a literal 1
   * the encoder packs when there is no book to take a p99 of (`column.py`), not
   * a measurement. Counting them drags the median to 1 as soon as they are the
   * majority, which is an ordinary quiet session, and every real level then
   * divides by 1 and saturates.
   *
   * @returns how many it wrote.
   */
  collectScaleRefs(from: number, to: number, out: Uint16Array): number {
    let n = 0;
    for (let absIdx = from; absIdx <= to && n < out.length; absIdx += 1) {
      const slot = absIdx % this.capacity;
      if (this.slotIdx[slot] === absIdx && (this.flags[slot] & NO_BAND_FLAGS) === 0) {
        out[n] = this.scaleRefs[slot];
        n += 1;
      }
    }
    return n;
  }
}
