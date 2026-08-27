/**
 * SignalBoard card "▸ Decision" section (§5W2 P13). Asserts: a signal WITHOUT an
 * `emission_decision` renders NO Decision section (byte-identical vs the pre-P13 / P9
 * card); a signal WITH one gains an expandable section rendering the real-shape decision
 * (gates chips + tier badge + `declared X` when it differs); a malformed decision degrades
 * to "decision unavailable" (never a crash).
 */

import { afterEach, describe, expect, it } from 'vitest';
import { fireEvent } from '@testing-library/react';
import { useSignalStore } from '../../store/signals';
import { renderShell, createFakeDataSource } from '../../test/shellHarness';
import { parseSignalCard } from './signalCard';
import { EMPTY_RANGE } from './useSignalRange';
import { SignalBoard } from './SignalBoard';

const REAL_DECISION = {
  emit: true,
  final_tier: 'MEDIUM',
  net: 4.5,
  gates: { H1: 'PASS', H2: 'PASS', H3: 'PASS', H4: 'PASS', B1: 'PASS' },
  components: { E1: 3, E3: 1.5, E4: 0.5, P1: -0.5, P2: 0, TRANSITION_ALIGN: 0, FRESH_FLOW: 0, UOA_CONFIRM: 0 },
  primary_reason: null,
  mode: 'enforce',
};

function baseRaw(extra: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    signal_id: 'SIG-1',
    instrument: 'GCQ6',
    signal_type: 'LONG',
    confidence: 'MEDIUM',
    timestamp: 1_780_000_000,
    entry_price: 2650,
    targets: [{ label: 'T1', price: 2660, hit: false }],
    stop_loss: 2645,
    status: 'ACTIVE',
    bias_reasoning: '',
    ai_provider: 'anthropic',
    ai_model: 'claude',
    ...extra,
  };
}

function seed(raw: Record<string, unknown>) {
  const card = parseSignalCard(raw);
  if (card === null) throw new Error('parseSignalCard returned null');
  useSignalStore.setState({ byProduct: { gc: [card] } });
}

function board() {
  return renderShell(<SignalBoard
      product="gc"
      events={new Map()}
      decimals={1}
      ctx={{ mode: 'LIVE' }}
      onCtxChange={() => {}}
      range={EMPTY_RANGE}
    />, {
    ds: createFakeDataSource(),
  });
}

afterEach(() => useSignalStore.setState({ byProduct: {} }));

