import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { CONTRACT_EVENT_TYPES } from '../../../types/events';
import { CONTRACT_HISTORY_DOMAINS } from '../../../types/history';
import { getMockHistory } from '../history';
import { seededStream } from '../prng';
import { buildEvent } from './events';

interface Contract {
  ws_contract: number;
  terminal_unused: { events: string[]; history: string[] };
  events: Record<string, string[]>;
  history: Record<string, string[]>;
}

// jsdom sets `import.meta.url` to an http URL, so resolve from cwd (the frontend
// package root under vitest) instead — the same file the Python suite loads.
const contract: Contract = JSON.parse(
  readFileSync(join(process.cwd(), 'contract', 'ws_contract.json'), 'utf8'),
) as Contract;

function keysExcept(obj: Record<string, unknown>, except: string): Set<string> {
  return new Set(Object.keys(obj).filter((k) => k !== except));
}

// The length arms below catch duplicates, which the set equality above cannot:
// set equality plus equal lengths implies no repeat. They are DERIVED from the
// contract rather than written as a literal, because the literal is the thing
// that went stale. It read 29 in two files at once before this phase, and a
// hand-maintained count has to be edited by whoever adds a key while nothing
// makes them. The derived form keeps the duplicate-catching property with no
// maintenance, and it cannot go stale by one.
describe('contract enumerations match ws_contract.json', () => {
  it('event types plus the declared-unused ones equal the contract event keys', () => {
    const declared = [...CONTRACT_EVENT_TYPES, ...contract.terminal_unused.events];
    expect(new Set(declared)).toEqual(new Set(Object.keys(contract.events)));
    expect(declared).toHaveLength(Object.keys(contract.events).length);
  });

  // The set equality above says the two sides agree; this says what they agree ON.
  // NEWS_STATE is an authoritative snapshot rather than an event, so both of its
  // top-level keys are lists and neither is optional — an absent list is the empty
  // one, so the chart never has to tell "no news" from "no field".
  it('NEWS_STATE carries the two snapshot lists', () => {
    expect(contract.events.NEWS_STATE).toEqual(['events', 'headlines']);
    expect(CONTRACT_EVENT_TYPES as readonly string[]).toContain('NEWS_STATE');
  });

  it('history domains plus the declared-unused ones equal the contract history keys', () => {
    const declared = [...CONTRACT_HISTORY_DOMAINS, ...contract.terminal_unused.history];
    expect(new Set(declared)).toEqual(new Set(Object.keys(contract.history)));
    expect(declared).toHaveLength(Object.keys(contract.history).length);
  });

  it('the terminal declares no signal event', () => {
    expect(CONTRACT_EVENT_TYPES as readonly string[]).not.toContain('SIGNAL_CREATED');
    expect(CONTRACT_EVENT_TYPES as readonly string[]).not.toContain('SIGNAL_UPDATED');
  });

  it('the terminal declares no signal history domain', () => {
    expect(CONTRACT_HISTORY_DOMAINS as readonly string[]).not.toContain('signal_events');
    expect(CONTRACT_HISTORY_DOMAINS as readonly string[]).not.toContain('signal_attempts');
  });

  it('the terminal declares no brief event', () => {
    expect(CONTRACT_EVENT_TYPES as readonly string[]).not.toContain('MARKET_BRIEF');
  });

  it('the terminal declares no brief history domain', () => {
    expect(CONTRACT_HISTORY_DOMAINS as readonly string[]).not.toContain('market_briefs');
    expect(CONTRACT_HISTORY_DOMAINS as readonly string[]).not.toContain('staging_market_briefs');
    expect(CONTRACT_HISTORY_DOMAINS as readonly string[]).not.toContain('mech_directives');
  });
});

describe('every mock event fixture matches the contract top-level keys (exact)', () => {
  for (const eventType of CONTRACT_EVENT_TYPES) {
    it(`${eventType}`, () => {
      const payload = buildEvent(eventType, 'gc', seededStream('gc', eventType));
      expect(payload.eventType).toBe(eventType);
      // HELLO is delivered pre-unwrapped (flat), matching the worker's normalizeFrame.
      expect(keysExcept(payload, 'eventType')).toEqual(new Set(contract.events[eventType]));
    });
  }

  it('produces ES/NQ variants with the same shape', () => {
    for (const product of ['es', 'nq'] as const) {
      const trade = buildEvent('TRADE', product, seededStream(product, 'TRADE'));
      expect(keysExcept(trade, 'eventType')).toEqual(new Set(contract.events.TRADE));
    }
  });
});

describe('every mock history domain matches the contract row keys (exact)', () => {
  for (const domain of CONTRACT_HISTORY_DOMAINS) {
    it(`${domain}`, () => {
      const reply = getMockHistory(domain, 'gc', { limit: 5 });
      // Reply is EXACTLY {instrument, rows} — no cursor/next_cursor/truncated.
      expect(new Set(Object.keys(reply))).toEqual(new Set(['instrument', 'rows']));
      expect(typeof reply.instrument).toBe('string');
      expect(reply.rows.length).toBeGreaterThan(0);
      const required = new Set(contract.history[domain]);
      for (const row of reply.rows) expect(new Set(Object.keys(row))).toEqual(required);
    });
  }
});

