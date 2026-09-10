import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { FLAG_NO_MID, FLAG_SATURATED, FLAG_UNSEEDED, decodeBkh2 } from './bkh2';
import { joinColumns } from './joinColumns';

/**
 * A6 step 1 of `tasks/book-persistence-plan.md`: the TypeScript BKH2 decoder
 * and the history/live join, written before either module exists.
 *
 * The fixture is `tests/fixtures/heatmap/bkh2_golden.bin`, the exact file A1
 * wrote and the Python codec's own golden test reads. One artifact, two
 * codecs: two independently written decoders with two independent fixtures
 * prove nothing about each other (gate 2 M5), so this file must never grow a
 * second hand-maintained copy of those bytes.
 *
 * `packFrame` below is a local builder, not a second fixture. Three of the
 * cases here need frame shapes the golden file cannot carry - the last row of
 * the band, a header-only frame, a flag set - and the first test licenses the
 * builder by reproducing the golden file byte for byte. Without that check the
 * builder and the decoder could agree on the same wrong offsets and every
 * assertion below would pass against them.
 *
 * Header field names stay in the frame table's snake_case rather than being
 * camelCased on the way in, so a field cannot drift between the two codecs
 * under cover of a rename.
 */

function fixture(name: string): Uint8Array {
  return new Uint8Array(
    readFileSync(resolve(dirname(fileURLToPath(import.meta.url)), `../../../../tests/fixtures/heatmap/${name}`)),
  );
}

const GOLDEN = fixture('bkh2_golden.bin');
/** The second shared artifact. See FLAGGED_SPEC below for why it exists. */
const FLAGGED = fixture('bkh2_golden_flagged.bin');

// The same values `tests/heatmap/test_column.py` builds the fixture from.
const GOLDEN_EPOCH_MS = 1_700_000_000_000;
const GOLDEN_MID_TICK = 24_000;
const GOLDEN_BASE_TICK = GOLDEN_MID_TICK - 512; // A-D8
const GOLDEN_SCALE_REF = 250;

const HEADER_SIZE = 40;
const ENTRY_SIZE = 4;
const ROW_COUNT = 1024;

interface FrameEntry {
  /** 0 bid, 1 ask. */
  side: 0 | 1;
  /** Row offset inside the band, `abs_tick - base_tick`. */
  row: number;
  size: number;
}

interface FrameSpec {
  epochMs: number;
  baseTick: number;
  midTick: number;
  scaleRef: number;
  entries: readonly FrameEntry[];
  flags?: number;
  dropped?: number;
  tier?: number;
  sourceCount?: number;
  rowCount?: number;
  /** Ticks spanned by one band row, at bytes 8-9. Zero is the legacy 1 (D557). */
  pricePerRow?: number;
  /** Only the truncated-payload case states a count the entries do not back. */
  levelCount?: number;
  /** Only the magic-discrimination case passes anything but `BKH2`. */
  magic?: string;
}

/** Pack one BKH2 frame field by field at the frame table's own offsets. */
function packFrame(spec: FrameSpec): Uint8Array {
  const entries = spec.entries
    .map((entry) => ({ addr: (entry.side << 15) | entry.row, size: entry.size }))
    .sort((a, b) => a.addr - b.addr); // A-D9

  const bytes = new Uint8Array(HEADER_SIZE + entries.length * ENTRY_SIZE);
  const view = new DataView(bytes.buffer);
  const magic = spec.magic ?? 'BKH2';
  for (let i = 0; i < 4; i += 1) bytes[i] = magic.charCodeAt(i);
  view.setUint8(4, 2); // version
  view.setUint8(5, spec.flags ?? 0); // flags
  view.setUint16(6, 0, true); // symbol_id
  view.setUint16(8, spec.pricePerRow ?? 0, true); // price_per_row
  view.setUint16(10, 0, true); // reserved0, the half of it that is still spare
  view.setBigUint64(12, BigInt(spec.epochMs), true); // epoch_ms
  view.setInt32(20, spec.baseTick, true); // base_tick
  view.setUint16(24, spec.rowCount ?? ROW_COUNT, true); // row_count
  view.setUint16(26, spec.scaleRef, true); // scale_ref
  view.setInt32(28, spec.midTick, true); // mid_tick
  view.setUint16(32, spec.levelCount ?? entries.length, true); // level_count
  view.setUint16(34, spec.dropped ?? 0, true); // dropped
  view.setUint8(36, spec.tier ?? 0); // tier
  view.setUint8(37, 0); // reserved1
  view.setUint16(38, spec.sourceCount ?? 1, true); // source_count
  entries.forEach((entry, i) => {
    view.setUint16(HEADER_SIZE + i * ENTRY_SIZE, entry.addr, true);
    view.setUint16(HEADER_SIZE + i * ENTRY_SIZE + 2, entry.size, true);
  });
  return bytes;
}

