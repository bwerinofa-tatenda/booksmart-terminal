/**
 * UOA bias split (§5 P8, operator 2026-07-26 item 9c) — a 3-segment bar in the UOA
 * module header: what share of the last N prints read bullish / bearish / neutral.
 *
 * It reads the RAW feed, not the filtered one. The chips filter on severity, dte and
 * moneyness — never on bias — so a header analytic that followed them would answer a
 * different question on every click while claiming to describe "the last 100 events".
 * The label names its own window (`LAST 100`, or the real count while the feed is
 * shallower), so it can never be misread as describing the rows under it.
 *
 * Zero rows renders nothing at all rather than an empty bar: a 0/0/0 split is not a
 * reading of the market, it is the absence of one.
 */

import { biasSplit, type UoaRow } from './optionsLogic';

/** "the last 100 events" — the operator's window, verbatim. */
export const BIAS_WINDOW = 100;

export function UoaBiasSplit({ rows }: { rows: readonly UoaRow[] }) {
  const s = biasSplit(rows, BIAS_WINDOW);
  if (s.n === 0) return null;

  const seg = (n: number) => ({ flexGrow: n, display: n === 0 ? 'none' : undefined });
  return (
    <span className="uoa-split" title={`bullish ${s.bull} · bearish ${s.bear} · neutral ${s.neut} of the last ${s.n}`}>
      <span className="uoa-split-lab num">LAST {s.n}</span>
      <span className="uoa-split-bar">
        <span className="seg bull" style={seg(s.bull)} />
        <span className="seg bear" style={seg(s.bear)} />
        <span className="seg neut" style={seg(s.neut)} />
      </span>
      <span className="uoa-split-n num">
        <span className="bull">{s.bull}</span>
        <span className="sep">/</span>
        <span className="bear">{s.bear}</span>
        <span className="sep">/</span>
        <span className="neut">{s.neut}</span>
      </span>
    </span>
  );
}
