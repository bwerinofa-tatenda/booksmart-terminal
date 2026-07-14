import { describe, expect, it } from 'vitest';
import { normalizeHistoryRows } from './historyRow';

describe('normalizeHistoryRows', () => {
  const iso = '2026-05-28T00:00:00.000Z';
  const epoch = Math.round(Date.parse(iso) / 1000);

  it('coerces ISO ts/timestamp strings to epoch seconds (leaving other fields alone)', () => {
    const out = normalizeHistoryRows([{ ts: iso, price: 2650 }], 'ts');
    expect(out[0].ts).toBe(epoch);
    expect(out[0].price).toBe(2650);
  });

  it('passes already-numeric epochs through untouched, keeping row identity (copy-on-write)', () => {
    const row = { timestamp: 1_780_000_000, x: 2 };
    const out = normalizeHistoryRows([row], 'timestamp');
    expect(out[0].timestamp).toBe(1_780_000_000);
    expect(out[0]).toBe(row); // no allocation when nothing changed
  });

  it('coerces a domain cursor field that is neither ts nor timestamp', () => {
    const out = normalizeHistoryRows([{ created_at: iso }], 'created_at');
    expect(out[0].created_at).toBe(epoch);
  });

  it('leaves an unparseable string as-is (downstream finiteNumber → null null-state)', () => {
    const out = normalizeHistoryRows([{ ts: 'not-a-date' }], 'ts');
    expect(out[0].ts).toBe('not-a-date');
  });

  it('leaves an absent epoch field absent', () => {
    const out = normalizeHistoryRows([{ price: 1 }], 'ts');
    expect('ts' in out[0]).toBe(false);
  });
});
