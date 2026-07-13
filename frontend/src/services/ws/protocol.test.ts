import { describe, expect, it } from 'vitest';
import {
  buildConnectionSubprotocols,
  buildRequestFrame,
  isReplyFrame,
  normalizeFrame,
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

describe('isReplyFrame', () => {
  it('recognises REPLY frames with a string reqId', () => {
    expect(isReplyFrame({ eventType: 'REPLY', reqId: 'r', ok: true })).toBe(true);
    expect(isReplyFrame({ eventType: 'TRADE', reqId: 'r' })).toBe(false);
    expect(isReplyFrame({ eventType: 'REPLY', ok: true })).toBe(false);
  });
});
