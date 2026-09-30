// The BKH2 fixture that the heatmap gate and the re-derive bench both feed.
//
// Shared rather than copied because the two have to agree on the wire layout
// `bkh2.ts` reads. If they drift, the bench measures a column shape the gate
// never asserted on and nothing says so.

const HEADER_SIZE = 40;
const ENTRY_SIZE = 4;

/** Grid quantum in ms, so a slot's absolute index is its epoch over this. */
export const COLUMN_MS = 50;

/** BKH2 `row_count`, which is a quarter of the texture height. */
export const ROW_COUNT = 1024;

/** A multiple of COLUMN_MS, so slot N lands on grid index EPOCH0 / 50 + N. */
export const EPOCH0 = 1_700_000_000_000;

export const BASE_TICK = 20_000;
export const SCALE_REF = 1000;

/** Rows either side of the mid. The viewport puts these around texture row
 *  2048, and so around the middle of the canvas, where a gate samples. */
export const LEVEL_FIRST = 448;
export const LEVEL_LAST = 575;

/** Ticks between a column's own base and the texture base the engine adopts
 *  for it, one column being its own union so `viewportBaseFor` splits the spare
 *  3,072 rows evenly. Mirrored so a gate can predict a row without TypeScript. */
export const VIEWPORT_BASE_OFFSET = 1536;

/** The texture base the engine adopts for BASE_TICK. A gate that needs a
 *  NONZERO bin phase feeds an odd base tick and applies the offset itself. */
export const VIEWPORT_BASE_TICK = BASE_TICK - VIEWPORT_BASE_OFFSET;

/** Texture rows the levels land on, which is where a price window has to put
 *  them for the heatmap's y to be the chart's y. */
export const BAND_FIRST_ROW = BASE_TICK + LEVEL_FIRST - VIEWPORT_BASE_TICK;
export const BAND_LAST_ROW = BASE_TICK + LEVEL_LAST - VIEWPORT_BASE_TICK;

/** BKH2 header flag bits, mirroring `bkh2.ts` for a gate that cannot import
 *  TypeScript. Only the one a gate sets is here; add on demand. */
export const FLAG_UNCONFIRMED = 0x20;

/** How far a distrusted column is mixed back toward GROUND, mirroring
 *  `FRAGMENT_SRC`'s `mix(GROUND, colour, 0.45)`. A gate reads it as a ratio of
 *  distances rather than as a colour, because the fixture varies size by
 *  column and so no two columns share a pixel value to compare against. */
export const UNCONFIRMED_MIX = 0.45;

/** The three shader colours a gate reads back, at 8 bits. */
export const SCAR = [87, 15, 31];
export const GROUND = [5, 5, 8];
/** Both "outside the chart's window" and "a column marked empty", which the
 *  shader deliberately draws the same. A gate reading this has to know from its
 *  own fixture which of the two it is looking at. */
export const UNSEEDED = [33, 33, 41];

/**
 * One BKH2 frame from an explicit level list, packed to `bkh2.ts`'s reader.
 *
 * The only packer here. `frameBytes` builds the band and hands it over, and a
 * gate that needs a book of its own passes its own levels rather than a second
 * copy of these forty header bytes.
 *
 * @param slot grid slot, which sets the timestamp.
 * @param baseTick the column's own base tick.
 * @param levels `{ row, size }` each, `row` counted from `baseTick`.
 * @param flags the BKH2 header flag byte.
 * @param scaleRef the BKH2 header scale_ref. Last so no caller moves.
 * @returns the frame as bytes.
 */
export function frameBytesFor(slot, baseTick, levels, flags = 0, scaleRef = SCALE_REF) {
  const bytes = new Uint8Array(HEADER_SIZE + levels.length * ENTRY_SIZE);
  const view = new DataView(bytes.buffer);
  for (let i = 0; i < 4; i += 1) bytes[i] = 'BKH2'.charCodeAt(i);
  view.setUint8(4, 2); // version
  view.setUint8(5, flags);
  view.setUint16(6, 0, true); // symbol_id
  view.setBigUint64(12, BigInt(EPOCH0 + slot * COLUMN_MS), true);
  view.setInt32(20, baseTick, true);
  view.setUint16(24, ROW_COUNT, true);
  view.setUint16(26, scaleRef, true);
  view.setInt32(28, baseTick + 512, true); // mid_tick
  view.setUint16(32, levels.length, true); // level_count
  view.setUint16(34, 0, true); // dropped
  view.setUint8(36, 4); // tier
  view.setUint16(38, 1, true); // source_count

  for (let i = 0; i < levels.length; i += 1) {
    const { row, size } = levels[i];
    const addr = row < 512 ? row : row | 0x8000; // bids below the mid, asks above
    view.setUint16(HEADER_SIZE + i * ENTRY_SIZE, addr, true);
    view.setUint16(HEADER_SIZE + i * ENTRY_SIZE + 2, size, true);
  }
  return bytes;
}

/**
 * One BKH2 frame carrying the fixture's own band.
 *
 * @param slot grid slot, which sets the timestamp and varies the sizes.
 * @param baseTick the column's own base tick. Moving it between calls is what
 *   drives D17's re-derive, so the bench varies it and the gate holds it still.
 * @param flags the BKH2 header flag byte. Every caller passes its arguments
 *   explicitly; do not call this point-free, because `map` would hand the index
 *   in as `baseTick`.
 * @returns the frame as bytes.
 */
export function frameBytes(slot, baseTick = BASE_TICK, flags = 0) {
  const levels = [];
  for (let row = LEVEL_FIRST; row <= LEVEL_LAST; row += 1) {
    // The slot is in the size so adjacent columns differ. Identical columns
    // would paint one flat stripe, which a blank-canvas check cannot tell from
    // a shader that ignored the book.
    levels.push({ row, size: 100 + ((row * 7 + slot * 13) % 900) });
  }
  return frameBytesFor(slot, baseTick, levels, flags);
}

/** Base64, because `page.evaluate` cannot carry an ArrayBuffer across CDP. */
export function toBase64(bytes) {
  return Buffer.from(bytes).toString('base64');
}
