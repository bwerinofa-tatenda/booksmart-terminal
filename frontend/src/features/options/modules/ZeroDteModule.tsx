/**
 * ZeroDteModule (#m-0dte, span 5) — "0DTE FOCUS". Body = the 0dte bucket ladder + its
 * hedging gauges (ComponentGauges) + a `pc_ratio` kv. When the top-level `gex_basis ∈
 * {volume, volume_fallback}` a warn chip "GEX weighted by VOLUME (low OI coverage)"
 * renders (dealers' surface is volume-derived, discount it).
 *
 * WHICH SESSION. The ladder can be a restored snapshot from a past session (the replay
 * ring serves the newest one it holds, market open or shut), and "0DTE" is meaningless
 * without knowing which day's expiry it means. When `ladder.ts` predates the current
 * trading day the header names its trade date, same idiom as SessionRanges' fallback
 * badge. That also splits the ABSENT-bucket empty state (§4.3) three ways: no ladder at
 * all, a past session's ladder (whose 0dte bucket expired WITH that session — nothing was
 * "omitted"), and a current cycle that genuinely skipped the bucket.
 */

import { ModuleCard } from '../../../components/ModuleCard';
import { Badge } from '../../../components/Badge';
import { EmptyState } from '../../../components/EmptyState';
import { LadderBars } from '../../../components/micro/LadderBars';
import { isPastSession, tradeDateLabel } from '../../../products/tradingDay';
import { ComponentGauges } from '../ComponentGauges';
import type { LadderSnapshot } from '../useOptionsLive';

const VOLUME_BASIS = new Set(['volume', 'volume_fallback']);
const EMDASH = '—';

/** Copy for an absent or unweighable 0dte bucket — the reason differs by why. */
function emptyCopy(
  ts: number | null,
  past: boolean,
  reason: string | null,
): { title: string; description: string } {
  if (reason !== null) {
    return {
      title: 'no 0DTE activity yet today',
      description:
        'open interest at or past expiry is structurally stale, and nothing has traded',
    };
  }
  if (ts === null) {
    return {
      title: 'no options ladder yet',
      description: 'waiting for the first OPTIONS_LADDER frame',
    };
  }
  if (past) {
    return {
      title: `no 0DTE chain in the ${tradeDateLabel(ts)} session`,
      description: 'a 0DTE expiry belongs to the session it was built in',
    };
  }
  return {
    title: 'no 0DTE chain today',
    description: 'the engine omitted the 0dte bucket this cycle',
  };
}

export function ZeroDteModule({ ladder, decimals }: { ladder: LadderSnapshot; decimals: number }) {
  const bucket = ladder.buckets?.['0dte'];
  const unavailable = bucket?.unavailable_reason ?? null;
  const volumeWeighted = ladder.gexBasis !== null && VOLUME_BASIS.has(ladder.gexBasis);
  const past = ladder.ts !== null && isPastSession(ladder.ts);
  const empty = emptyCopy(ladder.ts, past, unavailable);

  return (
    <ModuleCard
      title="0DTE FOCUS"
      moduleId="0dte"
      span={5}
      badge={
        past && ladder.ts !== null ? (
          <Badge variant="neut" className="muted num">
            {tradeDateLabel(ladder.ts)}
          </Badge>
        ) : undefined
      }
    >
      {volumeWeighted && (
        <div className="op-warnchip warn">GEX weighted by VOLUME (low OI coverage)</div>
      )}
      {bucket && unavailable === null ? (
        <>
          <LadderBars
            rows={bucket.ladder.map((r) => ({ strike: r.strike, value: r.gex }))}
            callWall={bucket.call_wall?.strike}
            putWall={bucket.put_wall?.strike}
            zeroGamma={bucket.zero_gamma ?? undefined}
            decimals={decimals}
            height={160}
          />
          <div className="op-kv" style={{ marginTop: 8 }}>
            <div>
              <span>P/C</span>
              <b className="num">{bucket.pc_ratio?.toFixed(2) ?? EMDASH}</b>
            </div>
          </div>
          <div style={{ marginTop: 8 }}>
            <ComponentGauges hedging={bucket.hedging} />
          </div>
        </>
      ) : (
        <EmptyState title={empty.title} description={empty.description} note={EMDASH} />
      )}
    </ModuleCard>
  );
}
