import { useCallback, useEffect, useRef, useState } from 'react';
import { ChevronDown, ChevronUp } from 'lucide-react';
import { useDataSource } from '@/contexts/DataSourceContext';
import { EventType } from '@/services/data-source/DataSource';
import { useStore, type UOAFilter, type UOADteFilter } from '@/store';
import type { UOAEvent, UOASeverity, UOABias } from '@/types/events';

// ---------------------------------------------------------------------------
// Constants
// ---------------------------------------------------------------------------

const ROW_HEIGHT = 32;
const HIGHLIGHT_DURATION_MS = 1000;
const FILTERS: UOAFilter[] = ['ALL', 'CALLS', 'PUTS'];
const DTE_FILTERS: UOADteFilter[] = ['ALL', '1DTE', '2DTE', '3DTE'];

// DTE filter semantics: ≤N days. 0DTE is included in every non-ALL bucket.
function eventPassesDteFilter(event: UOAEvent, filter: UOADteFilter): boolean {
  if (filter === 'ALL') return true;
  // Events without dte (should be impossible post-serializer-update) pass "ALL"
  // only, so filtering them out here is safe.
  if (typeof event.dte !== 'number') return false;
  if (filter === '1DTE') return event.dte <= 1;
  if (filter === '2DTE') return event.dte <= 2;
  if (filter === '3DTE') return event.dte <= 3;
  return true;
}

// ---------------------------------------------------------------------------
// Severity Styling
// ---------------------------------------------------------------------------

function getSeverityStyle(severity: UOASeverity): { bg: string; text: string } {
  switch (severity) {
    case 'EXTREME':
      return { bg: 'var(--uoa-extreme-bg)', text: 'var(--uoa-extreme-text)' };
    case 'HIGH':
      return { bg: 'var(--uoa-high-bg)', text: 'var(--uoa-high-text)' };
    case 'MEDIUM':
      return { bg: 'var(--uoa-medium-bg)', text: 'var(--uoa-medium-text)' };
    default:
      return { bg: 'var(--bg-secondary)', text: 'var(--text-secondary)' };
  }
}

function getBiasStyle(bias: UOABias): { color: string; label: string } | null {
  if (bias === 'BULLISH') return { color: 'var(--bullish)', label: 'Bullish' };
  if (bias === 'BEARISH') return { color: 'var(--bearish)', label: 'Bearish' };
  return null;
}

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

function formatTime(ts: string): string {
  const d = new Date(ts);
  return d.toLocaleTimeString('en-GB', {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false,
  });
}

function formatPremium(premium: number): string {
  if (premium >= 1_000_000) return `$${(premium / 1_000_000).toFixed(1)}M`;
  if (premium >= 1_000) return `$${(premium / 1_000).toFixed(0)}K`;
  return `$${premium.toFixed(0)}`;
}

function formatVolume(vol: number): string {
  if (vol >= 1_000) return `${(vol / 1_000).toFixed(1)}K`;
  return vol.toLocaleString('en-US');
}

// ---------------------------------------------------------------------------
// UOARow
// ---------------------------------------------------------------------------

