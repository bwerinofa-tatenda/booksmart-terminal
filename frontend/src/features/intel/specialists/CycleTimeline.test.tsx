import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import { CycleTimeline } from './CycleTimeline';
import { buildCycles, normalizeBrief, normalizeFusion, normalizeMech, type SpecialistCycle } from './specialistCycle';

function fusionRow(cycle: string, ts: number, side: string) {
  return normalizeFusion({ generated_at: ts, cycle_id: cycle, panel_id: cycle, dominant_side: side, flow_vote: null });
}
function briefRow(
  cycle: string,
  ts: number,
  opts: { ok: boolean; repaired: boolean; bias: string },
) {
  return normalizeBrief({
    generated_at: ts,
    cycle_id: cycle,
    panel_id: cycle,
    dimensions_aligned: 3,
    code_dimensions_aligned: 3,
    directive_ok: opts.ok,
    directive_repaired: opts.repaired,
    content: `<brief_directive>\nbias: ${opts.bias}\n</brief_directive>`,
  });
}

function mechRow(
  cycle: string,
  ts: number,
  opts: { bias: string; brainBias: string | null; matchBias: boolean | null; briefMode?: string },
) {
  return normalizeMech({
    generated_at: ts,
    cycle_id: cycle,
    panel_id: cycle,
    brief_mode: opts.briefMode ?? 'shadow',
    bias: opts.bias,
    brain_bias: opts.brainBias,
    match_bias: opts.matchBias,
  });
}

function renderTimeline(cycles: SpecialistCycle[]) {
  return render(
    <CycleTimeline cycles={cycles} selectedKey={null} onSelect={() => {}} isLive onReturnLive={() => {}} />,
  );
}

// Per column: FLOW,LIQ,VP,PRINTS,OPTIONS (5) + FUSION (5) + DIRECTIVE (6).
const FUSION_CELL = 5;
const DIRECTIVE_CELL = 6;

describe('CycleTimeline — DIRECTIVE cell honours directive_ok / directive_repaired (finding 6)', () => {
  it('a malformed directive (directive_ok === false) renders neutral+hatched, not a confident bias', () => {
    const cycles = buildCycles(
      [],
      [fusionRow('CYC-A', 100, 'LONG'), fusionRow('CYC-B', 200, 'LONG')],
      [
        briefRow('CYC-A', 100, { ok: true, repaired: false, bias: 'LONG' }),
        briefRow('CYC-B', 200, { ok: false, repaired: false, bias: 'LONG' }),
      ],
    );
    const { container } = renderTimeline(cycles);
    const cols = container.querySelectorAll('.spc-tl-col');
    expect(cols.length).toBe(2);
    const a = cols[0].querySelectorAll('.spc-cell'); // CYC-A (ok)
    const b = cols[1].querySelectorAll('.spc-cell'); // CYC-B (malformed)

    // ok directive → confident long colour on the DIRECTIVE cell
    expect(a[DIRECTIVE_CELL].className).toContain('spc-bull');
    // malformed directive → unproven: neutral + hatched, NEVER a confident colour
    expect(b[DIRECTIVE_CELL].className).toContain('spc-neut');
    expect(b[DIRECTIVE_CELL].className).toContain('spc-hatch');
    expect(b[DIRECTIVE_CELL].className).not.toContain('spc-bull');
    // the FUSION cell (dominant_side) is unaffected — only DIRECTIVE is gated
    expect(b[FUSION_CELL].className).toContain('spc-bull');
  });

  it('a repaired-but-ok directive (ok === true, repaired === true) is ALSO unproven', () => {
    // The backend can persist ok=True WITH repaired=True (fusion.py:589), so gating on
    // directive_ok alone would miss this was-malformed case; both flags must gate.
    const cycles = buildCycles(
      [],
      [fusionRow('CYC-R', 100, 'SHORT')],
      [briefRow('CYC-R', 100, { ok: true, repaired: true, bias: 'SHORT' })],
    );
    const { container } = renderTimeline(cycles);
    const cell = container.querySelectorAll('.spc-tl-col')[0].querySelectorAll('.spc-cell')[DIRECTIVE_CELL];
    expect(cell.className).toContain('spc-neut');
    expect(cell.className).toContain('spc-hatch');
    expect(cell.className).not.toContain('spc-bear');
  });
});

