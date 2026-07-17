/**
 * SignalBoard (#m-signals, span 5) — the signal lifecycle board. Reads the shared
 * `useSignalStore` (populated by `useSignalFeed`) and buckets cards into three
 * columns: ACTIVE+WAITING / HIT / INVALIDATED. Each card renders the exhaustive
 * `normalize_signal_full` field set (entry / targets[{label,price,hit}] / stop /
 * confidence ("conviction") / status / ai tags), an expandable "▸ View reasoning",
 * and the per-signal `signal_events` timeline (✓ green target / ✗ bear stop).
 */

import { useMemo, useState } from 'react';
import { Check, ChevronRight, X } from 'lucide-react';
import { Badge } from '../../components/Badge';
import { EmptyState } from '../../components/EmptyState';
import { ModuleCard } from '../../components/ModuleCard';
import { fmtPrice, fmtTs } from '../../products/format';
import type { ProductId } from '../../products/registry';
import { type SignalCard as SignalCardT, type SignalStatus, useSignalStore } from '../../store/signals';
import { parseEmissionDecision } from './decision';
import { DecisionPanel } from './DecisionPanel';
import { parsePlacementPath } from './placementPath';
import { PlacementSection } from './PlacementSection';
import type { SignalEventRow, SignalEventsMap } from './useSignalEvents';

const EMPTY: readonly SignalCardT[] = [];

function fmtConviction(v: string | number | null): string {
  if (v === null) return '—';
  if (typeof v === 'number') return v >= 0 && v <= 1 ? `${Math.round(v * 100)}%` : String(v);
  return v;
}

function statusVariant(status: SignalStatus): { variant: 'bull' | 'bear' | 'neut'; cls?: string } {
  if (status === 'HIT') return { variant: 'bull' };
  if (status === 'INVALIDATED') return { variant: 'bear' };
  if (status === 'WAITING') return { variant: 'neut', cls: 'muted' };
  return { variant: 'neut' }; // ACTIVE + anything else
}

function sideOf(signalType: string): { glyph: string; variant: 'bull' | 'bear' | 'neut' } {
  if (signalType === 'LONG') return { glyph: '▲', variant: 'bull' };
  if (signalType === 'SHORT') return { glyph: '▼', variant: 'bear' };
  return { glyph: '●', variant: 'neut' };
}

function TimelineRow({ ev }: { ev: SignalEventRow }) {
  const icon =
    ev.updateType === 'TARGET_HIT' ? (
      <Check size={12} strokeWidth={2.4} className="sig-ok" />
    ) : ev.updateType === 'STOP_HIT' || ev.updateType === 'INVALIDATION' ? (
      <X size={12} strokeWidth={2.4} className="sig-bad" />
    ) : (
      <span className="sig-tl-dot" />
    );
  return (
    <div className="sig-tl-row num">
      {icon}
      <span className="sig-tl-type">{ev.updateType}</span>
      {/* target_index is 0-based on the wire; label T1/T2 to match the target cards. */}
      {ev.targetIndex !== null && <span className="sig-tl-idx">T{ev.targetIndex + 1}</span>}
      <span className="sp" />
      <span className="sig-tl-ts">{fmtTs(ev.timestamp)}</span>
    </div>
  );
}

