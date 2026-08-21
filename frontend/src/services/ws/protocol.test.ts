import { describe, expect, it } from 'vitest';
import {
  buildConnectionSubprotocols,
  buildRequestFrame,
  frameToWorkerMessage,
  isoToEpochSeconds,
  isReplyFrame,
  normalizeFrame,
  restoredDataEpoch,
  restoredFrom,
  WIRE_PROTOCOL_AUTH_PREFIX,
  WIRE_SUBPROTOCOLS,
} from './protocol';

describe('buildRequestFrame', () => {
  it('spreads params first so caller data cannot overwrite action/reqId', () => {
    const frame = JSON.parse(
      buildRequestFrame('req-1', 'get_history', { action: 'evil', reqId: 'evil', domain: 'delta' }),
    );
    expect(frame.action).toBe('get_history');
    expect(frame.reqId).toBe('req-1');
    expect(frame.domain).toBe('delta');
  });

  it('works with no params', () => {
    const frame = JSON.parse(buildRequestFrame('r', 'get_hello'));
    expect(frame).toEqual({ action: 'get_hello', reqId: 'r' });
  });
});

describe('buildConnectionSubprotocols', () => {
  it('returns a fresh array and never mutates the shared constant', () => {
    const before = [...WIRE_SUBPROTOCOLS];
    const withToken = buildConnectionSubprotocols('abc');
    expect(withToken).toContain(`${WIRE_PROTOCOL_AUTH_PREFIX}abc`);
    expect([...WIRE_SUBPROTOCOLS]).toEqual(before); // unchanged
    expect(buildConnectionSubprotocols()).not.toBe(buildConnectionSubprotocols()); // fresh each call
  });

  it('omits the auth entry with no token', () => {
    expect(buildConnectionSubprotocols()).toEqual([...WIRE_SUBPROTOCOLS]);
  });
});

describe('normalizeFrame', () => {
  it('unwraps HELLO .data to a flat frame', () => {
    const out = normalizeFrame({ eventType: 'HELLO', data: { product: { x: 1 }, server: { y: 2 } } });
    expect(out).toEqual({ eventType: 'HELLO', product: { x: 1 }, server: { y: 2 } });
  });

  it('passes other events through untouched', () => {
    const trade = { eventType: 'TRADE', price: 1, volume: 2 };
    expect(normalizeFrame(trade)).toBe(trade);
  });

  describe('ts/timestamp ISO → epoch normalization (mock↔live parity)', () => {
    it('coerces an ISO `ts` string to epoch seconds', () => {
      const iso = '2026-07-13T10:00:00Z';
      const out = normalizeFrame({ eventType: 'OPTIONS_LADDER', ts: iso });
      expect(out.ts).toBe(Math.round(Date.parse(iso) / 1000));
      expect(typeof out.ts).toBe('number');
    });

    it('coerces an ISO `timestamp` string to epoch seconds', () => {
      const iso = '2026-07-13T10:00:00Z';
      const out = normalizeFrame({ eventType: 'DELTA', timestamp: iso });
      expect(out.timestamp).toBe(Math.round(Date.parse(iso) / 1000));
    });

    it('passes an already-numeric epoch through untouched (same reference)', () => {
      const frame = { eventType: 'OPTIONS_LADDER', ts: 1_780_000_000 };
      const out = normalizeFrame(frame);
      expect(out).toBe(frame);
      expect(out.ts).toBe(1_780_000_000);
    });

    it('leaves an unparseable string as-is (never NaN)', () => {
      const out = normalizeFrame({ eventType: 'DELTA', timestamp: 'not-a-date' });
      expect(out.timestamp).toBe('not-a-date');
    });

    // Fix 1: the signal serializers strip `+00:00`, so a SIGNAL_CREATED `timestamp` is a
    // tz-LESS ISO UTC string. `Date.parse` would read it as LOCAL (epoch skewed by the
    // machine's offset); we assume UTC. The expected epoch is computed via `Date.UTC`
    // (tz-independent), so this assertion holds regardless of the runner's TZ.
    it('parses a tz-LESS date-time as UTC (tz-independent), fixing signal frames', () => {
      const expected = Math.round(Date.UTC(2026, 6, 13, 10, 0, 0) / 1000); // 2026-07-13T10:00:00Z
      const out = normalizeFrame({ eventType: 'SIGNAL_CREATED', timestamp: '2026-07-13T10:00:00' });
      expect(out.timestamp).toBe(expected);
      // A tz-less string and its explicit-Z equivalent resolve to the SAME epoch.
      expect(out.timestamp).toBe(normalizeFrame({ eventType: 'SIGNAL_CREATED', timestamp: '2026-07-13T10:00:00Z' }).timestamp);
    });

    it('does NOT touch exchange_timestamp (stays ISO for the P4a chart path)', () => {
      const iso = '2026-07-13T10:00:00.123Z';
      const out = normalizeFrame({ eventType: 'TRADE', exchange_timestamp: iso, price: 1 });
      expect(out.exchange_timestamp).toBe(iso);
    });

    it('normalizes the HELLO-unwrapped frame without inventing ts fields', () => {
      const out = normalizeFrame({ eventType: 'HELLO', data: { product: { x: 1 }, server: { y: 2 } } });
      expect(out).toEqual({ eventType: 'HELLO', product: { x: 1 }, server: { y: 2 } });
      expect('ts' in out).toBe(false);
    });
  });
});

