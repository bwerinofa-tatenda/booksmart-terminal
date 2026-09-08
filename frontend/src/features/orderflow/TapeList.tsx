/**
 * TapeList (§5 P6) — the virtualized event tape (@tanstack/react-virtual, 28px
 * rows, newest-top). Only the visible window of rows is in the DOM, so 5k rows
 * scroll smoothly. Columns: TIME, EVENT, SIDE, PRICE, SIZE, DETAIL, then Locate
 * (crosshair → `/{product}/chart?t=<ts>`). LARGE_TRADE rows ≥ 3× threshold render
 * bold.
 *
 * The header sits OUTSIDE the scroll region, so it stays put while rows scroll and
 * still names the columns when the tape is empty. It shares one grid template with
 * `.tp-row` (orderflow.css) rather than matching widths, so the two cannot drift.
 */

import { useRef } from 'react';
import { useVirtualizer } from '@tanstack/react-virtual';
import { Crosshair } from 'lucide-react';
import { Badge } from '../../components/Badge';
import { EmptyState } from '../../components/EmptyState';
import { fmtPrice, fmtTs } from '../../products/format';
import type { TapeEvent } from './tapeEvent';

const ROW_H = 28;

function SizeCell({ size }: { size: number | null }) {
  return (
    <span className="tp-size num" role="cell">
      {size === null ? '—' : Math.round(size).toLocaleString('en-US')}
    </span>
  );
}

export interface TapeListProps {
  events: readonly TapeEvent[];
  decimals: number;
  onLocate: (tsEpoch: number) => void;
}

export function TapeList({ events, decimals, onLocate }: TapeListProps) {
  const scrollRef = useRef<HTMLDivElement>(null);
  // eslint-disable-next-line react-hooks/incompatible-library -- @tanstack/react-virtual is the pinned virtualization lib (§5 P6); the compiler safely skips memoizing this hook.
  const virtualizer = useVirtualizer({
    count: events.length,
    getScrollElement: () => scrollRef.current,
    estimateSize: () => ROW_H,
    overscan: 12,
  });

  // Keep ONE stable scroll container across empty↔non-empty so the virtualizer
  // never re-observes a swapped element (react-virtual would lose its measurement).
  return (
    <div className="tp-table" role="table" aria-label="Order flow events">
      <div className="tp-head" role="row">
        <span role="columnheader">TIME</span>
        <span role="columnheader">EVENT</span>
        <span role="columnheader">SIDE</span>
        <span className="tp-r" role="columnheader">
          PRICE
        </span>
        <span className="tp-r" role="columnheader">
          SIZE
        </span>
        <span role="columnheader">DETAIL</span>
        {/* reserves the Locate track so header and row keep the same column count */}
        <span aria-hidden="true" />
      </div>
      <div className="tp-list" ref={scrollRef} data-testid="tape-scroll" role="presentation">
        {events.length === 0 ? (
          <EmptyState title="no events" description="Live events appear here as they fire." />
        ) : (
          <div className="tp-rows" role="rowgroup" style={{ height: `${virtualizer.getTotalSize()}px` }}>
            {virtualizer.getVirtualItems().map((vi) => {
              const ev = events[vi.index];
              return (
                <div
                  key={ev.id}
                  className={`tp-row${ev.bold ? ' tp-bold' : ''}`}
                  role="row"
                  style={{ height: `${ROW_H}px`, transform: `translateY(${vi.start}px)` }}
                >
                  <span className="tp-ts num" role="cell">
                    {fmtTs(ev.ts)}
                  </span>
                  <Badge variant={ev.badgeVariant} className="tp-badge" title={ev.badgeLabel} role="cell">
                    {ev.badgeLabel}
                  </Badge>
                  <span className="tp-side" role="cell">
                    {ev.side ?? '—'}
                  </span>
                  <span className="tp-px num" role="cell">
                    {ev.px === null ? '—' : fmtPrice(ev.px, decimals)}
                  </span>
                  <SizeCell size={ev.size} />
                  <span className="tp-detail" role="cell" title={ev.detail}>
                    {ev.detail}
                  </span>
                  <button
                    type="button"
                    className="tp-locate"
                    title="Locate on chart"
                    aria-label="Locate on chart"
                    onClick={() => {
                      onLocate(ev.ts);
                    }}
                  >
                    <Crosshair size={13} strokeWidth={1.6} />
                  </button>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
