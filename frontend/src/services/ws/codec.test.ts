/**
 * `decodeFrame` and the third frame shape, per POC Phase 2 Step 2.5.
 *
 * Two binary formats now arrive on one socket. MessagePack carries the event
 * stream and BKH2 carries a heatmap column, and BKH2 is not msgpack: handing it
 * to `msgpackDecode` cannot produce the column and does not fail in a way that
 * names the cause either, because the frame's first byte is `B`, which msgpack
 * reads as a positive fixint. The codec has to tell them apart before it
 * decodes, and the four magic bytes are what tells them apart.
 *
 * This file stops at "returned raw". Decoding BKH2 is `decodeBkh2`'s job and
 * `features/heatmap/bkh2.test.ts` pins it; the codec deliberately knows nothing
 * about the other 36 header bytes, so a header change is one test's problem
 * rather than two.
 */

import { encode as msgpackEncode } from '@msgpack/msgpack';
import { describe, expect, it } from 'vitest';

import { decodeFrame } from './codec';

/**
 * The first four bytes of a BKH2 frame, then filler. Only the magic is read here.
 *
 * The return is `Uint8Array<ArrayBuffer>` rather than a bare `Uint8Array`,
 * because the bare form's buffer is `ArrayBufferLike`, which admits
 * `SharedArrayBuffer` and so does not satisfy `decodeFrame`. A socket delivers
 * an `ArrayBuffer`, which is what this arm is meant to exercise.
 */
function bkh2Frame(): Uint8Array<ArrayBuffer> {
  const frame = new Uint8Array(40 + 4);
  frame.set([0x42, 0x4b, 0x48, 0x32]); // "BKH2"
  frame[4] = 2; // version, so the filler is not uniformly zero
  frame[40] = 0xff;
  return frame;
}

describe('decodeFrame', () => {
  it('returns a binary column frame raw rather than msgpack-decoding it', () => {
    const frame = bkh2Frame();

    const decoded = decodeFrame(frame.buffer);

    expect(decoded).toBeInstanceOf(Uint8Array);
    expect(Array.from(decoded as Uint8Array)).toEqual(Array.from(frame));
  });

  it('still msgpack-decodes a binary event frame', () => {
    // The positive control, and it is what kills the mutation Step 2.5 names:
    // deleting the magic check returns EVERY binary frame raw, which no arm
    // above can see because a BKH2 frame comes back raw either way.
    const encoded = msgpackEncode({ eventType: 'signal.new', payload: { id: 7 } });

    const decoded = decodeFrame(encoded);

    expect(decoded).not.toBeInstanceOf(Uint8Array);
    expect(decoded).toEqual({ eventType: 'signal.new', payload: { id: 7 } });
  });

  it('still JSON-parses a text frame', () => {
    const decoded = decodeFrame(JSON.stringify({ eventType: 'ping' }));

    expect(decoded).toEqual({ eventType: 'ping' });
  });

  it('does not return a BKH1 frame raw', () => {
    // The arm that pins all four bytes. BKH1 and BKH2 differ in the fourth
    // alone, which is deliberate on the producing side so a divergence between
    // the two formats is visible in the magic, and it is the only frame shape
    // that can reach here with a matching first byte and a different meaning.
    // A valid msgpack frame cannot: 0x42 is the fixint 66, so a msgpack frame
    // starting with it is that one byte and nothing more.
    const frame = new Uint8Array(40);
    frame.set([0x42, 0x4b, 0x48, 0x31]); // "BKH1"

    expect(() => decodeFrame(frame.buffer)).toThrow();
  });

  it('does not treat a truncated magic as a column', () => {
    const frame = Uint8Array.from([0x42, 0x4b]);

    expect(() => decodeFrame(frame.buffer)).toThrow();
  });

  it('does not mistake a msgpack frame that happens to start with B for a column', () => {
    // 0x42 is "B" and also msgpack's positive fixint 66, so the first byte on
    // its own decides nothing. All four have to match, or an event frame whose
    // first byte collides is returned raw and silently stops being an event.
    const encoded = msgpackEncode(66);
    expect(encoded[0]).toBe(0x42);

    expect(decodeFrame(encoded)).toBe(66);
  });
});
