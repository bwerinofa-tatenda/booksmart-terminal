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

  // ── #112: the scheduled break is the one thing that fills the neutral label ──

  it('a scheduled break says SCHEDULED BREAK with the ET resume time, not MARKET CLOSED', () => {
    // 20:30Z is 16:30 EDT — the end of the CME equity-futures halt. The time is derived
    // from the backend instant, never a window hardcoded in the frontend.
    render(
      <SummaryStrip title="FLOW" marketOpen={null} marketPhase="break" resumesAt="2026-07-19T20:30:00Z" />,
    );
    expect(screen.getByText(/SCHEDULED BREAK · RESUMES 16:30 ET/)).toBeInTheDocument();
    expect(screen.queryByText('MARKET CLOSED')).toBeNull();
    expect(screen.queryByText('LIVE')).toBeNull();
    // The dot stays IDLE — a routine halt is not an alarm.
    const dot = screen.getByTestId('live-dot');
    expect(dot).toHaveClass('idle');
    expect(dot).not.toHaveClass('down');
  });

  it('a break in EST resolves to the same 16:30 wall clock (offset comes from the zone)', () => {
    // 21:30Z in January is 16:30 EST. A fixed −4h would print 17:30 here — the DST bug
    // a UTC-offset shortcut would hide for eight months of the year.
    render(
      <SummaryStrip title="FLOW" marketOpen={null} marketPhase="break" resumesAt="2026-01-14T21:30:00Z" />,
    );
    expect(screen.getByText(/SCHEDULED BREAK · RESUMES 16:30 ET/)).toBeInTheDocument();
  });

  it('a break with no resume time says SCHEDULED BREAK alone (never a fabricated clock)', () => {
    render(<SummaryStrip title="FLOW" marketOpen={null} marketPhase="break" resumesAt={null} />);
    expect(screen.getByText('SCHEDULED BREAK')).toBeInTheDocument();
    expect(screen.queryByText(/RESUMES/)).toBeNull();
  });

  it('an unparseable resume time degrades to SCHEDULED BREAK instead of throwing', () => {
    // `Intl.format` throws on an Invalid Date; a malformed wire value must not take the
    // whole strip — and the page under it — down.
    render(<SummaryStrip title="FLOW" marketOpen={null} marketPhase="break" resumesAt="not-a-date" />);
    expect(screen.getByText('SCHEDULED BREAK')).toBeInTheDocument();
    expect(screen.queryByText(/RESUMES/)).toBeNull();
  });

  it('marketPhase=closed still renders MARKET CLOSED (break is the only special case)', () => {
    render(<SummaryStrip title="FLOW" marketOpen={false} marketPhase="closed" resumesAt={null} />);
    expect(screen.getByText('MARKET CLOSED')).toBeInTheDocument();
    expect(screen.queryByText(/SCHEDULED BREAK/)).toBeNull();
    expect(screen.getByTestId('live-dot')).toHaveClass('down');
  });

  it('marketPhase=open renders LIVE', () => {
    render(<SummaryStrip title="FLOW" marketOpen marketPhase="open" resumesAt={null} />);
    expect(screen.getByText('LIVE')).toBeInTheDocument();
    expect(screen.queryByText(/SCHEDULED BREAK/)).toBeNull();
  });
});
