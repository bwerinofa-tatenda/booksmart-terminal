import { useContext, useState } from 'react';
import { differenceInCalendarDays, endOfDay, isValid, parseISO, startOfDay, subDays } from 'date-fns';
import { ProductContext } from '../products/productContext';
import { presetRange } from '../products/tradingCalendar';
import { Chip } from './Chip';
import { Seg, type SegOption } from './Seg';
import './RangePicker.css';

export type TimeContext = { mode: 'LIVE' } | { mode: 'RANGE'; start: Date; end: Date };

// `days` is the CALENDAR span the retention bound is judged against; the range
// itself is `tradingDays` sessions back, weekends and holidays skipped.
const PRESETS = [
  { label: '1D', days: 1, tradingDays: 1 },
  { label: '3D', days: 3, tradingDays: 3 },
  { label: '1W', days: 7, tradingDays: 5 },
  { label: '1M', days: 30, tradingDays: 21 },
  { label: '3M', days: 90, tradingDays: 63 },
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
 *  Presets beyond the domain's retention are disabled, and the bound is shown.
 *  A preset spans TRADING days off the product's HELLO calendar; with no
 *  calendar on the context they are disabled rather than counting weekends. */
export function RangePicker({ value, onChange, maxDays = null }: RangePickerProps) {
  const ctx = useContext(ProductContext);
  const cal = ctx ? (ctx.facts[ctx.active]?.market_hours ?? null) : null;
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
        disabled: beyond || cal === null,
        title: beyond
          ? `beyond retention (${maxDays}d)`
          : cal === null
            ? 'market calendar not loaded'
            : undefined,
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
    if (!p || cal === null) return;
    const { start: from, end } = presetRange(cal, p.tradingDays, Date.now());
    // A preset can overrun the honest retention bound this component prints:
    // 1M is 21 sessions, which is 32 calendar days against a 30-day store.
    const start =
      maxDays !== null && differenceInCalendarDays(end, from) > maxDays
        ? subDays(end, maxDays)
        : from;
    setPreset(p.label);
    onChange({ mode: 'RANGE', start, end });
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
