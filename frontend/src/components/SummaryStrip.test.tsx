import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { SummaryStrip } from './SummaryStrip';
import { Chip } from './Chip';

describe('SummaryStrip', () => {
  it('renders the section title and chips', () => {
    render(
      <SummaryStrip title="FLOW">
        <Chip k="Δ">+1.24k</Chip>
      </SummaryStrip>,
    );
    expect(screen.getByText('FLOW')).toBeInTheDocument();
    expect(screen.getByText('+1.24k')).toBeInTheDocument();
  });

  it('shows the LIVE pulse dot by default', () => {
    render(<SummaryStrip title="FLOW" />);
    expect(screen.getByText('LIVE')).toBeInTheDocument();
    expect(screen.getByTestId('live-dot')).toBeInTheDocument();
  });

  it('hides LIVE when live=false', () => {
    render(<SummaryStrip title="FLOW" live={false} />);
    expect(screen.queryByText('LIVE')).toBeNull();
  });

  it('renders the optional note', () => {
    render(<SummaryStrip title="FLOW" note="range picker on expand" />);
    expect(screen.getByText(/range picker on expand/)).toBeInTheDocument();
  });
});
