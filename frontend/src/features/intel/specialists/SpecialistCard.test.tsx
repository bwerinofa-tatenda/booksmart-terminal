import { describe, expect, it } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import type { SpecialistFinding } from './specialistCycle';
import { finding } from '../testFixtures';
import { NO_READING } from '../wording';
import { SpecialistCard } from './SpecialistCard';

/** The card's own props; every test starts from `svi` at one decimal. */
interface CardProps {
  specialistKey: string;
  finding: SpecialistFinding | null;
  decimals: number;
  hl: boolean;
}

/** A `liquidity` level and the role it holds, at both decimal counts. */
const LEVEL = { primary_level: 4298.5, primary_level_role: 'support' };

/** The card, found as the region named by its key. */
function draw(over: Partial<CardProps> = {}): HTMLElement {
  const props: CardProps = {
    specialistKey: 'svi',
    finding: finding('svi'),
    decimals: 1,
    hl: false,
    ...over,
  };
  render(<SpecialistCard {...props} />);
  return screen.getByRole('region', { name: props.specialistKey });
}

describe('SpecialistCard', () => {
  it('draws the key, the state, the vote and the sentence', () => {
    const card = draw({
      finding: finding('svi', {
        bias: 'LONG',
        state: 'BUYERS_IN_CONTROL',
        one_line: 'buyers lift the offer',
      }),
    });
    expect(card).toHaveTextContent('svi');
    expect(card).toHaveTextContent('BUYERS_IN_CONTROL');
    expect(card).toHaveTextContent('▲ LONG');
    expect(card).toHaveTextContent('buyers lift the offer');
  });

  describe('the vote chip follows the bias, and a deferred finding reads DEFER', () => {
    it('a long bias', () => {
      expect(draw({ finding: finding('svi', { bias: 'LONG' }) })).toHaveTextContent('▲ LONG');
    });

    it('a short bias', () => {
      expect(draw({ finding: finding('svi', { bias: 'SHORT' }) })).toHaveTextContent('▼ SHORT');
    });

    it('a neutral bias', () => {
      expect(draw({ finding: finding('svi', { bias: 'NEUTRAL' }) })).toHaveTextContent('· NEUTRAL');
    });

    it('a degraded finding', () => {
      const card = draw({
        finding: finding('svi', {
          degraded: true,
          bias: 'NEUTRAL',
          state: 'DEFER',
          one_line: 'No read this cycle (options_stale).',
        }),
      });
      expect(card).toHaveTextContent('DEFER');
      expect(card).toHaveTextContent('No read this cycle (options_stale).');
      expect(card).not.toHaveTextContent('NEUTRAL');
    });
  });

  it('a card with no stored finding draws no reading and no vote', () => {
    const card = draw({ specialistKey: 'options', finding: null });
    expect(card).toHaveTextContent('options');
    expect(card).toHaveTextContent(NO_READING);
    expect(card).not.toHaveTextContent('DEFER');
    expect(card).not.toHaveTextContent('NEUTRAL');
    expect(card).not.toHaveTextContent('LONG');
    expect(card).not.toHaveTextContent('SHORT');
  });

  describe("a level is drawn in the product's decimals with its role", () => {
    it('at one decimal', () => {
      expect(draw({ finding: finding('liquidity', LEVEL), decimals: 1 })).toHaveTextContent('4298.5 support');
    });

    it('at two decimals', () => {
      expect(draw({ finding: finding('liquidity', LEVEL), decimals: 2 })).toHaveTextContent('4298.50 support');
    });
  });

  it('no level, no level chip', () => {
    const card = draw({ finding: finding('liquidity', { primary_level: null, primary_level_role: 'support' }) });
    expect(card).not.toHaveTextContent('support');
  });

  it('a highlighted card carries the highlight class', () => {
    expect(draw({ hl: true })).toHaveClass('itl-hl');
    cleanup();
    expect(draw()).not.toHaveClass('itl-hl');
  });

  describe('the print windows of a large_trades card sit behind a fold', () => {
    const EMPTY = {
      buy_count: 0,
      sell_count: 0,
      buy_volume: 0,
      sell_volume: 0,
      net_volume: 0,
      buy_avg_price: null,
      sell_avg_price: null,
      largest: null,
    };
    const CELLS = {
      windows: [
        { ...EMPTY, name: '30m' },
        {
          name: '1h',
          buy_count: 1,
          sell_count: 3,
          buy_volume: 60,
          sell_volume: 310,
          net_volume: -250,
          buy_avg_price: 4012.5,
          sell_avg_price: 4010.25,
          largest: { side: 'SELL', volume: 150, price: 4010 },
        },
        { ...EMPTY, name: '4h' },
        { ...EMPTY, name: 'session' },
      ],
      deciding: '1h',
    };

    function drawPrints(decimals = 2): { card: HTMLElement; fold: HTMLElement } {
      const card = draw({
        specialistKey: 'large_trades',
        finding: finding('large_trades', { cells: CELLS }),
        decimals,
      });
      return { card, fold: within(card).getByRole('button', { name: /windows/i }) };
    }

    it('closed until the fold is pressed, so the card reads as it did', () => {
      const { card, fold } = drawPrints();
      expect(fold).toHaveAttribute('aria-expanded', 'false');
      expect(within(card).queryAllByRole('listitem')).toHaveLength(0);
    });

    it('pressed, it lists every window in the stored order, and pressed again it closes', () => {
      const { card, fold } = drawPrints();
      fireEvent.click(fold);
      expect(fold).toHaveAttribute('aria-expanded', 'true');
      expect(
        within(card)
          .getAllByRole('listitem')
          .map((item) => item.getAttribute('aria-label')),
      ).toEqual(['30m', '1h', '4h', 'session']);
      fireEvent.click(fold);
      expect(within(card).queryAllByRole('listitem')).toHaveLength(0);
    });

    it('a window shows its buys, its sells, its net, both average prices and its largest print', () => {
      const { card, fold } = drawPrints(2);
      fireEvent.click(fold);
      const row = within(card).getByRole('listitem', { name: '1h' });
      expect(row).toHaveTextContent('1 buy 60');
      expect(row).toHaveTextContent('3 sells 310');
      expect(row).toHaveTextContent('net −250');
      expect(row).toHaveTextContent('avg buy 4012.50');
      expect(row).toHaveTextContent('avg sell 4010.25');
      expect(row).toHaveTextContent('largest 150 sell at 4010.00');
    });

    it('only the window that decided the read is marked', () => {
      const { card, fold } = drawPrints();
      fireEvent.click(fold);
      const marked = within(card)
        .getAllByRole('listitem')
        .filter((item) => /decides/i.test(item.textContent ?? ''))
        .map((item) => item.getAttribute('aria-label'));
      expect(marked).toEqual(['1h']);
    });

    it('a window holding no print says so and draws no numbers', () => {
      const { card, fold } = drawPrints();
      fireEvent.click(fold);
      const row = within(card).getByRole('listitem', { name: '4h' });
      expect(row).toHaveTextContent('no large prints');
      expect(row).not.toHaveTextContent('net');
    });

    it('a finding that stored no windows draws no fold', () => {
      const card = draw({ specialistKey: 'large_trades', finding: finding('large_trades') });
      expect(within(card).queryByRole('button')).toBeNull();
    });
  });
});
