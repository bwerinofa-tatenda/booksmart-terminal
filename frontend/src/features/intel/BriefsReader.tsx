/**
 * BriefsReader (#m-briefs, span 12) — a 240px list pane + a reader pane. The list is
 * `get_history market_briefs` summaries (newest-first) with a live MARKET_BRIEF
 * prepend + auto-select; the reader lazy-loads content via `get_brief` and renders
 * `parseBrief` section cards, falling back to raw react-markdown when no canonical
 * headers match. parseBrief NEVER throws.
 */

import { useMemo } from 'react';
import Markdown from 'react-markdown';
import { Badge } from '../../components/Badge';
import { EmptyState } from '../../components/EmptyState';
import { ModuleCard } from '../../components/ModuleCard';
import { ageLabel } from './format';
import { parseBrief } from './parseBrief';
import type { BriefsState, BriefSummary } from './useBriefs';

function BriefListItem({
  brief,
  selected,
  nowMs,
  onSelect,
}: {
  brief: BriefSummary;
  selected: boolean;
  nowMs: number;
  onSelect: (id: string) => void;
}) {
  return (
    <button
      type="button"
      className={`br-item${selected ? ' sel' : ''}`}
      onClick={() => onSelect(brief.id)}
    >
      <span className="br-type num">{brief.briefType.toUpperCase()}</span>
      <span className="br-kz">{brief.killzone || '—'}</span>
      <span className="sp" />
      <span className="br-age num">{ageLabel(brief.createdAt, nowMs)}</span>
    </button>
  );
}

function Reader({ content, status }: { content: string | null; status: BriefsState['contentStatus'] }) {
  const parsed = useMemo(() => parseBrief(content), [content]);

  if (status === 'loading') return <div className="br-note">loading brief…</div>;
  if (status === 'error') return <div className="br-note">could not load this brief.</div>;
  if (content === null || content.trim() === '') {
    return <EmptyState title="no brief content" description="select a brief from the list" />;
  }

  // Structured section cards when the canonical headers matched; else raw markdown.
  if (parsed.sections.length > 0) {
    return (
      <div className="br-reader">
        {(parsed.confidence !== null || parsed.probability !== null) && (
          <div className="br-conf">
            {parsed.confidence !== null && (
              <Badge variant="neut" className="num">
                CONVICTION {parsed.confidence}
              </Badge>
            )}
            {parsed.probability !== null && (
              <Badge variant="neut" className="num">
                P {parsed.probability}
              </Badge>
            )}
          </div>
        )}
        {parsed.sections.map((s) => (
          <section key={s.title} className="br-section">
            <h4>{s.title}</h4>
            <div className="md">
              <Markdown>{s.body}</Markdown>
            </div>
          </section>
        ))}
      </div>
    );
  }

  return (
    <div className="br-reader">
      <div className="md">
        <Markdown>{parsed.narrative}</Markdown>
      </div>
    </div>
  );
}

export function BriefsReader({ briefs, nowMs }: { briefs: BriefsState; nowMs: number }) {
  return (
    <ModuleCard
      title="BRIEFS"
      moduleId="briefs"
      span={12}
      badge={<Badge variant="neut" className="num">{briefs.list.length}</Badge>}
    >
      {briefs.list.length === 0 ? (
        <EmptyState title="no briefs yet" description="waiting for the first market brief" />
      ) : (
        <div className="br-split">
          <div className="br-list">
            {briefs.list.map((b) => (
              <BriefListItem
                key={b.id}
                brief={b}
                selected={b.id === briefs.selectedId}
                nowMs={nowMs}
                onSelect={briefs.select}
              />
            ))}
          </div>
          <div className="br-pane">
            <Reader content={briefs.content} status={briefs.contentStatus} />
          </div>
        </div>
      )}
    </ModuleCard>
  );
}
