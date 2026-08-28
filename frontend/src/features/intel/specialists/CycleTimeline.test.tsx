import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import { CycleTimeline } from './CycleTimeline';
import {
  buildCycles,
  normalizeBrief,
  normalizeFinding,
  normalizeFusion,
  normalizeMech,
  type SpecialistCycle,
  type SpecialistFinding,
} from './specialistCycle';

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

// Opacity is ONE scale across this grid: 0.12 absent, 0.5 present-but-unproven,
// 1 proven. FLOW and DIRECTIVE already speak it; the finding rows were excluded
// by a confidence ramp that has been inert since 2026-08-05.

interface FindingOver {
  degraded?: boolean;
  confidence?: number | null;
  failureClass?: string | null;
  oneLine?: string | null;
  cycle?: string;
}

function findingRow(key: string, over: FindingOver = {}): SpecialistFinding {
  const cycle = over.cycle ?? 'CYC-A';
  return normalizeFinding({
    generated_at: 100,
    cycle_id: cycle,
    panel_id: cycle,
    specialist_key: key,
    bias: over.degraded === true ? 'NEUTRAL' : 'LONG',
    state: 'READ',
    confidence: over.confidence ?? null,
    one_line: over.oneLine ?? null,
    degraded: over.degraded ?? false,
    failure_class: over.failureClass ?? null,
  });
}

function dimCells(findings: SpecialistFinding[]): NodeListOf<Element> {
  const cycles = buildCycles(findings, [fusionRow('CYC-A', 100, 'LONG')], []);
  return renderTimeline(cycles).container
    .querySelectorAll('.spc-tl-col')[0]
    .querySelectorAll('.spc-cell');
}

function opacityOf(cells: NodeListOf<Element>, i: number): string {
  return (cells[i] as HTMLElement).style.opacity;
}

const LIQ_CELL = 1;
const VP_CELL = 2;

describe('CycleTimeline — the finding rows share the grid opacity scale', () => {
  it('renders a proven read at full strength, like a coherent FLOW cell', () => {
    expect(opacityOf(dimCells([findingRow('liquidity')]), LIQ_CELL)).toBe('1');
  });

  it('dims a degraded read to the 0.5 the FLOW and DIRECTIVE rows already use', () => {
    const cells = dimCells([findingRow('liquidity', { degraded: true })]);
    expect(opacityOf(cells, LIQ_CELL)).toBe('0.5');
    expect(cells[LIQ_CELL].className).toContain('spc-hatch');
  });

  it('keeps a dimension with no finding at the absent opacity', () => {
    const cells = dimCells([findingRow('liquidity')]);
    expect(opacityOf(cells, VP_CELL)).toBe('0.12');
    expect(cells[VP_CELL].className).toContain('spc-absent');
  });

  it('no longer scales with confidence, which the mech path never sets', () => {
    // The ramp read `confidence ?? 0.5`, so every cell has rendered at 0.675
    // since the switch. A value either side of that must not move the cell.
    expect(opacityOf(dimCells([findingRow('liquidity', { confidence: 0.1 })]), LIQ_CELL)).toBe('1');
    expect(opacityOf(dimCells([findingRow('liquidity', { confidence: 0.9 })]), LIQ_CELL)).toBe('1');
  });

  it('names a degraded cell on hover, reusing the classifier one-line', () => {
    const cells = dimCells([
      findingRow('liquidity', { degraded: true, failureClass: 'no_own_input', oneLine: 'No book this cycle.' }),
    ]);
    expect(cells[LIQ_CELL].getAttribute('title')).toBe('No book this cycle.');
  });
});

// A rule nobody has written yet is not a degraded input, so it gets neither the
// hatch nor the alarm. The ROW LABEL carries the name, computed from the visible
// data, so F8b retires it with no edit here. Diagnosis: the P3 section of
// tasks/specialist-panel-fixes-2026-08-28.md.

function notBuiltRow(cycle: string): SpecialistFinding {
  return findingRow('volume_profile', {
    cycle,
    degraded: true,
    failureClass: 'developing_va_unimplemented',
    oneLine: 'No mechanical rule is implemented for volume profile yet.',
  });
}

function timelineFor(findings: SpecialistFinding[], cycleIds: string[]): HTMLElement {
  const fusions = cycleIds.map((id, i) => fusionRow(id, 100 + i, 'LONG'));
  return renderTimeline(buildCycles(findings, fusions, [])).container;
}

function cellAt(root: HTMLElement, col: number, row: number): Element {
  return root.querySelectorAll('.spc-tl-col')[col].querySelectorAll('.spc-cell')[row];
}

describe('CycleTimeline — a rule nobody has written is not a degraded input', () => {
  it('spends no alarm styling on a state that cannot clear', () => {
    const cell = cellAt(timelineFor([notBuiltRow('CYC-A')], ['CYC-A']), 0, VP_CELL);
    expect(cell.className).toContain('spc-notbuilt');
    expect(cell.className).not.toContain('spc-hatch');
  });

  it('names the state on the cell, so the quiet grey is never bare', () => {
    const cell = cellAt(timelineFor([notBuiltRow('CYC-A')], ['CYC-A']), 0, VP_CELL);
    expect(cell.getAttribute('title')).toMatch(/no mechanical rule is implemented/i);
  });

  it('names it in the row label when the whole visible row is unbuilt', () => {
    const root = timelineFor([notBuiltRow('CYC-A'), notBuiltRow('CYC-B')], ['CYC-A', 'CYC-B']);
    expect(root.querySelector('.spc-tl-labels')?.textContent).toMatch(/not built/i);
  });

  it('drops the label the cycle a real read arrives, so F8b retires it unedited', () => {
    const root = timelineFor(
      [notBuiltRow('CYC-A'), findingRow('volume_profile', { cycle: 'CYC-B' })],
      ['CYC-A', 'CYC-B'],
    );
    expect(root.querySelector('.spc-tl-labels')?.textContent).not.toMatch(/not built/i);
  });

  it('leaves a dimension that genuinely degraded on the alarm path', () => {
    const root = timelineFor([findingRow('liquidity', { degraded: true, failureClass: 'no_own_input' })], ['CYC-A']);
    expect(cellAt(root, 0, LIQ_CELL).className).toContain('spc-hatch');
    expect(cellAt(root, 0, LIQ_CELL).className).not.toContain('spc-notbuilt');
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
