import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import { fireEvent, render } from '@testing-library/react';
import { setVirtualViewport, restoreVirtualViewport } from '../../test/virtualViewport';
import { TapeList } from './TapeList';
import type { TapeEvent } from './tapeEvent';

// jsdom reports 0 for offsetHeight/offsetWidth; @tanstack/react-virtual measures
// the scroll element via those, so give it a viewport to virtualize against.
beforeAll(setVirtualViewport);
afterAll(restoreVirtualViewport);

function synth(count: number): TapeEvent[] {
  const now = 1_704_067_200;
  return Array.from({ length: count }, (_, i) => ({
    id: `r${i}`,
    kind: 'ABSORPTION',
    ts: now - i,
    px: 2650,
    size: 100,
    side: 'BUY',
    badgeLabel: 'ABSORB',
    badgeVariant: 'bull',
    fields: `row ${i}`,
    bold: false,
    ftOrig: null,
    terminal: null,
  }));
}

describe('TapeList — virtualization + locate', () => {
  it('5000 rows: only a small window is in the DOM, full height is reserved', () => {
    const { container } = render(<TapeList events={synth(5000)} decimals={1} onLocate={() => undefined} />);
    const rendered = container.querySelectorAll('.tp-row').length;
    expect(rendered).toBeGreaterThan(0);
    expect(rendered).toBeLessThan(200); // virtualized — never all 5000
    // total scroll height reserved for all rows (5000 × 28px)
    const rows = container.querySelector('.tp-rows') as HTMLElement;
    expect(rows.style.height).toBe(`${5000 * 28}px`);
  });

  it('empty state when there are no events', () => {
    const { container } = render(<TapeList events={[]} decimals={1} onLocate={() => undefined} />);
    expect(container.querySelector('.tp-row')).toBeNull();
    expect(container.textContent).toContain('no events');
  });

  it('Locate button fires onLocate with the row ts', () => {
    const onLocate = vi.fn();
    const { container } = render(<TapeList events={synth(3)} decimals={1} onLocate={onLocate} />);
    const btn = container.querySelector('.tp-locate') as HTMLButtonElement;
    fireEvent.click(btn);
    expect(onLocate).toHaveBeenCalledWith(1_704_067_200); // newest row ts
  });
});
