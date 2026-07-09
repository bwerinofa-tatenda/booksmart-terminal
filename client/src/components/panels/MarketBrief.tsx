import { useEffect, useRef, useState } from 'react';
import { ChevronDown, ChevronUp } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import { useDataSource } from '@/contexts/DataSourceContext';
import { EventType } from '@/services/data-source/DataSource';
import type { MarketBrief as MarketBriefData } from '@/types/events';

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

function formatTimestamp(iso: string): string {
  const d = new Date(iso);
  return d.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit', hour12: false });
}

// ---------------------------------------------------------------------------
// MarketBrief
// ---------------------------------------------------------------------------

export default function MarketBrief() {
  const dataSource = useDataSource();

  const [brief, setBrief] = useState<MarketBriefData | null>(null);
  const [collapsed, setCollapsed] = useState(false);
  const [expanded, setExpanded] = useState(false);
  const [fade, setFade] = useState(true);

  const fadeTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const hasReceived = useRef(false);

  useEffect(() => {
    const unsub = dataSource.subscribe<MarketBriefData>(
      EventType.MARKET_BRIEF,
      (event) => {
        if (!hasReceived.current) {
          hasReceived.current = true;
          setBrief(event);
          setFade(true);
          return;
        }
        // Fade out old content, swap, fade in
        setFade(false);
        if (fadeTimer.current) clearTimeout(fadeTimer.current);
        fadeTimer.current = setTimeout(() => {
          setBrief(event);
          setFade(true);
        }, 200);
      },
    );
    return () => {
      unsub();
      if (fadeTimer.current) clearTimeout(fadeTimer.current);
    };
  }, [dataSource]);

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        background: 'var(--bg-secondary)',
        borderRadius: 0,
        width: '100%',
      }}
    >
      {/* Panel header */}
      <div
        className="panel-header"
        style={{ padding: '8px 12px', flexShrink: 0 }}
      >
        <span
          style={{
            fontSize: 14,
            fontWeight: 700,
            color: 'var(--text-primary)',
          }}
        >
          Market Brief
        </span>

        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          {brief && (
            <span
              className="font-mono"
              style={{
                fontSize: 12,
                color: 'var(--text-secondary)',
              }}
            >
              {formatTimestamp(brief.timestamp)}
            </span>
          )}
          <button
            onClick={() => setCollapsed((v) => !v)}
            style={{
              background: 'none',
              border: 'none',
              cursor: 'pointer',
              color: 'var(--text-secondary)',
              padding: 2,
              lineHeight: 0,
              transition: 'color 150ms ease-out',
            }}
            aria-label={collapsed ? 'Expand panel' : 'Collapse panel'}
          >
            {collapsed ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
          </button>
        </div>
      </div>

      {/* Panel body */}
      {!collapsed && (
        <div style={{ padding: '4px 12px 12px' }}>
          {!brief && (
            <span style={{ fontSize: 12, color: 'var(--text-tertiary)' }}>
              No brief yet
            </span>
          )}

          {brief && (
            <>
              {/* Markdown content with fade + optional line clamp */}
              <div
                style={{
                  opacity: fade ? 1 : 0,
                  transition: 'opacity 200ms ease-out',
                  overflowWrap: 'break-word',
                  wordBreak: 'break-word',
                  ...(expanded
                    ? {}
                    : {
                        display: '-webkit-box',
                        WebkitLineClamp: 3,
                        WebkitBoxOrient: 'vertical' as const,
                        overflow: 'hidden',
                      }),
                }}
              >
                <ReactMarkdown
                  components={{
                    h1: ({ children }) => (
                      <h1
                        style={{
                          fontSize: 13,
                          fontWeight: 600,
                          color: 'var(--text-primary)',
                          margin: '0 0 6px',
                        }}
                      >
                        {children}
                      </h1>
                    ),
                    h2: ({ children }) => (
                      <h2
                        style={{
                          fontSize: 13,
                          fontWeight: 600,
                          color: 'var(--text-primary)',
                          margin: '0 0 6px',
                        }}
                      >
                        {children}
                      </h2>
                    ),
                    h3: ({ children }) => (
                      <h3
                        style={{
                          fontSize: 13,
                          fontWeight: 600,
                          color: 'var(--text-primary)',
                          margin: '0 0 6px',
                        }}
                      >
                        {children}
                      </h3>
                    ),
                    p: ({ children }) => (
                      <p
                        style={{
                          fontSize: 13,
                          color: 'var(--text-primary)',
                          margin: '0 0 6px',
                          lineHeight: 1.5,
                        }}
                      >
                        {children}
                      </p>
                    ),
                    strong: ({ children }) => (
                      <strong
                        style={{
                          color: 'var(--text-primary)',
                          fontWeight: 700,
                        }}
                      >
                        {children}
                      </strong>
                    ),
                    code: ({ children }) => (
                      <code
                        className="font-mono"
                        style={{
                          fontSize: 12,
                          padding: '1px 4px',
                          borderRadius: 3,
                          backgroundColor: 'var(--bg-elevated)',
                        }}
                      >
                        {children}
                      </code>
                    ),
                    ul: ({ children }) => (
                      <div
                        style={{
                          margin: 0,
                          padding: 0,
                          listStyle: 'none',
                          display: 'flex',
                          flexDirection: 'column',
                          gap: 2,
                        }}
                      >
                        {children}
                      </div>
                    ),
                    li: ({ children }) => (
                      <div
                        style={{
                          fontSize: 13,
                          color: 'var(--text-primary)',
                          lineHeight: 1.5,
                          margin: 0,
                        }}
                      >
                        {children}
                      </div>
                    ),
                    pre: ({ children }) => (
                      <pre
                        style={{
                          whiteSpace: 'pre-wrap',
                          wordWrap: 'break-word',
                          overflowWrap: 'break-word',
                          margin: '0 0 6px',
                          fontSize: 13,
                          lineHeight: 1.5,
                          color: 'var(--text-primary)',
                          background: 'none',
                          padding: 0,
                        }}
                      >
                        {children}
                      </pre>
                    ),
                  }}
                >
                  {brief.content}
                </ReactMarkdown>
              </div>

              {/* Show more / Show less toggle */}
              <button
                onClick={() => setExpanded((v) => !v)}
                style={{
                  background: 'none',
                  border: 'none',
                  cursor: 'pointer',
                  color: 'var(--accent-primary)',
                  fontSize: 12,
                  padding: 0,
                  marginTop: 4,
                  userSelect: 'none',
                }}
              >
                {expanded ? '▾ Show less' : '▸ Show more'}
              </button>
            </>
          )}
        </div>
      )}
    </div>
  );
}
