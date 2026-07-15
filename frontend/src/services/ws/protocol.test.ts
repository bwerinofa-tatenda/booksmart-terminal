import { describe, expect, it } from 'vitest';
import {
  buildConnectionSubprotocols,
  buildRequestFrame,
  isoToEpochSeconds,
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
