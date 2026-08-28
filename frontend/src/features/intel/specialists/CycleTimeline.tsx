/**
 * Cycle timeline (#m-panel-history, span12) — the heatmap. ROWS: FLOW, LIQ, VP,
 * PRINTS, OPTIONS (the five fused specialist reads; VP is context, not a votable
 * dimension), a separator, then FUSION
 * (`dominant_side`) and DIRECTIVE (the brief's parsed bias). COLUMNS: hourly cycles,
 * newest RIGHT. A cell's colour is its bias; its OPACITY is one scale across every
 * row — 0.12 absent, 0.5 present but unproven, 1 proven — and unproven cells are
 * hatched as well. Clicking a column time-travels Panel Now
 * + the Fusion strip to that cycle (ESC / the live-dot returns to newest).
 *
 * The point of this view (plan §5W2 P12): the FUSION row disagreeing with the
 * DIRECTIVE row is the failure the signal redesign exists to catch — read at a glance.
 *
 * MECH row (P12-1): Plan 3's `staging_mech_directives` table has landed, so a MECH
 * row renders UNDER DIRECTIVE — the mechanical synthesizer's `bias`, with a small ✕
 * on `match_bias === false` cells (the mech directive disagreed with the brain it was
 * diffed against). Per plan §617 the row is ABSENT (not an empty row) when the hydrate
 * returns zero mech rows overall; cycles with no mech row (llm-mode) render the
 * not-present cell like every other row.
 */

import { useEffect, useRef } from 'react';
import { ModuleCard } from '../../../components/ModuleCard';
import { fmtTs } from '../../../products/format';
import { biasVariant, isNotBuilt, TIMELINE_DIMENSION_ROWS, type SpecialistCycle } from './specialistCycle';

// Plan §5W2 P12 pins the default view to the last 24 columns (the newest cycles sit
// at the right edge); scroll within the strip or use the RANGE picker for older.
const MAX_COLUMNS = 24;

interface Cell {
  variant: 'bull' | 'bear' | 'neut';
  opacity: number;
  degraded: boolean;
  present: boolean;
  /** Overlay a small ✕ (the MECH row's mech-vs-brain disagreement marker). */
  mark?: boolean;
  /** No rule is written for this dimension yet — quiet, and never the hatch. */
  notBuilt?: boolean;
  /** Per-cell tooltip (the MECH row carries mech · brief_mode · brain). */
  title?: string;
}

function findingCell(cycle: SpecialistCycle, key: string): Cell {
  const f = cycle.findings.get(key);
  if (f === undefined) return { variant: 'neut', opacity: 0.12, degraded: false, present: false };
  if (isNotBuilt(f)) {
    return { variant: 'neut', opacity: 0.12, degraded: false, present: true, notBuilt: true, title: f.oneLine ?? undefined };
  }
  // The grid's one opacity scale, which FLOW and DIRECTIVE already speak: 0.5 is
  // present-but-unproven, 1 is proven. This read `confidence ?? 0.5` until the
  // mech switch left confidence permanently null and the cell stuck at 0.675.
  return {
    variant: biasVariant(f.bias),
    opacity: f.degraded ? 0.5 : 1,
    degraded: f.degraded,
    present: true,
    title: f.oneLine ?? f.failureClass ?? undefined,
  };
}

function sideCell(side: string | null | undefined): Cell {
  if (side === null || side === undefined) return { variant: 'neut', opacity: 0.12, degraded: false, present: false };
  return { variant: biasVariant(side), opacity: 1, degraded: false, present: true };
}

function flowCell(cycle: SpecialistCycle): Cell {
  const fv = cycle.fusion?.flowVote ?? null;
  if (fv === null) return { variant: 'neut', opacity: 0.12, degraded: false, present: false };
  const dir = fv.vote !== null && fv.vote > 0 ? 'LONG' : fv.vote !== null && fv.vote < 0 ? 'SHORT' : fv.direction;
  // A non-coherent flow read (internal disagreement / warming) is dimmed.
  const coherent = fv.agreement === 'COHERENT';
  return { variant: biasVariant(dir), opacity: coherent ? 1 : 0.5, degraded: fv.agreement === 'INTERNAL_DISAGREE', present: true };
}

interface RowDef {
  label: string;
  cell: (cycle: SpecialistCycle) => Cell;
}

const ROWS: RowDef[] = [
  { label: 'FLOW', cell: flowCell },
  ...TIMELINE_DIMENSION_ROWS.filter((r) => r.kind === 'finding').map((r) => ({
    label: r.label,
    cell: (c: SpecialistCycle) => findingCell(c, r.key as string),
  })),
];

/**
 * DIRECTIVE cell — the brief's parsed bias, gated on the code-owned trust flags on
 * the wire. A malformed (`directive_ok === false`) OR repaired (`directive_repaired
 * === true`) directive is unproven → WAIT: it never shows a confident long/short
 * colour, rendering neutral + hatched instead. Mirrors production's malformed→WAIT
 * (signals/bias_tracker.parse_brief_directive) and the Fusion-strip's ⟳/✗ badge.
 * NOTE: the backend can persist `ok=True` WITH `repaired=True` (fusion.py:589 — a
 * repaired directive that re-matches), so gating on `directive_ok` alone would miss
 * the repaired-but-ok (was-malformed) case; both flags are checked.
 */
function directiveCell(cycle: SpecialistCycle): Cell {
  const brief = cycle.brief ?? null;
  if (brief === null || brief.directiveBias === null) {
    return { variant: 'neut', opacity: 0.12, degraded: false, present: false };
  }
  if (brief.directiveOk === false || brief.directiveRepaired === true) {
    return { variant: 'neut', opacity: 0.5, degraded: true, present: true };
  }
  return sideCell(brief.directiveBias);
}

