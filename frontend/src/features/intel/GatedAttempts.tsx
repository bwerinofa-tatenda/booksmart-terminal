/**
 * GatedAttempts (#m-gated, §5W2 P13) — a collapsible list of GATED signal attempts under
 * the SignalBoard. DEFAULT COLLAPSED; the header badge shows the count in range even while
 * collapsed (the hook hydrates on mount regardless). Newest-first rows read time · side ·
 * `failed_gate` (the primary blocked reason) · `net`; expanding a row renders the SAME
 * DecisionPanel parsed from that attempt's `decision_json`.
 *
 * States are DISTINCT (the P12 F3 lesson): a query error is NOT the empty state, and the
 * empty state names its enable dependency — the table only fills once Plan 1 runs in
 * ENFORCE (shadow mode populates the card decision section but emits nothing, so the GATED
 * list stays empty until enforcement). Uses the `.mod` shell classes so it reads native.
 */

import { useState } from 'react';
import { ChevronRight, Minus, Plus } from 'lucide-react';
import { Badge } from '../../components/Badge';
import { EmptyState } from '../../components/EmptyState';
import { fmtTs } from '../../products/format';
import type { ProductId } from '../../products/registry';
import { type TimeContext } from '../../components/RangePicker';
import { DecisionPanel } from './DecisionPanel';
import { dayLabel } from './format';
import type { GatedAttempt } from './gatedAttempt';
import { useGatedAttempts } from './useGatedAttempts';

function sideBadge(side: string | null): { glyph: string; variant: 'bull' | 'bear' | 'neut' } {
  if (side === 'LONG') return { glyph: '▲', variant: 'bull' };
  if (side === 'SHORT') return { glyph: '▼', variant: 'bear' };
  return { glyph: '●', variant: 'neut' };
}

function GatedRow({ attempt, open, onToggle }: { attempt: GatedAttempt; open: boolean; onToggle: () => void }) {
  const side = sideBadge(attempt.side);
  return (
    <div className="gat-row">
      <button type="button" className="gat-row-head num" aria-expanded={open} onClick={onToggle}>
        <ChevronRight size={11} strokeWidth={1.8} className={open ? 'rot' : undefined} />
        <span className="gat-time">{fmtTs(attempt.createdAt)}</span>
        <Badge variant={side.variant} className="num gat-side">
          {side.glyph} {attempt.side ?? '—'}
        </Badge>
        <span className="gat-gate" title="primary blocked reason">
          {attempt.failedGate ?? '—'}
        </span>
        <span className="sp" style={{ flex: 1 }} />
        <span className="gat-net num">net {attempt.net != null ? attempt.net.toFixed(1) : '—'}</span>
      </button>
      {open && <DecisionPanel view={attempt.decision} />}
    </div>
  );
}

/** Stable per-attempt identity for the expanded-row key: the signal_id when present, else
 *  the created_at + failed_gate pair (FIX 4). Keying by LIST INDEX swapped the operator's
 *  open DecisionPanel to a DIFFERENT attempt whenever a refetch prepended newer rows. */
function attemptKey(a: GatedAttempt): string {
  return a.signalId ?? `${a.createdAt ?? 0}-${a.failedGate ?? ''}`;
}

export function GatedAttempts({ product, ctx = { mode: 'LIVE' } }: { product: ProductId; ctx?: TimeContext }) {
  const [expanded, setExpanded] = useState(false); // DEFAULT COLLAPSED
  // The EXPANDED flag drives the hook's periodic soft-refetch (FIX 3): a GATED attempt
  // returns before any publish (orchestrator.py:1406), so no frame fires — the list would
  // otherwise stay stale until an unrelated emit/reconnect.
  const { attempts, status, truncated } = useGatedAttempts(product, expanded, ctx);
  const [openRow, setOpenRow] = useState<string | null>(null);

  return (
    <section className={`mod${expanded ? '' : ' collapsed'}`} id="m-gated" style={{ gridColumn: 'span 12' }}>
      <header>
        <span className="t">BLOCKED ATTEMPTS</span>
        <Badge variant="neut" className="num">
          {attempts.length}
        </Badge>
        {ctx.mode === 'RANGE' && (
          <span className="gat-range low num">
            {dayLabel(ctx.start)} → {dayLabel(ctx.end)}
          </span>
        )}
        <span className="sp" />
        <button
          type="button"
          className="mbtn"
          title={expanded ? 'Collapse' : 'Expand'}
          aria-expanded={expanded}
          onClick={() => setExpanded((v) => !v)}
        >
          {expanded ? <Minus size={13} strokeWidth={1.6} /> : <Plus size={13} strokeWidth={1.6} />}
        </button>
      </header>
      {expanded && (
        <div className="body">
          {status === 'error' ? (
            // Distinct from empty: a dropped/rejected request must NOT read as "not enabled".
            <EmptyState
              title="blocked-attempts query failed"
              description="the server dropped or rejected the request — reconnect to retry"
            />
          ) : status === 'idle' || status === 'loading' ? (
            <EmptyState title="loading blocked attempts…" description="hydrating the newest gated attempts" />
          ) : attempts.length === 0 ? (
            <EmptyState
              title="no gated attempts"
              description="emission enforcement is not active yet (Plan 1 ships in shadow)"
            />
          ) : (
            <>
              {truncated && (
                <div className="gat-trunc low num">
                  showing the newest {attempts.length} — older gated attempts truncated
                </div>
              )}
              <div className="gat-list">
                {attempts.map((a) => {
                  const key = attemptKey(a);
                  return (
                    <GatedRow
                      key={key}
                      attempt={a}
                      open={openRow === key}
                      onToggle={() => setOpenRow(openRow === key ? null : key)}
                    />
                  );
                })}
              </div>
            </>
          )}
        </div>
      )}
    </section>
  );
}