describe('isoToEpochSeconds (shared signal + frame UTC rule)', () => {
  const expected = Math.round(Date.UTC(2026, 6, 13, 10, 0, 0) / 1000);

  it('assumes UTC for a tz-less date-time (independent of the runner TZ)', () => {
    expect(isoToEpochSeconds('2026-07-13T10:00:00')).toBe(expected);
  });

  it('leaves an already-zoned string untouched (Z and ±HH:MM)', () => {
    expect(isoToEpochSeconds('2026-07-13T10:00:00Z')).toBe(expected);
    expect(isoToEpochSeconds('2026-07-13T10:00:00+00:00')).toBe(expected);
    // a real offset is honoured, never overridden to UTC
    expect(isoToEpochSeconds('2026-07-13T05:00:00-05:00')).toBe(expected);
  });

  it('handles fractional seconds on a tz-less date-time', () => {
    expect(isoToEpochSeconds('2026-07-13T10:00:00.250')).toBe(expected); // rounds to the second
  });

  it('returns null for a non-date-time / unparseable string', () => {
    expect(isoToEpochSeconds('not-a-date')).toBeNull();
  });
});

describe('isReplyFrame', () => {
  it('recognises REPLY frames with a string reqId', () => {
    expect(isReplyFrame({ eventType: 'REPLY', reqId: 'r', ok: true })).toBe(true);
    expect(isReplyFrame({ eventType: 'TRADE', reqId: 'r' })).toBe(false);
    expect(isReplyFrame({ eventType: 'REPLY', ok: true })).toBe(false);
  });
});

describe('restoredFrom (S43 staleness marker)', () => {
  it('reads the restore epoch off a frame the server served from saved state', () => {
    expect(restoredFrom({ eventType: 'DELTA', restored_from: 1_753_030_000 })).toBe(1_753_030_000);
  });

  it('is null for a LIVE frame — the marker is absent, never zero', () => {
    // A live frame must NOT read as "restored at epoch 0", or the badge latches on forever.
    expect(restoredFrom({ eventType: 'DELTA', ts: 1 })).toBeNull();
  });

  it('rejects a non-finite / wrong-typed marker rather than badging a bogus date', () => {
    expect(restoredFrom({ restored_from: '1753030000' })).toBeNull();
    expect(restoredFrom({ restored_from: Number.NaN })).toBeNull();
    expect(restoredFrom({ restored_from: null })).toBeNull();
  });
});

describe('restoredDataEpoch (S43 — the age the badge DISPLAYS)', () => {
  // The state file's `saved_at`, and the real data times measured inside it.
  const SAVED_AT = 1_753_430_277; // 2026-07-25 07:57Z — container shutdown
  const FRI_CLOSE = 1_753_390_740; // 2026-07-24 20:59Z — DELTA's own time
  const FOSSIL = 1_752_966_300; // 2026-07-19 23:05Z — PRICE_TICK's own time

  it('prefers the frame’s OWN time over the file’s save time', () => {
    // The bug this exists to fix: `saved_at` is when the server last shut down, which
    // is decoupled from when the data stopped moving and is always the NEWER of the
    // pair — so displaying it makes dead data look FRESHER than it is.
    expect(restoredDataEpoch({ eventType: 'DELTA', restored_from: SAVED_AT, ts: FRI_CLOSE })).toBe(
      FRI_CLOSE,
    );
    expect(
      restoredDataEpoch({ eventType: 'DELTA', restored_from: SAVED_AT, timestamp: FRI_CLOSE }),
    ).toBe(FRI_CLOSE);
  });

  it('is a FIVE-DAY correction on the fossil rings, not a rounding one', () => {
    const shown = restoredDataEpoch({
      eventType: 'PRICE_TICK',
      restored_from: SAVED_AT,
      ts: FOSSIL,
    });
    expect(shown).toBe(FOSSIL);
    expect((SAVED_AT - (shown as number)) / 86_400).toBeGreaterThan(5);
  });

  it('stays null for a live frame — an own timestamp alone is not staleness', () => {
    // Every live frame carries `ts`. Only the marker distinguishes a dead-session
    // replay from a legitimately slow-moving live snapshot.
    expect(restoredDataEpoch({ eventType: 'DELTA', ts: FRI_CLOSE })).toBeNull();
  });

  it('falls back to the stamp when the frame carries no usable own epoch', () => {
    // Still correctly flagged as restored — just dated less precisely. Failing OPEN
    // here would mean an unmarked restore, the exact failure S43 fixes.
    expect(restoredDataEpoch({ eventType: 'DELTA', restored_from: SAVED_AT })).toBe(SAVED_AT);
    expect(restoredDataEpoch({ restored_from: SAVED_AT, ts: 'not-a-number' })).toBe(SAVED_AT);
    expect(restoredDataEpoch({ restored_from: SAVED_AT, ts: Number.NaN })).toBe(SAVED_AT);
  });

  it('never dates the badge to 1970 on a zero/negative own epoch', () => {
    expect(restoredDataEpoch({ restored_from: SAVED_AT, ts: 0 })).toBe(SAVED_AT);
    expect(restoredDataEpoch({ restored_from: SAVED_AT, ts: -1 })).toBe(SAVED_AT);
  });

  it('ignores an own timestamp NEWER than the save — the save bounds the data', () => {
    // A frame cannot have been produced after the file that stored it; if it claims
    // to have been, the stamp is the trustworthy bound.
    expect(restoredDataEpoch({ restored_from: FRI_CLOSE, ts: SAVED_AT })).toBe(FRI_CLOSE);
  });
});

