import { useCallback, useEffect, useRef, useState } from 'react';
import { Check, ChevronDown, ChevronUp, X } from 'lucide-react';
import { useDataSource } from '@/contexts/DataSourceContext';
import { EventType } from '@/services/data-source/DataSource';
import type { SignalModel, SignalUpdated } from '@/types/events';

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

type Status = SignalModel['status'];
type SignalType = SignalModel['signal_type'];

function statusPillStyle(status: Status): React.CSSProperties {
  switch (status) {
    case 'ACTIVE':
      return { backgroundColor: 'var(--bullish)', color: '#fff' };
    case 'WAITING':
      return { backgroundColor: 'var(--warning)', color: '#1A1A1A' };
    case 'INVALIDATED':
      return { backgroundColor: 'var(--text-tertiary)', color: '#fff' };
  }
}

function signalTypeColor(type: SignalType): string {
  return type === 'LONG' ? 'var(--bullish)' : 'var(--bearish)';
}

function formatPrice(price: number): string {
  return price.toLocaleString(undefined, {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

// ---------------------------------------------------------------------------
// SignalCard
// ---------------------------------------------------------------------------

interface SignalCardProps {
  signal: SignalModel;
  flashBorder: boolean;
  stopHit: boolean;
  hitTargets: Set<number>;
}

function SignalCard({ signal, flashBorder, stopHit, hitTargets }: SignalCardProps) {
  const [expanded, setExpanded] = useState(false);
  const isInvalidated = signal.status === 'INVALIDATED';

  // Derived inactive states
  const allTargetsHit = signal.targets.length > 0 && hitTargets.size === signal.targets.length;
  const isInactiveSL = stopHit && signal.status === 'ACTIVE';
  const isInactiveTP = allTargetsHit && signal.status === 'ACTIVE';
  // Grey out invalidated OR inactive signals
  const isGreyedOut = isInvalidated || isInactiveSL || isInactiveTP;

  // Compute border color with proper priority:
  // flashBorder > inactive:SL (faint red) > inactive:TP (faint green) > active (solid green) > default
  const getBorderColor = (): string => {
    if (flashBorder) return 'var(--accent-primary)';
    if (isInactiveSL) return 'color-mix(in srgb, var(--bearish) 40%, transparent)';
    if (isInactiveTP) return 'color-mix(in srgb, var(--bullish) 40%, transparent)';
    if (signal.status === 'ACTIVE') return 'var(--bullish)';
    return 'var(--border-subtle)';
  };

  return (
    <div
      style={{
        background: 'var(--bg-elevated)',
        border: `1px solid ${getBorderColor()}`,
        borderRadius: 0,
        padding: '10px 12px',
        display: 'flex',
        flexDirection: 'column',
        gap: 6,
        transition: 'border-color 300ms ease-out',
      }}
    >
      {/* Row 1: Status pill + Killzone tag */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <span
          style={{
            ...(isInactiveSL || isInactiveTP
              ? { backgroundColor: 'var(--text-tertiary)', color: '#fff' }
              : statusPillStyle(signal.status)),
            fontSize: 11,
            fontWeight: 600,
            padding: '2px 8px',
            borderRadius: 9999,
            lineHeight: '16px',
            userSelect: 'none',
          }}
        >
          {isInactiveSL ? 'INACTIVE: SL' : isInactiveTP ? 'INACTIVE: TP' : signal.status}
        </span>
        <span
          style={{
            fontSize: 11,
            color: 'var(--text-secondary)',
            padding: '2px 6px',
            borderRadius: 9999,
            backgroundColor: 'color-mix(in srgb, var(--text-secondary) 12%, transparent)',
            lineHeight: '16px',
            userSelect: 'none',
          }}
        >
          {signal.killzone}
        </span>
      </div>

      {/* Row 2: Signal type + instrument */}
      <div style={{ display: 'flex', alignItems: 'baseline', gap: 6 }}>
        <span
          style={{
            fontSize: 15,
            fontWeight: 700,
            color: isGreyedOut ? 'var(--text-tertiary)' : signalTypeColor(signal.signal_type),
          }}
        >
          {signal.signal_type}
        </span>
        <span style={{ fontSize: 13, color: isGreyedOut ? 'var(--text-tertiary)' : 'var(--text-primary)' }}>
          {signal.instrument}
        </span>
      </div>

      {/* Row 3: Entry + SL */}
      <div
        className="font-mono"
        style={{ fontSize: 12, color: isGreyedOut ? 'var(--text-tertiary)' : 'var(--text-primary)', display: 'flex', gap: 16 }}
      >
        <span>
          Entry:{' '}
          <span style={isInvalidated ? { textDecoration: 'line-through' } : undefined}>
            {signal.entry_price != null ? formatPrice(signal.entry_price) : '—'}
          </span>
        </span>
        <span style={{ display: 'inline-flex', alignItems: 'center', gap: 4 }}>
          SL: {signal.stop_loss != null ? formatPrice(signal.stop_loss) : '—'}
          {stopHit && (
            <X size={13} style={{ color: 'var(--bearish)' }} strokeWidth={2.5} />
          )}
        </span>
      </div>

      {/* Row 4: Targets */}
      <div
        className="font-mono"
        style={{ fontSize: 12, color: isGreyedOut ? 'var(--text-tertiary)' : 'var(--text-primary)', display: 'flex', gap: 16, flexWrap: 'wrap' }}
      >
        {signal.targets.map((t, i) => (
          <span key={t.label} style={{ display: 'inline-flex', alignItems: 'center', gap: 4 }}>
            {t.label}: {formatPrice(t.price)}
            {(t.hit || hitTargets.has(i)) && (
              <Check size={13} style={{ color: '#34D399' }} strokeWidth={2.5} />
            )}
          </span>
        ))}
      </div>

      {/* Expandable reasoning */}
      <button
        onClick={() => setExpanded((v) => !v)}
        style={{
          background: 'none',
          border: 'none',
          cursor: 'pointer',
          color: isGreyedOut ? 'var(--text-tertiary)' : 'var(--accent-primary)',
          fontSize: 12,
          padding: 0,
          textAlign: 'left',
          userSelect: 'none',
        }}
      >
        {expanded ? '▾ Hide reasoning' : '▸ View reasoning'}
      </button>

      {expanded && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
          <span
            style={{
              fontSize: 12,
              fontStyle: 'italic',
              color: 'var(--text-secondary)',
              lineHeight: 1.5,
              whiteSpace: 'pre-wrap',
            }}
          >
            {signal.bias_reasoning}
          </span>
          <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
            <span
              style={{
                fontSize: 10,
                color: 'var(--text-tertiary)',
                padding: '1px 6px',
                borderRadius: 4,
                backgroundColor: 'var(--bg-secondary)',
              }}
            >
              {signal.ai_provider}
            </span>
            <span
              style={{
                fontSize: 10,
                color: 'var(--text-tertiary)',
                padding: '1px 6px',
                borderRadius: 4,
                backgroundColor: 'var(--bg-secondary)',
              }}
            >
              {signal.ai_model}
            </span>
          </div>
        </div>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Signals
// ---------------------------------------------------------------------------

const FLASH_DURATION_MS = 600;

export default function Signals() {
  const dataSource = useDataSource();
  const [signals, setSignals] = useState<SignalModel[]>([]);
  const [collapsed, setCollapsed] = useState(false);
  const [showAll, setShowAll] = useState(false);

  // Track which signal_id is currently flashing its border
  const [flashingIds, setFlashingIds] = useState<Set<string>>(new Set());
  const flashTimers = useRef<Map<string, ReturnType<typeof setTimeout>>>(new Map());

  // Track STOP_HIT and TARGET_HIT per signal
  const [stopHits, setStopHits] = useState<Set<string>>(new Set());
  const [targetHits, setTargetHits] = useState<Map<string, Set<number>>>(new Map());

  const triggerFlash = useCallback((signalId: string) => {
    setFlashingIds((prev) => new Set(prev).add(signalId));

    const existing = flashTimers.current.get(signalId);
    if (existing) clearTimeout(existing);

    const timer = setTimeout(() => {
      setFlashingIds((prev) => {
        const next = new Set(prev);
        next.delete(signalId);
        return next;
      });
      flashTimers.current.delete(signalId);
    }, FLASH_DURATION_MS);
    flashTimers.current.set(signalId, timer);
  }, []);

  useEffect(() => {
    // SignalGenerated → we receive the full SignalModel via SIGNAL_CREATED
    const unsubCreated = dataSource.subscribe<SignalModel>(
      EventType.SIGNAL_CREATED,
      (signal) => {
        setSignals((prev) => [signal, ...prev]);
        triggerFlash(signal.signal_id);
      },
    );

    const unsubUpdated = dataSource.subscribe<SignalUpdated>(
      EventType.SIGNAL_UPDATED,
      (event) => {
        triggerFlash(event.signal_id);

        if (event.update_type === 'STOP_HIT') {
          setStopHits((prev) => new Set(prev).add(event.signal_id));
        }

        if (event.update_type === 'TARGET_HIT' && event.target_index != null) {
          setTargetHits((prev) => {
            const next = new Map(prev);
            const existing = next.get(event.signal_id) ?? new Set<number>();
            next.set(event.signal_id, new Set(existing).add(event.target_index!));
            return next;
          });
        }

        if (event.update_type === 'INVALIDATION') {
          setSignals((prev) =>
            prev.map((s) =>
              s.signal_id === event.signal_id ? { ...s, status: 'INVALIDATED' as const } : s,
            ),
          );
        }

        if (event.update_type === 'CONFIRMATION') {
          setSignals((prev) =>
            prev.map((s) =>
              s.signal_id === event.signal_id ? { ...s, status: 'ACTIVE' as const } : s,
            ),
          );
        }
      },
    );

    const timers = flashTimers.current;
    return () => {
      unsubCreated();
      unsubUpdated();
      timers.forEach((t) => clearTimeout(t));
    };
  }, [dataSource, triggerFlash]);

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        height: '100%',
        width: '100%',
      }}
    >
      {/* Panel header */}
      <div
        className="panel-header"
        style={{ padding: '8px 12px', flexShrink: 0 }}
      >
        <span style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)' }}>
          Signals
        </span>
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

      {/* Panel body — scrollable stack of signal cards */}
      {!collapsed && (
        <div
          style={{
            padding: '4px 12px 12px',
            overflowY: 'auto',
            flex: 1,
            display: 'flex',
            flexDirection: 'column',
            gap: 8,
          }}
        >
          {signals.length === 0 && (
            <span style={{ fontSize: 12, color: 'var(--text-tertiary)' }}>
              No signals yet
            </span>
          )}
          {(showAll ? signals : signals.slice(0, 3)).map((signal) => (
            <SignalCard
              key={signal.signal_id}
              signal={signal}
              flashBorder={flashingIds.has(signal.signal_id)}
              stopHit={stopHits.has(signal.signal_id)}
              hitTargets={targetHits.get(signal.signal_id) ?? new Set()}
            />
          ))}
          {signals.length > 3 && (
            <button
              onClick={() => setShowAll((v) => !v)}
              style={{
                background: 'none',
                border: 'none',
                cursor: 'pointer',
                color: 'var(--accent-primary)',
                fontSize: 12,
                padding: 0,
                textAlign: 'left',
                userSelect: 'none',
              }}
            >
              {showAll ? '▾ Show less' : `▸ Show more (${signals.length - 3} hidden)`}
            </button>
          )}
        </div>
      )}
    </div>
  );
}
