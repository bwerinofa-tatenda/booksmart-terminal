/**
 * The U1 control bar's own wiring.
 *
 * `ChartController.panBy` and the paging routes are pinned elsewhere, by tests that
 * call the controller directly. That leaves the component itself unguarded, and it
 * is where three defect classes live that no controller test can reach: a button
 * bound to the wrong method, a direction argument with the wrong sign, and a
 * dropped `ref` on the live button. The last is the quiet one, since the live
 * button carries no `onClick` of its own.
 */
import { fireEvent, render, screen } from '@testing-library/react';
import { createRef } from 'react';
import { describe, expect, it, vi } from 'vitest';
import { ChartControlBar } from './ChartControlBar';
import type { ChartController } from './ChartController';

function spyController() {
  const zoomBy = vi.fn();
  const panBy = vi.fn();
  return { zoomBy, panBy, controller: { zoomBy, panBy } as unknown as ChartController };
}

describe('ChartControlBar (U1)', () => {
  it('renders the five controls in the order the spec names, left to right', () => {
    const { controller } = spyController();
    render(<ChartControlBar controller={controller} liveRef={createRef<HTMLButtonElement>()} />);
    const bar = screen.getByRole('group', { name: 'Chart view' });
    const names = [...bar.querySelectorAll('button')].map((b) => b.getAttribute('aria-label'));
    // `-  +  <  >  ↻`, the acceptance criterion quoted verbatim in tasks/todo.md.
    expect(names).toEqual([
      'Zoom out',
      'Zoom in',
      'Scroll to older bars',
      'Scroll to newer bars',
      'Jump back to the latest bar',
    ]);
  });

  it('binds each button to its own call, with the direction that matches its glyph', () => {
    const { zoomBy, panBy, controller } = spyController();
    render(<ChartControlBar controller={controller} liveRef={createRef<HTMLButtonElement>()} />);

    // Asserted as the full call list, so a swapped pair cannot pass by each button
    // merely having been called once.
    fireEvent.click(screen.getByLabelText('Zoom out'));
    fireEvent.click(screen.getByLabelText('Zoom in'));
    expect(zoomBy.mock.calls).toEqual([[-1], [1]]);

    fireEvent.click(screen.getByLabelText('Scroll to older bars'));
    fireEvent.click(screen.getByLabelText('Scroll to newer bars'));
    expect(panBy.mock.calls).toEqual([[-1], [1]]);
  });

  it('lands the ref on #jumplive, the live button\'s only wiring', () => {
    // `attachAffordances` supplies the click handler and the engine toggles `.on`
    // on this exact element, so a dropped ref kills the button silently: it still
    // renders, still measures, and simply stops working.
    const { controller } = spyController();
    const ref = createRef<HTMLButtonElement>();
    render(<ChartControlBar controller={controller} liveRef={ref} />);
    expect(ref.current).toBe(screen.getByLabelText('Jump back to the latest bar'));
    expect(ref.current?.id).toBe('jumplive');
  });

  it('is inert, not broken, before the controller exists', () => {
    // R2 renders the bar from mount; `ChartPage` passes null until the engine is up.
    render(<ChartControlBar controller={null} liveRef={createRef<HTMLButtonElement>()} />);
    fireEvent.click(screen.getByLabelText('Scroll to older bars'));
    expect(screen.getByLabelText('Zoom out')).toBeInTheDocument();
  });
});
