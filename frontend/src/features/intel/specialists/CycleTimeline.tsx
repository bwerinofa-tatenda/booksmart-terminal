/**
 * Cycle timeline (#m-panel-history, span12) — the heatmap. ROWS: FLOW, LIQ, VP,
 * PRINTS, OPTIONS (the five fused dimensions), a separator, then FUSION
 * (`dominant_side`) and DIRECTIVE (the brief's parsed bias). COLUMNS: hourly cycles,
 * newest RIGHT. A cell's colour is its bias; dimension-row opacity scales with
 * `confidence`; degraded cells are hatched. Clicking a column time-travels Panel Now
 * + the Fusion strip to that cycle (ESC / the live-dot returns to newest).
 *
 * The point of this view (plan §5W2 P12): the FUSION row disagreeing with the
 * DIRECTIVE row is the failure the signal redesign exists to catch — read at a glance.
 *
 * MECH row: Plan 3's `staging_mech_directives` table does NOT exist in this tree
 * (P12 preflight) — so the mech `bias` / `match_bias` row is NOT rendered. This is
 * the extension point: add a `{ label: 'MECH', ... }` row + a `mech_directives`
 * domain when that table lands (plan §617: "until then the row is absent, not empty").
 */

import { useEffect, useRef } from 'react';
import { ModuleCard } from '../../../components/ModuleCard';
import { fmtTs } from '../../../products/format';
import { biasVariant, TIMELINE_DIMENSION_ROWS, type SpecialistCycle } from './specialistCycle';

// Plan §5W2 P12 pins the default view to the last 24 columns (the newest cycles sit
// at the right edge); scroll within the strip or use the RANGE picker for older.
const MAX_COLUMNS = 24;

interface Cell {
  variant: 'bull' | 'bear' | 'neut';
  opacity: number;
  degraded: boolean;
  present: boolean;
}

function findingCell(cycle: SpecialistCycle, key: string): Cell {
  const f = cycle.findings.get(key);
  if (f === undefined) return { variant: 'neut', opacity: 0.12, degraded: false, present: false };
  // Opacity scales with confidence (0.35 floor so a low-confidence read still shows).
  const conf = f.confidence ?? 0.5;
  return {
    variant: biasVariant(f.bias),
    opacity: 0.35 + 0.65 * Math.max(0, Math.min(1, conf)),
    degraded: f.degraded,
    present: true,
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

const FUSION_ROWS: RowDef[] = [
  { label: 'FUSION', cell: (c) => sideCell(c.fusion?.dominantSide) },
  { label: 'DIRECTIVE', cell: directiveCell },
];

function HeatCell({ cell }: { cell: Cell }) {
  const cls = `spc-cell spc-${cell.variant}${cell.degraded ? ' spc-hatch' : ''}${cell.present ? '' : ' spc-absent'}`;
  return <span className={cls} style={{ opacity: cell.opacity }} />;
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
              </span>
            ))}
            <span className="spc-tl-sep" />
            {FUSION_ROWS.map((r) => (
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
                  {FUSION_ROWS.map((r) => (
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