describe('CycleTimeline — MECH row (P12-1)', () => {
  const MECH_CELL = 7; // FLOW,LIQ,VP,PRINTS,OPTIONS (5) + FUSION (5) + DIRECTIVE (6) + MECH (7)

  it('is ABSENT (not an empty row) when the hydrate returns zero mech rows', () => {
    const cycles = buildCycles(
      [],
      [fusionRow('CYC-A', 100, 'LONG')],
      [briefRow('CYC-A', 100, { ok: true, repaired: false, bias: 'LONG' })],
      [], // no mech
    );
    const { container } = renderTimeline(cycles);
    expect(container.querySelector('.spc-tl-labels')?.textContent).not.toContain('MECH');
    // 7 cells only (5 dims + FUSION + DIRECTIVE) — no MECH cell appended.
    expect(container.querySelectorAll('.spc-tl-col')[0].querySelectorAll('.spc-cell').length).toBe(7);
  });

  it('renders the MECH row (mech bias colour) when mech data exists', () => {
    const cycles = buildCycles(
      [],
      [fusionRow('CYC-A', 100, 'LONG')],
      [briefRow('CYC-A', 100, { ok: true, repaired: false, bias: 'LONG' })],
      [mechRow('CYC-A', 100, { bias: 'SHORT', brainBias: 'SHORT', matchBias: true })],
    );
    const { container } = renderTimeline(cycles);
    expect(container.querySelector('.spc-tl-labels')?.textContent).toContain('MECH');
    const cells = container.querySelectorAll('.spc-tl-col')[0].querySelectorAll('.spc-cell');
    expect(cells.length).toBe(8);
    expect(cells[MECH_CELL].className).toContain('spc-bear'); // mech bias SHORT
    expect(cells[MECH_CELL].className).not.toContain('spc-x'); // agreeing → no marker
  });

  it('marks a ✕ on match_bias === false cells (mech disagreed with brain)', () => {
    const cycles = buildCycles(
      [],
      [fusionRow('CYC-A', 100, 'LONG')],
      [briefRow('CYC-A', 100, { ok: true, repaired: false, bias: 'LONG' })],
      [mechRow('CYC-A', 100, { bias: 'LONG', brainBias: 'SHORT', matchBias: false, briefMode: 'mech_shadow' })],
    );
    const { container } = renderTimeline(cycles);
    const cell = container.querySelectorAll('.spc-tl-col')[0].querySelectorAll('.spc-cell')[MECH_CELL];
    expect(cell.className).toContain('spc-bull'); // mech bias LONG
    expect(cell.className).toContain('spc-x'); // disagreement marker
    // tooltip: mech bias · brief_mode · brain bias
    expect(cell.getAttribute('title')).toBe('mech LONG · mech_shadow · brain SHORT');
  });

  it('a cycle with no mech row renders the not-present cell (the row is still present overall)', () => {
    const cycles = buildCycles(
      [],
      [fusionRow('CYC-A', 100, 'LONG'), fusionRow('CYC-B', 200, 'LONG')],
      [],
      [mechRow('CYC-B', 200, { bias: 'LONG', brainBias: 'LONG', matchBias: true })], // only CYC-B has mech
    );
    const { container } = renderTimeline(cycles);
    const cols = container.querySelectorAll('.spc-tl-col');
    // CYC-A (no mech) → not-present cell; CYC-B → present bull, no ✕.
    expect(cols[0].querySelectorAll('.spc-cell')[MECH_CELL].className).toContain('spc-absent');
    expect(cols[0].querySelectorAll('.spc-cell')[MECH_CELL].className).not.toContain('spc-x');
    expect(cols[1].querySelectorAll('.spc-cell')[MECH_CELL].className).toContain('spc-bull');
  });

  it('the tooltip omits brain when there is no brain reference (mech mode)', () => {
    const cycles = buildCycles(
      [],
      [fusionRow('CYC-A', 100, 'LONG')],
      [],
      [mechRow('CYC-A', 100, { bias: 'NEUTRAL', brainBias: null, matchBias: null, briefMode: 'mech' })],
    );
    const { container } = renderTimeline(cycles);
    const cell = container.querySelectorAll('.spc-tl-col')[0].querySelectorAll('.spc-cell')[MECH_CELL];
    expect(cell.getAttribute('title')).toBe('mech NEUTRAL · mech');
    expect(cell.className).not.toContain('spc-x'); // matchBias null → no marker
  });
});

describe('CycleTimeline — default view is the last 24 columns, newest-right (finding 7)', () => {
  it('renders exactly the newest 24 columns when more cycles exist', () => {
    const fusions = Array.from({ length: 30 }, (_, i) => fusionRow(`CYC-${i + 1}`, 1_000 + i, 'LONG'));
    const cycles = buildCycles([], fusions, []);
    const { container } = renderTimeline(cycles);
    const cols = container.querySelectorAll('.spc-tl-col');
    expect(cols.length).toBe(24);
    // newest-right + last-24: CYC-30 is rightmost, CYC-7 is leftmost (30 − 24 + 1).
    expect(cols[cols.length - 1].getAttribute('title')).toContain('CYC-30');
    expect(cols[0].getAttribute('title')).toContain('CYC-7');
  });
});
