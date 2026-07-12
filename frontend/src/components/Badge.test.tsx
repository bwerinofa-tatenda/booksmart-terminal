import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { Badge } from './Badge';

describe('Badge', () => {
  it.each(['bull', 'bear', 'neut'] as const)('renders the %s variant class', (variant) => {
    render(<Badge variant={variant}>{variant.toUpperCase()}</Badge>);
    const el = screen.getByText(variant.toUpperCase());
    expect(el).toHaveClass('badge', variant);
  });

  it('defaults to neut', () => {
    render(<Badge>PLAIN</Badge>);
    expect(screen.getByText('PLAIN')).toHaveClass('neut');
  });

  it('appends custom class names', () => {
    render(<Badge className="num">X</Badge>);
    expect(screen.getByText('X')).toHaveClass('badge', 'neut', 'num');
  });
});
