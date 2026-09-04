import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { render } from '@testing-library/react';
import { CobModule } from './CobModule';
import type { CobRegime } from '../../../types/events';
import type { CobView } from '../useFlowLive';

describe('CobModule — book empty vs no-frame copy (round-3 FIX 7)', () => {
  it('no COB frame at all (cob null) → "no book data · market closed"', () => {
    const { container } = render(<CobModule cob={null} markers={[]} decimals={2} />);
    expect(container.textContent).toContain('no book data · market closed');
    expect(container.textContent).not.toContain('book empty');
  });

  it('a frame present with a null balance → genuinely empty live book → "book empty"', () => {
    const cob: CobView = { balance: null, regime: null, bidTotal: 0, askTotal: 0 };
    const { container } = render(<CobModule cob={cob} markers={[]} decimals={2} />);
    expect(container.textContent).toContain('book empty');
    expect(container.textContent).not.toContain('no book data');
  });

  it('a frame with a balance renders the depth bar (neither empty copy)', () => {
    const cob: CobView = {
      balance: { bid_pct: 0.55, near_bid_pct: 0.5 },
      regime: { state: 'RANGE', confidence: 0.7, shiftTicks: null, shiftBasis: null, dwellSeconds: null },
      bidTotal: 120,
      askTotal: 80,
    };
    const { container } = render(<CobModule cob={cob} markers={[]} decimals={2} />);
    expect(container.textContent).not.toContain('book empty');
    expect(container.textContent).not.toContain('no book data');
    expect(container.textContent).toContain('BID 55%');
  });
});

/**
 * T17, second half. Marker arrival is bursty (max observed gap 11.9h on ES), so an
 * empty list is the normal quiet state, not a fault. The block used to be gated on
 * `markers.length > 0` and vanished entirely, which made a quiet card read as a
 * structurally different card. It must read as quiet instead.
 */
describe('CobModule: marker rows keep their place when quiet (T17)', () => {
  const cob: CobView = {
    balance: { bid_pct: 0.55, near_bid_pct: 0.5 },
    regime: { state: 'RANGE', confidence: 0.7, shiftTicks: null, shiftBasis: null, dwellSeconds: null },
    bidTotal: 120,
    askTotal: 80,
  };

  it('no markers → an empty state, not a removed block', () => {
    const { container } = render(<CobModule cob={cob} markers={[]} decimals={2} />);
    expect(container.textContent).toContain('no stacking or pulling yet');
  });

  it('markers present → the rows, and no empty state', () => {
    const { container } = render(
      <CobModule
        cob={cob}
        markers={[
          {
            id: 'a',
            eventType: 'STACKING',
            side: 'BID',
            price: 4022,
            sizeBucket: 'LARGE',
            volumeDelta: 40,
            atKeyLevel: false,
            ts: 1,
          },
        ]}
        decimals={2}
      />,
    );
    expect(container.textContent).toContain('STACKING');
    expect(container.textContent).not.toContain('no stacking or pulling yet');
  });
});

/**
 * D490 §3.1. The chip reads `LABEL ±X.Xt · Nm` and the normalised confidence comes
 * off it, because that number is a clamp restatement: 84% of UPTREND and 94% of
 * DOWNTREND prints across 441 production transitions are exactly 1.000, and a trend
 * label cannot print below 0.60 by construction.
 *
 * The clock is frozen for the opposite reason it used to be. It was frozen because the
 * dwell was computed from `Date.now()` and three arms sit ON a `fmtDwell` boundary, so a
 * real clock ticking between the fixture and the render would move a 3599 arm across it.
 * The dwell now arrives as a duration and no boundary arm can see the clock at all; the
 * freeze stays so one arm can MOVE it and assert that nothing changes (D499 council F4).
 */
