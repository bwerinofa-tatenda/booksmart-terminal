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

  it('marketOpen=false renders MARKET CLOSED with the down dot (note + asOf kept)', () => {
    render(<SummaryStrip title="FLOW" marketOpen={false} note="range picker on expand" asOf="AS OF FRI 20:46 UTC" />);
    expect(screen.getByText('MARKET CLOSED')).toBeInTheDocument();
    expect(screen.queryByText('LIVE')).toBeNull();
    expect(screen.getByTestId('live-dot')).toHaveClass('down');
    expect(screen.getByText(/range picker on expand/)).toBeInTheDocument();
    expect(screen.getByText(/AS OF FRI 20:46 UTC/)).toBeInTheDocument();
  });

  it('marketOpen=true renders LIVE with the pulse dot', () => {
    render(<SummaryStrip title="FLOW" marketOpen />);
    expect(screen.getByText('LIVE')).toBeInTheDocument();
    expect(screen.getByTestId('live-dot')).not.toHaveClass('down');
  });

  it('marketOpen=null renders neutral: idle dot, no LIVE, no MARKET CLOSED', () => {
    render(<SummaryStrip title="FLOW" marketOpen={null} />);
    expect(screen.queryByText('LIVE')).toBeNull();
    expect(screen.queryByText('MARKET CLOSED')).toBeNull();
    const dot = screen.getByTestId('live-dot');
    expect(dot).toHaveClass('idle');
    expect(dot).not.toHaveClass('down');
  });

  it('marketOpen=null with a note has NO dangling separator (empty label → no leading ·)', () => {
    render(<SummaryStrip title="FLOW" marketOpen={null} note="range picker on expand" />);
    expect(screen.queryByText('LIVE')).toBeNull();
    expect(screen.queryByText('MARKET CLOSED')).toBeNull();
    // Exact match: the note is NOT prefixed by a dangling '· ' in the neutral state
    // (pre-fix the span read '· range picker on expand', so an exact match would fail).
    expect(screen.getByText('range picker on expand')).toBeInTheDocument();
  });
});
