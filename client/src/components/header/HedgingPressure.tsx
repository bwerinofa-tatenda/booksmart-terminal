import { useCallback, useEffect, useState } from 'react';
import { useDataSource } from '@/contexts/DataSourceContext';
import { EventType } from '@/services/data-source/DataSource';
import type { HedgingPressureUpdate } from '@/types/events';
import PanelSkeleton from '@/components/panels/PanelSkeleton';

interface OptionsStatusEvent {
  eventType: 'OPTIONS_STATUS';
  connected: boolean;
  message: string;
}

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

function barColor(score: number): string {
  if (score >= 0.7) return 'var(--critical)';
  if (score >= 0.4) return 'var(--warning)';
  return 'var(--text-tertiary)';
}

function directionBadge(direction: HedgingPressureUpdate['direction']): {
  symbol: string;
  label: string;
  color: string;
} {
  switch (direction) {
    case 'BULLISH':
      return { symbol: '▲', label: 'BULLISH', color: 'var(--bullish)' };
    case 'BEARISH':
      return { symbol: '▼', label: 'BEARISH', color: 'var(--bearish)' };
    case 'NEUTRAL':
      return { symbol: '—', label: 'NEUTRAL', color: 'var(--text-secondary)' };
  }
}

function formatNumber(n: number): string {
  return n.toLocaleString('en-US');
}

function formatTime(ts: string): string {
  const d = new Date(ts);
  return d.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit', hour12: false });
}

// ---------------------------------------------------------------------------
// Component
// ---------------------------------------------------------------------------

export default function HedgingPressure() {
  const dataSource = useDataSource();
  const [data, setData] = useState<HedgingPressureUpdate | null>(null);
  const [optionsFeedConnected, setOptionsFeedConnected] = useState<boolean | null>(null);

  const handleUpdate = useCallback((e: HedgingPressureUpdate) => {
    setData(e);
  }, []);

  useEffect(() => {
    const unsubHedging = dataSource.subscribe<HedgingPressureUpdate>(
      EventType.HEDGING_PRESSURE,
      handleUpdate,
    );
    const unsubOptions = dataSource.subscribe<OptionsStatusEvent>(
      EventType.OPTIONS_STATUS,
      (e) => setOptionsFeedConnected(e.connected),
    );
    return () => {
      unsubHedging();
      unsubOptions();
    };
  }, [dataSource, handleUpdate]);

  if (!data) {
    if (optionsFeedConnected === false) {
      return (
        <div style={{ flex: 1, color: 'var(--text-tertiary)', fontSize: 13 }}>
          Options feed offline — hedging data unavailable
        </div>
      );
    }
    return (
      <div style={{ flex: 1 }}>
        <PanelSkeleton lines={2} />
      </div>
    );
  }

  const badge = directionBadge(data.direction);
  const fillPct = Math.min(Math.max(data.score, 0), 1) * 100;
  const titleColor = data.score > 0.7 ? 'var(--warning)' : 'var(--text-primary)';

  return (
    <div
      className="panel-header"
      title={data.narrative}
      style={{
        flexDirection: 'column',
        alignItems: 'flex-start',
        gap: 2,
        flex: 1,
        cursor: 'default',
      }}
    >
      {/* Row 1: Title + score + direction badge */}
      <div style={{ display: 'flex', alignItems: 'baseline', gap: 8, width: '100%' }}>
        <span style={{ color: titleColor, fontSize: 13, fontWeight: 600 }}>
          Hedging Pressure
        </span>
        <span className="font-mono" style={{ color: titleColor, fontSize: 13, fontWeight: 600 }}>
          {data.score.toFixed(2)}
        </span>
        <span style={{ color: badge.color, fontSize: 13, fontWeight: 600 }}>
          {badge.symbol} {badge.label}
        </span>
      </div>

      {/* Row 2: Progress bar */}
      <div
        style={{
          width: '100%',
          height: 6,
          borderRadius: 3,
          backgroundColor: 'var(--bg-elevated)',
          overflow: 'hidden',
        }}
      >
        <div
          style={{
            width: `${fillPct}%`,
            height: '100%',
            borderRadius: 3,
            backgroundColor: barColor(data.score),
            transition: 'width 200ms ease-out, background-color 200ms ease-out',
          }}
        />
      </div>

      {/* Row 3: Details row */}
      <div
        className="font-mono"
        style={{
          display: 'flex',
          gap: 10,
          color: 'var(--text-secondary)',
          fontSize: 11,
          flexWrap: 'wrap',
        }}
      >
        <span>Γ: {data.regime_intensity.toFixed(2)}</span>
        <span>Put Wall: {formatNumber(data.put_wall_strike)}</span>
        <span>Call Wall: {formatNumber(data.call_wall_strike)}</span>
        <span>Updated: {formatTime(data.timestamp)}</span>
      </div>
    </div>
  );
}
