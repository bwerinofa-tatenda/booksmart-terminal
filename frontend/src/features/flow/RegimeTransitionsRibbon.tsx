/**
 * RegimeTransitionsRibbon (#m-regime-transitions) — the FLOW regime card, in three bands.
 *
 * 1. The LIVE ANCHOR (#105): current label + how long held, per monitored (axis, window).
 * 2. A DEMOTED timeline strip: the former full-height ribbon, now a thin forensic header.
 *    Positional time, so clustering stays visible at a glance; its job shrinks to "what
 *    happened around 00:45", which is exactly the right size for a header.
 * 3. The SIGNATURE TABLE — the body of the card, defaulting to the current label's exits.
 *
 * The restructure (operator design ruling, 2026-07-27) replaced a chronological event ribbon
 * as the primary surface. A chronological record answers "what happened"; a trader at this
 * card is asking "is there an edge now, which way, do I trust it", and the ribbon gave a
 * one-off flicker and a four-hour regime the same visual weight. The table answers it with a
 * base rate per signature. The strip stays because forensics is a real second question — just
 * not the first one.
 *
 * Marker vocabulary (unchanged, now in the strip and the row expands): glyph by `kind`
 * (ONSET ▲/▼ per derived direction · REVERSAL ⇄ · ESCALATION ↟ · FADE ↓ · FLAP_RESOLVE · ·
 * VOL_SHIFT ◆), color by `grade` (ALIGNED accent / WATCH amber / MUTE dim grey; a
 * non-conjunction kind is neutral), a ✉ tick when `advisory_sent`. Live REGIME_TRANSITION
 * frames append (dedup); DISTINCT loading/error/empty states — the empty state names the
 * enable dependency (the detector is dark until AI_REGIME_TRANSITION_ENABLED).
 */

import { useEffect, useState, type CSSProperties } from 'react';
import { Badge } from '../../components/Badge';
import { EmptyState } from '../../components/EmptyState';
import { ModuleCard } from '../../components/ModuleCard';
import { RangePicker, type TimeContext } from '../../components/RangePicker';
import type { ProductId } from '../../products/registry';
import type { RegimeDetectorAnchor, RegimeTimeframes } from '../../types/events';
import { priceCell, volCell } from './regimeCells';
import {
  buildRegimeAnchors,
  fmtHold,
  hasConjunction,
  regimeGlyph,
  regimeGradeClass,
  regimeRowKey,
  regimeStory,
  type RegimeAnchor,
  type RegimeTransitionRow,
} from './regimeTransition';
import { buildSignatures, exitsFromCurrent } from './regimeSignature';
import { RegimeSignatureTable } from './RegimeSignatureTable';
import { useRegimeTransitions } from './useRegimeTransitions';
import './flow.css';

const WINDOW_SECONDS = 24 * 3600;
/** regime_transitions retention maps to `events` (365d) — the RangePicker bound. */
const MAX_DAYS = 365;

function hhmm(epochSeconds: number): string {
  return new Date(epochSeconds * 1000).toLocaleTimeString('en-GB', {
    hour: '2-digit',
    minute: '2-digit',
    hour12: false,
  });
}

function clampPct(v: number): number {
  return v < 0 ? 0 : v > 100 ? 100 : v;
}

/**
 * [startS, endS] epoch-second axis window. RANGE → the picker's bounds. LIVE → a trailing
 * 24h: ending at NOW when the newest transition is recent (real live), else anchored to the
 * newest transition (a long-quiet detector, or the fixed-anchor mock series — a wall-clock
 * end would push every mock marker off-axis).
 */
function ribbonWindow(ctx: TimeContext, rows: readonly RegimeTransitionRow[]): [number, number] {
  if (ctx.mode === 'RANGE') {
    return [Math.floor(ctx.start.getTime() / 1000), Math.floor(ctx.end.getTime() / 1000)];
  }
  const nowS = Math.floor(Date.now() / 1000);
  let newest = 0;
  for (const r of rows) if (r.createdAt != null && r.createdAt > newest) newest = r.createdAt;
  let end: number;
  if (newest <= 0) end = nowS;
  // recent data → live feel. +1s edge slack: history rounds `created_at` (lib/historyRow,
  // Math.round), so a just-fired frame can land at nowS+1 — without the slack it sits past
  // `end` and stays invisible until the next re-render. +1s is imperceptible on a 24h axis.
  else if (newest >= nowS - WINDOW_SECONDS) end = nowS + 1;
  else end = newest; // old data (mock / dead detector) → anchor to the newest transition
  return [end - WINDOW_SECONDS, end];
}

