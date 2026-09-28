/**
 * The fusion strip must render the ledger the CODE tallies, not an older one.
 *
 * `fusion.fuse_panel` counts FLOW plus the four keys in `_DIM_OF_KEY`
 * (BOOK-LIQUIDITY / OPTIONS-GAMMA / LARGE-PRINTS / CANDLES), so
 * `dimensions_aligned` can never exceed five. A pip row of six reads as
 * permanently short of confluence at a value that is in fact the maximum.
 *
 * `shared_level_weight` is an OBSERVABLE since A4: it is still computed and
 * persisted, but it weights nothing, because volume_profile is no longer a
 * votable dimension. A badge reading "x1.5" states a multiplier the code does
 * not apply.
 */

import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import { FusionStrip } from './FusionStrip';
import type { CycleBrief, CycleMech, SpecialistCycle } from './specialistCycle';

function cycle(over: { dimensionsAligned?: number; sharedLevelWeight?: number } = {}): SpecialistCycle {
  return {
    key: 'CYC-1',
    cycleId: 'CYC-1',
    panelId: 'PAN-1',
    generatedAt: 1_780_000_000,
    findings: new Map(),
    brief: null,
    mech: null,
    fusion: {
      key: 'CYC-1',
      cycleId: 'CYC-1',
      panelId: 'PAN-1',
      generatedAt: 1_780_000_000,
      alignmentScore: 4,
      dimensionsAligned: over.dimensionsAligned ?? 4,
      longAlignmentScore: 4,
      shortAlignmentScore: 0,
      dominantSide: 'LONG',
      sharedLevelWeight: over.sharedLevelWeight ?? 1.0,
      flowVote: { direction: 'LONG', vote: 1, agreement: 'COHERENT', quality: 'x' },
      cycleMode: null,
      cycleComplete: true,
    },
  };
}

describe('FusionStrip', () => {
  it('renders one pip per votable dimension, and five aligned fills them all', () => {
    const { container } = render(<FusionStrip cycle={cycle({ dimensionsAligned: 5 })} />);
    expect(container.querySelectorAll('.spc-pip').length).toBe(5);
    expect(container.querySelectorAll('.spc-pip.on').length).toBe(5);
    expect(container.querySelector('.spc-pips')?.getAttribute('title')).toBe(
      '5 / 5 dimensions aligned',
    );
  });

  it('clamps a count above the ledger rather than growing the row', () => {
    const { container } = render(<FusionStrip cycle={cycle({ dimensionsAligned: 6 })} />);
    expect(container.querySelectorAll('.spc-pip').length).toBe(5);
    expect(container.querySelectorAll('.spc-pip.on').length).toBe(5);
  });

  it('reports co-location without claiming a multiplier', () => {
    const { container } = render(<FusionStrip cycle={cycle({ sharedLevelWeight: 1.5 })} />);
    const badge = container.querySelector('.spc-colocated');
    expect(badge).not.toBeNull();
    expect(badge?.textContent).not.toMatch(/1\.5|[x×]\s*\d/i);
    expect(badge?.textContent).toMatch(/co-located/i);
  });

  it('omits the co-location badge when the level is not shared', () => {
    const { container } = render(<FusionStrip cycle={cycle({ sharedLevelWeight: 1.0 })} />);
    expect(container.querySelector('.spc-colocated')).toBeNull();
  });
});

// The directive chip names WHO produced the count it prints. Provenance is read
// off the artefact and never off the mode: `brief_producer` in orchestrator.py.
// Diagnosis: tasks/specialist-panel-fixes-2026-08-28.md.

interface DirectiveOver {
  briefMode?: string | null;
  mechRow?: boolean;
  repaired?: boolean | null;
  llmCount?: number | null;
}

function directiveCycle(over: DirectiveOver = {}): SpecialistCycle {
  const stamp = { key: 'CYC-1', cycleId: 'CYC-1', panelId: 'PAN-1', generatedAt: 1_780_000_000 };
  const brief: CycleBrief = {
    ...stamp,
    session: 'NY',
    dimensionsAligned: over.llmCount === undefined ? 3 : over.llmCount,
    codeDimensionsAligned: 3,
    directiveOk: true,
    directiveRepaired: over.repaired ?? false,
    directiveBias: null,
  };
  const mech: CycleMech = {
    ...stamp,
    briefMode: over.briefMode === undefined ? 'mech' : over.briefMode,
    bias: 'LONG',
    brainBias: null,
    matchBias: null,
  };
  return { ...cycle(), brief, mech: over.mechRow === false ? null : mech };
}

function chip(over: DirectiveOver = {}): Element | null {
  return render(<FusionStrip cycle={directiveCycle(over)} />).container.querySelector(
    '.spc-dircount',
  );
}

describe('FusionStrip directive count', () => {
  it('names the mechanical synthesizer when it authored the brief', () => {
    for (const briefMode of ['mech', 'mech_shadow']) {
      const el = chip({ briefMode });
      expect(el?.textContent, briefMode).toMatch(/MECH 3 \/ code 3/);
      expect(el?.textContent, briefMode).not.toMatch(/LLM/);
    }
  });

  it('names the LLM when a repair re-prompted the model for the text', () => {
    // Repaired text is LLM prose re-parsed, so the count is the model's however
    // the cycle was configured. Labelling off the mode alone gets this wrong.
    const el = chip({ repaired: true });
    expect(el?.textContent).toMatch(/LLM 3 \/ code 3/);
    expect(el?.textContent).not.toMatch(/MECH/);
  });

  it('names the LLM in shadow mode, where the directive is built but withheld', () => {
    expect(chip({ briefMode: 'shadow' })?.textContent).toMatch(/LLM/);
  });

  it('names the LLM when no mechanical directive was built', () => {
    // No mech row means the build failed, so the override was never passed and
    // the brain authored the brief even under mech mode.
    expect(chip({ mechRow: false })?.textContent).toMatch(/LLM/);
  });

  it('names the same producer in the tooltip as in the label', () => {
    expect(chip()?.getAttribute('title')).toMatch(/^MECH vs code/);
    expect(chip({ repaired: true })?.getAttribute('title')).toMatch(/^LLM vs code/);
  });

  it('still flags a producer/code disagreement', () => {
    expect(chip({ llmCount: 2 })?.className).toMatch(/spc-mismatch/);
    expect(chip()?.className).not.toMatch(/spc-mismatch/);
  });
});