describe('card Decision section', () => {
  it('absent emission_decision → NO Decision section (byte-identical card)', () => {
    seed(baseRaw());
    const { container } = board();
    expect(container.querySelectorAll('.sig-decision-toggle')).toHaveLength(0);
    expect(container.querySelector('.dec-panel')).toBeNull();
    // the rest of the card still renders (levels / targets / tags)
    expect(container.querySelector('.sig-levels')).not.toBeNull();
    expect(container.innerHTML).not.toContain('dec-');
  });

  it('present emission_decision → expandable section renders the real-shape decision', () => {
    seed(baseRaw({ emission_decision: REAL_DECISION, declared_confidence: 'HIGH' }));
    const { container } = board();
    const toggle = container.querySelector('.sig-decision-toggle') as HTMLButtonElement;
    expect(toggle).not.toBeNull();
    // collapsed by default — panel not shown yet
    expect(container.querySelector('.dec-panel')).toBeNull();
    fireEvent.click(toggle);
    const panel = container.querySelector('.dec-panel');
    expect(panel).not.toBeNull();
    // 5 gate chips H1..B1
    expect(panel?.querySelectorAll('.dec-gate')).toHaveLength(5);
    // component bars present
    expect(panel?.querySelectorAll('.dec-comp').length ?? 0).toBeGreaterThan(0);
    // final tier badge + declared annotation (declared HIGH differs from final MEDIUM)
    expect(panel?.textContent).toContain('MEDIUM');
    expect(panel?.textContent).toContain('declared HIGH');
  });

  it('declared == final tier → no declared annotation', () => {
    seed(baseRaw({ emission_decision: REAL_DECISION, declared_confidence: 'MEDIUM' }));
    const { container } = board();
    fireEvent.click(container.querySelector('.sig-decision-toggle') as HTMLButtonElement);
    expect(container.querySelector('.dec-panel')?.textContent).not.toContain('declared');
  });

  it('malformed emission_decision → "decision unavailable" (no crash)', () => {
    seed(baseRaw({ emission_decision: 42 }));
    const { container } = board();
    // the KEY is present → the section renders; the value is malformed → degraded row
    fireEvent.click(container.querySelector('.sig-decision-toggle') as HTMLButtonElement);
    expect(container.querySelector('.dec-unavailable')).not.toBeNull();
    expect(container.querySelector('.dec-gates')).toBeNull();
  });

  it('live SIGNAL_CREATED carrying emission_decision → Decision section renders (no refetch)', () => {
    // A live frame IS the serializer's full-branch output; FIX 1 makes that branch forward
    // the emission-decision keys, so a live-emitted signal renders its Decision section
    // straight off the frame via the store's `upsertCreated` reducer — there is NO get_signal
    // refetch path, so without the passthrough the section would never appear all session.
    const liveFrame = baseRaw({ emission_decision: REAL_DECISION, declared_confidence: 'HIGH' });
    const card = parseSignalCard(liveFrame);
    if (card === null) throw new Error('parseSignalCard returned null');
    useSignalStore.getState().upsertCreated('gc', card);
    const { container } = board();
    const toggle = container.querySelector('.sig-decision-toggle') as HTMLButtonElement;
    expect(toggle).not.toBeNull();
    fireEvent.click(toggle);
    const panel = container.querySelector('.dec-panel');
    expect(panel).not.toBeNull();
    expect(panel?.querySelectorAll('.dec-gate')).toHaveLength(5);
    expect(panel?.textContent).toContain('declared HIGH');
  });
});

