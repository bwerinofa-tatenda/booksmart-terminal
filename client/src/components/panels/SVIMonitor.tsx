import { useEffect, useRef, useState } from 'react';
import { ChevronDown, ChevronUp } from 'lucide-react';
import { useDataSource } from '@/contexts/DataSourceContext';
import { EventType } from '@/services/data-source/DataSource';
import type { SVIUpdate, SVIAlert } from '@/types/events';

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

const WARMUP_BUCKETS = 10;

/** Human label for a flow regime. */
function regimeLabel(regime: string): string {
  switch (regime) {
    case 'TRENDING_LONG':
      return 'Trending Long';
    case 'TRENDING_SHORT':
      return 'Trending Short';
    case 'DRIFT_LONG':
      return 'Drift Long';
    case 'DRIFT_SHORT':
      return 'Drift Short';
    case 'ABSORBING':
      return 'Absorbing';
    case 'CHOPPY':
      return 'Choppy';
    case 'WARMING_UP':
      return 'Warming Up';
    default:
      return 'Neutral';
  }
}

/** Directional color for a regime: long = bullish, short = bearish. */
function regimeColor(regime: string): string {
  if (regime.endsWith('_LONG')) return 'var(--bullish)';
  if (regime.endsWith('_SHORT')) return 'var(--bearish)';
  if (regime === 'ABSORBING') return 'var(--warning)';
  return 'var(--text-secondary)';
}

/** Color for the signed-pressure bar based on its sign. */
function pressureColor(pressure: number): string {
  if (pressure > 0) return 'var(--bullish)';
  if (pressure < 0) return 'var(--bearish)';
  return 'var(--text-tertiary)';
}

// ---------------------------------------------------------------------------
// SVIMonitor
// ---------------------------------------------------------------------------

