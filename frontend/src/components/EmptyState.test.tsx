import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { EmptyState } from './EmptyState';

describe('EmptyState', () => {
  it('renders title, description, chips and note', () => {
    render(
      <EmptyState
        title="OPTIONS"
        description="Dealer positioning per DTE."
        chips={['GEX ladder + walls', '0DTE focus']}
        note="SPECCED IN THE SPRINT PLAN"
      />,
    );
    expect(screen.getByText('OPTIONS')).toBeInTheDocument();
    expect(screen.getByText('Dealer positioning per DTE.')).toBeInTheDocument();
    expect(screen.getByText('GEX ladder + walls')).toBeInTheDocument();
    expect(screen.getByText('0DTE focus')).toBeInTheDocument();
    expect(screen.getByText('SPECCED IN THE SPRINT PLAN')).toBeInTheDocument();
  });

  it('renders without optional props', () => {
    render(<EmptyState title="BARE" />);
    expect(screen.getByText('BARE')).toBeInTheDocument();
  });
});