describe('card creation date + all-targets-hit column (P2)', () => {
  // The three board columns render in fixed order: ACTIVE·WAITING / HIT / INVALIDATED.
  const cols = (container: HTMLElement) => container.querySelectorAll('.sig-col');
  // The status chip is the LAST `.badge` in the card head (side badge is first).
  const chip = (col: Element) => {
    const badges = col.querySelectorAll('.sig-card .sig-head .badge');
    return badges[badges.length - 1]?.textContent ?? null;
  };
  // U4 drops the status badge in one column, so absence has to be asserted on the whole head
  // rather than on the last badge — otherwise "no status chip" reads as the side badge.
  const headBadges = (col: Element) =>
    Array.from(col.querySelectorAll('.sig-card .sig-head .badge')).map((b) => b.textContent);

  it('fixed epoch renders the creation date as DD MMM HH:MM in CAT', () => {
    // 1_780_000_000s = 2026-05-28T20:26:40Z → Africa/Harare (UTC+2) = "28 May 22:26".
    seed(baseRaw());
    const { container } = board();
    expect(container.querySelector('.sig-date')?.textContent).toBe('28 May 22:26');
  });

  it('absent timestamp → no date rendered (no fabricated date)', () => {
    seed(baseRaw({ timestamp: null }));
    const { container } = board();
    expect(container.querySelector('.sig-date')).toBeNull();
  });

  it('a non-May month keeps MMM 3-wide (September → "Sep", not en-GB "Sept")', () => {
    // 1_789_000_000s = 2026-09-10T00:26:40Z → Africa/Harare (UTC+2) = "10 Sep 02:26";
    // en-GB CLDR abbreviates September as "Sept" (4), so MMM must be sliced to 3.
    seed(baseRaw({ timestamp: 1_789_000_000 }));
    const { container } = board();
    expect(container.querySelector('.sig-date')?.textContent).toBe('10 Sep 02:26');
  });

  it('all targets hit but stale ACTIVE status → HIT column with the HIT chip', () => {
    seed(baseRaw({ status: 'ACTIVE', targets: [{ label: 'T1', price: 2660, hit: true }] }));
    const { container } = board();
    const c = cols(container);
    expect(c[0].querySelectorAll('.sig-card')).toHaveLength(0); // ACTIVE·WAITING empty
    expect(c[1].querySelectorAll('.sig-card')).toHaveLength(1); // HIT holds it
    expect(chip(c[1])).toBe('HIT'); // chip shows the derived HIT variant
  });

  it('one unhit target → stays in the ACTIVE column with the ACTIVE chip', () => {
    seed(
      baseRaw({
        status: 'ACTIVE',
        targets: [
          { label: 'T1', price: 2660, hit: true },
          { label: 'T2', price: 2670, hit: false },
        ],
      }),
    );
    const { container } = board();
    const c = cols(container);
    expect(c[0].querySelectorAll('.sig-card')).toHaveLength(1); // ACTIVE·WAITING
    expect(c[1].querySelectorAll('.sig-card')).toHaveLength(0); // HIT empty
    expect(chip(c[0])).toBe('ACTIVE');
  });

  it('INVALIDATED with all targets hit stays INVALIDATED (precedence)', () => {
    seed(baseRaw({ status: 'INVALIDATED', targets: [{ label: 'T1', price: 2660, hit: true }] }));
    const { container } = board();
    const c = cols(container);
    expect(c[1].querySelectorAll('.sig-card')).toHaveLength(0); // NOT the HIT column
    expect(c[2].querySelectorAll('.sig-card')).toHaveLength(1); // INVALIDATED
    // Precedence is proven by the column, not by a chip: U4 removed the chip here, so the side
    // badge is the only one left in the head.
    expect(headBadges(c[2])).toEqual(['▲ LONG']);
  });

  it('U4: the INVALIDATED column drops the status badge, ACTIVE·WAITING keeps it', () => {
    const active = parseSignalCard(baseRaw({ signal_id: 'SIG-A', status: 'ACTIVE' }));
    const dead = parseSignalCard(baseRaw({ signal_id: 'SIG-B', status: 'INVALIDATED' }));
    if (active === null || dead === null) throw new Error('parseSignalCard returned null');
    useSignalStore.setState({ byProduct: { gc: [active, dead] } });
    const c = cols(board().container);
    // Both arms matter. Dropping it everywhere would break the ACTIVE·WAITING column, which is
    // the one place the badge carries information the header does not.
    expect(headBadges(c[0])).toEqual(['▲ LONG', 'ACTIVE']);
    expect(headBadges(c[2])).toEqual(['▲ LONG']);
  });

  it('timeline row time is pinned to CAT, not the host TZ', () => {
    // The row time must agree with the card's CAT creation stamp on ANY host. Under a non-CAT
    // host TZ, a host-local time would drift: 1_789_000_000s = 02:26:40 CAT but 20:26:40 in NY.
    const original = process.env.TZ;
    process.env.TZ = 'America/New_York';
    try {
      seed(baseRaw());
      const events = new Map([
        ['SIG-1', [{ timestamp: 1_789_000_000, updateType: 'TARGET_HIT', targetIndex: 0 }]],
      ]);
      const { container } = renderShell(<SignalBoard
      product="gc"
      events={events}
      decimals={1}
      ctx={{ mode: 'LIVE' }}
      onCtxChange={() => {}}
      range={EMPTY_RANGE}
    />, {
        ds: createFakeDataSource(),
      });
      expect(container.querySelector('.sig-tl-ts')?.textContent).toBe('02:26:40');
    } finally {
      if (original === undefined) delete process.env.TZ;
      else process.env.TZ = original;
    }
  });
});