/**
 * The golden column, as `tests/heatmap/test_column.py` states it. Its six
 * levels are fed in an order that is neither sorted nor side-grouped, and two
 * of them fall outside the band, so the frame carries four entries and
 * `dropped = 2`.
 */
const GOLDEN_SPEC: FrameSpec = {
  epochMs: GOLDEN_EPOCH_MS,
  baseTick: GOLDEN_BASE_TICK,
  midTick: GOLDEN_MID_TICK,
  scaleRef: GOLDEN_SCALE_REF,
  pricePerRow: 1,
  dropped: 2,
  entries: [
    { side: 1, row: 513, size: 900 }, // ask 24001
    { side: 0, row: 512, size: 700 }, // bid 24000
    { side: 1, row: 512, size: 42 }, // ask 24000, locked against the bid
    { side: 0, row: 0, size: 5 }, // bid 23488
  ],
};

/**
 * The flagged column, as `tests/heatmap/test_column.py` states it, and the
 * reason for it is the licensing test below rather than any decode behaviour.
 *
 * The golden frame carries `flags`, `tier`, `symbol_id`, `reserved0` and
 * `reserved1` all as ZERO, so byte-equality against it cannot tell the right
 * offset for any of them from any other empty byte. Measured by A6's phase
 * review: moving `flags` from offset 5 to 37 in `packFrame` AND in the decoder
 * together, which is exactly the drift the docstring above says the licensing
 * test closes, left this suite green at 16 passed / 0 failed. Same for `tier`.
 *
 * `symbol_id`, `reserved0` and `reserved1` stay zero here, since A-D9 says no
 * producer writes them. `price_per_row` is 1 in both frames, so the golden one
 * pins offset 8 on its own; `flags` and `tier` are what need this frame.
 */
const FLAGGED_SPEC: FrameSpec = {
  epochMs: 1_700_000_256_000,
  baseTick: 30_000 - 512,
  midTick: 30_000,
  scaleRef: 500,
  pricePerRow: 1,
  flags: FLAG_UNSEEDED | FLAG_SATURATED,
  tier: 3,
  sourceCount: 61,
  dropped: 1, // one tick below the band, so the frame carries two of three levels
  entries: [
    { side: 0, row: 512, size: 1234 },
    { side: 1, row: 513, size: 4321 },
  ],
};

function nonZeroIndices(dense: Uint16Array): number[] {
  const out: number[] = [];
  dense.forEach((value, index) => {
    if (value !== 0) out.push(index);
  });
  return out;
}