function SignalCard({
  signal,
  events,
  decimals,
}: {
  signal: SignalCardT;
  events: readonly SignalEventRow[];
  decimals: number;
}) {
  const [showReasoning, setShowReasoning] = useState(false);
  const [showDecision, setShowDecision] = useState(false);
  const side = sideOf(signal.signalType);
  const st = statusVariant(signal.status);
  // Parse the decision ONCE (the header recipe chip needs it even while the "▸ Decision"
  // section is collapsed; the expanded DecisionPanel reuses the same view).
  const decisionView = useMemo(
    () => (signal.hasEmissionDecision ? parseEmissionDecision(signal.emissionDecision) : null),
    [signal.hasEmissionDecision, signal.emissionDecision],
  );
  const placement = useMemo(() => parsePlacementPath(signal.placementPath), [signal.placementPath]);
  return (
    <div className="sig-card">
      <div className="sig-head">
        <Badge variant={side.variant} className="num">
          {side.glyph} {signal.signalType || '—'}
        </Badge>
        <span className="sig-conf num" title="conviction">
          {fmtConviction(signal.confidence)}
        </span>
        {/* P15: the construction recipe identity (decision JSON `construction.selected_recipe_id`),
            when present — a chip on the card header. */}
        {decisionView?.recipeId != null && (
          <span className="sig-recipe num" title="construction recipe">
            {decisionView.recipeId}
          </span>
        )}
        <span className="sp" />
        <Badge variant={st.variant} className={st.cls}>
          {signal.status}
        </Badge>
      </div>

      <div className="sig-levels num">
        <div>
          <span>ENTRY</span>
          <b>{fmtPrice(signal.entryPrice, decimals)}</b>
        </div>
        <div>
          <span>STOP</span>
          <b className={signal.status === 'INVALIDATED' ? 'sig-bad' : undefined}>
            {fmtPrice(signal.stopLoss, decimals)}
          </b>
        </div>
      </div>

      {signal.targets.length > 0 && (
        <div className="sig-targets num">
          {signal.targets.map((t, i) => (
            <div key={`${t.label}-${i}`} className="sig-target">
              <span>{t.label || `T${i + 1}`}</span>
              <b>{fmtPrice(t.price, decimals)}</b>
              {t.hit && <Check size={12} strokeWidth={2.4} className="sig-ok" />}
            </div>
          ))}
        </div>
      )}

      <div className="sig-tags">
        {signal.aiProvider !== '' && <span className="sig-tag num">{signal.aiProvider}</span>}
        {signal.aiModel !== '' && <span className="sig-tag num">{signal.aiModel}</span>}
      </div>

      {/* P13: the "▸ Decision" section renders the emission decision — ONLY when the
          payload carried an `emission_decision` (a pre-Plan-1 signal has none → NO section,
          byte-identical vs the P9 fixtures). Parsed behind guards: a malformed decision
          degrades to a "decision unavailable" row inside the panel (never a crash). */}
      {signal.hasEmissionDecision && (
        <>
          <button
            type="button"
            className="sig-decision-toggle"
            aria-expanded={showDecision}
            onClick={() => setShowDecision((v) => !v)}
          >
            <ChevronRight size={12} strokeWidth={1.8} className={showDecision ? 'rot' : undefined} />
            Decision
          </button>
          {showDecision && (
            <DecisionPanel view={decisionView} declaredConfidence={signal.declaredConfidence} />
          )}
        </>
      )}

      {/* P15: the Placement (MFE/MAE) telemetry — rendered ONLY when `placement_path` is
          present (absent → no section → byte-identical vs the P9 fixtures). */}
      {placement !== null && (
        <PlacementSection
          view={placement}
          side={signal.signalType}
          stopLoss={signal.stopLoss}
          entryPrice={signal.entryPrice}
          targets={signal.targets}
          decimals={decimals}
        />
      )}

      {signal.biasReasoning !== '' && (
        <>
          <button
            type="button"
            className="sig-reason-toggle"
            aria-expanded={showReasoning}
            onClick={() => setShowReasoning((v) => !v)}
          >
            <ChevronRight size={12} strokeWidth={1.8} className={showReasoning ? 'rot' : undefined} />
            View reasoning
          </button>
          {showReasoning && <p className="sig-reason">{signal.biasReasoning}</p>}
        </>
      )}

      {events.length > 0 && (
        <div className="sig-timeline">
          {events.map((ev, i) => (
            <TimelineRow key={i} ev={ev} />
          ))}
        </div>
      )}
    </div>
  );
}

function Column({
  label,
  signals,
  events,
  decimals,
}: {
  label: string;
  signals: readonly SignalCardT[];
  events: SignalEventsMap;
  decimals: number;
}) {
  return (
    <div className="sig-col">
      <div className="sig-col-head num">
        {label}
        <span className="sig-col-n">{signals.length}</span>
      </div>
      {signals.map((s) => (
        <SignalCard key={s.signalId} signal={s} events={events.get(s.signalId) ?? []} decimals={decimals} />
      ))}
    </div>
  );
}

export function SignalBoard({
  product,
  events,
  decimals,
}: {
  product: ProductId;
  events: SignalEventsMap;
  decimals: number;
}) {
  const signals = useSignalStore((s) => s.byProduct[product] ?? EMPTY);

  const activeWaiting = signals.filter((s) => s.status !== 'HIT' && s.status !== 'INVALIDATED');
  const hit = signals.filter((s) => s.status === 'HIT');
  const invalidated = signals.filter((s) => s.status === 'INVALIDATED');

  return (
    <ModuleCard
      title="SIGNALS"
      moduleId="signals"
      span={5}
      badge={<Badge variant="neut" className="num">{signals.length}</Badge>}
    >
      {signals.length === 0 ? (
        <EmptyState title="no signals yet" description="waiting for the first signal" />
      ) : (
        <div className="sig-board">
          <Column label="ACTIVE · WAITING" signals={activeWaiting} events={events} decimals={decimals} />
          <Column label="HIT" signals={hit} events={events} decimals={decimals} />
          <Column label="INVALIDATED" signals={invalidated} events={events} decimals={decimals} />
        </div>
      )}
    </ModuleCard>
  );
}
