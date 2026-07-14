/**
 * DEV-only virtualization perf harness (§5 P6 gate). Mounts `TapeList` with 5000
 * synthetic rows at a fixed height so the headless gate can scroll it and assert
 * only a small window of rows is ever in the DOM (no console warnings). Excluded
 * from the production bundle (registered only under `import.meta.env.DEV`).
 */

import { Crosshair } from 'lucide-react';
import { TAPE_KINDS, TAPE_KIND_LABEL, type BadgeVariant, type TapeEvent } from './tapeEvent';
import { TapeList } from './TapeList';
import './orderflow.css';

const VARIANTS: BadgeVariant[] = ['bull', 'bear', 'neut'];

function synthEvents(count: number): TapeEvent[] {
  const now = Math.floor(Date.now() / 1000);
  return Array.from({ length: count }, (_, i) => {
    const kind = TAPE_KINDS[i % TAPE_KINDS.length];
    return {
      id: `perf-${i}`,
      kind,
      ts: now - i * 2, // newest-first
      px: 2650 + (i % 50) * 0.1,
      size: (i % 40) * 10,
      side: i % 2 ? 'BUY' : 'SELL',
      badgeLabel: TAPE_KIND_LABEL[kind],
      badgeVariant: VARIANTS[i % 3],
      fields: `synthetic row ${i} · lorem ipsum orderflow event detail string`,
      bold: i % 17 === 0,
      ftOrig: null,
      terminal: null,
    };
  });
}

const ROWS = synthEvents(5000);

export function TapePerfPage() {
  return (
    <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', background: 'var(--bg0)' }}>
      <div style={{ padding: '8px 16px', color: 'var(--ink-low)', fontSize: '11px' }}>
        <Crosshair size={12} /> tape-perf · {ROWS.length} rows
      </div>
      <TapeList events={ROWS} decimals={1} onLocate={() => undefined} />
    </div>
  );
}
