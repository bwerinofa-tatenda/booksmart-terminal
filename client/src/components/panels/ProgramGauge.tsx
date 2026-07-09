import { useEffect, useRef, useState } from 'react';
import { ChevronDown, ChevronUp, Clock } from 'lucide-react';
import { useDataSource } from '@/contexts/DataSourceContext';
import { EventType } from '@/services/data-source/DataSource';
import type { ProgramDetectionEvent } from '@/types/events';
import PanelSkeleton from './PanelSkeleton';
import { useStore } from '@/store';

// ---------------------------------------------------------------------------
// Constants
// ---------------------------------------------------------------------------

type Regime = ProgramDetectionEvent['regime'];

const FADE_DURATION_MS = 3000;

const REGIME_LABELS: Record<Regime, string> = {
  BUY_PROGRAM: 'BUY',
  SELL_PROGRAM: 'SELL',
  NEUTRAL: 'NEUTRAL',
};

function regimeColor(regime: Regime): string {
  if (regime === 'BUY_PROGRAM') return 'var(--bullish)';
  if (regime === 'SELL_PROGRAM') return 'var(--bearish)';
  return 'var(--text-tertiary)';
}

// ---------------------------------------------------------------------------
// ProgramGauge
// ---------------------------------------------------------------------------

export default function ProgramGauge() {
  const dataSource = useDataSource();
  const connectionStatus = useStore((s) => s.connectionStatus);
  const [data, setData] = useState<ProgramDetectionEvent | null>(null);
  const [collapsed, setCollapsed] = useState(false);
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null);

  // Regime-change fade state
  const [prevRegimeLabel, setPrevRegimeLabel] = useState<string | null>(null);
  const [fadeVisible, setFadeVisible] = useState(false);
  const fadeTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const prevRegimeRef = useRef<Regime | null>(null);

  useEffect(() => {
    const unsub = dataSource.subscribe<ProgramDetectionEvent>(
      EventType.PROGRAM_DETECTION,
      (event) => {
        // Detect regime change
        if (
          prevRegimeRef.current !== null &&
          event.regime !== prevRegimeRef.current
        ) {
          setPrevRegimeLabel(REGIME_LABELS[event.previous_regime]);
          setFadeVisible(true);

          // Clear any existing timer
          if (fadeTimerRef.current) clearTimeout(fadeTimerRef.current);
          fadeTimerRef.current = setTimeout(() => {
            setFadeVisible(false);
            fadeTimerRef.current = null;
          }, FADE_DURATION_MS);
        }

        prevRegimeRef.current = event.regime;
        setData(event);
        setLastUpdated(new Date());
      },
    );
    return () => {
      unsub();
      if (fadeTimerRef.current) clearTimeout(fadeTimerRef.current);
    };
  }, [dataSource]);

  // Derive display values
  const regime = data?.regime ?? 'NEUTRAL';
  const confidence = data?.confidence ?? 0;
  const ofiZ = data?.ofi_zscore ?? 0;
  const method = data?.method ?? 'THRESHOLD';
  const activeColor = regimeColor(regime);
  const isBuy = regime === 'BUY_PROGRAM';
  const isSell = regime === 'SELL_PROGRAM';
  const isNeutral = regime === 'NEUTRAL';

  // Fill percentage for each half (0–100 maps to 0–50% of track width)
  const fillPct = isNeutral ? 0 : confidence * 50; // half-width %

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: 'auto', width: '100%' }}>
      {/* Panel header */}
      <div
        className="panel-header"
        style={{ padding: '6px 10px', flexShrink: 0 }}
      >
        <span style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)' }}>
          Buy / Sell Program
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

      {/* Panel body */}
      {!collapsed && (
        <div style={{ padding: '4px 10px 8px' }}>
          {/* No-data state */}
          {!data && connectionStatus === 'connected' && (
            <div style={{ textAlign: 'center', fontSize: 12, color: 'var(--text-tertiary)', padding: '8px 0' }}>
              Analyzing market flow...
            </div>
          )}
          {!data && connectionStatus !== 'connected' && (
            <PanelSkeleton lines={2} />
          )}
          {data && (
          <>{/* Gauge */}
          <div style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
            {/* SELL label */}
            <span
              style={{
                fontSize: 11,
                fontWeight: 600,
                color: 'var(--bearish)',
                flexShrink: 0,
                userSelect: 'none',
              }}
            >
              SELL
            </span>

            {/* Track container */}
            <div
              style={{
                flex: 1,
                position: 'relative',
                height: 12,
                borderRadius: 6,
                backgroundColor: 'var(--bg-elevated)',
                overflow: 'visible',
              }}
            >
              {/* Sell fill (left half, grows from center to left) */}
              {isSell && (
                <div
                  style={{
                    position: 'absolute',
                    top: 0,
                    bottom: 0,
                    right: '50%',
                    width: `${fillPct}%`,
                    backgroundColor: 'var(--bearish)',
                    borderRadius: '6px 0 0 6px',
                    transition: 'width 150ms ease-out',
                  }}
                />
              )}

              {/* Buy fill (right half, grows from center to right) */}
              {isBuy && (
                <div
                  style={{
                    position: 'absolute',
                    top: 0,
                    bottom: 0,
                    left: '50%',
                    width: `${fillPct}%`,
                    backgroundColor: 'var(--bullish)',
                    borderRadius: '0 6px 6px 0',
                    transition: 'width 150ms ease-out',
                  }}
                />
              )}

              {/* Center tick mark */}
              <div
                style={{
                  position: 'absolute',
                  left: '50%',
                  top: -3,
                  bottom: -3,
                  width: 1,
                  backgroundColor: 'var(--text-primary)',
                  transform: 'translateX(-0.5px)',
                  zIndex: 1,
                }}
              />

              {/* Pin / needle */}
              <div
                style={{
                  position: 'absolute',
                  top: '50%',
                  left: isBuy
                    ? `calc(50% + ${fillPct}%)`
                    : isSell
                      ? `calc(50% - ${fillPct}%)`
                      : '50%',
                  width: 14,
                  height: 14,
                  borderRadius: '50%',
                  backgroundColor: '#FFFFFF',
                  border: `2px solid ${activeColor}`,
                  transform: 'translate(-50%, -50%)',
                  transition: 'left 150ms ease-out, border-color 150ms ease-out',
                  zIndex: 2,
                  boxSizing: 'border-box',
                }}
              />
            </div>

            {/* BUY label */}
            <span
              style={{
                fontSize: 11,
                fontWeight: 600,
                color: 'var(--bullish)',
                flexShrink: 0,
                userSelect: 'none',
              }}
            >
              BUY
            </span>
          </div>

          {/* Neutral label */}
          {isNeutral && (
            <div
              style={{
                textAlign: 'center',
                fontSize: 12,
                color: 'var(--text-tertiary)',
                marginTop: 4,
              }}
            >
              Neutral
            </div>
          )}

          {/* Details below gauge */}
          {!isNeutral && (
            <div style={{ marginTop: 4, display: 'flex', flexDirection: 'row', gap: 8, justifyContent: 'space-between' }}>
              {/* Confidence */}
              <span style={{ fontSize: 11, fontWeight: 700, color: activeColor }}>
                Confidence: {Math.round(confidence * 100)}%
              </span>
              {/* OFI Z-score */}
              <span
                className="font-mono"
                style={{ fontSize: 11, color: 'var(--text-secondary)' }}
              >
                OFI Z: {ofiZ >= 0 ? '+' : ''}{ofiZ.toFixed(2)}
              </span>
              {/* Method */}
              <span style={{ fontSize: 11, color: 'var(--text-tertiary)' }}>
                Method: {method}
              </span>
            </div>
          )}

          {/* Regime change fade text */}
          {prevRegimeLabel && (
            <div
              style={{
                marginTop: 4,
                fontSize: 11,
                color: 'var(--text-secondary)',
                opacity: fadeVisible ? 1 : 0,
                transition: `opacity ${FADE_DURATION_MS}ms ease-out`,
                pointerEvents: 'none',
              }}
              onTransitionEnd={() => {
                if (!fadeVisible) setPrevRegimeLabel(null);
              }}
            >
              was {prevRegimeLabel}
            </div>
          )}

          {/* Low confidence label */}
          {data.confidence < 0.6 && (
            <div style={{ fontSize: 10, color: 'var(--text-tertiary)', marginTop: 2 }}>
              Low confidence
            </div>
          )}

          {/* Last updated */}
          {lastUpdated && (
            <div style={{ marginTop: 4, display: 'flex', alignItems: 'center', gap: 4, fontSize: 10, color: 'var(--text-tertiary)' }}>
              <Clock size={9} />
              <span>
                {lastUpdated.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false })}
              </span>
            </div>
          )}
          </>)}
        </div>
      )}
    </div>
  );
}