describe('decodeBkh2', () => {
  it('packs the golden fixture byte for byte, which is what licenses the builder', () => {
    expect(packFrame(GOLDEN_SPEC)).toEqual(GOLDEN);
    expect(GOLDEN.length).toBe(HEADER_SIZE + 4 * ENTRY_SIZE);
  });

  it('packs the FLAGGED fixture too, which is what licenses the non-zero header fields', () => {
    // The golden frame alone licenses nine of the twelve header fields. This one
    // covers `flags` and `tier`, the two of the remaining three that a producer
    // ever writes, and it is a byte comparison against a file `column.py`
    // produced rather than against anything written here.
    expect(packFrame(FLAGGED_SPEC)).toEqual(FLAGGED);
    expect(FLAGGED.length).toBe(HEADER_SIZE + 2 * ENTRY_SIZE);
  });

  it('decodes the FLAGGED fixture with both bits and the tier intact', () => {
    // The pack check above already fails on a paired offset drift, so this
    // assertion is about the DECODER reading the shared artifact directly:
    // it is the half of "one artifact, two codecs" that a builder cannot cover.
    const { header, dense } = decodeBkh2(FLAGGED);

    expect(header.flags).toBe(FLAG_UNSEEDED | FLAG_SATURATED);
    expect(header.tier).toBe(3);
    expect(header.source_count).toBe(61);
    expect(header.dropped).toBe(1);
    expect(header.level_count).toBe(2);
    expect(header.base_tick).toBe(30_000 - 512);
    expect(header.mid_tick).toBe(30_000);
    expect(header.scale_ref).toBe(500);
    expect(dense[512 * 2]).toBe(1234);
    expect(dense[513 * 2 + 1]).toBe(4321);
  });

  it('round-trips the golden fixture into an interleaved dense plane', () => {
    const { header, dense } = decodeBkh2(GOLDEN);

    expect(header.version).toBe(2);
    expect(header.flags).toBe(0);
    expect(header.symbol_id).toBe(0);
    expect(header.epoch_ms).toBe(GOLDEN_EPOCH_MS);
    expect(header.base_tick).toBe(GOLDEN_BASE_TICK);
    expect(header.row_count).toBe(ROW_COUNT);
    expect(header.scale_ref).toBe(GOLDEN_SCALE_REF);
    expect(header.mid_tick).toBe(GOLDEN_MID_TICK);
    expect(header.level_count).toBe(4);
    expect(header.dropped).toBe(2);
    expect(header.tier).toBe(0);
    expect(header.source_count).toBe(1);

    // BKH1's element order and element type: row-major, bid then ask.
    expect(dense).toBeInstanceOf(Uint16Array);
    expect(dense.length).toBe(header.row_count * 2);
    expect(dense[0 * 2]).toBe(5);
    expect(dense[512 * 2]).toBe(700);
    expect(dense[512 * 2 + 1]).toBe(42);
    expect(dense[513 * 2 + 1]).toBe(900);
    // The sparse frame expands into a ZEROED plane, so nothing else is lit and
    // the two dropped levels are absent rather than clamped to an edge row.
    expect(nonZeroIndices(dense)).toEqual([0, 1024, 1025, 1027]);
  });

  it('reads the price quantum at bytes 8-9, and reads a zero there as one tick', () => {
    // W6 step 2, D557. Every frame already in the store was written by a
    // producer that packs a literal zero here, so zero has to decode as the
    // legacy one-tick-per-row identity and never as a row of no width. The
    // zero is stated rather than defaulted, since GOLDEN_SPEC now carries 1.
    const zeroed = packFrame({ ...GOLDEN_SPEC, pricePerRow: 0 });
    expect(zeroed.subarray(8, 12)).toEqual(new Uint8Array([0, 0, 0, 0]));
    expect(decodeBkh2(zeroed).header.price_per_row).toBe(1);

    // NQ's 4 ticks per row, which is what widens its band to 8,192 ticks at an
    // unchanged 2,048 rows. The length assertion is the point of the whole
    // design: the quantum rides in bytes the frame already carried.
    const quantised = packFrame({ ...GOLDEN_SPEC, pricePerRow: 4 });
    expect(quantised.length).toBe(zeroed.length);
    expect(decodeBkh2(quantised).header.price_per_row).toBe(4);
  });

  it('writes the last row of the band at offset 1023', () => {
    // B9's hazard: a typed-array write past the end is silently dropped in
    // JavaScript, so rev 1's 1,025-row band would have lost the top row of
    // every column with nothing raising anywhere.
    const frame = packFrame({
      epochMs: GOLDEN_EPOCH_MS,
      baseTick: GOLDEN_BASE_TICK,
      midTick: GOLDEN_MID_TICK,
      scaleRef: GOLDEN_SCALE_REF,
      entries: [
        { side: 0, row: 1023, size: 4321 },
        { side: 1, row: 1023, size: 8765 },
      ],
    });

    const { header, dense } = decodeBkh2(frame);

    // `row_count * 2` is 1024 rows times two interleaved channels. It is NOT
    // POC D17's `texRows`, which is a texture HEIGHT that a 1024-row column
    // sits inside at a variable offset (gate 3 finding 9). The two were equal
    // by coincidence of the numbers until the texture grew to 4096, and the
    // assertion is written against the header and never against a literal.
    expect(dense.length).toBe(header.row_count * 2);
    expect(dense[1023 * 2]).toBe(4321);
    expect(dense[1023 * 2 + 1]).toBe(8765);
    expect(nonZeroIndices(dense)).toEqual([2046, 2047]);
  });

  it('yields an all-zero plane for a header-only frame, still 1024 rows wide', () => {
    // A-D10. BKH1 marked a header-only frame with `row_count = 0`; BKH2 keeps
    // `row_count = 1024` on every frame and marks it with `level_count = 0`
    // plus NO_MID, which is gate 2 M8's repair.
    const frame = packFrame({
      epochMs: GOLDEN_EPOCH_MS,
      baseTick: 0,
      midTick: 0,
      scaleRef: 1,
      flags: FLAG_NO_MID,
      tier: 3,
      sourceCount: 61,
      entries: [],
    });
    expect(frame.length).toBe(HEADER_SIZE);

    const { header, dense } = decodeBkh2(frame);

    expect(header.level_count).toBe(0);
    expect(header.row_count).toBe(ROW_COUNT);
    expect(header.flags & FLAG_NO_MID).toBeTruthy();
    expect(header.tier).toBe(3);
    expect(header.source_count).toBe(61);
    expect(dense.length).toBe(header.row_count * 2);
    expect(nonZeroIndices(dense)).toEqual([]);
  });

  it('surfaces the UNSEEDED bit without applying it to the payload', () => {
    // A-D19: POC D10's render rule is the renderer's job. A decoder that
    // zeroed the levels here would destroy the one thing the renderer needs to
    // decide what to draw.
    const frame = packFrame({
      epochMs: GOLDEN_EPOCH_MS,
      baseTick: GOLDEN_BASE_TICK,
      midTick: GOLDEN_MID_TICK,
      scaleRef: GOLDEN_SCALE_REF,
      flags: FLAG_UNSEEDED,
      entries: [
        { side: 0, row: 512, size: 700 },
        { side: 1, row: 513, size: 900 },
      ],
    });

    const { header, dense } = decodeBkh2(frame);

    expect(header.flags & FLAG_UNSEEDED).toBeTruthy();
    expect(dense[512 * 2]).toBe(700);
    expect(dense[513 * 2 + 1]).toBe(900);
  });

  it('decodes a frame that is a view into a larger buffer', () => {
    // Every other case here allocates its frame at offset 0, which is the one
    // shape that cannot tell `new DataView(frame.buffer)` apart from
    // `new DataView(frame.buffer, frame.byteOffset, frame.byteLength)`. A
    // frame reached by slicing a decoded base64 payload is a view at a
    // non-zero offset, and the whole-buffer form would read the header out of
    // whatever precedes it. Added because that mutant survived the round.
    const padded = new Uint8Array(7 + GOLDEN.length + 3).fill(0xab);
    padded.set(GOLDEN, 7);

    const { header, dense } = decodeBkh2(padded.subarray(7, 7 + GOLDEN.length));

    expect(header.epoch_ms).toBe(GOLDEN_EPOCH_MS);
    expect(header.mid_tick).toBe(GOLDEN_MID_TICK);
    expect(header.level_count).toBe(4);
    expect(nonZeroIndices(dense)).toEqual([0, 1024, 1025, 1027]);
  });

  it('refuses a frame that claims more entries than it carries', () => {
    // The other half of the DataView guard above. `byteOffset` is what the
    // previous case pins; `byteLength` is what this one pins, and dropping it
    // alone left the whole suite green. It is not decoration: it is what makes
    // a truncated frame raise instead of decoding two bytes of whatever follows
    // it in the buffer as a level. The frame must therefore be a VIEW into a
    // larger buffer, because a standalone frame has nothing after it to read.
    //
    // This also pins the payload seam in the other direction: walking
    // `(byteLength - HEADER_SIZE) / ENTRY_SIZE` entries instead of
    // `header.level_count` reads the two entries that are really there and
    // raises nothing, so the same assertion kills that mutant too.
    const frame = packFrame({
      epochMs: GOLDEN_EPOCH_MS,
      baseTick: GOLDEN_BASE_TICK,
      midTick: GOLDEN_MID_TICK,
      scaleRef: GOLDEN_SCALE_REF,
      levelCount: 4,
      entries: [
        { side: 0, row: 512, size: 700 },
        { side: 1, row: 513, size: 900 },
      ],
    });
    expect(frame.length).toBe(HEADER_SIZE + 2 * ENTRY_SIZE);

    const padded = new Uint8Array(frame.length + 16).fill(0xab);
    padded.set(frame, 0);

    expect(() => decodeBkh2(padded.subarray(0, frame.length))).toThrow(RangeError);
  });

  it('sizes the plane from the header rather than from a baked-in 1024', () => {
    // A-D12 made `band_ticks` a row column precisely so a later widening is
    // legible, and A-D8's B9 note is that a typed-array write past the end is
    // dropped without an error, so a decoder with the width baked in would go
    // silently wrong rather than raise. Every other frame in this file is 1024
    // rows, which is the one width that cannot tell the header from the
    // constant, and `new Uint16Array(2048)` survived the whole suite.
    //
    // The level sits at row 100 so it is inside the declared band; a level
    // outside it is the case below, and the two are different faults.
    const frame = packFrame({
      epochMs: GOLDEN_EPOCH_MS,
      baseTick: GOLDEN_BASE_TICK,
      midTick: GOLDEN_MID_TICK,
      scaleRef: GOLDEN_SCALE_REF,
      rowCount: 512,
      entries: [{ side: 1, row: 100, size: 77 }],
    });

    const { header, dense } = decodeBkh2(frame);

    expect(header.row_count).toBe(512);
    expect(dense.length).toBe(1024);
    expect(dense[100 * 2 + 1]).toBe(77);
  });

  it('refuses a level outside the band rather than dropping it silently', () => {
    // `ROW_MASK` is 0x7fff, so an address can express a row up to 32,767 while
    // the plane holds `row_count` of them, and a typed-array write past the end
    // is a no-op in JavaScript (A-D8's B9 note). So a corrupt `frame bytea` or a
    // producer regression would render as a plausible half-empty column with
    // nothing raising. `column.py:170-194` decodes the same bytes into a dict
    // keyed by absolute tick and loses nothing, so silence here is also the two
    // codecs disagreeing about one artifact, which is the thing this pair of
    // files exists to prevent. Refuse, the way the magic check already does.
    //
    // 900 against a 512-row band is one of the three shapes the A6/A7 review
    // measured; the other two are row 2000 in a 1024-row band, which is the
    // producer-honours-A-D9 case, and row_count 0 below.
    const outside = packFrame({
      epochMs: GOLDEN_EPOCH_MS,
      baseTick: GOLDEN_BASE_TICK,
      midTick: GOLDEN_MID_TICK,
      scaleRef: GOLDEN_SCALE_REF,
      rowCount: 512,
      entries: [{ side: 0, row: 900, size: 55 }],
    });
    expect(() => decodeBkh2(outside)).toThrow(/row 900.*512/);

    const wideBand = packFrame({
      epochMs: GOLDEN_EPOCH_MS,
      baseTick: GOLDEN_BASE_TICK,
      midTick: GOLDEN_MID_TICK,
      scaleRef: GOLDEN_SCALE_REF,
      entries: [{ side: 1, row: 2000, size: 55 }],
    });
    expect(() => decodeBkh2(wideBand)).toThrow(/row 2000.*1024/);
  });

  it('refuses a frame declaring no band at all', () => {
    // A-D9: `row_count` is 1024 on every frame, header-only ones included.
    // BKH1 marked a header-only frame with `row_count = 0` and gate 2 M8
    // repaired that to `level_count = 0` plus NO_MID, so a zero here is a
    // producer that never got the repair. Unguarded it returns a zero-length
    // plane and the renderer draws an empty band for a column that may hold
    // levels, which is the same silence as the case above with no level needed
    // to trigger it.
    const frame = packFrame({
      epochMs: GOLDEN_EPOCH_MS,
      baseTick: 0,
      midTick: 0,
      scaleRef: 1,
      flags: FLAG_NO_MID,
      rowCount: 0,
      entries: [],
    });

    expect(() => decodeBkh2(frame)).toThrow(/row_count/);
  });

  it('refuses a frame whose magic is not BKH2', () => {
    // The stored format and the render format carry different magics so a
    // divergence between them is visible in the first four bytes.
    const foreign = packFrame({ ...GOLDEN_SPEC, magic: 'BKH1' });

    expect(() => decodeBkh2(foreign)).toThrow(/BKH2/);
  });
});

