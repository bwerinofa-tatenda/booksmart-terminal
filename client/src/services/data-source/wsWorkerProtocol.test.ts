/**
 * Phase 5 — unit tests for the WebSocket worker's pure helpers.
 *
 * The actual Worker glue in `ws.worker.ts` cannot run under vitest/jsdom,
 * but all of its decode/dispatch logic flows through this module, so these
 * tests cover the contract the worker ships between main thread and server.
 */

import { describe, it, expect } from 'vitest';
import { encode as msgpackEncode } from '@msgpack/msgpack';
import {
  buildRequestFrame,
  decodeFrame,
  isReplyFrame,
  computeBackoffMs,
  REPLY_EVENT_TYPE,
  WIRE_PROTOCOL_BINARY,
  WIRE_PROTOCOL_JSON,
  WIRE_SUBPROTOCOLS,
  BACKOFF_BASE_MS,
  BACKOFF_MAX_MS,
} from './wsWorkerProtocol';

describe('wsWorkerProtocol constants', () => {
  it('exposes the binary subprotocol name the server expects', () => {
    expect(WIRE_PROTOCOL_BINARY).toBe('booksmart-binary-v1');
  });

  it('exposes the json subprotocol name the server expects', () => {
    expect(WIRE_PROTOCOL_JSON).toBe('booksmart-json-v1');
  });

  it('lists binary first so the server prefers MessagePack', () => {
    expect(WIRE_SUBPROTOCOLS[0]).toBe(WIRE_PROTOCOL_BINARY);
    expect(WIRE_SUBPROTOCOLS[1]).toBe(WIRE_PROTOCOL_JSON);
  });
});

describe('decodeFrame', () => {
  it('parses a JSON text frame', () => {
    const payload = { eventType: 'TRADE', p: 4825.5, v: 12 };
    const json = JSON.stringify(payload);
    const decoded = decodeFrame(json);
    expect(decoded).toEqual(payload);
  });

  it('decodes a MessagePack Uint8Array frame', () => {
    const payload = {
      eventType: 'DEPTH_SNAPSHOT',
      t: 1744780800.125,
      mid: 4825.05,
      levels: [{ p: 4825, bs: 10, as: 20 }],
    };
    const bin = msgpackEncode(payload);
    const decoded = decodeFrame(bin);
    expect(decoded).toEqual(payload);
  });

  it('decodes a MessagePack ArrayBuffer frame', () => {
    const payload = { eventType: 'BBO', bp: 4825, ap: 4825.1 };
    const bin = msgpackEncode(payload);
    // Force through an ArrayBuffer to exercise that branch of decodeFrame.
    const ab = bin.buffer.slice(
      bin.byteOffset,
      bin.byteOffset + bin.byteLength,
    ) as ArrayBuffer;
    const decoded = decodeFrame(ab);
    expect(decoded).toEqual(payload);
  });

  it('round-trips the full DEPTH_SNAPSHOT contract through MessagePack', () => {
    const snap = {
      eventType: 'DEPTH_SNAPSHOT',
      t: 1744780800.375,
      mid: null,
      levels: Array.from({ length: 40 }, (_, i) => ({
        p: 4800 + i * 0.1,
        bs: 10 + i,
        as: 20 + i,
      })),
    };
    const bin = msgpackEncode(snap);
    const decoded = decodeFrame(bin) as typeof snap;
    expect(decoded.eventType).toBe(snap.eventType);
    expect(decoded.t).toBe(snap.t);
    expect(decoded.mid).toBeNull();
    expect(decoded.levels).toHaveLength(40);
    expect(decoded.levels[0]).toEqual({ p: 4800, bs: 10, as: 20 });
    expect(decoded.levels[39]).toEqual({ p: 4803.9, bs: 49, as: 59 });
  });

  it('throws on malformed JSON text so the caller can log + skip the frame', () => {
    expect(() => decodeFrame('not-json')).toThrow();
  });
});

describe('request/reply framing', () => {
  it('builds a request frame carrying action, reqId, and flattened params', () => {
    const frame = buildRequestFrame('r1', 'list_signals', { killzone: 'NY1', limit: 100 });
    expect(JSON.parse(frame)).toEqual({
      action: 'list_signals',
      reqId: 'r1',
      killzone: 'NY1',
      limit: 100,
    });
  });

  it('builds a request frame with no params', () => {
    const frame = buildRequestFrame('r2', 'list_briefs');
    expect(JSON.parse(frame)).toEqual({ action: 'list_briefs', reqId: 'r2' });
  });

  it('round-trips a request frame through decodeFrame (mock-worker path)', () => {
    const frame = buildRequestFrame('r3', 'get_brief', { id: 9 });
    expect(decodeFrame(frame)).toEqual({ action: 'get_brief', reqId: 'r3', id: 9 });
  });

  it('recognizes a REPLY frame with a string reqId', () => {
    const reply = decodeFrame(
      JSON.stringify({ eventType: REPLY_EVENT_TYPE, reqId: 'r3', ok: true, data: [] }),
    );
    expect(isReplyFrame(reply)).toBe(true);
  });

  it('does not treat a normal event frame as a REPLY', () => {
    expect(isReplyFrame({ eventType: 'TRADE', price: 1 })).toBe(false);
  });

  it('does not treat a REPLY-typed frame without a reqId as a REPLY', () => {
    expect(isReplyFrame({ eventType: REPLY_EVENT_TYPE })).toBe(false);
  });
});

describe('computeBackoffMs', () => {
  const zero = () => 0;
  const one = () => 1;

  it('matches the documented base delay on the first attempt with zero jitter', () => {
    expect(computeBackoffMs(0, zero)).toBe(BACKOFF_BASE_MS);
  });

  it('doubles per attempt until capping', () => {
    expect(computeBackoffMs(0, zero)).toBe(1000);
    expect(computeBackoffMs(1, zero)).toBe(2000);
    expect(computeBackoffMs(2, zero)).toBe(4000);
    expect(computeBackoffMs(3, zero)).toBe(8000);
    expect(computeBackoffMs(4, zero)).toBe(16000);
  });

  it('caps exponential growth at BACKOFF_MAX_MS', () => {
    expect(computeBackoffMs(20, zero)).toBe(BACKOFF_MAX_MS);
  });

  it('adds jitter proportional to rand()', () => {
    expect(computeBackoffMs(0, zero)).toBe(1000);
    expect(computeBackoffMs(0, one)).toBe(1000 + 1000);
  });

  it('uses Math.random by default — returns a positive number', () => {
    const v = computeBackoffMs(0);
    expect(v).toBeGreaterThanOrEqual(BACKOFF_BASE_MS);
    expect(v).toBeLessThanOrEqual(BACKOFF_BASE_MS + 1000);
  });
});
