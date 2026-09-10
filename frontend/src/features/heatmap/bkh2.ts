/**
 * BKH2, the stored column format, decoded into BKH1's dense interleaved plane.
 *
 * The frame table is in `tasks/book-persistence-plan.md` and the producing
 * half is `src/booksmart/heatmap/column.py`. BKH2 carries BKH1's header fields
 * plus four the store needs, and a SPARSE payload where BKH1 has the dense
 * plane, so the two carry different magics and a divergence between them is
 * visible in the first four bytes.
 *
 * Field names stay in the frame table's snake_case rather than being
 * camelCased on the way in, so a field cannot drift between the two codecs
 * under cover of a rename.
 *
 * This module stops at producing the array. A column sits at a variable row
 * offset inside POC D17's 4096-row texture, computed from `base_tick`, and
 * computing that offset and calling `texSubImage2D` is POC Phase 3's step, not
 * this one.
 */

export const MAGIC = 'BKH2';
export const HEADER_SIZE = 40;
export const ENTRY_SIZE = 4;

export const FLAG_RESYNC = 0x01;
export const FLAG_UNSEEDED = 0x02;
export const FLAG_SATURATED = 0x04;
export const FLAG_SUSPECT = 0x08;
export const FLAG_DIVERGED = 0x10;
export const FLAG_UNCONFIRMED = 0x20;
export const FLAG_PARTIAL = 0x40;
export const FLAG_NO_MID = 0x80;

const SIDE_BIT = 0x8000;
const ROW_MASK = 0x7fff;

/** The 40-byte header, field for field. */
export interface Bkh2Header {
  version: number;
  flags: number;
  symbol_id: number;
  /** Ticks spanned by one band row. 1 on GC and ES, 4 on NQ (D557). */
  price_per_row: number;
  /** Epoch millisecond of the bucket CLOSE; the frame covers `(ts - period, ts]`. */
  epoch_ms: number;
  base_tick: number;
  /** The band, header-only frames included. Read it; never assume a width. */
  row_count: number;
  scale_ref: number;
  mid_tick: number;
  level_count: number;
  /** Levels outside the band, counted rather than clamped to an edge row. */
  dropped: number;
  tier: number;
  source_count: number;
}

export interface DecodedColumn {
  header: Bkh2Header;
  /** `row_count * 2` entries, row-major, bid at even indices and ask at odd. */
  dense: Uint16Array;
}

/** Decode one BKH2 frame and expand its sparse levels into a zeroed plane. */
export function decodeBkh2(frame: Uint8Array): DecodedColumn {
  // byteOffset and byteLength are passed because a frame decoded out of a
  // larger buffer is a view into it, and `frame.buffer` alone would read from
  // the start of that buffer instead of from the start of the frame.
  const view = new DataView(frame.buffer, frame.byteOffset, frame.byteLength);

  const magic = String.fromCharCode(frame[0], frame[1], frame[2], frame[3]);
  if (magic !== MAGIC) {
    throw new Error(`not a BKH2 frame: magic ${JSON.stringify(magic)}`);
  }

  const header: Bkh2Header = {
    version: view.getUint8(4),
    flags: view.getUint8(5),
    symbol_id: view.getUint16(6, true),
    // Zero is the legacy one-tick-per-row identity. Every frame written before
    // D557 packs a literal zero here, so the field discriminates itself and the
    // format needs no version bump and no migration of what is already stored.
    price_per_row: view.getUint16(8, true) || 1,
    epoch_ms: Number(view.getBigUint64(12, true)),
    base_tick: view.getInt32(20, true),
    row_count: view.getUint16(24, true),
    scale_ref: view.getUint16(26, true),
    mid_tick: view.getInt32(28, true),
    level_count: view.getUint16(32, true),
    dropped: view.getUint16(34, true),
    tier: view.getUint8(36),
    source_count: view.getUint16(38, true),
  };

  // A header-only frame is marked by `level_count = 0`, and it declares its
  // band width like any other frame, so the loop below simply does not run and
  // the plane comes back zeroed at full width. BKH1 marked it with
  // `row_count = 0` instead; carrying that forward would hand the renderer a
  // zero-length array for a column that is meant to render as empty band, so
  // that shape is refused here rather than drawn as an empty one.
  if (header.row_count <= 0) {
    throw new Error(`BKH2 frame declares row_count ${header.row_count}`);
  }

  const dense = new Uint16Array(header.row_count * 2);
  for (let i = 0; i < header.level_count; i += 1) {
    const offset = HEADER_SIZE + i * ENTRY_SIZE;
    const addr = view.getUint16(offset, true);
    const size = view.getUint16(offset + 2, true);
    const side = (addr & SIDE_BIT) === 0 ? 0 : 1;
    const row = addr & ROW_MASK;
    // `ROW_MASK` expresses a row up to 32,767 while the plane holds
    // `row_count` of them, and a typed-array write past the end is dropped
    // without an error (A-D8's B9 note), so an out-of-band address would
    // render as a plausible half-empty column. `column.py`'s decoder keys by
    // absolute tick and loses nothing, so staying silent here is also the two
    // codecs disagreeing about one artifact. Refuse, like the magic check.
    if (row >= header.row_count) {
      throw new Error(`BKH2 level ${i} is at row ${row}, outside the ${header.row_count}-row band`);
    }
    dense[row * 2 + side] = size;
  }

  // The flags are returned as they arrived. Applying POC D10's render rule for
  // UNSEEDED is the renderer's job, and a decoder that zeroed the payload here
  // would destroy the one thing that rule needs to decide what to draw.
  return { header, dense };
}