describe('joinColumns', () => {
  it('partitions at t_join, so the seam column appears once and comes from history', () => {
    // A-D17, one rule stated once: history returns `ts <= t_join` and the live
    // ring supplies `ts > t_join`. The same inequality A5 asserts on the server
    // side. Rev 1 specified `[from, t_join)` in its decision and `ts <= t_join`
    // in A5's test, so two of its own tests required opposite behaviour.
    const tJoin = 1_700_000_010_000;
    const history = [
      { ts: tJoin - 2000, from: 'history' },
      { ts: tJoin - 1000, from: 'history' },
      { ts: tJoin, from: 'history' },
      { ts: tJoin + 1000, from: 'history' },
    ];
    const live = [
      { ts: tJoin, from: 'live' },
      { ts: tJoin + 1000, from: 'live' },
      { ts: tJoin + 2000, from: 'live' },
    ];

    const joined = joinColumns(history, live, tJoin);

    expect(joined.map((column) => column.ts)).toEqual([
      tJoin - 2000,
      tJoin - 1000,
      tJoin,
      tJoin + 1000,
      tJoin + 2000,
    ]);
    // Every timestamp belongs to exactly one side, and the seam belongs to
    // history. The pair is complementary and exhaustive, so there is no gap to
    // bound and no instant that can appear twice.
    expect(joined.map((column) => column.from)).toEqual([
      'history',
      'history',
      'history',
      'live',
      'live',
    ]);
  });
});
