import { useCallback, useEffect, useRef, useState } from 'react';
import { Settings, ChevronDown, ChevronUp } from 'lucide-react';
import { useDataSource } from '@/contexts/DataSourceContext';
import { EventType } from '@/services/data-source/DataSource';
import { useStore } from '@/store';
import type { TradeEvent } from '@/types/events';

// ---------------------------------------------------------------------------
// Constants
// ---------------------------------------------------------------------------

const MAX_MEMORY = 50;
const ROW_HEIGHT = 28;
const HIGHLIGHT_DURATION_MS = 1000;
const PRESETS = [10, 20, 50, 100] as const;

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

function sideColor(side: TradeEvent['side']): string {
  return side === 'BUY' ? 'var(--bullish)' : 'var(--bearish)';
}

function formatTime(ts: string): string {
  const d = new Date(ts);
  return d.toLocaleTimeString('en-GB', {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false,
  });
}

// ---------------------------------------------------------------------------
// TradeRow
// ---------------------------------------------------------------------------

function TradeRow({
  trade,
  isNew,
}: {
  trade: TradeEvent;
  isNew: boolean;
}) {
  const rowRef = useRef<HTMLDivElement>(null);
  const color = sideColor(trade.side);

  // Slide-in: start translated up, transition to 0
  useEffect(() => {
    const el = rowRef.current;
    if (!el || !isNew) return;
    // Force initial state before transition
    el.style.transform = 'translateY(-100%)';
    el.style.opacity = '0';
    // Trigger reflow then animate
    void el.offsetHeight;
    el.style.transform = 'translateY(0)';
    el.style.opacity = '1';
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []); // runs once on mount

  // Highlight fade: side color at 40% → 8% over 1s
  const [highlightOpacity, setHighlightOpacity] = useState(isNew ? 0.4 : 0.08);

  useEffect(() => {
    if (!isNew) return;
    const timeout = setTimeout(() => setHighlightOpacity(0.08), 16);
    return () => clearTimeout(timeout);
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []); // start fade on mount

  return (
    <div
      ref={rowRef}
      style={{
        display: 'flex',
        alignItems: 'center',
        height: ROW_HEIGHT,
        padding: '0 12px',
        gap: 12,
        transition: 'transform 150ms ease-out, opacity 150ms ease-out, background-color 1s ease-out',
        backgroundColor: `color-mix(in srgb, ${color} ${Math.round(highlightOpacity * 100)}%, transparent)`,
        willChange: 'transform, opacity, background-color',
      }}
    >
      {/* Side */}
      <span
        style={{
          color,
          fontWeight: 700,
          fontSize: 13,
          width: 40,
          flexShrink: 0,
        }}
      >
        {trade.side}
      </span>

      {/* Volume */}
      <span
        className="font-mono"
        style={{
          color: 'var(--text-primary)',
          fontSize: 13,
          fontWeight: 400,
          flex: 1,
        }}
      >
        {trade.volume.toLocaleString('en-US')}
      </span>

      {/* Time */}
      <span
        className="font-mono"
        style={{
          color: 'var(--text-secondary)',
          fontSize: 13,
          flexShrink: 0,
        }}
      >
        {formatTime(trade.exchange_timestamp)}
      </span>
    </div>
  );
}

// ---------------------------------------------------------------------------
// SettingsPopover
// ---------------------------------------------------------------------------

function SettingsPopover({
  threshold,
  onChangeThreshold,
  onClose,
}: {
  threshold: number;
  onChangeThreshold: (v: number) => void;
  onClose: () => void;
}) {
  const [customValue, setCustomValue] = useState('');
  const popoverRef = useRef<HTMLDivElement>(null);

  // Close on outside click
  useEffect(() => {
    function handleClick(e: MouseEvent) {
      if (popoverRef.current && !popoverRef.current.contains(e.target as Node)) {
        onClose();
      }
    }
    document.addEventListener('mousedown', handleClick);
    return () => document.removeEventListener('mousedown', handleClick);
  }, [onClose]);

  function handleCustomSubmit() {
    const n = parseInt(customValue, 10);
    if (Number.isFinite(n) && n > 0) {
      onChangeThreshold(n);
      setCustomValue('');
    }
  }

  return (
    <div
      ref={popoverRef}
      style={{
        position: 'absolute',
        top: '100%',
        right: 0,
        marginTop: 4,
        background: 'var(--bg-elevated)',
        border: '1px solid var(--border-subtle)',
        borderRadius: 8,
        padding: '10px 12px',
        boxShadow: 'var(--shadow-elevated)',
        zIndex: 30,
        minWidth: 180,
      }}
    >
      <div style={{ fontSize: 11, color: 'var(--text-secondary)', marginBottom: 6 }}>
        Volume Threshold
      </div>

      {/* Preset buttons */}
      <div style={{ display: 'flex', gap: 4, marginBottom: 8, flexWrap: 'wrap' }}>
        {PRESETS.map((p) => (
          <button
            key={p}
            onClick={() => onChangeThreshold(p)}
            style={{
              padding: '3px 10px',
              fontSize: 12,
              fontFamily: "'JetBrains Mono', 'SF Mono', ui-monospace, monospace",
              fontVariantNumeric: 'tabular-nums',
              borderRadius: 4,
              border: '1px solid var(--border-subtle)',
              cursor: 'pointer',
              background:
                threshold === p ? 'var(--accent-primary)' : 'var(--bg-secondary)',
              color:
                threshold === p ? 'var(--bg-primary)' : 'var(--text-primary)',
              transition: 'background 150ms ease-out, color 150ms ease-out',
            }}
          >
            {p}
          </button>
        ))}
      </div>

      {/* Custom input */}
      <div style={{ display: 'flex', gap: 4 }}>
        <input
          type="number"
          min={1}
          placeholder="Custom"
          value={customValue}
          onChange={(e) => setCustomValue(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter') handleCustomSubmit();
          }}
          style={{
            flex: 1,
            padding: '3px 6px',
            fontSize: 12,
            fontFamily: "'JetBrains Mono', 'SF Mono', ui-monospace, monospace",
            fontVariantNumeric: 'tabular-nums',
            borderRadius: 4,
            border: '1px solid var(--border-subtle)',
            background: 'var(--bg-secondary)',
            color: 'var(--text-primary)',
            outline: 'none',
            width: 0,
          }}
        />
        <button
          onClick={handleCustomSubmit}
          style={{
            padding: '3px 8px',
            fontSize: 12,
            borderRadius: 4,
            border: '1px solid var(--border-subtle)',
            cursor: 'pointer',
            background: 'var(--accent-primary)',
            color: 'var(--bg-primary)',
          }}
        >
          Set
        </button>
      </div>
    </div>
  );
}

// ---------------------------------------------------------------------------
// LargeTradeTracker
// ---------------------------------------------------------------------------

export default function LargeTradeTracker() {
  const dataSource = useDataSource();
  const threshold = useStore((s) => s.threshold);
  const setThreshold = useStore((s) => s.setThreshold);
  const resolvedInstrument = useStore((s) => s.resolvedInstrument);

  const [trades, setTrades] = useState<TradeEvent[]>([]);
  const [newestId, setNewestId] = useState<string | null>(null);
  const [showSettings, setShowSettings] = useState(false);
  const [collapsed, setCollapsed] = useState(false);

  // Auto-scroll state
  const bodyRef = useRef<HTMLDivElement>(null);
  const autoScrollRef = useRef(true);
  const [showNewBadge, setShowNewBadge] = useState(false);

  // Track whether user has scrolled manually
  const handleScroll = useCallback(() => {
    const el = bodyRef.current;
    if (!el) return;
    // At top = auto-scroll position (newest at top)
    const atTop = el.scrollTop <= 2;
    if (atTop) {
      autoScrollRef.current = true;
      setShowNewBadge(false);
    } else {
      autoScrollRef.current = false;
    }
  }, []);

  // Hydrate historical large trades on mount (and when the threshold or the
  // resolved contract changes). Mirrors the BriefsLab hydrate pattern. The
  // backend's `get_large_trades` keys on the exact front-month contract that
  // the chart-history backfill resolved, so we wait for `resolvedInstrument`
  // before firing. History rows do NOT set `newestId` (no flash on backfill);
  // the dedup Set prevents a backfilled row colliding with a live row.
  useEffect(() => {
    if (!resolvedInstrument) return;
    let cancelled = false;
    dataSource
      .request<TradeEvent[]>("get_large_trades", {
        instrument: resolvedInstrument,
        limit: MAX_MEMORY,
      })
      .then((rows) => {
        if (cancelled || !Array.isArray(rows)) return;
        setTrades((prev) => {
          const seen = new Set(prev.map((t) => t.trade_id));
          const hist = rows.filter(
            (t) => t.volume >= threshold && !seen.has(t.trade_id),
          );
          return [...prev, ...hist]
            .sort(
              (a, b) =>
                Date.parse(b.exchange_timestamp) -
                Date.parse(a.exchange_timestamp),
            )
            .slice(0, MAX_MEMORY);
        });
      })
      .catch((err) => {
        console.error("[LargeTradeTracker] get_large_trades failed:", err);
      });
    return () => {
      cancelled = true;
    };
  }, [dataSource, threshold, resolvedInstrument]);

  // Subscribe to trade events
  useEffect(() => {
    const unsub = dataSource.subscribe<TradeEvent>(
      EventType.TRADE,
      (incoming) => {
        // Only track trades at or above threshold
        if (incoming.volume < threshold) return;

        setTrades((prev) => {
          // Dedup guard (Decision 4)
          if (prev.some((t) => t.trade_id === incoming.trade_id)) return prev;
          return [incoming, ...prev].slice(0, MAX_MEMORY);
        });

        setNewestId(incoming.trade_id);

        // Show badge if auto-scroll is paused
        if (!autoScrollRef.current) {
          setShowNewBadge(true);
        } else {
          // Auto-scroll to top
          const el = bodyRef.current;
          if (el) el.scrollTop = 0;
        }
      },
    );
    return unsub;
  }, [dataSource, threshold]);

  // Clear newestId after highlight fades
  useEffect(() => {
    if (!newestId) return;
    const timeout = setTimeout(() => setNewestId(null), HIGHLIGHT_DURATION_MS + 200);
    return () => clearTimeout(timeout);
  }, [newestId]);

  // Resume auto-scroll on badge click
  const handleBadgeClick = useCallback(() => {
    autoScrollRef.current = true;
    setShowNewBadge(false);
    const el = bodyRef.current;
    if (el) el.scrollTop = 0;
  }, []);

  const handleThresholdChange = useCallback(
    (v: number) => {
      setThreshold(v);
      setShowSettings(false);
    },
    [setThreshold],
  );

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%', width: '100%' }}>
      {/* Panel header */}
      <div
        className="panel-header"
        style={{ padding: '8px 12px', flexShrink: 0, position: 'relative' }}
      >
        {/* Title (left) */}
        <span style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)' }}>
          Large Trades (≥{threshold})
        </span>

        {/* Settings gear + chevron (far right) */}
        <div style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
          <button
            onClick={() => setShowSettings((v) => !v)}
            style={{
              background: 'none',
              border: 'none',
              cursor: 'pointer',
              color: 'var(--text-secondary)',
              padding: 2,
              lineHeight: 0,
              transition: 'color 150ms ease-out',
            }}
            aria-label="Threshold settings"
          >
            <Settings size={14} />
          </button>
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

          {/* Settings popover */}
          {showSettings && (
            <SettingsPopover
              threshold={threshold}
              onChangeThreshold={handleThresholdChange}
              onClose={() => setShowSettings(false)}
            />
          )}
        </div>
      </div>

      {/* Panel body */}
      {!collapsed && (
        <div style={{ position: 'relative', flex: 1, minHeight: 0 }}>
          {/* New trades badge */}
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
              ↑ New trades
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
            {trades.length === 0 ? (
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
                Waiting for large trades…
              </div>
            ) : (
              trades.map((trade) => (
                <TradeRow
                  key={trade.trade_id}
                  trade={trade}
                  isNew={trade.trade_id === newestId}
                />
              ))
            )}
          </div>
        </div>
      )}
    </div>
  );
}