function inWindow(rows: readonly RegimeTransitionRow[], startS: number, endS: number): RegimeTransitionRow[] {
  return rows.filter((r) => r.createdAt != null && r.createdAt >= startS && r.createdAt <= endS);
}

/**
 * Wall clock for the anchor's hold times. Local to this card rather than added to
 * `useFlowLive`: no other Flow module needs a clock, and a value that ticks on the shared
 * hook would re-render every module on the page. 30s against minute-resolution holds.
 *
 * Ticks unconditionally, including in RANGE mode where no hold is rendered. Pausing it there
 * would freeze the clock at the moment the card switched away, so the first frame back would
 * understate every hold by however long RANGE stayed open — and un-freezing it needs a fresh
 * read either during render or synchronously in the effect, both of which the React purity
 * rules forbid, correctly. One idle 30s timer is the cheaper end of that trade.
 */
function useTickingNow(): number {
  const [nowMs, setNowMs] = useState(() => Date.now());
  useEffect(() => {
    const id = setInterval(() => setNowMs(Date.now()), 30_000);
    return () => clearInterval(id);
  }, []);
  return nowMs;
}

/**
 * The live anchor — the head of the card, and the reason it is more than an archive. The
 * ribbon below is chronological; answering "what am I in, and is it fresh?" off it meant
 * finding the rightmost marker per pair and subtracting. This states it.
 *
 * It shows no label the Regime Monitor does not already show — the point is the HOLD beside
 * it, which exists nowhere else on the page. Cells are rendered through `priceCell`/`volCell`
 * so a label reads identically in both places.
 */
function AnchorStrip({ anchors }: { anchors: readonly RegimeAnchor[] }) {
  return (
    <div className="rt-anchor">
      {anchors.map((a) => {
        const cell = a.axis === 'PRICE' ? priceCell(a.label) : volCell(a.label);
        return (
          <div className="rt-anchor-cell" key={`${a.axis}|${a.window}`}>
            <span className="rt-anchor-pair">
              {a.axis} {a.window}
            </span>
            <span className={`rt-anchor-lbl ${cell.cls}`}>
              {cell.glyph && <span className="rt-anchor-gly">{cell.glyph} </span>}
              {cell.label}
            </span>
            <span
              className="rt-anchor-held"
              title={
                a.isLowerBound
                  ? 'at least this long — the label was already in force when the detector started watching (boot or feed gap), so its true start is unknown'
                  : undefined
              }
            >
              held{' '}
              <span className="num">
                {a.isLowerBound && '≥'}
                {fmtHold(a.heldMinutes)}
              </span>
            </span>
          </div>
        );
      })}
    </div>
  );
}

function Triplet({ ok, label }: { ok: boolean; label: string }) {
  return (
    <span className={ok ? 'rt-ck ok' : 'rt-ck no'}>
      {ok ? '✓' : '✗'} {label}
    </span>
  );
}

/**
 * Tip edge clamp (§5W2 P14 review): the centered nowrap tip overflows the card near a track
 * edge, so anchor it inward — right third → grow left, left third → grow right, middle →
 * centered. Keeps a marker at >90% fully visible without measuring layout.
 */
function tipEdgeClass(leftPct: number): string {
  if (leftPct >= 75) return ' edge-right';
  if (leftPct <= 25) return ' edge-left';
  return '';
}

function RibbonTooltip({ row, edgeClass }: { row: RegimeTransitionRow; edgeClass: string }) {
  return (
    <div className={`rt-tip num${edgeClass}`} role="tooltip">
      <div className="rt-tip-story">{regimeStory(row)}</div>
      {hasConjunction(row.kind) && (
        <div className="rt-tip-conj">
          <Triplet ok={row.conjunction?.c1Vol ?? false} label="C1 vol" />
          <Triplet ok={row.conjunction?.c3Flow ?? false} label="C3 flow" />
          <Triplet ok={row.conjunction?.c4Brief ?? false} label="C4 brief" />
        </div>
      )}
    </div>
  );
}

