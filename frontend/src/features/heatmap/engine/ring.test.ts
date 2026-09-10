import { describe, expect, it } from 'vitest';
import { FLAG_NO_MID, FLAG_UNSEEDED, type Bkh2Header } from '../bkh2';
import type { HeatmapHistoryColumn } from '../column';
import { COLUMN_PERIOD_MS, ColumnRing, RING_CAPACITY, absIdxOf, absIdxOfClose } from './ring';

/**
 * Step 3.2 of `docs/heatmap-poc-plan.md`: D17's ring, as amended by D25.
 *
 * The ring holds two minutes of columns at 20 Hz and every slot is reused
 * every 2,400 columns. Rev 1 marked a never-received slot with a fill value
 * and never re-armed it on wrap, so after one full cycle a skipped index left
 * the previous cycle's payload in place and the renderer drew two-minute-old
 * liquidity where the scar belongs. What replaces it is a per-slot generation:
 * a slot contributes only when the absolute index it holds is the one being
 * asked for.
 *
 * So the subject of all five D17 arms is the same question asked five ways:
 * does a stale slot read as a HOLE, or as data. `read` answers a hole with
 * `null`.
 *
 * The row count is 4 here rather than D17's 1024. Nothing in the wrap
 * arithmetic has a row count in it, and a 2,400-slot ring at full width is
 * 9.8 MB of payload this file has no use for. The CAPACITY is the real 2,400,
 * because three of the arms are about that number specifically.
 *
 * The timestamps are real epoch milliseconds, and that is load-bearing rather
 * than cosmetic: `absIdxOf(1.7e12)` is about 3.4e10, which overflows an
 * `Int32Array` by more than an order of magnitude. D17 stores the generation
 * in a `Float64Array` for exactly that reason, and a fixture built from small
 * synthetic timestamps would pass against the wrong array type.
 */

const ROW_COUNT = 4;
const BASE_TS = 1_700_000_000_000;
const BASE = absIdxOf(BASE_TS);

/** A column's ts is its bucket CLOSE, so the one indexing to `absIdx` is one period later. */
const closeOf = (absIdx: number) => (absIdx + 1) * COLUMN_PERIOD_MS;

/**
 * A column at `absIdx` whose every stored field carries `mark`.
 *
 * D17 stores five things per slot and each one comes from a different array,
 * so a mark that reached only the payload would pass a ring that mixed up the
 * other four.
 *
 * `flags` is the one field the mark cannot always have, because flags mean
 * something: marks 2 and 3 set FLAG_UNSEEDED, which `collectScaleRefs` now
 * skips. The arms about liveness pass 0 so that a live slot is what they are
 * actually varying.
 */
function columnAt(absIdx: number, mark: number, flags = mark & 0xff): HeatmapHistoryColumn {
  const header: Bkh2Header = {
    version: 2,
    flags,
    symbol_id: 0,
    price_per_row: 1,
    epoch_ms: closeOf(absIdx),
    base_tick: 20_000 + mark,
    row_count: ROW_COUNT,
    scale_ref: 200 + mark,
    mid_tick: 20_000 + mark + 2,
    level_count: 0,
    dropped: 0,
    tier: 4,
    source_count: 1,
  };
  const dense = new Uint16Array(ROW_COUNT * 2).fill(mark);
  return { ts: header.epoch_ms, header, dense };
}

/** Every stored field of a slot, flattened, so one assertion covers all five arrays. */
/** A column at an explicit epoch, for the arm that leaves the 50 ms grid. */
function columnAtTs(ts: number, mark: number): HeatmapHistoryColumn {
  const column = columnAt(0, mark);
  return { ...column, ts, header: { ...column.header, epoch_ms: ts } };
}

function marks(ring: ColumnRing, absIdx: number): number[] | null {
  const slot = ring.read(absIdx);
  if (slot === null) {
    return null;
  }
  return [slot.absIdx, slot.ts, slot.baseTick, slot.flags, slot.scaleRef, ...slot.dense];
}

function expected(absIdx: number, mark: number): number[] {
  return [absIdx, closeOf(absIdx), 20_000 + mark, mark & 0xff, 200 + mark, mark, mark, mark, mark, mark, mark, mark, mark];
}

