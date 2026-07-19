import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import { CobModule } from './CobModule';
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
      regime: { state: 'RANGE', confidence: 0.7 },
      bidTotal: 120,
      askTotal: 80,
    };
    const { container } = render(<CobModule cob={cob} markers={[]} decimals={2} />);
    expect(container.textContent).not.toContain('book empty');
    expect(container.textContent).not.toContain('no book data');
    expect(container.textContent).toContain('BID 55%');
  });
});
