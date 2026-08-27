import { useState } from 'react';
import { differenceInCalendarDays, endOfDay, isValid, parseISO, startOfDay, subDays } from 'date-fns';
import { Chip } from './Chip';
import { Seg, type SegOption } from './Seg';
import './RangePicker.css';

export type TimeContext = { mode: 'LIVE' } | { mode: 'RANGE'; start: Date; end: Date };

const PRESETS = [
  { label: '1D', days: 1 },
  { label: '3D', days: 3 },
  { label: '1W', days: 7 },
  { label: '1M', days: 30 },
  { label: '3M', days: 90 },
] as const;

/** A `TimeContext` as the `since`/`before` epoch seconds `get_history` takes; both null in LIVE.
 *  Returned as primitives so a hook can depend on the bounds rather than on the context object,
 *  which is a fresh literal on every change. */
export function rangeBounds(ctx: TimeContext): { since: number | null; before: number | null } {
  if (ctx.mode === 'LIVE') return { since: null, before: null };
  return { since: Math.floor(ctx.start.getTime() / 1000), before: Math.floor(ctx.end.getTime() / 1000) };
}

export interface RangePickerProps {
  value: TimeContext;
  onChange: (value: TimeContext) => void;
  /** Honest retention bound in days (D13); null/undefined = unlimited. */
  maxDays?: number | null;
}

/** Time-context picker (D13): LIVE + presets 1D/3D/1W/1M/3M + custom range.
 *  Presets beyond the domain's retention are disabled, and the bound is shown. */
export function RangePicker({ value, onChange, maxDays = null }: RangePickerProps) {
  const [preset, setPreset] = useState<string | null>(null);
  const [startInput, setStartInput] = useState('');
  const [endInput, setEndInput] = useState('');
  const live = value.mode === 'LIVE';

  const options: SegOption<string>[] = [
    { value: 'LIVE', label: 'LIVE' },
    ...PRESETS.map((p) => {
      const beyond = maxDays !== null && p.days > maxDays;
      return {
        value: p.label,
        label: p.label,
        disabled: beyond,
        title: beyond ? `beyond retention (${maxDays}d)` : undefined,
      };
    }),
  ];

  const pick = (v: string) => {
    if (v === 'LIVE') {
      setPreset(null);
      onChange({ mode: 'LIVE' });
      return;
    }
    const p = PRESETS.find((x) => x.label === v);
    if (!p) return;
    const end = new Date();
    setPreset(p.label);
    onChange({ mode: 'RANGE', start: subDays(end, p.days), end });
  };

  const applyCustom = () => {
    const s = parseISO(startInput);
    const e = parseISO(endInput);
    if (!isValid(s) || !isValid(e)) return;
    let start = startOfDay(s);
    const end = endOfDay(e);
    if (start >= end) return;
    if (maxDays !== null && differenceInCalendarDays(end, start) > maxDays) {
      start = startOfDay(subDays(end, maxDays));
    }
    setPreset(null);
    onChange({ mode: 'RANGE', start, end });
  };

  return (
    <div className="rangepicker">
      <Seg
        ariaLabel="Time range"
        options={options}
        value={live ? 'LIVE' : preset}
        onChange={pick}
      />
      <input
        type="date"
        className="num"
        aria-label="Range start"
        value={startInput}
        onChange={(e) => {
          setStartInput(e.target.value);
        }}
      />
      <span className="low">→</span>
      <input
        type="date"
        className="num"
        aria-label="Range end"
        value={endInput}
        onChange={(e) => {
          setEndInput(e.target.value);
        }}
      />
      <Chip onClick={applyCustom}>APPLY</Chip>
      {maxDays !== null && <span className="rp-note num">max {maxDays}d retained</span>}
    </div>
  );
}