/**
 * MECH cell (P12-1) — the mechanical synthesizer's `bias` (same colour idiom as the
 * DIRECTIVE/FUSION rows via `sideCell`), with a small ✕ on `match_bias === false`
 * cells (the mech directive disagreed with the brain it was diffed against). A cycle
 * with no mech directive (llm-mode) renders the not-present cell like other rows. The
 * tooltip carries mech bias · brief_mode · brain bias (when a brain reference exists).
 */
function mechCell(cycle: SpecialistCycle): Cell {
  const mech = cycle.mech ?? null;
  if (mech === null) {
    return { variant: 'neut', opacity: 0.12, degraded: false, present: false };
  }
  const parts = [`mech ${mech.bias ?? '—'}`, mech.briefMode ?? '—'];
  if (mech.brainBias !== null) parts.push(`brain ${mech.brainBias}`);
  return { ...sideCell(mech.bias), mark: mech.matchBias === false, title: parts.join(' · ') };
}

const FUSION_ROWS: RowDef[] = [
  { label: 'FUSION', cell: (c) => sideCell(c.fusion?.dominantSide) },
  { label: 'DIRECTIVE', cell: directiveCell },
];

const MECH_ROW: RowDef = { label: 'MECH', cell: mechCell };

function HeatCell({ cell }: { cell: Cell }) {
  const cls = `spc-cell spc-${cell.variant}${cell.degraded ? ' spc-hatch' : ''}${cell.present ? '' : ' spc-absent'}${cell.mark ? ' spc-x' : ''}${cell.notBuilt === true ? ' spc-notbuilt' : ''}`;
  return <span className={cls} style={{ opacity: cell.opacity }} title={cell.title} />;
}

export function CycleTimeline({
  cycles,
  selectedKey,
  onSelect,
  isLive,
  onReturnLive,
}: {
  cycles: readonly SpecialistCycle[];
  selectedKey: string | null;
  onSelect: (key: string) => void;
  isLive: boolean;
  onReturnLive: () => void;
}) {
  const colsRef = useRef<HTMLDivElement>(null);

  // ESC returns to the newest (live) cycle while time-travelling.
  useEffect(() => {
    if (isLive) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onReturnLive();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [isLive, onReturnLive]);

  const columns = cycles.slice(-MAX_COLUMNS); // newest at the right edge

  // MECH row is ABSENT (not an empty row) until the hydrate returns mech data overall
  // (plan §617). Computed off the full cycle set, not just the visible window.
  const hasMech = cycles.some((c) => c.mech !== null);
  const fusionRows = hasMech ? [...FUSION_ROWS, MECH_ROW] : FUSION_ROWS;

  // A whole row of unbuilt cells is named in the LABEL, because at 12px the cell
  // itself cannot say whether a blank is "no rule yet" or "no data". Read off the
  // visible columns, so the note leaves on its own the cycle a real read lands.
  const unbuiltLabels = new Set(
    TIMELINE_DIMENSION_ROWS.filter(
      (r) =>
        r.kind === 'finding' &&
        columns.length > 0 &&
        columns.every((c) => isNotBuilt(c.findings.get(r.key as string))),
    ).map((r) => r.label),
  );

  // Default-scroll to the newest (right) edge whenever the column set changes.
  useEffect(() => {
    const el = colsRef.current;
    if (el !== null) el.scrollLeft = el.scrollWidth;
  }, [columns.length]);

  const liveDot = (
    <button
      type="button"
      className={`spc-live-dot${isLive ? ' on' : ''}`}
      title={isLive ? 'live (newest)' : 'return to newest (ESC)'}
      aria-label="Return to newest cycle"
      onClick={onReturnLive}
    >
      <span className="dot" data-testid="spc-live-dot" />
      {isLive ? 'LIVE' : 'RETURN'}
    </button>
  );

  return (
    <ModuleCard title="CYCLE TIMELINE" moduleId="panel-history" span={12} badge={liveDot}>
      {columns.length === 0 ? (
        <div className="spc-tl-empty low">no cycles in range</div>
      ) : (
        <div className="spc-tl">
          <div className="spc-tl-labels">
            {ROWS.map((r) => (
              <span key={r.label} className="spc-tl-label">
                {r.label}
                {unbuiltLabels.has(r.label) && <span className="spc-tl-note">not built</span>}
              </span>
            ))}
            <span className="spc-tl-sep" />
            {fusionRows.map((r) => (
              <span key={r.label} className="spc-tl-label">
                {r.label}
              </span>
            ))}
          </div>
          <div className="spc-tl-cols" ref={colsRef}>
            {columns.map((cycle) => {
              const selected = cycle.key === selectedKey;
              return (
                <button
                  type="button"
                  key={cycle.key}
                  className={`spc-tl-col${selected ? ' sel' : ''}`}
                  title={`${fmtTs(cycle.generatedAt)} · ${cycle.cycleId ?? cycle.panelId ?? '—'}`}
                  aria-label={`Cycle ${fmtTs(cycle.generatedAt)}`}
                  aria-pressed={selected}
                  onClick={() => onSelect(cycle.key)}
                >
                  {ROWS.map((r) => (
                    <HeatCell key={r.label} cell={r.cell(cycle)} />
                  ))}
                  <span className="spc-tl-sep" />
                  {fusionRows.map((r) => (
                    <HeatCell key={r.label} cell={r.cell(cycle)} />
                  ))}
                </button>
              );
            })}
          </div>
        </div>
      )}
    </ModuleCard>
  );
}
