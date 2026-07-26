import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act } from '@testing-library/react';
import { createFakeDataSource, renderShell } from '../test/shellHarness';
import { Clocks } from './Clocks';

/** Epoch seconds for the frame `ts` (the worker coerces ISO→epoch before the hook). */
const nowS = () => Math.floor(Date.now() / 1000);

const dateLine = (container: HTMLElement) =>
  (container.querySelector('.clock span') as HTMLElement).textContent ?? '';

function mount() {
  const ds = createFakeDataSource();
  const r = renderShell(<Clocks />, { ds, product: { active: 'gc' } });
  return { ds, ...r };
}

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
    const { container } = mount();

    const primary = container.querySelector('.clock b.num') as HTMLElement;
    expect(primary.textContent).toMatch(/^\d{2}:\d{2}:\d{2}$/);
    expect(primary.textContent).toBe('15:00:00');

    expect(dateLine(container)).toMatch(/\d{1,2} [A-Z][a-z]+ \d{4}/);
    // No killzone frame yet → the neutral window, so the date line stands alone. The
    // old fixed NY clock is still gone: any NY here can only be the live session.
    expect(dateLine(container)).toBe('19 July 2026');
    expect(container.textContent).not.toContain('NY');
  });

  it('appends the current killzone in short form while the market is open', () => {
    const { ds, container } = mount();
    act(() =>
      ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'NEW_YORK' }),
    );
    expect(dateLine(container)).toBe('19 July 2026 · NY');
  });

  it.each([
    ['SYDNEY', 'SYD'],
    ['ASIA', 'ASIA'],
    ['LONDON', 'LDN'],
    ['NEW_YORK', 'NY'],
  ])('maps the backend session %s to %s', (name, short) => {
    const { ds, container } = mount();
    act(() => ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name }));
    expect(dateLine(container)).toBe(`19 July 2026 · ${short}`);
  });

  it('shows an unmapped session verbatim rather than dropping it', () => {
    // A session added backend-side must not silently vanish from the clock.
    const { ds, container } = mount();
    act(() =>
      ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'FRANKFURT' }),
    );
    expect(dateLine(container)).toBe('19 July 2026 · FRANKFURT');
  });

  it('drops the session entirely when the market closes — never a dash', () => {
    // Operator scoped this to market-open. A dash reads as "session unknown"; at 03:00
    // on a Sunday the truth is "no session", so the suffix is omitted outright.
    const { ds, container } = mount();
    act(() =>
      ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'NEW_YORK' }),
    );
    expect(dateLine(container)).toContain('NY');

    // Past the 90s staleness floor + the 30s interval tick → closed.
    act(() => {
      vi.advanceTimersByTime(120_000);
    });
    expect(dateLine(container)).toBe('19 July 2026');
    expect(dateLine(container)).not.toContain('—');
  });
});