function ring(): ColumnRing {
  return new ColumnRing({ capacity: RING_CAPACITY, rowCount: ROW_COUNT });
}

describe('ColumnRing', () => {
  it('arm 1: a slot written before wrap reads back, and an unwritten one is a hole', () => {
    const r = ring();

    r.write(columnAt(BASE, 1));
    r.write(columnAt(BASE + 1, 2));
    r.write(columnAt(BASE + 2, 3));

    expect(marks(r, BASE)).toEqual(expected(BASE, 1));
    expect(marks(r, BASE + 1)).toEqual(expected(BASE + 1, 2));
    expect(marks(r, BASE + 2)).toEqual(expected(BASE + 2, 3));
    expect(marks(r, BASE + 3)).toBeNull();
  });

  it('arm 2: a slot written after wrap reads back, and the one it replaced is a hole', () => {
    const r = ring();

    // 2,401 contiguous columns, so the last one lands on slot 0 on top of the
    // first. Contiguous is the ordinary case: no jump, no reset, just reuse.
    for (let i = 0; i <= RING_CAPACITY; i += 1) {
      r.write(columnAt(BASE + i, i));
    }

    expect(marks(r, BASE + RING_CAPACITY)).toEqual(expected(BASE + RING_CAPACITY, RING_CAPACITY));
    expect(marks(r, BASE)).toBeNull();
    // The rest of the cycle is untouched by the wrap, which is what makes the
    // hole above a generation check rather than a ring-wide clear.
    expect(marks(r, BASE + 1)).toEqual(expected(BASE + 1, 1));
  });

  it('arm 3: a jump of exactly 2,400 clears, and does not alias onto the same modulo slot', () => {
    const r = ring();

    r.write(columnAt(BASE, 7));
    r.write(columnAt(BASE + 5, 8));
    // Exactly RING_CAPACITY past the previous write, and onto its slot.
    r.write(columnAt(BASE + 5 + RING_CAPACITY, 9));

    // The aliasing half. Without the generation check the third write makes
    // the second one readable as itself, which is rev 1's defect exactly.
    expect(marks(r, BASE + 5)).toBeNull();
    // The clearing half, and it needs a slot the jump did NOT land on. That
    // slot still holds its own index, so the generation check answers it with
    // data and only the refill makes it a hole. Written after a mutation
    // weakening the refill boundary to a strict `>` survived the arm without
    // it: exactly-capacity is a boundary, and an arm that only lands on the
    // aliased slot never reaches it.
    expect(marks(r, BASE)).toBeNull();
    expect(marks(r, BASE + 5 + RING_CAPACITY)).toEqual(expected(BASE + 5 + RING_CAPACITY, 9));
  });

  it('arm 4: a jump of more than 2,400 clears the slots it stepped over', () => {
    const r = ring();

    r.write(columnAt(BASE, 7));
    r.write(columnAt(BASE + 5, 8));
    r.write(columnAt(BASE + RING_CAPACITY + 17, 9));

    // BASE + 5 is the assertion that needs the refill. Its slot still holds
    // its own index, so the generation check alone answers it with data, and
    // the data is a full cycle older than anything the ring can now reach.
    expect(marks(r, BASE + 5)).toBeNull();
    expect(marks(r, BASE)).toBeNull();
    expect(marks(r, BASE + RING_CAPACITY + 17)).toEqual(expected(BASE + RING_CAPACITY + 17, 9));
  });

  it('arm 5: a backwards timestamp clears, because the newer slots are another timeline', () => {
    const r = ring();

    r.write(columnAt(BASE, 7));
    r.write(columnAt(BASE + 5, 8));
    r.write(columnAt(BASE + 2, 9));

    expect(marks(r, BASE + 5)).toBeNull();
    expect(marks(r, BASE)).toBeNull();
    expect(marks(r, BASE + 2)).toEqual(expected(BASE + 2, 9));
  });

  it('arm 7 (grid period): a return trip through a tier leaves nothing readable', () => {
    const r = ring();
    r.write(columnAt(BASE, 1));
    r.write(columnAt(BASE + 1, 2));

    // Out to a history tier and back. The coarse column lands on slot 800 and
    // the pair above on 1600 and 1601, so no write overwrites them and only
    // the generation refill can turn them into holes.
    r.rebase(4_000);
    r.write(columnAtTs(BASE_TS, 3));
    r.rebase(COLUMN_PERIOD_MS);

    // Rev 1's defect, re-opened by the period change. The pair would read back
    // as current while being a whole history page old, and the ring cannot see
    // it: their generations are the indices being asked for.
    expect(marks(r, BASE)).toBeNull();
    expect(marks(r, BASE + 1)).toBeNull();
    // And the ring still takes columns afterwards, which a rebase that merely
    // broke it would also pass the two assertions above.
    r.write(columnAt(BASE + 2, 4));
    expect(marks(r, BASE + 2)).toEqual(expected(BASE + 2, 4));
  });

  it('arm 8 (grid convention): a bucket close indexes to its own bucket', () => {
    // The two conventions pinned against each other, because the whole defect
    // is one being read as the other. 128,000 ms at 64 s is the close of bucket
    // 1 and the start of bucket 2, and the sampler only ever writes a close.
    expect(absIdxOfClose(128_000, 64_000)).toBe(1);
    expect(absIdxOf(128_000, 64_000)).toBe(2);
  });

  it('arm 9 (grid convention): a column lands in the bucket its ts closes', () => {
    // The unit arm above can be satisfied by a function nothing calls. This is
    // the ring reading its own write back through the index the chart asks for.
    const r = ring();
    r.write(columnAtTs((BASE + 1) * COLUMN_PERIOD_MS, 5));

    expect(marks(r, BASE)).not.toBeNull();
    expect(marks(r, BASE + 1)).toBeNull();
  });

  it('arm 6 (guard, not one of D17s five): a column of the wrong width is refused', () => {
    const r = new ColumnRing({ capacity: RING_CAPACITY, rowCount: ROW_COUNT + 1 });

    // A short payload would write its own rows and leave the previous
    // occupant's in the tail, which is the same stale-data render the
    // generation check exists to prevent and which no generation can see.
    expect(() => r.write(columnAt(BASE, 1))).toThrow(/rows/);
  });
});

