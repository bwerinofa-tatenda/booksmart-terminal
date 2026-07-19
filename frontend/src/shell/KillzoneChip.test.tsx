import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, screen } from '@testing-library/react';
import { createFakeDataSource, renderShell } from '../test/shellHarness';
import { KillzoneChip } from './KillzoneChip';

/** Epoch seconds for the frame `ts` (the worker coerces ISO→epoch before the chip). */
const nowS = () => Math.floor(Date.now() / 1000);

describe('KillzoneChip (D14)', () => {
  it('renders KZ · C until the first event (absent = closed), then the session name', () => {
    const ds = createFakeDataSource();
    const { container } = renderShell(<KillzoneChip />, { ds, product: { active: 'gc' } });
    expect(screen.getByText('KZ')).toBeInTheDocument();
    expect(screen.getByText('C')).toBeInTheDocument();
    expect(container.textContent).not.toContain('—');

    act(() => ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'LONDON' }));
    expect(screen.getByText('LONDON')).toBeInTheDocument();
  });

  it('always shows the session (no active=false hide-rule — P3-0 reconciliation)', () => {
    const ds = createFakeDataSource();
    renderShell(<KillzoneChip />, { ds, product: { active: 'gc' } });
    act(() => ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'NEW_YORK' }));
    expect(screen.getByText('NEW_YORK')).toBeInTheDocument();
  });
});

describe('KillzoneChip — closed-aware (round-4 FIX 2)', () => {
  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2026-07-19T13:00:00Z'));
  });
  afterEach(() => {
    vi.useRealTimers();
  });

  it('renders the session slot as C once the newest frame ages past 90s (interval tick)', () => {
    const ds = createFakeDataSource();
    const { container } = renderShell(<KillzoneChip />, { ds, product: { active: 'gc' } });
    act(() => ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'NEW_YORK' }));
    expect(screen.getByText('NEW_YORK')).toBeInTheDocument();

    // Advance the clock past the 90s staleness floor and fire the 30s interval tick.
    act(() => {
      vi.advanceTimersByTime(120_000);
    });
    // Styled exactly like a session name: the KZ key + the bare value "C".
    expect(screen.getByText('C')).toBeInTheDocument();
    expect(container.textContent).not.toContain('CLOSED');
    expect(container.textContent).not.toContain('NEW_YORK');
  });

  it('a fresh frame at reopen resumes the live name', () => {
    const ds = createFakeDataSource();
    renderShell(<KillzoneChip />, { ds, product: { active: 'gc' } });
    act(() => ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'NEW_YORK' }));
    act(() => {
      vi.advanceTimersByTime(120_000);
    });
    expect(screen.getByText('C')).toBeInTheDocument();

    // Reopen: a fresh frame (current ts) restores the live name immediately.
    act(() => ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'SYDNEY' }));
    expect(screen.getByText('SYDNEY')).toBeInTheDocument();
    expect(screen.queryByText('C')).toBeNull();
  });

  it('clears the interval on unmount', () => {
    const clearSpy = vi.spyOn(globalThis, 'clearInterval');
    const ds = createFakeDataSource();
    const { unmount } = renderShell(<KillzoneChip />, { ds, product: { active: 'gc' } });
    unmount();
    expect(clearSpy).toHaveBeenCalled();
    clearSpy.mockRestore();
  });
});