describe('CobModule: the regime chip reads label, shift, and dwell (D490)', () => {
  const NOW_MS = Date.UTC(2026, 8, 2, 14, 0, 0);

  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(NOW_MS);
  });
  afterEach(() => {
    vi.useRealTimers();
  });

  function chip(regime: CobRegime | null): HTMLElement {
    const cob: CobView = {
      balance: { bid_pct: 0.55, near_bid_pct: 0.5 },
      regime,
      bidTotal: 120,
      askTotal: 80,
    };
    const { container } = render(<CobModule cob={cob} markers={[]} decimals={2} />);
    const badges = container.querySelectorAll<HTMLElement>('.badge');
    // Exactly one, so the header badge cannot be confused with a marker badge.
    expect(badges).toHaveLength(1);
    return badges[0];
  }

  function regime(over: Partial<CobRegime>): CobRegime {
    return {
      state: 'UPTREND',
      confidence: 0.83,
      shiftTicks: 5.2,
      shiftBasis: 'avg',
      dwellSeconds: 12 * 60,
      ...over,
    };
  }

  it('an avg basis prints the label, a signed shift, and the dwell', () => {
    expect(chip(regime({})).textContent).toBe('UPTREND +5.2t · 12m');
  });

  it('the clamped confidence is not on the chip', () => {
    expect(chip(regime({})).textContent).not.toContain('0.83');
  });

  it('a negative avg keeps its sign, because the sign is the direction', () => {
    const text = chip(regime({ state: 'DOWNTREND', shiftTicks: -3.4 })).textContent;
    expect(text).toBe('DOWNTREND -3.4t · 12m');
  });

  it('a max basis prints unsigned, because it is a magnitude', () => {
    const text = chip(
      regime({ state: 'BREAKOUT_IMMINENT', shiftTicks: -8.1, shiftBasis: 'max' }),
    ).textContent;
    expect(text).toBe('BREAKOUT_IMMINENT 8.1t · 12m');
  });

  it.each([
    [59, '59s'],
    [60, '1m'],
    [3599, '59m'],
    [3600, '1h'],
    [86399, '23h'],
    [86400, '1d'],
  ])('a dwell of %ds reads %s', (ageSeconds, expected) => {
    const text = chip(regime({ dwellSeconds: ageSeconds })).textContent;
    expect(text).toBe(`UPTREND +5.2t · ${expected}`);
  });

  it('a zero dwell prints, because it is the frame the label changed on', () => {
    // The two stamps are the same instant on a transition frame, so 0.0 is the
    // ordinary first value of a new label. A truthiness gate would drop the
    // dwell exactly on the frame the reader most wants it.
    expect(chip(regime({ dwellSeconds: 0 })).textContent).toBe('UPTREND +5.2t · 0s');
  });

  it('the dwell is read off the wire, so a moving client clock cannot reach it', () => {
    // The whole of F4: the epoch this replaced was subtracted from Date.now(),
    // mixing the browser wall clock with the exchange clock the stamp came off.
    // Advancing the clock a day must now change nothing, which no arm on the
    // epoch could have asserted.
    const before = chip(regime({})).textContent;
    vi.setSystemTime(NOW_MS + 86_400_000);

    expect(chip(regime({})).textContent).toBe(before);
  });

  it('a negative dwell clamps to 0s rather than counting down', () => {
    // Reachable from the producer rather than from clock skew now: an
    // out-of-order frame can stamp older than the transition it follows.
    expect(chip(regime({ dwellSeconds: -30 })).textContent).toBe('UPTREND +5.2t · 0s');
  });

  it('an older backend sends none of the three, so the chip is the label alone', () => {
    const text = chip(
      regime({ state: 'RANGE', shiftTicks: null, shiftBasis: null, dwellSeconds: null }),
    ).textContent;
    expect(text).toBe('RANGE');
  });

  it('no regime block at all still renders the placeholder', () => {
    expect(chip(null).textContent).toBe('—');
  });

  it('the caption sits on the card permanently, not only on hover', () => {
    const cob: CobView = {
      balance: { bid_pct: 0.55, near_bid_pct: 0.5 },
      regime: regime({}),
      bidTotal: 120,
      askTotal: 80,
    };
    const { container } = render(<CobModule cob={cob} markers={[]} decimals={2} />);
    expect(container.textContent).toContain('book drift · not price');
  });

  // C3 of the pre-deploy council, both legs. 'avg' read "both sides", which is
  // true only of UPTREND and DOWNTREND; TRANSITIONAL emits the same basis off
  // the average alone, so bid +4.9 with ask -1.5 said both sides moved up.
  it('the hover copy names the statistic the shown number actually is', () => {
    expect(chip(regime({})).getAttribute('title')).toContain('averaged across its two sides');
    expect(chip(regime({ shiftBasis: 'max' })).getAttribute('title')).toContain('the larger side');
  });

  it('no regime means no hover copy, rather than copy about nothing', () => {
    expect(chip(null).getAttribute('title')).toBeNull();
  });

  // F4. The copy promises "this many ticks" and "how long this label has held",
  // but it fires on a non-null state ALONE. On every session start and on the
  // older-backend path the chip is the bare label, so the hover described a
  // number and a time that are not on it. That is worse than no copy: it sends
  // the reader looking for something absent.
  it('a label with no shift and no dwell gets copy about the label alone', () => {
    const title = chip(
      regime({ state: 'RANGE', shiftTicks: null, shiftBasis: null, dwellSeconds: null }),
    ).getAttribute('title');
    expect(title).toContain('not price');
    expect(title).not.toContain('this many ticks');
    expect(title).not.toContain('how long this label has held');
  });

  it('a shift with no dwell keeps the ticks clause and drops the time clause', () => {
    const title = chip(regime({ dwellSeconds: null })).getAttribute('title');
    expect(title).toContain('this many ticks');
    expect(title).not.toContain('how long this label has held');
  });

  // F8. `fmtShift` treats every basis that is not 'max' as signed, so a basis a
  // newer backend adds is rendered with a direction nothing supports. Signing an
  // unknown statistic is a claim; printing its magnitude is not.
  it('an unrecognised basis prints unsigned, because the sign would be unsupported', () => {
    const text = chip(regime({ shiftTicks: -8.1, shiftBasis: 'p95' })).textContent;
    expect(text).toBe('UPTREND 8.1t · 12m');
  });

  it('an unrecognised basis does not claim to be the average', () => {
    const title = chip(regime({ shiftBasis: 'p95' })).getAttribute('title');
    expect(title).not.toContain('averaged across its two sides');
    expect(title).not.toContain('the larger side');
  });
});

