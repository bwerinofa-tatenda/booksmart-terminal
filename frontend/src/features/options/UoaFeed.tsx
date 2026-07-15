/**
 * UOA feed body (§5 P8) — shared by UoaFeedModule (live) + /options/uoa (ranged).
 *
 * Row (pin): ts · severity Badge (verbatim) · "{strike_display} {option_type} {dte}d" ·
 * signal_type · "{volume}/{open_interest} ({volume_oi_ratio}×)" · premium compact ·
 * bias Badge. Filter chips: severity (OBSERVED values), dte 0/≤1/≤7/>7, moneyness
 * (OBSERVED values) — the chip set is derived from the rows, not hardcoded. An active
 * facet is highlighted; an empty facet imposes no filter. Rows are already source-local
 * deduped by the caller (live `event_id` / history-derived id — cross-source dedup is
 * P8-0-deferred, FLAGGED).
 */

import { useMemo, useState } from 'react';
import { Badge } from '../../components/Badge';
import { Chip } from '../../components/Chip';
import { EmptyState } from '../../components/EmptyState';
import { fmtCompact, fmtTs } from '../../products/format';
import {
  DTE_BUCKETS,
  dirVariant,
  fmtPremium,
  observedValues,
  uoaMatchesFilters,
  type DteBucket,
  type UoaRow,
} from './optionsLogic';

const EMDASH = '—';

function toggle<T>(set: ReadonlySet<T>, v: T): Set<T> {
  const next = new Set(set);
  if (next.has(v)) next.delete(v);
  else next.add(v);
  return next;
}

function UoaRowView({ row }: { row: UoaRow }) {
  const ratio = row.volumeOiRatio === null ? EMDASH : `${row.volumeOiRatio.toFixed(1)}×`;
  return (
    <div className="uoa-row">
      <span className="uoa-ts num">{fmtTs(row.ts)}</span>
      <Badge variant="neut" className={`sev sev-${row.severity.toLowerCase()}`}>
        {row.severity}
      </Badge>
      <span className="uoa-contract num">
        {row.strikeDisplay} {row.optionType} {row.dte === null ? EMDASH : `${row.dte}d`}
      </span>
      <span className="uoa-sig">{row.signalType}</span>
      <span className="uoa-vol num">
        {fmtCompact(row.volume)}/{fmtCompact(row.openInterest)} ({ratio})
      </span>
      <span className="uoa-prem num">{fmtPremium(row.premium)}</span>
      <span className="uoa-bias">
        <Badge variant={dirVariant(row.bias)}>{row.bias}</Badge>
      </span>
    </div>
  );
}

export function UoaFeed({ rows, emptyTitle }: { rows: readonly UoaRow[]; emptyTitle: string }) {
  const [sev, setSev] = useState<ReadonlySet<string>>(new Set());
  const [dte, setDte] = useState<ReadonlySet<DteBucket>>(new Set());
  const [money, setMoney] = useState<ReadonlySet<string>>(new Set());

  const severities = useMemo(() => observedValues(rows, (r) => r.severity), [rows]);
  const moneyness = useMemo(() => observedValues(rows, (r) => r.moneyness), [rows]);

  const filtered = useMemo(
    () => rows.filter((r) => uoaMatchesFilters(r, { severity: sev, dte, moneyness: money })),
    [rows, sev, dte, money],
  );

  return (
    <div className="uoa-feed">
      <div className="uoa-filters">
        <span className="uoa-flab">SEV</span>
        {severities.map((s) => (
          <Chip
            key={s}
            className={sev.has(s) ? 'active' : undefined}
            onClick={() => setSev((prev) => toggle(prev, s))}
          >
            {s}
          </Chip>
        ))}
        <span className="uoa-flab">DTE</span>
        {DTE_BUCKETS.map((b) => (
          <Chip
            key={b}
            className={dte.has(b) ? 'active' : undefined}
            onClick={() => setDte((prev) => toggle(prev, b))}
          >
            {b}
          </Chip>
        ))}
        <span className="uoa-flab">MNY</span>
        {moneyness.map((m) => (
          <Chip
            key={m}
            className={money.has(m) ? 'active' : undefined}
            onClick={() => setMoney((prev) => toggle(prev, m))}
          >
            {m}
          </Chip>
        ))}
      </div>
      <div className="uoa-rows">
        {filtered.length === 0 ? (
          <EmptyState title={emptyTitle} />
        ) : (
          filtered.map((r) => <UoaRowView key={r.id} row={r} />)
        )}
      </div>
    </div>
  );
}
