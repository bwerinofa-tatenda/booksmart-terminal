/**
 * SignalBoard (#m-signals, span 5) — the signal lifecycle board. Reads the shared
 * `useSignalStore` (populated by `useSignalFeed`) and buckets cards into three
 * columns: ACTIVE+WAITING / HIT / INVALIDATED. Each card renders the exhaustive
 * `normalize_signal_full` field set (entry / targets[{label,price,hit}] / stop /
 * confidence ("conviction") / status / ai tags), an expandable "▸ View reasoning",
 * and the per-signal `signal_events` timeline (✓ green target / ✗ bear stop).
 */

import { useId, useMemo, useState } from 'react';
import { Check, ChevronRight, X } from 'lucide-react';
import { Badge } from '../../components/Badge';
import { EmptyState } from '../../components/EmptyState';
import { ModuleCard } from '../../components/ModuleCard';
import { fmtPrice } from '../../products/format';
import type { ProductId } from '../../products/registry';
import { derivedStatus, type SignalCard as SignalCardT, type SignalStatus, useSignalStore } from '../../store/signals';
import { useOverlaySettingsStore } from '../../store/overlaySettings';
import { RangePicker, type TimeContext } from '../../components/RangePicker';
import { parseEmissionDecision } from './decision';
import { DecisionPanel } from './DecisionPanel';
import { parsePlacementPath } from './placementPath';
import { PlacementSection } from './PlacementSection';
import type { SignalEventRow, SignalEventsMap } from './useSignalEvents';
import { type SignalRangeResult } from './useSignalRange';

const EMPTY: readonly SignalCardT[] = [];

function fmtConviction(v: string | number | null): string {
  if (v === null) return '—';
  if (typeof v === 'number') return v >= 0 && v <= 1 ? `${Math.round(v * 100)}%` : String(v);
  return v;
}

const pct = (v: number) => `${Math.round(v * 100)}%`;

/** Conviction against its gate. F12: `confidence` is the hardcoded tier LOW on every
 *  emission, so the meter is the only honest reading of how convinced the ledger was. */
