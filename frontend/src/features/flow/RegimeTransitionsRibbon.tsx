/**
 * RegimeTransitionsRibbon (#m-regime-transitions) — the FLOW regime card: a SIGNATURE table.
 *
 * A row is a SIGNATURE (`BALANCED → TRENDING_UP · PRICE 15m`) and the columns are its track
 * record over the loaded window; expanding a row lists the instances behind it. It defaults to
 * the exits from the labels currently in force, because only a transition out of where you are
 * can happen next.
 *
 * The restructure (operator design ruling, 2026-07-27) replaced a chronological event ribbon as
 * the primary surface: a chronological record answers "what happened", while a trader at this
 * card is asking "is there an edge now, which way, do I trust it", and the ribbon gave a one-off
 * flicker and a four-hour regime the same visual weight. Two bands survived that pass and were
 * removed on 2026-07-28 (operator ruling): the demoted timeline strip, whose markers restated
 * what the row expands already carry one instance at a time, and the live anchor strip, which
 * restated the labels the Regime Monitor prints beside it. The HOLD the anchor uniquely showed
 * moved INTO the Regime Monitor's cells rather than dying with the strip (#128, ruled D122).
 *
 * `buildRegimeAnchors` still runs. The exits-from-current default is defined against the labels
 * in force, so the card needs to know them even though it no longer prints them.
 *
 * DISTINCT loading/error/empty states — the empty state names the enable dependency (the
 * detector is dark until AI_REGIME_TRANSITION_ENABLED).
 */

import { useState } from 'react';
import { Badge } from '../../components/Badge';
import { EmptyState } from '../../components/EmptyState';
import { ModuleCard } from '../../components/ModuleCard';
import { RangePicker, type TimeContext } from '../../components/RangePicker';
import type { ProductId } from '../../products/registry';
import type { RegimeDetectorAnchor, RegimeTimeframes } from '../../types/events';
import { buildRegimeAnchors } from './regimeTransition';
import { buildSignatures, exitsFromCurrent } from './regimeSignature';
import { RegimeSignatureTable } from './RegimeSignatureTable';
import { useRegimeTransitions } from './useRegimeTransitions';
import './flow.css';

/** regime_transitions retention maps to `events` (365d) — the RangePicker bound. */
const MAX_DAYS = 365;

export function RegimeTransitionsRibbon({
  product,
  regime,
  liveAnchors,
}: {
  product: ProductId;
  regime: RegimeTimeframes | null;
  liveAnchors: readonly RegimeDetectorAnchor[];
}) {
  const [ctx, setCtx] = useState<TimeContext>({ mode: 'LIVE' });
  // Exits-from-current is the DEFAULT view: only a transition out of the label in force can
  // happen next, so the rest of the record is history rather than possibility.
  const [exitsOnly, setExitsOnly] = useState(true);
  const { rows, status, truncated } = useRegimeTransitions(product, ctx);
  const live = ctx.mode === 'LIVE';
  // Mount-time stamp, not a ticking clock. `buildRegimeAnchors` needs a `now` for its hold
  // fields, but nothing renders them since the anchor strip was removed — the exits filter
  // reads only (axis, window, label). A 30s interval here would re-render the card twice a
  // minute to refresh a number that is never printed.
  const [nowMs] = useState(() => Date.now());

  // Three gates, each for its own reason. RANGE mode is a historical view and a LIVE state
  // pinned to its head would be a category error. `regime === null` is no ladder frame at all
  // (closed market), so there is no label to define "exits from current" against. And an
  // unsettled history query has no rows yet. In all three the filter falls back to the full
  // record rather than silently filtering against a state we do not have.
  const settled = status !== 'idle' && status !== 'loading';
  // Anchors read every loaded row, not a recent slice: the newest transition into a
  // long-running regime is often older than a day, and that is precisely the established case.
  // `liveAnchors` supersedes those rows wherever the backend sends them (#109); it is passed
  // only in LIVE mode by construction, since this whole expression is gated on it.
  const anchors =
    live && settled && regime !== null ? buildRegimeAnchors(rows, regime, nowMs, liveAnchors) : null;

  // The table aggregates EVERY loaded row. A base rate wants depth, and a day of one monitored
  // pair is a handful of fires. In RANGE `rows` IS the picked range.
  const allSignatures = buildSignatures(rows);
  const shown = exitsOnly && anchors !== null ? exitsFromCurrent(allSignatures, anchors) : allSignatures;

  return (
    <ModuleCard
      title="REGIME TRANSITIONS"
      moduleId="regime-transitions"
      span={11}
      badge={
        <Badge variant="neut" className="num">
          {rows.length}
        </Badge>
      }
    >
      <div className="rt-controls">
        <RangePicker value={ctx} onChange={setCtx} maxDays={MAX_DAYS} />
        {truncated && (
          <Badge variant="neut" className="warn num">
            {/* RANGE pages older (5×1000); LIVE is a single un-paged limit:500 hydrate. */}
            {ctx.mode === 'RANGE' ? 'TRUNCATED TO 5 PAGES' : 'SHOWING NEWEST 500'}
          </Badge>
        )}
      </div>
      {status === 'error' ? (
        <EmptyState
          title="regime transitions query failed"
          description="the server dropped or rejected the request — reconnect to retry"
        />
      ) : status === 'idle' || status === 'loading' ? (
        <EmptyState title="loading regime transitions…" description="hydrating confirmed transitions" />
      ) : rows.length === 0 ? (
        ctx.mode === 'RANGE' ? (
          // A live detector with an empty picked window — NOT the dark-detector state.
          <EmptyState title="no confirmed transitions in range" />
        ) : (
          <EmptyState
            title="no confirmed transitions"
            description="the detector is dark until AI_REGIME_TRANSITION_ENABLED (Plan 2 rollout)"
          />
        )
      ) : (
        <>
          <RegimeSignatureTable
            signatures={shown}
            exitsOnly={exitsOnly}
            onExitsOnlyChange={setExitsOnly}
            exitsAvailable={anchors !== null}
          />
          {shown.length === 0 && (
            <EmptyState
              title="no recorded exits from the current labels"
              description="nothing loaded has transitioned out of where the ladder sits — clear EXITS FROM CURRENT for the full record"
            />
          )}
        </>
      )}
    </ModuleCard>
  );
}
