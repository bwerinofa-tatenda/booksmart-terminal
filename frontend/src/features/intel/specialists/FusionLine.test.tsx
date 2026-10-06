import { describe, expect, it } from 'vitest';
import { cleanup, render, screen } from '@testing-library/react';
import type { FusionPanel } from './specialistCycle';
import { normalizeFusion } from './specialistCycle';
import { C1000, cyclesOf, fusionRow } from '../testFixtures';
import { NO_FUSED_PANEL } from '../wording';
import { FusionLine } from './FusionLine';

/** The 10:00 cycle's fusion panel: three long, one short, flow coherent. */
const PANEL = cyclesOf(C1000)[0].fusion;

/** The same panel stored with another dominant side. */
function panel(dominantSide: string): FusionPanel {
  return normalizeFusion(fusionRow('c-1000', 1_790_949_605, { dominant_side: dominantSide }));
}

/** The line, found as the region named "Fusion". */
function draw(over: { fusion?: FusionPanel | null; model?: string | null } = {}): HTMLElement {
  const props = { fusion: PANEL, model: 'mech-dimensions-v1' as string | null, ...over };
  render(<FusionLine fusion={props.fusion} model={props.model} />);
  return screen.getByRole('region', { name: 'Fusion' });
}

describe('FusionLine', () => {
  it("draws the five stored fields in the mockup's order", () => {
    const region = draw();
    expect(screen.getByRole('heading', { name: 'Fusion' })).toBeInTheDocument();
    expect(region).toHaveTextContent('long 3 · short 1 · dominant ▲ LONG · dimensions 3 / 5 · flow COHERENT');
  });

  describe('a short side, and no side', () => {
    it('a short side', () => {
      expect(draw({ fusion: panel('SHORT') })).toHaveTextContent('dominant ▼ SHORT');
    });

    it('no side at all', () => {
      expect(draw({ fusion: panel('NONE') })).toHaveTextContent('dominant NONE');
    });
  });

  it('the chip names the engine that the run stored', () => {
    expect(draw()).toHaveTextContent('mech-dimensions-v1');
    cleanup();
    expect(draw({ model: null }).textContent?.trim()).toMatch(/COHERENT$/);
  });

  it('with no fusion row the line says so and keeps its head', () => {
    const region = draw({ fusion: null });
    expect(screen.getByRole('heading', { name: 'Fusion' })).toBeInTheDocument();
    expect(region).toHaveTextContent(NO_FUSED_PANEL);
    expect(region).not.toHaveTextContent('dominant');
  });
});
