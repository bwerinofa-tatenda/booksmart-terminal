import { describe, expect, it } from 'vitest';

import { classifyClose, classifyProbeResult } from './reconnectPolicy';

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

describe('classifyProbeResult — token-less probe discriminator (§5 P2 fix)', () => {
  it('probe OPENS ⇒ server reachable ⇒ token genuinely rejected ⇒ unauthorized', () => {
    // Worker then posts `unauthorized` → ConnectionManager.onUnauthorized → clearSession.
    expect(classifyProbeResult(true)).toBe('unauthorized');
  });

  it('probe FAILS ⇒ server unreachable ⇒ reconnect (session kept, backoff continues)', () => {
    // Worker takes the scheduleReconnect() branch — it NEVER posts `unauthorized`,
    // so onUnauthorized/clearSession is not invoked and a VALID token survives.
    expect(classifyProbeResult(false)).toBe('reconnect');
  });

  it('the unreachable path is never classified unauthorized (clearSession guard)', () => {
    // Regression: a backend down at page load must not clear a valid session.
    expect(classifyProbeResult(false)).not.toBe('unauthorized');
  });
});

describe('never-opened close → probe decision matrix (§5 P2 fix)', () => {
  // The two-stage decision the worker runs for a socket that closed before onopen.
  const decide = (sessionEverOpened: boolean, probeOpened: boolean): string => {
    const disposition = classifyClose(false, sessionEverOpened);
    // Only a never-opened close (`unauthorized`) triggers the probe; a post-open
    // drop reconnects WITHOUT probing (unchanged behaviour).
    return disposition === 'unauthorized' ? classifyProbeResult(probeOpened) : disposition;
  };

  it('never-opened + probe opens → unauthorized (confirmed 401)', () => {
    expect(decide(false, true)).toBe('unauthorized');
  });

  it('never-opened + probe fails → reconnect (unreachable, session intact)', () => {
    expect(decide(false, false)).toBe('reconnect');
  });

  it('post-open drop → reconnect, no probe consulted (probe result irrelevant)', () => {
    expect(decide(true, true)).toBe('reconnect');
    expect(decide(true, false)).toBe('reconnect');
  });
});
