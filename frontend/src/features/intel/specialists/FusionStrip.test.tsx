/**
 * The fusion strip must render the ledger the CODE tallies, not an older one.
 *
 * `fusion.fuse_panel` counts FLOW plus the three keys in `_DIM_OF_KEY`
 * (BOOK-LIQUIDITY / OPTIONS-GAMMA / LARGE-PRINTS), so `dimensions_aligned` can
 * never exceed four. A pip row of six reads as permanently short of confluence
 * at a value that is in fact the maximum.
 *
 * `shared_level_weight` is an OBSERVABLE since A4: it is still computed and
 * persisted, but it weights nothing, because volume_profile is no longer a
 * votable dimension. A badge reading "x1.5" states a multiplier the code does
 * not apply.
 */

import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import { must } from '../../../test/must';
import { FusionStrip } from './FusionStrip';
import type { SpecialistCycle } from './specialistCycle';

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
  it('renders one pip per votable dimension, and four aligned fills them all', () => {
    const { container } = render(<FusionStrip cycle={cycle({ dimensionsAligned: 4 })} />);
    expect(container.querySelectorAll('.spc-pip').length).toBe(4);
    expect(container.querySelectorAll('.spc-pip.on').length).toBe(4);
    expect(must(container.querySelector('.spc-pips')).getAttribute('title')).toBe(
      '4 / 4 dimensions aligned',
    );
  });

  it('clamps a count above the ledger rather than growing the row', () => {
    const { container } = render(<FusionStrip cycle={cycle({ dimensionsAligned: 6 })} />);
    expect(container.querySelectorAll('.spc-pip').length).toBe(4);
    expect(container.querySelectorAll('.spc-pip.on').length).toBe(4);
  });

  it('reports co-location without claiming a multiplier', () => {
    const { container } = render(<FusionStrip cycle={cycle({ sharedLevelWeight: 1.5 })} />);
    const badge = must(container.querySelector('.spc-colocated'), 'co-located badge');
    expect(badge.textContent).not.toMatch(/1\.5|[x×]\s*\d/i);
    expect(badge.textContent).toMatch(/co-located/i);
  });

  it('omits the co-location badge when the level is not shared', () => {
    const { container } = render(<FusionStrip cycle={cycle({ sharedLevelWeight: 1.0 })} />);
    expect(container.querySelector('.spc-colocated')).toBeNull();
  });
});