describe('ColumnRing.collectScaleRefs', () => {
  it('writes only live slots in range', () => {
    const r = ring();
    r.write(columnAt(BASE, 1, 0));
    r.write(columnAt(BASE + 1, 2, 0));
    r.write(columnAt(BASE + 2, 3, 0));

    const out = new Uint16Array(10);
    const n = r.collectScaleRefs(BASE, BASE + 2, out);

    expect(n).toBe(3);
    expect(Array.from(out.slice(0, n))).toEqual([201, 202, 203]);
  });

  it('skips a hole rather than contributing a stale reference', () => {
    const r = ring();
    r.write(columnAt(BASE, 1, 0));
    r.write(columnAt(BASE + 2, 3, 0));

    const out = new Uint16Array(10);
    const n = r.collectScaleRefs(BASE, BASE + 2, out);

    expect(n).toBe(2);
    expect(Array.from(out.slice(0, n))).toEqual([201, 203]);
  });

  it('stops at the output length', () => {
    const r = ring();
    for (let i = 0; i < 5; i += 1) {
      r.write(columnAt(BASE + i, i + 1, 0));
    }

    const out = new Uint16Array(3);
    const n = r.collectScaleRefs(BASE, BASE + 4, out);

    expect(n).toBe(3);
    expect(Array.from(out)).toEqual([201, 202, 203]);
  });

  it('skips a column with no band, whose reference is a literal', () => {
    // Both bits, because they reach the same place by different routes: no mid
    // to base a book on, and a sampler that had not started. Neither column
    // measured a p99, so neither has a reference to lend.
    const r = ring();
    r.write(columnAt(BASE, 1, 0));
    r.write(columnAt(BASE + 1, 2, FLAG_NO_MID));
    r.write(columnAt(BASE + 2, 3, FLAG_UNSEEDED));
    r.write(columnAt(BASE + 3, 4, 0));

    const out = new Uint16Array(10);
    const n = r.collectScaleRefs(BASE, BASE + 3, out);

    expect(n).toBe(2);
    expect(Array.from(out.slice(0, n))).toEqual([201, 204]);
  });
});
