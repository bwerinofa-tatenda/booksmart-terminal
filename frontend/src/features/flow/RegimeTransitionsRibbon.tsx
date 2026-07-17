/**
 * RegimeTransitionsRibbon (#m-regime-transitions, span 12, §5W2 P14) — a horizontal time
 * ribbon of confirmed regime transitions, directly under the Regime Monitor in Flow. Markers
 * sit on a 24h axis (LIVE) or the RangePicker's range (pages older via `before`): glyph by
 * `kind` (ONSET ▲/▼ per derived direction · REVERSAL ⇄ · ESCALATION ↟ · FADE ↓ · FLAP_RESOLVE
 * · · VOL_SHIFT ◆), color by `grade` (ALIGNED accent / WATCH amber / MUTE dim grey; a
 * non-conjunction kind is neutral), a ✉ tick when `advisory_sent`. Hover = the full story
 * `{prev} → {new} ({window}) · {mag:+.1f} pts · vol {vol} · held {n}m` + the C1/C3/C4 ✓/✗
 * triplet for ONSET/REVERSAL. Live REGIME_TRANSITION frames append (dedup); DISTINCT
 * loading/error/empty states — the empty state names the enable dependency (the detector is
 * dark until AI_REGIME_TRANSITION_ENABLED).
 */

import { useState, type CSSProperties } from 'react';
import { Badge } from '../../components/Badge';
import { EmptyState } from '../../components/EmptyState';
import { ModuleCard } from '../../components/ModuleCard';
import { RangePicker, type TimeContext } from '../../components/RangePicker';
import type { ProductId } from '../../products/registry';
import {
  hasConjunction,
  regimeGlyph,
  regimeGradeClass,
  regimeRowKey,
  regimeStory,
  type RegimeTransitionRow,
} from './regimeTransition';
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
    <div className="rt-track">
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

export function RegimeTransitionsRibbon({ product }: { product: ProductId }) {
  const [ctx, setCtx] = useState<TimeContext>({ mode: 'LIVE' });
  const { rows, status, truncated } = useRegimeTransitions(product, ctx);
  const [startS, endS] = ribbonWindow(ctx, rows);
  const visible = inWindow(rows, startS, endS);

  return (
    <ModuleCard
      title="REGIME TRANSITIONS"
      moduleId="regime-transitions"
      span={12}
      badge={
        <Badge variant="neut" className="num">
          {visible.length}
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
      ) : visible.length === 0 ? (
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
        <Ribbon rows={visible} startS={startS} endS={endS} />
      )}
    </ModuleCard>
  );
}
