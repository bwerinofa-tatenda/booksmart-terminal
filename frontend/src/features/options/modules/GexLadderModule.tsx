/**
 * GexLadderModule (#m-gex, span 7) — "GEX LADDER". LIVE-only (§4.9 exclusion: the
 * per-DTE ladder can't be reproduced from `options_snapshots` — always the latest
 * OPTIONS_LADDER). Seg tabs ALL/0DTE/1DTE/WEEKLY/MONTHLY select a bucket; the body is
 * LadderBars (rows = `bucket.ladder.map(r → {strike, value:r.gex})`, walls + zero-γ
 * annotated) + a kv row (NET GEX / GROSS / P/C / OI COV [top-level] / GEX BASIS /
 * BASIS). A MISSING selected bucket → every dependent element "—" (absent-key rule;
 * empty buckets are OMITTED by the engine). `zero_gamma` exists only for all/0dte —
 * null elsewhere is correct.
 */

import { useState } from 'react';
import { ModuleCard } from '../../../components/ModuleCard';
import { Seg, type SegOption } from '../../../components/Seg';
import { LadderBars } from '../../../components/micro/LadderBars';
import { fmtCompact, fmtDeltaCompact, fmtPrice } from '../../../products/format';
import { LADDER_BUCKET_KEYS, type LadderBucketKey } from '../../../types/events';
import type { LadderSnapshot } from '../useOptionsLive';

const EMDASH = '—';

const TAB_OPTIONS: readonly SegOption<LadderBucketKey>[] = [
  { value: 'all', label: 'ALL' },
  { value: '0dte', label: '0DTE' },
  { value: '1dte', label: '1DTE' },
  { value: 'weekly', label: 'WEEKLY' },
  { value: 'monthly', label: 'MONTHLY' },
];

function pctLabel(v: number | null): string {
  return v === null ? EMDASH : `${Math.round(v * 100)}%`;
}

export function GexLadderModule({ ladder, decimals }: { ladder: LadderSnapshot; decimals: number }) {
  const [tab, setTab] = useState<LadderBucketKey>('all');
  const bucket = ladder.buckets?.[tab];
  const rows = bucket ? bucket.ladder.map((r) => ({ strike: r.strike, value: r.gex })) : [];

  const kv: [string, string][] = [
    ['NET GEX', bucket ? fmtDeltaCompact(bucket.net_gex) : EMDASH],
    ['GROSS', bucket ? fmtCompact(bucket.gross_gex) : EMDASH],
    ['P/C', bucket ? bucket.pc_ratio.toFixed(2) : EMDASH],
    ['OI COV', pctLabel(ladder.oiCoverage)],
    ['GEX BASIS', ladder.gexBasis ?? EMDASH],
    ['BASIS', fmtPrice(ladder.basis, decimals)],
  ];

  return (
    <ModuleCard title="GEX LADDER" moduleId="gex" span={7}>
      <Seg
        ariaLabel="DTE scope"
        options={TAB_OPTIONS}
        value={LADDER_BUCKET_KEYS.includes(tab) ? tab : 'all'}
        onChange={setTab}
      />
      <div className="op-ladder">
        {bucket ? (
          <LadderBars
            rows={rows}
            callWall={bucket.call_wall?.strike}
            putWall={bucket.put_wall?.strike}
            zeroGamma={bucket.zero_gamma ?? undefined}
            decimals={decimals}
            height={220}
          />
        ) : (
          <div className="op-nodata num">{EMDASH}</div>
        )}
      </div>
      <div className="op-kv">
        {kv.map(([k, v]) => (
          <div key={k}>
            <span>{k}</span>
            <b className="num">{v}</b>
          </div>
        ))}
      </div>
    </ModuleCard>
  );
}
