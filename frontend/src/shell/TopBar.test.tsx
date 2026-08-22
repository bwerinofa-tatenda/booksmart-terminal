import { describe, expect, it } from 'vitest';
import { screen } from '@testing-library/react';
import { createFakeDataSource, renderShell } from '../test/shellHarness';
import { TopBar } from './TopBar';

describe('TopBar — settings button (gear icon, operator 2026-08-22)', () => {
  it('keeps its accessible name and hides the gear svg from the a11y tree', () => {
    // Pins the accessibility contract, not the glyph: the local GearIcon replaced
    // lucide Settings2, and the button must stay nameable to a screen reader.
    const ds = createFakeDataSource();
    renderShell(<TopBar />, { ds, product: { active: 'gc' } });
    const btn = screen.getByRole('button', { name: 'Settings' });
    const svg = btn.querySelector('svg');
    expect(svg).not.toBeNull();
    expect(svg).toHaveAttribute('aria-hidden', 'true');
  });
});