// The mock emits ISO-string cursors for the P5/P6 RANGE domains (real-backend
// parity); every other domain stays numeric. Coerce either shape to epoch seconds so
// the paging-semantics assertions hold regardless of the emitted cursor type.
const toEpoch = (v: unknown): number =>
  typeof v === 'number' ? v : Math.round(Date.parse(v as string) / 1000);

describe('getMockHistory paging semantics (§4.4)', () => {
  it('is deterministic for identical params', () => {
    const a = getMockHistory('large_trades', 'gc', { before: 1_780_000_000, limit: 10 });
    const b = getMockHistory('large_trades', 'gc', { before: 1_780_000_000, limit: 10 });
    expect(a).toEqual(b);
  });

  it('returns ascending rows strictly before `before`, paging older across disjoint pages', () => {
    const cf = 'ts';
    let before: number | undefined = undefined;
    const pageOldest: number[] = [];
    for (let page = 0; page < 3; page++) {
      const { rows } = getMockHistory('large_trades', 'gc', { before, limit: 8 });
      expect(rows.length).toBe(8);
      const cursors = rows.map((r) => toEpoch(r[cf]));
      // ascending
      expect([...cursors].sort((x, y) => x - y)).toEqual(cursors);
      // strictly before the previous page's oldest
      if (before !== undefined) for (const c of cursors) expect(c).toBeLessThan(before);
      pageOldest.push(cursors[0]);
      before = cursors[0];
    }
    // pages are disjoint + strictly older
    expect(pageOldest[0]).toBeGreaterThan(pageOldest[1]);
    expect(pageOldest[1]).toBeGreaterThan(pageOldest[2]);
  });

  it('applies `since` as an inclusive lower bound', () => {
    const all = getMockHistory('delta', 'gc', { limit: 240 }).rows.map((r) => toEpoch(r.timestamp));
    const since = all[Math.floor(all.length / 2)];
    const { rows } = getMockHistory('delta', 'gc', { since, limit: 240 });
    for (const r of rows) expect(toEpoch(r.timestamp)).toBeGreaterThanOrEqual(since);
  });

  it('an empty page is terminal (before ≤ earliest cursor)', () => {
    const { rows } = getMockHistory('large_trades', 'gc', { before: 1, limit: 10 });
    expect(rows).toEqual([]);
  });

  it('caps options_strikes at 2500', () => {
    // series is only 240 long, but the cap must not throw and must clamp the limit
    const { rows } = getMockHistory('options_strikes', 'gc', { limit: 999999 });
    expect(rows.length).toBeLessThanOrEqual(2500);
  });
});

// §5 P6 Fix 5 — the live mock must emit the REAL LEVEL_REACTION / COB regime enums.
// The old mock used 'HOLD'/'BREAK' states + book-balance regimes and NEVER emitted
// the S1/S2 terminals, so the live tape's HELD/BROKEN path was never exercised.
describe('live-mock enum fidelity — LEVEL_REACTION + COB regime (real wire)', () => {
  const LR_NON_TERMINAL = new Set(['TRACKING', 'APPROACH', 'TEST', 'REVERSAL_WATCH', 'BREAK_TEST']);
  const LR_TERMINAL = new Set([
    'S1_CONFIRMED',
    'S2_CONFIRMED',
    'S3_CONFIRMED',
    'S4_BALANCE',
    'S5_WATCH',
    'S6_PHANTOM',
  ]);
  const LR_STATES = new Set([...LR_NON_TERMINAL, ...LR_TERMINAL]);
  const COB_REGIMES = new Set(['UNKNOWN', 'RANGE', 'UPTREND', 'DOWNTREND', 'BREAKOUT_IMMINENT', 'TRANSITIONAL']);

  it('LEVEL_REACTION uses real states (incl. S1/S2 terminals), support/resistance kind, correlated outcome', () => {
    const rng = seededStream('gc', 'LEVEL_REACTION');
    const seenStates = new Set<string>();
    for (let i = 0; i < 500; i++) {
      const ev = buildEvent('LEVEL_REACTION', 'gc', rng);
      const state = ev.state as string;
      expect(LR_STATES.has(state)).toBe(true);
      expect(['support', 'resistance']).toContain(ev.kind);
      expect(LR_NON_TERMINAL.has(ev.prev_state as string)).toBe(true);
      // the serializer sets `outcome` (scenario) only on terminal states
      if (LR_TERMINAL.has(state)) expect(ev.outcome).toBe(state);
      else expect(ev.outcome).toBeNull();
      seenStates.add(state);
    }
    // the live HELD / BROKEN chip + terminal badges are now reachable
    expect(seenStates.has('S1_CONFIRMED')).toBe(true);
    expect(seenStates.has('S2_CONFIRMED')).toBe(true);
  });

  it('COB_SNAPSHOT regime.state uses the real LiquidityDynamics regime axis', () => {
    const rng = seededStream('gc', 'COB_SNAPSHOT');
    for (let i = 0; i < 200; i++) {
      const ev = buildEvent('COB_SNAPSHOT', 'gc', rng);
      const regime = ev.regime as { state: string };
      expect(COB_REGIMES.has(regime.state)).toBe(true);
    }
  });
});
