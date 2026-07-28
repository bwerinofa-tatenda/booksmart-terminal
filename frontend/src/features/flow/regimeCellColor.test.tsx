/**
 * The Regime Monitor's cell colours, adjudicated through the REAL stylesheet (#132).
 *
 * flow.css:3 records that the `.rgp-*` / `.rgv-*` / `.rg-null` classes were transcribed
 * VERBATIM from the mockup, but transcribing them was not enough to make them apply:
 * `#m-regime td` also set `color`, and an ID beats a class no matter which rule is
 * written later, so every cell in the nine-rung ladder rendered flat `--ink` and the
 * whole colour language — direction by bull/bear, heat by amber/red, and the dimmed
 * `·` placeholder — was inert in the shipped build.
 *
 * The regression can only be caught by resolving the cascade, never by inspecting the
 * component: the markup was always correct. So the production `flow.css` is loaded from
 * disk and injected, and the assertions read `getComputedStyle`. jsdom returns custom
 * properties unresolved (`"var(--bull)"` rather than a colour), which is all this needs —
 * the question is WHICH declaration won, not what it paints.
 *
 * Deliberately asserted on the four rules that use a bare `var()`. jsdom's CSS parser
 * drops declarations it cannot parse, and `color-mix()` (`.rgp-du`, `.rgp-dd`, `.rg-null`)
 * is among them — asserting on those would measure jsdom, not the cascade.
 */

import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import type { RegimeTimeframes } from '../../types/events';
import { RegimeModule } from './modules/RegimeModule';

const FLOW_CSS = readFileSync(join(process.cwd(), 'src', 'features', 'flow', 'flow.css'), 'utf8');

/** Every rung a colour assertion needs, one label per rule under test. */
const LADDER: RegimeTimeframes = {
  '5m': { price_regime: 'TRENDING_UP', vol_regime: 'ELEVATED', returns_points: 2, range_points: 3 },
  '10m': { price_regime: 'BALANCED', vol_regime: 'EXPANDED', returns_points: 0, range_points: 6 },
};

function renderWithCss() {
  const style = document.createElement('style');
  style.textContent = FLOW_CSS;
  document.head.appendChild(style);
  const r = render(
    <MemoryRouter>
      <RegimeModule regime={LADDER} liveAnchors={[]} />
    </MemoryRouter>,
  );
  return r;
}

function colorOf(container: HTMLElement, cls: string): string {
  const el = container.querySelector(`td.${cls}`);
  expect(el, `no td.${cls} rendered`).not.toBeNull();
  return getComputedStyle(el as Element).color;
}

describe('regime cell colours resolve through the cascade (#132)', () => {
  it('gives each cell class its own colour rather than one flat --ink', () => {
    const { container } = renderWithCss();
    // The four bare-var() rules, each a different semantic: direction, neutral, heat, alarm.
    expect(colorOf(container, 'rgp-tu')).toBe('var(--bull)');
    expect(colorOf(container, 'rgp-bal')).toBe('var(--ink-low)');
    expect(colorOf(container, 'rgv-e')).toBe('var(--warn)');
    expect(colorOf(container, 'rgv-x')).toBe('var(--bear)');
  });

  it('pins the defect itself: no cell falls back to the table-wide colour', () => {
    // This is the assertion that fails on the pre-fix stylesheet, where all four read
    // `var(--ink)`. Stated as a distinctness check as well as an equality one, so
    // re-introducing ANY table-wide `color` on `#m-regime td` collapses it again.
    const { container } = renderWithCss();
    const colors = ['rgp-tu', 'rgp-bal', 'rgv-e', 'rgv-x'].map((c) => colorOf(container, c));
    expect(new Set(colors).size).toBe(4);
    expect(colors).not.toContain('var(--ink)');
  });

  it('leaves the TF column dim — its rule is scoped and must keep winning', () => {
    // `#m-regime td:first-child` is (1,0,2) and carries no cell class, so it is the one
    // place a td-level colour is still correct. Guards against over-correcting #132 by
    // deleting colour from the table rules wholesale.
    const { container } = renderWithCss();
    const tf = container.querySelector('tbody td:first-child');
    expect(tf?.textContent).toBe('5m');
    expect(getComputedStyle(tf as Element).color).toBe('var(--ink-low)');
  });
});
