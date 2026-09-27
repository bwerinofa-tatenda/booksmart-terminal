import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { differenceInCalendarDays } from 'date-fns';
import type { ReactElement } from 'react';
import { ProductContext } from '../products/productContext';
import { MOCK_PRODUCT_FACTS } from '../services/mock/fixtures/events';
import { RangePicker, type TimeContext } from './RangePicker';

function withProduct(ui: ReactElement) {
  return (
    <ProductContext.Provider
      value={{ active: 'gc', section: undefined, facts: { gc: MOCK_PRODUCT_FACTS.gc }, closes: {} }}
    >
      {ui}
    </ProductContext.Provider>
  );
}

function emitted(onChange: ReturnType<typeof vi.fn>): { start: Date; end: Date } {
  const v = onChange.mock.calls[0][0] as TimeContext;
  if (v.mode !== 'RANGE') throw new Error(`expected a RANGE, got ${v.mode}`);
  return { start: v.start, end: v.end };
}

describe('RangePicker', () => {
  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2026-09-21T08:00:00Z'));
  });
  afterEach(() => {
    vi.useRealTimers();
  });

  it('emits a RANGE one TRADING day back, so Monday 1D starts on Friday', () => {
    const onChange = vi.fn();
    render(withProduct(<RangePicker value={{ mode: 'LIVE' }} onChange={onChange} />));
    fireEvent.click(screen.getByRole('button', { name: '1D' }));
    const v = emitted(onChange);
    expect(v.end.toISOString()).toBe('2026-09-21T08:00:00.000Z');
    expect(v.start.toISOString()).toBe('2026-09-18T08:00:00.000Z');
  });

  it('emits five sessions for 1W, which is seven calendar days on a clean week', () => {
    const onChange = vi.fn();
    render(withProduct(<RangePicker value={{ mode: 'LIVE' }} onChange={onChange} />));
    fireEvent.click(screen.getByRole('button', { name: '1W' }));
    const v = emitted(onChange);
    expect(v.start.toISOString()).toBe('2026-09-14T08:00:00.000Z');
    expect(differenceInCalendarDays(v.end, v.start)).toBe(7);
  });

  it('clamps a Saturday end back to the whole Friday session', () => {
    vi.setSystemTime(new Date('2026-09-19T12:00:00Z'));
    const onChange = vi.fn();
    render(withProduct(<RangePicker value={{ mode: 'LIVE' }} onChange={onChange} />));
    fireEvent.click(screen.getByRole('button', { name: '1D' }));
    const v = emitted(onChange);
    expect(v.end.toISOString()).toBe('2026-09-18T21:00:00.000Z');
    expect(v.start.toISOString()).toBe('2026-09-17T21:00:00.000Z');
  });

  it('skips Labor Day inside a 3D span', () => {
    vi.setSystemTime(new Date('2026-09-08T14:00:00Z'));
    const onChange = vi.fn();
    render(withProduct(<RangePicker value={{ mode: 'LIVE' }} onChange={onChange} />));
    fireEvent.click(screen.getByRole('button', { name: '3D' }));
    expect(emitted(onChange).start.toISOString()).toBe('2026-09-02T14:00:00.000Z');
  });

  it('clamps a preset that overruns the retention bound', () => {
    const onChange = vi.fn();
    render(withProduct(<RangePicker value={{ mode: 'LIVE' }} onChange={onChange} maxDays={30} />));
    fireEvent.click(screen.getByRole('button', { name: '1M' }));
    const v = emitted(onChange);
    // 21 sessions is 32 calendar days, and this picker prints "max 30d retained".
    expect(differenceInCalendarDays(v.end, v.start)).toBe(30);
  });

  it('disables the presets with no calendar, and leaves LIVE and custom usable', () => {
    render(<RangePicker value={{ mode: 'LIVE' }} onChange={() => undefined} />);
    for (const label of ['1D', '3D', '1W', '1M', '3M']) {
      expect(screen.getByRole('button', { name: label })).toBeDisabled();
    }
    expect(screen.getByRole('button', { name: 'LIVE' })).toBeEnabled();
    expect(screen.getByLabelText('Range start')).toBeEnabled();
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
    render(withProduct(<RangePicker value={{ mode: 'LIVE' }} onChange={() => undefined} maxDays={30} />));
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
