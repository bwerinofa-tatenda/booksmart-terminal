import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { createRef } from 'react';
import { fireEvent, screen } from '@testing-library/react';
import { createFakeDataSource, renderShell } from '../test/shellHarness';
import { SettingsPopover } from './SettingsPopover';
import { useThemeStore } from '../store/theme';

function reset(): void {
  useThemeStore.setState({ theme: 'system', accent: 'gold', updown: 'classic', chtext: 'm', tint: false });
}

describe('SettingsPopover — green accent swatch (round-4 FIX 4)', () => {
  beforeEach(reset);
  afterEach(reset);

  it('renders a Green swatch that selects the green accent (tint off)', () => {
    const ds = createFakeDataSource();
    const anchorRef = createRef<HTMLElement>();
    renderShell(<SettingsPopover open onClose={() => undefined} anchorRef={anchorRef} />, {
      ds,
      product: { active: 'gc' },
    });

    const green = screen.getByTitle('Green');
    expect(green).toBeInTheDocument();

    fireEvent.click(green);
    expect(useThemeStore.getState().accent).toBe('green');
    expect(useThemeStore.getState().tint).toBe(false);
  });
});
