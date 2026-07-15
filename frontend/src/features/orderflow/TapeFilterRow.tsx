/**
 * TapeFilterRow (§5 P6) — the single sticky filter row: six type multi-chips ·
 * side Seg (ALL/BUY/SELL) · MIN SIZE numeric. `severity` is dropped (no event
 * carries it). The RangePicker for the whole page rides in the `right` slot.
 */

import type { ReactNode } from 'react';
import { Chip } from '../../components/Chip';
import { Seg, type SegOption } from '../../components/Seg';
import { TAPE_KINDS, TAPE_KIND_LABEL, type TapeKind } from './tapeEvent';
import type { SideFilter, TapeFilter } from './tapeFilter';

const SIDE_OPTIONS: readonly SegOption<SideFilter>[] = [
  { value: 'ALL', label: 'ALL' },
  { value: 'BUY', label: 'BUY' },
  { value: 'SELL', label: 'SELL' },
];

export interface TapeFilterRowProps {
  filter: TapeFilter;
  onToggleKind: (kind: TapeKind) => void;
  onSetSide: (side: SideFilter) => void;
  onSetMinSize: (minSize: number) => void;
  right?: ReactNode;
}

export function TapeFilterRow({ filter, onToggleKind, onSetSide, onSetMinSize, right }: TapeFilterRowProps) {
  return (
    <div className="tp-filter">
      <div className="tp-types">
        {TAPE_KINDS.map((k) => (
          <Chip
            key={k}
            className={`tp-chip ${filter.kinds.has(k) ? 'on' : 'off'}`}
            onClick={() => {
              onToggleKind(k);
            }}
          >
            {TAPE_KIND_LABEL[k]}
          </Chip>
        ))}
      </div>
      <Seg ariaLabel="Side" options={SIDE_OPTIONS} value={filter.side} onChange={onSetSide} />
      <label className="tp-minsize">
        <span className="low">MIN SIZE</span>
        <input
          type="number"
          className="num"
          min={0}
          value={filter.minSize === 0 ? '' : filter.minSize}
          placeholder="0"
          aria-label="Minimum size"
          onChange={(e) => {
            const v = Number(e.target.value);
            onSetMinSize(Number.isFinite(v) && v > 0 ? v : 0);
          }}
        />
      </label>
      {right !== undefined && <div className="tp-filter-right">{right}</div>}
    </div>
  );
}
