import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { render } from '@testing-library/react';
import { Clocks } from './Clocks';

describe('Clocks (§5 P3)', () => {
  beforeEach(() => {
    vi.useFakeTimers();
    // 19 July 2026, 13:00:00 UTC → CAT (Africa/Harare, UTC+2) 15:00:00, date 19 July 2026.
    vi.setSystemTime(new Date('2026-07-19T13:00:00Z'));
  });
  afterEach(() => {
    vi.useRealTimers();
  });

  it('renders CAT HH:MM:SS as primary and the CAT date as secondary; NY is gone', () => {
    const { container } = render(<Clocks />);

    const primary = container.querySelector('.clock b.num') as HTMLElement;
    expect(primary.textContent).toMatch(/^\d{2}:\d{2}:\d{2}$/);
    expect(primary.textContent).toBe('15:00:00');

    const secondary = container.querySelector('.clock span') as HTMLElement;
    expect(secondary.textContent).toMatch(/\d{1,2} [A-Z][a-z]+ \d{4}/);
    expect(secondary.textContent).toBe('19 July 2026');

    // NY appears nowhere in the redesigned clock.
    expect(container.textContent).not.toContain('NY');
  });
});
