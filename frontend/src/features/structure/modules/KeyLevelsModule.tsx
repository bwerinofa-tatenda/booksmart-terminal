/**
 * KeyLevelsModule (#m-levels, span 7) — the current key-level set as a DataTable.
 * Columns: PRICE / ROLE / EVENT / REST VOL / PERSIST / DIST / WIDTH / AGE / BLK / NAKED
 * (P7 pin). Sorting is EXTERNAL (a Seg + direction toggle above the table) — the P0
 * DataTable headers are noninteractive. NO row action (levels are permanently on the
 * chart overlay; time-locate is meaningless for a price). NO detail route.
 */

import { useState } from 'react';
import { Badge } from '../../../components/Badge';
import { Chip } from '../../../components/Chip';
import { DataTable, type DataTableColumn } from '../../../components/DataTable';
import { EmptyState } from '../../../components/EmptyState';
import { ModuleCard } from '../../../components/ModuleCard';
import { Seg } from '../../../components/Seg';
import { fmtCompact, fmtPrice } from '../../../products/format';
import {
  KEY_LEVEL_SORT_FIELDS,
  fmtAge,
  keyLevelsSummary,
  roleBadge,
  sortKeyLevels,
  type KeyLevelRow,
  type KeyLevelSortField,
} from '../keyLevels';
import type { HydrateStatus } from '../useStructureHistory';

const COLUMNS: readonly DataTableColumn[] = [
  { key: 'price', label: 'PRICE' },
  { key: 'role', label: 'ROLE', align: 'left' },
  { key: 'event', label: 'EVENT', align: 'left' },
  { key: 'restVol', label: 'REST VOL' },
  { key: 'persist', label: 'PERSIST' },
  { key: 'dist', label: 'DIST' },
  { key: 'width', label: 'WIDTH' },
  { key: 'age', label: 'AGE' },
  { key: 'blk', label: 'BLK' },
  { key: 'naked', label: 'NAKED' },
];

const SORT_OPTIONS = KEY_LEVEL_SORT_FIELDS.map((f) => ({ value: f.value, label: f.label }));

function persistCell(pct: number | null): string {
  return pct === null ? '—' : `${Math.round(pct * 100)}%`;
}

export function KeyLevelsModule({
  rows,
  status,
  nowMs,
  decimals,
}: {
  rows: readonly KeyLevelRow[];
  status: HydrateStatus;
  nowMs: number;
  decimals: number;
}) {
  const [field, setField] = useState<KeyLevelSortField>('distTicks');
  const [dir, setDir] = useState<'asc' | 'desc'>('asc');

  const sorted = sortKeyLevels(rows, field, dir);
  const tableRows = sorted.map((r) => ({
    price: fmtPrice(r.price, decimals),
    role: (
      <Badge variant={roleBadge(r.role).variant} className={roleBadge(r.role).cls}>
        {r.role}
      </Badge>
    ),
    event: r.event,
    restVol: fmtCompact(r.restVol),
    persist: persistCell(r.persistPct),
    dist: r.distTicks ?? '—',
    width: r.widthTicks ?? '—',
    age: fmtAge(r.ts, nowMs),
    blk: r.blk ? <span className="yes">✓</span> : '',
    naked: r.naked ? <span className="yes">✓</span> : '',
  }));

  return (
    <ModuleCard
      title="KEY LEVELS"
      moduleId="levels"
      span={7}
      badge={<Badge variant="neut" className="num">{rows.length}</Badge>}
      summary={rows.length > 0 ? keyLevelsSummary(rows, decimals) : undefined}
    >
      <div className="kl-sort">
        <span className="low">SORT</span>
        <Seg ariaLabel="Sort key levels by" options={SORT_OPTIONS} value={field} onChange={setField} />
        <Chip onClick={() => setDir((d) => (d === 'asc' ? 'desc' : 'asc'))} title="Toggle sort direction">
          {dir === 'asc' ? '↑ ASC' : '↓ DESC'}
        </Chip>
      </div>
      {status === 'error' ? (
        <EmptyState title="level history unavailable" description="the server dropped or rejected the request" />
      ) : rows.length === 0 ? (
        <EmptyState title="no key levels yet" description={status === 'loading' ? 'loading…' : 'no persisted levels in range'} />
      ) : (
        <div className="kl-table">
          <DataTable columns={COLUMNS} rows={tableRows} />
        </div>
      )}
    </ModuleCard>
  );
}
