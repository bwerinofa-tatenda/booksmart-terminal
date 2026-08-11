/**
 * Chart control bar (U1) — one bar at the bottom of the chart reading left to
 * right `-  +  <  >  ↻`: zoom out, zoom in, older, newer, return to live. The
 * zoom pair moved down here from the top toolbar in the same change, so every
 * control that moves the viewport sits in one place.
 *
 * R2 rules the bar is ALWAYS visible and only the live button changes state,
 * which supersedes the floating return-to-live chip that D174 locked
 * (`docs/frontend-v2-sprint-plan.md:434`, amended in the same change).
 *
 * The live button keeps the engine's existing imperative affordance path rather
 * than lifting the live/not-live flag into React state: the engine toggles `.on`
 * from its draw pass, so following the live edge costs no render. What changed is
 * only what `.on` MEANS. It used to be "the chip is visible at all"; it is now
 * "the view is off the live edge, so this button does something".
 */
import type { RefObject } from 'react';
import type { ChartController } from './ChartController';

interface ChartControlBarProps {
  controller: ChartController | null;
  /** The live button, handed to `attachAffordances` so the engine can toggle `.on`. */
  liveRef: RefObject<HTMLButtonElement | null>;
}

export function ChartControlBar({ controller, liveRef }: ChartControlBarProps) {
  return (
    <div id="chartctl" role="group" aria-label="Chart view">
      <button type="button" aria-label="Zoom out" title="Zoom out" onClick={() => controller?.zoomBy(-1)}>
        -
      </button>
      <button type="button" aria-label="Zoom in" title="Zoom in" onClick={() => controller?.zoomBy(1)}>
        +
      </button>
      <button
        type="button"
        aria-label="Scroll to older bars"
        title="Older"
        onClick={() => controller?.panBy(-1)}
      >
        {'<'}
      </button>
      <button
        type="button"
        aria-label="Scroll to newer bars"
        title="Newer"
        onClick={() => controller?.panBy(1)}
      >
        {'>'}
      </button>
      <button
        id="jumplive"
        ref={liveRef}
        type="button"
        aria-label="Jump back to the latest bar"
        title="Jump back to the latest bar"
      >
        ↻
      </button>
    </div>
  );
}
