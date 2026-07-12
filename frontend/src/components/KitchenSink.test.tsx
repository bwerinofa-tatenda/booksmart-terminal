import { beforeEach, describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import { KitchenSink } from './KitchenSink';
import { ToastProvider } from './Toast';
import { useCollapseStore } from '../store/collapse';

describe('KitchenSink (dev-only gate page)', () => {
  beforeEach(() => {
    localStorage.clear();
    useCollapseStore.setState({ collapsed: {} });
  });

  it('renders every component section without crashing', () => {
    render(
      <MemoryRouter initialEntries={['/dev/kitchen-sink']}>
        <ToastProvider>
          <KitchenSink />
        </ToastProvider>
      </MemoryRouter>,
    );
    for (const title of [
      'THEME CONTROLS',
      'CHIPS + BADGES',
      'SEG · POPOVER · TOAST',
      'DATA TABLE',
      'EMPTY STATE',
      'RANGE PICKER',
      'SPARKLINE',
      'GAUGE + DEPTH BAR',
      'HISTOGRAM · VOLUME PROFILE',
      'LADDER BARS · GEX',
    ]) {
      expect(screen.getByText(title)).toBeInTheDocument();
    }
    expect(screen.getByText('KITCHEN SINK')).toBeInTheDocument();
  });
});
