import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { differenceInCalendarDays } from 'date-fns';
import { RangePicker, type TimeContext } from './RangePicker';

describe('RangePicker', () => {
  it('emits a RANGE of the preset span', () => {
    const onChange = vi.fn();
    render(<RangePicker value={{ mode: 'LIVE' }} onChange={onChange} />);
    fireEvent.click(screen.getByRole('button', { name: '1W' }));
    const v = onChange.mock.calls[0][0] as TimeContext;
    expect(v.mode).toBe('RANGE');
    if (v.mode === 'RANGE') {
      expect(differenceInCalendarDays(v.end, v.start)).toBe(7);
    }
  });

  it('returns to LIVE', () => {
    const onChange = vi.fn();
    render(
      <RangePicker
        value={{ mode: 'RANGE', start: new Date(2026, 0, 1), end: new Date(2026, 0, 2) }}
        onChange={onChange}
      />,
    );
    fireEvent.click(screen.getByRole('button', { name: 'LIVE' }));
    expect(onChange).toHaveBeenCalledWith({ mode: 'LIVE' });
  });

  it('disables presets beyond retention and shows the honest bound', () => {
    render(<RangePicker value={{ mode: 'LIVE' }} onChange={() => undefined} maxDays={30} />);
    expect(screen.getByRole('button', { name: '3M' })).toBeDisabled();
    expect(screen.getByRole('button', { name: '1M' })).toBeEnabled();
    expect(screen.getByText('max 30d retained')).toBeInTheDocument();
  });

  it('applies a custom range and clamps it to retention', () => {
    const onChange = vi.fn();
    render(<RangePicker value={{ mode: 'LIVE' }} onChange={onChange} maxDays={30} />);
    fireEvent.change(screen.getByLabelText('Range start'), { target: { value: '2026-01-01' } });
    fireEvent.change(screen.getByLabelText('Range end'), { target: { value: '2026-06-01' } });
    fireEvent.click(screen.getByRole('button', { name: 'APPLY' }));
    const v = onChange.mock.calls[0][0] as TimeContext;
    expect(v.mode).toBe('RANGE');
    if (v.mode === 'RANGE') {
      expect(differenceInCalendarDays(v.end, v.start)).toBeLessThanOrEqual(30);
    }
  });

  it('ignores an invalid custom range', () => {
    const onChange = vi.fn();
    render(<RangePicker value={{ mode: 'LIVE' }} onChange={onChange} />);
    fireEvent.change(screen.getByLabelText('Range start'), { target: { value: '2026-02-02' } });
    fireEvent.change(screen.getByLabelText('Range end'), { target: { value: '2026-01-01' } });
    fireEvent.click(screen.getByRole('button', { name: 'APPLY' }));
    expect(onChange).not.toHaveBeenCalled();
  });
});