function UOARow({
  event,
  isNew,
  expanded,
  onToggle,
}: {
  event: UOAEvent;
  isNew: boolean;
  expanded: boolean;
  onToggle: () => void;
}) {
  const rowRef = useRef<HTMLDivElement>(null);
  const { bg, text } = getSeverityStyle(event.severity);
  const biasStyle = getBiasStyle(event.bias);

  useEffect(() => {
    const el = rowRef.current;
    if (!el || !isNew) return;
    el.style.transform = 'translateY(-100%)';
    el.style.opacity = '0';
    void el.offsetHeight;
    el.style.transform = 'translateY(0)';
    el.style.opacity = '1';
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const [highlightOpacity, setHighlightOpacity] = useState(isNew ? 0.5 : 0);

  useEffect(() => {
    if (!isNew) return;
    const timeout = setTimeout(() => setHighlightOpacity(0), 16);
    return () => clearTimeout(timeout);
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div>
      <div
        ref={rowRef}
        onClick={onToggle}
        style={{
          display: 'grid',
          gridTemplateColumns: 'minmax(0, 1fr) minmax(0, 1fr) minmax(0, 1.2fr) minmax(0, 1fr) minmax(0, 1.6fr) minmax(0, 1fr)',
          alignItems: 'center',
          height: ROW_HEIGHT,
          padding: '0 8px',
          gap: 8,
          cursor: 'pointer',
          transition: 'transform 150ms ease-out, opacity 150ms ease-out, background-color 1s ease-out',
          backgroundColor: highlightOpacity > 0
            ? `color-mix(in srgb, ${text} ${Math.round(highlightOpacity * 100)}%, ${bg})`
            : bg,
          willChange: 'transform, opacity, background-color',
          borderBottom: '1px solid var(--border-subtle)',
        }}
      >
        {/* Time */}
        <span
          className="font-mono"
          style={{ color: 'var(--text-secondary)', fontSize: 11 }}
        >
          {formatTime(event.timestamp)}
        </span>

        {/* Strike */}
        <span
          className="font-mono"
          style={{ color: 'var(--text-primary)', fontSize: 12, fontWeight: 500 }}
        >
          {event.strike_display}
        </span>

        {/* Type */}
        <span
          style={{
            fontSize: 10,
            fontWeight: 600,
            textTransform: 'uppercase',
            color: text,
          }}
        >
          {event.signal_type}
        </span>

        {/* Volume */}
        <span
          className="font-mono"
          style={{ color: 'var(--text-primary)', fontSize: 12 }}
        >
          {formatVolume(event.volume)}
        </span>

        {/* Delta + Bias */}
        <div style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
          <span
            className="font-mono"
            style={{ color: 'var(--text-primary)', fontSize: 12 }}
          >
            {event.delta.toFixed(2)}
          </span>
          {biasStyle && (
            <span
              style={{
                fontSize: 9,
                fontWeight: 600,
                padding: '1px 4px',
                borderRadius: 3,
                backgroundColor: `color-mix(in srgb, ${biasStyle.color} 20%, transparent)`,
                color: biasStyle.color,
              }}
            >
              {biasStyle.label}
            </span>
          )}
        </div>

        {/* Premium */}
        <span
          className="font-mono"
          style={{ color: text, fontSize: 12, fontWeight: 600 }}
        >
          {formatPremium(event.premium)}
        </span>
      </div>

      {/* Expanded details */}
      {expanded && event.details && (
        <div
          style={{
            padding: '8px 12px',
            fontSize: 11,
            color: 'var(--text-secondary)',
            backgroundColor: 'var(--bg-tertiary)',
            borderBottom: '1px solid var(--border-subtle)',
          }}
        >
          <div style={{ marginBottom: 4 }}>
            <strong>Option:</strong> {event.option_type} @ {event.strike_display}
          </div>
          <div style={{ marginBottom: 4 }}>
            <strong>ADV Multiple:</strong> {event.adv_multiple.toFixed(1)}x
          </div>
          {event.details && <div>{event.details}</div>}
        </div>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// FilterButton
// ---------------------------------------------------------------------------

function FilterButton({
  label,
  active,
  onClick,
}: {
  label: string;
  active: boolean;
  onClick: () => void;
}) {
  return (
    <button
      onClick={onClick}
      style={{
        padding: '2px 8px',
        fontSize: 10,
        fontWeight: 600,
        borderRadius: 4,
        border: '1px solid var(--border-subtle)',
        cursor: 'pointer',
        background: active ? 'var(--accent-primary)' : 'var(--bg-secondary)',
        color: active ? 'var(--bg-primary)' : 'var(--text-secondary)',
        transition: 'background 150ms ease-out, color 150ms ease-out',
      }}
    >
      {label}
    </button>
  );
}

// ---------------------------------------------------------------------------
// UOA Panel
// ---------------------------------------------------------------------------

export default function UnusualOptionsActivity() {
  const dataSource = useDataSource();
  const uoaEvents = useStore((s) => s.uoaEvents);
  const addUOAEvent = useStore((s) => s.addUOAEvent);
  const uoaFilter = useStore((s) => s.uoaFilter);
  const setUOAFilter = useStore((s) => s.setUOAFilter);
  const uoaDteFilter = useStore((s) => s.uoaDteFilter);
  const setUOADteFilter = useStore((s) => s.setUOADteFilter);

  const [newestId, setNewestId] = useState<string | null>(null);
  const [collapsed, setCollapsed] = useState(false);
  const [expandedId, setExpandedId] = useState<string | null>(null);

  const bodyRef = useRef<HTMLDivElement>(null);
  const autoScrollRef = useRef(true);
  const [showNewBadge, setShowNewBadge] = useState(false);

  const [degraded, setDegraded] = useState(false);
  const [degradedMessage, setDegradedMessage] = useState('Volume-spike mode: block trades unavailable');

  const handleScroll = useCallback(() => {
    const el = bodyRef.current;
    if (!el) return;
    const atTop = el.scrollTop <= 2;
    if (atTop) {
      autoScrollRef.current = true;
      setShowNewBadge(false);
    } else {
      autoScrollRef.current = false;
    }
  }, []);

  useEffect(() => {
    const unsub = dataSource.subscribe<UOAEvent>(
      EventType.UOA,
      (incoming) => {
        addUOAEvent(incoming);
        setNewestId(incoming.event_id);

        if (!autoScrollRef.current) {
          setShowNewBadge(true);
        } else {
          const el = bodyRef.current;
          if (el) el.scrollTop = 0;
        }
      },
    );

    const unsubStatus = dataSource.subscribe<{ degraded: boolean; message: string }>(
      EventType.UOA_STATUS,
      (status) => {
        setDegraded(status.degraded);
        if (status.message) {
          setDegradedMessage(status.message);
        }
      }
    );

    return () => {
      unsub();
      unsubStatus();
    };
  }, [dataSource, addUOAEvent]);

  useEffect(() => {
    if (!newestId) return;
    const timeout = setTimeout(() => setNewestId(null), HIGHLIGHT_DURATION_MS + 200);
    return () => clearTimeout(timeout);
  }, [newestId]);

  const handleBadgeClick = useCallback(() => {
    autoScrollRef.current = true;
    setShowNewBadge(false);
    const el = bodyRef.current;
    if (el) el.scrollTop = 0;
  }, []);

  const filteredEvents = uoaEvents.filter((e) => {
    if (uoaFilter === 'CALLS' && e.option_type !== 'CALL') return false;
    if (uoaFilter === 'PUTS' && e.option_type !== 'PUT') return false;
    return eventPassesDteFilter(e, uoaDteFilter);
  });

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%', width: '100%' }}>
      {/* Panel header */}
      <div
        className="panel-header"
        style={{ padding: '6px 8px', flexShrink: 0, position: 'relative' }}
      >
        {/* Title + Filters */}
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <span style={{ fontSize: 12, fontWeight: 600, color: 'var(--text-primary)' }}>
            UOA
          </span>
          {degraded && (
            <span
              title={degradedMessage}
              style={{
                fontSize: 9,
                padding: '1px 4px',
                borderRadius: 3,
                backgroundColor: 'var(--warning-bg, #fef3c7)',
                color: 'var(--warning-text, #92400e)',
                fontWeight: 500,
              }}
            >
              ⚠ Volume-only
            </span>
          )}
          <div style={{ display: 'flex', gap: 3 }}>
            {FILTERS.map((f) => (
              <FilterButton
                key={f}
                label={f === 'ALL' ? 'All' : f.charAt(0) + f.slice(1).toLowerCase()}
                active={uoaFilter === f}
                onClick={() => setUOAFilter(f)}
              />
            ))}
          </div>
          {/* Divider between Side and DTE filter groups */}
          <div
            style={{
              width: 1,
              height: 14,
              backgroundColor: 'var(--border-subtle)',
              margin: '0 2px',
            }}
          />
          <div style={{ display: 'flex', gap: 3 }}>
            {DTE_FILTERS.map((f) => (
              <FilterButton
                key={f}
                label={f === 'ALL' ? 'All' : f}
                active={uoaDteFilter === f}
                onClick={() => setUOADteFilter(f)}
              />
            ))}
          </div>
        </div>

        {/* Collapse toggle */}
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

      {/* Column headers */}
      {!collapsed && (
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'minmax(0, 1fr) minmax(0, 1fr) minmax(0, 1.2fr) minmax(0, 1fr) minmax(0, 1.6fr) minmax(0, 1fr)',
            alignItems: 'center',
            height: 24,
            padding: '0 8px',
            gap: 8,
            fontSize: 9,
            fontWeight: 600,
            textTransform: 'uppercase',
            color: 'var(--text-tertiary)',
            backgroundColor: 'var(--bg-secondary)',
            borderBottom: '1px solid var(--border-subtle)',
          }}
        >
          <span>Time</span>
          <span>Strike</span>
          <span>Type</span>
          <span>Vol</span>
          <span>Delta</span>
          <span>Premium</span>
        </div>
      )}

      {/* Panel body */}
      {!collapsed && (
        <div style={{ position: 'relative', flex: 1, minHeight: 0 }}>
          {showNewBadge && (
            <button
              onClick={handleBadgeClick}
              style={{
                position: 'absolute',
                top: 4,
                left: '50%',
                transform: 'translateX(-50%)',
                zIndex: 5,
                background: 'var(--accent-primary)',
                color: '#fff',
                border: 'none',
                borderRadius: 10,
                padding: '2px 10px',
                fontSize: 11,
                fontWeight: 600,
                cursor: 'pointer',
                boxShadow: 'var(--shadow-elevated)',
              }}
            >
              ↑ New UOA
            </button>
          )}

          <div
            ref={bodyRef}
            onScroll={handleScroll}
            style={{
              height: '100%',
              overflowY: 'auto',
              overflowX: 'hidden',
            }}
          >
            {filteredEvents.length === 0 ? (
              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  height: '100%',
                  color: 'var(--text-tertiary)',
                  fontSize: 12,
                }}
              >
                Waiting for unusual options activity…
              </div>
            ) : (
              filteredEvents.map((event) => (
                <UOARow
                  key={event.event_id}
                  event={event}
                  isNew={event.event_id === newestId}
                  expanded={expandedId === event.event_id}
                  onToggle={() =>
                    setExpandedId((prev) =>
                      prev === event.event_id ? null : event.event_id
                    )
                  }
                />
              ))
            )}
          </div>
        </div>
      )}
    </div>
  );
}