export default function SVIMonitor() {
  const dataSource = useDataSource();

  const [sviData, setSviData] = useState<SVIUpdate | null>(null);
  const [alertData, setAlertData] = useState<SVIAlert | null>(null);
  const [collapsed, setCollapsed] = useState(false);

  // Tooltip state
  const [showTooltip, setShowTooltip] = useState(false);
  const tooltipTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    const unsubSvi = dataSource.subscribe<SVIUpdate>(
      EventType.SVI,
      (event) => setSviData(event),
    );
    const unsubAlert = dataSource.subscribe<SVIAlert>(
      EventType.SVI_ALERT,
      (event) => setAlertData(event),
    );
    return () => {
      unsubSvi();
      unsubAlert();
    };
  }, [dataSource]);

  // Derive display values
  const flowRegime = sviData?.flow_regime ?? 'NEUTRAL';
  const pressure = sviData?.signed_pressure_short ?? 0;
  const persistence = sviData?.persistence_lag1 ?? 0;
  const bucketsCompleted = sviData?.buckets_completed ?? 0;
  const isWarmingUp =
    sviData !== null &&
    (flowRegime === 'WARMING_UP' || bucketsCompleted < WARMUP_BUCKETS);

  const alertMessage = alertData?.message ?? '';
  const hasAlert = alertData !== null;
  // Trending regimes are the high-signal state worth a visual pulse.
  const isTrending =
    flowRegime === 'TRENDING_LONG' || flowRegime === 'TRENDING_SHORT';

  // Panel border style for TRENDING pulse
  const panelBorderStyle: React.CSSProperties = isTrending
    ? { border: `1px solid ${regimeColor(flowRegime)}` }
    : {};

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        height: 'auto',
        width: '100%',
        ...panelBorderStyle,
        borderRadius: 10,
      }}
    >
      {/* Panel header */}
      <div
        className="panel-header"
        style={{ padding: '6px 10px', flexShrink: 0 }}
      >
        <span style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)' }}>
          Signed Volume Imbalance
        </span>
        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 2 }}>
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
          <span
            style={{
              fontSize: 11,
              fontWeight: 600,
              color: regimeColor(flowRegime),
            }}
          >
            {regimeLabel(flowRegime)}
          </span>
        </div>
      </div>

      {/* Panel body */}
      {!collapsed && (
        <div style={{ padding: '4px 10px 8px' }}>
          {/* Signed pressure value row */}
          <div style={{ display: 'flex', alignItems: 'baseline', gap: 8, marginBottom: 4 }}>
            <span
              className="font-mono"
              style={{ fontSize: 18, fontWeight: 600, color: isWarmingUp ? 'var(--text-tertiary)' : 'var(--text-primary)' }}
            >
              {isWarmingUp ? '—' : pressure.toFixed(2)}
            </span>
            {isWarmingUp && (
              <span style={{ fontSize: 11, color: 'var(--text-tertiary)' }}>
                Warming up ({bucketsCompleted}/{WARMUP_BUCKETS} buckets)
              </span>
            )}
          </div>

          {/* Signed-pressure bar: centered zero, fills left (short) or right (long) */}
          <div
            style={{
              position: 'relative',
              width: '100%',
              height: 8,
              borderRadius: 4,
              backgroundColor: 'var(--bg-elevated)',
              overflow: 'hidden',
            }}
          >
            {/* Center reference line */}
            <div
              style={{
                position: 'absolute',
                left: '50%',
                top: 0,
                bottom: 0,
                width: 1,
                backgroundColor: 'var(--border-subtle)',
              }}
            />
            <div
              style={{
                position: 'absolute',
                top: 0,
                bottom: 0,
                left: pressure >= 0 ? '50%' : undefined,
                right: pressure < 0 ? '50%' : undefined,
                width: isWarmingUp
                  ? '0%'
                  : `${(Math.min(Math.abs(pressure), 1) / 2) * 100}%`,
                backgroundColor: isWarmingUp ? 'var(--text-tertiary)' : pressureColor(pressure),
                transition: 'width 150ms ease-out, background-color 150ms ease-out',
              }}
            />
          </div>

          {/* Alert badge */}
          {hasAlert && (
            <div
              style={{
                marginTop: 4,
                display: 'inline-flex',
                alignItems: 'center',
                position: 'relative',
              }}
              onMouseEnter={() => {
                tooltipTimerRef.current = setTimeout(() => setShowTooltip(true), 100);
              }}
              onMouseLeave={() => {
                if (tooltipTimerRef.current) clearTimeout(tooltipTimerRef.current);
                setShowTooltip(false);
              }}
            >
              <span
                style={{
                  fontSize: 12,
                  fontWeight: 600,
                  color: regimeColor(alertData.flow_regime),
                }}
              >
                ⚠ {regimeLabel(alertData.flow_regime)}
              </span>

              {/* Hover tooltip: full message string */}
              {showTooltip && alertMessage && (
                <div
                  style={{
                    position: 'absolute',
                    bottom: '100%',
                    left: 0,
                    marginBottom: 4,
                    background: 'var(--bg-elevated)',
                    border: '1px solid var(--border-subtle)',
                    borderRadius: 8,
                    color: 'var(--text-primary)',
                    fontSize: 12,
                    padding: '8px 10px',
                    pointerEvents: 'none',
                    whiteSpace: 'pre-wrap',
                    maxWidth: 280,
                    zIndex: 10,
                  }}
                >
                  {alertMessage}
                </div>
              )}
            </div>
          )}

          {/* Detail row */}
          {sviData && !isWarmingUp && (
            <div
              style={{
                marginTop: 4,
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                fontSize: 11,
                color: 'var(--text-secondary)',
              }}
            >
              <span>
                Persist:{' '}
                <span className="font-mono" style={{ color: 'var(--text-primary)' }}>
                  {persistence.toFixed(2)}
                </span>
              </span>
              <span className="font-mono">
                CVD: {(sviData.cum_signed_volume ?? 0).toLocaleString()}
              </span>
              <span className="font-mono">
                #{bucketsCompleted}
              </span>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
