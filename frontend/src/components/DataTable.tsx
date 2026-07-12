import type { ReactNode } from 'react';
import './DataTable.css';

export interface DataTableColumn {
  key: string;
  label: string;
  /** Overrides the default alignment (first column left, the rest right). */
  align?: 'left' | 'right';
}

export interface DataTableProps {
  columns: readonly DataTableColumn[];
  rows: readonly Record<string, ReactNode>[];
  /** Stable row key; falls back to the row index. */
  rowKey?: (row: Record<string, ReactNode>, index: number) => string;
}

function alignClass(col: DataTableColumn): string | undefined {
  if (col.align === 'left') return 'ta-l';
  if (col.align === 'right') return 'ta-r';
  return undefined;
}

/** Data table (§3.3): numeric columns right-aligned, first column left, hover rows. */
export function DataTable({ columns, rows, rowKey }: DataTableProps) {
  return (
    <table className="dtable">
      <thead>
        <tr>
          {columns.map((c) => (
            <th key={c.key} className={alignClass(c)}>
              {c.label}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {rows.map((r, i) => (
          <tr key={rowKey ? rowKey(r, i) : i}>
            {columns.map((c) => (
              <td key={c.key} className={alignClass(c)}>
                {r[c.key]}
              </td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
}
