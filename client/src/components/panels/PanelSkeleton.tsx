import { useStore } from '@/store';

interface PanelSkeletonProps {
  lines?: number;
}

export default function PanelSkeleton({ lines = 2 }: PanelSkeletonProps) {
  const connectionStatus = useStore((s) => s.connectionStatus);
  const isReconnecting =
    connectionStatus === 'disconnected' || connectionStatus === 'reconnecting';

  return (
    <div
      style={{
        padding: '6px 0',
        display: 'flex',
        flexDirection: 'column',
        gap: 6,
      }}
    >
      {Array.from({ length: lines }).map((_, i) => (
        <div
          key={i}
          className="skeleton-pulse"
          style={{
            height: i === 0 ? 10 : 7,
            borderRadius: 4,
            width: i === 0 ? '70%' : `${50 + i * 10}%`,
            backgroundColor: 'var(--bg-elevated)',
          }}
        />
      ))}
      <span style={{ fontSize: 10, color: 'var(--text-tertiary)', marginTop: 2 }}>
        {isReconnecting ? 'Reconnecting...' : 'Waiting for data...'}
      </span>
    </div>
  );
}