function ConvictionMeter({ value, gate }: { value: number | null; gate: number | null }) {
  if (value === null || gate === null) return null;
  return (
    <div
      className="sig-meter"
      role="img"
      aria-label={`conviction ${pct(value)} against gate ${pct(gate)}`}
    >
      <span className="sig-meter-fill" style={{ width: pct(value) }} />
      <span className="sig-meter-gate" style={{ left: pct(gate) }} />
    </div>
  );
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

/** House display TZ — operator-local CAT, matching the chart axis + shell clocks (no DST);
 *  see chart engine axes.ts `axisTimeFormatter`. */
const SIGNAL_DATE_FMT = new Intl.DateTimeFormat('en-GB', {
  timeZone: 'Africa/Harare',
  day: '2-digit',
  month: 'short',
  hour: '2-digit',
  minute: '2-digit',
  hour12: false,
});

/** Signal creation stamp `DD MMM HH:MM` (CAT); `null` when absent — no fabricated date.
 *  Built from parts so the output is exactly `DD MMM HH:MM` (no locale comma separator).
 *  Month sliced to 3 — en-GB abbreviates September as "Sept" (4), but MMM is 3-wide. */
function fmtSignalDate(epochSeconds: number | null): string | null {
  if (epochSeconds == null || !Number.isFinite(epochSeconds)) return null;
  const parts = SIGNAL_DATE_FMT.formatToParts(new Date(epochSeconds * 1000));
  const get = (t: Intl.DateTimeFormatPartTypes) => parts.find((p) => p.type === t)?.value ?? '';
  return `${get('day')} ${get('month').slice(0, 3)} ${get('hour')}:${get('minute')}`;
}

/** Timeline-event time `HH:MM:SS` — pinned to the house TZ (CAT) like the creation stamp, so
 *  the row time stays consistent with the card's CAT date (bare `fmtTs` follows the host TZ). */
const SIGNAL_TS_FMT = new Intl.DateTimeFormat('en-GB', {
  timeZone: 'Africa/Harare',
  hour: '2-digit',
  minute: '2-digit',
  second: '2-digit',
  hour12: false,
});

function fmtSignalTs(epochSeconds: number | null): string {
  if (epochSeconds == null || !Number.isFinite(epochSeconds)) return '—';
  return SIGNAL_TS_FMT.format(new Date(epochSeconds * 1000));
}

/** How deep the range actually reached, so an empty result reads as a fact rather than a fault. */
function rangeDepth(range: SignalRangeResult): string {
  const n = range.sessionsInRange;
  const sessions = `${n} session${n === 1 ? '' : 's'} in range`;
  if (range.oldestAvailableMs === null) return sessions;
  const parts = SIGNAL_DATE_FMT.formatToParts(new Date(range.oldestAvailableMs));
  const get = (t: Intl.DateTimeFormatPartTypes) => parts.find((p) => p.type === t)?.value ?? '';
  return `${sessions} · oldest stored ${get('day')} ${get('month').slice(0, 3)}`;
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
      <span className="sig-tl-ts">{fmtSignalTs(ev.timestamp)}</span>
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
  // Derive the shown status (HIT once every target is hit) without mutating the stored wire status.
  const shownStatus = derivedStatus(signal);
  const st = statusVariant(shownStatus);
  const createdAt = fmtSignalDate(signal.timestamp);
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
        {signal.episodeEmission ? (
          <ConvictionMeter value={signal.conviction} gate={signal.convictionThreshold} />
        ) : (
          <span className="sig-conf num" title="conviction">
            {fmtConviction(signal.confidence)}
          </span>
        )}
        {/* P15: the construction recipe identity (decision JSON `construction.selected_recipe_id`),
            when present — a chip on the card header. */}
        {decisionView?.recipeId != null && (
          <span className="sig-recipe num" title="construction recipe">
            {decisionView.recipeId}
          </span>
        )}
        <span className="sp" />
        {/* U4: no status badge in the INVALIDATED column. `SignalBoard` buckets cards by this
            same `derivedStatus`, so an INVALIDATED card can only sit under the INVALIDATED
            header and the badge repeats it. HIT is redundant on identical grounds and is left
            alone on purpose (D176). ACTIVE·WAITING keeps its badge: it is the one column
            holding two distinct statuses, so there the badge is what separates them. */}
        {signal.episodeEmission ? (
          <Badge variant="neut">BIAS</Badge>
        ) : (
          shownStatus !== 'INVALIDATED' && (
            <Badge variant={st.variant} className={st.cls}>
              {shownStatus}
            </Badge>
          )
        )}
      </div>

      {/* An emission has no entry, no stop and no targets, and never grows any. The cells are
          removed rather than blanked: a dash here would read as data that failed to arrive. */}
      {signal.episodeEmission ? (
        <div className="sig-levels num">
          <div>
            <span>LEVEL</span>
            <b>{fmtPrice(signal.levelPrice, decimals)}</b>
          </div>
        </div>
      ) : (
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
      )}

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

      {/* U5: `aiProvider` IS the decision source, and no new field was needed for it. When the
          mechanical candidate builds the signal, `orchestrator.py:1659-1672` synthesises the
          result with `provider="mech"` and no LLM runs at all; otherwise the value comes from
          the SIGNAL call, not the brief call, so it names the signal's author on both paths.
          (The brief's own provenance is the separate `macro_provider` / `macro_model`.)
          It renders LABELLED because unlabelled it sat next to the model as
          `[deepseek] [deepseek-v4-pro]` and read as two model badges.
          Absent state, defined: no recorded provider renders NO chip. Not an empty chip, and
          NOT a guess of "LLM": an unrecorded decider is unknown, not assumed. */}
      <div className="sig-tags">
        {createdAt !== null && <span className="sig-date num">{createdAt}</span>}
        {signal.aiProvider !== '' && (
          <span className="sig-tag sig-decider num">
            <span className="sig-decider-label">decided</span>
            {signal.aiProvider}
          </span>
        )}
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
  // U4 follow-up: the badge removal leaned on "the column header already says it", which is
  // only true for a reader who can see both at once. Labelling the group is what makes that
  // argument hold programmatically, and it is done for ALL three columns rather than for
  // INVALIDATED alone, because the other two carry a status the same way.
  const headId = useId();
  return (
    <div className="sig-col" role="group" aria-labelledby={headId}>
      <div className="sig-col-head num" id={headId}>
        {label}
        <span className="sig-col-n">{signals.length}</span>
      </div>
      {signals.map((s) => (
        <SignalCard key={s.signalId} signal={s} events={events.get(s.signalId) ?? []} decimals={decimals} />
      ))}
    </div>
  );
}

export interface SignalBoardProps {
  product: ProductId;
  events: SignalEventsMap;
  decimals: number;
  /** LIVE reads the shared store; RANGE reads `range` (which loads nothing in LIVE). */
  ctx: TimeContext;
  onCtxChange: (value: TimeContext) => void;
  range: SignalRangeResult;
}

export function SignalBoard({ product, events, decimals, ctx, onCtxChange, range }: SignalBoardProps) {
  const stored = useSignalStore((s) => s.byProduct[product] ?? EMPTY);
  const live = ctx.mode === 'LIVE';
  const signals = live ? stored : range.cards;
  // The same key the chart draws bias from, so the two surfaces can never disagree (§4.5).
  const biasOn = useOverlaySettingsStore((s) => s.get(product).pinsGear.bias);
  const setGear = useOverlaySettingsStore((s) => s.setGear);

  // Split the emissions out FIRST, on the key rather than the status: a bias mark has no
  // lifecycle, so every three-way filter below would otherwise read it as ACTIVE (F14).
  const bias = signals.filter((s) => s.episodeEmission);
  const lifecycle = signals.filter((s) => !s.episodeEmission);

  // Bucket by the DERIVED status (all-targets-hit → HIT) — see `derivedStatus`; the store's
  // wire status is left untouched so a later wire flip stays consistent.
  const activeWaiting = lifecycle.filter((s) => {
    const ds = derivedStatus(s);
    return ds !== 'HIT' && ds !== 'INVALIDATED';
  });
  const hit = lifecycle.filter((s) => derivedStatus(s) === 'HIT');
  const invalidated = lifecycle.filter((s) => derivedStatus(s) === 'INVALIDATED');
  const showBias = biasOn && bias.length > 0;
  // Every counter reads THIS, never `signals`: with the group hidden the emissions are not
  // on the board, so a badge over the unsplit list counts rows a trader cannot see.
  const shown = showBias ? signals.length : lifecycle.length;

  const loading = !live && (range.status === 'idle' || range.status === 'loading');

  return (
    <ModuleCard
      title="SIGNALS"
      moduleId="signals"
      span={5}
      badge={<Badge variant="neut" className="num">{shown}</Badge>}
    >
      <div className="sig-filter">
        {/* No declared signals retention in hello.py RETENTION_DAYS, so no maxDays is invented. */}
        <RangePicker value={ctx} onChange={onCtxChange} maxDays={null} />
        {/* The count comes from the cards, not the rendered rows: with the group hidden there
            are no rows, and a control reading zero is the one nobody presses. */}
        <button
          type="button"
          className={biasOn ? 'sig-bias-toggle on' : 'sig-bias-toggle'}
          aria-pressed={biasOn}
          title="Show bias emissions"
          onClick={() => setGear(product, 'pinsGear', { bias: !biasOn })}
        >
          BIAS
          <span className="sig-bias-n">{bias.length}</span>
        </button>
      </div>
      {!live && range.status === 'error' ? (
        // Distinct from empty: a dropped or rejected request must NOT read as "no signals".
        <EmptyState
          title="range query failed"
          description="the server dropped or rejected the request — reconnect to retry"
        />
      ) : loading ? (
        <EmptyState title="loading signals…" description="walking the sessions in this range" />
      ) : shown === 0 ? (
        live ? (
          <EmptyState title="no signals yet" description="waiting for the first signal" />
        ) : (
          <EmptyState title="no signals in this range" description={rangeDepth(range)} />
        )
      ) : (
        <>
          {!live && range.truncated && (
            <div className="sig-trunc low num">
              showing the newest {shown} — older signals in this range truncated
            </div>
          )}
          {!live && <div className="sig-depth low num">{rangeDepth(range)}</div>}
          {/* The BIAS column appears only when something was emitted AND the switch is on, so a
              board with no emissions keeps the three-column layout it has today. */}
          <div className={showBias ? 'sig-board has-bias' : 'sig-board'}>
            {showBias && (
              <Column label="BIAS" signals={bias} events={events} decimals={decimals} />
            )}
            <Column label="ACTIVE · WAITING" signals={activeWaiting} events={events} decimals={decimals} />
            <Column label="HIT" signals={hit} events={events} decimals={decimals} />
            <Column label="INVALIDATED" signals={invalidated} events={events} decimals={decimals} />
          </div>
        </>
      )}
    </ModuleCard>
  );
}
