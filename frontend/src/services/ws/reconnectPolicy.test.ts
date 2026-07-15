import { describe, expect, it } from 'vitest';

import { classifyClose } from './reconnectPolicy';

describe('classifyClose — WS reconnect state machine (§5 P2)', () => {
  it('intentional close → stopped (no retry), regardless of open history', () => {
    expect(classifyClose(true, false)).toBe('stopped');
    expect(classifyClose(true, true)).toBe('stopped');
  });

  it('initial upgrade rejected before any open → unauthorized (route to login)', () => {
    // First connect of the session, socket closes before onopen (bad token / refused).
    expect(classifyClose(false, false)).toBe('unauthorized');
  });

  it('REGRESSION: post-open drop → reconnect, NOT unauthorized', () => {
    // Once ANY socket in the session has opened, a later close-before-reopen is a
    // transient outage (e.g. a backend restart) and must keep backing off — it must
    // NEVER be reclassified as unauthorized (the P2-review BLOCKING bug: per-socket
    // `everOpened` reset on every reconnect logged the operator out on any restart).
    expect(classifyClose(false, true)).toBe('reconnect');
  });

  it('full truth table', () => {
    const table: Array<[boolean, boolean, ReturnType<typeof classifyClose>]> = [
      [true, true, 'stopped'],
      [true, false, 'stopped'],
      [false, false, 'unauthorized'],
      [false, true, 'reconnect'],
    ];
    for (const [intentional, everOpened, expected] of table) {
      expect(classifyClose(intentional, everOpened)).toBe(expected);
    }
  });
});
