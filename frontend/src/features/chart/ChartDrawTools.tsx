/**
 * Drawing-tool toolbar segment (docs/chart-drawing-tools-spec.md §0/§5) — the three
 * tools plus a clear-all for the current product.
 *
 * The armed tool lives in `chartTools`, which has no `persist` on purpose (§5): it
 * is transient, and it disarms itself after one placement. Clicking the armed tool
 * again disarms it, so the segment is also the way OUT of a tool (Escape is the
 * other).
 *
 * `CLEAR` names its own blast radius and disables at zero. There is no undo in v1
 * (§0), so a button that silently wipes a product's hand-drawn levels on one
 * misclick would be the same mistake §4 refused when it made the cap refuse rather
 * than evict.
 */

import { Minus, Slash } from 'lucide-react';
import { Seg, type SegOption } from '../../components/Seg';
import type { ProductId } from '../../products/registry';
import { useChartToolsStore } from '../../store/chartTools';
import { useDrawingsStore, type DrawingKind } from '../../store/drawings';
import './chart.css';

const TOOL_OPTIONS: readonly SegOption<DrawingKind>[] = [
  { value: 'hline', label: <Minus size={12} strokeWidth={1.6} />, title: 'Horizontal line' },
  {
    value: 'vline',
    label: <Minus size={12} strokeWidth={1.6} style={{ transform: 'rotate(90deg)' }} />,
    title: 'Vertical line',
  },
  { value: 'trend', label: <Slash size={12} strokeWidth={1.6} />, title: 'Trend line' },
];

export function ChartDrawTools({ product }: { product: ProductId }) {
  const tool = useChartToolsStore((s) => s.tool);
  const setTool = useChartToolsStore((s) => s.setTool);
  // The COUNT, never the list: a drag rewrites anchors and leaves the length alone,
  // so the toolbar cannot re-render at frame rate behind a moving line.
  const count = useDrawingsStore((s) => (s.byProduct[product] ?? []).length);
  const clear = useDrawingsStore((s) => s.clear);

  return (
    <>
      <Seg
        className="tf"
        ariaLabel="Drawing tool"
        options={TOOL_OPTIONS}
        value={tool}
        onChange={(v) => {
          setTool(tool === v ? null : v);
        }}
      />
      <div className="seg tf" role="group" aria-label="Drawings">
        <button
          type="button"
          disabled={count === 0}
          title={
            count === 0
              ? 'No drawings on this product'
              : `Delete all ${count} drawings on this product`
          }
          onClick={() => {
            clear(product);
          }}
        >
          {count === 0 ? 'CLEAR' : `CLEAR ${count}`}
        </button>
      </div>
    </>
  );
}