describe('frameToWorkerMessage', () => {
  function column(): Uint8Array {
    const frame = new Uint8Array(44);
    frame.set([0x42, 0x4b, 0x48, 0x32]);
    return frame;
  }

  it('routes a column frame to a heat message', () => {
    const routed = frameToWorkerMessage(column());

    expect(routed?.msg.type).toBe('heat');
  });

  it('hands the column buffer over rather than copying it', () => {
    const frame = column();

    const routed = frameToWorkerMessage(frame);

    // Identity on both, and the same object in each: postMessage copies a
    // buffer that is not in the transfer list, which at 20 Hz is the cost the
    // binary format was chosen to avoid.
    const msg = routed?.msg as { type: 'heat'; frame: ArrayBuffer };
    expect(msg.frame).toBe(frame.buffer);
    // `toBe` on the element, not `toEqual` on the list. Two ArrayBuffers have
    // no enumerable own properties, so `toEqual` finds them equal whatever
    // they hold: it passes against a transfer list naming a fresh empty
    // buffer, which transfers nothing and copies the column.
    expect(routed?.transfer).toHaveLength(1);
    expect(routed?.transfer?.[0]).toBe(frame.buffer);
  });

  it('routes an event frame to an event message, normalized', () => {
    const routed = frameToWorkerMessage({ eventType: 'HELLO', data: { product: 'GC' } });

    expect(routed?.msg).toEqual({
      type: 'event',
      event: { eventType: 'HELLO', product: 'GC' },
    });
  });

  it('transfers nothing for an event frame', () => {
    const routed = frameToWorkerMessage({ eventType: 'signal.new' });

    expect(routed?.transfer).toBeUndefined();
  });

  it('routes a column BEFORE the object branch', () => {
    // The ordering arm, and the reason this function exists. A Uint8Array is
    // an object, so a column reaching the event branch is posted as an event
    // with no error anywhere: the frames simply stop arriving.
    const routed = frameToWorkerMessage(column());

    expect(routed?.msg.type).not.toBe('event');
  });

  it('routes a decoded scalar to nothing', () => {
    expect(frameToWorkerMessage(66 as unknown as Record<string, unknown>)).toBeNull();
  });

  function distinctColumn(): Uint8Array {
    const frame = column();
    // A distinctive payload, because the assertions below compare the posted
    // bytes against the frame's. Against a zero frame inside a zero buffer
    // every 44-byte slice is equal and the comparison proves nothing.
    for (let i = 4; i < frame.length; i += 1) frame[i] = i;
    return frame;
  }

  /** The column at byte 32 of a 120-byte buffer, with its own view. */
  function embedded(): { backing: Uint8Array; view: Uint8Array } {
    const backing = new Uint8Array(120).fill(0xee);
    backing.set(distinctColumn(), 32);
    return { backing, view: backing.subarray(32, 76) };
  }

  it('hands over the column bytes when the frame is a view into a larger buffer', () => {
    // Council minor N6. `decodeFrame` passes a Uint8Array straight through, so
    // the view this function receives is whatever the caller handed it, and
    // `.buffer` alone reads from the START of that buffer for its WHOLE
    // length. `decodeBkh2` gets this right, passing byteOffset and byteLength
    // into its DataView, so the two halves of one path disagree about the same
    // frame: the decoder is offset-correct and the router is not.
    const { view } = embedded();

    const routed = frameToWorkerMessage(view);

    const msg = routed?.msg as { type: 'heat'; frame: ArrayBuffer };
    expect(new Uint8Array(msg.frame)).toEqual(view);
  });

  it('does not hand the surrounding buffer over when the frame is a view into it', () => {
    // The second half, and the reason the fix cannot simply widen the frame.
    // Transfer DETACHES, so posting the backing buffer takes out every other
    // view onto it as well. What is posted and what is transferred have to be
    // the same object, and neither can be the buffer the frame sits inside.
    const { backing, view } = embedded();

    const routed = frameToWorkerMessage(view);

    const msg = routed?.msg as { type: 'heat'; frame: ArrayBuffer };
    expect(routed?.transfer).toHaveLength(1);
    expect(routed?.transfer?.[0]).toBe(msg.frame);
    expect(msg.frame).not.toBe(backing.buffer);
    expect(msg.frame.byteLength).toBe(44);
  });
});
