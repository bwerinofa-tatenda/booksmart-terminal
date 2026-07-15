import { describe, expect, it } from 'vitest';
import { act, screen } from '@testing-library/react';
import { createFakeDataSource, renderShell } from '../test/shellHarness';
import { KillzoneChip } from './KillzoneChip';

describe('KillzoneChip (D14)', () => {
  it('renders KZ · — until the first event, then the session name', () => {
    const ds = createFakeDataSource();
    const { container } = renderShell(<KillzoneChip />, { ds, product: { active: 'gc' } });
    expect(screen.getByText('KZ')).toBeInTheDocument();
    expect(container.textContent).toContain('—');

    act(() => ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: 1, name: 'LONDON' }));
    expect(screen.getByText('LONDON')).toBeInTheDocument();
  });

  it('always shows the session (no active=false hide-rule — P3-0 reconciliation)', () => {
    const ds = createFakeDataSource();
    renderShell(<KillzoneChip />, { ds, product: { active: 'gc' } });
    act(() => ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: 2, name: 'NEW_YORK' }));
    expect(screen.getByText('NEW_YORK')).toBeInTheDocument();
  });
});