function Ribbon({
  rows,
  startS,
  endS,
}: {
  rows: readonly RegimeTransitionRow[];
  startS: number;
  endS: number;
}) {
  const [hovered, setHovered] = useState<string | null>(null);
  const span = Math.max(1, endS - startS);

  // Same-minute collision (§5W2 P14 review): one evaluate_minute stamps the SAME `created_at`
  // on every (axis,window) confirmed that minute → identical left%, so markers stack on one
  // pixel and only the topmost is hoverable. Fan same-`created_at` markers into a small vertical
  // stack (CSS `--rt-stack`/`--rt-stack-size`) so each stays independently hoverable.
  const stackSize = new Map<number, number>();
  for (const r of rows) {
    if (r.createdAt != null) stackSize.set(r.createdAt, (stackSize.get(r.createdAt) ?? 0) + 1);
  }
  const stackIdx = new Map<string, number>();
  const seen = new Map<number, number>();
  for (const r of rows) {
    if (r.createdAt == null) continue;
    const i = seen.get(r.createdAt) ?? 0;
    seen.set(r.createdAt, i + 1);
    stackIdx.set(regimeRowKey(r), i);
  }

  return (
    <div className="rt-track compact">
      <div className="rt-marks">
        {rows.map((row) => {
          const key = regimeRowKey(row);
          const leftPct = clampPct((((row.createdAt ?? startS) - startS) / span) * 100);
          const size = row.createdAt != null ? (stackSize.get(row.createdAt) ?? 1) : 1;
          const stacked = size > 1;
          const wrapStyle = {
            left: `${leftPct}%`,
            ...(stacked ? { '--rt-stack': stackIdx.get(key) ?? 0, '--rt-stack-size': size } : {}),
          } as CSSProperties;
          return (
            <div className={`rt-mark-wrap${stacked ? ' stacked' : ''}`} key={key} style={wrapStyle}>
              <button
                type="button"
                className={`rt-mark ${regimeGradeClass(row.grade)}`}
                data-kind={row.kind}
                aria-label={regimeStory(row)}
                onMouseEnter={() => setHovered(key)}
                onMouseLeave={() => setHovered((h) => (h === key ? null : h))}
                onFocus={() => setHovered(key)}
                onBlur={() => setHovered((h) => (h === key ? null : h))}
              >
                <span className="rt-glyph">{regimeGlyph(row.kind, row.direction)}</span>
                {row.advisorySent && (
                  <span className="rt-adv" title="advisory sent">
                    ✉
                  </span>
                )}
              </button>
              {hovered === key && <RibbonTooltip row={row} edgeClass={tipEdgeClass(leftPct)} />}
            </div>
          );
        })}
      </div>
      <div className="rt-axis">
        <span className="rt-axis-lbl">{hhmm(startS)}</span>
        <span className="rt-axis-lbl">{hhmm((startS + endS) / 2)}</span>
        <span className="rt-axis-lbl">{hhmm(endS)}</span>
      </div>
    </div>
  );
}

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
  const [startS, endS] = ribbonWindow(ctx, rows);
  const visible = inWindow(rows, startS, endS);
  const live = ctx.mode === 'LIVE';
  const nowMs = useTickingNow();

  // Three gates, each for its own reason. RANGE mode is a historical view and a LIVE state
  // pinned to its head would be a category error. `regime === null` is no ladder frame at all
  // (closed market) — five `·` explained by nothing is exactly what RegimeModule beside it was
  // fixed for, so show nothing and let that module say which nothing it is. And an unsettled
  // history query has no rows yet, which would render every hold as "—" — the SAME mark that
  // permanently means "cannot be stated". The card already says it is loading.
  const settled = status !== 'idle' && status !== 'loading';
  // Anchors read every loaded row, not `visible`: the newest transition into a long-running
  // regime is often older than the 24h axis, and that is precisely the established case the
  // hold exists to name. `liveAnchors` supersedes those rows wherever the backend sends them
  // (#109); it is passed only in LIVE mode by construction, since this whole expression is
  // gated on it.
  const anchors =
    live && settled && regime !== null ? buildRegimeAnchors(rows, regime, nowMs, liveAnchors) : null;

  // The table aggregates EVERY loaded row, not the strip's 24h slice. A base rate wants depth,
  // and 24h of one monitored pair is a handful of fires; the strip keeps the 24h axis because
  // its question — "what happened around 00:45" — is the recent one. In RANGE the two coincide,
  // since `rows` there IS the picked range.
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
      {anchors && <AnchorStrip anchors={anchors} />}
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
          {/* Gated on the 24h slice, not on `rows`: a long-quiet detector still has a track
              record worth tabulating, and an axis with nothing on it is noise. */}
          {visible.length > 0 && <Ribbon rows={visible} startS={startS} endS={endS} />}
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
