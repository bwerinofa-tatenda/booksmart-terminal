import type { ReactNode } from 'react';
import { Link, useParams } from 'react-router';
import { Maximize2, Minus, Plus } from 'lucide-react';
import { useCollapseStore } from '../store/collapse';
import './ModuleCard.css';

export interface ModuleCardProps {
  title: string;
  /** Stable module id — collapse persists keyed `{product}.{section}.{moduleId}` (D2). */
  moduleId: string;
  badge?: ReactNode;
  /** Compact one-line essence shown in the header ONLY when collapsed, so a
   *  truncated data module conveys its gist instead of a blank strip (operator
   *  2026-07-21). Absent → the collapsed card is just title/badge. */
  summary?: ReactNode;
  /** Detail route; when present the expand button navigates there (D2 zoom level 3). */
  detailTo?: string;
  /** 12-col grid span (mockup uses 5/7/12); defaults to the CSS base span 6. */
  span?: number;
  children: ReactNode;
}

/** Dashboard module card (§3.3): header with title/badge/collapse/expand. */
export function ModuleCard({ title, moduleId, badge, summary, detailTo, span, children }: ModuleCardProps) {
  const params = useParams();
  const key = `${params.product ?? 'dev'}.${params.section ?? 'dev'}.${moduleId}`;
  const collapsed = useCollapseStore((s) => Boolean(s.collapsed[key]));
  const toggle = useCollapseStore((s) => s.toggle);

  return (
    <section
      className={`mod${collapsed ? ' collapsed' : ''}`}
      id={`m-${moduleId}`}
      style={span !== undefined ? { gridColumn: `span ${span}` } : undefined}
    >
      <header>
        <span className="t">{title}</span>
        {badge}
        <span className="sp" />
        {collapsed && summary !== undefined && <span className="mod-summary">{summary}</span>}
        <button
          type="button"
          className="mbtn"
          title={collapsed ? 'Expand' : 'Collapse'}
          aria-expanded={!collapsed}
          onClick={() => {
            toggle(key);
          }}
        >
          {collapsed ? <Plus size={13} strokeWidth={1.6} /> : <Minus size={13} strokeWidth={1.6} />}
        </button>
        {detailTo !== undefined && (
          <Link className="mbtn" to={detailTo} title="Expand to detail view">
            <Maximize2 size={13} strokeWidth={1.6} />
          </Link>
        )}
      </header>
      {!collapsed && <div className="body">{children}</div>}
    </section>
  );
}