/**
 * F9. The caption explains the LABEL on the chip, which its own comment calls the
 * single most misread thing on the card. It rendered unconditionally, so a card
 * with no book at all showed a permanent gloss on a chip reading "—". The gate is
 * the chip carrying a label, not the depth bar rendering: a genuinely empty live
 * book still has a regime and still needs the gloss.
 */
describe('CobModule: the caption is gated on there being a label to explain (D490 F9)', () => {
  const regime: CobRegime = {
    state: 'RANGE',
    confidence: 0.7,
    shiftTicks: 1.2,
    shiftBasis: 'max',
    dwellSeconds: null,
  };

  function textOf(cob: CobView | null): string {
    const { container } = render(<CobModule cob={cob} markers={[]} decimals={2} />);
    return container.textContent ?? '';
  }

  it('no frame at all means no chip label, so no caption', () => {
    const text = textOf(null);
    expect(text).toContain('no book data');
    expect(text).not.toContain('book drift · not price');
  });

  it('a regime with no label yet is the same case', () => {
    const text = textOf({ balance: null, regime: null, bidTotal: 0, askTotal: 0 });
    expect(text).not.toContain('book drift · not price');
  });

  it('an EMPTY live book still has a label, so the caption stays', () => {
    const text = textOf({ balance: null, regime, bidTotal: 0, askTotal: 0 });
    expect(text).toContain('book empty');
    expect(text).toContain('book drift · not price');
  });
});
