/**
 * Pure frame decoder — JSON (text), MessagePack (binary), or a BKH2 heatmap
 * column returned raw. Exposed standalone so vitest can exercise it without
 * spawning a Worker (§2.6 port of the v1 `wsWorkerProtocol.decodeFrame`).
 *
 * The caller narrows on `instanceof Uint8Array` for a column, and on the
 * returned object's `eventType` to drive dispatch for everything else.
 */

import { decode as msgpackDecode } from '@msgpack/msgpack';

/** "BKH2". Kept here rather than imported from the heatmap feature so the
 * transport does not depend on it; `bkh2.ts` exports the same four characters
 * and `codec.test.ts` pins the bytes. */
const BKH2_MAGIC = [0x42, 0x4b, 0x48, 0x32];

function isColumnFrame(view: Uint8Array): boolean {
  // All four bytes, not the first: 0x42 is also msgpack's positive fixint 66,
  // and BKH1 differs from BKH2 in the fourth byte alone. A short frame needs
  // no length guard, because an index past the end of a Uint8Array reads
  // `undefined` rather than throwing, and that equals no byte.
  return BKH2_MAGIC.every((byte, index) => view[index] === byte);
}

export function decodeFrame(
  data: string | ArrayBuffer | Uint8Array,
): Record<string, unknown> | Uint8Array {
  if (typeof data === 'string') {
    return JSON.parse(data) as Record<string, unknown>;
  }
  const view = data instanceof Uint8Array ? data : new Uint8Array(data);
  if (isColumnFrame(view)) {
    // Returned whole and undecoded. `decodeBkh2` owns the other 36 header
    // bytes, and the worker transfers this buffer rather than copying it.
    return view;
  }
  return msgpackDecode(view) as Record<string, unknown>;
}
