/**
 * HealthModule (#m-health, span 12) — "FEED HEALTH". SNAP AGE = now − OPTIONS_LADDER.ts
 * (1s tick via `nowMs`); FEED = OPTIONS_STATUS connected/message; SPOT = ladder `spot`;
 * SOURCE / PROVIDER = the latest `options_snapshots` row's `spot_source` + `provider`
 * ("—" when none — the live event has no spot_source field). Anything absent → "—".
 */

import { ModuleCard } from '../../../components/ModuleCard';
import { fmtPrice } from '../../../products/format';
import type { LadderSnapshot, OptionsStatusView } from '../useOptionsLive';
import type { OptionsSource } from '../useOptionsHistory';

const EMDASH = '—';

function ageLabel(tsSec: number | null, nowMs: number): string {
  if (tsSec === null) return EMDASH;
  const s = Math.max(0, Math.floor(nowMs / 1000) - tsSec);
  return s < 60 ? `${s}s` : `${Math.floor(s / 60)}m`;
}

function feedLabel(status: OptionsStatusView | null): { text: string; cls: string } {
  if (status === null || status.connected === null) return { text: EMDASH, cls: '' };
  const base = status.connected ? 'CONNECTED' : 'DISCONNECTED';
  const cls = status.connected ? '' : 'warn';
  return { text: status.message ? `${base} · ${status.message}` : base, cls };
}

export function HealthModule({
  ladder,
  optionsStatus,
  source,
  nowMs,
  decimals,
}: {
  ladder: LadderSnapshot;
  optionsStatus: OptionsStatusView | null;
  source: OptionsSource;
  nowMs: number;
  decimals: number;
}) {
  const feed = feedLabel(optionsStatus);
  // SNAP AGE + SPOT fall back to the persisted snapshot seed when no live ladder;
  // FEED stays live-only (a persisted row cannot speak to the current connection).
  const snapTs = ladder.ts !== null ? ladder.ts : source.ts;
  const kv: { k: string; v: string; cls?: string }[] = [
    { k: 'SNAP AGE', v: ageLabel(snapTs, nowMs) },
    { k: 'FEED', v: feed.text, cls: feed.cls },
    { k: 'SPOT', v: fmtPrice(ladder.spot ?? source.spot, decimals) },
    { k: 'SOURCE', v: source.spotSource ?? EMDASH },
    { k: 'PROVIDER', v: source.provider ?? EMDASH },
  ];

  return (
    <ModuleCard title="FEED HEALTH" moduleId="health" span={12}>
      <div className="op-health-kv">
        {kv.map((row) => (
          <div key={row.k}>
            <span>{row.k}</span>
            <b className={`num${row.cls ? ` ${row.cls}` : ''}`}>{row.v}</b>
          </div>
        ))}
      </div>
    </ModuleCard>
  );
}
